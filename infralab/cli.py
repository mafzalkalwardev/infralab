import argparse
import json
import logging
import math
import os
import re
import secrets
import tempfile
import time
from datetime import UTC, datetime

import requests

from . import checks, topology
from .engine import (
    ROOT,
    compose,
    docker,
    doctor,
    metrics,
    network,
    require_project,
    status,
)

REPORTS = ROOT / "evidence"
JOBS = ("backup", "restore-test", "snapshots", "check")


def now():
    return datetime.now(UTC).isoformat()


def archive_name(prefix):
    # Wall clocks can return the same value for successive events on Windows.
    return f"{prefix}-{time.time_ns()}-{time.perf_counter_ns():020d}-{secrets.token_hex(6)}"


def save(name, data):
    folder = REPORTS / "published" if name == "latest" else REPORTS
    if folder.resolve() != folder.absolute():
        raise RuntimeError("Unexpected evidence directory redirect")
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", dir=folder, delete=False, encoding="utf-8"
    ) as out:
        json.dump(data, out, indent=2)
    if name == "latest":
        os.chmod(out.name, 0o644)
    os.replace(out.name, folder / (name + ".json"))


def utc_time(value):
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise ValueError("Timestamp requires an explicit UTC offset")
    return stamp.astimezone(UTC)


def monitor_record(down_at, up_at):
    """Associate operator observations with the newest CLI outage/recovery pair."""
    pair = {}
    try:
        for path in sorted(REPORTS.glob("event-*.json"), reverse=True):
            if path.is_symlink() or path.stat().st_size > 1024 * 1024:
                continue
            event = json.loads(path.read_text(encoding="utf-8"))
            action = event["id"]
            if action not in ("outage", "recover") or action in pair:
                continue
            if event["outcome"] != "passed":
                raise RuntimeError("The latest drill did not complete successfully")
            pair[action] = event["detail"]
            if len(pair) == 2:
                break
        if len(pair) != 2:
            raise RuntimeError(
                "Run demo outage and demo recover and observe both Kuma transitions first"
            )
        failed, restored = pair["outage"], pair["recover"]
        if failed["http"] not in (502, 503, 504) or restored["http"] != 200:
            raise RuntimeError("No matching HTTP outage and recovery")
        start = utc_time(failed["requested"])
        recovery = utc_time(restored["requested"])
        down, up = utc_time(down_at), utc_time(up_at)
        # Kuma may show times only to the nearest second.
        if not (
            start
            <= utc_time(failed["observed"])
            <= recovery
            <= utc_time(restored["observed"])
            <= utc_time(now())
            and start.replace(microsecond=0) <= down <= recovery
            and recovery.replace(microsecond=0) <= up <= utc_time(now())
            and down < up
        ):
            raise RuntimeError(
                "Kuma timestamps must match the most recent outage and recovery in order"
            )
    except (ValueError, KeyError, TypeError) as exc:
        raise RuntimeError(
            "Check event files and use ISO 8601 timestamps with UTC offset"
        ) from exc
    return {
        "source": "Operator transcription from Uptime Kuma",
        "down_at": down.isoformat(),
        "up_at": up.isoformat(),
        "outage_requested": start.isoformat(),
        "recovery_requested": recovery.isoformat(),
        "outage_http": failed["http"],
        "recovery_http": restored["http"],
    }


def public_event(event):
    """Only publish the fields used by the dashboard. Never relay free text."""
    name = event["id"]
    if name not in (
        *JOBS,
        "authorization",
        "routing",
        "isolation",
        "test",
        "outage",
        "recover",
        "monitor",
    ):
        raise ValueError("Unknown event")
    stamp = datetime.fromisoformat(event["time"])
    duration = event["duration_s"]
    if (
        stamp.tzinfo is None
        or not math.isfinite(duration)
        or duration < 0
        or event["outcome"] not in ("passed", "failed")
    ):
        raise ValueError("Invalid event")
    item = {
        "id": name,
        "time": stamp.astimezone(UTC).isoformat(),
        "outcome": event["outcome"],
        "duration_s": duration,
    }
    if item["outcome"] == "failed":
        item["error"] = "Check the operator event log"
    elif name in ("restore-test", "backup"):
        detail = event["detail"]
        if not re.fullmatch("[0-9a-f]{64}", detail["snapshot"]):
            raise ValueError("Invalid snapshot")
        count = "files" if name == "backup" else "sha256_verified"
        if type(detail[count]) is not int or detail[count] < 1:
            raise ValueError("Invalid count")
        item["detail"] = {count: detail[count], "snapshot": detail["snapshot"]}
    elif name == "monitor":
        item["detail"] = {
            key: utc_time(event["detail"][key]).isoformat()
            for key in ("down_at", "up_at", "outage_requested", "recovery_requested")
        }
    elif name in ("outage", "recover"):
        code = event["detail"]["http"]
        if type(code) is not int or code not in (200, 502, 503, 504):
            raise ValueError("Invalid status")
        item["detail"] = {
            "http": code,
            "requested": utc_time(event["detail"]["requested"]).isoformat(),
            "observed": utc_time(event["detail"]["observed"]).isoformat(),
        }
    return item


def report():
    data = dict(time=now(), metrics=metrics(), errors=[])
    for key, fn in [("services", status), ("networks", network)]:
        try:
            data[key] = fn()
        except (RuntimeError, ValueError, KeyError, IndexError, TypeError):
            data["errors"].append(key + " unavailable")
    data["activity"] = []
    for file in sorted(REPORTS.glob("event-*.json"), reverse=True):
        try:
            if file.is_symlink() or file.stat().st_size > 1024 * 1024:
                continue
            event = public_event(json.loads(file.read_text(encoding="utf-8")))
        except (
            OSError,
            ValueError,
            KeyError,
            TypeError,
            OverflowError,
            RecursionError,
        ):
            continue
        if len(data["activity"]) < 100:
            data["activity"].append(event)
        data.setdefault(event["id"], event)
    monitor = data.get("monitor", {}).get("detail")
    if monitor and any(
        monitor[field] != data.get(action, {}).get("detail", {}).get("requested")
        for action, field in (
            ("outage", "outage_requested"),
            ("recover", "recovery_requested"),
        )
    ):
        data.pop("monitor")
    backup = data.get("backup", {})
    restored = data.get("restore-test", {})
    if backup.get("outcome") == "passed" and backup["detail"][
        "snapshot"
    ] != restored.get("detail", {}).get("snapshot"):
        data["errors"].append("Latest backup has no matching successful restore drill")
    save(archive_name("report"), data)
    save("latest", data)
    return data


def job(name):
    if name not in JOBS:
        raise ValueError("Unknown job")
    topology.validate_model()
    if name == "backup" and status().get("portal", {}).get("State") != "running":
        raise RuntimeError(
            "Start the lab and initialize the portal before taking a backup"
        )
    result = json.loads(
        compose("run", "--rm", "--no-deps", "-T", "backup", name, timeout=900)
    )
    if not isinstance(result, dict):
        raise RuntimeError("Invalid backup worker response")

    def valid_id(value):
        return isinstance(value, str) and bool(re.fullmatch("[0-9a-f]{64}", value))

    if name == "snapshots":
        ids = result.get("snapshots")
        if not isinstance(ids, list) or not all(valid_id(item) for item in ids):
            raise RuntimeError("Invalid snapshot list")
        return {"snapshots": ids}
    if not valid_id(result.get("snapshot")):
        raise RuntimeError("Worker did not identify the snapshot")
    verified = {"snapshot": result["snapshot"]}
    if name in ("restore-test", "check"):
        if result.get("integrity") != "passed":
            raise RuntimeError("No successful repository check")
        verified["integrity"] = "passed"
    if name in ("backup", "restore-test"):
        count = "files" if name == "backup" else "sha256_verified"
        if result.get(count) != 4:
            raise RuntimeError("Expected three documents and one SQLite file")
        verified[count] = 4
    return verified


def measure(name, fn):
    started = time.monotonic()
    event = {"id": name, "time": now(), "outcome": "failed"}
    try:
        event["detail"] = fn()
        event["outcome"] = "passed"
        return event
    except Exception as exc:
        event["error"] = (
            str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__
        )
        raise
    finally:
        event["duration_s"] = round(time.monotonic() - started, 3)
        try:
            save(archive_name("event"), event)
        except (OSError, RuntimeError, KeyboardInterrupt):
            if name == "outage" and event["outcome"] == "passed":
                compose("start", "website")
            raise


def suite():
    for name, fn in [
        ("routing", checks.smoke),
        ("authorization", checks.authorize),
        ("isolation", checks.isolation),
    ]:
        measure(name, fn)

    def restore_latest():
        ids = job("snapshots")["snapshots"]
        if not ids:
            raise RuntimeError("Run backup before the live suite")
        restored = job("restore-test")
        if restored["snapshot"] != ids[-1]:
            raise RuntimeError("Snapshot changed during the recovery drill")
        return restored

    return measure("restore-test", restore_latest)["detail"]


def up(cached=False):
    topology.validate_model()
    (REPORTS / "published").mkdir(parents=True, exist_ok=True)
    if cached:
        # The jobs profile is outside normal up, so check its image separately.
        require_project()
        try:
            docker("image", "inspect", "--format", "{{.Id}}", "infralab-backup")
        except RuntimeError as exc:
            raise RuntimeError(
                "Cannot verify the backup image. Run up without --cached before the demonstration."
            ) from exc
    else:
        compose("build", "backup", timeout=900)
    image_args = ("--no-build", "--pull", "never") if cached else ("--build",)
    compose("up", "-d", *image_args, "--wait", "--wait-timeout", "240", timeout=1200)
    topology.runtime()
    print(
        "Set up NPM http://127.0.0.1:8181 and Kuma http://127.0.0.1:3001 per docs/DEPLOYMENT.md. Configure public, office and admin.infralab.test on port 8080."
    )
    return status()


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m infralab")
    actions = {
        "doctor": doctor,
        "validate": topology.validate_model,
        "metrics": metrics,
        "network": network,
        "status": status,
        "report": report,
        "up": up,
        "isolation": checks.isolation,
        "down": lambda: compose("down", timeout=180),
        "test": suite,
    }
    subs = parser.add_subparsers(dest="command", required=True)
    for name in (*actions, *JOBS):
        command = subs.add_parser(name)
        if name == "up":
            command.add_argument(
                "--cached",
                action="store_true",
                help="Use prepared images without building or pulling",
            )
    demo = subs.add_parser("demo").add_subparsers(dest="action", required=True)
    demo.add_parser("outage")
    demo.add_parser("recover")
    record = demo.add_parser(
        "record", help="Transcribe the website monitor's actual DOWN and UP times"
    )
    for field in ("down-at", "up-at"):
        record.add_argument("--" + field, required=True, metavar="ISO_TIMESTAMP")
    args = parser.parse_args(argv)
    name = args.command
    try:
        if name == "demo" and args.action == "record":
            # A successful record confirms transcription, not automated Kuma verification.
            result = measure(
                "monitor", lambda: monitor_record(args.down_at, args.up_at)
            )
        elif name == "demo":
            result = measure(args.action, lambda: checks.demo(args.action, now))
        elif name == "up":
            result = up(cached=args.cached)
        elif name == "isolation":
            result = measure(name, checks.isolation)
        elif name in JOBS:
            result = measure(name, lambda: job(name))
        elif name == "test":
            result = measure(name, suite)
        else:
            result = actions[name]()
        print(json.dumps(result, indent=2))
        return int(name == "doctor" and bool(result["issues"]))
    except (
        RuntimeError,
        OSError,
        ValueError,
        KeyError,
        IndexError,
        requests.RequestException,
    ) as e:
        logging.getLogger(__name__).error(
            "%s failed: %s",
            name,
            str(e) if isinstance(e, RuntimeError) else type(e).__name__,
        )
        return 1

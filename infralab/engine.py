import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
SERVICES = ("proxy", "website", "portal", "dashboard", "kuma")
ZONES = ("edge", "public_app", "private_app")
PREFIX = "infralab_"


def docker(*args, timeout=45):
    command = ["docker", *args]
    # The standalone Compose distribution can validate files without an engine.
    if (
        args[0] == "compose"
        and ("config" in args or "version" in args or args[-2:] == ("up", "--help"))
        and not shutil.which("docker")
    ):
        standalone = shutil.which("docker-compose")
        if standalone:
            command = [standalone, *args[1:]]
    try:
        return subprocess.run(
            command,
            cwd=ROOT,
            env={**os.environ, "COMPOSE_REMOVE_ORPHANS": "0", "COMPOSE_PROFILES": ""},
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=timeout,
        ).stdout.strip()
    except FileNotFoundError:
        raise RuntimeError(
            "Docker CLI missing. Use Ubuntu or enable WSL2 Docker integration."
        ) from None
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"Docker {args[0]} timed out after {timeout}s") from None
    except subprocess.CalledProcessError as e:
        raise RuntimeError(
            f"Docker {' '.join(args[:2])} failed ({e.returncode}). Check docker info, compose config and service logs."
        ) from None


def require_local_engine():
    # Host-side HTTP probes and bind paths refer to the machine running this CLI.
    endpoint = os.getenv("DOCKER_HOST")
    if not endpoint or os.getenv("DOCKER_CONTEXT"):
        endpoint = docker(
            "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"
        )
    if not endpoint.startswith(("unix:///", "npipe:////./pipe/")):
        raise RuntimeError(
            "Use a local Docker socket on the lab host. Remote Docker contexts are unsupported."
        )


def require_project():
    require_local_engine()
    # The same project name may have been used by another checkout.
    owners = docker(
        "ps",
        "-a",
        "--filter",
        "label=com.docker.compose.project=infralab",
        "--format",
        'owner={{.Label "com.docker.compose.project.working_dir"}}',
    )
    if any(owner != "owner=" + str(ROOT) for owner in owners.splitlines()):
        raise RuntimeError("Compose project infralab belongs to another checkout")


def compose(*args, timeout=45):
    if args[0] in ("up", "down", "start", "stop", "run", "exec", "build", "ps"):
        require_project()
    return docker(
        "compose", "-p", "infralab", "-f", "compose.yaml", *args, timeout=timeout
    )


def status():
    raw = compose("ps", "--all", "--format", "json")
    rows = (
        json.loads(raw)
        if raw.startswith("[")
        else [json.loads(line) for line in raw.splitlines()]
    )
    return {
        row["Service"]: {k: row.get(k) for k in ("State", "Health", "Ports")}
        for row in rows
        if row["Service"] in SERVICES
    }


def network():
    require_project()
    result = {}
    for zone in ZONES:
        info = json.loads(docker("network", "inspect", PREFIX + zone))[0]
        if (info["Labels"] or {}).get("com.docker.compose.project") != "infralab":
            raise RuntimeError("Unexpected network owner")
        result[zone] = {
            v["Name"]: v["IPv4Address"].split("/")[0]
            for v in info["Containers"].values()
        }
    return result


def metrics():
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage(str(ROOT))
    return dict(
        platform="WSL2" if "wsl2" in platform.release().lower() else platform.system(),
        cpu=psutil.cpu_percent(interval=0.25),
        memory=mem.percent,
        disk=disk.percent,
        free_gib=round(disk.free / 2**30, 2),
        available_gib=round(mem.available / 2**30, 2),
        cores=psutil.cpu_count(),
        uptime_seconds=int(time.time() - psutil.boot_time()),
    )


def doctor():
    from .topology import validate_model

    checks = metrics()
    errors = []
    if sys.version_info < (3, 11):
        errors.append("Python 3.11+ required")
    if not shutil.which("git"):
        errors.append("Git missing")
    if checks["free_gib"] < 20:
        errors.append("Below 20 GiB disk target")
    if checks["available_gib"] < 4 or checks["cores"] < 2:
        errors.append("Below 4 GiB available RAM or 2 CPUs")
    active = {}
    try:
        checks["compose"] = compose("version", "--short")
        if int(checks["compose"].lstrip("v").split(".")[0]) < 2:
            errors.append("Compose v2 required")
        help_text = docker("compose", "up", "--help")
        if not {"--wait", "--wait-timeout"}.issubset(help_text.split()):
            errors.append("Compose up requires --wait and --wait-timeout")
        checks["model"] = validate_model()
        require_local_engine()
        checks["engine"] = docker("version", "--format", "{{.Server.Version}}")
        if int(checks["engine"].split(".")[0]) < 28:
            errors.append(
                "Docker older than 28 may expose loopback ports on the local network. Review before starting."
            )
        active = status()
    except (RuntimeError, ValueError, KeyError) as exc:
        errors.append(str(exc))
    for port, name in [(8080, "proxy"), (8181, "proxy"), (3001, "kuma")]:
        if active.get(name, {}).get("State") == "running":
            continue
        try:
            with socket.socket() as s:
                s.bind(("127.0.0.1", port))
        except OSError:
            errors.append(f"Port {port} unavailable")
    return {**checks, "issues": errors}

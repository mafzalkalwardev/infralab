from datetime import UTC, datetime, timedelta

import pytest

from apps.dashboard.app import create_app
from infralab import cli


@pytest.fixture
def drill(monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "REPORTS", tmp_path)
    monkeypatch.setattr(cli, "status", dict)
    monkeypatch.setattr(cli, "network", dict)
    start = datetime(2025, 1, 1, 10, tzinfo=UTC)

    def stamp(seconds):
        return (start + timedelta(seconds=seconds)).isoformat()

    def event(name, offset, code):
        detail = {
            "requested": stamp(offset),
            "observed": stamp(offset + 1),
            "http": code,
        }
        cli.measure(name, lambda: detail)

    event("outage", 0, 502)
    event("recover", 40, 200)
    return stamp, event


def test_monitor_receipt_matches_one_drill(drill, tmp_path):
    stamp, event = drill
    assert (
        cli.main(["demo", "record", "--down-at", stamp(17), "--up-at", stamp(55)]) == 0
    )
    data = cli.report()
    assert data["monitor"]["detail"]["up_at"] == stamp(55)
    page = create_app(tmp_path / "published").test_client().get("/")
    assert b"entered by the operator" in page.data and b"HTTP 502" in page.data
    event("outage", 120, 502)
    assert "monitor" not in cli.report()
    with pytest.raises(RuntimeError):
        cli.monitor_record(stamp(17), stamp(55))


@pytest.mark.parametrize(("before", "after"), [(-20, 50), (41, 50), (10, 39), (20, 10)])
def test_reject_unmatched_monitor_times(drill, before, after):
    stamp, _ = drill
    with pytest.raises(RuntimeError):
        cli.monitor_record(stamp(before), stamp(after))


def test_no_monitor_claim_without_events(monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "REPORTS", tmp_path)
    with pytest.raises(RuntimeError, match="Run demo outage"):
        cli.monitor_record("2025-01-01T00:00:00Z", "2025-01-01T00:01:00Z")


def test_cached_start_keeps_safety_checks(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(cli, "require_project", lambda: None)
    monkeypatch.setattr(cli, "docker", lambda *args: "image-id")
    monkeypatch.setattr(cli, "REPORTS", tmp_path)
    monkeypatch.setattr(cli.topology, "validate_model", lambda: calls.append("before"))
    monkeypatch.setattr(cli.topology, "runtime", lambda: calls.append("after"))
    monkeypatch.setattr(cli, "status", dict)
    monkeypatch.setattr(cli, "compose", lambda *args, **kwargs: calls.append(args))
    assert cli.main(["up", "--cached"]) == 0
    assert calls == [
        "before",
        (
            "up",
            "-d",
            "--no-build",
            "--pull",
            "never",
            "--wait",
            "--wait-timeout",
            "240",
        ),
        "after",
    ]


def test_isolation_runs_as_a_separate_gate(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "REPORTS", tmp_path)
    monkeypatch.setattr(
        cli.checks, "isolation", lambda: {"public_app": {"cross_zone_tcp": "timeout"}}
    )
    assert cli.main(["isolation"]) == 0
    assert len(list(tmp_path.glob("event-*.json"))) == 1


def test_repeated_wall_time_preserves_both_events(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "REPORTS", tmp_path)
    monkeypatch.setattr(cli.time, "time_ns", lambda: 123)
    for name in ("routing", "authorization"):
        cli.measure(name, dict)
    assert len(list(tmp_path.glob("event-123-*.json"))) == 2


def test_missing_backup_image_prevents_cached_boot(monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "REPORTS", tmp_path)
    monkeypatch.setattr(cli, "require_project", lambda: None)
    monkeypatch.setattr(cli.topology, "validate_model", dict)

    def missing(*args):
        raise RuntimeError("missing")

    monkeypatch.setattr(cli, "docker", missing)
    monkeypatch.setattr(
        cli, "compose", lambda *args, **kw: pytest.fail("unexpected startup")
    )
    assert cli.main(["up", "--cached"]) == 1


def test_outage_restarts_if_evidence_write_fails(monkeypatch):
    called = []

    def fail(*args):
        raise OSError("storage unavailable")

    monkeypatch.setattr(cli, "save", fail)
    monkeypatch.setattr(cli, "compose", lambda *args: called.append(args))
    with pytest.raises(OSError):
        cli.measure("outage", lambda: {"http": 502})
    assert called == [("start", "website")]

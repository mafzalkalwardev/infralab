"""Regression coverage for the engineering audit. No Docker daemon required."""

import json
import sqlite3
from contextlib import closing

import pytest
import requests

from apps.dashboard.app import create_app as dashboard
from apps.portal.app import create_app
from backup import job
from infralab import checks, cli, engine


def sign_in(app, folder):
    client = app.test_client()
    client.get("/login")
    with client.session_transaction() as info:
        csrf = info["csrf"]
    credentials = json.loads((folder / "demo.json").read_text())
    response = client.post(
        "/login", data={"name": "hr", "password": credentials["hr"], "csrf": csrf}
    )
    assert response.status_code == 302
    assert client.get("/documents/2").status_code == 200
    return client


def test_logout_revokes_and_expired_sessions_fail(tmp_path, monkeypatch):
    monkeypatch.setenv("COOKIE_SECURE", "0")
    app = create_app(tmp_path, tmp_path)
    client = sign_in(app, tmp_path)
    other = app.test_client()
    other.set_cookie("office_session", client.get_cookie("office_session").value)
    with client.session_transaction() as info:
        csrf = info["csrf"]
    assert client.post("/logout", data={"csrf": csrf}).status_code == 302
    assert other.get("/documents/2").status_code == 401
    active = sign_in(app, tmp_path)
    with closing(sqlite3.connect(tmp_path / "portal.db")) as db, db:
        db.execute("UPDATE sessions SET expires=0")
    assert active.get("/").status_code == 401


def test_backup_excludes_sessions_and_keeps_live_login(tmp_path):
    client = sign_in(create_app(tmp_path, tmp_path), tmp_path)
    job.stage(tmp_path, tmp_path / "payload")
    with closing(sqlite3.connect(tmp_path / "payload/portal.db")) as db:
        assert db.execute("SELECT count(*) FROM sessions").fetchone() == (0,)
    assert client.get("/").status_code == 200


def test_bad_inventory_never_looks_like_valid_recovery(tmp_path):
    create_app(tmp_path, tmp_path)
    target = tmp_path / "copy"
    job.stage(tmp_path, target)
    (target / "documents/hr.txt").unlink()
    (target / "manifest.json").write_text(json.dumps(job.hashes(target)))
    with pytest.raises(ValueError, match="SHA-256"):
        job.verify(target)
    (tmp_path / "documents/hr.txt").rename(tmp_path / "misplaced")
    with pytest.raises(ValueError, match="inventory"):
        job.stage(tmp_path, tmp_path / "another")


def test_restore_refuses_corrupt_sqlite_even_with_matching_hashes(tmp_path):
    create_app(tmp_path, tmp_path)
    folder = tmp_path / "copy"
    job.stage(tmp_path, folder)
    (folder / "portal.db").write_bytes(b"invalid sqlite database contents")
    (folder / "manifest.json").write_text(json.dumps(job.hashes(folder)))
    with pytest.raises(sqlite3.DatabaseError):
        job.verify(folder)


def test_existing_documents_never_overwritten(tmp_path):
    (tmp_path / "documents").mkdir()
    old = tmp_path / "documents/hr.txt"
    old.write_text("preserve me")
    with pytest.raises(RuntimeError, match="Existing documents"):
        create_app(tmp_path, tmp_path)
    assert old.read_text() == "preserve me"


def test_mismatched_account_volume_fails_closed(tmp_path):
    create_app(tmp_path, tmp_path)
    keys = tmp_path / "demo.json"
    users = json.loads(keys.read_text())
    users["hr"] = users["finance"]
    keys.write_text(json.dumps(users))
    with pytest.raises(RuntimeError, match="do not match"):
        create_app(tmp_path, tmp_path)


def test_document_metadata_and_large_ids(tmp_path):
    client = sign_in(create_app(tmp_path, tmp_path), tmp_path)
    assert client.get("/documents/" + "9" * 200).status_code == 404
    with closing(sqlite3.connect(tmp_path / "portal.db")) as db, db:
        db.execute("UPDATE documents SET filename='finance.txt' WHERE id=2")
    assert client.get("/documents/2").status_code == 404


def test_secure_cookie_mode(tmp_path, monkeypatch):
    monkeypatch.setenv("COOKIE_SECURE", "yes")
    with pytest.raises(RuntimeError, match="COOKIE_SECURE"):
        create_app(tmp_path, tmp_path)
    monkeypatch.setenv("COOKIE_SECURE", "1")
    response = (
        create_app(tmp_path, tmp_path)
        .test_client()
        .get("/login", base_url="https://office.infralab.test")
    )
    assert all(
        flag in response.headers["Set-Cookie"]
        for flag in ("HttpOnly", "Secure", "SameSite=Lax")
    )


def test_remote_context_cannot_touch_compose(monkeypatch):
    monkeypatch.delenv("DOCKER_CONTEXT", raising=False)
    monkeypatch.setenv("DOCKER_HOST", "ssh://example.invalid")
    monkeypatch.setattr(
        engine, "docker", lambda *args, **kwargs: pytest.fail("command launched")
    )
    with pytest.raises(RuntimeError, match="local Docker socket"):
        engine.compose("stop", "website")


def test_ambiguous_outage_requests_restart(monkeypatch):
    changes = []
    monkeypatch.setattr(checks, "compose", lambda *args: changes.append(args))
    monkeypatch.setattr(checks.time, "sleep", lambda _: None)

    def route():
        if changes:
            raise requests.ConnectionError()
        return 200, True

    monkeypatch.setattr(checks, "website", route)
    with pytest.raises(RuntimeError, match="transition missing"):
        checks.demo("outage", cli.now)
    assert changes == [("stop", "website"), ("start", "website")]


def test_report_filters_fields_and_keeps_latest_per_check(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "REPORTS", tmp_path)
    monkeypatch.setattr(cli, "status", dict)
    monkeypatch.setattr(cli, "network", dict)

    def record(index, name, details, outcome="passed"):
        cli.save(
            f"event-{index:04}",
            {
                "time": cli.now(),
                "id": name,
                "detail": details,
                "outcome": outcome,
                "duration_s": 1.0,
                "error": "private-text",
            },
        )

    record(1, "backup", {"snapshot": "a" * 64, "files": 4, "secret": "private-text"})
    record(2, "restore-test", {"snapshot": "b" * 64, "sha256_verified": 4})
    for i in range(3, 105):
        record(i, "test", {}, "failed")
    cli.save("event-0105", {"id": "test"})
    data = cli.report()
    assert len(data["activity"]) == 100 and data["backup"]["outcome"] == "passed"
    assert "private-text" not in json.dumps(data)
    assert any("matching" in error for error in data["errors"])
    assert {p.name for p in (tmp_path / "published").iterdir()} == {"latest.json"}
    page = dashboard(tmp_path / "published").test_client().get("/")
    assert page.status_code == 200 and b"matching" in page.data
    record(106, "restore-test", {"snapshot": "a" * 64, "sha256_verified": 4})
    assert cli.report()["errors"] == []


def test_backup_needs_running_portal(monkeypatch):
    monkeypatch.setattr(cli.topology, "validate_model", dict)
    monkeypatch.setattr(cli, "status", dict)
    with pytest.raises(RuntimeError, match="initialize the portal"):
        cli.job("backup")


def test_restic_new_snapshot_identity_and_offset_order(tmp_path, monkeypatch):
    (tmp_path / "password").write_text("temporary-test-value")
    created = "a" * 64
    other = "b" * 64

    def run(args, **kwargs):
        if "backup" in args:
            out = json.dumps({"message_type": "summary", "snapshot_id": created})
        elif "snapshots" in args:
            out = json.dumps(
                [
                    {"time": "2026-12-16T11:00:00+05:00", "id": created},
                    {"time": "2026-12-16T09:00:00Z", "id": other},
                ]
            )
        else:
            out = ""
        return job.subprocess.CompletedProcess(args, 0, out)

    monkeypatch.setattr(job.subprocess, "run", run)
    monkeypatch.setattr(job, "stage", lambda *_: {"doc": 1})
    args = (tmp_path, tmp_path, tmp_path / "password")
    assert job.execute("backup", *args)["snapshot"] == created
    assert job.execute("snapshots", *args)["snapshots"] == [created, other]


@pytest.mark.parametrize(
    "result",
    [
        {},
        {"snapshot": "a" * 64, "integrity": "passed", "sha256_verified": 3},
        {"snapshot": "a" * 64, "sha256_verified": 4},
    ],
)
def test_worker_must_prove_full_restore(monkeypatch, result):
    monkeypatch.setattr(cli.topology, "validate_model", dict)
    monkeypatch.setattr(cli, "compose", lambda *args, **kwargs: json.dumps(result))
    with pytest.raises(RuntimeError):
        cli.job("restore-test")


def test_malformed_report_does_not_look_healthy(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "REPORTS", tmp_path)
    monkeypatch.setattr(cli, "status", dict)
    monkeypatch.setattr(cli, "network", dict)
    data = cli.report()
    data["metrics"]["memory"] = 110
    cli.save("latest", data)
    assert dashboard(tmp_path / "published").test_client().get("/").status_code == 503

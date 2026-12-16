import subprocess
from datetime import UTC, datetime, timedelta

import pytest
import yaml

from apps.dashboard.app import create_app
from infralab import checks, cli, engine


def test_boundaries():
    data = yaml.safe_load((engine.ROOT / "compose.yaml").read_text())
    services = data["services"]
    assert {port for s in services.values() for port in s.get("ports", [])} == {
        "127.0.0.1:8080:80",
        "127.0.0.1:8181:81",
        "127.0.0.1:3001:3001",
    }
    assert services["website"]["networks"] == ["public_app"]
    assert services["portal"]["networks"] == ["private_app"]
    assert services["backup"]["network_mode"] == "none"
    assert "docker.sock" not in str(data)
    assert all(not s.get("privileged") for s in services.values())


def test_down(monkeypatch):
    monkeypatch.setenv("DOCKER_HOST", "unix:///var/run/docker.sock")
    monkeypatch.delenv("DOCKER_CONTEXT", raising=False)

    def run(args, **kwargs):
        if args[1] == "ps":
            return subprocess.CompletedProcess(args, 0, "", "")
        assert args == [
            "docker",
            "compose",
            "-p",
            "infralab",
            "-f",
            "compose.yaml",
            "down",
        ]
        assert kwargs["timeout"] > 0 and not kwargs.get("shell")
        return subprocess.CompletedProcess(args, 0, "", "")

    monkeypatch.setattr(subprocess, "run", run)
    assert cli.main(["down"]) == 0
    with pytest.raises(SystemExit):
        cli.main(["demo", "portal"])


def test_missing_engine(monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "REPORTS", tmp_path)

    def missing(*args, **kwargs):
        raise FileNotFoundError

    monkeypatch.setattr(subprocess, "run", missing)
    assert cli.main(["status"]) == 1
    assert cli.main(["report"]) == 0
    raw = (tmp_path / "published/latest.json").read_text()
    assert "services unavailable" in raw and "password" not in raw
    assert cli.main(["test"]) == 1
    assert cli.report()["test"]["outcome"] == "failed"


def test_dashboard(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "REPORTS", tmp_path)
    monkeypatch.setattr(cli, "status", dict)
    monkeypatch.setattr(cli, "network", dict)
    client = create_app(tmp_path / "published").test_client()
    assert b"No report yet" in client.get("/").data
    assert client.post("/").status_code == 405
    assert client.get("/static/style.css").status_code == 200
    data = cli.report()
    assert b"Host overview" in client.get("/").data
    data["time"] = (datetime.now(UTC) - timedelta(hours=1)).isoformat()
    cli.save("latest", data)
    assert b"Stale report" in client.get("/").data
    (tmp_path / "published/latest.json").write_text("broken")
    assert client.get("/").status_code == 503


def test_demo(monkeypatch):
    calls = []
    monkeypatch.setattr(checks, "compose", lambda *args: calls.append(args))
    observations = iter([(200, True), (502, False), (200, True)])
    monkeypatch.setattr(checks, "website", lambda: next(observations))
    assert checks.demo("outage", cli.now)["http"] == 502
    assert checks.demo("recover", cli.now)["http"] == 200
    assert calls == [("stop", "website"), ("start", "website")]


def test_foreign_checkout(monkeypatch):
    monkeypatch.setenv("DOCKER_HOST", "unix:///var/run/docker.sock")
    monkeypatch.delenv("DOCKER_CONTEXT", raising=False)

    def inspect(*args, **kwargs):
        assert args[0] == "ps"
        return "/elsewhere"

    monkeypatch.setattr(engine, "docker", inspect)
    with pytest.raises(RuntimeError, match="another checkout"):
        engine.compose("down")

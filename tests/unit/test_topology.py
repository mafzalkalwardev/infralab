import errno
import json
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest

from infralab import checks, cli, engine, probe, topology


def test_runtime_checks_real_bindings_format(monkeypatch):
    def inspect(*args):
        service = args[-1]
        networks = {
            f"infralab_{zone}": {"IPAddress": "172.18.0.3"}
            for zone in topology.MEMBERSHIP[service]
        }
        return json.dumps(networks) + "\n" + json.dumps(ports.get(service, {}))

    ports = {
        "proxy": {
            "80/tcp": [{"HostIp": "127.0.0.1", "HostPort": "8080"}],
            "81/tcp": [{"HostIp": "127.0.0.1", "HostPort": "8181"}],
            "443/tcp": None,
        },
        "kuma": {"3001/tcp": [{"HostIp": "127.0.0.1", "HostPort": "3001"}]},
        "website": {"80/tcp": None},
    }
    monkeypatch.setattr(topology, "compose", lambda *args: args[-1])
    monkeypatch.setattr(topology, "docker", inspect)
    assert topology.runtime()["website"] == {"public_app": "172.18.0.3"}
    ports["website"]["8000/tcp"] = [{"HostIp": "127.0.0.1", "HostPort": "8000"}]
    with pytest.raises(RuntimeError, match="port binding for website"):
        topology.runtime()
    del ports["website"]
    ports["proxy"]["81/tcp"][0]["HostIp"] = "0.0.0.0"
    with pytest.raises(RuntimeError, match="port binding for proxy"):
        topology.runtime()


def test_up_stops_before_build_on_bad_model(monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "REPORTS", tmp_path)
    monkeypatch.setattr(topology, "compose", lambda *args: '{"services":{}}')
    monkeypatch.setattr(
        cli, "compose", lambda *args, **kw: pytest.fail("started deployment")
    )
    assert cli.main(["up"]) == 1


def test_standalone_only_for_config_and_version(monkeypatch):
    monkeypatch.setattr(
        engine.shutil,
        "which",
        lambda tool: "docker-compose" if tool == "docker-compose" else None,
    )
    commands = []

    def run(command, **kwargs):
        commands.append(command[0])
        return engine.subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(engine.subprocess, "run", run)
    engine.compose("version", "--short")
    engine.compose("--profile", "jobs", "config", "--format", "json")
    engine.docker("compose", "up", "--help")
    engine.docker("compose", "ps")
    assert commands == ["docker-compose", "docker-compose", "docker-compose", "docker"]


def test_probe_requires_real_control_and_rejects_any_tcp_connection(monkeypatch):
    class Handler(BaseHTTPRequestHandler):
        status = 200

        def do_GET(self):
            self.send_response(self.status)
            self.end_headers()

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        port = server.server_port
        try:
            assert probe.probe("127.0.0.1", "127.0.0.1", port) == "reachable"
            original = socket.create_connection

            def connect(addr, *args, **kwargs):
                if addr[0] == "remote":
                    raise OSError(next(errors), "probe")
                return original(addr, *args, **kwargs)

            monkeypatch.setattr(socket, "create_connection", connect)
            errors = iter((errno.EHOSTUNREACH, errno.ENETUNREACH, errno.ECONNREFUSED))
            for _ in range(2):
                assert probe.probe("127.0.0.1", "remote", port) == "unreachable"
            with pytest.raises(ConnectionRefusedError):
                probe.probe("127.0.0.1", "remote", port)
            Handler.status = 403
            with pytest.raises(RuntimeError, match="Positive control"):
                probe.probe("127.0.0.1", "remote", port)
        finally:
            server.shutdown()
            thread.join(timeout=5)


def test_isolation_both_directions(monkeypatch):
    monkeypatch.setattr(
        checks,
        "runtime",
        lambda: {
            "website": {"public_app": "172.18.0.2"},
            "portal": {"private_app": "172.19.0.2"},
        },
    )
    monkeypatch.setattr(checks, "compose", lambda *args: "portal-id")
    observed = []

    def docker(*args, **kwargs):
        if args[0] == "inspect":
            return "image-id"
        assert "--rm" in args and "--read-only" in args
        observed.append(args[-2:])
        return outcome

    monkeypatch.setattr(checks, "docker", docker)
    outcome = "timeout"
    assert len(checks.isolation()) == 2
    assert observed == [("172.18.0.2", "172.19.0.2"), ("172.19.0.2", "172.18.0.2")]
    outcome = "reachable"
    with pytest.raises(RuntimeError, match="Isolation failed"):
        checks.isolation()

"""Optional native routing rehearsal. Does not exercise NPM or Docker DNS."""

import json
import os
import shutil
import socket
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from threading import Thread

import pytest
import requests
from werkzeug.serving import make_server

from apps.dashboard.app import create_app as dashboard
from apps.portal.app import create_app as portal
from infralab import checks, cli
from infralab.engine import ROOT


@contextmanager
def serve(app):
    server = make_server("127.0.0.1", 0, app)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server.server_port
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()


def configure(folder, mime, office, admin):
    (folder / "logs").mkdir()
    site = ROOT / "apps" / "website"
    shutil.copytree(site / "html", folder / "html")
    shutil.copyfile(mime, folder / "mime.types")
    with socket.socket() as origin, socket.socket() as proxy:
        origin.bind(("127.0.0.1", 0))
        proxy.bind(("127.0.0.1", 0))
        backend = origin.getsockname()[1]
        front = proxy.getsockname()[1]
    # Adapt container-only paths and binding, keep the actual origin directives.
    config = (site / "nginx.conf").read_text()
    config = (
        config.replace("/etc/nginx/mime.types", "mime.types")
        .replace("/tmp/", "logs/")
        .replace("/dev/stderr", "logs/error.log")
        .replace("/usr/share/nginx/html", "html")
    )
    config = config.replace("listen 8000;", f"listen 127.0.0.1:{backend};")
    (folder / "website.conf").write_text(config)
    config = """
        worker_processes 1;
        pid logs/proxy.pid;
        error_log logs/proxy.log;
        events { worker_connections 128; }
        http {
            access_log off;
            client_body_temp_path logs/proxy-client;
            proxy_temp_path logs/proxy-cache;
            fastcgi_temp_path logs/proxy-fastcgi;
            uwsgi_temp_path logs/proxy-uwsgi;
            scgi_temp_path logs/proxy-scgi;
    """

    config += f"server {{ listen 127.0.0.1:{front} default_server; return 404; }}\n"
    for host, port in (("office", office), ("admin", admin), ("public", backend)):
        config += f"""
        server {{
            listen 127.0.0.1:{front};
            server_name {host}.infralab.test;
            location / {{
                proxy_set_header Host $host;
                proxy_pass http://127.0.0.1:{port};
            }}
        }}
        """
    (folder / "nginx.conf").write_text(config + "}\n")
    return front


@pytest.mark.skipif(
    not os.getenv("INFRALAB_NGINX"), reason="requires local Nginx binary"
)
def test_native_routes(tmp_path, monkeypatch, record_property):
    binary = Path(os.environ["INFRALAB_NGINX"]).resolve(strict=True)
    mime = Path(os.environ.get("INFRALAB_MIME", binary.parent / "conf/mime.types"))
    monkeypatch.setenv("COOKIE_SECURE", "0")
    monkeypatch.setattr(
        checks, "compose", lambda *args: (tmp_path / "demo.json").read_text()
    )
    with (
        serve(portal(tmp_path, tmp_path)) as office,
        serve(dashboard(tmp_path)) as admin,
    ):
        front = configure(tmp_path, mime, office, admin)
        monkeypatch.setattr(checks, "ORIGIN", f"http://127.0.0.1:{front}")
        args = [
            str(binary),
            "-p",
            tmp_path.as_posix() + "/",
            "-c",
            "nginx.conf",
            "-g",
            "daemon off; master_process off;",
        ]
        origin_args = [
            "website.conf" if value == "nginx.conf" else value for value in args
        ]
        for command in (origin_args, args):
            subprocess.run([*command, "-t"], cwd=tmp_path, check=True, timeout=10)
        process = subprocess.Popen(args, cwd=tmp_path)
        origin = None

        def control(action, service):
            nonlocal origin
            assert service == "website"
            if action == "stop":
                assert origin.poll() is None
                origin.terminate()
                origin.wait(timeout=10)
            else:
                assert action == "start" and (
                    origin is None or origin.poll() is not None
                )
                origin = subprocess.Popen(origin_args, cwd=tmp_path)

        try:
            control("start", "website")
            for _ in range(50):
                assert process.poll() is None, (tmp_path / "logs/proxy.log").read_text()
                try:
                    if checks.website() == (200, True):
                        break
                except requests.ConnectionError:
                    pass
                time.sleep(0.1)
            else:
                pytest.fail("Native proxy failed to start")
            with requests.Session() as client:
                assert checks.request(client, "unknown").status_code == 404
                assert checks.request(client, "public", "/health").text == "ok"
                assert (
                    checks.request(client, "public", "/site.css")
                    .headers["Content-Type"]
                    .startswith("text/css")
                )
                assert (
                    checks.request(client, "public", "/documents/2").status_code == 404
                )
                for name in ("office", "admin"):
                    assert (
                        checks.request(client, name, "/health").json()["service"]
                        == name
                    )
                assert "Host overview" in checks.request(client, "admin").text
            checks.authorize()
            monkeypatch.setattr(checks, "compose", control)
            with requests.Session() as client:
                for action, expected in (("outage", 502), ("recover", 200)):
                    result = checks.demo(action, cli.now)
                    assert result["http"] == expected
                    result["office_http"] = checks.request(
                        client, "office", "/health"
                    ).status_code
                    assert result["office_http"] == 200
                    record_property(action, json.dumps(result))
        finally:
            for child in (origin, process):
                if child is not None and child.poll() is None:
                    child.terminate()
                    child.wait(timeout=10)

import json
import re
import sqlite3

from apps.portal.app import create_app


def test_browser_flow(tmp_path):
    client = create_app(tmp_path, tmp_path).test_client()
    page = client.get("/login")
    token = re.search('name="csrf" value="([a-f0-9]+)"', page.text)[1]
    assert (
        client.post("/login", data={"csrf": token, "name": "admin"}).status_code == 401
    )
    password = json.loads((tmp_path / "demo.json").read_text())["admin"]
    assert password not in (tmp_path / "session").read_text()
    assert (
        client.post(
            "/login",
            data={"csrf": token, "name": "admin", "password": password},
            follow_redirects=True,
        ).status_code
        == 200
    )
    assert b"signed in" in client.get("/audit").data
    with sqlite3.connect(tmp_path / "portal.db") as db:
        db.execute("UPDATE documents SET filename='../demo.json' WHERE id=1")
    assert client.get("/documents/1").status_code == 404
    assert client.get("/documents/99").status_code == 404
    assert client.get("/static/style.css").status_code == 200
    assert create_app(tmp_path, tmp_path).test_client().get("/").status_code == 401


def test_http_policy(tmp_path, monkeypatch):
    from threading import Thread

    from werkzeug.serving import make_server

    from infralab import checks

    monkeypatch.setenv("COOKIE_SECURE", "0")
    server = make_server("127.0.0.1", 0, create_app(tmp_path, tmp_path))
    monkeypatch.setattr(checks, "ORIGIN", f"http://127.0.0.1:{server.server_port}")
    monkeypatch.setattr(
        checks, "compose", lambda *args: (tmp_path / "demo.json").read_text()
    )
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        checks.authorize()
    finally:
        server.shutdown()
        thread.join()
        server.server_close()

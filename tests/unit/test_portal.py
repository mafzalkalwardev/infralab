import json

import pytest

from apps.portal.app import create_app


@pytest.mark.parametrize(
    "role,expected",
    [("hr", [200, 200, 403]), ("finance", [200, 403, 200]), ("admin", [200] * 3)],
)
def test_policy(tmp_path, role, expected, monkeypatch):
    monkeypatch.setenv("COOKIE_SECURE", "0")
    app = create_app(tmp_path, tmp_path)
    client = app.test_client()
    assert client.get("/health").json == {"status": "ok", "service": "office"}
    assert client.get("/documents/2").status_code == 401
    assert client.get("/static/hr.txt").status_code == 404
    assert client.post("/login").status_code == 400
    with client.session_transaction() as state:
        state["csrf"] = "test"
    password = json.loads((tmp_path / "demo.json").read_text())[role]
    answer = client.post("/login", data=dict(name=role, password=password, csrf="test"))
    assert answer.status_code == 302
    assert "HttpOnly" in answer.headers["Set-Cookie"]
    assert [client.get(f"/documents/{n}").status_code for n in range(1, 4)] == expected
    if role != "admin":
        assert client.get("/audit").status_code == 403
    assert client.post("/logout", data={"csrf": "test"}).status_code == 400
    with client.session_transaction() as state:
        token = state["csrf"]
    assert client.post("/logout", data={"csrf": token}).status_code == 302
    assert client.get("/").status_code == 401

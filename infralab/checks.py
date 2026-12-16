import json
import re
import time
from pathlib import Path

import requests

from .engine import PREFIX, SERVICES, compose, docker, status
from .topology import runtime

ORIGIN = "http://127.0.0.1:8080"


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def request(session, host, path="/", data=None):
    session.trust_env = False
    return session.request(
        "POST" if data else "GET",
        ORIGIN + path,
        headers={"Host": host + ".infralab.test"},
        data=data,
        timeout=5,
        allow_redirects=False,
    )


def website():
    with requests.Session() as client:
        response = request(client, "public")
        return response.status_code, "Northline Survey" in response.text


def smoke():
    rows = status()
    for service in SERVICES:
        row = rows.get(service, {})
        require(
            row.get("State") == "running"
            and row.get("Health") in ("", None, "healthy"),
            service + " unavailable",
        )
    runtime()
    require(website() == (200, True), "Public route failed")
    with requests.Session() as client:
        for name in ("office", "admin"):
            res = request(client, name, "/health")
            require(
                res.status_code == 200 and res.json()["service"] == name,
                name + " route failed",
            )


def form_token(response):
    token = re.search('name="csrf" value="([a-f0-9]+)"', response.text)
    require(response.status_code == 200 and token, "Missing CSRF form")
    return token[1]


def authorize():
    raw = compose("exec", "-T", "portal", "cat", "/keys/demo.json")
    users = json.loads(raw)
    for name, expected in [
        ("hr", [200, 200, 403]),
        ("finance", [200, 403, 200]),
        ("admin", [200] * 3),
    ]:
        with requests.Session() as client:
            require(
                request(client, "office", "/documents/2").status_code == 401,
                "Anonymous access",
            )
            page = request(client, "office", "/login")
            token = form_token(page)
            response = request(
                client,
                "office",
                "/login",
                dict(name=name, password=users[name], csrf=token),
            )
            require(response.status_code == 302, "Login failed")
            codes = [
                request(client, "office", f"/documents/{i}").status_code
                for i in (1, 2, 3)
            ]
            require(codes == expected, "Document policy mismatch")
            require(
                request(client, "office", "/audit").status_code
                == (200 if name == "admin" else 403),
                "Audit policy mismatch",
            )
            logout_token = form_token(request(client, "office"))
            require(
                request(client, "office", "/logout", {"csrf": logout_token}).status_code
                == 302,
                "Logout failed",
            )
            require(
                request(client, "office").status_code == 401,
                "Session still active after logout",
            )


def isolation():
    addresses = runtime()
    image = docker(
        "inspect",
        "--type",
        "container",
        "--format",
        "{{.Image}}",
        compose("ps", "-q", "portal"),
    )
    code = Path(__file__).with_name("probe.py").read_text(encoding="utf-8")
    results = {}
    for zone, own, other in [
        ("public_app", "website", "portal"),
        ("private_app", "portal", "website"),
    ]:
        other_zone = "private_app" if zone == "public_app" else "public_app"
        local = addresses[own][zone]
        remote = addresses[other][other_zone]
        require(local != remote, "Unexpected shared IP")
        output = docker(
            "run",
            "--rm",
            "--pull=never",
            "--network",
            PREFIX + zone,
            "--read-only",
            "--cap-drop",
            "ALL",
            "--security-opt",
            "no-new-privileges",
            "--entrypoint",
            "python",
            image,
            "-I",
            "-B",
            "-c",
            code,
            local,
            remote,
            timeout=25,
        )
        require(
            output in ("timeout", "unreachable"),
            f"Isolation failed from {zone} to {other}",
        )
        results[zone] = {"control_http": 200, "cross_zone_tcp": output}
    return results


def demo(action, now):
    require(action in ("outage", "recover"), "Unknown demo")
    outage = action == "outage"
    if outage:
        require(website() == (200, True), "Verify public route before outage")
    start = now()
    try:
        compose("stop" if outage else "start", "website")
        return observe(action, start, now(), now)
    except (RuntimeError, requests.RequestException, KeyboardInterrupt):
        if outage:
            compose("start", "website")
        raise


def observe(action, start, completed, now):
    outage = action == "outage"
    for _ in range(20):
        try:
            code, matched = website()
        except requests.RequestException:
            time.sleep(1)
            continue
        if (outage and code in (502, 503, 504)) or (
            not outage and code == 200 and matched
        ):
            return dict(
                action=action,
                requested=start,
                command_completed=completed,
                observed=now(),
                http=code,
                source="CLI HTTP",
            )
        time.sleep(1)
    raise RuntimeError(
        "Expected HTTP transition missing. Run demo recover and inspect proxy."
    )

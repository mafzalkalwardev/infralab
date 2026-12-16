import hashlib
import json
import os
import secrets
import sqlite3
import time
from contextlib import closing
from datetime import timedelta
from pathlib import Path

from flask import (
    Flask,
    abort,
    g,
    redirect,
    render_template,
    request,
    send_file,
    session,
)
from werkzeug.security import check_password_hash, generate_password_hash

ROLES = ("hr", "finance", "admin")


def initialize(data, keys):
    file = keys / "demo.json"
    if not file.exists():
        if (data / "portal.db").exists():
            raise RuntimeError("Recover the original portal keys before restarting")
        with file.open("x") as output:
            file.chmod(0o600)
            json.dump({name: secrets.token_urlsafe(24) for name in ROLES}, output)
    credentials = json.loads(file.read_text())
    if set(credentials) != set(ROLES) or any(
        not isinstance(v, str) or len(v) < 24 for v in credentials.values()
    ):
        raise RuntimeError("Recover valid demo credentials")
    with closing(sqlite3.connect(data / "portal.db")) as db, db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (name TEXT PRIMARY KEY, role TEXT NOT NULL, digest TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS documents (id INTEGER PRIMARY KEY, department TEXT, filename TEXT);
        CREATE TABLE IF NOT EXISTS audit_logs (time TEXT DEFAULT CURRENT_TIMESTAMP, actor TEXT, event TEXT);
        CREATE TABLE IF NOT EXISTS sessions (digest TEXT PRIMARY KEY, actor TEXT NOT NULL, expires INTEGER NOT NULL);
        """)
        users = dict(db.execute("SELECT name,digest FROM users"))
        if not users:
            folder = data / "documents"
            if (
                folder.is_symlink()
                or (folder.exists() and any(folder.iterdir()))
                or db.execute("SELECT 1 FROM documents LIMIT 1").fetchone()
            ):
                raise RuntimeError(
                    "Existing documents without accounts. Restore matching data before startup."
                )
            folder.mkdir(exist_ok=True)
            for name in ROLES:
                db.execute(
                    "INSERT INTO users VALUES (?,?,?)",
                    (name, name, generate_password_hash(credentials[name])),
                )
            for i, role in enumerate(("company", "hr", "finance"), 1):
                name = role + ".txt"
                with (folder / name).open("xb") as target:
                    target.write(
                        (Path(__file__).parent / "fixtures" / name).read_bytes()
                    )
                db.execute("INSERT INTO documents VALUES (?,?,?)", (i, role, name))
        elif any(
            name not in users or not check_password_hash(users[name], password)
            for name, password in credentials.items()
        ):
            raise RuntimeError("Portal accounts do not match the mounted keys")
    secret = keys / "session"
    if not secret.exists():
        with secret.open("x") as out:
            secret.chmod(0o600)
            out.write(secrets.token_hex(32))
    material = secret.read_text()
    if len(material) != 64:
        raise RuntimeError("Invalid signing key")
    return material


def create_app(data=Path("/data"), keys=Path("/keys")):
    if os.getenv("COOKIE_SECURE", "0") not in ("0", "1"):
        raise RuntimeError("COOKIE_SECURE must be 0 or 1")
    app = Flask(__name__, static_folder="../shared", static_url_path="/static")
    app.config.update(
        SECRET_KEY=initialize(data, keys),
        SESSION_COOKIE_NAME="office_session",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE") == "1",
        SESSION_REFRESH_EACH_REQUEST=False,
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
        MAX_CONTENT_LENGTH=4096,
    )

    @app.before_request
    def identify():
        if request.method == "POST" and (
            not session.get("csrf")
            or not secrets.compare_digest(
                session.get("csrf", "").encode(), request.form.get("csrf", "-").encode()
            )
        ):
            abort(400)
        g.db = sqlite3.connect(
            (data / "portal.db").resolve().as_uri() + "?mode=rw", uri=True
        )
        g.db.row_factory = sqlite3.Row
        g.sid = hashlib.sha256(session.get("sid", "").encode()).hexdigest()
        g.user = g.db.execute(
            "SELECT name,role FROM users JOIN sessions ON actor=name WHERE sessions.digest=? AND expires>?",
            (g.sid, int(time.time())),
        ).fetchone()
        if g.user and g.user["role"] not in ROLES:
            g.user = None
        if (
            request.endpoint
            and request.endpoint not in ("health", "static", "login")
            and not g.user
        ):
            abort(401)

    @app.teardown_request
    def close(error):
        if "db" in g:
            g.db.close()

    @app.after_request
    def protect(response):
        response.headers.update(
            {
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
                "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'",
            }
        )
        return response

    def record(event):
        with g.db:
            g.db.execute(
                "INSERT INTO audit_logs(actor,event) VALUES (?,?)",
                (g.user["name"] if g.user else "anonymous", event),
            )

    @app.get("/health")
    def health():
        g.db.execute("SELECT 1 FROM users LIMIT 1")
        return {"status": "ok", "service": "office"}

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            user = g.db.execute(
                "SELECT * FROM users WHERE name=?", (request.form.get("name"),)
            ).fetchone()
            if (
                user
                and user["role"] in ROLES
                and check_password_hash(
                    user["digest"], request.form.get("password", "")
                )
            ):
                session.clear()
                session.permanent = True
                sid = secrets.token_hex(32)
                session.update(sid=sid, csrf=secrets.token_hex(32))
                now = int(time.time())
                with g.db:
                    g.db.execute(
                        "DELETE FROM sessions WHERE digest=? OR expires<=?",
                        (g.sid, now),
                    )
                    g.db.execute(
                        "INSERT INTO sessions VALUES (?,?,?)",
                        (
                            hashlib.sha256(sid.encode()).hexdigest(),
                            user["name"],
                            now + int(app.permanent_session_lifetime.total_seconds()),
                        ),
                    )
                g.user = user
                record("signed in")
                return redirect("/")
            record("login failed")
            return render_template("office.html", login=True, error=True), 401
        session.setdefault("csrf", secrets.token_hex(32))
        return render_template("office.html", login=True)

    @app.post("/logout")
    def logout():
        with g.db:
            g.db.execute("DELETE FROM sessions WHERE digest=?", (g.sid,))
        record("signed out")
        session.clear()
        return redirect("/login")

    def allowed(doc):
        return g.user["role"] == "admin" or doc["department"] in (
            "company",
            g.user["role"],
        )

    @app.get("/")
    def home():
        docs = [
            row
            for row in g.db.execute("SELECT * FROM documents ORDER BY id")
            if allowed(row)
        ]
        return render_template("office.html", docs=docs)

    @app.get("/documents/<string:identifier>")
    def download(identifier):
        if (
            not identifier.isascii()
            or not identifier.isdecimal()
            or len(identifier) > 19
        ):
            abort(404)
        number = int(identifier)
        if number > 2**63 - 1:
            abort(404)
        doc = g.db.execute("SELECT * FROM documents WHERE id=?", (number,)).fetchone()
        if not doc:
            abort(404)
        if not allowed(doc):
            record(f"denied document {number}")
            abort(403)
        folder = data / "documents"
        if (
            doc["department"] not in ("hr", "company", "finance")
            or doc["filename"] != doc["department"] + ".txt"
        ):
            abort(404)
        path = folder / doc["filename"]
        if folder.is_symlink() or path.is_symlink() or not path.is_file():
            abort(404)
        record(f"downloaded document {number}")
        return send_file(path, as_attachment=True)

    @app.get("/audit")
    def audit():
        if g.user["role"] != "admin":
            abort(403)
        rows = g.db.execute(
            "SELECT * FROM audit_logs ORDER BY rowid DESC LIMIT 100"
        ).fetchall()
        return render_template("office.html", events=rows)

    return app

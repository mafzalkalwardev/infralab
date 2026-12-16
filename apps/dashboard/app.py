import json
from datetime import UTC, datetime
from pathlib import Path

from flask import Flask, render_template
from jinja2 import UndefinedError


def create_app(folder=Path("/reports")):
    app = Flask(__name__, static_folder="../shared", static_url_path="/static")

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "admin"}

    @app.get("/")
    def home():
        try:
            data = json.loads((folder / "latest.json").read_text(encoding="utf-8"))
            if not isinstance(data["activity"], list) or not isinstance(
                data["errors"], list
            ):
                raise ValueError("Invalid report")
            for key in ("cpu", "memory", "disk"):
                if not 0 <= data["metrics"][key] <= 100:
                    raise ValueError("Invalid measurement")
            if (
                not isinstance(data["metrics"]["platform"], str)
                or data["metrics"]["uptime_seconds"] < 0
            ):
                raise ValueError("Invalid host")
            age = (
                datetime.now(UTC) - datetime.fromisoformat(data["time"])
            ).total_seconds()
            return render_template("overview.html", r=data, stale=age > 300 or age < 0)
        except FileNotFoundError:
            return render_template("overview.html", error="No report yet.")
        except (
            ValueError,
            TypeError,
            KeyError,
            OSError,
            AttributeError,
            UndefinedError,
            RecursionError,
            OverflowError,
        ):
            return render_template("overview.html", error="Report unreadable."), 503

    @app.after_request
    def headers(response):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; frame-ancestors 'none'"
        )
        response.headers["Cache-Control"] = "no-store"
        return response

    return app

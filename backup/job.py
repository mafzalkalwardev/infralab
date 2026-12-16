"""Offline worker. Only the SQLite backup API reads the active database."""

import hashlib
import json
import os
import re
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from datetime import datetime
from pathlib import Path

DOCUMENTS = {
    1: ("company", "company.txt"),
    2: ("hr", "hr.txt"),
    3: ("finance", "finance.txt"),
}


def check_database(db):
    if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
        raise ValueError("SQLite integrity failed")
    rows = {
        i: (department, name)
        for i, department, name in db.execute(
            "SELECT id, department,filename FROM documents"
        )
    }
    if rows != DOCUMENTS or {
        row[0] for row in db.execute("SELECT name FROM users")
    } != {"hr", "finance", "admin"}:
        raise ValueError("Unexpected portal inventory")
    db.execute("SELECT time,actor,event FROM audit_logs LIMIT 1")


def hashes(folder):
    result = {}
    for p in sorted(folder.rglob("*")):
        if p.is_symlink():
            raise ValueError("Unexpected symbolic link")
        if p.is_file() and p != folder / "manifest.json":
            with p.open("rb") as f:
                result[p.relative_to(folder).as_posix()] = hashlib.file_digest(
                    f, "sha256"
                ).hexdigest()
    return result


def stage(source, folder):
    documents = source / "documents"
    if (
        (source / "portal.db").is_symlink()
        or documents.is_symlink()
        or not documents.is_dir()
    ):
        raise ValueError("Invalid source paths")
    if {f.name for f in documents.iterdir()} != {
        name for _, name in DOCUMENTS.values()
    }:
        raise ValueError("Incomplete or unexpected document inventory")
    folder.mkdir()
    with (
        closing(
            sqlite3.connect(
                (source / "portal.db").resolve().as_uri() + "?mode=ro", uri=True
            )
        ) as live,
        closing(sqlite3.connect(folder / "portal.db")) as dest,
    ):
        live.backup(dest)
        check_database(dest)
        # Session revocation must survive a rollback to an older application database.
        with dest:
            dest.execute("DELETE FROM sessions")
    (folder / "documents").mkdir()
    for _, name in DOCUMENTS.values():
        src = documents / name
        if src.is_symlink() or not src.is_file():
            raise ValueError("Invalid document type")
        shutil.copyfile(src, folder / "documents" / name)
    manifest = hashes(folder)
    (folder / "manifest.json").write_text(json.dumps(manifest))
    return manifest


def verify(folder):
    expected = json.loads((folder / "manifest.json").read_text())
    if hashes(folder) != expected or set(expected) != {
        "portal.db",
        *("documents/" + name for _, name in DOCUMENTS.values()),
    }:
        raise ValueError("SHA-256 verification failed")
    with closing(sqlite3.connect(folder / "portal.db")) as db:
        check_database(db)
    return len(expected)


def execute(
    action, source=Path("/source"), repo=Path("/repository"), key=Path("/keys/password")
):
    if action not in ("backup", "restore-test", "snapshots", "check"):
        raise ValueError("Unknown backup action")
    if action == "backup" and not (repo / "config").exists() and not key.exists():
        with key.open("x") as f:
            key.chmod(0o600)
            f.write(secrets.token_urlsafe(48))
    if key.is_symlink() or not key.is_file() or not key.read_text().strip():
        raise ValueError("Restore the repository key first")

    def run(*args, cwd=None):
        return subprocess.run(
            [
                "restic",
                "--no-cache",
                "-r",
                str(repo.resolve()),
                "--password-file",
                str(key.resolve()),
                *args,
            ],
            cwd=cwd,
            capture_output=True,
            check=True,
            timeout=240,
            text=True,
        ).stdout

    with tempfile.TemporaryDirectory() as scratch:
        work = Path(scratch)
        if action == "backup":
            if not (repo / "config").exists():
                run("init")
            manifest = stage(source, work / "payload")
            output = run(
                "backup",
                "--json",
                "--host",
                "infralab",
                "--tag",
                "portal",
                "payload",
                cwd=work,
            )
            summaries = [
                item
                for item in map(json.loads, output.splitlines())
                if item.get("message_type") == "summary"
            ]
            if len(summaries) != 1 or not re.fullmatch(
                "[0-9a-f]{64}", summaries[0].get("snapshot_id", "")
            ):
                raise ValueError("Restic did not confirm a snapshot")
            created = summaries[0]["snapshot_id"]
        snapshots = json.loads(
            run("snapshots", "--tag", "portal", "--host", "infralab", "--json")
        )
        ids = [
            s["id"]
            for s in sorted(snapshots, key=lambda s: datetime.fromisoformat(s["time"]))
        ]
        if action == "snapshots":
            return {"snapshots": ids}
        if not ids:
            raise ValueError("No portal snapshots")
        result = {"snapshot": ids[-1]}
        if action in ("restore-test", "check"):
            run("check", "--read-data")
            result["integrity"] = "passed"
        if action == "restore-test":
            dest = work / "restore"
            run("restore", ids[-1], "--target", str(dest))
            [file] = list(dest.rglob("manifest.json"))
            result["sha256_verified"] = verify(file.parent)
        if action == "backup":
            if created not in ids:
                raise ValueError("Snapshot absent from repository")
            result.update(snapshot=created, files=len(manifest))
        return result


if __name__ == "__main__":
    os.umask(0o077)
    try:
        print(json.dumps(execute(sys.argv[1])))
    except (ValueError, sqlite3.Error, OSError, subprocess.TimeoutExpired) as exc:
        sys.exit(
            f"Backup worker failed ({type(exc).__name__}). Check the source, keys and repository."
        )
    except subprocess.CalledProcessError as exc:
        sys.exit(
            f"Restic failed (exit {exc.returncode}). Check repository, key and lock status."
        )

import shutil

import pytest

from apps.portal.app import create_app
from backup.job import execute, stage, verify


def test_manifest(tmp_path):
    create_app(tmp_path, tmp_path)
    target = tmp_path / "copy"
    stage(tmp_path, target)
    assert verify(target) == 4
    (target / "documents/hr.txt").write_text("changed")
    with pytest.raises(ValueError, match="SHA-256"):
        verify(target)


@pytest.mark.skipif(not shutil.which("restic"), reason="requires real Restic")
def test_real_restic(tmp_path):
    create_app(tmp_path, tmp_path)
    repo = tmp_path / "repo"
    repo.mkdir()
    args = tmp_path, repo, tmp_path / "password"
    first = execute("backup", *args)
    assert first["snapshot"] in execute("snapshots", *args)["snapshots"]
    doc = tmp_path / "documents/hr.txt"
    doc.write_text("changed after snapshot")
    assert execute("restore-test", *args)["sha256_verified"] == 4
    assert doc.read_text() == "changed after snapshot"

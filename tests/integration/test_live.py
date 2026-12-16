"""Opt in on a dedicated host only, after configuring proxy routes."""

import os

import pytest

from infralab import checks, cli, engine


@pytest.mark.skipif(
    os.environ.get("INFRALAB_LIVE") != "1", reason="requires preconfigured Docker lab"
)
def test_live():
    checks.smoke()
    checks.authorize()
    checks.isolation()
    snapshot = cli.job("backup")["snapshot"]
    assert cli.job("restore-test")["snapshot"] == snapshot


@pytest.mark.skipif(
    os.environ.get("INFRALAB_RESTART") != "1", reason="explicit downtime opt-in"
)
def test_persistence():
    checks.smoke()
    before = engine.compose(
        "exec", "-T", "portal", "sha256sum", "/keys/demo.json", "/data/portal.db"
    )
    snapshot = cli.job("backup")["snapshot"]
    engine.compose("down", timeout=180)
    cli.up(cached=True)
    after = engine.compose(
        "exec", "-T", "portal", "sha256sum", "/keys/demo.json", "/data/portal.db"
    )
    if before != after:
        pytest.fail("Portal data changed across restart")
    assert snapshot in cli.job("snapshots")["snapshots"]
    checks.smoke()
    checks.authorize()

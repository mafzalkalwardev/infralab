"""Check the actual rendered Compose model. No daemon or running services needed."""

import json
import shutil

import pytest

from infralab import topology


@pytest.mark.skipif(
    not (shutil.which("docker") or shutil.which("docker-compose")),
    reason="requires Compose CLI",
)
def test_rendered_model(monkeypatch):
    raw = topology.compose("--profile", "jobs", "config", "--format", "json")
    model = json.loads(raw)
    monkeypatch.setattr(topology, "compose", lambda *args: json.dumps(model))
    assert len(topology.validate_model()["services"]) == 6
    for service, change in [
        ("website", {"networks": {"private_app": {}}}),
        (
            "portal",
            {"ports": [{"published": "8000", "target": 8000, "host_ip": "127.0.0.1"}]},
        ),
        ("dashboard", {"volumes": []}),
        ("backup", {"network_mode": "bridge"}),
        ("backup", {"profiles": []}),
        ("proxy", {"privileged": True}),
        ("portal", {"read_only": False}),
        ("portal", {"environment": {"COOKIE_SECURE": "false"}}),
        ("website", {"cap_drop": []}),
        (
            "dashboard",
            {
                "volumes": model["services"]["dashboard"]["volumes"]
                + [
                    {
                        "type": "volume",
                        "source": "portal_keys",
                        "target": "/leak",
                        "read_only": True,
                    }
                ]
            },
        ),
    ]:
        model = json.loads(raw)
        model["services"][service].update(change)
        with pytest.raises(RuntimeError):
            topology.validate_model()
    model = json.loads(raw)
    model["volumes"]["portal_keys"]["name"] = "infralab_backup_keys"
    with pytest.raises(RuntimeError, match="volume configuration"):
        topology.validate_model()
    model = json.loads(raw)
    model["networks"]["private_app"]["internal"] = False
    with pytest.raises(RuntimeError, match="network configuration"):
        topology.validate_model()

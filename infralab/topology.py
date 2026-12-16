"""Verify the intended deployment before startup and actual bindings after it."""

import json
from ipaddress import IPv4Address

from .engine import PREFIX, ROOT, SERVICES, ZONES, compose, docker

MEMBERSHIP = {
    "website": {"public_app"},
    "portal": {"private_app"},
    "dashboard": {"edge"},
    "proxy": set(ZONES),
    "kuma": set(ZONES),
}
PUBLISHED = {
    "proxy": {("127.0.0.1", "8080", "80/tcp"), ("127.0.0.1", "8181", "81/tcp")},
    "kuma": {("127.0.0.1", "3001", "3001/tcp")},
}


def verify_service(name, networks, bindings):
    if set(networks) != MEMBERSHIP[name]:
        raise RuntimeError(f"Unexpected network membership for {name}")
    if set(bindings) != PUBLISHED.get(name, set()):
        raise RuntimeError(f"Unexpected port binding for {name}")


# (mount type, source, target, read-only). An extra mount can disclose keys
# even if all required targets are still present.
MOUNTS = {
    "portal": {
        ("volume", "portal_data", "/data", False),
        ("volume", "portal_keys", "/keys", False),
    },
    "backup": {
        ("volume", "portal_data", "/source", True),
        ("volume", "backup_keys", "/keys", False),
        ("volume", "repository", "/repository", False),
    },
    "proxy": {
        ("volume", "proxy_data", "/data", False),
        ("volume", "certificates", "/etc/letsencrypt", False),
    },
    "kuma": {("volume", "kuma_data", "/app/data", False)},
    "dashboard": {("bind", str(ROOT / "evidence" / "published"), "/reports", True)},
    "website": {
        ("bind", str(ROOT / "apps/website/html"), "/usr/share/nginx/html", True),
        ("bind", str(ROOT / "apps/website/nginx.conf"), "/etc/nginx/nginx.conf", True),
    },
}


def validate_model():
    """Read Compose's resolved model. Do not persist environment or build args."""
    model = json.loads(compose("--profile", "jobs", "config", "--format", "json"))
    services = model["services"]
    if set(services) != {*SERVICES, "backup"}:
        raise RuntimeError("Unexpected Compose service inventory")
    if set(model["networks"]) != set(ZONES):
        raise RuntimeError("Unexpected Compose network inventory")
    for name, network in model["networks"].items():
        if (
            network.get("name") != PREFIX + name
            or bool(network.get("internal")) != (name != "edge")
            or network.get("external")
            or network.get("driver", "bridge") != "bridge"
        ):
            raise RuntimeError(f"Unexpected network configuration for {name}")
    volumes = {
        source
        for spec in MOUNTS.values()
        for kind, source, _, _ in spec
        if kind == "volume"
    }
    if set(model["volumes"]) != volumes:
        raise RuntimeError("Unexpected volume inventory")
    for name, volume in model["volumes"].items():
        if (
            volume.get("name") != PREFIX + name
            or volume.get("external")
            or volume.get("driver_opts")
            or volume.get("driver", "local") != "local"
        ):
            raise RuntimeError(f"Unexpected volume configuration for {name}")
    if services["portal"]["environment"].get("COOKIE_SECURE") not in ("0", "1"):
        raise RuntimeError("COOKIE_SECURE must be 0 or 1")
    for name, service in services.items():
        if service.get("profiles", []) != (["jobs"] if name == "backup" else []):
            raise RuntimeError(f"Unexpected activation profile for {name}")
        mounts = {
            (m["type"], m.get("source"), m["target"], m.get("read_only", False))
            for m in service.get("volumes", [])
        }
        if mounts != MOUNTS[name] or any(
            service.get(k) for k in ("volumes_from", "configs", "secrets")
        ):
            raise RuntimeError(f"Unexpected storage access for {name}")
        if any(
            service.get(k) for k in ("privileged", "cap_add", "devices", "pid", "ipc")
        ):
            raise RuntimeError(f"Unsafe host access for {name}")
        if name in ("backup", "portal", "dashboard", "website"):
            if "ALL" not in service.get(
                "cap_drop", []
            ) or "no-new-privileges:true" not in service.get("security_opt", []):
                raise RuntimeError(f"Missing privilege restrictions for {name}")
            if name != "backup" and not service.get("read_only"):
                raise RuntimeError(f"Writable root filesystem for {name}")
        if name == "backup":
            if (
                service.get("network_mode") != "none"
                or service.get("ports")
                or service.get("networks")
            ):
                raise RuntimeError("Backup must remain offline")
            continue
        bindings = [
            (
                p.get("host_ip"),
                str(p["published"]),
                f"{p['target']}/{p.get('protocol', 'tcp')}",
            )
            for p in service.get("ports", [])
        ]
        verify_service(name, service.get("networks", {}), bindings)
    for path in (
        ROOT / "evidence" / "published",
        ROOT / "apps/website/html",
        ROOT / "apps/website/nginx.conf",
    ):
        if path.resolve() != path:
            raise RuntimeError("Unexpected redirected bind mount")
    if (
        not (ROOT / "apps/website/html/index.html").is_file()
        or not (ROOT / "apps/website/nginx.conf").is_file()
    ):
        raise RuntimeError("Missing website files")
    return {"services": sorted(services), "networks": sorted(model["networks"])}


def runtime():
    """Inspect only the selected containers' networks and published ports."""
    addresses = {}
    for name in SERVICES:
        ids = compose("ps", "-q", name).splitlines()
        if len(ids) != 1:
            raise RuntimeError(f"Expected one running {name}")
        raw = docker(
            "inspect",
            "--type",
            "container",
            "--format",
            "{{json .NetworkSettings.Networks}}\n{{json .NetworkSettings.Ports}}",
            ids[0],
        )
        networks, ports = map(json.loads, raw.splitlines())
        bindings = [
            (b["HostIp"], b["HostPort"], target)
            for target, published in (ports or {}).items()
            for b in published or []
        ]
        if any(not net.startswith(PREFIX) for net in networks):
            raise RuntimeError(f"Foreign network for {name}")
        verify_service(name, [net.removeprefix(PREFIX) for net in networks], bindings)
        addresses[name] = {
            net.removeprefix(PREFIX): str(IPv4Address(info["IPAddress"]))
            for net, info in networks.items()
        }
    return addresses

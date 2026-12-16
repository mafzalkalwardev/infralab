# InfraLab — Single-Host Secure Infrastructure and Network Operations Lab

**University release candidate 0.1.0rc1** · [Release readiness](RELEASE_READINESS.md) · [13-minute demonstration](docs/DEMO.md) · [Viva questions](docs/VIVA_QUESTIONS.md) · [Account access](docs/USER_GUIDE.md)

Operate a fictional company's website and staff portal on one Docker host. Trace requests, enforce department access, isolate two backends, interrupt the website, observe its recovery and restore an encrypted snapshot without replacing live files.

**Verification boundary.** Live single-host acceptance completed on Windows Server 2022 with Ubuntu 22.04 WSL2, Docker Engine 29.10.2 and **Compose v5.8.1**. See [release readiness](RELEASE_READINESS.md) and [acceptance evidence](docs/ACCEPTANCE_EVIDENCE.md). An earlier Windows native rehearsal remains in [test-results.json](docs/test-results.json). The [GitHub repository](https://github.com/mafzalkalwardev/infralab) is private. Cloud deployment remains optional.

## Architecture

```mermaid
flowchart LR
    Browser -->|loopback 8080| NPM
    NPM -->|public_app| Website
    NPM -->|private_app| Portal
    NPM -->|edge| Dashboard
    Portal --> SQLite
    Kuma --> Website
    Kuma --> Portal
    Kuma --> Dashboard
    CLI -->|sanitized report| Dashboard
    SQLite -->|consistent copy| Worker
    Documents -->|read only| Worker
    Worker -->|Restic| Archive
```

Nginx Proxy Manager (NPM) routes three hostnames. Nginx serves the public site. Flask, Gunicorn, Jinja, local CSS and SQLite provide the employee portal and read-only dashboard. Uptime Kuma checks the origins. The Python CLI uses requests and psutil on the host. Restic runs in an offline job container. No web app has Docker control.

## 1. Install and start

Use a dedicated Ubuntu host, Ubuntu under WSL2 with Linux container integration, or a disposable Ubuntu VPS with [private SSH forwarding](docs/DEPLOYMENT.md). Run the commands **in Bash on the Docker host**. Use the Linux filesystem for WSL2. Reserve the project name `infralab` for this checkout.

- Plan for 2 CPUs, 4 GiB available RAM (8 preferred) and 20 GiB free storage.
- Have Git, Python 3.11+ with venv, curl, a working local Docker Engine and a Docker Compose plugin that supports `up --wait` and `--wait-timeout` (Compose V2 family, including observed **Compose v5.8.1**). Prefer Engine 28 or newer. Both client and server should respond to `docker version`.
- Initial installation and image builds need downloads. No domain, cloud account, host Nginx or host Restic is required to run the Docker lab. No .env is required. Leave COOKIE_SECURE at its local HTTP default of 0.

Extract the source archive once. Open its `infralab` directory, where compose.yaml and pyproject.toml live. Run each step in order. Resolve any failing check before continuing.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pip check
python -m infralab validate
python -m infralab doctor
python -m infralab up
python -m infralab status
python -m infralab report
```

Keep the source checkout in place. Activate the environment again in every new terminal. The editable install locates infrastructure files relative to this checkout. See [installation](docs/INSTALLATION.md) and [configuration](docs/CONFIGURATION.md).

## 2. Configure routes and monitoring once

Open [NPM administration](http://127.0.0.1:8181) and create a unique private administrator. Under **Hosts → Proxy Hosts → Add Proxy Host**, add the three rows individually. Choose HTTP, port 8000, no SSL and no caching. Use the service names as forward hostnames.

|Domain|Forward hostname|Open in browser|
|---|---|---|
|public.infralab.test|website|[Company website](http://public.infralab.test:8080/)|
|office.infralab.test|portal|[Employee sign-in](http://office.infralab.test:8080/login)|
|admin.infralab.test|dashboard|[Read-only dashboard](http://admin.infralab.test:8080/)|

Open [Kuma administration](http://127.0.0.1:3001), create a separate administrator and add three HTTP GET monitors. Use `http://website:8000/`, `http://portal:8000/health` and `http://dashboard:8000/health`. Expect 200. Set the heartbeat to 20 seconds, timeout to 5 seconds and retries to zero. Wait for green readings.

For browser access, add this line with permission on the browser computer to `/etc/hosts` on Linux or `C:\Windows\System32\drivers\etc\hosts` on Windows.

```text
127.0.0.1 public.infralab.test office.infralab.test admin.infralab.test
```

Without a hosts-file change, test the public route with `curl -fsS -H 'Host: public.infralab.test' http://127.0.0.1:8080/`. See [all three curl checks](docs/DEPLOYMENT.md) and [network guidance](docs/NETWORK.md).

In a **private terminal** only, use `docker compose exec -T portal cat /keys/demo.json` to view generated passwords for hr, finance and admin. Close this terminal before projecting or recording. Follow the [student walkthrough](docs/USER_GUIDE.md).

## 3. Check the lab and prove recovery

```bash
python -m pytest -q -rs
python -m infralab network
python -m infralab isolation
python -m infralab backup
python -m infralab snapshots
python -m infralab restore-test
python -m infralab test
python -m infralab report
```

Check the snapshot ID, integrity result and four SHA-256 verifications. Restore-test uses scratch space. The live CLI suite requires configured routes and an existing backup. Pytest skips tests that need missing optional binaries or explicit live flags. See [testing](TESTING.md) for the separate restart drill. Reload the dashboard after report.

## 4. Present and shut down

Use [the demo guide](docs/DEMO.md). On a prepared host, `python -m infralab up --cached` uses existing images without a build or pull. Rebuild with normal up after code changes. Only interrupt the designated website during the demonstration. Always run recovery before leaving the lab.

|Command after `python -m infralab`|Purpose|
|---|---|
|validate · doctor|Check the rendered configuration, then the host and Docker prerequisites|
|up · up --cached · down|Build and start, start from prepared images, or stop while preserving volumes|
|status · metrics · network|Read container state, host utilization and bridge membership|
|isolation · test|Probe both network boundaries or run the full live suite|
|backup · snapshots · check · restore-test|Create, list, check and restore encrypted snapshots|
|demo outage · demo recover|Stop or restart the website and observe routed HTTP|
|demo record|Record actual operator-observed Kuma times using [the two required timestamp flags](docs/MONITORING.md)|
|report|Refresh the dashboard from measured data and recent checks|

Stop with `python -m infralab down`. Named volumes are retained. Never use volume removal as a troubleshooting shortcut.

## Limits and documentation

Local HTTP is plaintext. Keep administration private. The dashboard has no login. A Docker operator controls the host. Same-disk backups cannot survive disk loss. [Optional Cloudflare and Terraform](docs/CLOUD_INTEGRATION.md) are deferred. No cloud resources are provisioned.

- [Troubleshooting](docs/TROUBLESHOOTING.md) · [Operator checklist](docs/RUNBOOK.md) · [Manual commands](docs/AUTOMATION.md) · [Backup and recovery](docs/BACKUP_RECOVERY.md)
- [Architecture](ARCHITECTURE.md) · [Design](DESIGN.md) · [HTTP contract](docs/API.md) · [Database](docs/DATABASE.md) · [Security](SECURITY.md)
- [PRD](PRD.md) · [Decisions](DECISIONS.md) · [Audit](docs/AUDIT.md) · [Live acceptance](docs/ACCEPTANCE_EVIDENCE.md) · [Test evidence](docs/test-results.json) · [Tasks](TASKS.md) · [Handoff](HANDOFF.md) · [Contributing](CONTRIBUTING.md)
- [Desktop](docs/media/desktop.png) and [phone](docs/media/phone.png) show earlier Windows readings with Docker unavailable. [Document workflow](docs/media/workflow.png)

Created for Muhammad Afzal Kalwar (@mafzalkalwardev). [MIT license](LICENSE).

# Install on a single host
Choose Ubuntu with Docker Engine and a Docker Compose plugin that supports `up --wait` and `--wait-timeout`, or Ubuntu in WSL2 with Docker Engine inside that distribution. Run all shell commands inside Linux. A disposable Ubuntu VPS works with the tunnel instructions in DEPLOYMENT.md. Reserve 2 CPUs, 4 GiB **available** RAM (8 preferred on desktop) and 20 GiB free disk. Allow downloads for initial builds.

**Compose compatibility.** The lab targets the Docker Compose CLI plugin historically called Compose V2. Live acceptance used **Compose v5.8.1**, which remains that plugin family and provides the required `--wait` flags. Older standalone Compose 2.40.3 remains valid for configuration-only checks. Doctor rejects helpers that lack `--wait` / `--wait-timeout`.

Check python3 --version (3.11+), git --version, docker version, docker compose version and docker info. Both client and server must respond. Obtain missing tools via your administrator. Docker access grants extensive host control. Use a dedicated trusted account. Keep the checkout on the Linux filesystem, outside synced folders. Reserve the Compose project name infralab exclusively.

From the repository root in Bash
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m infralab doctor
docker compose --profile jobs config -q
```
Activate the environment each session. Editable installation keeps the CLI alongside compose.yaml. Defaults work without .env. Resolve doctor issues before deployment. Follow [deployment](DEPLOYMENT.md). After doctor succeeds, continue with `python -m infralab up` on the supported host.

Use a local Docker socket on the machine running the lab. Prefer Docker Engine 28 or later for loopback isolation. Doctor flags older engines. On a VPS run the CLI within the SSH session and forward browser ports as described in DEPLOYMENT.md. The editable source checkout must remain present.

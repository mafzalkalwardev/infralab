# InfraLab university release readiness

**0.1.0rc1 · 16 December 2026 · Live host candidate**

The source, student guides and **live single-host deployment** were demonstrated on Windows Server 2022 with Ubuntu 22.04 WSL2 and Docker Engine 29.10.2. The owner approved private GitHub delivery. Public hosting and optional cloud resources remain out of scope.

## What was verified

|Check|Observed result|Scope|
|---|---|---|
|Fresh installation|Editable 0.1.0rc1 with development dependencies in WSL `/home/infralab/infralab`. pip check passed.|Python 3.11.18 venv inside Ubuntu-22.04 WSL2|
|Test suite|46 passed, 4 skipped without live flags; `INFRALAB_LIVE=1 test_live` and `INFRALAB_RESTART=1 test_persistence` passed|Pytest on the Docker host|
|Code quality|Ruff 0.17.6 check and format --check passed|Python source and tests|
|Compose model|Core and cloud overlay config -q; CLI validate six services / three networks|Docker Compose v5.8.1|
|HTTP and portal|NPM 2.17.1 routes public/office/admin.infralab.test → website/portal/dashboard:8000 returned HTTP 200. Authorization and routing gates passed.|Live Docker + NPM|
|Recovery|Offline worker snapshot `31a6202d3d35664832c28ef45cc84aecd101d93b6e90b7897242ca7fb30b94fb`, 4 files; restore-test integrity passed with 4 SHA-256|Named volumes + backup container|
|Dashboard|Report with live WSL2 metrics, healthy services, activity including outage/recover/monitor|evidence/published/latest.json|
|Deployment safeguards|Isolation: both bridges control HTTP 200 and cross-zone TCP unreachable. Loopback-only 8080/8181/3001.|Live Docker inspection|
|Startup|Doctor: Engine 29.10.2, Compose 5.8.1, **issues: []**. Up brought five healthy services.|WSL2, 8 cores, ~6.8 GiB available|

### Image IDs (this host)

|Image|ID|Size|
|---|---|---|
|infralab-portal:latest|3568b1575a1b|97.9MB|
|infralab-dashboard:latest|409e28744556|97.8MB|
|infralab-backup:latest|9d38ae69b5d7|127MB|
|jc21/nginx-proxy-manager:2.17.1|d2af7b6fd844|2GB|
|nginx:1.30.9-alpine|83cc137be609|102MB|
|louislam/uptime-kuma:2.5.13|d4cc60d8f4f2|2.54GB|

### Live interruption evidence

|Action|Request UTC|First qualifying observation UTC|Website|Kuma website monitor|
|---|---|---|---|---|
|Stop|20:25:36.313387|HTTP 502 at 20:25:49.771655|502|DOWN 20:25:52.967 (timeout of 5000ms exceeded)|
|Restart|20:26:20.337606|HTTP 200 at 20:26:21.657328|200|UP 20:26:32.968|

Operator transcription recorded via `python -m infralab demo record` (passed). Not a direct Kuma API measurement.

### Sample memory (docker stats --no-stream)

|Container|CPU %|MEM|
|---|---:|---|
|proxy|0.19%|161 MiB|
|kuma|2.79%|169 MiB|
|website|0.00%|5.3 MiB|
|portal|0.06%|49 MiB|
|dashboard|0.25%|41 MiB|

## Exact startup and access

Working tree: **Bash inside WSL** at `/home/infralab/infralab`. Leave `.env` absent for local HTTP.

```bash
cd /home/infralab/infralab
source .venv/bin/activate
sudo service docker start
python -m infralab doctor
python -m infralab up          # or up --cached once images exist
python -m infralab status
python -m infralab report
```

|Open on the browser computer|Notes|
|---|---|
|[NPM](http://127.0.0.1:8181)|Admin already created on this host|
|[Kuma](http://127.0.0.1:3001)|Three HTTP monitors configured|
|[Website](http://public.infralab.test:8080/)|Hosts file entry required|
|[Office](http://office.infralab.test:8080/login)|Generated portal credentials — handle privately|
|[Dashboard](http://admin.infralab.test:8080/)|Reads published evidence only|

## Remaining acceptance checklist

- [x] Verify loopback publications, no published backend ports, mounts, versions, image IDs and measured usage
- [x] Verify public, office and dashboard routes, role restrictions and both bridge probes; matching snapshot IDs, repository check, four hashes and valid SQLite copy
- [x] Persistence: `INFRALAB_RESTART=1` pytest persistence passed
- [x] Demo outage/recover with observed Kuma DOWN and UP; `demo record` passed
- [x] Sanitized evidence updated; TASKS/PROGRESS/MEMORY/HANDOFF updated. Lab may remain up for use; `python -m infralab down` when stopping
- [ ] Obtain separate permission before publication, push or cloud (M8)

## Architecture and limits

The [architecture](ARCHITECTURE.md) keeps operator actions in infralab/, application code in apps/, the offline worker in backup/, automated checks in tests/ and student instructions in docs/. compose.yaml defines the runtime. The dashboard reads a filtered JSON file. It has no Docker socket or command execution.

HTTP is plaintext. The read-only dashboard has no login. Docker operators and the local filesystem are trusted. Generated demo credentials require private handling. The Restic archive cannot survive loss of the same disk. No CI execution, production certification or image vulnerability scan is claimed. The inert cloud overlay creates no tunnel, DNS record or Terraform deployment. See [security](SECURITY.md), [audit](docs/AUDIT.md), [troubleshooting](docs/TROUBLESHOOTING.md) and [viva preparation](docs/VIVA_QUESTIONS.md).

## Historical remote host preflight (2026-12-16)

Server Manager showed the Hyper-V role and the WSL and Containers features unchecked on a Windows Server 2022 VM. The wizard accepted role selection and was cancelled before installation. No guest boot, Docker runtime or PRD §28 result was verified on this host.

Source staging only. The local release ZIP matched its checksum and was extracted over RDP. The extracted tree was visually inspected. No application was started or published.

## Final archive verification

The later WSL2 run supersedes the preflight blockers. The local copy in dist matched both the supplied SHA-256 and the checksum file. Archive CRCs passed. See [host evidence](docs/ACCEPTANCE_EVIDENCE.md). Live tests were run on the server. The owner subsequently authorized the private GitHub push.

## Private GitHub delivery

[InfraLab](https://github.com/mafzalkalwardev/infralab) is private. Pre-push verification passed Ruff, both Compose models and 48 local tests in 26.97 seconds. The two Docker-only tests passed separately on the acceptance host. See [account access](docs/USER_GUIDE.md). Keep credentials and runtime state outside Git. Check GitHub Actions for the current CI result.

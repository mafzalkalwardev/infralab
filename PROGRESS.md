# Engineering report • 2026-12-16
## Outcome
[PRD audit and findings](docs/AUDIT.md) completed. **Live single-host acceptance completed** on Windows Server 2022 + WSL2 Ubuntu 22.04 with Docker Engine 29.10.2. Core application, routing, isolation, backup/restore, persistence and supervised outage/Kuma transcription passed. Optional cloud and publication remain gated.

|Milestone|Implementation and result|
|---|---|
|M0|Empty Git main, no files or history. Preserved the supplied specification as PRD.md. Recorded host limits in MEMORY.md.|
|M1|compose.yaml, Dockerfiles, apps/website. Built and ran on WSL2. All services healthy. NPM three routes HTTP 200. Image IDs recorded in RELEASE_READINESS.md.|
|M2–3|Portal matrix verified live via `infralab test` authorization/routing. Docker outage observed 502; Kuma DOWN/UP transcribed and recorded.|
|M4|Offline backup worker: snapshot `31a6202d…`, 4 files, restore-test 4 SHA-256 + SQLite integrity.|
|M5|`infralab test`, live pytest, persistence restart gate passed.|
|M6|Dashboard report published with live metrics and activity.|
|M7–9|Bridge isolation passed (cross-zone unreachable). Host prep, WSL2 nested virt, Docker Engine deployment complete. No cloud.|

## Test record (supported host)
Ruff check/format passed. Pytest without live flags: **46 passed, 4 skipped**. With live flags: `test_live` and `test_persistence` passed. CLI gates: network, isolation, backup, snapshots, restore-test, test, outage, recover, monitor record all **passed**. Doctor reported no issues.

## Live interruption evidence • 2026-12-16 UTC
|Action|Request UTC|First qualifying observation UTC|Website|Office / Kuma|
|---|---|---|---|---|
|Stop website|20:25:36.313387|HTTP 502 at 20:25:49.771655|502|Kuma DOWN 20:25:52.967 (timeout)|
|Restart website|20:26:20.337606|HTTP 200 at 20:26:21.657328|200|Kuma UP 20:26:32.968|

## Windows Server 2022 host prep
QEMU guest with nested-virt CPU flags. Enabled WSL + VirtualMachinePlatform; operator-approved reboot. Ubuntu-22.04 WSL2, Docker Engine 29.10.2, Compose 5.8.1, Python 3.11.18. Bootstrap assets under `../host-bootstrap/`. Cloudbase-Init preserved. No publish/push.

## Remaining work
Optional cloud (M8) after separate authorization. Publication/ship remains approval-gated. Keep WSL/Docker alive between sessions for lab use.

## Final submission package • 2026-12-16
Built `C:\Users\Administrator\Documents\InfraLab-Final-Submission.zip` (SHA-256 in sibling `.sha256`). Includes source, engineering docs, Compose v5 notes, sanitized live evidence. Excludes credentials, keys, databases, `.venv` and Docker volumes. Live services preserved.

## Historical remote host preflight (2026-12-16)

Inspected Windows Server 2022 Standard (16 GB, eight virtual processors) over RDP. Hyper-V, Containers and WSL were unchecked. Cancelled the wizard before installation. No Docker deployment or live tests ran.

Verified the local SHA-256 and archive CRCs. Extracted the candidate under Documents/InfraLab-source/infralab over RDP and observed the project tree. Remote file hashes and startup remain unverified.

## Final archive verification

The later WSL2 run supersedes the preflight blockers. The local copy in dist matched both the supplied SHA-256 and the checksum file. Archive CRCs passed. See [host evidence](docs/ACCEPTANCE_EVIDENCE.md). Live tests were run on the server. The owner subsequently authorized the private GitHub push.

## Private GitHub delivery

[InfraLab](https://github.com/mafzalkalwardev/infralab) is private. Pre-push verification passed Ruff, both Compose models and 48 local tests in 26.97 seconds. The two Docker-only tests passed separately on the acceptance host. See [account access](docs/USER_GUIDE.md). Keep credentials and runtime state outside Git. Check GitHub Actions for the current CI result.

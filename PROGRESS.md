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

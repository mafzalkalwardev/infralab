# Live acceptance evidence (sanitized)

**0.1.0rc1 · 16 December 2026 UTC · Windows Server 2022 + Ubuntu 22.04 WSL2**

No credentials, private keys, volume dumps or raw event logs are included. Dashboard projection: [published/latest.json](../evidence/published/latest.json). Earlier native-only case timings remain in [test-results.json](test-results.json).

## Platform

|Item|Observed|
|---|---|
|Host OS|Windows Server 2022 Standard (Build 20348), QEMU guest with nested virtualization|
|Linux|Ubuntu 22.04.5 LTS in WSL2 (`Ubuntu-22.04`)|
|Python|3.11.18|
|Docker Engine|29.10.2 (API 1.57)|
|Docker Compose|v5.8.1 (Compose V2 plugin family; supports `up --wait` / `--wait-timeout`)|
|Checkout|`/home/infralab/infralab` on the Linux filesystem|

## Image IDs

|Image|ID|Size|
|---|---|---|
|infralab-portal:latest|3568b1575a1b|97.9MB|
|infralab-dashboard:latest|409e28744556|97.8MB|
|infralab-backup:latest|9d38ae69b5d7|127MB|
|jc21/nginx-proxy-manager:2.17.1|d2af7b6fd844|2GB|
|nginx:1.30.9-alpine|83cc137be609|102MB|
|louislam/uptime-kuma:2.5.13|d4cc60d8f4f2|2.54GB|

## Resource sample (`docker stats --no-stream`)

Captured during acceptance · 2026-12-16T20:25Z approximately.

|Container|CPU %|Memory|
|---|---:|---|
|infralab-proxy-1|0.19%|161 MiB|
|infralab-kuma-1|2.79%|169 MiB|
|infralab-website-1|0.00%|5.3 MiB|
|infralab-portal-1|0.06%|49 MiB|
|infralab-dashboard-1|0.25%|41 MiB|

Host doctor sample during acceptance: 8 cores, ~6.8 GiB available, ~949 GiB free in the WSL VHD, Compose 5.8.1, Engine 29.10.2, **issues: []**.

Published ports observed: `127.0.0.1:8080→80`, `127.0.0.1:8181→81`, `127.0.0.1:3001→3001` only. Backend application ports were not published on the host.

## Network isolation

`python -m infralab isolation` · outcome **passed** · 2026-12-16T20:24:43.521961+00:00

|Bridge|Control HTTP|Cross-zone TCP|
|---|---|---|
|public_app|200|unreachable|
|private_app|200|unreachable|

## Backup verification

|Check|Result|
|---|---|
|backup|passed · snapshot `31a6202d3d35664832c28ef45cc84aecd101d93b6e90b7897242ca7fb30b94fb` · files 4|
|snapshots|passed · same ID listed|
|restore-test|passed · integrity passed · **sha256_verified: 4**|
|`python -m infralab test`|passed (routing, authorization, isolation, restore)|

## Pytest

|Suite|Result|
|---|---|
|`python -m pytest -q -rs` (no live flags)|46 passed, 4 skipped|
|`INFRALAB_LIVE=1 … test_live`|1 passed|
|`INFRALAB_RESTART=1 … test_persistence`|1 passed|
|Ruff check / format --check|passed|

## Monitoring timestamps (UTC)

Operator transcription via `python -m infralab demo record` (not a direct Kuma API scrape).

|Event|UTC|
|---|---|
|Outage requested|2026-12-16T20:25:36.313387+00:00|
|First routed HTTP failure|2026-12-16T20:25:49.771655+00:00 · **502**|
|Kuma website DOWN|2026-12-16T20:25:52.967000+00:00 · timeout of 5000ms exceeded|
|Recover requested|2026-12-16T20:26:20.337606+00:00|
|First routed HTTP success|2026-12-16T20:26:21.657328+00:00 · **200**|
|Kuma website UP|2026-12-16T20:26:32.968000+00:00 · 200 - OK|
|`demo record`|passed · 2026-12-16T20:27:08.266848+00:00|

Monitors configured (names only): Northline website, Staff office, Operations dashboard. Heartbeat 20 s, timeout 5 s, retries 0.

## Compose v5 note

Acceptance used **Docker Compose v5.8.1**. That release is the current Docker Compose CLI plugin (historically “Compose V2”). It satisfies the project’s requirement for `docker compose up --wait` and `--wait-timeout`. See [INSTALLATION.md](INSTALLATION.md) and DECISIONS D14.

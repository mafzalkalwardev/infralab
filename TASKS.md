# Acceptance tracking
|ID|Depends on|State|Criterion|
|---|---|---|---|
|M0|—|VERIFIED|Inspect repository, brief and environment, define roadmap|
|A1|M0|VERIFIED|PRD audit, local regression fixes, documentation and evidence review in docs/AUDIT.md|
|R1|A1,M1a|VERIFIED|0.1.0rc1 local installation, configuration, native rehearsal and student materials. See RELEASE_READINESS.md|
|M1a|M0|VERIFIED|Compose 2.40.3 config, deployment policy and native Nginx routing|
|M1|M1a|VERIFIED|Built and ran on WSL2 Ubuntu 22.04 + Docker Engine 29.10.2. Live bindings and three NPM routes observed|
|M2|M1 source|VERIFIED|Portal role matrix, direct URLs, CSRF, logout revocation, expiry and audit pass locally. Routed checks verified in M5|
|M3|M1,M2|VERIFIED|Docker outage and Kuma DOWN/UP observed and recorded (operator transcription)|
|M4|M2|VERIFIED|Offline Restic worker on named volumes: snapshot, check, four SHA-256 hashes, SQLite integrity|
|M5|M1–4|VERIFIED|Live `infralab test`, routing, authorization, isolation and persistence gates passed|
|M6|M5 source|VERIFIED|Dashboard handles missing, stale and invalid data locally. Live routing verified in M5|
|M7|M1–6|VERIFIED|Port, storage, engine-target and TCP probe tests passed. Both bridges and mounts proved live|
|M8|Verified core|BLOCKED|Optional cloud requires acceptance and authorization|
|M9|M7|VERIFIED|Supported-host deployment and supervised live gates completed on Windows Server 2022 + WSL2. No publish/push|

## Historical remote host preflight (2026-12-16)

M9 remains blocked. Verify a Linux Docker Engine with Compose and a working operator shell before the live drills.

M9 staging complete. Remote shell access and Linux runtime checks are still pending.

## Final archive verification

The later WSL2 run supersedes the preflight blockers. The local copy in dist matched both the supplied SHA-256 and the checksum file. Archive CRCs passed. See [host evidence](docs/ACCEPTANCE_EVIDENCE.md). Live tests were run on the server. The owner subsequently authorized the private GitHub push.

## Private GitHub delivery

[InfraLab](https://github.com/mafzalkalwardev/infralab) is private. Pre-push verification passed Ruff, both Compose models and 48 local tests in 26.97 seconds. The two Docker-only tests passed separately on the acceptance host. See [account access](docs/USER_GUIDE.md). Keep credentials and runtime state outside Git. Check GitHub Actions for the current CI result.

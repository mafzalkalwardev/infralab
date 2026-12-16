# Engineering context • 2026-12-16
InfraLab is a student-operated single-host Compose lab. The supplied brief is preserved in PRD.md. Git main began empty and still has no commits. Preserve all untracked source. No publication or cloud work authorized.

## State
**M1–M7 and M9 live acceptance verified** on this Windows Server 2022 host via WSL2. See TASKS.md, HANDOFF.md and RELEASE_READINESS.md. Optional cloud (M8) remains blocked pending separate authorization. No publish/push.

**Deployment host:** Windows Server 2022 Standard (Build 20348) on QEMU/KVM with nested virt. Ubuntu-22.04 WSL2 (kernel 6.18.58.1-microsoft-standard-WSL2). Docker Engine 29.10.2, Compose v5.8.1, Python 3.11.18. 8 vCPU, ~6.8 GiB available RAM during acceptance, ~949 GiB free in the WSL VHD. Working checkout: `/home/infralab/infralab` (Linux FS). Windows mirror: `Documents\InfraLab-source\infralab`. Preserve Cloudbase-Init. Keep a WSL keepalive (`sleep infinity`) so Docker does not stop between sessions.

## Implementation patterns
Keep trusted operations in infralab/. engine.py runs bounded argv arrays. topology.py checks the resolved model and inspected runtime separately. probe.py runs from the portal image without mounting source data. cli.py publishes atomic sanitized evidence. Flask factories live in apps/portal and apps/dashboard. Keep keys in separate volumes and reports read-only. The offline worker uses SQLite's backup API plus Restic. No cloud credentials are needed.

## Verified tooling
Flask 3.1.3, requests 2.34.2, psutil 7.2.2, PyYAML 6.0.5 and Pytest 9.2.0. Ruff 0.17.6. Live stack: NPM 2.17.1, Uptime Kuma 2.5.13, nginx 1.30.9-alpine, custom portal/dashboard/backup images. Standalone Windows native Nginx/Restic rehearsal evidence remains historical; live Docker evidence supersedes it for M1+.

## Paid later
No purchase required. Optional domain only after local acceptance and separate approval.

## Audit decisions
Read docs/AUDIT.md before release work. Existing portal sessions expire at upgrade. New sessions are revoked server-side and stripped from snapshots. Keep exactly the three fixture documents and matched demo account keys. Backup jobs verify snapshot identity, repository integrity and the expected file count. No live data is replaced. Use a dedicated local Docker context. The CLI checks resolved mount sources, ownership and port policy. Raw events stay outside evidence/published, the only dashboard mount. Recreate services and run report when upgrading.

## Candidate 0.1.0rc1
Read RELEASE_READINESS.md for current evidence. Demo record is operator transcription of Kuma timestamps with timezone checks. It must never be described as direct Kuma measurement. Preserve event uniqueness even on clocks with coarse resolution. NPM admin and Kuma admin credentials were created on this host for lab use only; handle privately.

## Historical remote host preflight (2026-12-16)

Windows Server 2022 guest preflight only. Server Manager accepted Hyper-V role selection. This does not establish that nested virtualization works. The WSL feature was unchecked.

The staged candidate predates the five local preflight documentation edits. WinRM over HTTPS did not respond. No tunnel was created.

## Final archive verification

The later WSL2 run supersedes the preflight blockers. The local copy in dist matched both the supplied SHA-256 and the checksum file. Archive CRCs passed. See [host evidence](docs/ACCEPTANCE_EVIDENCE.md). Live tests were run on the server. The owner subsequently authorized the private GitHub push.

## Private GitHub delivery

[InfraLab](https://github.com/mafzalkalwardev/infralab) is private. Pre-push verification passed Ruff, both Compose models and 48 local tests in 26.97 seconds. The two Docker-only tests passed separately on the acceptance host. See [account access](docs/USER_GUIDE.md). Keep credentials and runtime state outside Git. Check GitHub Actions for the current CI result.

# Resume after live M1–M7 and M9 acceptance
Read AGENTS.md and inspect git status. Use main and verify origin points to mafzalkalwardev/infralab. Preserve the checkout. A1, M1a, R1 and live M1–M7/M9 are verified on Windows Server 2022 + WSL2 Ubuntu 22.04 with Docker Engine 29.10.2. Use the [candidate acceptance checklist](RELEASE_READINESS.md). No publish/push/cloud without new authorization.

**Runtime location:** `/home/infralab/infralab` inside `Ubuntu-22.04` (WSL2). Activate `.venv`, ensure `service docker start`, and keep a WSL process alive so the daemon does not stop. Windows source mirror remains under `Documents\InfraLab-source\infralab`.

## Observed live evidence (2026-12-16 UTC)
- Doctor: Engine 29.10.2, Compose 5.8.1, no issues
- Five services healthy; loopback 8080/8181/3001 only
- NPM routes: public/office/admin.infralab.test → website/portal/dashboard:8000 (HTTP 200)
- Kuma monitors UP before drill; isolation cross-zone unreachable; backup snapshot `31a6202d…` with 4 files; restore 4 SHA-256 + SQLite integrity
- `INFRALAB_LIVE=1` and `INFRALAB_RESTART=1` persistence passed
- Outage HTTP 502 at 20:25:49Z; Kuma DOWN 20:25:52.967Z; recover HTTP 200 at 20:26:21Z; Kuma UP 20:26:32.968Z; `demo record` passed

## Submission package
Sanitized archive (no secrets/volumes/venv): `C:\Users\Administrator\Documents\InfraLab-Final-Submission.zip` with companion `.sha256`. Services left running; no publish/push.

## Next action
Optional cloud (M8) only after explicit approval. For daily use:
```bash
wsl -d Ubuntu-22.04
cd /home/infralab/infralab && . .venv/bin/activate
sudo service docker start
python -m infralab status
python -m infralab up --cached   # after images exist
python -m infralab report
```
Stop with `python -m infralab down` when finished. Retain sanitized evidence under `evidence/published/latest.json`. Keep release gated.

## Historical remote host preflight (2026-12-16)

Resume from a command-capable workspace on the deployment host. Verify actual Linux guest startup and local Docker Engine access before M9. Obtain approval before installing features or restarting a shared server. See RELEASE_READINESS.md.

Open Documents/InfraLab-source/infralab on the Windows guest in a shell-capable workspace. Run read-only checks first. No remote shell or private tunnel was established from the original workspace.

## Final archive verification

The later WSL2 run supersedes the preflight blockers. The local copy in dist matched both the supplied SHA-256 and the checksum file. Archive CRCs passed. See [host evidence](docs/ACCEPTANCE_EVIDENCE.md). Live tests were run on the server. The owner subsequently authorized the private GitHub push.

## Private GitHub delivery

[InfraLab](https://github.com/mafzalkalwardev/infralab) is private. Pre-push verification passed Ruff, both Compose models and 48 local tests in 26.97 seconds. The two Docker-only tests passed separately on the acceptance host. See [account access](docs/USER_GUIDE.md). Keep credentials and runtime state outside Git. Check GitHub Actions for the current CI result.

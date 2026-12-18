# Final submission package contents

**Archive:** `InfraLab-Final-Submission.zip`  
**Produced:** 16 December 2026  
**Source:** live-verified InfraLab 0.1.0rc1 checkout (Windows engineering tree synced with `/home/infralab/infralab`)

## Included

- All application and operator source under `apps/`, `backup/`, `infralab/`, `tests/`
- Compose models `compose.yaml`, `compose.cloud.yaml` (inert overlay)
- Engineering and student documentation, including updated README, INSTALLATION, RELEASE_READINESS, TASKS, PROGRESS, MEMORY, HANDOFF
- Sanitized live evidence: `docs/ACCEPTANCE_EVIDENCE.md`, `docs/live-acceptance.json`, `docs/test-results.json`, `evidence/published/latest.json`
- Design artefacts and media under `docs/media/`
- `LICENSE`, `pyproject.toml`, `requirements.txt`, `.env.example`, CI workflow stubs

## Excluded (by design)

- Credentials, secrets, private keys, `demo.json`, TLS material
- Runtime databases and Docker named volumes
- Virtual environments (`.venv/`)
- Raw operator archives under `evidence/` except `evidence/published/latest.json`
- Host bootstrap binaries and installers outside this tree
- `__pycache__`, `.pytest_cache`, `.ruff_cache`, `*.egg-info`, build/dist artefacts
- `.env` files (example only is included)

## Integrity

Verify with the companion `InfraLab-Final-Submission.zip.sha256` file in the same folder.

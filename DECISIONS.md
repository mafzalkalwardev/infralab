# Decisions
## D1 • 2026-12-16 • accepted
The skill defaults to public Node deployment. The brief mandates local Python and explicit publication approval. Keep this workspace, local tasks and MIT license, skip remote writes. See PROJECT_STATUS.md and pyproject.toml.
## D2 • 2026-12-16 • accepted
PRD §§13 and 19 require a cloud file but gate implementation on core verification. Reserve compose.cloud.yaml as a no-op until then. No DNS ownership or cloud credentials needed.

## D3 • 2026-12-16 • accepted
A SQLite volume and immutable synthetic files keep the portal deployable without an external database. Use the SQLite backup API in backup/job.py in place of copying a live file. A separate consistency strategy is necessary if uploads are added.

## D4 • 2026-12-16 • accepted
Host metrics require privileges beyond the dashboard. Choose atomic JSON in evidence over mounting Docker control. Two internal bridges plus edge allow host routing while limiting origins. The dashboard can go stale. See compose.yaml and infralab/cli.py.

## D5 • 2026-12-16 • accepted
The missing engine prevents satisfying the dashboard deployment prerequisite in order. Complete independent views and tests against measured host reports as permitted by PRD §§22–24. Leave Docker gates open. Local browser tests exercise rendered HTML only. See TESTING.md.

## D6 • 2026-12-16 • accepted
Use generated demo passwords in a dedicated private volume instead of hardcoded seed accounts. Keep the session secret and Restic key separate. Trusted operators can read demo passwords, which limits the design to teaching. See apps/portal/app.py and SECURITY.md.

## D7 • 2026-12-16 • accepted
Schema validation cannot prove effective network or port exposure. Use Compose's rendered JSON plus structured Docker inspection in infralab/topology.py instead of matching display strings. This adds local Docker calls. The standalone Compose binary can perform configuration checks without an engine.

## D8 • 2026-12-16 • accepted
An HTTP client can fail on a reachable backend. Require a local HTTP control and a separate TCP test in infralab/probe.py. Treat ambiguous errors as failures. Native Nginx process tests provide independent routing and outage observations while leaving Docker and Kuma acceptance open. See tests/integration/test_nginx.py.

## D9 • 2026-12-16 • accepted
Cookie-only sign-out could not revoke other copies. Use a small session table in the existing SQLite database instead of adding a service. Expiry is fixed at 30 minutes. Existing cookies require a new login. Remove sessions from staged backups. See apps/portal/app.py and backup/job.py.

## D10 • 2026-12-16 • accepted
Hashing existing files alone could certify an incomplete synthetic dataset. Explicitly check the known inventory, use the created Restic ID and require four verified files. New documents need a coordinated policy update. See backup/job.py and infralab/cli.py.

## D11 • 2026-12-16 • accepted
The dashboard needed only one sanitized projection. Mount evidence/published instead of all operator archives. Validate all six service mount maps and local Docker targeting. Existing operators must rerun up and report. See compose.yaml, infralab/engine.py and infralab/topology.py.

## D12 • 2026-12-16 • accepted
Rebuilding during a presentation depends on the registry. Keep ordinary up for setup and add explicit cached startup for a prepared host. Test both model and runtime boundaries in either path. See infralab/cli.py and docs/DEMO.md.

## D13 • 2026-12-16 • accepted
A routed error cannot establish the time of a Kuma transition. Accept an operator transcription tied to the last successful outage and recovery, with explicit timezone and provenance. Do not access undocumented service APIs. Preserve distinct event filenames even at identical clock times. See docs/MONITORING.md and tests/unit/test_release.py.

## D14 • 2026-12-16 • accepted
Document Docker Compose **v5.x** as compatible. The CLI still identifies as the Compose V2 plugin family and supplies `up --wait` / `--wait-timeout`. Live acceptance used Compose v5.8.1 with Engine 29.10.2. Keep doctor’s feature check rather than pinning a single minor version. See docs/INSTALLATION.md and docs/ACCEPTANCE_EVIDENCE.md.

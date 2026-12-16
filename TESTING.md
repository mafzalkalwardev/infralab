# Acceptance gates
## Local
In the activated development environment run
```bash
python -m ruff check .
python -m ruff format --check .
python -m pytest -q -rs
```
The native Restic case needs restic on PATH and uses a temporary repository. Otherwise it skips. Local tests include Flask clients, real loopback HTTP to a temporary Werkzeug server with a substituted credential reader, SHA-256 tampering, YAML boundaries and mocked Docker errors. They cannot establish NPM routing.

## Configuration and native routing
Run python -m infralab validate with Docker Compose v2 or the standalone docker-compose executable on PATH when Docker is absent. It reads the jobs-inclusive model without requiring the engine. The test in tests/integration/test_model.py renders the actual file and checks that deliberate changes to the in-memory model are rejected. CI runs validate before building.

For the optional native rehearsal, point INFRALAB_NGINX to a trusted Nginx binary and INFRALAB_MIME to its mime.types file. The latter defaults to conf/mime.types next to the executable. For example, with an existing Ubuntu installation
```bash
INFRALAB_NGINX=/usr/sbin/nginx INFRALAB_MIME=/etc/nginx/mime.types python -m pytest tests/integration/test_nginx.py -q
```
The test runs nginx -t, launches a temporary loopback proxy and website, and routes requests to the website and two local Flask servers. It adapts the website paths and listen address to the test directory and substitutes native process control and a temporary credential reader. It stops only its own origin, requires HTTP 502 then 200, and checks office health at each observation. No system Nginx configuration is changed. Set the two environment variables during the full suite to include this test. Use -o junit_family=legacy --junitxml=evidence/acceptance.xml to capture timestamps. Redact hostnames before sharing XML.

## Dedicated Docker lab (pending)
Follow docs/INSTALLATION.md and docs/DEPLOYMENT.md. After GUI setup
```bash
python -m infralab validate
docker compose --profile jobs config -q
docker compose -f compose.yaml -f compose.cloud.yaml config -q
python -m infralab status
python -m infralab backup
python -m infralab test
INFRALAB_LIVE=1 python -m pytest tests/integration/test_live.py::test_live -q
python -m infralab report
docker stats --no-stream
```
Require healthy services, no backend publication, correct hostname content and health identity, expected 401/403/200 matrix, disposable local success and cross-bridge failure in both directions, plus a verified restore. The CLI stops at first failure. Fix and rerun. Capture sanitized evidence and record actual memory and CPU usage.

Only during an approved downtime window, with no other portal traffic, run
```bash
INFRALAB_RESTART=1 python -m pytest tests/integration/test_live.py::test_persistence -q
```
This stops and recreates services without deleting volumes. It compares portal DB and account checksums, verifies snapshot retention and retests routes and authorization. Confirm saved Kuma monitors still exist and perform the [outage drill](docs/MONITORING.md). Rehearse [the presentation](docs/DEMO.md). CI validates a fresh stack without configuring the proxy or Kuma UI. It cannot replace the supervised gates.

## Audit regressions
Run python -m pytest tests/unit/test_audit.py -q to exercise session revocation, source inventory, tampering, key mismatch, host targeting, redaction, backup worker responses and recovery fallback. Use the documented native Nginx and Restic setup for full local coverage. Standalone Compose is sufficient for test_model. Tests requiring missing optional binaries skip explicitly. Counts and scope are in [the audit](docs/AUDIT.md) and [case results](docs/test-results.json).

For an upgrade, check that the dashboard can read only /reports/latest.json from evidence/published. Verify the backup worker receives portal_data read-only and no portal_keys. Check that a new portal sign-in works after restoring the matched key and data volumes in a separate lab. Never test recovery by replacing live data.

## Release candidate
tests/unit/test_release.py covers the separate isolation gate, cached startup, failure cleanup, event uniqueness and manual monitor time validation. Its monitoring values are temporary unit inputs. The live restart test uses the already built images. See [release readiness](RELEASE_READINESS.md) for the actual test environment and remaining checks.

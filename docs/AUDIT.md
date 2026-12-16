# InfraLab engineering audit · 2026-12-16

**Release decision — keep the pre-release label.** The Windows host ran the Python applications, temporary native Nginx processes and native Restic. Docker Engine was unavailable. The registered WSL Ubuntu virtual disk was absent. No live container, NPM or Kuma result can be inferred from these tests.

## Findings and disposition

|Priority|Finding and consequence|Change and evidence|
|---|---|---|
|High|Clearing a signed cookie on logout left copies valid until expiry.|Portal checks a server-side session digest, revokes on logout and enforces a fixed 30-minute expiry. Native tests covered copied cookies, expiry and routed logout.|
|High|A manifest built from whatever survived in the source could certify an incomplete restore. Copying a tree also followed links.|The worker checks the three expected documents, metadata, demo account names, file types, hashes and SQLite consistency. Tests reject missing files and malformed SQLite even with matching hashes. Real Restic restored four files.|
|High|The original mount validator allowed extra mounts and substitutions at expected destinations.|The resolved model must match the seven named volumes and per-service mount map. Deliberately changed models failed offline. Live mounts and Linux UID permissions remain open.|
|High|An active remote Docker context or wrong checkout could misdirect operator actions. A bare working directory label was ambiguous when absent.|The CLI checks local socket transport and a prefixed ownership label, disables inherited profile activation and automatic orphan removal, and checks project identity before selecting probe containers. Regression tests used substitutes. A local socket can still forward elsewhere. Reserve the project name and volumes on a dedicated engine.|
|Medium|Initial seeding could replace existing documents when a database was missing. Incorrect key volumes produced unusable logins.|Initialization rejects pre-existing documents without accounts, uses exclusive file creation and checks mounted credentials against hashes. Tested with mismatched keys and surviving documents.|
|Medium|Filename and department metadata could disagree. Oversized document numbers could produce a server error.|The download route validates numeric bounds and the fixed department-to-file mapping. Native tests check denial, malformed paths and oversized IDs.|
|Medium|Backup selected the last timestamp rather than the ID created. Sorting timestamp text could misorder offsets.|Use the [Restic JSON summary](https://restic.readthedocs.io/en/stable/075_scripting.html), confirm membership, sort parsed instants and require the worker to report integrity and four files. Tested a real backup and a synthetic ordering case separately.|
|Medium|Restoring an application database could re-enable historical logins after adding server-side sessions.|Strip session rows only from the staged SQLite copy. A native test verifies the live login still works and the copy has no sessions.|
|Medium|The dashboard could read the entire evidence directory, including raw test XML. Reports relayed arbitrary event fields and could omit the last recovery record after 100 newer events.|Mount only evidence/published. Use typed event fields, keep the latest result per check, flag unmatched snapshot IDs and reject malformed readings. Native tests covered all paths.|
|Medium|A failed outage observation could leave the website stopped. A proxy transport failure is insufficient evidence of an origin outage.|Retry transient connections. On failed or interrupted outage observation attempt a targeted restart. Record request, command completion and HTTP observation times. Native outage returned 502 then 200. Failure cleanup was tested with substitutes.|
|Medium|Docker releases before 28 may allow same-network peers to reach loopback publications.|Doctor flags the affected version range described in [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/). Verify the actual target version before deployment.|
|Low|The build context included broad application directories. Operator guides referenced the old report location.|The build allowlist includes required application files only. Updated configuration, report, recovery and test guides. Container build remains pending.|

## PRD traceability

|Sections|Evidence and gaps|
|---|---|
|1–9, 21, 23–25, 29–30|The PRD matched the supplied brief byte for byte at audit time. Startup procedure, decisions, tasks, handoff and current engineering evidence are present. Git main has no baseline commit or remote. No history or external changes were made.|
|10–13|Compose 2.40.3 parsed the core and combined overlay with jobs enabled. The resolved model exposes three loopback listeners, two internal application bridges and one edge bridge. Five long-running services plus one offline job. Native Nginx used adapted loopback paths and a temporary proxy. No image was built here.|
|14, 20|Flask clients and HTTP tests cover roles, CSRF, protected files, logout, audit access, cookie flags and rejection of invalid inputs. See [security limitations](../SECURITY.md). No production hardening certification.|
|15–16|Doctor, validate, metrics, report and unavailable-engine handling ran locally. Route tests exercised real HTTP with a substituted process controller and credential reader. Docker lifecycle, real bridge probes and Kuma transitions require the supervised run.|
|17|Restic 0.20.0 initialized a temporary encrypted repository, listed snapshots, read repository data, restored to scratch and verified the database and three files. The Docker job, retention review and independent storage remain operator responsibilities.|
|18|Dashboard rendering, stale and missing data, report redaction and malformed values tested locally. Previous browser widths are historical evidence. Real container data has not been displayed.|
|19|The cloud overlay is deliberately inert. Terraform, DNS, Tunnel and Access remain gated on local acceptance and authorization.|
|22, 26–28|See [case results](test-results.json), [live test procedure](../TESTING.md) and [demo guide](DEMO.md). CI, clean install on Linux, monitor detection, persisted service state and the timed presentation are unverified.|

## Dependency and command review

The local dependency check passed. Version-specific PyPI JSON for 22 packages, including the installed application and test dependencies plus Gunicorn and Ruff, returned no active advisory entries in this run. This is a point-in-time metadata check. It excludes container operating systems, image contents, future resolution of transitive dependencies and untested production combinations. Direct dependencies and image tags are pinned. Recheck advisories before class.

A wheel built with local setuptools without dependency resolution. Deployment uses the editable checkout because the CLI locates Compose files relative to its package. The wheel alone omits the deployment tree. The Docker Compose help output confirmed the job flags. The [NPM health command](https://nginxproxymanager.com/advanced-config/) and upstream [Restic Dockerfile](https://github.com/restic/restic/blob/v0.20.0/docker/Dockerfile) were checked as source references only. No live Docker command is certified by those checks.

## Exit criteria

Run [the handoff](../HANDOFF.md) on a dedicated Linux Docker host. Require supported engine and Compose versions, actual loopback bindings, correct backend routing, successful negative and positive network controls, real Kuma events, an offline worker restore, volume persistence, measured resource use and a clean student rehearsal. Preserve redacted evidence before closing M1, M3–5, M7 and M9.

# One host
## Routing and trust boundaries
```mermaid
flowchart LR
 Browser -->|loopback 8080 Host| NPM
 NPM -->|public_app| website
 NPM -->|private_app| portal
 NPM -->|edge| dashboard
 Kuma -->|public_app| website
 Kuma -->|private_app| portal
 portal --> SQLite
 CLI -->|atomic report| dashboard
```
## Recovery path
```mermaid
flowchart LR
 SQLite -->|backup API| Stage
 Documents --> Stage
 Stage -->|hash manifest| Restic
 Restic -->|encrypted volume| Repository
 Repository -->|restore| Scratch --> Verification
```
## Deployment
```mermaid
flowchart LR
 doctor --> up --> Accounts --> Routes --> Monitors --> Tests --> Report
```
Only the operator controls Docker. A bridge between zones such as Kuma is trusted across both. See docs/NETWORK.md.

## Deployment checks
The CLI validates the jobs-inclusive Compose model before building. After health checks, it compares Docker's actual network memberships and bindings against the same service policy. A separate disposable probe verifies connectivity from each application bridge. See [network checks](docs/NETWORK.md). The optional native Nginx test uses temporary loopback ports and two processes only for local verification.

## Data boundaries
Portal requests resolve a signed opaque identifier against the sessions table before role lookup. The backup worker removes active sessions from its scratch database. Host reports pass through a field allowlist into evidence/published/latest.json. Only the published subdirectory is available to the dashboard. See [the audit](docs/AUDIT.md) for verification limits.

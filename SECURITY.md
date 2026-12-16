# Security review
Pre-release teaching environment. Use only synthetic records on a trusted, dedicated host. Report problems privately to the instructor with minimal redacted reproduction steps. No public vulnerability reports containing credentials or personal information.

|Threat|Boundary and mitigation|Remaining exposure|
|---|---|---|
|Anonymous or cross-department access|Werkzeug hashes, parameterized queries, fresh role lookup, explicit administrator test on audit, authorization per download|Fixed training identities, no MFA or login throttling|
|Traversal and injection|Integer IDs, resolved parent check, Jinja escaping, CSP and restricted static directory|Trusted operator controls data and code|
|CSRF and session theft|Random session key, form token comparison, rotation on login, HttpOnly, SameSite Lax, 30-minute session lifetime, no-store|HTTP is plaintext. The signed cookie carries a random session identifier. Server-side digest deletion revokes it on logout. A copied cookie can still be used before logout or expiry. Set Secure for HTTPS|
|Credential leakage|Separate key volumes, generated passwords, no passwords in Git, CLI reports exclude secrets, audit uses fixed messages|Operator can read demo passwords. Do not record terminal output or share raw logs|
|Network access|Loopback binds, no backend ports, internal bridges, SSH forwarding on VPS|Local users can view dashboard. NPM and Kuma bridge zones. Never expose management UIs publicly|
|Host takeover|Web services have no Docker socket. First-party apps run non-root with dropped capabilities. CLI uses fixed service names, argument arrays and timeouts|Docker operators and trusted third-party images remain powerful. Use a dedicated Docker context|
|Unsafe operations|No HTTP commands, shutdown preserves volumes, demo targets only website, project directory guard, recovery into scratch|Project name and Docker context must be dedicated. Explicit approval required before destructive changes|
|Backup disclosure|Network-disabled worker, read-only source, separate password volume, encrypted repository|Database contains password hashes. Host compromise can expose both keys and archives|
|Dependency drift|Pinned direct dependencies and image tags, CI and Dependabot|Tags can change. Review advisories, rebuild and rerun live acceptance before classroom use|

Never share evidence without reviewing timestamps, private IPs and topology. Keep .env, key material, Terraform state and database files out of commits. Do not grant extra capabilities, disable host security or open public ports to fix setup.

## Deployment verification
The validator checks port mappings, networks, the complete mount map, named-volume sources, expected profiles, first-party restrictions and privileged flags. It checks these deployment invariants only. Review images, source paths and all other mount contents separately. Runtime inspection checks bindings and network membership using selected Docker fields. Avoid sharing full Compose or Docker inspect output.

## Audit follow-up
Use a dedicated local Docker socket and a current engine. [Docker documents a loopback exposure caveat before version 28](https://docs.docker.com/engine/network/port-publishing/). Reject an unexpected Docker context. Inspect the target host before using a local socket that may itself be forwarded. Existing volumes can outlive ownership labels on containers. Never reuse the project name for unrelated labs.

Keep the dashboard and all admin interfaces private. Only evidence/published is mounted into the dashboard. Event archives and JUnit XML may contain machine details. Treat the host filesystem and operator as trusted. The portal uses fixed-lifetime revocable sessions alongside [Flask cookie protections](https://flask.palletsprojects.com/en/stable/web-security/). There is no distributed rate limiter or public-facing identity service. A database restore starts with no active sessions for snapshots made by this version. See [the audit](docs/AUDIT.md).

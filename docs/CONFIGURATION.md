# Configuration ownership
Compose reads .env at the root. COOKIE_SECURE accepts 0 or 1 and defaults to 0 for local HTTP. Only set 1 behind functioning HTTPS, then recreate portal. HTTP-only CLI login checks require local mode. Never put credentials in .env.example.

NPM persists in proxy_data and certificates, Kuma in kuma_data. Use their UIs for changes. portal_keys holds generated account material and a separate session signing key. backup_keys holds the independent Restic password. Both directories use UID 10001 in the containers. Never mount these volumes into dashboard or website. Repository and portal data are separate volumes. See [recovery](BACKUP_RECOVERY.md).

Keep ports and Compose project name fixed. Changes must also update engine.py, checks.py, guides and tests. Rebuild with up after editing Python or shared styles. Static website files and evidence are read-only bind mounts.

Keep evidence/published readable and traversable by container UID 10001. Only that subdirectory is mounted. The CLI owns the file latest.json. Older evidence/latest.json files are ignored. Run report after upgrading and rebuild services so the changed mount applies.

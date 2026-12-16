# Troubleshoot by symptom

Start with the first failing layer. Use the same checkout and terminal environment that launched the lab. Keep command output private until you have checked for hostnames, credentials and tokens. Never delete volumes, unregister WSL, disable a firewall or stop unrelated services to fix the demo.

## 1. Installation or startup stops

```bash
pwd
python3 --version
docker context show
docker version
docker compose version
df -h .
free -h
ss -lnt
```

- **Missing module or wrong Python.** From the source root run `source .venv/bin/activate`, then `python -m pip install -e '.[dev]'` and `python -m pip check`. Python must be 3.11 or newer. The editable install requires the source directory.
- **Package download or DNS error.** Check network access to PyPI and the container registries. Retry after service is restored. A prepared wheel directory for the same Python version and operating system can be used with `python -m pip install --no-index --find-links "$WHEELHOUSE" -e '.[dev]'`. It must contain setuptools and all transitive dependencies. No wheels ship in this archive.
- **WSL cannot attach ext4.vhdx.** Check `wsl --list --verbose` in PowerShell. Preserve the original distribution and ask the host administrator to locate its disk. Use a prepared Ubuntu host if needed.
- **Docker client only, permission error or remote context.** Confirm the server section of `docker version` responds and Docker integration is enabled for the right WSL distribution. Run the CLI on the host that owns the local socket. Do not make the socket world-writable.
- **Project belongs to another checkout.** Inspect `docker compose ls` and return to the original directory. Identify existing volumes before running another copy. Keep the project name reserved.
- **Port busy or insufficient resources.** Check 8080, 8181 and 3001. Compare available memory and free disk with the planning targets. Use an eligible host instead of terminating other services.
- **Cached images missing or code changed.** Run ordinary `python -m infralab up` with registry access. Use cached mode only after this version has been built.

## 2. Services fail to become healthy

```bash
python -m infralab validate
docker compose ps -a
docker compose logs --tail 60 proxy website portal dashboard kuma
docker compose exec -T website nginx -t
```

Validation checks the rendered file. A runtime mismatch after startup can leave containers running. Stop the lab with `python -m infralab down` if exposure differs from the intended loopback bindings. Inspect bind sources, expected named volumes and permissions for UID 10001. Restore the distributed configuration before retrying.

## 3. Browser shows a default page, 502 or login error

Use the three [Host-header requests](DEPLOYMENT.md). If curl works but the browser fails, check the hosts file on the **browser computer**, the explicit HTTP scheme and port 8080. For a VPS check that SSH forwarding is still connected.

- **Default page** — verify each exact domain in NPM. A request to the bare IP lacks the intended Host header.
- **502** — verify the target is website, portal or dashboard on port 8000, scheme HTTP. Check `python -m infralab network`. A stopped website during the drill needs `python -m infralab demo recover`.
- **401** — visit the office /login route. A new session is required after logout, expiry or upgrade.
- **403** — check the role and document ID. Cross-department denial is expected. Only administrators can view audit records.
- **400 after switching users** — reload the form to get the current CSRF token. For login loops check that COOKIE_SECURE is 0 on local HTTP.
- **Account and key mismatch** — preserve both volumes and recover the matched pair privately. Never reseed over surviving documents.

## 4. Monitoring or isolation evidence is missing

Check [Kuma targets and times](MONITORING.md). Use the internal origin names from Kuma. A monitor using 127.0.0.1 checks its own container. If the website remains down, recover first. When recording fails, verify the monitor's UTC offset, seconds and event order. Do not invent a missing transition.

If `python -m infralab isolation` fails, inspect both origins and bridge membership. Each local health control must return 200. An unexpected cross-zone TCP connection is a failed boundary. A refusal is inconclusive. Preserve the result and investigate before presenting.

## 5. Backup, restore or dashboard problem

- Run `python -m infralab snapshots` and `python -m infralab check` after a successful initial backup. Confirm adequate disk space and that another job is not active. Preserve the original key and repository. Never publish raw backup data.
- For inventory mismatch check [the fixed filenames and database](DATABASE.md). A missing file or checksum failure is a failed drill. Do not substitute a newer empty dataset.
- A newer backup needs a matching restore. Run `python -m infralab restore-test`, compare snapshot IDs, then `python -m infralab report`.
- If the dashboard is blank, unreadable or stale, check `evidence/published/latest.json`, its UTC timestamp and directory traversal permission for UID 10001. Reload the page. Reports older than five minutes are stale. Keep the parent directory private.

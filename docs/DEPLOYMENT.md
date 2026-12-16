# First boot and proxy setup
Run python -m infralab up. This checks the resolved model before building, builds the offline worker, starts services, waits for health checks and verifies the running containers’ actual networks and published ports. A post-start mismatch leaves services running for inspection. Use python -m infralab down to stop the lab. Inspect python -m infralab status. On first start configure administration immediately on your private machine.

For a VPS first forward from the laptop, replacing the SSH destination with your authorized account. Keep the session open.
```bash
ssh -N -L 127.0.0.1:8080:127.0.0.1:8080 -L 127.0.0.1:8181:127.0.0.1:8181 -L 127.0.0.1:3001:127.0.0.1:3001 user@host
```
Open http://127.0.0.1:8181 and complete Nginx Proxy Manager's administrator setup with unique credentials. In Hosts → Proxy Hosts → Add Proxy Host create each row separately. Scheme http, no SSL, caching off. Never route administration ports.

|Domain Names|Forward Hostname|Port|Browser path|
|---|---|---:|---|
|public.infralab.test|website|8000|/|
|office.infralab.test|portal|8000|/login|
|admin.infralab.test|dashboard|8000|/|

Configure [Kuma](MONITORING.md) at http://127.0.0.1:3001. Follow [hostname setup](NETWORK.md). Then
```bash
curl -fsS -H 'Host: public.infralab.test' http://127.0.0.1:8080/
curl -fsS -H 'Host: office.infralab.test' http://127.0.0.1:8080/health
curl -fsS -H 'Host: admin.infralab.test' http://127.0.0.1:8080/health
python -m infralab backup
python -m infralab test
python -m infralab report
```
For ordinary shutdown use python -m infralab down. Repeat up to resume. Named volumes hold configuration and data. Do not add volume removal flags.

## Rehearsal startup
Once all images are present and the normal boot has succeeded, use `python -m infralab up --cached` to avoid a rebuild or registry pull at startup. If images are missing or source changed, run normal up again with connectivity. The cached option does not configure NPM or Kuma.

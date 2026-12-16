# InfraLab demonstration · 13 minutes

**Question for the audience** — If the company site goes down, can staff still access their documents, how do we know, and can we recover yesterday's data?

The timings are a presentation plan. A supported-host rehearsal is still required. Use only a dedicated lab with synthetic accounts. Reserve an approved outage window. Keep the credentials terminal and raw logs off the projector.

## Before the room opens

1. Follow [installation](INSTALLATION.md), [first boot](DEPLOYMENT.md) and [hostname setup](NETWORK.md). Keep the same checkout, Docker context and project name. Build with normal `up` while online.
2. Open [public](http://public.infralab.test:8080/), [office](http://office.infralab.test:8080/login), [dashboard](http://admin.infralab.test:8080/) and [Kuma](http://127.0.0.1:3001). Use the [student guide](USER_GUIDE.md) privately for the generated HR, Finance and administrator passwords. Turn off password saving and close the credentials terminal.
3. Confirm all three monitors have at least two green readings. Set Kuma to display UTC or note its offset. Prepare a second terminal in the checkout with the virtual environment active for emergency recovery.
4. Complete [the live and persistence checks](../TESTING.md) before presenting. Save the actual results and snapshot ID. Make one practice run with `up --cached`. If it fails, resolve the cause while online. Do not clear volumes.

## 0–2 min · Trace one request and start the lab

Use the [architecture diagram](../ARCHITECTURE.md). Point to one kernel, three bridges and five running services. Explain that the backup worker runs only on demand.

```bash
source .venv/bin/activate
python -m infralab up --cached
python -m infralab status
python -m infralab metrics
```

Identify the published proxy and administration ports. A healthy container alone cannot prove that a hostname routes correctly. The metrics describe the environment running the CLI.

## 2–3 min · Show virtual hosting

```bash
curl -fsS -H 'Host: public.infralab.test' http://127.0.0.1:8080/health
curl -fsS -H 'Host: office.infralab.test' http://127.0.0.1:8080/health
curl -fsS -H 'Host: admin.infralab.test' http://127.0.0.1:8080/health
```

Show the Northline website in the browser. The same address and port produced plain `ok`, office JSON and admin JSON. Point out the saved service names in NPM without opening account settings.

## 3–5 min · Prove authorization

Try [the HR file](http://office.infralab.test:8080/documents/2) in a signed-out browser. Expect 401. Sign in as `hr`, open the shared file and HR file, then request [the Finance file](http://office.infralab.test:8080/documents/3) directly. Expect 403. Sign out and show the reverse as `finance`. Finally sign in as `admin` and open the audit log to show the denied downloads. Sign out.

## 5–6 min · Test both network boundaries

```bash
python -m infralab network
python -m infralab isolation
```

Identify the different backend IPs and the shared proxy and monitoring peers. For each bridge show the local HTTP 200 control and the cross-bridge TCP outcome. A working TCP connection fails the check even if HTTP would deny access. A missing control or refused connection is inconclusive. Investigate it before claiming isolation.

## 6–8 min · Observe an outage and recover

Keep Kuma visible. Confirm the website is green. In the lab terminal run

```bash
python -m infralab demo outage
```

Note the CLI request and observation times and the actual HTTP error. While the site is down, show the office still responds.

```bash
curl -fsS -H 'Host: office.infralab.test' http://127.0.0.1:8080/health
```

Record Kuma's first website DOWN event. **Recover promptly even if detection fails.** With a 20-second interval, 5-second timeout and no retries, allow about 25 seconds plus scheduling delay. Do not leave the site stopped to force a result.

```bash
python -m infralab demo recover
```

Confirm HTTP 200 and watch for Kuma UP. If the CLI fails, run `docker compose start website` from this lab and verify the public route. Follow [monitoring](MONITORING.md) to record the two actual monitor timestamps. Missing observations stay unverified.

## 8–10 min · Prove restoration

```bash
python -m infralab backup
python -m infralab snapshots
python -m infralab restore-test
```

Compare the new snapshot ID with the restored ID. Show `integrity` and `sha256_verified`. Expect four files, one database and three synthetic documents. Explain the SQLite backup API, encrypted archive, temporary recovery directory and why a same-disk archive cannot survive disk loss.

## 10–12 min · Present the evidence

```bash
python -m infralab test
python -m infralab report
docker stats --no-stream
```

Reload the dashboard. Point to sample time, routing, authorization, isolation and the matching restore. Distinguish the CLI HTTP observations from operator-entered Kuma timestamps. A warning or absent result must be explained. Show the pre-class persistence result separately.

## 12–13 min · Close

Explain the single-host failure domain. Use the [optional design](CLOUD_INTEGRATION.md) to describe a future authenticated tunnel and separately owned Terraform DNS record. Cloud access is unimplemented. Do not run provisioning commands.

After questions, confirm the site has recovered, sign out of the consoles and stop the lab with `python -m infralab down`. Ordinary shutdown preserves named volumes.

## If the demonstration host fails

Use [troubleshooting](TROUBLESHOOTING.md). Present [recorded native evidence](test-results.json) only as a previous local run. It cannot establish a Docker network or Kuma result. If the optional native binaries are installed, [TESTING.md](../TESTING.md) explains how to rerun the local rehearsal.

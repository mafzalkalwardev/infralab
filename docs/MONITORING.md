# Monitoring and outage evidence

## One-time setup

Visit [Uptime Kuma](http://127.0.0.1:3001) on the private host and create a unique administrator account. Use the built-in local database when prompted. Choose a known display timezone, preferably UTC. Create three HTTP(s) monitors with method GET, accepted status 200, heartbeat 20 seconds, request timeout 5 seconds and zero retries.

|Name|URL entered in Kuma|What it checks|
|---|---|---|
|Northline website|http://website:8000/|Public origin and index|
|Staff office|http://portal:8000/health|Portal process and database query|
|Operations dashboard|http://dashboard:8000/health|Dashboard process only|

Docker resolves these names within Kuma's networks. Browser routes use NPM instead. A green dashboard monitor says nothing about how old its report is. Wait for green readings before the drill.

## Capture and compare

1. Run `python -m infralab demo outage`. The CLI requires a working public route, stops only website, and checks for 502, 503 or 504. A disconnected proxy alone is insufficient. Record the request, command completion and first observed HTTP failure in UTC.
2. Read the first DOWN entry on the website monitor. Note the time and sanitized reason. Check that the office is still UP. Allow roughly a heartbeat plus timeout, about 25 seconds plus scheduling delay. Recover even if detection fails.
3. Run `python -m infralab demo recover`. Verify routed HTTP 200, then note the next website UP time. If the outage command fails during observation, it attempts a targeted restart. Verify actual state before continuing.
4. Only if both transitions were seen, enter the website monitor timestamps including seconds and a timezone. Use ISO 8601 with a trailing Z for UTC or a numeric offset. The following Bash prompts avoid storing credentials or raw logs.

```bash
read -r -p 'Kuma DOWN time in ISO 8601 with offset: ' down_at
read -r -p 'Kuma UP time in ISO 8601 with offset: ' up_at
python -m infralab demo record --down-at "$down_at" --up-at "$up_at"
python -m infralab report
```

The CLI checks the latest successful outage and recovery pair, time order and HTTP codes. It allows second-level display precision. A successful recording confirms that the transcription fits the drill. It does not independently query Kuma. The dashboard labels readings as operator-entered and hides an older pair after a new drill. Keep a redacted monitor history export or screenshot for independent review.

|Observation|Value from this run|
|---|---|
|Stop request and completion UTC|________|
|First HTTP failure UTC and status|________|
|Kuma DOWN UTC and reason|________|
|Office during outage|________|
|Restart request and completion UTC|________|
|First routed HTTP 200 UTC|________|
|Kuma UP UTC|________|

Subtract the stop request time from Kuma DOWN to estimate request-to-detection delay. The actual instant the service stopped may lie inside the command interval. Never infer detection from a proxy error. The [native rehearsal](../TESTING.md) uses real Nginx processes without Kuma.

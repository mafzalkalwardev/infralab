# Trusted operator commands
Run from the checkout with the virtual environment active. CLI uses fixed argument arrays and bounded subprocess calls. Exit 0 means command success, 1 means an unmet check or operation failure and 2 means usage error. report can succeed with missing measurements. Inspect errors in its JSON.

|python -m infralab argument|Equivalent or underlying inspection|
|---|---|
|validate|docker compose --profile jobs config --format json followed by service, port, network and mount policy checks. The CLI only prints service and network names|
|doctor|docker version, docker compose version, docker compose --profile jobs config -q, df -h . and free -h|
|up|Validate, mkdir -p evidence/published, docker compose build backup, docker compose up -d --build --wait --wait-timeout 240, then inspect running networks and ports|
|up --cached|Check the prepared backup image, then docker compose up -d --no-build --pull never --wait --wait-timeout 240 and inspect actual bindings|
|status|docker compose ps -a|
|metrics|uptime, free -h and df -h . in the same environment|
|network|docker network inspect infralab_public_app infralab_private_app infralab_edge|
|isolation|Run both temporary probe containers and save one isolation event. See NETWORK.md|
|demo record|Validate the manually observed website DOWN and UP times against the latest drill. See MONITORING.md|
|demo outage|docker compose stop website|
|demo recover|docker compose start website|
|backup, snapshots, check, restore-test|docker compose run --rm --no-deps -T backup backup (replace last word for other actions)|
|test|See TESTING.md for individual gates|
|down|docker compose down|

Run python -m infralab report after changes or every minute from a trusted terminal. It atomically replaces evidence/published/latest.json and archives timestamped samples. Events retain individual times, durations and results. Reports summarize the latest result per check plus up to 100 recent events. Free-form errors stay in the operator event logs. A successful backup with a different snapshot ID from the latest successful drill produces a warning. The dashboard flags samples older than five minutes. It reads the directory read-only. Rotate old evidence privately after the exercise. Never place unrelated files in evidence.

If Docker is absent, the CLI can use docker-compose on PATH for version, help and configuration checks. Runtime commands still require Docker. Never share raw configuration output, which may include environment values.

The CLI rejects remote Docker contexts and checks existing container ownership. Manual Docker equivalents do not include the CLI guards. Run directly on the lab host using its local socket. Configuration-only commands can use standalone Compose. A 1 exit from doctor can also indicate insufficient resources or an engine version warning.

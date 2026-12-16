# Operator checklist

Use [the setup guide](../README.md) for first boot. This checklist assumes a prepared host and an approved demonstration window.

- [ ] Activate the existing virtual environment. Confirm the checkout, project owner and local Docker context.
- [ ] Run `python -m infralab doctor` and resolve failures.
- [ ] Start with `python -m infralab up --cached`. After code changes use normal up while online.
- [ ] Check status, all three [Host-header requests](DEPLOYMENT.md), three green monitors and both isolation directions.
- [ ] Perform a backup and restore drill. Match IDs and verify four hashes.
- [ ] Hide credentials and open the [timed demo](DEMO.md). Keep an emergency terminal ready.
- [ ] Recover website even if detection fails. Confirm HTTP 200 and record Kuma events only when observed.
- [ ] Refresh report and inspect timestamps. Keep operator events private. Save only redacted evidence for faculty review.
- [ ] Sign out and run `python -m infralab down`. Preserve volumes for the next session.

If any step fails, stop the presentation at that layer and use [troubleshooting](TROUBLESHOOTING.md).

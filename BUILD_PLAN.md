# 14-day plan
Days 1–3 inventory, define boundaries and bring up proxy and static origin. Days 4–5 verify portal policy before adding monitors. Days 6–8 exercise snapshots and CLI recovery. Days 9–10 consume evidence in dashboard. Days 11–12 review exposure and run live acceptance. Days 13–14 rehearse clean install, collect demonstration evidence and release only if all core gates pass. Cloud work waits for verified core. See TASKS.md for dependencies.

## Rehearsal order after local validation
M1 configuration and native route checks passed. Next build on a dedicated Linux engine, inspect actual bindings, configure NPM and Kuma, then run M4, M5 and M7 live gates. Reserve downtime for M3 and persistence. Finish M9 only after collecting the evidence in TESTING.md.

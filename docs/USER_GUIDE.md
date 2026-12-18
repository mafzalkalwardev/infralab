# Student walkthrough
Start from [installation](INSTALLATION.md) and [deployment](DEPLOYMENT.md). In a private terminal only, use the command below to view generated lab logins. Do this before screen sharing. Never copy them into evidence.
```bash
docker compose exec -T portal cat /keys/demo.json
```
At http://office.infralab.test:8080/login use hr, finance or admin with its matching password. Download the shared file and your department file. Visit /documents/3 as hr to see refusal. Sign out before switching. Administrators can see all files and the latest 100 events under Audit log. A 401 on the protected home means visit /login.

Visit http://public.infralab.test:8080/ for the fictional survey company. Run python -m infralab report and refresh http://admin.infralab.test:8080/ to inspect the sample time and latest evidence. A green check describes that event only. Use Kuma for continuous monitoring.

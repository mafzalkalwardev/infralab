# Student walkthrough
Start from [installation](INSTALLATION.md) and [deployment](DEPLOYMENT.md). In a private terminal only, use the command below to view generated lab logins. Do this before screen sharing. Never copy them into evidence.
```bash
docker compose exec -T portal cat /keys/demo.json
```
At http://office.infralab.test:8080/login use hr, finance or admin with its matching password. Download the shared file and your department file. Visit /documents/3 as hr to see refusal. Sign out before switching. Administrators can see all files and the latest 100 events under Audit log. A 401 on the protected home means visit /login.

## Management accounts

Open these addresses in the lab host browser. On the accepted Windows host, run the command above in Ubuntu WSL from `/home/infralab/infralab`.

|Service|Sign-in|
|---|---|
|[Nginx Proxy Manager](http://127.0.0.1:8181/)|Administrator email and password set during proxy setup|
|[Uptime Kuma](http://127.0.0.1:3001/)|Administrator username and password set during monitoring setup|
|[Operations dashboard](http://admin.infralab.test:8080/)|No sign-in. Keep on loopback.|
|[Public site](http://public.infralab.test:8080/)|No sign-in|

Neither management account uses the employee portal credentials. Consult the operator's private setup record. If unavailable, use the product's supported recovery procedure for the installed version. Preserve the data volumes.

Visit http://public.infralab.test:8080/ for the fictional survey company. Run python -m infralab report and refresh http://admin.infralab.test:8080/ to inspect the sample time and latest evidence. A green check describes that event only. Use Kuma for continuous monitoring.

# Reachability
The browser sends the Host header to 127.0.0.1:8080. NPM maps it to a Compose service name. Docker DNS resolves that name inside the matching bridge. No purchased domain or local DNS server is involved.

For browser access add this single line on the **browser computer**, with authorization, to /etc/hosts on Linux or C:\Windows\System32\drivers\etc\hosts on Windows using an elevated editor. Remove just that line after the lab. For WSL with a Windows browser use the Windows file. Alternatively use the curl examples in DEPLOYMENT.md.
```
127.0.0.1 public.infralab.test office.infralab.test admin.infralab.test
```

|Bridge|Members|Boundary|
|---|---|---|
|edge|proxy, kuma, dashboard|normal Docker bridge|
|public_app|proxy, kuma, website|internal|
|private_app|proxy, kuma, portal|internal|

Inspect docker network inspect infralab_private_app or python -m infralab network. Addresses change on recreation. After startup the CLI reads Docker's actual container networks and port bindings, rejecting extra networks or publications. The isolation check runs a temporary container from the local portal image on each application bridge with no application volumes. Each probe requires HTTP 200 from the local origin and attempts a TCP connection to the opposite origin's inspected IPv4 address on 8000. A successful connection fails even if the server would return an HTTP error. Only a timeout or explicit host/network unreachable result counts as a blocked path. Refusal and probe errors fail the check. Event evidence records both directions. Shared peers and the host can still reach multiple zones. Worker uses network_mode none.

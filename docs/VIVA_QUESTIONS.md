# Viva questions and answers

Practice each answer in your own words. When possible, show the evidence named in the answer.

## Architecture and networking

**1. What is a container, and how is it different from a virtual machine?** A container isolates processes using a shared kernel. A virtual machine boots a guest kernel. On WSL2 the Linux containers use the Linux kernel provided by the virtualization environment.

**2. How many servers does this lab require?** One Docker host runs five long-lived services. A sixth service runs only during backup jobs. A host failure can stop everything at once.

**3. How do DNS, an IP address and a port fit together?** A name resolves to an address. The address identifies a network endpoint and the port selects a listener. The browser uses a hosts-file entry for local names. NPM uses Docker DNS for names such as portal.

**4. Why use the same IP and port for three sites?** The reverse proxy reads the HTTP Host header and selects an origin. Show two curl requests to 127.0.0.1:8080 with different Host headers.

**5. Why would 127.0.0.1 fail as the portal target inside NPM?** Loopback refers to the current network namespace. Inside NPM it refers to NPM itself. The correct target is portal on port 8000.

**6. What does a Docker bridge provide?** It connects selected containers. The public and private bridges separate the two applications. NPM and Kuma join both because they need to reach both. Their compromise could affect multiple zones.

**7. How do you prove isolation?** Run the disposable probes in both directions. First establish that a local origin works. Then attempt a TCP connection to the other bridge's inspected IP. A successful connection fails the boundary test. An HTTP 403 still proves connectivity. A missing local control proves nothing.

**8. What does publishing a port mean?** Docker forwards host traffic to a container port. The lab requests loopback bindings for 8080, 8181 and 3001. Backend ports have no host publication. Verify actual bindings after startup.

## Identity and security

**9. How do authentication, authorization and RBAC differ?** Authentication checks identity. Authorization checks permission for a requested action. Role-based access control assigns permissions by role. HR can sign in and still receive 403 for Finance data.

**10. Why test a direct document URL?** Hiding a link does not prevent requests. The server checks the current role before resolving a fixed document filename. A signed-out request gets 401. A signed-in user with the wrong role gets 403.

**11. Why hash passwords and encrypt backups?** The login process verifies a password against a salted digest without decrypting it. Backup data must be recoverable, so it uses reversible encryption with a protected key. The demo credential file is separately restricted to trusted operators.

**12. What prevents a copied cookie from working after logout?** The signed cookie contains an opaque random identifier. The server checks its digest and expiry in SQLite. Logout removes the record. A copied cookie is still a risk before revocation.

**13. What does CSRF protection do?** It requires a session-bound form token for state changes. The portal checks it on login and logout. An invalid form returns 400.

**14. What do HTTPS and TLS add to HTTP?** HTTP defines requests and responses. HTTPS runs HTTP over TLS to authenticate the server and protect confidentiality and integrity in transit. Local HTTP lacks those protections. Keep it private.

**15. Why is the Docker socket absent from the dashboard?** Docker control is highly privileged. A read-only report lets the browser show measurements without providing a path to execute host commands.

## Operations and recovery

**16. What is the difference between health and availability?** An internal origin can be healthy while a proxy hostname is wrong. Kuma checks the internal endpoint. The CLI also checks the browser route. Compare both before diagnosing a fault.

**17. How quickly should monitoring detect failure?** With a 20-second interval, a 5-second timeout and zero retries, budget about 25 seconds plus scheduling delay. Measure the actual event. A proxy 502 alone cannot establish when Kuma detected the outage.

**18. What does the 502 in the demonstration mean?** The proxy could not obtain a valid upstream response. Check the website state and compare office health. Several faults can cause 502, so retain the command and timing evidence.

**19. How is recovery different from backup?** Backup captures data. Recovery reconstructs it. The exercise restores into scratch space, checks all four hashes and checks SQLite integrity. Compare the restored ID to the new snapshot.

**20. Why use SQLite's backup API?** It reads a consistent database snapshot. Copying only a live database file may miss journaled changes. The worker removes active sessions from its staged copy.

**21. What does SHA-256 prove?** Matching digests show that the restored file bytes match the trusted manifest. A manifest created after a file went missing could omit it, so the worker checks the expected inventory too.

**22. What survives ordinary shutdown?** Named volumes retain portal data, credentials, proxy configuration, Kuma data and Restic storage. The host evidence directory survives separately. Demonstrate persistence using the opt-in restart test.

**23. Does this protect against losing the whole disk?** No. The local repository and keys may disappear with the machine. Independent off-host backups and tested key recovery are needed. Service redundancy addresses a different risk.

**24. Why can dashboard data be stale?** The CLI samples the environment it runs in and writes an atomic report. Reloading alone does not collect a new sample. Check the timestamp and run report again. A WSL reading describes WSL's environment.

## Automation and limits

**25. What is Infrastructure as Code?** Versioned files describe infrastructure so changes can be reviewed and repeated. Compose specifies services, networks and volumes. NPM routes and Kuma monitors still have a documented one-time GUI step.

**26. What would Cloudflare Tunnel and Access add?** An outbound connector could carry selected routes to Cloudflare. Access could add an identity gate. The portal would still check roles. This extension is deferred and no public administration route is intended.

**27. What would Terraform manage?** A provider could plan and manage a dedicated test DNS record and track ownership in private state. Keep the record separate from tunnel-managed DNS and obtain authorization before applying changes. No Terraform deployment is included.

**28. What can a successful test suite actually establish?** Only the cases and environments it exercised. Identify skips, distinguish local Nginx from NPM, and show live Docker and Kuma observations separately. A valid Compose file cannot prove a successful deployment.

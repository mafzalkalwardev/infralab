# Portal data model
apps/portal/app.py initializes /data/portal.db with SQLite transactions. users maps a unique name to an explicit role and a Werkzeug password digest. documents maps a stable integer to a department and one filename under /data/documents. IDs 1, 2 and 3 correspond to company, HR and Finance. All authenticated users see company files. Administrators additionally see both departments. The portal re-reads the role for each request.

audit_logs stores UTC time, server-selected actor and event. The audit view orders by descending rowid. This is ordinary mutable lab data. The demo has no schema migration system. Take and test a snapshot before changing schema. Treat missing keys with existing data as an incident and recover matching keys before restarting.

The sessions table maps a SHA-256 digest of an opaque random identifier to actor and expiry. Sign-in issues a fresh identifier and clears expired rows. Sessions last at most 30 minutes. Logout deletes the matching row. A pre-upgrade cookie has no active session and requires a fresh login. Startup adds this table to existing databases and checks generated credentials against account hashes.

This release has a fixed inventory of company.txt, hr.txt and finance.txt in that ID order. Keep these files immutable. Adding departments or files requires changing both the download policy and the backup inventory contract.

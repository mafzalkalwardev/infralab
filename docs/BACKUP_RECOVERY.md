# Encrypted recovery drill
On a running lab execute these in order.
```bash
python -m infralab backup
python -m infralab snapshots
python -m infralab check
python -m infralab restore-test
```
The first backup generates /keys/password and initializes /repository. The worker reads portal_data read-only. It stages a consistent SQLite backup via Connection.backup and copies immutable synthetic files. Each snapshot includes a SHA-256 manifest. Repository encryption and authentication use Restic. The worker runs without networking. Never run concurrent jobs.

Record the snapshot ID, integrity outcome and verified file count. restore-test reads all repository data, restores the newest tagged snapshot into a fresh temporary directory, recomputes all hashes and runs SQLite integrity_check. Expect four verified files for this fixture. Scratch is discarded even on failure. No live file is replaced. A mismatch requires stopping the demonstration and preserving the original repository and keys for inspection.

Take a snapshot before each exercise and at least daily during use. Keep all for the 14-day course, review capacity daily and retain seven daily plus four weekly recovery points thereafter by operator review. No automatic pruning. Obtain explicit approval before deletion. Escrow backup_keys and portal_keys privately and separately from data using approved secure storage. Snapshots exclude these keys, NPM and Kuma. Without the Restic password the archive cannot be recovered. A same-disk repository cannot survive whole-host or disk loss.

## Validation details
Start the portal before the first backup. This worker expects exactly the three synthetic documents, the fixed demo accounts and the corresponding metadata. It rejects missing or additional files and symbolic links. The staged SQLite copy excludes active sessions. Only the staged database is modified. A restored portal therefore requires new logins.

Backup confirms the snapshot ID emitted by Restic against the repository list. The live suite compares the restore ID with the latest listing. The dashboard flags unmatched backup and restore evidence. Inspect the raw operator events privately if clocks changed or a job was interrupted. A successful restore of an older snapshot does not verify a newer backup.

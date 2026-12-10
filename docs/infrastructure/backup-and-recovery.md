# Backup and Recovery

## 1. Purpose

This document describes the backup procedure performed before
introducing additional team members to the shared CG/CI/CD
infrastructure.

The objective was to preserve the existing implementation,
experimental evidence, Jenkins configuration and deployment
environment before modifying access permissions.

## 2. Backup strategy

A component-based backup strategy was selected instead of
a complete virtual machine snapshot.

The available LVM capacity was insufficient for a practical
local snapshot. No partition or filesystem modifications
were performed.

## 3. Backup scope

The backup included:

- Jenkins home directory.
- Jenkins configuration, plugins and build history.
- Deployment retention state.
- Project repositories and working directories.
- System configuration.
- Student account working files.
- Docker images.
- Container configuration metadata.
- System and infrastructure inventory.
- Experimental evidence.

Jenkins was temporarily stopped during the backup of its
home directory to reduce the risk of inconsistent files.

Docker containers remained running.

## 4. Backup protection

The backup was protected using:

- Restricted filesystem permissions.
- SHA-256 integrity verification.
- AES-256 encryption using GPG.
- A separate encrypted copy on the administrator's computer.

The backup archive and its contents are not stored in GitHub.

Backup files may contain sensitive system configuration,
credentials and private experimental evidence. Access must
remain restricted to authorized administrators.

## 5. Backup verification

| Verification | Result |
|---|---|
| Component archives created | PASS |
| Archive integrity checked | PASS |
| SHA-256 manifest verified | PASS |
| Encrypted archive created | PASS |
| Encrypted archive transferred | PASS |
| Local checksum verified | PASS |
| Archive decryption and listing | PASS |
| Jenkins service restarted | PASS |
| Docker service operational | PASS |
| Existing containers preserved | PASS |

The component backup occupied approximately 6.7 GB.

A separate encrypted copy was transferred to the
administrator's computer and successfully verified.

## 6. Recovery procedure

In the event of infrastructure failure:

1. Obtain authorization to perform recovery.
2. Identify the affected infrastructure components.
3. Verify the encrypted backup checksum.
4. Decrypt the archive in a protected environment.
5. Inspect the required backup components.
6. Restore compatible software and configuration.
7. Restore Jenkins files and ownership where required.
8. Restore Docker images where required.
9. Recreate containers using deployment configuration.
10. Verify services, application health and access permissions.

This procedure represents a proposed recovery workflow,
not a completed disaster recovery experiment.

System configuration must not be restored blindly onto
a different operating system or university-managed host.

## 7. Limitations

- No hypervisor-level snapshot was created.
- Full disaster recovery was not tested.
- Recovery time and recovery point objectives were not measured.
- Running container writable layers were not fully backed up.
- In-memory H2 database contents were not preserved.
- Backup integrity does not prove complete recoverability.
- Backup retention and scheduling remain manual.
- Sensitive university-managed configuration requires
  appropriate authorization and handling.

## 8. Conclusion

A verified component-based backup was created before
introducing additional team access.

The backup reduces the risk of losing infrastructure
configuration and experimental evidence during subsequent
development.

Full recovery validation remains future work.

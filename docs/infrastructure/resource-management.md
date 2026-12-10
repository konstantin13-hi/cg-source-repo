# Resource Management

## 1. Purpose

Resource management was introduced to reduce the risk
of individual developer workloads exhausting the resources
of the shared CG/CI/CD virtual machine.

The objective is to preserve infrastructure availability
while allowing parallel development activities.

## 2. Infrastructure capacity

| Resource | Available capacity |
|---|---|
| CPU | 8 virtual CPUs |
| RAM | Approximately 15 GiB |
| Swap | 4 GiB |
| Root filesystem | Approximately 93 GB |
| Filesystem | ext4 |
| Resource management | cgroups v2 |
| Service manager | systemd 255 |

The system provides CPU, memory and process controllers.

## 3. Resource allocation policy

Individual resource limits were configured for both
additional developer accounts.

| Resource | Limit per developer |
|---|---|
| CPUQuota | 200% |
| MemoryMax | 3 GiB |
| MemorySwapMax | 512 MiB |
| TasksMax | 512 |

CPUQuota=200% permits CPU consumption equivalent to
two fully utilized logical CPUs.

It does not reserve or assign two dedicated CPU cores.

The memory limit applies to the aggregate memory usage
of processes within the corresponding user slice.

TasksMax limits the aggregate number of tasks, including
processes and threads.

## 4. Implementation

Resource limits were implemented using persistent
systemd user slice properties.

The configuration procedure was equivalent to:

    systemctl set-property user-UID.slice \
        CPUQuota=200% \
        MemoryMax=3G \
        MemorySwapMax=512M \
        TasksMax=512

The actual UID is resolved from the corresponding
Linux account.

The configuration is persistent across system restarts.

No global user slice limits were introduced.

The administrator account, Jenkins service and existing
Docker deployments were not modified by this procedure.

## 5. Configuration verification

Both developer accounts returned the following values:

    CPUQuotaPerSecUSec=2s
    MemoryMax=3221225472
    MemorySwapMax=536870912
    TasksMax=512

These values correspond to the intended resource policy.

## 6. Runtime verification

During the final infrastructure verification:

- The first developer had two active SSH sessions.
- Both SSH sessions were located within the same
  systemd user slice.
- The configured resource limits were confirmed.
- The second developer had no active session at the
  time of inspection.
- The second developer's persistent resource settings
  were confirmed.

The resource policy therefore applies collectively to
the inspected developer's SSH sessions.

| Verification | Result |
|---|---|
| cgroups v2 support | PASS |
| CPU controller available | PASS |
| Memory controller available | PASS |
| PIDs controller available | PASS |
| Persistent CPU configuration | PASS |
| Persistent RAM configuration | PASS |
| Persistent swap configuration | PASS |
| Persistent task configuration | PASS |
| First developer SSH slice membership | PASS |
| Second developer SSH slice membership | Pending |
| Jenkins service availability | PASS |
| Docker service availability | PASS |

## 7. Disk resource management

Disk quotas were investigated but not implemented.

The home directories reside on the root ext4 filesystem.

The required quota administration tools were not installed.

Filesystem modifications were intentionally avoided
to reduce operational risk on the shared university VM.

Disk usage must therefore be monitored separately.

## 8. Limitations

- Resource limits do not provide complete user isolation.
- CPU quotas do not guarantee dedicated CPU capacity.
- Disk consumption is not restricted by per-user quotas.
- Disk I/O and network bandwidth are not limited.
- Jenkins builds are not covered by developer user slices.
- Resource exhaustion stress tests were not performed.
- Enforcement under maximum load was not experimentally
  measured.
- Persistence after an actual reboot was not tested.
- Runtime slice membership remains to be verified for
  the second developer.

## 9. Conclusion

Persistent per-user resource limits were successfully
configured using systemd and cgroups v2.

The configuration reduces the risk of uncontrolled CPU,
memory, swap and task consumption by developer sessions.

Existing infrastructure services remained operational
after the access and resource management changes.

Additional monitoring and stronger workload isolation
remain possible future improvements.

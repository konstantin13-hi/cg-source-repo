# Deployment Reliability — Experimental Results

## 1. Summary

Increment 7 successfully integrated application health monitoring,
deployment verification, automatic rollback and stable image
retention into the CG/CI/CD pipeline.

Eight integrated Jenkins builds completed successfully.

Both application domains remained operational after the
positive and negative experiments.

## 2. Implementation revisions

| Revision | Contribution |
|---|---|
| cb1ec68 | Spring Boot Actuator integration |
| 30a6ca5 | Docker healthcheck |
| ab9bfba | Ansible deployment verification |
| e8b6abb | Automatic rollback |
| de8b921 | Stable image retention utility |
| fef2994 | Integrated CG/CI/CD v4 pipeline |

## 3. Experiment matrix

| ID | Experiment | Result |
|---|---|---|
| REL-01 | Actuator health, liveness and readiness | PASS |
| REL-02 | Docker healthcheck for healthy application | PASS |
| REL-03 | Docker healthcheck for unhealthy application | PASS |
| REL-04 | Ansible deployment verification | PASS |
| REL-05 | Rejection of unhealthy deployment | PASS |
| REL-06 | Restoration of previous image | PASS |
| REL-07 | Failed first deployment removal | PASS |
| REL-08 | Retention unit tests | PASS |
| REL-09 | Retention dry-run | PASS |
| REL-10 | Protection of container-referenced images | PASS |
| REL-11 | Retention cleanup and idempotency | PASS |
| REL-12 | Eight integrated Jenkins v4 builds | PASS |
| REL-13 | Integrated retention across two domains | PASS |
| REL-14 | Rollback after runtime security gate failure | PASS |

All 14 planned evaluation scenarios passed.

The scenarios represent different levels of evaluation,
including component tests and integrated experiments.

## 4. Application health monitoring

Both generated application domains successfully exposed
Actuator health, liveness and readiness endpoints.

The Docker healthcheck experiment used the same Clinic image
with different runtime configurations.

| Scenario | Observed state | Approximate transition time |
|---|---|---:|
| Correct internal port | Healthy | 30 s |
| Incorrect internal port | Unhealthy | 86 s |

The negative container continued running but failed its healthcheck.

This demonstrates the distinction between container process
availability and application health.

## 5. Ansible deployment verification

The positive deployment verification experiment completed
in approximately 32.6 seconds.

The negative deployment used an application listening on
an unexpected internal port.

The container did not become healthy within the verification
period, and Ansible rejected the deployment.

| Scenario | Duration | Outcome |
|---|---:|---|
| Healthy deployment | 32.6 s | Accepted |
| Unhealthy deployment | 169 s | Rejected |

The negative experiment returned Ansible exit code 2.

## 6. Automatic rollback

An unhealthy candidate was deployed over a previously
verified Clinic application.

Ansible detected the unhealthy state, restored the exact
previous image ID and verified application health and readiness.

The overall experiment duration was 202 seconds.

A separate first-deployment experiment was conducted without
a previous application instance.

The unhealthy candidate was removed automatically.
The overall experiment duration was 171 seconds.

Both negative experiments returned exit code 2, indicating
that the rejected deployment was not reported as successful.

## 7. Retention utility evaluation

The final retention utility passed all 18 automated unit tests.

A Docker integration experiment used six synthetic Clinic image
versions and one University control image.

The experiment verified:

- Dry-run behavior without image or registry modification.
- Preservation of the three most recent stable versions.
- Protection of an older image referenced by a container.
- Preservation of a newer unregistered candidate.
- Isolation between application image repositories.
- Removal of an obsolete unprotected image.
- Idempotency of repeated cleanup.

The synthetic images were removed after the experiment.

The original Docker image inventory was preserved.

## 8. Integrated Jenkins v4 experiments

All eight builds used source revision:

fef2994e97201dff836512ce862a0bbf5c015420

| Build | Application | Duration (s) | Result |
|---:|---|---:|---|
| 1 | University | 161.580 | SUCCESS |
| 2 | Clinic | 130.498 | SUCCESS |
| 3 | University | 138.352 | SUCCESS |
| 4 | Clinic | 135.373 | SUCCESS |
| 5 | University | 137.081 | SUCCESS |
| 6 | Clinic | 137.003 | SUCCESS |
| 7 | University | 136.456 | SUCCESS |
| 8 | Clinic | 143.991 | SUCCESS |

The observed build success rate was 100%.

Every build registered a stable application version and
completed the retention cleanup stage.

## 9. Pipeline duration analysis

| Metric | University | Clinic |
|---|---:|---:|
| Number of builds | 4 | 4 |
| Mean duration (s) | 143.367 | 136.716 |
| Median duration (s) | 137.717 | 136.188 |
| Minimum duration (s) | 136.456 | 130.498 |
| Maximum duration (s) | 161.580 | 143.991 |
| Mean excluding first build (s) | 137.296 | 138.789 |

The overall mean pipeline duration was 140.042 seconds.

The first University build was slower than subsequent builds.
The mean duration of its three repeated builds was approximately
15 percent lower than the first build.

The Clinic application did not demonstrate the same pattern.
Its first build was the fastest Clinic execution.

Dependency and image caching may have influenced these results.
However, cache effects were not isolated experimentally.

These measurements describe pipeline execution time, not
the total software development effort saved by code generation.

## 10. Integrated retention results

The fourth successful build of each application triggered
removal of its oldest stable image.

| Build | Removed image |
|---:|---|
| 7 | cg-university-v4:1 |
| 8 | cg-clinic-v4:2 |

Final stable version inventory:

| Application | Active build | Retained builds |
|---|---:|---|
| University | 7 | 7, 5, 3 |
| Clinic | 8 | 8, 6, 4 |

Docker image inventories and persistent registries were consistent.

Exactly three stable versions remained for each application
under the conditions of this experiment.

No global Docker image pruning was required.

## 11. Runtime security gate rollback

A temporary Clinic deployment was used to evaluate recovery
after a controlled runtime security gate failure.

| Parameter | Value |
|---|---|
| Previous stable build | Clinic 6 |
| Candidate build | Clinic 8 |
| Test port | 8484 |
| Candidate health | Healthy |
| Candidate readiness | UP |
| Injected security gate exit code | 1 |
| Rollback result | SUCCESS |
| Final Ansible exit code | 2 |
| Total experiment duration | 66 s |

Previous image ID:

sha256:85d478356ad33249c672d579df47c2c1ef00874646496ad83cd7dbf8d48bf82c

Candidate image ID:

sha256:573bf4fc214644a8637fdd16b3c761e2f8ffff9589872ff6bf8be755d35c80cf

The candidate successfully passed health and readiness
verification before the injected security failure.

Ansible restored the exact previous image ID.

The restored application passed Docker health monitoring
and Actuator health and readiness verification.

The final deployment status remained failed, despite
successful recovery.

The original Clinic and University v4 instances remained healthy.

The temporary test container was removed and the modified
security script was restored after the experiment.

## 12. Runtime infrastructure verification

Snapshot collected on 2026-12-05 at 15:14:37 UTC.

| Metric | Clinic v4 | University v4 |
|---|---:|---:|
| Active build | 8 | 7 |
| Docker health | Healthy | Healthy |
| Actuator health | UP | UP |
| Liveness | UP | UP |
| Readiness | UP | UP |
| Image disk usage | 535 MB | 535 MB |
| Image content size | 161 MB | 161 MB |
| Memory usage | 215.5 MiB | 219.4 MiB |
| Memory limit | 768 MiB | 768 MiB |
| CPU snapshot | 0.14% | 4.97% |
| Process count | 31 | 31 |

Combined memory usage of the two v4 applications was 434.9 MiB.

Infrastructure snapshot:

| Metric | Value |
|---|---:|
| Running containers | 10 |
| Docker images | 29 |
| Docker image storage | 8.45 GB |
| Reclaimable image storage | 133 MB |
| Root filesystem size | 93 GB |
| Available filesystem space | 63 GB |
| Filesystem utilization | 30% |

These values include earlier experimental application versions
and supporting security scanner images.

The resource measurements are instantaneous observations.

## 13. Research question evaluation

| Research question | Observed result |
|---|---|
| RQ1 | Health endpoints generated for both domains |
| RQ2 | Healthy and unhealthy deployments distinguished |
| RQ3 | Previous image restored after both tested failure types |
| RQ4 | Obsolete images removed with protection mechanisms |
| RQ5 | Reliability mechanisms integrated successfully in v4 |

The results support the feasibility of automated deployment
reliability within the evaluated CG/CI/CD architecture.

## 14. Evidence integrity

Evidence directories:

- healthcheck/
- verification/
- rollback/
- retention/
- v4/
- zap-rollback/

The archived evidence package was approximately 238 KB.

Archive SHA-256:

2eb4c32b53ee4a1996e2903aabfd86e2b284c53349fbe6ff0a26d24134512b44

All files listed in the global checksum manifest were verified
successfully on the VM and on the local workstation.

Raw evidence remains outside the public source repository.

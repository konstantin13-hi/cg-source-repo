# Deployment Reliability — Limitations

## 1. Experimental scope

The evaluation covers two relatively small generated
Spring Boot applications deployed on one virtual machine.

The results do not establish reliability for distributed,
large-scale or heterogeneous application architectures.

## 2. Rollback and application data

Rollback restores a previously verified container image.

It does not restore application data, database transactions
or external service state.

The evaluated applications use an in-memory H2 database.

Production systems require separate persistence, backup,
database migration and recovery mechanisms.

## 3. Service availability

The deployment strategy replaces an existing container.

Zero-downtime deployment is not guaranteed.

Blue-green deployment, rolling updates and traffic switching
were not implemented.

Reported experiment durations include deployment, verification
and recovery operations. They are not isolated measurements
of recovery time or service downtime.

## 4. Health monitoring coverage

Docker and Actuator health endpoints provide evidence
of application availability and readiness.

They do not prove complete functional correctness,
business rule compliance or performance under load.

Docker health status alone does not automatically trigger
rollback after the deployment process has completed.

## 5. Runtime security fault injection

The negative runtime security experiment used a controlled
replacement of the security scanner script.

It demonstrated rollback after a non-zero security gate
exit code.

It did not demonstrate detection of a specific vulnerability
by OWASP ZAP.

The experiment executed the Ansible deployment mechanism
directly rather than an entire negative Jenkins v4 build.

The existing ZAP warning policy does not reject every
reported warning.

## 6. Retention policy limitations

The retention policy targets three stable versions
per application.

Additional images may be preserved when referenced by
containers, when sharing protected image identities or
when representing newer unregistered candidates.

The registry is stored on the Jenkins host filesystem.

Docker operations and registry updates do not form
a single atomic transaction.

File locking protects cooperating retention utility
processes but does not prevent external Docker operations.

Concurrent deployment and cleanup by independent jobs
or administrators were not evaluated.

The integrated pipeline serializes its own builds.

## 7. Failure handling boundaries

Rollback is implemented inside the Ansible deployment
and runtime security verification block.

A failure during subsequent stable version registration
does not automatically invoke the same rollback mechanism.

Retention cleanup failure can mark the Jenkins build
as unstable without reverting the deployed application.

Recovery from abrupt process termination, VM failure,
Docker daemon failure or interrupted deployment
was not experimentally evaluated.

## 8. Pipeline timing

Only four successful integrated runs were performed
for each application.

Dependency caches, scanner databases, image layers and
host workload were not independently controlled.

The initial University build was not a fully cold-start
experiment because earlier pipeline versions had already
been executed on the same infrastructure.

The observed duration differences cannot be attributed
exclusively to caching.

Pipeline execution duration is not equivalent to
developer effort or total development time.

## 9. Resource measurements

CPU and memory consumption were collected as snapshots.

No sustained load testing, time-series monitoring or
statistical resource profiling was performed.

Docker images share filesystem layers.

Consequently, the number and reported size of removed
images cannot be directly converted into actual disk
space savings.

## 10. Security reproducibility

Security scanner databases and externally obtained
rule sets may change between executions.

The runtime base image tag is not pinned to an immutable
digest in the generator template.

Identical source revisions therefore do not guarantee
fully identical external dependencies or security results.

## 11. Infrastructure security

Application v4 ports are restricted to the loopback interface.

However, the experimental environment uses a shared Docker
host and privileged Docker access for Jenkins.

This architecture is not equivalent to an isolated
production-grade multi-tenant deployment environment.

Application authentication and authorization remain
outside the scope of this increment.

## 12. Tool compatibility

The Ansible experiments produced a deprecation warning
related to the image_name_mismatch behavior of
community.docker.

The current implementation was tested with
community.docker 3.7.0.

Compatibility must be reassessed before upgrading
to a newer major version.

## 13. Evidence completeness

The evidence package contains the integrated Jenkins logs,
negative deployment logs, container inspection records,
retention experiments and runtime verification snapshots.

The initial successful standalone Ansible deployment
verification was observed during execution, but its
complete console log was not separately archived.

Healthcheck transition times were observed approximately.
The final Docker inspection records do not preserve
the complete transition history.

The evidence archive does not contain every individual
security scanner report from all eight Jenkins v4 builds.

## 14. Future development

The next increment should introduce:

- Automated pipeline stage timing.
- Structured generation and test metrics.
- Security result aggregation.
- Application metrics through Micrometer.
- Prometheus monitoring.
- Host and container resource monitoring.
- Grafana dashboards.
- Machine-readable experimental result export.

These mechanisms should improve the reproducibility
and analytical depth of subsequent experiments.

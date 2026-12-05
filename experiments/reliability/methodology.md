# Deployment Reliability — Experimental Methodology

## 1. Objective

The objective of Increment 7 is to extend the CG/CI/CD pipeline
with automated deployment verification, application health
monitoring, rollback and controlled image retention.

The experiment evaluates whether generated applications can
be deployed, verified, rejected and restored automatically
without manual intervention during normal pipeline execution.

## 2. Research questions

- RQ1: Can application-independent health endpoints be generated
  automatically for different application domains?
- RQ2: Can the deployment process distinguish healthy and
  unhealthy application instances?
- RQ3: Can the previous application image be restored after
  deployment or runtime security verification failure?
- RQ4: Can obsolete application images be removed automatically
  while preserving stable versions and images used by containers?
- RQ5: Can these mechanisms operate together within a single
  parameterized CG/CI/CD pipeline?

## 3. Experimental environment

| Component | Configuration |
|---|---|
| Operating system | Ubuntu 24.04 LTS |
| Architecture | x86_64 |
| Virtual CPUs | 8 |
| RAM | Approximately 15 GiB |
| Jenkins | 2.580.1 |
| Docker | 29.1.3 |
| Ansible Core | 2.16.3 |
| community.docker | 3.7.0 |
| Python | 3.12.3 on VM |
| Spring Boot | 4.1.3 |
| Application Java target | Java 17 |
| Runtime base image | eclipse-temurin:17-jre |
| Database | H2 in-memory |
| Memory limit per application | 768 MiB |
| CPU limit per application | 1 CPU |

Local generator regression tests were also performed on macOS.

The integrated experiments used source revision:

fef2994e97201dff836512ce862a0bbf5c015420

Earlier component experiments were conducted on intermediate
revisions during implementation.

## 4. Application domains

Two application domains were selected:

- University: Student, Course and Teacher.
- Clinic: Doctor, Patient and Appointment.

Both applications were generated from YAML design artifacts
using the same generator and template architecture.

The applications were deployed independently.

| Application | Container | Host port |
|---|---|---:|
| Clinic | cg-clinic-v4 | 8382 |
| University | cg-university-v4 | 8383 |

Application ports were bound to the loopback interface.

## 5. Implemented reliability mechanisms

### 5.1 Application health endpoints

Spring Boot Actuator was integrated into the generator templates.

The generated applications expose:

- /actuator/health
- /actuator/health/liveness
- /actuator/health/readiness

Health details are restricted.

### 5.2 Docker health monitoring

The generated Dockerfile includes a HEALTHCHECK instruction
that queries the application health endpoint.

Configuration:

- Interval: 10 seconds.
- Timeout: 5 seconds.
- Start period: 60 seconds.
- Retries: 3.

Docker health monitoring provides an application-independent
health status for deployment verification.

### 5.3 Deployment verification

Ansible deploys the application container and waits until
Docker reports a healthy state.

The deployment is subsequently verified using HTTP health
and readiness endpoints.

A running container alone is not considered sufficient
evidence of a successful deployment.

### 5.4 Automatic rollback

Before replacing an existing application, Ansible records
the exact image ID of the previous healthy deployment.

If deployment verification or the runtime security gate fails,
the previous image is restored and verified.

The failed candidate remains rejected even when recovery succeeds.

If no previous deployment exists, the failed candidate
container is removed.

### 5.5 Stable image retention

A Python retention utility maintains a persistent registry
of verified application versions.

The retention policy preserves the three most recent stable
versions of each application.

Images referenced by existing containers are protected.
Newer unregistered candidates are also preserved.

Cleanup is restricted to the selected application repository.
Global Docker pruning is not used.

The utility supports dry-run execution, atomic registry updates
and per-application file locking.

### 5.6 Integrated pipeline

Jenkinsfile.v4 combines:

1. Source checkout and application configuration.
2. Secret detection.
3. Python environment preparation.
4. Reliability utility tests.
5. Design artifact validation.
6. Application generation.
7. Generation conformance evaluation.
8. Static security analysis.
9. Application build and tests.
10. Docker image creation.
11. Container security scanning.
12. Ansible deployment and verification.
13. Runtime security verification within the deployment block.
14. Stable version registration.
15. Retention cleanup.

The runtime security gate executes inside the Ansible deployment
block so that its failure can trigger rollback.

Stable version registration occurs only after successful
deployment and runtime security verification.

## 6. Experimental design

### 6.1 Component experiments

Individual reliability mechanisms were tested before integration.

Positive scenarios verified normal application startup,
health verification and retention behavior.

Negative scenarios included:

- An application listening on an unexpected internal port.
- Deployment of an unhealthy image.
- Failure during the first deployment.
- Failure of a candidate with a previous healthy deployment.
- Retention of images referenced by existing containers.

The retention utility was additionally evaluated using
18 automated unit tests.

### 6.2 Integrated positive experiments

Eight Jenkins v4 builds were executed on the same source revision.

The applications were selected alternately:

University, Clinic, University, Clinic,
University, Clinic, University, Clinic.

Four successful builds per application were required to
exercise the three-version retention threshold.

Build duration was obtained from Jenkins build metadata.

Caches were not cleared between runs. The experiment therefore
represents repeated execution in an existing CI/CD environment,
rather than controlled cold-start benchmarking.

### 6.3 Runtime security failure experiment

A separate local repository copy and temporary Clinic container
were used for controlled fault injection.

The previous deployment used Clinic build 6.
The candidate used Clinic build 8.

Both images had previously passed the integrated pipeline.

The runtime security script was temporarily replaced with a
test script that verified candidate health and returned exit code 1.

The Ansible rollback implementation remained unchanged.

The experiment was successful if:

- The candidate was deployed and healthy before rejection.
- The security gate returned a non-zero exit code.
- The previous exact image ID was restored.
- The restored application was healthy and ready.
- Ansible reported deployment failure.
- Existing v4 application instances remained healthy.

This experiment evaluates failure handling rather than
vulnerability detection by OWASP ZAP.

## 7. Evaluation metrics

| Metric | Measurement |
|---|---|
| Build success rate | Successful builds / total builds |
| Pipeline duration | Jenkins build metadata |
| Application health | Docker and Actuator status |
| Rollback correctness | Exact restored image ID |
| Failure propagation | Process exit codes |
| Retention correctness | Registry and Docker image inventory |
| Application isolation | Independent containers and repositories |
| Resource consumption | Docker statistics snapshot |
| Image size | Docker image inventory |
| Evidence integrity | SHA-256 verification |

## 8. Evidence management

Experimental evidence includes console logs, container inspection
records, image inventories, registry snapshots, unit test results,
fault injection scripts and experiment summaries.

Raw evidence is maintained outside the public source repository.

The evidence package was archived and verified using SHA-256.
A second verified copy was transferred to the local workstation.

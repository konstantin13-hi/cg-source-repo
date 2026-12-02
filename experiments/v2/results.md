# CG/CI/CD Pipeline v2 — Experimental Results

## 1. Experiment Overview

The experiment was conducted on 2026-12-02 using the parameterized CG/CI/CD pipeline implemented in Jenkinsfile.v2.

Both applications were generated, evaluated, built, tested, containerized and deployed using the same source revision.

- Git tag: milestone-v2-cg-cicd
- Commit: b2dd68774e66eed64e17b6b60c39148ce878fd84
- Jenkins job: cg-cicd-v2
- Clinic build: #7
- University build: #8

Both Jenkins builds completed successfully.

## 2. Input Model Characteristics

| Metric | Clinic | University |
|---|---:|---:|
| Entities | 3 | 3 |
| Attributes, including identifiers | 9 | 9 |
| Relationships | 2 | 1 |
| Use cases | 8 | 7 |
| Generated files | 19 | 19 |
| Main Java source files | 13 | 13 |
| Java test files | 1 | 1 |

The applications represent different business domains while maintaining comparable structural complexity.

No modifications to the generator, templates, pipeline or deployment playbook were required between the two experimental runs.

## 3. Pipeline Execution Results

| Pipeline stage | Clinic #7 | University #8 |
|---|---|---|
| Checkout | SUCCESS | SUCCESS |
| Configure application | SUCCESS | SUCCESS |
| Python environment setup | SUCCESS | SUCCESS |
| Design artifact validation | SUCCESS | SUCCESS |
| Application generation | SUCCESS | SUCCESS |
| Generated structure verification | SUCCESS | SUCCESS |
| Generation conformance evaluation | SUCCESS | SUCCESS |
| Maven build and test | SUCCESS | SUCCESS |
| Docker image build | SUCCESS | SUCCESS |
| Ansible deployment | SUCCESS | SUCCESS |
| Artifact archiving | SUCCESS | SUCCESS |
| Final Jenkins status | SUCCESS | SUCCESS |

## 4. Automated Generation Conformance

The generation evaluator performs static checks of the generated Java source code against the input YAML model and use case definitions.

| Metric | Clinic | University |
|---|---:|---:|
| Total checks | 49 | 50 |
| Passed checks | 49 | 50 |
| Failed checks | 0 | 0 |
| Conformance | 100% | 100% |
| Quality gate | SUCCESS | SUCCESS |

The evaluator verifies selected structural properties, including:

- Entity classes.
- Attribute names and Java types.
- Entity identifiers.
- Validation annotations.
- Relationships.
- Required LocalDate imports.
- Repository, service and controller structure.
- REST controller mappings.
- Expected and unexpected CRUD operations.

The evaluation reports were generated as generation-report.json and archived by Jenkins.

The achieved conformance percentage indicates that all implemented checks passed. It does not imply complete functional correctness or full compliance with all application requirements.

### Negative Evaluation Scenario

An additional local experiment was performed by intentionally removing the required LocalDate import from the generated Clinic Appointment entity.

| Metric | Original output | Modified output |
|---|---:|---:|
| Total checks | 49 | 49 |
| Passed checks | 49 | 48 |
| Failed checks | 0 | 1 |
| Conformance | 100% | 97.96% |
| Evaluator status | SUCCESS | FAILURE |
| Evaluator exit code | 0 | 1 |

The evaluator correctly identified the missing import.

This experiment demonstrates the ability of the evaluator to detect the previously identified generation defect before compilation.

The negative scenario was executed locally rather than as a complete Jenkins pipeline run.

## 5. Compilation and Testing Results

Both generated applications were compiled using Java 21 with Java 17 as the compilation target.

| Metric | Clinic | University |
|---|---:|---:|
| Compiled main source files | 13 | 13 |
| Compiled test source files | 1 | 1 |
| Tests executed | 1 | 1 |
| Failures | 0 | 0 |
| Errors | 0 | 0 |
| Skipped tests | 0 | 0 |
| Test execution time | 6.224 s | 6.120 s |
| Maven execution time | 11.325 s | 11.019 s |
| Build status | SUCCESS | SUCCESS |

The generated Spring Boot application context tests passed for both applications.

Executable JAR artifacts were successfully produced and subsequently used during Docker image construction.

The current test suite verifies application context initialization but does not provide comprehensive business logic or REST API test coverage.

## 6. Execution Time Measurements

| Operation | Clinic #7 | University #8 |
|---|---:|---:|
| Repository checkout | Approx. 2 s | Approx. 2 s |
| Python environment setup | Approx. 6 s | Approx. 5 s |
| Application generation | Below timestamp resolution | Below timestamp resolution |
| Conformance evaluation | Below timestamp resolution | Below timestamp resolution |
| Maven execution | 11.325 s | 11.019 s |
| Docker image build | Approx. 12 s | Approx. 12 s |
| Ansible deployment | Approx. 2 s | Approx. 3 s |
| Observed pipeline interval | Approx. 41 s | Approx. 39 s |

The Clinic pipeline console timestamps range from 02:18:49 to 02:19:30.

The University pipeline console timestamps range from 02:23:48 to 02:24:27.

Maven execution times are reported directly by Maven. Other durations are estimated from Jenkins console timestamps.

The observed pipeline intervals exclude any unrecorded initialization, queueing or finalization overhead.

Both runs reused cached dependencies and existing Docker base image layers. The measurements therefore represent warm-cache execution conditions rather than clean infrastructure initialization.

## 7. Docker Image Construction

| Parameter | Clinic | University |
|---|---|---|
| Image tag | cg-clinic:7 | cg-university:8 |
| Image ID | a901bcbbbd63 | 8a12193dd5fe |
| Base image | eclipse-temurin:17-jdk | eclipse-temurin:17-jdk |
| Base image ID | fe947d993c32 | fe947d993c32 |
| Build context | 49.06 MB | 49.06 MB |
| Internal application port | 8080 | 8080 |
| Image build status | SUCCESS | SUCCESS |

Both Docker images were successfully created using the generated Dockerfile and Maven artifacts.

The Docker build context size must not be interpreted as the final Docker image size.

## 8. Ansible Deployment Results

The same Ansible deployment playbook was executed with different application parameters.

| Parameter | Clinic | University |
|---|---|---|
| Container name | cg-clinic | cg-university |
| Docker image | cg-clinic:7 | cg-university:8 |
| Host port | 8082 | 8083 |
| Bind address | 127.0.0.1 | 127.0.0.1 |
| Configured memory limit | 768 MiB | 768 MiB |
| Configured CPU limit | 1 CPU | 1 CPU |
| Restart policy | unless-stopped | unless-stopped |

Both Ansible executions produced the following play recap:

- Successful tasks: 2
- Changed tasks: 1
- Failed tasks: 0
- Unreachable hosts: 0

Application-specific deployment parameters allowed the applications to operate independently on the same virtual machine.

## 9. Runtime Verification

After deployment, the applications were manually verified using Docker commands and HTTP requests.

| Application | Container | Host port | Endpoint | Final HTTP status |
|---|---|---:|---|---|
| University v1 | generated-app | 8080 | /api/students | 200 |
| Clinic v2 | cg-clinic | 8082 | /api/patients | 200 |
| University v2 | cg-university | 8083 | /api/students | 200 |

All three containers were observed running simultaneously.

The previously deployed University v1 application remained operational during both v2 deployments.

### Application Readiness Observation

The first HTTP request to University v2 failed with a connection reset while the application was still initializing.

The application startup log subsequently reported:

- Spring Boot startup time: 15.291 seconds.
- Total process runtime at startup completion: 17.109 seconds.

A subsequent HTTP request returned HTTP 200.

This observation demonstrates that successful container creation does not necessarily indicate application readiness.

The current pipeline does not automatically wait for the deployed application to become ready before reporting success.

## 10. Resource Consumption

The following Docker statistics were collected while all three containers were running.

| Application | CPU usage | Memory usage | Memory limit |
|---|---:|---:|---:|
| University v1 | 0.18% | 327.4 MiB | 15.62 GiB |
| Clinic v2 | 0.44% | 189.7 MiB | 768 MiB |
| University v2 | 100.31% | 150.1 MiB | 768 MiB |

Total observed container memory consumption was 667.2 MiB.

University v2 was still initializing when these measurements were collected.

Consequently, these values represent an observational resource snapshot rather than a controlled comparison of runtime efficiency.

## 11. Comparison with Baseline v1

The earlier Clinic baseline experiment identified a compilation defect caused by a missing java.time.LocalDate import.

| Criterion | Clinic baseline-v1 | Clinic milestone-v2 |
|---|---|---|
| Model validation | SUCCESS | SUCCESS |
| Application generation | SUCCESS | SUCCESS |
| LocalDate import | Missing | Present |
| Automated conformance evaluation | Not available | 49/49 passed |
| Compilation | FAILURE | SUCCESS |
| Automated tests | Not executed | 1/1 passed |
| Docker image construction | Not reached | SUCCESS |
| Application deployment | Not reached | SUCCESS |
| HTTP verification | Not performed | HTTP 200 |

The baseline Clinic experiment was executed locally, whereas the v2 experiment was executed using Jenkins on the virtual machine.

The comparison demonstrates an improvement in generation correctness and pipeline capabilities. It does not constitute a controlled performance comparison between the two versions.

## 12. Research Question Assessment

| Research question | Assessment |
|---|---|
| RQ1: Cross-domain applicability | Demonstrated for the two selected models |
| RQ2: Structural conformance | All implemented checks passed |
| RQ3: Automated build, test and deployment | Demonstrated successfully |
| RQ4: Independent application operation | Demonstrated successfully |
| RQ5: Identification of limitations | Multiple limitations identified |

## 13. Identified Technical Limitations

The experiment revealed several areas requiring further development:

- Missing automated application readiness verification.
- Container execution with root privileges, observed in University v2.
- Enabled H2 database console.
- Enabled Spring JPA open-in-view configuration.
- Deprecated Docker legacy builder.
- Limited automated functional test coverage.
- Missing integrated security assessment.
- Missing continuous resource monitoring.
- Missing automated rollback and image retention mechanisms.

These limitations will be addressed through subsequent pipeline increments.

## 14. Conclusion

The experimental results demonstrate the technical feasibility of a parameterized CG/CI/CD pipeline integrating model-driven code generation, automated structural conformance evaluation, continuous integration and automated container deployment.

Two applications representing different business domains were successfully processed using the same pipeline implementation and source revision.

The experiment also demonstrated that independently deployed generated applications can operate simultaneously on shared infrastructure.

The results provide a reference milestone for subsequent DevSecOps integration, infrastructure improvements and comparative experiments.

Further experiments are required to evaluate broader domain applicability, functional correctness, security, reproducibility, scalability and development time savings compared with manual software implementation.

## 15. Additional Post-Initialization Runtime Measurements

A supplementary runtime measurement was conducted on 2026-12-02 at 01:38:55 UTC, after all deployed applications had completed initialization.

### Resource Consumption

| Metric | University v1 | Clinic v2 | University v2 |
|---|---:|---:|---:|
| CPU usage | 0.26% | 0.15% | 0.28% |
| Memory usage | 327.4 MiB | 189.8 MiB | 203.8 MiB |
| Memory limit | Host capacity | 768 MiB | 768 MiB |
| CPU limit | Unrestricted | 1 CPU | 1 CPU |
| PIDs | 44 | 31 | 31 |
| HTTP status | 200 | 200 | 200 |

The combined observed memory consumption of all three containers was 721.0 MiB.

Both v2 containers were confirmed to have a configured memory limit of 805306368 bytes, a CPU limit of 1000000000 NanoCPUs and an unless-stopped restart policy.

### Docker Image Size

| Image | Image ID | Disk usage | Content size |
|---|---|---:|---:|
| generated-app:10 | a9e961bff96d | 776 MB | 256 MB |
| cg-clinic:7 | a901bcbbbd63 | 776 MB | 256 MB |
| cg-university:8 | 8a12193dd5fe | 776 MB | 256 MB |
| eclipse-temurin:17-jdk | fe947d993c32 | 689 MB | 217 MB |

Docker images share underlying layers. Individual image disk usage values should therefore not be summed to estimate total physical storage consumption.

### Observations

University v2 exhibited approximately 37.8% lower memory consumption than University v1 in this particular measurement.

However, the containers differ in resource limits, uptime and execution history. Consequently, the observed difference cannot be attributed exclusively to pipeline improvements.

All three applications returned HTTP 200, confirming their simultaneous availability at the time of measurement.

These measurements provide an additional reference point for subsequent container hardening, image optimization and infrastructure monitoring experiments.

The original runtime evidence is preserved in evidence/runtime-verification.txt.



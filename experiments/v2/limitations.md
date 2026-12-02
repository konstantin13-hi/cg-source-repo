# CG/CI/CD Pipeline v2 — Limitations and Future Improvements

## 1. Purpose

This document describes the limitations identified during the development and experimental evaluation of the CG/CI/CD pipeline v2.

Reference milestone: milestone-v2-cg-cicd

Commit: b2dd68774e66eed64e17b6b60c39148ce878fd84

The identified limitations provide a basis for subsequent development increments and experimental evaluation.

## 2. Code Generation Limitations

### GEN-001 — Missing LocalDate Import

Status: Resolved

The baseline Clinic experiment revealed a compilation failure caused by a missing java.time.LocalDate import in the generated Appointment entity.

The entity template was corrected to conditionally generate the required import.

Successful compilation of the Clinic application confirmed the correction. An additional negative evaluation scenario demonstrated that the conformance evaluator can detect this defect.

### GEN-002 — Limited Input Model Validation

Status: Open

The current model validator performs basic structural checks but does not comprehensively validate model semantics.

Potential improvements:

- Introduce a formal YAML schema.
- Validate supported data types.
- Validate relationship targets and cardinalities.
- Detect unsupported use case operations.
- Detect inconsistent or incomplete model definitions.
- Provide detailed validation error messages.

### GEN-003 — Limited Application Architecture

Status: Open

The generator currently produces applications based on a predefined Spring Boot architecture.

The supported application structure is primarily focused on entities, repositories, services and REST controllers.

Complex business processes, authorization rules, advanced validation and frontend interfaces are not comprehensively supported.

Future improvements should extend the expressive capabilities of design artifacts and generation templates.

## 3. Automated Evaluation Limitations

### EVAL-001 — Limited Structural Conformance Coverage

Status: Open

The conformance evaluator uses static source code inspection based on regular expressions.

Although both experimental applications achieved 100% conformance, this result only represents successful execution of the implemented checks.

The evaluator does not establish complete semantic correctness, functional correctness or software quality.

Potential improvements:

- Introduce syntax-aware Java source code analysis.
- Detect unexpected generated entities and attributes.
- Validate complete REST endpoint definitions.
- Evaluate consistency between architectural layers.
- Expand negative evaluation scenarios.

### EVAL-002 — Limited Functional Test Coverage

Status: Open

The generated applications currently contain a basic Spring Boot application context test.

Successful execution confirms application context initialization but does not comprehensively verify application behavior.

Potential improvements:

- Generate tests from use case definitions.
- Introduce REST API integration tests.
- Verify CRUD operations.
- Test input validation and error handling.
- Verify entity relationship behavior.
- Collect code coverage metrics.

## 4. Continuous Deployment Limitations

### CD-001 — Missing Application Readiness Verification

Status: Open

During University v2 deployment, the Docker container was running before the application was ready to accept HTTP requests.

The initial HTTP request failed with a connection reset. A subsequent request returned HTTP 200 after application initialization.

The Spring Boot startup time was 15.291 seconds.

The current pipeline does not automatically verify application readiness before reporting successful completion.

Proposed improvements:

- Introduce a standardized application health endpoint.
- Implement automatic readiness verification.
- Configure retry intervals and deployment timeouts.
- Report deployment failure when readiness verification fails.

### CD-002 — Missing Automated Rollback

Status: Open

The current deployment process does not automatically restore the previous working application version when a new deployment fails.

Future improvements should include stable version tracking, deployment verification and automatic rollback.

### CD-003 — Missing Image Retention Policy

Status: Open

Docker images are created using build-specific tags.

Without an automated retention policy, repeated pipeline execution may lead to increasing disk consumption.

A proposed retention policy should preserve the three most recent verified stable versions of each application while protecting currently running containers and rollback candidates.

### CD-004 — Limited Deployment Reproducibility

Status: Open

The current implementation uses Git tags to identify source code milestones.

However, source code tags alone do not preserve the complete execution environment.

Docker base image tags and some external dependencies may change over time.

Potential improvements:

- Pin Docker base images by digest.
- Improve dependency version locking.
- Record build environment metadata.
- Preserve image identifiers and deployment manifests.

### CD-005 — Deprecated Docker Build Mechanism

Status: Open

Both experimental Jenkins logs reported that the Docker legacy builder is deprecated.

The current implementation should be migrated to Docker BuildKit and Buildx.

## 5. Security Limitations

### SEC-001 — Container Execution as Root

Status: Open

The University v2 runtime log confirmed that the application process was started by root inside the container.

The generated Dockerfile does not explicitly configure a non-root runtime user.

Future improvements should introduce a dedicated unprivileged user and apply the principle of least privilege.

### SEC-002 — Enabled H2 Database Console

Status: Open

The application logs confirmed that the H2 database console is enabled.

Although the v2 applications are currently bound to localhost, the database console should not be enabled by default in production-oriented configurations.

### SEC-003 — Missing Integrated Security Assessment

Status: Open

The current pipeline does not include dedicated automated security scanning stages.

Consequently, the experiment does not establish the absence of security vulnerabilities.

Proposed security assessment mechanisms include:

- Secret detection.
- Static application security testing.
- Software composition analysis.
- Container image vulnerability scanning.
- Dynamic application security testing.
- Infrastructure configuration assessment.

Candidate tools include Gitleaks, Semgrep, Trivy and OWASP ZAP.

The final tool selection and security acceptance criteria will be defined during the DevSecOps development increment.

### SEC-004 — Privileged CI/CD Infrastructure

Status: Open

The Jenkins execution account has access to the Docker daemon.

This configuration simplifies local deployment but grants extensive privileges over the host infrastructure.

Future improvements should evaluate stronger execution isolation, restricted permissions and separation of trusted deployment workloads from untrusted builds.

## 6. Infrastructure and Monitoring Limitations

### INF-001 — Missing Continuous Monitoring

Status: Open

Resource consumption was measured manually using Docker statistics.

The current implementation does not continuously collect or visualize infrastructure and application metrics.

Potential improvements include:

- Prometheus for metric collection.
- Grafana for visualization.
- Node Exporter for host metrics.
- cAdvisor for container metrics.
- Spring Boot Actuator and Micrometer for application metrics.

These components represent proposed future improvements rather than the current infrastructure configuration.

### INF-002 — Limited Data Persistence

Status: Open

The generated applications currently use an H2 in-memory database.

Application data is not preserved across container replacement or application restart.

Future improvements should evaluate persistent database configurations and automated database migration mechanisms.

### INF-003 — Single-Host Deployment

Status: Open

Jenkins, Docker and Ansible deployment operations currently execute on the same virtual machine.

This architecture is sufficient for the experimental prototype but introduces shared infrastructure dependencies and limits fault isolation.

### INF-004 — Manual Pipeline Triggering

Status: Open

The experimental builds were triggered manually.

Automatic repository-triggered execution has not been established in the current infrastructure.

Future improvements should evaluate secure webhook integration or alternative repository change detection mechanisms.

## 7. Experimental Methodology Limitations

### EXP-001 — Limited Number of Application Domains

The current end-to-end experiment covers two application domains: Clinic and University.

Both models have comparable structural complexity.

The results cannot be generalized to arbitrary application domains or significantly more complex software systems.

Additional domain models should be introduced in subsequent experiments.

### EXP-002 — Limited Number of Experimental Runs

The reported end-to-end measurements are based on one selected successful deployment run per application at the reference milestone.

Repeated executions are required to evaluate timing variability, reliability and reproducibility.

### EXP-003 — Non-Controlled Performance Measurements

The reported execution times were collected under existing infrastructure and cache conditions.

Container resource measurements were collected at different application lifecycle stages.

The measurements therefore do not establish comparative runtime efficiency.

Future experiments should distinguish cold-cache and warm-cache execution, application startup and steady-state operation.

### EXP-004 — Missing Manual Development Reference

The current experiment demonstrates automated generation and deployment but does not quantify development time savings compared with manual software implementation.

A controlled comparison should include:

- Equivalent functional requirements.
- Comparable application architecture.
- Manual implementation time.
- Design artifact preparation time.
- Generation and pipeline execution time.
- Manual correction and maintenance effort.
- Functional and security assessment results.

### EXP-005 — Limited Baseline Comparability

The original Clinic baseline experiment was executed locally, while the v2 deployment experiment was executed using Jenkins on the virtual machine.

The results demonstrate improved generation correctness and expanded pipeline capabilities but cannot be directly interpreted as a controlled performance comparison.

## 8. Proposed Development Priorities

| Increment | Development area | Expected outcome |
|---|---|---|
| 6 | DevSecOps | Automated security assessment and container hardening |
| 7 | Deployment reliability | Health checks, rollback and image retention |
| 8 | Monitoring and metrics | Automated infrastructure and pipeline measurements |
| 9 | Comparative experiments | Broader domain evaluation and quantitative comparison |

These priorities may be refined based on experimental findings and project requirements.

## 9. Conclusion

The current CG/CI/CD pipeline demonstrates successful automated generation, structural evaluation, compilation, testing, containerization and deployment of applications from two different business domains.

However, the identified limitations prevent the current prototype from being considered a production-ready software delivery platform.

Further development should focus on security, deployment reliability, functional verification, reproducibility and systematic experimental evaluation.

The reference milestone provides a documented foundation against which subsequent improvements can be evaluated.


# CG/CI/CD Pipeline v2 — Experimental Methodology

## 1. Objective

The objective of this experiment is to evaluate the ability of a parameterized CG/CI/CD pipeline to automatically generate, evaluate, build, test, containerize and deploy applications representing different business domains.

The experiment also evaluates the integration of automated model conformance assessment and infrastructure automation using Ansible.

## 2. Research Questions

- RQ1: Can the same CG/CI/CD pipeline process different domain models without modifications to the generator or pipeline implementation?
- RQ2: Does the generated application satisfy the implemented structural conformance criteria?
- RQ3: Can generated applications be automatically built, tested and deployed using Docker and Ansible?
- RQ4: Can multiple generated applications operate simultaneously without disrupting previously deployed applications?
- RQ5: What limitations of the current implementation can be identified through experimental execution?

## 3. Experimental Configuration

- Experiment date: 2026-12-02
- Source branch: develop/v2
- Git tag: milestone-v2-cg-cicd
- Commit: b2dd68774e66eed64e17b6b60c39148ce878fd84
- Jenkins job: cg-cicd-v2
- Pipeline definition: Jenkinsfile.v2
- Execution mode: manually triggered parameterized builds

### Infrastructure

| Component | Configuration |
|---|---|
| Operating system | Ubuntu 24.04 LTS |
| Virtual CPUs | 8 |
| RAM | Approximately 15 GiB |
| Jenkins | 2.580.1 |
| Python | 3.12.3 |
| Java build environment | OpenJDK 21 |
| Java compilation target | Java 17 |
| Maven | 3.8.7 |
| Spring Boot | 3.3.4 |
| Docker | 29.1.3 |
| Ansible Core | 2.16.3 |
| community.docker | 3.7.0 |
| Database | H2 in-memory |

## 4. Experimental Subjects

Two domain models were selected to evaluate the applicability of the pipeline across different application domains.

| Characteristic | Clinic | University |
|---|---:|---:|
| Entities | 3 | 3 |
| Attributes, including identifiers | 9 | 9 |
| Relationships | 2 | 1 |
| Use cases | 8 | 7 |

The Clinic model contains Doctor, Patient and Appointment entities.

The University model contains Student, Course and Teacher entities.

Both applications use the same generator, Jinja2 templates, conformance evaluator, Jenkins pipeline and Ansible deployment playbook.

## 5. Experimental Procedure

For each application, the following pipeline stages are executed:

1. Checkout source repository.
2. Configure application parameters.
3. Set up the Python environment.
4. Validate design artifacts.
5. Generate application source code.
6. Verify generated application structure.
7. Evaluate generation conformance.
8. Build and test the application using Maven.
9. Build the Docker image.
10. Deploy the application using Ansible.

After deployment, the application is manually verified using HTTP requests and Docker inspection commands.

The previously deployed University v1 application remains operational during the experiment.

## 6. Experimental Runs

| Build | Application | Purpose |
|---|---|---|
| #6 | Clinic | Verification of conformance evaluator integration |
| #7 | Clinic | End-to-end CG/CI/CD execution |
| #8 | University | Cross-domain applicability and independent deployment |

Builds #7 and #8 use the same source commit.

Build #6 represents an earlier intermediate pipeline revision and is treated as supporting evidence rather than an equivalent end-to-end deployment run.

## 7. Evaluation Metrics

The following metrics are collected:

- Number of generated files and Java source files.
- Number of conformance checks.
- Number of passed and failed conformance checks.
- Conformance percentage.
- Compilation and test results.
- Maven execution time.
- Docker image build duration.
- Ansible deployment duration.
- Observed pipeline execution interval.
- Docker container configuration.
- Container resource consumption.
- HTTP response status.
- Final Jenkins build status.

The conformance percentage is calculated as:

Conformance (%) = (Passed checks / Total checks) × 100

All implemented conformance checks must pass before the pipeline proceeds to compilation.

## 8. Success Criteria

An experimental run is considered successful when:

- Design artifact validation succeeds.
- Application generation completes successfully.
- All implemented conformance checks pass.
- Maven compilation and tests succeed.
- A Docker image is created.
- Ansible deploys the application without errors.
- The deployed application returns HTTP 200 after initialization.
- Previously deployed applications remain operational.

Cross-domain applicability is demonstrated when both applications satisfy these criteria without changes to the generator or pipeline implementation between runs.

## 9. Measurement Method

Maven execution times are obtained directly from Maven build reports.

Docker build durations, Ansible deployment durations and observed pipeline execution intervals are estimated using Jenkins console timestamps.

Container resource consumption is measured using Docker statistics.

HTTP availability is verified manually using curl.

The measurements represent individual experimental executions under the existing infrastructure and cache conditions. They do not constitute a statistically representative performance benchmark.

## 10. Scope

This experiment evaluates the technical feasibility and cross-domain applicability of the implemented CG/CI/CD approach.

It does not establish complete functional correctness, production readiness, security compliance or development time savings compared with manual implementation.

Automated readiness verification, rollback, security testing, retention management and continuous monitoring remain outside the scope of this experimental milestone.

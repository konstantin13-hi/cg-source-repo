# DevSecOps Pipeline v3 — Experimental Methodology

## 1. Objective

The objective of this experiment is to evaluate the integration of automated security assessment and security quality gates into the CG/CI/CD pipeline.

Pipeline v3 extends the previous CG/CI/CD implementation by introducing automated secret detection, static security analysis, vulnerability assessment, container configuration analysis and passive runtime security assessment.

The experiment evaluates whether security verification can be integrated into a reusable code generation and deployment process without requiring manual security assessment for every generated application.

## 2. Research Questions

- RQ1: Can automated security assessment be integrated into the existing CG/CI/CD architecture?
- RQ2: Can the same security pipeline support multiple application domains?
- RQ3: Can security quality gates automatically reject an insecure generated application?
- RQ4: What additional execution time and infrastructure resources are associated with automated security assessment?
- RQ5: Can security reports be automatically collected and preserved as experimental evidence?

## 3. Relationship to Previous Experiments

The development of pipeline v3 builds upon three previous experimental stages:

1. Baseline CG/CI/CD implementation.
2. Parameterized CG/CI/CD v2 with generation conformance evaluation and Ansible deployment.
3. Manual security assessment and generator-level security hardening.

The manual hardening experiment evaluates the effect of security improvements using controlled vulnerability database snapshots.

The v3 experiment evaluates the automation of security verification within Jenkins.

These experiments are documented separately because their scanning conditions are not identical.

## 4. Source Code Configuration

The automated DevSecOps pipeline was introduced in commit:

`0cb91f3fb92c07e5f4f88a211934435344d53a95`

The pipeline is implemented in:

`Jenkinsfile.v3`

The existing pipeline implementations are preserved:

| File | Purpose |
|---|---|
| Jenkinsfile | Original CG/CI/CD implementation |
| Jenkinsfile.v2 | Parameterized CG/CI/CD with conformance evaluation |
| Jenkinsfile.v3 | Automated DevSecOps extension |
| Jenkinsfile.negative | Isolated negative security experiment |

The negative experimental Jenkinsfile exists only in the dedicated experimental branch.

Historical experiments must be reproduced using their corresponding Git revisions rather than assuming that older Jenkinsfiles automatically restore historical generator templates.

## 5. Experimental Applications

The experiment uses the University and Clinic application domains.

| Parameter | University | Clinic |
|---|---:|---:|
| Entities | 3 | 3 |
| Attributes | 9 | 9 |
| Relationships | 1 | 2 |
| Use cases | 7 | 8 |
| Architecture | Spring Boot REST API | Spring Boot REST API |

The original domain models and use case specifications remain unchanged.

Application selection is implemented using a Jenkins build parameter.

The selected parameter determines the input model, application identifier, Docker image name and deployment port.

## 6. Pipeline Architecture

The v3 architecture combines Continuous Generation, Continuous Integration, Continuous Deployment and automated security assessment.

```mermaid
flowchart TD
    A[Checkout] --> B[Gitleaks]
    B --> C[Configure application]
    C --> D[Setup Python environment]
    D --> E[Validate design artifacts]
    E --> F[Generate application]
    F --> G[Verify generated application]
    G --> H[Evaluate generation conformance]
    H --> I[Semgrep]
    I --> J[Maven build and test]
    J --> K[Build Docker image]
    K --> L[Trivy security quality gate]
    L --> M[Deploy with Ansible]
    M --> N[Runtime readiness verification]
    N --> O[OWASP ZAP]
    O --> P[Successful pipeline completion]
```

The pipeline archives available experimental reports through Jenkins post-build actions, including when a security gate fails.

## 7. Continuous Generation

The Continuous Generation phase consists of:

- Selection of application-specific design artifacts.
- Python environment initialization.
- Installation of generator dependencies.
- Model validation.
- Application generation.
- Verification of generated project structure.
- Generation conformance evaluation.

The generated application is created in a dedicated workspace directory:

`generated-output/`

The generation process produces application source code, configuration files, Maven configuration, a Dockerfile and supporting project files.

The generation conformance evaluator produces a structured JSON report.

## 8. Continuous Integration

The Continuous Integration phase verifies the buildability of the generated application.

Maven executes:

```bash
mvn -B clean verify
```

This phase includes Java compilation, execution of the generated automated tests and application packaging.

The generated application is subsequently packaged into a Docker image.

Security verification is performed both before compilation and after container image creation.

## 9. Security Assessment Architecture

Security tools are implemented as reusable shell scripts.

```text
security/
└── scripts/
    ├── gitleaks.sh
    ├── semgrep.sh
    ├── trivy.sh
    └── zap.sh
```

The separation of security scripts from the Jenkinsfile reduces pipeline-specific implementation complexity and allows individual security checks to be executed independently.

All four security tools are executed using Docker containers.

| Tool | Version | Assessment category |
|---|---|---|
| Gitleaks | 8.24.3 | Secret detection |
| Semgrep | 1.120.0 | Static application security testing |
| Trivy | 0.61.1 | Dependency, image and configuration analysis |
| OWASP ZAP | 2.16.1 | Passive runtime security assessment |

## 10. Gitleaks Integration

Gitleaks executes immediately after source repository checkout.

The scanner analyzes the Git history reachable from the selected source revision.

The report is generated in JSON format:

`security-reports/gitleaks.json`

Detected secrets are redacted in the generated report.

The scanner executes without network access.

A non-zero scanner exit code causes the Jenkins stage to fail.

The objective is to prevent detected committed secrets from progressing through subsequent generation and integration stages.

## 11. Semgrep Integration

Semgrep executes after application generation and generation conformance evaluation.

Two independent scanning targets are used:

1. Source repository containing generator code and supporting files.
2. Generated application directory.

The selected rule configuration is:

`p/security-audit`

The scanner uses strict error handling and returns a non-zero exit code when blocking findings are detected.

The following reports are generated:

- `security-reports/semgrep-source.json`
- `security-reports/semgrep-generated.json`

Both scanning results are evaluated before the script determines its final exit status.

If either scan fails, the pipeline is stopped before Maven compilation and Docker image creation.

This approach supports the Shift Left Security principle by identifying security problems at an early stage of application generation and integration.

## 12. Trivy Integration

Trivy executes after Docker image creation and before application deployment.

Three assessment categories are included.

### 12.1 Source Dependency Assessment

The source dependency assessment analyzes the source repository for known dependency vulnerabilities.

Report:

`security-reports/trivy-source.json`

### 12.2 Configuration Assessment

The configuration assessment analyzes generated infrastructure configuration, including the Dockerfile.

Report:

`security-reports/trivy-config.json`

### 12.3 Docker Image Assessment

The generated Docker image is exported into a temporary local archive.

Trivy analyzes the image archive without requiring direct access to the Docker daemon socket from the scanner container.

Report:

`security-reports/trivy-image.json`

The temporary image archive is removed when the scanning script exits.

### 12.4 Security Quality Gate

The Trivy script processes the three JSON reports using Python.

Findings are grouped into the following severity categories:

- CRITICAL.
- HIGH.
- MEDIUM.
- LOW.
- UNKNOWN.

The blocking policy is defined as:

```text
Blocking findings = CRITICAL findings + HIGH findings
```

The security gate passes when the total number of blocking findings is zero.

If one or more blocking findings are reported, the script returns exit code 1.

MEDIUM, LOW and UNKNOWN findings are preserved in the reports but do not independently block deployment under the current policy.

Missing scan results and report processing errors also prevent successful completion of the security stage.

### 12.5 Vulnerability Database Management

The automated pipeline uses a persistent Trivy cache directory associated with the Jenkins execution environment.

This reduces repeated vulnerability database downloads.

Unlike the controlled manual hardening experiment, automated pipeline scans permit vulnerability database updates.

Consequently, vulnerability counts may change over time even when the generated application remains unchanged.

## 13. Continuous Deployment

Application deployment is performed using Ansible.

The existing deployment playbook is located at:

`ansible/playbooks/deploy.yml`

Jenkins provides the following deployment parameters:

- Application name.
- Docker image tag.
- Application port.

Ansible manages the application container using the `community.docker.docker_container` module.

The container configuration includes:

- Application-specific container name.
- Application-specific Docker image.
- Localhost-only port binding.
- Restart policy.
- Memory limit of 768 MiB.
- CPU limit of one CPU.

Deployment is executed only after successful completion of the preceding integration and security stages.

## 14. Runtime Readiness Verification

Before starting the OWASP ZAP assessment, the security script verifies application availability.

The readiness verification uses HTTP requests against an application-specific REST endpoint.

| Application | Readiness endpoint |
|---|---|
| University | `/api/students` |
| Clinic | `/api/patients` |

The script performs up to 60 attempts with a two-second delay between unsuccessful attempts.

Individual HTTP requests have a three-second timeout.

If the application does not become available within the configured retry policy, the runtime security stage fails.

The current implementation uses domain-specific endpoints. A universal application health endpoint is planned for the subsequent deployment reliability increment.

## 15. OWASP ZAP Integration

OWASP ZAP executes after deployment and runtime readiness verification.

The scanner operates in passive baseline scanning mode.

A temporary internal Docker network is created for the application and scanner containers.

The scanner communicates directly with the application container without requiring host networking or publishing scanner ports.

The following reports are generated:

- `security-reports/zap.json`
- `security-reports/zap.html`

The temporary scanner container and network are removed through script cleanup actions.

### 15.1 Runtime Security Policy

The current ZAP integration uses the following exit-code policy:

| Exit code | Pipeline behavior |
|---|---|
| 0 | Pass |
| 2 | Pass with warnings |
| Other non-zero values | Fail |

The current implementation does not independently evaluate the severity of every alert in the JSON report.

Consequently, a warning does not automatically block the pipeline, even if its reported risk level is significant.

The runtime security stage therefore provides automated assessment and exit-code-based enforcement rather than a comprehensive severity-based deployment policy.

Because the assessment occurs after deployment, a failed runtime security stage does not automatically remove or roll back the deployed application.

## 16. Security Quality Gate Summary

| Assessment | Execution phase | Blocking policy |
|---|---|---|
| Model validation | Before generation | Invalid model |
| Generation conformance | After generation | Failed conformance checks |
| Gitleaks | After checkout | Non-zero scanner exit |
| Semgrep | Before compilation | Blocking findings or scan errors |
| Trivy | Before deployment | HIGH or CRITICAL findings, or scan errors |
| Runtime readiness | After deployment | Application unavailable |
| OWASP ZAP | After deployment | Non-zero exit other than warning exit code 2 |

The security policies are complementary rather than interchangeable.

Successful generation conformance does not imply successful security assessment.

Similarly, successful security assessment does not establish complete functional correctness.

## 17. Experimental Infrastructure

The experiment uses the existing development virtual machine.

| Component | Configuration |
|---|---|
| Operating system | Ubuntu 24.04.5 LTS |
| Architecture | x86_64 |
| Virtual CPUs | 8 |
| RAM | Approximately 15 GiB |
| Jenkins | 2.580.1 |
| Docker | 29.1.3 |
| Ansible Core | 2.16.3 |
| Python | 3.12.3 |
| Maven | 3.8.7 |
| Build Java | OpenJDK 21 |
| Target Java | Java 17 |

The Jenkins job is configured to retrieve `Jenkinsfile.v3` from the development branch.

Concurrent builds of the same job are disabled.

The workspace is cleaned before repository checkout.

## 18. Deployment Isolation

The previous experimental deployments are preserved.

| Configuration | Clinic port | University port |
|---|---:|---:|
| CG/CI/CD v2 | 8082 | 8083 |
| Manual security hardening | 8182 | 8183 |
| DevSecOps v3 | 8282 | 8283 |

The v3 application containers use distinct names:

- `cg-clinic-v3`
- `cg-university-v3`

The generated Docker image tags include the Jenkins build number.

This approach prevents the v3 deployment from replacing the existing baseline and manual hardening containers.

The original v1 application remains available on port 8080.

## 19. Positive Experimental Scenarios

Two positive scenarios are defined.

### 19.1 University Application

The University model is processed using the complete v3 pipeline.

The expected outcome is successful generation, conformance evaluation, integration, security assessment and deployment.

### 19.2 Clinic Application

The Clinic model is processed using the same pipeline implementation.

The expected outcome is equivalent successful processing without application-specific modifications to the generator or security scanning scripts, except for the configured model selection and runtime endpoint mapping.

## 20. Negative Experimental Scenario

A controlled security regression is introduced into the Dockerfile template.

The original non-root execution instruction:

```dockerfile
USER 10001:10001
```

is replaced with:

```dockerfile
USER root
```

The modification is preserved in the dedicated branch:

`experiment/security-gate-negative`

The experiment uses commit:

`a68d115a0b60497388b8dd54359ce8617c6940af`

The dedicated Jenkins job is:

`cg-cicd-security-negative`

The experimental pipeline uses the Clinic application model.

The deployment and runtime security stages are intentionally removed from the experimental Jenkinsfile to prevent the execution of the insecure application.

The original security scanning scripts remain unchanged.

The initial expectation is that Trivy will identify the root execution configuration and reject the generated image.

An earlier rejection by another security gate also satisfies the general objective of preventing the insecure configuration from progressing through the pipeline.

The exact blocking stage and detected rule are documented separately in the negative experiment results.

## 21. Evaluation Metrics

### 21.1 Generation Metrics

- Model validation status.
- Number of generated files.
- Number of conformance checks.
- Number of passed and failed conformance checks.
- Generation conformance percentage.

### 21.2 Integration Metrics

- Maven build status.
- Number of executed automated tests.
- Number of test failures and errors.
- Docker build status.

### 21.3 Security Metrics

- Number of detected secrets.
- Number of static security findings.
- Number of vulnerability findings by severity.
- Number of configuration findings.
- Number of blocking security findings.
- Security scanner exit codes.
- Runtime security alerts.
- Final security gate status.

### 21.4 Deployment Metrics

- Ansible execution status.
- Container availability.
- HTTP response status.
- Runtime user identity.
- Presence of configured HTTP security headers.
- Cleanup of temporary scanning resources.

### 21.5 Performance Metrics

- Observed pipeline execution time.
- Maven execution time.
- Individual security assessment durations where available.
- Application readiness duration.
- Docker image size.
- Container memory consumption.
- Container CPU utilization.
- Virtual machine disk utilization.

Cache initialization and dependency downloads are documented separately because they influence pipeline execution time.

## 22. Experimental Evidence

The pipeline automatically archives available security reports and generated application files.

The security report directory contains the following expected artifacts for a complete successful execution:

```text
security-reports/
├── gitleaks.json
├── semgrep-source.json
├── semgrep-generated.json
├── trivy-source.json
├── trivy-config.json
├── trivy-image.json
├── zap.json
└── zap.html
```

The generation conformance report is preserved separately within the generated application directory.

JUnit test results are recorded by Jenkins when available.

Failed builds may contain only the reports produced before the blocking stage.

Additional experimental evidence includes Jenkins console logs, Git revisions, Docker image identifiers and runtime verification output.

Raw security reports must be reviewed before publication in a public repository.

## 23. Acceptance Criteria

The positive experimental scenarios are considered successful if:

1. Both applications are generated successfully.
2. Generation conformance remains at 100%.
3. Existing automated tests pass.
4. All four security tools execute successfully under their configured policies.
5. Trivy reports zero HIGH and CRITICAL findings.
6. Both applications are deployed using Ansible.
7. Selected REST endpoints return HTTP 200.
8. Containers execute as non-root users.
9. Security reports are archived.
10. Temporary runtime scanning resources are removed.

The negative experimental scenario is considered successful if the intentionally introduced insecure configuration produces a blocking security finding and Jenkins terminates with FAILURE.

A successful negative experiment must be distinguished from an unrelated compilation, scanner infrastructure or configuration failure.

## 24. Experimental Interpretation

The experiment evaluates the technical feasibility of integrating automated security verification into the CG/CI/CD architecture.

The results are interpreted within the scope of the selected application domains, scanner configurations and experimental infrastructure.

Successful pipeline execution does not constitute a guarantee of complete application security or production readiness.

Pipeline execution time represents automated processing time rather than total software development effort.

A separate controlled comparison with manual application development is required to quantify development productivity improvements.

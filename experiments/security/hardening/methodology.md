# Security Hardening — Experimental Methodology

## 1. Objective

The objective of this experiment is to evaluate whether security-oriented improvements to the code generation process reduce the number and severity of security findings in automatically generated applications.

The experiment extends the CG/CI/CD v2 pipeline by introducing security improvements at the generator, dependency, container and application configuration levels.

## 2. Research Questions

- RQ1: Can security improvements introduced at the generator level reduce vulnerability findings across different application domains?
- RQ2: Can the generated applications eliminate HIGH and CRITICAL vulnerability findings under the selected scanning conditions?
- RQ3: Can security improvements preserve generation conformance, application buildability and runtime availability?
- RQ4: How do the introduced changes affect Docker image size and container configuration?

## 3. Experimental Applications

Two application domains were selected:

| Parameter | University | Clinic |
|---|---:|---:|
| Entities | 3 | 3 |
| Attributes | 9 | 9 |
| Relationships | 1 | 2 |
| Use cases | 7 | 8 |
| Architecture | Spring Boot REST API | Spring Boot REST API |

Both applications are generated using the same generator and template collection.

The original domain models and use case specifications remain unchanged throughout the experiment.

## 4. Experimental Design

The experiment follows a before-and-after comparative design.

### 4.1 Baseline Configuration

The baseline corresponds to the Git tag `milestone-v2-cg-cicd` and commit `b2dd687`.

The baseline configuration includes:

- Jinja2 3.1.4.
- Spring Boot 3.3.4.
- Java 17 compilation target.
- Eclipse Temurin 17 JDK container image.
- Default root container execution.
- Enabled H2 database console.
- No dedicated HTTP security headers filter.

The baseline Docker images are:

- `cg-clinic:7`
- `cg-university:8`

### 4.2 Hardened Configuration

The final hardened configuration corresponds to commit:

`f16cf936508dfaa90b76dcf0e713003d2471957b`

The final Docker images are:

- `cg-clinic:security-final`
- `cg-university:security-final`

The hardened applications are generated from the same input artifacts as the baseline applications.

## 5. Security Hardening Interventions

### 5.1 Generator Dependency Hardening

Jinja2 was upgraded from version 3.1.4 to version 3.1.6.

This intervention addresses the following vulnerability findings identified during the baseline dependency scan:

- CVE-2024-56201.
- CVE-2024-56326.
- CVE-2025-27516.

The generator dependency configuration was updated in `requirements.txt`.

### 5.2 Generated Application Dependency Hardening

The Spring Boot version defined in the Maven project template was upgraded from 3.3.4 to 4.1.3.

The web dependency was changed to `spring-boot-starter-webmvc`.

The Java 17 compilation target was preserved.

The modification was introduced at the template level to ensure that subsequently generated applications inherit the updated dependency configuration.

### 5.3 Container Image Hardening

The Dockerfile template was modified to introduce the following improvements:

- Replacement of the Eclipse Temurin 17 JDK base image with the Eclipse Temurin 17 JRE base image.
- Creation of a dedicated application user and group.
- Explicit execution using UID 10001 and GID 10001.
- Assignment of application artifact ownership to the application user.

The objective is to reduce unnecessary runtime components and prevent default root execution.

### 5.4 Application Configuration Hardening

The H2 database console was disabled in the generated application configuration:

```properties
spring.h2.console.enabled=false
```

This reduces the exposure of a development-oriented database administration interface.

### 5.5 HTTP Security Headers

A reusable `SecurityHeadersFilter.java.j2` template was introduced.

The generator creates the corresponding Java filter within the configuration package of each generated application.

The filter introduces the following HTTP response headers:

| Header | Value |
|---|---|
| X-Content-Type-Options | nosniff |
| X-Frame-Options | DENY |
| Cross-Origin-Resource-Policy | same-origin |
| Referrer-Policy | no-referrer |
| Cache-Control | no-store |

The implementation does not require additional application dependencies.

## 6. Security Assessment Tools

The same scanner versions were used for the baseline and final manual security assessments.

| Tool | Version | Purpose |
|---|---|---|
| Gitleaks | 8.24.3 | Secret detection |
| Semgrep | 1.120.0 | Static security analysis |
| Trivy | 0.61.1 | Dependency, image and configuration analysis |
| OWASP ZAP | 2.16.1 | Passive runtime security assessment |

All scanners were executed using Docker containers.

## 7. Vulnerability Database Control

To improve comparability, the baseline and hardened Docker images were assessed using the same Trivy vulnerability database and Java vulnerability database snapshots.

Database integrity was verified using SHA-256 checksums.

The image scans were performed using local image archives with network access disabled and automatic database updates disabled.

This approach reduces the influence of vulnerability database changes on the comparative results.

Semgrep rules, Trivy configuration checks and OWASP ZAP add-ons were not fully frozen. This limitation is documented separately.

## 8. Experimental Environment

The experiments were conducted on the existing CG/CI/CD virtual machine.

| Component | Configuration |
|---|---|
| Operating system | Ubuntu 24.04.5 LTS |
| Architecture | x86_64 |
| Virtual CPUs | 8 |
| RAM | Approximately 15 GiB |
| Docker | 29.1.3 |
| Python | 3.12.3 |
| Maven | 3.8.7 |
| Build Java | OpenJDK 21 |
| Target Java | Java 17 |

The existing baseline deployments were preserved.

The hardened applications were deployed as separate containers using localhost-only port bindings.

| Application | Baseline port | Hardened port |
|---|---:|---:|
| Clinic | 8082 | 8182 |
| University | 8083 | 8183 |

The hardened containers were configured with a memory limit of 768 MiB and a CPU limit of one CPU.

## 9. Experimental Procedure

The experimental procedure consists of the following steps:

1. Preserve the baseline source revision, Docker images and security reports.
2. Identify security findings using the selected scanners.
3. Introduce security improvements into generator dependencies and templates.
4. Regenerate both applications without modifying their domain specifications.
5. Execute model validation and generation conformance evaluation.
6. Build and test the generated applications using Maven.
7. Build the hardened Docker images.
8. Deploy the hardened applications in isolated containers.
9. Verify HTTP availability, response headers and runtime user identity.
10. Verify that the H2 console is no longer available.
11. Repeat the security assessment.
12. Compare baseline and hardened results.
13. Preserve experimental evidence and document limitations.

## 10. Evaluation Metrics

### 10.1 Security Metrics

- Number of detected secrets.
- Number of static security findings.
- Number of vulnerability findings by severity.
- Number of container configuration findings.
- Number and severity of runtime security alerts.
- Number of HIGH and CRITICAL vulnerability findings.

Vulnerability findings are counted as reported package-level occurrences rather than unique CVE identifiers.

### 10.2 Generation and Functional Metrics

- Model validation status.
- Generation conformance percentage.
- Number of passed and failed conformance checks.
- Maven build status.
- Automated test results.
- HTTP response status.

### 10.3 Container Metrics

- Docker image disk usage.
- Docker image content size.
- Runtime user identifier.
- Container memory consumption.
- Container CPU utilization.

Resource measurements are treated as observational snapshots rather than controlled performance benchmarks.

## 11. Comparative Analysis

The relative reduction in vulnerability findings is calculated as:

```text
Reduction (%) = (Baseline findings - Hardened findings)
                / Baseline findings * 100
```

The same calculation is applied to Docker image size.

Security findings are compared separately by severity to distinguish reductions in blocking findings from reductions in lower-severity findings.

The combined hardening interventions are evaluated as a single improvement package. The experiment does not isolate the individual contribution of each intervention.

## 12. Acceptance Criteria

The hardened configuration is considered successful under the selected experimental conditions if:

- Both application models remain valid.
- Generation conformance remains at 100%.
- Both applications build successfully.
- Existing automated tests pass.
- Both applications return HTTP 200 on the selected REST endpoints.
- Containers execute using the dedicated non-root user.
- HIGH and CRITICAL vulnerability findings are reduced to zero in the selected Trivy scans.
- The total number of vulnerability findings decreases.
- The Docker image size decreases.
- The H2 console is disabled.
- The configured HTTP security headers are present.

These criteria describe experimental acceptance conditions and do not constitute a guarantee of complete application security.

## 13. Reproducibility

Experimental reproducibility is supported by preserving:

- Git commit identifiers and milestone tags.
- Original domain models and use case specifications.
- Scanner versions and image digests.
- Vulnerability database metadata and checksums.
- Docker image identifiers.
- Security reports.
- Runtime verification results.
- Experimental methodology and limitations.

The manual hardening experiment is evaluated separately from the automated DevSecOps v3 pipeline because the latter uses dynamically updated vulnerability databases.

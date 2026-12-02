# Security Baseline Experiment — Methodology

## 1. Introduction

This experiment establishes a security baseline for the CG/CI/CD pipeline before the introduction of security hardening mechanisms and automated security quality gates.

The experiment evaluates the security characteristics of the generation infrastructure, generated application source code, software dependencies, Docker images, container configuration, and deployed REST applications.

The baseline provides a reference point for subsequent experiments investigating whether centralized improvements to the code generator and deployment infrastructure can improve the security of applications generated from different domain models.

## 2. Research Objectives

The main objectives of the experiment are:

- Identify security weaknesses in the existing CG/CI/CD pipeline.
- Evaluate the security characteristics of generated applications.
- Identify vulnerabilities inherited from shared dependencies and container images.
- Compare security findings across different application domains.
- Establish quantitative indicators for subsequent before-and-after comparisons.
- Provide experimental evidence supporting the introduction of DevSecOps mechanisms into the pipeline.

## 3. Research Questions

| ID | Research question |
|---|---|
| RQ-S1 | Does the source repository contain detectable secrets or security-related source code weaknesses? |
| RQ-S2 | Do generated applications inherit vulnerabilities from shared software dependencies? |
| RQ-S3 | What security weaknesses are present in generated Docker images and container configurations? |
| RQ-S4 | What security-related issues can be identified in deployed applications through passive dynamic analysis? |
| RQ-S5 | Do applications generated from different domain models exhibit similar security characteristics? |
| RQ-S6 | Which security weaknesses can potentially be addressed centrally through improvements to the generation process? |

## 4. Experimental Baseline

The experiment was performed using the previously established CG/CI/CD v2 milestone.

| Parameter | Value |
|---|---|
| Experiment date | 2026-12-02 |
| Source repository | cg-source-repo |
| Source tag | milestone-v2-cg-cicd |
| Source commit | b2dd68774e66eed64e17b6b60c39148ce878fd84 |
| Pipeline version | v2 |
| University Jenkins build | 8 |
| Clinic Jenkins build | 7 |
| Deployment mechanism | Ansible and Docker |

The source repository was cloned into a separate experimental directory on the virtual machine and checked out at the specified milestone.

No modifications to the generator, application templates, or pipeline implementation were introduced during the baseline experiment.

## 5. Experimental Environment

### 5.1 Infrastructure

The experiment was conducted on the existing CG/CI/CD virtual machine.

| Component | Specification |
|---|---|
| Operating system | Ubuntu 24.04 LTS |
| Architecture | x86_64 |
| Virtual CPUs | 8 |
| RAM | Approximately 15 GiB |
| Docker | 29.1.3 |
| Jenkins | 2.580.1 |
| Python | 3.12.3 |
| Maven | 3.8.7 |
| Build JDK | Java 21 |
| Application target | Java 17 |
| Ansible Core | 2.16.3 |

Security scanners were executed as Docker containers rather than installed directly on the host operating system.

This approach reduced modifications to the existing infrastructure and enabled explicit selection of scanner versions.

### 5.2 Application Technology Stack

Both generated applications share the following technological foundation:

- Java 17 application target.
- Spring Boot 3.3.4.
- Spring Web.
- Spring Data JPA.
- Jakarta Bean Validation.
- H2 in-memory database.
- Maven dependency management.
- Eclipse Temurin JDK 17 container base image.
- REST-based application interfaces.

The shared technology stack allows the experiment to investigate security weaknesses introduced by common generation templates and dependencies.

## 6. Applications Under Evaluation

Two applications representing different domain models were selected.

| Characteristic | University | Clinic |
|---|---|---|
| Domain | Education | Healthcare |
| Entities | 3 | 3 |
| Attributes, including identifiers | 9 | 9 |
| Relationships | 1 | 2 |
| Modelled operations | 7 | 8 |
| Generated files | 19 | 19 |
| Docker image | cg-university:8 | cg-clinic:7 |
| Container name | cg-university | cg-clinic |
| Host port | 8083 | 8082 |

Both applications were generated using the same generator implementation and template set.

The existing deployments were retained during the experiment. No production or personal patient data was introduced.

## 7. Security Analysis Tools

Four security analysis tools were selected to cover complementary security analysis categories.

| Tool | Version | Analysis category |
|---|---|---|
| Gitleaks | 8.24.3 | Secret detection |
| Semgrep | 1.120.0 | Static Application Security Testing (SAST) |
| Trivy | 0.61.1 | Software Composition Analysis, container vulnerability analysis, configuration analysis |
| OWASP ZAP | 2.16.1 | Passive Dynamic Application Security Testing (DAST) |

Explicit Docker image tags were used instead of the latest tag.

The corresponding image identifiers and registry digests were recorded in `evidence/experiment-metadata.txt`.

The selected scanner versions establish the tool configuration of this experiment and are not intended to represent the latest available security scanner releases.

## 8. Experimental Procedure

### 8.1 Secret Detection

Gitleaks was used to analyse the Git history of the source repository.

The analysis was restricted to commits reachable from the selected baseline revision.

The scanner was executed with network access disabled and the source repository mounted in read-only mode.

Detected secret values were configured to be fully redacted in the generated report.

The following indicators were collected:

- Number of scanned commits.
- Number of detected secrets.
- Scanner execution status.

Output:

`evidence/gitleaks-baseline.json`

### 8.2 Static Application Security Testing

Semgrep was used to analyse three independent targets:

1. The source repository containing the generator and infrastructure configuration.
2. Generated University application source code.
3. Generated Clinic application source code.

Both applications were generated into separate experimental directories using the unchanged baseline generator.

The `p/security-audit` rule configuration was selected for the analysis.

The generated application scans were configured to operate without Git ignore filtering. Semgrep-specific exclusions remained applicable.

The following indicators were collected:

- Number of loaded and executed rules.
- Number of scanned files.
- Number of security findings.
- Number of scanner errors.
- Scanner execution status.

Outputs:

- `evidence/semgrep-source-baseline.json`
- `evidence/semgrep-university-baseline.json`
- `evidence/semgrep-clinic-baseline.json`

### 8.3 Software Composition Analysis

Trivy filesystem scanning was used to analyse declared software dependencies.

The following targets were selected:

- Python dependencies declared in the source repository.
- Maven dependencies declared in the generated University application.
- Maven dependencies declared in the generated Clinic application.

The vulnerability database was downloaded before scanning, and subsequent scans were executed with database updates disabled.

The following indicators were collected:

- Detected vulnerable dependencies.
- Installed or declared dependency versions.
- Reported vulnerability identifiers.
- Vulnerability severity.
- Available fixed versions.

Outputs:

- `evidence/trivy-source-baseline.json`
- `evidence/trivy-university-baseline.json`
- `evidence/trivy-clinic-baseline.json`

Filesystem analysis was treated as complementary to container image analysis because dependency resolution from Maven project descriptors may be incomplete.

### 8.4 Container Image Vulnerability Analysis

Trivy was used to analyse the Docker images produced by Jenkins builds 7 and 8.

The original images were exported into local Docker image archives:

- `clinic-7.tar`
- `university-8.tar`

The archived images were scanned without network access, using locally stored vulnerability and Java databases.

Database updates were disabled during image analysis.

The following indicators were collected:

- Total reported vulnerability occurrences.
- Vulnerability distribution by severity.
- Operating system package vulnerabilities.
- Java dependency vulnerabilities.
- Vulnerabilities associated with other detected software components.
- Reported fixed versions.

Outputs:

- `evidence/trivy-image-clinic-7-baseline.json`
- `evidence/trivy-image-university-8-baseline.json`

Vulnerability occurrences were counted per affected package and reported target. These counts do not necessarily represent unique CVE identifiers or confirmed exploitable vulnerabilities.

### 8.5 Configuration Security Analysis

Trivy configuration scanning was performed against both generated application directories.

The analysis identified generated Dockerfiles as configuration targets.

The following indicators were collected:

- Number of detected configuration weaknesses.
- Severity of configuration findings.
- Security rule identifiers.
- Recommended configuration improvements.

Outputs:

- `evidence/trivy-config-university-baseline.json`
- `evidence/trivy-config-clinic-baseline.json`

This analysis does not constitute a complete security audit of the Jenkins server, Ansible configuration, or virtual machine.

### 8.6 Dynamic Application Security Testing

OWASP ZAP was used to perform passive baseline scans against the deployed applications.

The following application endpoints were selected as initial targets:

| Application | Target |
|---|---|
| Clinic | http://127.0.0.1:8082/api/patients |
| University | http://127.0.0.1:8083/api/students |

The scanner performed application discovery using its spider and passive analysis of HTTP responses.

The spider duration parameter was set to one minute.

The successful scans used the legacy baseline execution mode (`--autooff`) and the standard user provided by the ZAP Docker image.

Host networking was used to access applications bound to the virtual machine's loopback interface.

Initial execution attempts using a modified container user and environment failed. These attempts were treated as scanner execution errors rather than application security findings.

No active vulnerability scanning was performed.

The following indicators were collected:

- Number of discovered alert types.
- Number of alert instances.
- Alert risk levels.
- Security rule identifiers.
- HTTP response security characteristics.
- Scanner execution status.

Outputs:

- `evidence/zap/clinic-baseline.json`
- `evidence/zap/clinic-baseline.html`
- `evidence/zap/university-baseline.json`
- `evidence/zap/university-baseline.html`

After scanning, application availability was verified through HTTP requests, and temporary scanner containers were removed.

## 9. Experimental Metrics

The experiment uses the following quantitative indicators.

| ID | Metric | Unit |
|---|---|---|
| SEC-M01 | Detected secrets | Count |
| SEC-M02 | Static analysis findings | Count |
| SEC-M03 | Declared dependency vulnerabilities | Count |
| SEC-M04 | Container vulnerability occurrences | Count |
| SEC-M05 | Critical container vulnerability occurrences | Count |
| SEC-M06 | High container vulnerability occurrences | Count |
| SEC-M07 | Medium container vulnerability occurrences | Count |
| SEC-M08 | Low container vulnerability occurrences | Count |
| SEC-M09 | Configuration security findings | Count |
| SEC-M10 | Dynamic analysis alert types | Count |
| SEC-M11 | Dynamic analysis alert instances | Count |
| SEC-M12 | Scanner execution status | Exit code |
| SEC-M13 | Application availability after scanning | HTTP status |

The indicators are evaluated separately for each application and analysis target.

Findings from different scanners are not combined into a single vulnerability count because their analysis scopes and classification methods differ.

## 10. Experimental Controls

The following controls were introduced to improve experimental consistency:

- Both applications were generated from the same source revision.
- The generator and application templates remained unchanged.
- Explicit scanner versions were selected.
- Original application Docker images were preserved.
- Trivy vulnerability and Java databases were retained locally.
- Database updates were disabled during vulnerability scanning.
- Database integrity was verified using SHA-256 checksums.
- Equivalent analysis procedures were applied to both generated applications.
- Experimental reports were preserved in their original formats.
- Report integrity was verified before and after transfer from the virtual machine.

These controls improve reproducibility but do not guarantee complete determinism.

In particular, the Semgrep rule configuration, Trivy configuration checks bundle, and ZAP add-on versions were not fully frozen.

## 11. Interpretation of Scanner Results

Scanner execution status and detected security findings are interpreted separately.

A successful scanner execution does not necessarily indicate that the analysed application is secure.

Similarly, a scanner warning does not automatically represent a confirmed exploitable vulnerability.

The baseline experiment uses diagnostic scanning rather than security enforcement. No automated rejection thresholds were applied to the CG/CI/CD pipeline.

Findings related to scanner configuration or outdated scanner versions are distinguished from findings associated with the generated applications.

The collected results will support the definition of security quality gates in subsequent development increments.

## 12. Evidence Management

Experimental evidence is stored under:

`experiments/security/baseline/evidence/`

The evidence collection includes:

- Machine-readable JSON reports.
- Human-readable HTML reports.
- Scanner and application image metadata.
- Vulnerability database metadata.
- Database SHA-256 checksums.
- Report SHA-256 checksums.
- A configuration artifact retained from an unsuccessful ZAP execution attempt.

The unsuccessful ZAP configuration artifact is retained for diagnostic traceability and is not treated as a successful security scan report.

The report checksum manifest is stored in:

`evidence/SHA256SUMS.txt`

Original Docker image archives and Trivy databases are retained separately on the experimental virtual machine due to their size.

The evidence must be reviewed for sensitive information before publication in the public source repository.

## 13. Subsequent Comparative Experiment

Following the baseline experiment, security improvements will be introduced incrementally into the generator, application templates, dependency configuration, and deployment infrastructure.

The improved applications will be regenerated, rebuilt, deployed, and analysed using equivalent security analysis procedures.

Where possible, the original scanner versions, rule configurations, and vulnerability database snapshots will be reused.

The comparison will evaluate:

- Changes in dependency vulnerability occurrences.
- Changes in container vulnerability severity distributions.
- Elimination of configuration security weaknesses.
- Changes in passive dynamic analysis findings.
- Preservation of successful application generation, compilation, testing, and deployment.
- Applicability of centralized security improvements across different domain models.

The subsequent experiment will investigate whether security improvements implemented at the generation level can reduce recurring security weaknesses across generated applications.

## 14. Methodological Scope

This experiment establishes an initial security baseline for the CG/CI/CD system.

It does not constitute a comprehensive penetration test, formal security certification, or proof of application security.

The experiment is limited to two application domains, selected scanner configurations, and the available deployment environment.

Detailed experimental findings and methodological limitations are documented separately in `results.md` and `limitations.md`.


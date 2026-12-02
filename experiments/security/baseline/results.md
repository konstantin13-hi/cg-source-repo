# Security Baseline Experiment — Results

## 1. Experiment Overview

The security baseline experiment was conducted on 2 December 2026 to evaluate the security characteristics of the CG/CI/CD v2 pipeline and its generated applications before introducing security hardening mechanisms.

The experiment included secret detection, static application security testing, software composition analysis, container vulnerability analysis, configuration security analysis, and passive dynamic application security testing.

| Parameter | Value |
|---|---|
| Source tag | milestone-v2-cg-cicd |
| Source commit | b2dd68774e66eed64e17b6b60c39148ce878fd84 |
| University build | Jenkins #8 |
| Clinic build | Jenkins #7 |
| Experiment date | 2026-12-02 |

No modifications to the generator or application templates were introduced during the experiment.

## 2. Executive Summary

| Security analysis | Source repository | University | Clinic |
|---|---:|---:|---:|
| Gitleaks — detected secrets | 0 | N/A | N/A |
| Semgrep — static analysis findings | 0 | 0 | 0 |
| Trivy — declared dependency vulnerabilities | 3 | 0 | 0 |
| Trivy — container vulnerability occurrences | N/A | 519 | 519 |
| Trivy — configuration findings | N/A | 2 | 2 |
| OWASP ZAP — alert types | N/A | 4 | 4 |
| OWASP ZAP — alert instances | N/A | 7 | 7 |

The most significant findings were associated with shared software dependencies and container images.

Both generated applications exhibited identical aggregate security findings despite representing different application domains.

The absence of findings in individual analysis categories does not establish the absence of security vulnerabilities.

## 3. Secret Detection Results

### 3.1 Gitleaks Configuration

| Parameter | Value |
|---|---|
| Tool | Gitleaks |
| Version | 8.24.3 |
| Analysis target | Source repository Git history |
| Revision | milestone-v2-cg-cicd |
| Network access | Disabled |
| Secret redaction | 100% |
| Report format | JSON |

### 3.2 Results

| Metric | Result |
|---|---:|
| Scanned commits | 26 |
| Analysed data | Approximately 59.59 KB |
| Detected secrets | 0 |
| Exit code | 0 |

No secrets were detected in the analysed Git history.

The generated JSON report contained an empty findings array.

Evidence:

`evidence/gitleaks-baseline.json`

### 3.3 Interpretation

The result indicates that Gitleaks did not identify secrets matching its configured detection rules in the Git history reachable from the selected baseline revision.

The analysis does not cover every possible secret format, untracked files, external infrastructure, Jenkins credentials, or subsequent repository revisions.

## 4. Static Application Security Testing

### 4.1 Semgrep Configuration

| Parameter | Value |
|---|---|
| Tool | Semgrep |
| Version | 1.120.0 |
| Rule configuration | p/security-audit |
| Loaded rules | 225 |
| Report format | JSON |

Three independent static analysis scans were performed.

### 4.2 Results

| Metric | Source repository | University | Clinic |
|---|---:|---:|---:|
| Scanned files | 31 | 18 | 18 |
| Executed rules | 79 | 55 | 55 |
| Findings | 0 | 0 | 0 |
| Scanner errors | 0 | 0 | 0 |
| Exit code | 0 | 0 | 0 |

A total of 67 file-scan occurrences were recorded across the three analysis targets.

Each generated application scan included 13 production Java source files. One generated file per application was excluded by Semgrep ignore patterns.

### 4.3 Interpretation

No security findings were reported by the selected Semgrep rules.

The results provide initial evidence that the analysed source code does not contain security patterns detected by the selected configuration.

However, the analysis does not establish complete coverage of Jinja templates, application business logic, authorization mechanisms, or domain-specific security requirements.

The remote rule configuration was not fully frozen during the experiment.

Evidence:

- `evidence/semgrep-source-baseline.json`
- `evidence/semgrep-university-baseline.json`
- `evidence/semgrep-clinic-baseline.json`

## 5. Software Composition Analysis

### 5.1 Source Repository Dependencies

Trivy filesystem scanning identified three vulnerability occurrences associated with Jinja2 version 3.1.4.

| Vulnerability | Package | Installed version | Reported fixed version | Severity |
|---|---|---|---|---|
| CVE-2024-56201 | Jinja2 | 3.1.4 | 3.1.5 | MEDIUM |
| CVE-2024-56326 | Jinja2 | 3.1.4 | 3.1.5 | MEDIUM |
| CVE-2025-27516 | Jinja2 | 3.1.4 | 3.1.6 | MEDIUM |

No vulnerability findings were reported for the declared PyYAML dependency.

### 5.2 Severity Distribution

| Severity | Occurrences |
|---|---:|
| CRITICAL | 0 |
| HIGH | 0 |
| MEDIUM | 3 |
| LOW | 0 |
| UNKNOWN | 0 |
| Total | 3 |

### 5.3 Generated Maven Dependencies

| Metric | University | Clinic |
|---|---:|---:|
| Detected Maven descriptors | 1 | 1 |
| Reported vulnerability occurrences | 0 | 0 |
| Exit code | 0 | 0 |

During the Clinic scan, Trivy reported a dependency version resolution warning indicating that some child dependencies might not be discovered.

Consequently, the absence of reported vulnerabilities in the Maven descriptors cannot be interpreted as evidence that the generated applications have no vulnerable Java dependencies.

Subsequent container image analysis identified numerous Java dependency vulnerabilities.

### 5.4 Interpretation

The source repository contains detectable dependency vulnerabilities associated with the template rendering component.

Updating Jinja2 represents a potential centralized security improvement affecting the generation process.

The reported fixed versions must be verified before selecting the replacement dependency version.

Evidence:

- `evidence/trivy-source-baseline.json`
- `evidence/trivy-university-baseline.json`
- `evidence/trivy-clinic-baseline.json`

## 6. Container Image Vulnerability Analysis

### 6.1 Analysed Images

| Parameter | University | Clinic |
|---|---|---|
| Image tag | cg-university:8 | cg-clinic:7 |
| Image ID prefix | 8a12193dd5fe | a901bcbbbd63 |
| Jenkins build | 8 | 7 |
| Base image | eclipse-temurin:17-jdk | eclipse-temurin:17-jdk |
| Detected image operating system | Ubuntu 26.04 | Ubuntu 26.04 |

The original Docker images were exported into local archives and scanned using Trivy 0.61.1.

The scans were performed without network access and with vulnerability database updates disabled.

### 6.2 Overall Vulnerability Distribution

| Severity | University | Clinic |
|---|---:|---:|
| CRITICAL | 9 | 9 |
| HIGH | 39 | 39 |
| MEDIUM | 444 | 444 |
| LOW | 27 | 27 |
| UNKNOWN | 0 | 0 |
| Total | 519 | 519 |

Both application images contained 519 reported vulnerability occurrences.

Each image contained 48 HIGH or CRITICAL vulnerability occurrences, representing approximately 9.25% of its total findings.

These counts represent vulnerability occurrences associated with detected packages and analysis targets, rather than necessarily unique CVE identifiers.

### 6.3 Distribution by Software Component

The following distribution was identical for both application images.

| Component | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---:|---:|---:|---:|---:|
| Operating system packages | 0 | 3 | 400 | 12 | 415 |
| Java dependencies | 9 | 32 | 34 | 14 | 89 |
| Go binary dependencies | 0 | 4 | 10 | 1 | 15 |
| Total | 9 | 39 | 444 | 27 | 519 |

### 6.4 Relative Distribution

| Component | Occurrences per image | Percentage |
|---|---:|---:|
| Operating system packages | 415 | 79.96% |
| Java dependencies | 89 | 17.15% |
| Go binary dependencies | 15 | 2.89% |
| Total | 519 | 100% |

Operating system packages accounted for the majority of reported vulnerability occurrences.

However, all nine CRITICAL occurrences were associated with Java dependencies.

Therefore, vulnerability remediation should consider severity and applicability rather than prioritizing components exclusively according to the number of findings.

### 6.5 Critical Java Dependency Findings

| Component | Detected version | CRITICAL occurrences |
|---|---|---:|
| Apache Tomcat embedded components | 10.1.30 | 8 |
| Spring Web MVC | 6.1.13 | 1 |
| Total | | 9 |

Additional HIGH severity findings were associated with components including:

- Spring Boot 3.3.4.
- Spring Framework 6.1.13.
- Spring Data 3.3.4 components.
- Jackson 2.17.2 components.
- Apache Tomcat embedded components.

The reported findings indicate that the shared application dependency stack requires further security evaluation and maintenance.

Dependency upgrades must preserve compatibility between Spring Boot, Spring Framework, embedded Tomcat, Java, and other managed dependencies.

### 6.6 Operating System and Additional Components

The scanner detected 149 operating system packages in each application image.

A total of 415 vulnerability occurrences were associated with operating system packages.

An additional 15 occurrences were associated with Go standard library dependencies detected in the `/usr/bin/pebble` binary.

These findings demonstrate that the security characteristics of generated applications depend not only on their generated Java source code but also on software inherited from their container environment.

### 6.7 Interpretation

Both applications exhibited identical aggregate vulnerability distributions across severity levels and software component categories.

The common application dependencies and container base image provide a plausible explanation for this similarity.

The findings support further investigation of centralized remediation through:

- Updating managed application dependencies.
- Selecting a maintained runtime container base image.
- Reducing unnecessary software included in application images.
- Improving dependency and container image version management.

The effectiveness of these measures must be evaluated through a subsequent comparative experiment.

Evidence:

- `evidence/trivy-image-university-8-baseline.json`
- `evidence/trivy-image-clinic-7-baseline.json`

## 7. Configuration Security Analysis

### 7.1 Results

Trivy configuration analysis detected two configuration findings in each generated Dockerfile.

| Rule ID | Description | Severity | University | Clinic |
|---|---|---|---:|---:|
| DS002 | Image user should not be root | HIGH | 1 | 1 |
| DS026 | No HEALTHCHECK defined | LOW | 1 | 1 |
| Total | | | 2 | 2 |

### 7.2 Root Container Execution

The generated Dockerfile does not define a dedicated non-root runtime user.

Consequently, the generated application containers use the default root user configuration.

Running application processes as root increases the potential impact of application compromise within the container.

This configuration can potentially be improved centrally through the shared Dockerfile template.

### 7.3 Missing Container Health Check

The generated Dockerfile does not define a Docker HEALTHCHECK instruction.

The absence of a container health check limits automated detection of application availability problems.

This finding is related to deployment reliability and operational monitoring as well as configuration security.

A Docker health check and an external deployment readiness verification mechanism should be treated as complementary controls.

### 7.4 Interpretation

Both findings originate from the common Dockerfile generation template.

The results provide direct evidence of recurring configuration weaknesses that can potentially be addressed centrally.

Evidence:

- `evidence/trivy-config-university-baseline.json`
- `evidence/trivy-config-clinic-baseline.json`

## 8. Dynamic Application Security Testing

### 8.1 OWASP ZAP Configuration

| Parameter | Value |
|---|---|
| Tool | OWASP ZAP |
| Version | 2.16.1 |
| Analysis type | Passive baseline scan |
| Execution mode | Legacy baseline mode |
| Spider duration parameter | 1 minute |
| Active vulnerability scanning | Not performed |

### 8.2 Alert Types

Both applications produced the same four alert types.

| Alert ID | Description | Risk | University instances | Clinic instances |
|---|---|---|---:|---:|
| 90004 | Insufficient Site Isolation Against Spectre Vulnerability | LOW | 1 | 1 |
| 10021 | X-Content-Type-Options Header Missing | LOW | 1 | 1 |
| 10116 | ZAP is Out of Date | LOW | 1 | 1 |
| 10049 | Storable and Cacheable Content | INFORMATIONAL | 4 | 4 |
| Total | | | 7 | 7 |

### 8.3 Risk Distribution

| Risk level | University alert types | Clinic alert types |
|---|---:|---:|
| HIGH | 0 | 0 |
| MEDIUM | 0 | 0 |
| LOW | 3 | 3 |
| INFORMATIONAL | 1 | 1 |
| Total | 4 | 4 |

### 8.4 Clinic Execution Summary

| Metric | Result |
|---|---:|
| Discovered URLs | 6 |
| PASS rules | 63 |
| WARN rules | 3 |
| FAIL rules | 0 |
| Exit code | 2 |

The exit code indicates that the scan completed with warnings.

The informational cacheability alert was present in the JSON report but was not classified as a warning in the baseline console summary.

Equivalent University alert types and instance counts were confirmed through its JSON report. Its complete console summary was not independently retained in the available experimental evidence.

### 8.5 Missing X-Content-Type-Options Header

The scanner identified the absence of the X-Content-Type-Options response header.

This header can help prevent browsers from interpreting response content using an unexpected MIME type.

The finding represents a candidate for centralized HTTP response security configuration.

### 8.6 Insufficient Site Isolation

The scanner reported insufficient site isolation-related response headers.

The relevance and appropriate remediation of this finding depend on application architecture, browser interaction, and cross-origin requirements.

The finding requires contextual evaluation rather than automatic classification as an exploitable application vulnerability.

### 8.7 Outdated Scanner Version

Alert 10116 concerns the version of OWASP ZAP itself.

This alert is not classified as an application security defect in the subsequent remediation analysis.

It remains included in the original scanner results for experimental traceability.

### 8.8 Cacheable Content

The scanner reported four instances of storable and cacheable content per application.

The security relevance of these findings depends on the sensitivity of the returned information and the intended caching policy.

No personal patient data was introduced during the experiment.

Cache-control requirements should be evaluated separately for application endpoints that may return sensitive information.

### 8.9 Scanner Execution Issues

Initial ZAP execution attempts failed before successful application analysis.

The unsuccessful attempts used modified container user and environment settings.

Successful execution was subsequently achieved using the standard container user and legacy baseline mode.

These initial failures are classified as experimental execution issues rather than application security findings.

Evidence:

- `evidence/zap/university-baseline.json`
- `evidence/zap/university-baseline.html`
- `evidence/zap/clinic-baseline.json`
- `evidence/zap/clinic-baseline.html`

## 9. Application Availability After Security Analysis

After the dynamic analysis scans, both applications remained operational.

| Application | Endpoint | HTTP status |
|---|---|---:|
| University | /api/students | 200 |
| Clinic | /api/patients | 200 |

The application container identifiers remained unchanged.

The temporary ZAP scanner containers were removed after report extraction.

The original v1 University deployment also remained running.

These observations indicate that no application interruption was detected during the post-scan availability verification.

They do not establish continuous availability throughout every stage of the experiment.

## 10. Cross-Domain Comparison

| Metric | University | Clinic | Difference |
|---|---:|---:|---:|
| Static analysis findings | 0 | 0 | 0 |
| Container vulnerability occurrences | 519 | 519 | 0 |
| CRITICAL occurrences | 9 | 9 | 0 |
| HIGH occurrences | 39 | 39 | 0 |
| Configuration findings | 2 | 2 | 0 |
| Dynamic alert types | 4 | 4 | 0 |
| Dynamic alert instances | 7 | 7 | 0 |

Despite differences in their domain models, both applications exhibited identical aggregate results for the selected security metrics.

This observation suggests that shared dependencies, generation templates, and container configuration are important contributors to the measured security characteristics.

However, identical aggregate counts do not establish that the applications have identical security properties or identical exploitable vulnerabilities.

Additional domain models and broader security tests are required to evaluate generalizability.

## 11. Prioritized Security Improvement Candidates

The following improvement candidates were identified from the baseline findings.

| ID | Improvement candidate | Proposed implementation location | Priority |
|---|---|---|---|
| SEC-B01 | Update vulnerable Jinja2 dependency | requirements.txt | High |
| SEC-B02 | Update application dependency stack | pom.xml generation template | High |
| SEC-B03 | Introduce a maintained runtime base image | Dockerfile generation template | High |
| SEC-B04 | Introduce a non-root runtime user | Dockerfile generation template | High |
| SEC-B05 | Introduce container health checks | Dockerfile and deployment configuration | Medium |
| SEC-B06 | Improve HTTP response security headers | Generated application configuration | Medium |
| SEC-B07 | Evaluate cache-control requirements | Generated application configuration | Medium |
| SEC-B08 | Improve scanner reproducibility and isolation | Security analysis infrastructure | Medium |

The proposed priorities are engineering decisions based on the observed findings and their potential impact.

They are not equivalent to scanner-assigned vulnerability severity levels.

No remediation was performed as part of the baseline experiment.

## 12. Research Question Assessment

| Research question | Assessment |
|---|---|
| RQ-S1 | No secrets or static security findings were detected within the selected analysis scope. |
| RQ-S2 | Vulnerability findings were identified in shared Python and Java dependencies. |
| RQ-S3 | Both generated images contained 519 vulnerability occurrences and two Dockerfile configuration findings. |
| RQ-S4 | Passive dynamic analysis identified four alert types per application, including one scanner-related alert. |
| RQ-S5 | Both application domains exhibited identical aggregate results for the selected security metrics. |
| RQ-S6 | Several findings can potentially be addressed centrally through shared dependencies and generation templates. Their remediation effectiveness remains to be experimentally verified. |

## 13. Experimental Evidence and Integrity

The evidence collection contains 21 original files and a SHA-256 checksum manifest.

The total evidence directory size is approximately 4.3 MB.

The original Docker image archives occupy approximately 489 MB, while the retained Trivy cache occupies approximately 3.3 GB.

The image archives and vulnerability databases remain on the experimental virtual machine.

### 13.1 Vulnerability Database Snapshots

| Database | Version | Updated at (UTC) |
|---|---|---|
| Trivy vulnerability database | 2 | 2026-12-02 01:05:16 |
| Trivy Java database | 1 | 2026-12-02 01:00:23 |

The SHA-256 checksums of both databases were verified after completion of the baseline scans.

Both verification operations returned OK.

### 13.2 Report Integrity

The experimental reports were transferred from the virtual machine to the development workstation.

All 21 files listed in the checksum manifest passed SHA-256 verification before and after transfer.

The evidence collection preserves the original scanner reports and experimental metadata.

Evidence:

- `evidence/experiment-metadata.txt`
- `evidence/trivy-db-metadata.json`
- `evidence/trivy-db-sha256.txt`
- `evidence/trivy-java-db-metadata.json`
- `evidence/trivy-java-db-sha256.txt`
- `evidence/SHA256SUMS.txt`

## 14. Baseline Metrics for Subsequent Comparison

| Metric | Baseline value |
|---|---:|
| Source repository detected secrets | 0 |
| Source repository static analysis findings | 0 |
| Source repository dependency vulnerabilities | 3 |
| Generated application static analysis findings | 0 per application |
| Container vulnerability occurrences | 519 per image |
| CRITICAL container occurrences | 9 per image |
| HIGH container occurrences | 39 per image |
| MEDIUM container occurrences | 444 per image |
| LOW container occurrences | 27 per image |
| Dockerfile configuration findings | 2 per application |
| Dynamic analysis alert types | 4 per application |
| Dynamic analysis alert instances | 7 per application |
| Post-scan HTTP availability | 200 for both applications |

These values establish the quantitative reference point for the subsequent security hardening experiment.

The comparative experiment should use equivalent analysis scopes and, where possible, identical scanner configurations and vulnerability database snapshots.

## 15. Conclusion

The security baseline experiment identified recurring security weaknesses in the CG/CI/CD v2 generation and deployment process.

The most significant findings were associated with shared application dependencies, operating system packages, and container configuration.

Both generated applications exhibited identical aggregate security findings despite differences in their domain models.

This observation supports the investigation of centralized security improvements at the generation level.

The subsequent development increment will introduce selected security hardening mechanisms, regenerate and rebuild the applications, and repeat the security analysis.

The effectiveness of the proposed improvements will be assessed through a quantitative before-and-after comparison.

The current experiment establishes a diagnostic baseline rather than proof of application security or proof of the effectiveness of future remediation measures.


# Security Hardening — Experimental Results

## 1. Experiment Overview

The security hardening experiment was conducted on December 2, 2026, using two automatically generated applications: University and Clinic.

The objective was to evaluate the effectiveness of security improvements introduced at the generator dependency, application dependency, container and application configuration levels.

Both applications were regenerated from unchanged domain models and use case specifications.

## 2. Source Code Revisions

| Configuration | Git revision |
|---|---|
| Baseline | `b2dd687` |
| Generator dependency upgrade | `565e1d5` |
| Spring Boot upgrade | `11cb929` |
| Container hardening | `ef5838d` |
| Final application hardening | `f16cf93` |

The baseline revision is preserved using the Git tag `milestone-v2-cg-cicd`.

## 3. Generator Dependency Security

The baseline Trivy source dependency scan identified three MEDIUM severity vulnerability findings associated with Jinja2 3.1.4.

| Vulnerability | Baseline version | Fixed version |
|---|---|---|
| CVE-2024-56201 | 3.1.4 | 3.1.5 |
| CVE-2024-56326 | 3.1.4 | 3.1.5 |
| CVE-2025-27516 | 3.1.4 | 3.1.6 |

After upgrading Jinja2 to version 3.1.6, the source dependency scan was repeated using the same vulnerability database.

| Metric | Before | After |
|---|---:|---:|
| CRITICAL | 0 | 0 |
| HIGH | 0 | 0 |
| MEDIUM | 3 | 0 |
| LOW | 0 | 0 |
| Total | 3 | 0 |

All three previously detected Jinja2 vulnerability findings were eliminated under the selected scanning conditions.

## 4. Docker Image Vulnerability Assessment

### 4.1 Overall Results

The baseline and final hardened Docker images were scanned using identical Trivy vulnerability database snapshots.

Both University and Clinic produced identical vulnerability counts.

The following table presents the results per application image.

| Severity | Baseline | Hardened | Reduction |
|---|---:|---:|---:|
| CRITICAL | 9 | 0 | 100% |
| HIGH | 39 | 0 | 100% |
| MEDIUM | 444 | 108 | 75.68% |
| LOW | 27 | 12 | 55.56% |
| UNKNOWN | 0 | 0 | N/A |
| Total | 519 | 120 | 76.88% |

The total number of reported vulnerability occurrences decreased by 399 per application image.

The combined number of HIGH and CRITICAL findings decreased from 48 to zero.

### 4.2 Results by Application

| Application | Baseline findings | Hardened findings | Reduction |
|---|---:|---:|---:|
| University | 519 | 120 | 76.88% |
| Clinic | 519 | 120 | 76.88% |

The identical results are consistent with both applications sharing the same generated dependency configuration and container architecture.

The results do not imply that different application domains necessarily have identical security characteristics.

### 4.3 Results by Component Category

The intermediate hardened image assessment provided the following component-level comparison.

| Component category | Baseline | Hardened |
|---|---:|---:|
| Operating system packages | 415 | 119 |
| Java application dependencies | 89 | 0 |
| Go binary dependencies | 15 | 1 |
| Total | 519 | 120 |

The final hardened image assessment subsequently confirmed the same overall vulnerability count and severity distribution.

The largest absolute reduction occurred in operating system package findings.

The selected Trivy scans reported no remaining vulnerability findings in the Java application dependencies of the intermediate hardened images.

These results represent scanner findings rather than independently confirmed exploitable vulnerabilities.

## 5. Container Configuration Security

Trivy configuration analysis identified two findings in each baseline Dockerfile.

| Finding | Severity | Baseline | Hardened |
|---|---|---|---|
| DS002 — Root container execution | HIGH | Detected | Not detected |
| DS026 — Missing HEALTHCHECK | LOW | Detected | Detected |

The HIGH severity finding was eliminated by introducing a dedicated application user.

The final hardened Dockerfile contains:

```dockerfile
USER 10001:10001
```

Runtime verification confirmed:

```text
uid=10001(appuser)
gid=10001(appgroup)
```

The missing HEALTHCHECK finding remains unresolved and is assigned to the subsequent deployment reliability increment.

## 6. Docker Image Size

Replacing the JDK runtime image with a JRE runtime image, together with the remaining hardening interventions, reduced the reported Docker image size.

Both generated applications produced identical rounded image size measurements.

| Metric | Baseline | Hardened | Reduction |
|---|---:|---:|---:|
| Disk usage | 776 MB | 531 MB | 31.57% |
| Content size | 256 MB | 159 MB | 37.89% |

The reduction in reported disk usage was approximately 245 MB per image.

The reduction in reported content size was approximately 97 MB per image.

These values are based on rounded Docker image measurements. They do not represent the exact additional physical disk consumption of each image because Docker layers may be shared.

## 7. Secret Detection

Gitleaks 8.24.3 was used to assess the Git history reachable from the selected source revisions.

| Metric | Baseline | Final hardened |
|---|---:|---:|
| Commits scanned | 26 | 32 |
| Detected secrets | 0 | 0 |

No secret findings were reported in either assessment.

The number of scanned commits increased because the hardened source revision includes additional development history.

## 8. Static Security Analysis

Semgrep 1.120.0 was used to assess the source repository and generated applications.

| Scan target | Baseline findings | Final findings |
|---|---:|---:|
| Source repository | 0 | 0 |
| University application | 0 | 0 |
| Clinic application | 0 | 0 |

No static security findings were reported during either assessment.

The number of scanned files differed between the baseline and final assessments.

Consequently, the results demonstrate the absence of reported findings under the selected rules and scan conditions rather than identical analysis coverage.

## 9. Runtime Security Assessment

### 9.1 OWASP ZAP Results

Both applications were assessed using OWASP ZAP 2.16.1 in passive baseline scanning mode.

| Metric | University baseline | University hardened | Clinic baseline | Clinic hardened |
|---|---:|---:|---:|---:|
| URLs observed | 6 | 6 | 6 | 6 |
| PASS | 63 | 57 | 63 | 57 |
| WARN | 3 | 0 | 3 | 0 |
| FAIL | 0 | 0 | 0 | 0 |
| Alert types in JSON report | 4 | 0 | 4 | 0 |
| Alert instances | 7 | 0 | 7 | 0 |

The final ZAP scans completed with exit code 0.

The number of PASS results differs between the baseline and final assessments. Therefore, the PASS counts are not interpreted as a direct measure of improved security coverage.

### 9.2 Baseline Alert Categories

The baseline assessments reported the following alert categories.

| Alert ID | Alert | Risk |
|---|---|---|
| 90004 | Insufficient Site Isolation Against Spectre Vulnerability | Low |
| 10021 | X-Content-Type-Options Header Missing | Low |
| 10116 | ZAP is Out of Date | Low |
| 10049 | Storable and Cacheable Content | Informational |

The outdated ZAP alert concerns the scanner itself rather than a vulnerability in the generated application.

None of these alert categories appeared in the final JSON reports.

However, the differences cannot be attributed exclusively to the application modifications because the scanning network configuration and potentially the available scanner rules also differed.

### 9.3 HTTP Security Headers

Direct HTTP requests confirmed the presence of all five configured security headers in both hardened applications.

| Header | Expected value | University | Clinic |
|---|---|---|---|
| X-Content-Type-Options | nosniff | PASS | PASS |
| X-Frame-Options | DENY | PASS | PASS |
| Cross-Origin-Resource-Policy | same-origin | PASS | PASS |
| Referrer-Policy | no-referrer | PASS | PASS |
| Cache-Control | no-store | PASS | PASS |

### 9.4 H2 Console Verification

The H2 database console was disabled through the generated application configuration.

Direct HTTP requests to `/h2-console/` returned HTTP 404 in both hardened applications.

This confirms that the console was not available at the tested endpoint.

## 10. Generation Conformance and Build Verification

The security improvements did not require modifications to the original application domain models.

| Metric | University | Clinic |
|---|---:|---:|
| Model validation | PASS | PASS |
| Conformance checks | 50 | 49 |
| Passed checks | 50 | 49 |
| Failed checks | 0 | 0 |
| Conformance | 100% | 100% |
| Generated main Java files | 14 | 14 |
| Automated tests executed | 1 | 1 |
| Test failures | 0 | 0 |
| Test errors | 0 | 0 |
| Maven build | SUCCESS | SUCCESS |
| Docker build | SUCCESS | SUCCESS |

The number of generated main Java files increased from 13 to 14 because of the additional security headers filter.

Both applications retained their measured generation conformance and passed the existing automated application context test.

These results do not establish complete functional correctness.

## 11. Runtime Availability

The hardened applications were deployed separately from the baseline containers.

| Parameter | University | Clinic |
|---|---|---|
| Docker image | `cg-university:security-final` | `cg-clinic:security-final` |
| Image ID prefix | `fa3c2d2d6d37` | `f07398c122b4` |
| Host port | 8183 | 8182 |
| Host binding | 127.0.0.1 | 127.0.0.1 |
| REST endpoint | `/api/students` | `/api/patients` |
| HTTP status | 200 | 200 |
| Response | `[]` | `[]` |
| Runtime UID | 10001 | 10001 |
| Memory limit | 768 MiB | 768 MiB |
| CPU limit | 1 CPU | 1 CPU |

The baseline deployments remained operational during the experiment.

Both hardened applications successfully responded to the selected HTTP requests after application initialization.

## 12. Vulnerability Database Reproducibility

The controlled Docker image comparison used the same Trivy database snapshots.

### 12.1 Vulnerability Database

- Database version: 2.
- Updated at: 2026-12-02T01:05:16.495951898Z.
- SHA-256:

```text
15f1969dcc0ad1feed136c684b11da83868965c7f7145f5bc49f82caf29198c9
```

### 12.2 Java Vulnerability Database

- Database version: 1.
- Updated at: 2026-12-02T01:00:23.213603868Z.
- SHA-256:

```text
4c23194ba7dd32e087046f9b791377a14bc8cec900f95aeed6a02601520b3254
```

Database checksums were verified before the comparative image scans.

The image scans were performed using local image archives, disabled network access and disabled database updates.

## 13. Acceptance Criteria Evaluation

| Acceptance criterion | Result |
|---|---|
| Original models remain valid | PASS |
| Generation conformance remains at 100% | PASS |
| Both applications build successfully | PASS |
| Existing automated tests pass | PASS |
| Selected REST endpoints return HTTP 200 | PASS |
| Containers execute as non-root users | PASS |
| CRITICAL vulnerability findings reduced to zero | PASS |
| HIGH vulnerability findings reduced to zero | PASS |
| Total vulnerability findings reduced | PASS |
| Docker image size reduced | PASS |
| H2 console disabled | PASS |
| Configured HTTP security headers present | PASS |

All predefined experimental acceptance criteria were satisfied.

The remaining MEDIUM and LOW vulnerability findings and the missing HEALTHCHECK configuration are documented as unresolved security and reliability concerns.

## 14. Research Question Evaluation

### RQ1 — Reduction of Security Findings

Supported under the selected experimental conditions.

The same generator-level hardening interventions reduced the reported vulnerability count from 519 to 120 in both application domains.

### RQ2 — Elimination of HIGH and CRITICAL Findings

Supported under the selected scanning conditions.

Both hardened application images contained zero reported HIGH and CRITICAL vulnerability findings.

### RQ3 — Preservation of Generation and Runtime Properties

Supported within the measured scope.

Both applications retained 100% generation conformance, passed the existing automated tests and returned HTTP 200 on the selected REST endpoints.

### RQ4 — Impact on Container Configuration and Image Size

Supported.

The hardened containers executed using a dedicated non-root user, while reported Docker image disk usage decreased by approximately 31.57%.

## 15. Conclusions

The experiment demonstrates that security improvements can be introduced centrally into the code generation process and inherited by multiple generated applications.

The main observed improvements were:

- A 76.88% reduction in reported Docker image vulnerability occurrences.
- Elimination of all 48 previously reported HIGH and CRITICAL findings per image.
- Elimination of three generator dependency vulnerability findings.
- A 31.57% reduction in reported Docker image disk usage.
- Replacement of root container execution with a dedicated application user.
- Introduction of reusable HTTP security headers.
- Disabling of the H2 database console.
- Preservation of measured generation conformance and buildability.

The results support the introduction of security-oriented generator templates as part of the CG/CI/CD architecture.

The experiment evaluates the combined hardening interventions and does not establish the individual contribution of each modification.

The hardened applications are not considered completely secure. The results are limited to the selected tools, vulnerability database snapshots, application domains and verification procedures.

The subsequent DevSecOps v3 experiment evaluates the automation of these security assessments within Jenkins.

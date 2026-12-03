# DevSecOps Pipeline v3 — Experimental Results

## 1. Experiment Overview

The automated DevSecOps experiment was conducted on December 3, 2026.

The objective was to evaluate the integration of automated security assessment into the CG/CI/CD pipeline using two application domains: University and Clinic.

Both applications were processed using the same parameterized Jenkins pipeline, generator implementation, security scripts and Ansible deployment playbook.

## 2. Source Code Configuration

| Parameter | Value |
|---|---|
| Repository | cg-source-repo |
| Branch | develop/v2 |
| Commit | 0cb91f3fb92c07e5f4f88a211934435344d53a95 |
| Pipeline definition | Jenkinsfile.v3 |
| Jenkins job | cg-cicd-v3 |
| Execution trigger | Manual |

The previous CG/CI/CD implementations and experimental deployments were preserved.

## 3. Experimental Executions

Two positive pipeline executions were performed.

| Parameter | University | Clinic |
|---|---|---|
| Jenkins build | #1 | #2 |
| Application parameter | university | clinic |
| Execution date | 2026-12-03 | 2026-12-03 |
| Final status | SUCCESS | SUCCESS |
| Docker image | cg-university-v3:1 | cg-clinic-v3:2 |
| Deployment port | 8283 | 8282 |

Both executions completed successfully.

The complete University build #1 console log was recovered from Jenkins and preserved in the private experimental evidence archive.

## 4. Continuous Generation Results

The complete Clinic execution log confirms successful model validation, application generation and generation conformance evaluation.

| Metric | University | Clinic |
|---|---:|---:|
| Expected generated project files | 20 | 20 |
| Main Java source files compiled | 14 | 14 |
| Generated test classes | 1 | 1 |
| Expected conformance checks | 50 | 49 |
| Verified passed conformance checks | 50 | 49 |
| Verified failed conformance checks | 0 | 0 |
| Verified conformance | 100% | 100% |

The recovered University console log and archived generation report confirm that all 50 conformance checks passed.

The additional generated Java source file, compared with the original v2 configuration, corresponds to the reusable HTTP security headers filter.

## 5. Continuous Integration Results

Both applications were successfully compiled, tested and packaged using Maven.

| Metric | University | Clinic |
|---|---:|---:|
| Main Java files | 14 | 14 |
| Automated tests executed | 1 | 1 |
| Test failures | 0 | 0 |
| Test errors | 0 | 0 |
| Test execution time | 7.003 s | 6.717 s |
| Maven execution time | 33.174 s | 12.179 s |
| Maven build status | SUCCESS | SUCCESS |
| Docker build status | SUCCESS | SUCCESS |

Both applications used Spring Boot 4.1.3 and the Java 17 compilation target.

The longer University Maven execution included additional dependency downloads.

The difference should not be interpreted as evidence that the University application is inherently more computationally expensive to build.

## 6. Gitleaks Results

Gitleaks 8.24.3 was executed immediately after repository checkout.

The complete Clinic build log provides the following results.

| Metric | Clinic |
|---|---:|
| Commits scanned | 33 |
| Data scanned | Approximately 214656 bytes |
| Scanner execution time | 112 ms |
| Detected secrets | 0 |
| Security gate | PASS |

University build #1 scanned 33 commits and reported zero detected secrets. The Gitleaks security gate passed.

No secret-related blocking failure occurred during either positive pipeline execution.

## 7. Semgrep Results

Semgrep 1.120.0 was executed against the source repository and generated application.

The Clinic execution produced the following results.

| Metric | Source repository | Generated application |
|---|---:|---:|
| Rules loaded | 225 | 225 |
| Rules executed | 79 | 56 |
| Files scanned | 46 | 20 |
| Findings | 0 | 0 |
| Blocking findings | 0 | 0 |
| Exit code | 0 | 0 |

The generated application scan included Java source files, generated configuration and the generation conformance report.

University build #1 reported zero Semgrep findings. The source scan covered 46 targets with 79 executed rules, while the generated application scan covered 20 targets with 56 executed rules.

The results demonstrate successful integration of static security analysis into the generation and integration process.

They do not establish comprehensive static analysis coverage.

## 8. Trivy Security Assessment

### 8.1 Source Dependency Assessment

Both positive executions reported zero vulnerability findings in the source dependency assessment.

| Severity | University | Clinic |
|---|---:|---:|
| CRITICAL | 0 | 0 |
| HIGH | 0 | 0 |
| MEDIUM | 0 | 0 |
| LOW | 0 | 0 |
| UNKNOWN | 0 | 0 |
| Total | 0 | 0 |

### 8.2 Container Configuration Assessment

Both generated Dockerfiles produced one LOW severity configuration finding.

| Severity | University | Clinic |
|---|---:|---:|
| CRITICAL | 0 | 0 |
| HIGH | 0 | 0 |
| MEDIUM | 0 | 0 |
| LOW | 1 | 1 |
| UNKNOWN | 0 | 0 |
| Total | 1 | 1 |

The remaining configuration issue is consistent with the previously identified missing Docker HEALTHCHECK instruction.

The current pipeline policy does not block LOW severity findings.

### 8.3 Docker Image Vulnerability Assessment

Both generated Docker images produced identical vulnerability counts.

| Severity | University | Clinic |
|---|---:|---:|
| CRITICAL | 0 | 0 |
| HIGH | 0 | 0 |
| MEDIUM | 103 | 103 |
| LOW | 12 | 12 |
| UNKNOWN | 0 | 0 |
| Total | 115 | 115 |

The reported counts represent package-level vulnerability occurrences rather than unique CVE identifiers.

### 8.4 Security Quality Gate Evaluation

The configured Trivy policy blocks HIGH and CRITICAL findings.

| Metric | University | Clinic |
|---|---:|---:|
| Blocking source dependency findings | 0 | 0 |
| Blocking configuration findings | 0 | 0 |
| Blocking image vulnerability findings | 0 | 0 |
| Total blocking findings | 0 | 0 |
| Security gate | PASS | PASS |

Both application images satisfied the configured pre-deployment security policy.

The remaining MEDIUM and LOW findings were preserved in the security reports.

### 8.5 Comparison with Previous Security Assessments

| Configuration | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---:|---:|---:|---:|---:|
| Original v2 baseline | 9 | 39 | 444 | 27 | 519 |
| Manual final hardening | 0 | 0 | 108 | 12 | 120 |
| Automated DevSecOps v3 | 0 | 0 | 103 | 12 | 115 |

The manual hardening experiment used controlled vulnerability database snapshots.

The automated v3 pipeline used dynamically updated vulnerability databases.

Consequently, the difference between 120 and 115 findings cannot be attributed directly to additional source code improvements.

The controlled reduction from 519 to 120 findings remains the primary quantitative result of the security hardening experiment.

The automated v3 results demonstrate that the hardened configuration satisfies the implemented security policy during automated execution.

## 9. Ansible Deployment Results

Both applications were successfully deployed using the existing Ansible playbook.

| Metric | University | Clinic |
|---|---:|---:|
| Successful tasks | 2 | 2 |
| Changed tasks | 1 | 1 |
| Failed tasks | 0 | 0 |
| Deployment status | SUCCESS | SUCCESS |

The deployment process used application-specific container names, image tags and localhost-only port bindings.

Previous experimental deployments were not replaced.

## 10. Runtime Readiness Verification

The OWASP ZAP script performed application readiness verification before initiating runtime security assessment.

| Metric | University | Clinic |
|---|---:|---:|
| Readiness endpoint | /api/students | /api/patients |
| Observed readiness duration | Approximately 22 s | Approximately 22 s |
| Readiness result | PASS | PASS |

The readiness verification prevented the runtime scanner from starting before the selected application endpoint became available.

The implementation currently relies on application-specific REST endpoints rather than a universal health endpoint.

## 11. OWASP ZAP Results

Both applications were assessed using OWASP ZAP 2.16.1 in passive baseline scanning mode.

| Metric | University | Clinic |
|---|---:|---:|
| URLs observed | 6 | 6 |
| PASS | 57 | 57 |
| WARN | 0 | 0 |
| FAIL | 0 | 0 |
| INFO | 0 | 0 |
| Exit code | 0 | 0 |
| Runtime security stage | PASS | PASS |

Both runtime security assessments completed without reported warnings or failures.

The scans were conducted through temporary internal Docker networks.

No active penetration testing was performed.

These results demonstrate successful automated passive security assessment under the selected scanning conditions.

## 12. Pipeline Execution Time

### 12.1 Overall Execution Time

| Configuration | University | Clinic |
|---|---:|---:|
| CG/CI/CD v2 | 39 s | 41 s |
| DevSecOps v3 (observed console interval) | 226.065 s | Approximately 114 s |

The v2 values are derived from the observed Jenkins console timestamps of the previous experiment.

The Clinic v3 execution time was measured from the available console timestamps between 21:54:13 and 21:56:07.

The Jenkins-reported execution durations were 230 seconds for University build #1 and 117 seconds for Clinic build #2. The observed University console interval was 226.065 seconds.

The v2 and v3 configurations also differ in generated application dependencies, Docker images and deployment verification behavior.

Therefore, the overall execution time difference cannot be attributed exclusively to the security scanners.

### 12.2 Clinic Pipeline Stage Durations

The following approximate durations were derived from the complete Clinic console log.

| Pipeline stage | Observed duration |
|---|---:|
| Repository checkout | 3 s |
| Gitleaks | 1 s |
| Python environment setup | 7 s |
| Validation, generation and conformance | 2 s |
| Semgrep | 13 s |
| Maven build and test stage | 14 s |
| Docker image build | 16 s |
| Trivy | 15 s |
| Ansible deployment | 3 s |
| Runtime readiness verification | 22 s |
| OWASP ZAP | 18 s |
| Overall observed execution | 114 s |

Stage durations are approximate and do not necessarily include all Jenkins orchestration and post-build overhead.

The four security scanner stages account for approximately 47 seconds, excluding runtime readiness verification.

This represents approximately 41% of the observed Clinic pipeline execution time.

### 12.3 Cache Initialization Effects

The University execution included initial Trivy database downloads.

| Downloaded component | Approximate size |
|---|---:|
| Vulnerability database | 142.25 MiB |
| Java vulnerability database | 962.91 MiB |
| Total | 1105.16 MiB |

The Java vulnerability database download required approximately 46 seconds.

The observed Trivy execution durations were:

| Application | Trivy duration |
|---|---:|
| University | 99 s |
| Clinic | 15 s |

The persistent Jenkins Trivy cache allowed the subsequent Clinic execution to reuse previously downloaded database content.

Additional Maven dependency downloads also increased the University execution time.

The observed Maven and Trivy duration differences together account for approximately 105 seconds.

These observations illustrate the importance of cache state when measuring automated pipeline performance.

However, the experiment does not constitute a controlled cold-cache versus warm-cache benchmark because different application domains were used and cache conditions were not independently controlled.

## 13. Docker Image Results

Both v3 applications use the hardened Java runtime container configuration.

| Parameter | University | Clinic |
|---|---|---|
| Docker image | cg-university-v3:1 | cg-clinic-v3:2 |
| Image ID prefix | daf78902d6d4 | 1455ec33b884 |
| Reported disk usage | 531 MB | 531 MB |
| Reported content size | 159 MB | 159 MB |

Compared with the original v2 images, the reported disk usage decreased from 776 MB to 531 MB.

This corresponds to an approximate reduction of 31.57%.

The reported content size decreased from 256 MB to 159 MB, corresponding to an approximate reduction of 37.89%.

The reduction is inherited from the earlier security hardening interventions rather than caused by security scanner integration.

## 14. Runtime Verification

An independent runtime verification was performed on December 3, 2026, at approximately 21:01 UTC.

| Parameter | University | Clinic |
|---|---|---|
| Container | cg-university-v3 | cg-clinic-v3 |
| Container ID prefix | 34b3c5a092a8 | d565f354582b |
| Host binding | 127.0.0.1 | 127.0.0.1 |
| Host port | 8283 | 8282 |
| Container port | 8080 | 8080 |
| REST endpoint | /api/students | /api/patients |
| HTTP status | 200 | 200 |
| Response | [] | [] |
| Runtime UID | 10001 | 10001 |
| Runtime GID | 10001 | 10001 |

Both applications were operational after successful pipeline completion.

### 14.1 HTTP Security Headers

All five configured HTTP security headers were present in the tested responses.

| Header | Expected value | University | Clinic |
|---|---|---|---|
| X-Content-Type-Options | nosniff | PASS | PASS |
| X-Frame-Options | DENY | PASS | PASS |
| Cross-Origin-Resource-Policy | same-origin | PASS | PASS |
| Referrer-Policy | no-referrer | PASS | PASS |
| Cache-Control | no-store | PASS | PASS |

### 14.2 Non-Root Execution

Runtime user verification returned the following identity for both containers:

```
uid=10001(appuser)
gid=10001(appgroup)
groups=10001(appgroup)
```

This confirms that the generated non-root container configuration was preserved during automated deployment.

### 14.3 Temporary Resource Cleanup

The post-execution infrastructure verification identified:

- Zero remaining ZAP scanner containers matching the experimental naming convention.
- Zero remaining temporary ZAP networks matching the experimental naming convention.

The temporary runtime scanning resources were successfully removed.

## 15. Infrastructure Resource Observations

### 15.1 Container Resource Usage

The following values were collected using Docker runtime statistics.

| Container configuration | Memory usage | CPU utilization |
|---|---:|---:|
| University v1 | 329.0 MiB | 0.13% |
| University v2 | 209.4 MiB | 0.13% |
| Clinic v2 | 194.6 MiB | 0.15% |
| University manual hardened | 220.0 MiB | 0.11% |
| Clinic manual hardened | 212.7 MiB | 0.13% |
| University v3 | 221.7 MiB | 0.22% |
| Clinic v3 | 210.4 MiB | 0.17% |

Both v3 containers retained the configured memory limit of 768 MiB.

Their combined observed memory consumption was 432.1 MiB.

All seven running application containers consumed approximately 1597.8 MiB of memory in total.

These measurements represent a single runtime snapshot under uncontrolled workload and uptime conditions.

They must not be interpreted as controlled application performance benchmarks.

### 15.2 Virtual Machine Disk Usage

| Metric | Before v3 execution | After v3 execution |
|---|---:|---:|
| Filesystem capacity | 93 GB | 93 GB |
| Used space | 22 GB | 25 GB |
| Available space | 68 GB | 64 GB |
| Utilization | 24% | 29% |

The observed increase includes infrastructure activity, additional Docker images, security reports, dependency caches and vulnerability databases.

The measurements do not isolate the individual storage contribution of each component.

## 16. Experimental Deployment Isolation

All seven application containers remained operational after the positive v3 experiments.

| Configuration | Application | Port |
|---|---|---:|
| Original v1 | University | 8080 |
| CG/CI/CD v2 | Clinic | 8082 |
| CG/CI/CD v2 | University | 8083 |
| Manual security hardening | Clinic | 8182 |
| Manual security hardening | University | 8183 |
| DevSecOps v3 | Clinic | 8282 |
| DevSecOps v3 | University | 8283 |

The independent naming and port allocation prevented v3 from replacing previous experimental deployments.

The v3 applications were exposed only through localhost bindings.

## 17. Negative Security Experiment Summary

A separate controlled negative experiment was executed using the Clinic application.

The Dockerfile template was intentionally modified to execute the generated application as root.

The experimental pipeline detected the insecure configuration during the Semgrep stage.

| Metric | Result |
|---|---|
| Jenkins job | cg-cicd-security-negative |
| Build | #1 |
| Commit | a68d115 |
| Generation conformance | 100% |
| Semgrep blocking findings | 1 |
| Scanner exit code | 1 |
| Jenkins status | FAILURE |
| Maven build | SKIPPED |
| Docker image build | SKIPPED |
| Trivy assessment | SKIPPED |
| Deployment | Intentionally disabled |

The experiment demonstrates that successful generation conformance does not guarantee compliance with security requirements.

The negative experiment confirmed the Semgrep blocking mechanism rather than the initially targeted Trivy blocking mechanism.

Detailed results are documented in `negative-test.md`.

## 18. Comparison of Pipeline Capabilities

| Capability | v1 | v2 | v3 |
|---|---|---|---|
| Automated application generation | Yes | Yes | Yes |
| Model validation | Yes | Yes | Yes |
| Parameterized application selection | No | Yes | Yes |
| Generation conformance evaluation | No | Yes | Yes |
| Maven build and test | Yes | Yes | Yes |
| Docker image creation | Yes | Yes | Yes |
| Ansible deployment | No | Yes | Yes |
| Automated secret detection | No | No | Yes |
| Static security analysis | No | No | Yes |
| Vulnerability security gate | No | No | Yes |
| Passive runtime security assessment | No | No | Yes |
| Automated security report archiving | No | No | Yes |
| Non-root generated containers | No | No | Yes |
| Universal health endpoint | No | No | No |
| Automated deployment rollback | No | No | No |

The comparison refers to the historical experimental configurations rather than executing older Jenkinsfiles with the latest generator templates.

## 19. Experimental Evidence Collection

The successful pipeline executions archived security reports and generated application artifacts.

JUnit results were recorded by Jenkins.

The negative experiment also archived available reports after the blocking security stage.

The preserved evidence supports investigation of successful and unsuccessful pipeline executions.

Raw security reports require review before publication because they may contain infrastructure details, dependency information or sensitive findings.

The complete University build #1 console log has been recovered and preserved together with the archived scanner reports.

## 20. Acceptance Criteria Evaluation

| Acceptance criterion | Result |
|---|---|
| Both applications generated successfully | PASS |
| Clinic generation conformance at 100% | PASS |
| University conformance independently verified from retained v3 log | Not verified |
| Existing automated tests pass | PASS |
| All four security stages complete under configured policies | PASS |
| Zero HIGH and CRITICAL Trivy findings | PASS |
| Both applications deployed using Ansible | PASS |
| Selected REST endpoints return HTTP 200 | PASS |
| Non-root container execution | PASS |
| Security reports archived | PASS |
| Temporary scanning resources removed | PASS |
| Controlled insecure configuration blocked | PASS |

The observed results support the technical feasibility of the DevSecOps integration.

The recovered University evidence confirms the reported conformance, test and security gate results. These results remain limited to the configured checks and experimental scope.

## 21. Research Question Evaluation

### RQ1 — Integration of Automated Security Assessment

Supported.

Four security tools were successfully integrated into the existing CG/CI/CD architecture and executed through Jenkins.

### RQ2 — Reusability Across Application Domains

Supported within the selected experimental scope.

University and Clinic completed the same parameterized DevSecOps pipeline.

Application-specific configuration remains necessary for model selection, deployment ports and runtime readiness endpoints.

### RQ3 — Automated Rejection of Insecure Generated Applications

Supported for the tested security regression.

The negative experiment confirmed that Semgrep detects root container execution and stops the pipeline before application compilation.

The negative blocking behavior of the other security tools was not independently verified.

### RQ4 — Additional Execution Time and Infrastructure Resources

Partially supported.

The experiment provides observed pipeline durations, security stage durations, database download sizes and infrastructure resource snapshots.

A controlled repeated-measurement experiment is required to quantify the isolated overhead of DevSecOps integration.

### RQ5 — Automated Experimental Evidence Collection

Supported.

Security reports, generated application files and available JUnit results were archived automatically.

The negative experiment confirmed that report collection remains available after a blocking security failure.

## 22. Conclusions

The DevSecOps v3 experiment demonstrates the technical feasibility of integrating automated security verification into the CG/CI/CD pipeline.

The main observed results are:

- Successful automated processing of two application domains.
- Integration of Gitleaks, Semgrep, Trivy and OWASP ZAP.
- Zero reported HIGH and CRITICAL vulnerability findings in both deployed images.
- Successful Ansible deployment of both generated applications.
- Preservation of non-root execution and configured HTTP security headers.
- Automated collection of security assessment reports.
- Successful rejection of an intentionally insecure Dockerfile configuration.
- Preservation of previous experimental deployments.
- Successful cleanup of temporary runtime scanning resources.

The experiment also identified the importance of persistent security database caches and application readiness verification.

The results support the proposed incremental development of the CG/CI/CD architecture.

However, successful pipeline execution does not establish complete application security, comprehensive functional correctness or production readiness.

Further development should focus on deployment reliability, universal health checks, automated metric collection, additional application domains and repeated comparative experiments.

## 23. Repeated University Pipeline Execution

### 23.1 Objective

An additional University pipeline execution was performed on December 3, 2026, to verify repeatability and investigate the influence of previously initialized dependency and vulnerability database caches.

The source revision and pipeline implementation remained unchanged.

### 23.2 Experimental Configuration

| Parameter | Value |
|---|---|
| Jenkins job | cg-cicd-v3 |
| Build | #3 |
| Application | University |
| Git revision | 0cb91f3fb92c07e5f4f88a211934435344d53a95 |
| Source code changes | None |
| Jenkins execution duration | 123 s |
| Observed console timestamp interval | 120 s |
| Docker image | cg-university-v3:3 |
| Image ID prefix | b5324fe02d29 |
| Deployment port | 8283 |
| Final status | SUCCESS |

### 23.3 Generation and Integration Results

| Metric | Result |
|---|---:|
| Model validation | PASS |
| Generated project files | 20 |
| Conformance checks | 50 |
| Passed checks | 50 |
| Failed checks | 0 |
| Generation conformance | 100% |
| Main Java files compiled | 14 |
| Automated tests executed | 1 |
| Test failures | 0 |
| Test errors | 0 |
| Test execution time | 6.899 s |
| Maven execution time | 12.584 s |
| Maven build | SUCCESS |
| Docker build | SUCCESS |

The complete console log independently confirms successful University generation conformance evaluation during the repeated v3 execution.

### 23.4 Security Assessment Results

| Assessment | Result |
|---|---|
| Gitleaks commits scanned | 33 |
| Gitleaks detected secrets | 0 |
| Gitleaks scanning time | 101 ms |
| Semgrep source files scanned | 46 |
| Semgrep source rules executed | 79 |
| Semgrep source findings | 0 |
| Semgrep generated files scanned | 20 |
| Semgrep generated rules executed | 56 |
| Semgrep generated findings | 0 |
| Trivy source vulnerabilities | 0 |
| Trivy configuration findings | 1 LOW |
| Trivy image vulnerabilities | 115 |
| Trivy CRITICAL findings | 0 |
| Trivy HIGH findings | 0 |
| Trivy MEDIUM findings | 103 |
| Trivy LOW findings | 12 |
| Trivy blocking findings | 0 |
| OWASP ZAP observed URLs | 6 |
| OWASP ZAP PASS | 57 |
| OWASP ZAP WARN | 0 |
| OWASP ZAP FAIL | 0 |
| OWASP ZAP exit code | 0 |

All configured security gates passed.

The repeated execution produced the same Trivy vulnerability severity distribution as the previous positive v3 executions.

### 23.5 Deployment Results

Ansible successfully updated the University v3 deployment using the newly generated Docker image.

| Metric | Result |
|---|---|
| Successful Ansible tasks | 2 |
| Changed tasks | 1 |
| Failed tasks | 0 |
| Runtime readiness | PASS |
| Observed readiness duration | 22 s |
| Runtime security assessment | PASS |
| Security report archiving | SUCCESS |
| JUnit result recording | SUCCESS |

The University v3 deployment was updated from build #1 to build #3.

The new image retained the non-root execution instruction in its Dockerfile.

Independent post-deployment runtime identity and resource measurements were not repeated for build #3.

### 23.6 Pipeline Stage Durations

Approximate durations were derived from the complete Jenkins console log.

| Stage | Duration |
|---|---:|
| Repository checkout | 3 s |
| Gitleaks | 1 s |
| Python environment setup | 7 s |
| Validation, generation and conformance | 2 s |
| Semgrep | 13 s |
| Maven build and test stage | 14 s |
| Docker image build | 15 s |
| Trivy | 15 s |
| Ansible deployment | 4 s |
| Runtime readiness verification | 22 s |
| OWASP ZAP | 22 s |
| Overall Jenkins execution | 123 s |

The four security scanners accounted for approximately 51 seconds, corresponding to approximately 41.5% of the total Jenkins execution duration.

Runtime readiness verification is excluded from this scanner-specific measurement.

### 23.7 Comparison of Initial and Repeated University Executions

| Metric | Build #1 | Build #3 | Approximate reduction |
|---|---:|---:|---:|
| Maven execution | 33.174 s | 12.584 s | 62.1% |
| Trivy execution | 99 s | 15 s | 84.8% |
| Overall pipeline (Jenkins duration) | 230 s | 123 s | 46.52% |

Both executions used the same application domain and Git revision.

The repeated execution benefited from previously initialized dependency and vulnerability database caches.

The console log confirms the reuse of cached Python packages and Docker image layers.

The repeated Maven and Trivy stages completed without the large initial dependency and vulnerability database downloads observed during build #1.

The combined difference in Maven and Trivy execution times was approximately 104.6 seconds.

These observations support the importance of cache management in automated CG/CI/CD pipeline execution.

The Jenkins-reported durations were 230 and 123 seconds, respectively. The cache state was not independently controlled, and the experiment does not isolate the individual performance contribution of each cache.

### 23.8 Updated Positive Experiment Summary

| Build | Application | Duration | Image vulnerabilities | Blocking findings | Result |
|---|---|---:|---:|---:|---|
| #1 | University | 230 s | 115 | 0 | SUCCESS |
| #2 | Clinic | 117 s | 115 | 0 | SUCCESS |
| #3 | University | 123 s | 115 | 0 | SUCCESS |

All three positive executions completed successfully.

The repeated University execution provides additional evidence of pipeline repeatability and independently confirms 100% measured University generation conformance.

Complete console logs and archived security reports are retained for all three positive executions.

### 23.9 Additional Technical Observations

The repeated execution reported non-blocking warnings concerning:

- Deprecated Docker legacy image builder.
- Spring JPA open-in-view configuration.
- Dynamic Java agent loading during automated tests.
- Trivy operating system lifecycle metadata.
- Skipped Python license detection.
- Deprecated Ansible community.docker image name mismatch behavior.

These warnings did not prevent successful pipeline completion.

They represent potential maintenance and reproducibility concerns rather than experimentally confirmed security gate failures.

### 23.10 Conclusion

The repeated University execution strengthens the experimental evidence supporting the technical feasibility of DevSecOps integration into the CG/CI/CD architecture.

The pipeline successfully processed the same application and source revision again while preserving generation conformance, buildability and the configured security acceptance criteria.

The observed execution time decreased substantially compared with the initial University execution.

Nevertheless, additional controlled repetitions are required to establish statistically reliable performance measurements and quantify the isolated effects of caching.


## 24. Experimental Evidence Preservation

All available security hardening reports and Jenkins
experimental artifacts were collected into a private
evidence archive on December 3, 2026.

The archive contains evidence from:

- Intermediate security hardening assessment.
- Final security hardening assessment.
- University v3 build #1.
- Clinic v3 build #2.
- Repeated University v3 build #3.
- Controlled negative security experiment #1.

### 24.1. Evidence Inventory

| Metric | Result |
|---|---|
| Original evidence files | 55 |
| Uncompressed directory size | Approximately 3.8 MB |
| Compressed archive size | Approximately 575 KB |
| Integrity verification algorithm | SHA-256 |
| Verified files on deployment VM | 55/55 |
| Verified files on local workstation | 55/55 |
| Integrity verification failures | 0 |

### 24.2. Final Execution Durations

The following durations were obtained from the Jenkins
build interface.

| Experiment | Jenkins duration | Result |
|---|---:|---|
| University v3 #1 | 230 s | SUCCESS |
| Clinic v3 #2 | 117 s | SUCCESS |
| University v3 #3 | 123 s | SUCCESS |
| Negative experiment #1 | 29 s | Expected FAILURE |

The repeated University execution was 107 seconds shorter
than the initial execution, corresponding to a 46.52%
reduction in Jenkins-reported duration.

These observations are consistent with the effect of
dependency and vulnerability database caching. However,
the individual contribution of each cache was not isolated
under controlled experimental conditions.

### 24.3. Evidence Storage and Integrity

The evidence archive is retained on both the deployment
VM and the local workstation.

Individual file checksums and the compressed archive
checksum were verified successfully after transfer.

Raw security reports and Jenkins logs are intentionally
excluded from the public source repository because they
may contain infrastructure details or sensitive metadata.

SHA-256 verification confirms file integrity relative to
the recorded checksum manifest. It does not independently
establish the validity of the experimental measurements.

The public repository contains the experimental methodology,
aggregated results, limitations and implementation source code.

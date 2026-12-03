# DevSecOps Pipeline v3 — Experimental Limitations

## 1. Purpose

This document identifies the limitations of the automated DevSecOps v3 experiment and defines the boundaries of the conclusions derived from the experimental results.

The limitations concern security assessment coverage, pipeline architecture, deployment reliability, experimental reproducibility and generalizability.

## 2. Limited Application Domains

The automated pipeline was evaluated using two application domains:

- University.
- Clinic.

Both applications contain three domain entities and share the same generated Spring Boot architecture.

The results demonstrate that the implemented pipeline supports multiple application domains within the selected architectural configuration.

However, they do not establish universal applicability to arbitrary application architectures, programming languages or domain complexity levels.

Further experiments involving additional application domains are required.

## 3. Application-Specific Pipeline Configuration

Although pipeline v3 supports parameterized application selection, several configuration elements remain application-specific:

- Input model paths.
- Application identifiers.
- Deployment ports.
- Runtime readiness endpoints.

Adding a new application domain currently requires extending the corresponding configuration mappings.

The pipeline therefore represents a reusable parameterized architecture rather than a completely domain-independent implementation.

A universal application configuration mechanism and standardized health endpoint would reduce the remaining application-specific dependencies.

## 4. Security Assessment Coverage

The pipeline integrates four complementary security tools:

| Tool | Assessment scope |
|---|---|
| Gitleaks | Committed secrets |
| Semgrep | Static security analysis |
| Trivy | Known vulnerabilities and configuration issues |
| OWASP ZAP | Passive runtime security assessment |

Each tool evaluates a specific subset of security properties.

The combined assessments do not establish complete application security.

The pipeline does not replace comprehensive security testing, manual security review or production security governance.

## 5. Gitleaks Limitations

Gitleaks analyzes Git history reachable from the selected source revision.

The assessment does not establish the absence of secrets in:

- Untracked files.
- Other repository branches.
- Jenkins credentials.
- External repositories.
- Runtime environment variables.
- External configuration systems.

The positive experiments reported no detected secrets.

However, an intentionally introduced secret was not used to independently verify the negative blocking behavior of the Gitleaks stage.

## 6. Semgrep Limitations

Semgrep analyzes the source repository and generated application using the selected `p/security-audit` rule collection.

The analysis depends on supported languages, available rules and file inclusion policies.

The negative experiment demonstrated that the generated Dockerfile was rejected because of root container execution.

However, the corresponding generator template was not rejected during the source repository scan.

This observation illustrates the importance of scanning generated artifacts separately from generator source code.

The experiment does not establish comprehensive analysis coverage of Jinja2 templates or generated application logic.

External Semgrep rules were not fully frozen, which limits long-term reproducibility.

## 7. Trivy Limitations

### 7.1 Vulnerability Database Updates

The automated pipeline uses dynamically updated vulnerability databases.

This behavior is appropriate for continuous security assessment because newly disclosed vulnerabilities should be detected during subsequent builds.

However, it reduces experimental reproducibility.

The same application image may produce different vulnerability counts at different times.

The manual hardening experiment used controlled database snapshots, while the automated v3 experiment permitted database updates.

The difference between 120 findings in the manual experiment and 115 findings in the automated experiment cannot be attributed directly to additional source code improvements.

### 7.2 Vulnerability Interpretation

Trivy findings represent known vulnerabilities associated with detected packages and available vulnerability records.

The findings are not independently verified as exploitable within the generated application.

Reported counts represent package-level occurrences rather than unique CVE identifiers.

Zero reported findings in a severity category does not guarantee the absence of vulnerabilities.

### 7.3 Blocking Policy

The implemented Trivy security gate blocks findings classified as HIGH or CRITICAL.

MEDIUM, LOW and UNKNOWN findings do not independently block the pipeline.

Both positive v3 application images retained the following findings:

| Severity | Findings per image |
|---|---:|
| CRITICAL | 0 |
| HIGH | 0 |
| MEDIUM | 103 |
| LOW | 12 |
| Total | 115 |

The selected severity threshold is an experimental security policy rather than a universally applicable production security standard.

The remaining findings require consideration during future maintenance.

### 7.4 Negative Gate Verification

The controlled negative experiment was initially intended to verify Trivy rejection of root container execution.

However, Semgrep detected the violation before the Trivy stage could execute.

Consequently, the negative blocking behavior of the integrated Trivy script was not independently verified through this experiment.

The positive experiments confirmed successful execution of the Trivy stage when no blocking findings were reported.

## 8. OWASP ZAP Limitations

### 8.1 Passive Scanning Scope

OWASP ZAP operates in passive baseline scanning mode.

The runtime assessment does not include:

- Active penetration testing.
- Authenticated scanning.
- Comprehensive OpenAPI-based exploration.
- Authorization testing.
- Business logic security testing.
- Exhaustive REST endpoint coverage.

Both applications completed the selected passive assessments without reported warnings or failures.

These results apply only to the observed scanning scope.

### 8.2 Warning Handling Policy

The current integration accepts exit codes 0 and 2.

Exit code 2 represents a completed scan with warnings.

The script does not independently enforce a severity-based policy using the JSON alert report.

Consequently, alerts classified as warnings may not block the pipeline, regardless of their reported risk level.

The current ZAP implementation must therefore be interpreted as automated runtime security assessment with limited exit-code-based enforcement.

A stricter runtime security policy would require explicit blocking rules or independent evaluation of alert severity.

### 8.3 Scanner Reproducibility

The OWASP ZAP image version is specified in the security script.

However, the exact external add-on and rule configurations were not fully frozen.

Future assessments may produce different results even when the generated application remains unchanged.

## 9. Post-Deployment Security Assessment

The OWASP ZAP assessment executes after Ansible deployment.

If runtime readiness verification or the ZAP stage fails, the Jenkins pipeline terminates with FAILURE.

However, the deployed application is not automatically removed or rolled back.

The current architecture does not provide transactional deployment behavior.

Therefore, a failed post-deployment security assessment may leave the newly deployed application running.

This limitation is assigned to the subsequent deployment reliability increment.

## 10. Runtime Readiness Limitations

Application readiness is verified using application-specific REST endpoints.

The current implementation uses:

- `/api/students` for University.
- `/api/patients` for Clinic.

Successful HTTP responses demonstrate availability of the selected endpoints.

However, they do not establish complete application health or availability of all internal components.

The generated Dockerfiles also lack a dedicated HEALTHCHECK instruction.

Trivy reports this configuration issue as a LOW severity finding.

A standardized health endpoint and Docker health check mechanism are planned for future development.

## 11. Deployment Reliability Limitations

The existing Ansible playbook manages application container deployment.

However, the current architecture does not implement:

- Automated rollback to the previous stable version.
- Health-based deployment acceptance.
- Stable release retention policies.
- Automated cleanup of obsolete application images.
- Zero-downtime deployment.
- Persistent application data management.

The applications use an in-memory H2 database.

Replacing an application container may therefore result in the loss of application data.

The current deployment mechanism is appropriate for controlled experimental prototypes but does not establish production-grade deployment reliability.

## 12. Negative Experiment Limitations

The controlled negative experiment introduced one security regression into the Clinic Dockerfile template.

The original non-root execution instruction was replaced with `USER root`.

Semgrep detected the violation and returned exit code 1.

Jenkins subsequently skipped Maven compilation, Docker image creation and Trivy assessment.

The experiment confirms the negative blocking behavior of Semgrep under the selected conditions.

However, the following limitations apply:

- Only one application domain was tested.
- Only one security regression was introduced.
- Other security gates were not independently tested using negative scenarios.
- Deployment and runtime assessment stages were intentionally removed from the experimental pipeline.
- Deployment skipping in the unchanged Jenkinsfile.v3 was not independently demonstrated.
- The experiment was not repeated under statistically controlled conditions.

The results support the feasibility of automated security rejection but do not establish comprehensive security enforcement coverage.

## 13. Generation Conformance Limitations

The generation conformance evaluator verifies predefined structural properties of the generated application.

It does not establish complete semantic correctness or security compliance.

The negative experiment demonstrated this distinction:

| Metric | Positive Clinic | Negative Clinic |
|---|---:|---:|
| Generation conformance | 100% | 100% |
| Semgrep findings | 0 | 1 |
| Security gate | PASS | FAIL |

Both configurations satisfied the implemented generation conformance checks.

However, the intentionally insecure configuration failed static security analysis.

Generation conformance and security assessment must therefore be interpreted as complementary evaluation dimensions.

## 14. Functional Testing Limitations

Each generated application currently contains one automated application context test.

Successful Maven execution demonstrates compilation, packaging and successful application context initialization.

The existing test suite does not comprehensively evaluate:

- CRUD operation correctness.
- Entity relationship behavior.
- Business rules.
- Input validation.
- Error handling.
- Data consistency.
- Concurrent request processing.

HTTP 200 responses from selected endpoints demonstrate limited runtime availability rather than complete functional correctness.

Additional automated functional API testing is required.

## 15. Infrastructure Security Limitations

All experiments were conducted on a shared development virtual machine.

Jenkins, Docker, application containers and security scanning tools operate within the same infrastructure environment.

The Jenkins execution account has access to the Docker daemon.

This represents a privileged infrastructure capability and limits isolation between pipeline execution and the underlying host.

Although scanner containers use selected isolation mechanisms, the overall infrastructure does not establish production-grade separation between trusted and untrusted workloads.

The experiment focuses on generated application security and automated assessment rather than comprehensive CI/CD infrastructure security.

## 16. Dependency and Image Reproducibility

The pipeline specifies versions for its primary security scanning tools.

However, several external components remain mutable:

- Docker image tags.
- Vulnerability databases.
- External scanner rule collections.
- Transitive dependencies.
- Available package repository content.

The generated application base image is referenced using a version tag rather than an immutable digest.

Future builds may therefore differ from the original experimental builds even when the source revision remains unchanged.

Historical experiment reproduction requires preservation of the corresponding source revision, image identifiers, scanner configuration and external dependency metadata.

## 17. Performance Measurement Limitations

The positive experiments produced the following observed execution times:

| Configuration | University | Clinic |
|---|---:|---:|
| CG/CI/CD v2 | 39 s | 41 s |
| DevSecOps v3 (observed console interval) | 226.065 s | Approximately 114 s |

The v2 and v3 configurations differ in multiple aspects, including application dependencies, container images, security assessment and runtime readiness verification.

The execution time difference cannot therefore be attributed exclusively to security scanner integration.

The University v3 execution also included additional Maven dependency downloads and initial Trivy database downloads.

The Clinic execution reused previously initialized caches.

These executions do not constitute a controlled performance benchmark.

## 18. Resource Measurement Limitations

CPU and memory utilization were collected as runtime snapshots.

The measurements were not obtained under standardized application workloads.

The containers also differed in uptime and previous runtime activity.

Consequently, the observations cannot establish statistically significant differences in application resource efficiency.

The measured virtual machine disk usage includes multiple experimental deployments, Docker images, security reports and dependency caches.

The individual storage contribution of each component was not isolated.

## 19. Experimental Evidence Limitations

The available University v3 console log does not contain all initial pipeline stages.

Detailed generation conformance, Gitleaks and Semgrep statistics cannot be independently confirmed from the currently retained log.

The successful final Jenkins status supports successful completion of the configured stages but does not replace detailed experimental evidence.

Where available, archived Jenkins reports should be used to recover the missing measurements.

Raw security reports may contain infrastructure details, dependency information or sensitive findings.

Such reports require review before publication in a public repository.

## 20. Limited Experimental Repetition

The automated DevSecOps experiment consists of two positive application executions and one controlled negative execution.

The experiment demonstrates technical feasibility under the selected conditions.

It does not provide sufficient repeated measurements to establish:

- Statistical significance.
- Average pipeline execution time.
- Execution time variability.
- Security gate reliability across repeated runs.
- Controlled cold-cache and warm-cache performance differences.

Future comparative experiments should use repeated executions with documented environmental conditions.

## 21. Development Productivity Limitations

The measured pipeline execution time represents automated generation, integration, security assessment and deployment time.

It does not represent the complete software development effort.

The experiment does not include an equivalent manually developed application evaluated using the same functional and security acceptance criteria.

Consequently, the current results cannot quantify the overall reduction in software development time attributable to the CG/CI/CD approach.

A controlled comparison with manual application development is required to evaluate development productivity.

## 22. Threats to Validity

| Validity category | Identified limitation |
|---|---|
| Internal validity | Multiple architectural changes between pipeline versions |
| External validity | Two small application domains |
| Construct validity | Scanner findings and structural checks used as quality indicators |
| Conclusion validity | Limited experimental repetition |
| Measurement validity | Uncontrolled cache conditions and resource snapshots |
| Reproducibility | Dynamic databases, external rules and mutable image tags |

These limitations restrict the scope of the conclusions but do not invalidate the observed successful pipeline executions or the confirmed Semgrep rejection mechanism.

## 23. Future Development Priorities

The subsequent CG/CI/CD development increments should focus on:

1. Universal application health checks.
2. Deployment readiness and acceptance verification.
3. Automated rollback mechanisms.
4. Retention of stable application versions.
5. Controlled cleanup of obsolete Docker images.
6. Automated collection of experimental metrics.
7. Extension to an additional application domain.
8. Comprehensive functional API testing.
9. Repeated comparative experiments.
10. Final evaluation of the proposed CG/CI/CD architecture.

Additional security improvements may be introduced where required, but they should remain aligned with the research objectives and incremental development roadmap.

## 24. Conclusion

The DevSecOps v3 experiment demonstrates that automated security assessment can be integrated into a reusable Continuous Generation, Continuous Integration and Continuous Deployment architecture.

Both experimental applications completed the configured security assessments and were successfully deployed.

The controlled negative experiment confirmed that Semgrep can reject an intentionally insecure generated configuration before compilation and Docker image creation.

Nevertheless, the current implementation does not establish complete security coverage, comprehensive functional correctness, production readiness or statistically validated development productivity improvements.

The results should be interpreted as experimental evidence supporting the technical feasibility of automated security assessment within the proposed CG/CI/CD architecture.

The identified limitations provide the basis for subsequent development increments and further experimental evaluation.

## 25. Updated Limitations Following Repeated Execution

An additional successful University execution was performed after the initial experimental assessment.

The updated experimental dataset consists of three positive pipeline executions and one controlled negative execution.

The complete console log of University build #3 confirms successful execution of all configured security stages and 100% generation conformance.

This provides additional evidence of repeatability and addresses the lack of detailed University generation and static security assessment measurements at the application level.

The original build #1 console log was subsequently recovered from Jenkins and preserved in the private evidence archive.

The comparison between University builds #1 and #3 provides an initial indication of the influence of previously initialized caches.

The following limitations remain:

- Jenkins-reported execution durations are available, but cache conditions were not independently controlled.
- Cache conditions were not independently controlled.
- Individual cache contributions were not isolated.
- Only one additional University execution was performed.
- Statistical significance and execution time variability were not established.
- Independent runtime resource and user identity measurements were not repeated after build #3.
- Negative blocking behavior remains directly verified only for Semgrep.

The repeated execution strengthens the technical feasibility assessment but does not constitute a statistically controlled performance experiment.

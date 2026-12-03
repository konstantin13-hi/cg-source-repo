# Security Hardening — Experimental Limitations

## 1. Purpose

This document describes the limitations of the security hardening experiment and defines the boundaries within which the experimental results should be interpreted.

The identified limitations are relevant to the validity, reproducibility and generalizability of the research.

## 2. Limited Number of Application Domains

The experiment was conducted using two application domains:

- University.
- Clinic.

Both applications contain three domain entities and use the same generated Spring Boot architecture.

Although the results demonstrate that generator-level security improvements can be inherited by multiple applications, they do not establish effectiveness across all possible application domains, architectures or complexity levels.

Additional experiments involving more complex domain models are required.

## 3. Combined Hardening Interventions

Multiple security improvements were introduced during the experiment:

- Generator dependency upgrade.
- Spring Boot dependency upgrade.
- Replacement of the JDK container image with a JRE image.
- Non-root container execution.
- Disabling the H2 database console.
- Introduction of HTTP security headers.

The experiment evaluates the combined effect of these interventions.

The individual contribution of each modification was not isolated through separate controlled experiments.

Therefore, the observed vulnerability reduction cannot be attributed exclusively to a single intervention.

## 4. Vulnerability Scanner Limitations

Trivy identifies known vulnerabilities using package metadata and available vulnerability databases.

The reported findings do not necessarily represent exploitable vulnerabilities in the specific application context.

Similarly, the absence of reported findings does not guarantee the absence of vulnerabilities.

The reported vulnerability counts represent package-level occurrences rather than unique CVE identifiers.

The experiment does not include manual exploitability verification or comprehensive penetration testing.

## 5. Remaining Vulnerability Findings

Despite the observed reduction in vulnerability findings, both final hardened images contained:

| Severity | Remaining findings per image |
|---|---:|
| CRITICAL | 0 |
| HIGH | 0 |
| MEDIUM | 108 |
| LOW | 12 |
| Total | 120 |

These findings remain relevant to future security maintenance.

The absence of HIGH and CRITICAL findings satisfies the selected experimental acceptance criteria but does not establish complete application security.

## 6. Vulnerability Database Reproducibility

The baseline and hardened Docker image scans used identical Trivy vulnerability database snapshots.

Database integrity was verified using SHA-256 checksums.

However, vulnerability databases evolve over time as new vulnerabilities are discovered and existing vulnerability records are updated.

Future scans may produce different results even when the application source code remains unchanged.

The experimental results must therefore be interpreted in relation to the preserved database snapshots.

## 7. Scanner Rule Reproducibility

Although scanner versions were preserved, all external rule collections were not fully frozen.

This limitation applies to:

- Semgrep Registry rules.
- Trivy configuration checks.
- OWASP ZAP scanning rules and add-ons.

Consequently, identical scanner versions do not necessarily guarantee identical analysis behavior in future experiments.

A more reproducible environment would preserve the exact rule collections and scanner configuration alongside the vulnerability database snapshots.

## 8. Static Analysis Coverage

Semgrep was used to analyze the source repository and generated applications.

However, the analysis is limited to the supported languages, selected rules and files included in the scanning scope.

The baseline and final assessments also included different numbers of scanned files.

The experiment does not establish complete static analysis coverage of the generator, Jinja2 templates or generated application logic.

Zero reported findings should not be interpreted as proof of secure source code.

## 9. Secret Detection Coverage

Gitleaks assessed the Git history reachable from the selected source revisions.

No secret findings were reported.

However, the assessment does not establish the absence of secrets in:

- Untracked local files.
- Other Git branches.
- External configuration systems.
- Jenkins credentials.
- Runtime environment variables.
- External repositories.

Secret detection is therefore limited to the selected repository history and scanner configuration.

## 10. Runtime Security Assessment Coverage

OWASP ZAP was executed in passive baseline scanning mode.

The scans targeted selected REST endpoints of the generated applications.

The assessment did not include:

- Active penetration testing.
- Authenticated scanning.
- Comprehensive REST API exploration.
- Authorization testing.
- Business logic security testing.
- Exhaustive input validation testing.
- Complete endpoint coverage.

Both applications returned successful results under the selected scanning conditions, but this does not establish complete runtime security.

## 11. Runtime Scanning Environment Differences

The baseline OWASP ZAP assessment used host networking.

The final assessment used a dedicated Docker network.

The number of PASS results also differed between the baseline and final scans.

Furthermore, the baseline reports included an outdated scanner alert that concerned OWASP ZAP itself rather than the generated applications.

These differences limit the direct comparability of runtime security results.

The disappearance of all reported alerts cannot be attributed exclusively to application hardening.

Direct HTTP verification provides additional evidence that the configured security headers were successfully introduced.

## 12. Application Security Architecture

The generated applications remain experimental REST API prototypes.

The hardening interventions do not introduce a complete production security architecture.

The following mechanisms remain outside the scope of the experiment:

- Authentication.
- Role-based authorization.
- HTTPS and TLS termination.
- Production database security.
- Centralized secret management.
- API rate limiting.
- Security event monitoring.
- Comprehensive audit logging.

The applications use an in-memory H2 database and are not intended to process real patient or student information.

## 13. Container Security Limitations

Non-root execution reduces risks associated with privileged application processes.

However, additional container security controls were not implemented or systematically evaluated.

These include:

- Read-only root filesystems.
- Linux capability restrictions.
- Explicit seccomp profiles.
- Container security policy enforcement.
- Image signing and provenance verification.
- Immutable base image references.

The Docker base image is referenced using a version tag rather than an immutable digest in the generator template.

The hardened Dockerfile also retains the LOW severity DS026 finding associated with the missing HEALTHCHECK instruction.

This issue is assigned to the subsequent deployment reliability increment.

## 14. Infrastructure Security Limitations

The experiments were conducted on a shared development virtual machine.

Jenkins and Docker operate within the same infrastructure environment.

The experiment does not establish production-grade isolation between trusted and untrusted pipeline workloads.

In particular, access to the Docker daemon represents a privileged infrastructure capability.

The security hardening of generated applications must therefore be distinguished from the security hardening of the CI/CD infrastructure itself.

## 15. Functional Verification Limitations

Both generated applications achieved 100% measured generation conformance and passed the existing automated application context test.

However, the conformance evaluator verifies a predefined set of structural properties rather than complete semantic correctness.

The existing automated tests do not provide comprehensive verification of:

- CRUD operations.
- Business rules.
- Entity relationships.
- Invalid input handling.
- Error responses.
- Application behavior under concurrent requests.

Successful compilation, conformance evaluation and HTTP availability do not establish complete functional correctness.

## 16. Performance Measurement Limitations

Docker image size was measured using the values reported by Docker.

These measurements are rounded and may include shared image layers.

Consequently, the reported image size reduction does not directly represent an equivalent reduction in physical disk consumption.

CPU and memory measurements were collected as runtime snapshots.

The experiment did not include controlled workload generation, repeated performance measurements or statistical analysis.

No causal conclusions concerning application performance can therefore be derived from these resource observations.

## 17. Limited Experimental Repetition

The experiment includes multiple development and verification runs, but it does not follow a statistically controlled repeated-measurement design.

The results demonstrate technical feasibility and observed security improvements under the selected conditions.

They do not establish statistical significance or expected performance across independent environments.

Future experiments should include repeated executions under documented and comparable conditions.

## 18. Separation from Automated DevSecOps Results

The manual hardening experiment and the automated DevSecOps v3 experiment are treated separately.

The controlled manual Docker image comparison uses identical vulnerability database snapshots.

The automated pipeline uses dynamically updated vulnerability databases.

Therefore, differences between manual and automated vulnerability counts cannot be attributed directly to additional source code improvements.

The manual experiment provides evidence of the combined hardening effect, while the automated experiment evaluates the integration of security assessments into the CG/CI/CD pipeline.

## 19. Threats to Validity

| Validity category | Identified limitation |
|---|---|
| Internal validity | Multiple hardening interventions evaluated together |
| External validity | Only two small application domains |
| Construct validity | Scanner findings used as indicators of security quality |
| Conclusion validity | Limited experimental repetition and no statistical analysis |
| Reproducibility | Dynamic external scanner rules and mutable image tags |

These limitations must be considered when interpreting the research conclusions.

## 20. Future Improvements

Future development should address the following areas:

1. Extend experiments to additional application domains.
2. Introduce comprehensive functional API tests.
3. Improve scanner rule and image reproducibility.
4. Implement universal application health checks.
5. Introduce deployment verification and rollback mechanisms.
6. Automate the collection of experimental metrics.
7. Perform repeated comparative experiments.
8. Improve infrastructure security and workload isolation.
9. Evaluate authentication and authorization mechanisms where required.

These improvements should be introduced incrementally according to the CG/CI/CD development roadmap.

## 21. Conclusion

The security hardening experiment demonstrates that centralized improvements to generator dependencies and templates can reduce reported security findings across multiple generated applications.

The observed reduction of 76.88% in Docker image vulnerability occurrences and the elimination of reported HIGH and CRITICAL findings represent measurable improvements under the selected experimental conditions.

Nevertheless, the experiment does not establish complete application security, production readiness or universal effectiveness.

The results should be interpreted as evidence supporting the feasibility and measurable benefits of security-oriented code generation within the proposed CG/CI/CD architecture.

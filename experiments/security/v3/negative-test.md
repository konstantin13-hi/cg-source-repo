# DevSecOps Pipeline v3 — Negative Security Gate Experiment

## 1. Objective

The objective of this experiment is to verify whether the automated security quality gates can detect an intentionally introduced insecure configuration and prevent the generated application from progressing through the CG/CI/CD pipeline.

Previous positive experiments demonstrated that applications satisfying the configured security policies could be successfully generated, built and deployed.

The negative experiment evaluates the rejection behavior of the implemented security mechanisms.

## 2. Research Hypothesis

An intentionally introduced insecure container configuration should be detected by at least one automated security assessment mechanism.

The detected security violation should cause Jenkins to terminate the pipeline with FAILURE and prevent subsequent integration stages from executing.

The initial expectation was that the violation would be detected during Trivy configuration analysis.

## 3. Experimental Configuration

| Parameter | Value |
|---|---|
| Experiment ID | SEC-NEG-001 |
| Experiment date | 2026-12-03 |
| Application | Clinic |
| Control revision | `0cb91f3` |
| Experimental revision | `a68d115a0b60497388b8dd54359ce8617c6940af` |
| Experimental branch | `experiment/security-gate-negative` |
| Jenkins job | `cg-cicd-security-negative` |
| Pipeline definition | `Jenkinsfile.negative` |
| Jenkins build | #1 |
| Execution trigger | Manual |

The experiment was conducted using the existing CG/CI/CD virtual machine and the same security scanner versions as the positive DevSecOps v3 experiments.

## 4. Controlled Security Regression

The Dockerfile template was intentionally modified.

File:

`generator/templates/Dockerfile.j2`

### 4.1 Control Configuration

The hardened generator uses a dedicated non-root application user.

```dockerfile
USER 10001:10001
```

### 4.2 Experimental Configuration

The non-root execution instruction was replaced with:

```dockerfile
USER root
```

This modification introduces an insecure container execution configuration.

No changes were introduced into the original Clinic domain model, use case specifications, application dependencies or security scanning scripts.

## 5. Experimental Isolation

A dedicated Git branch and Jenkins job were created to isolate the negative experiment from the main development pipeline.

The experimental pipeline was derived from `Jenkinsfile.v3`.

The following isolation measures were introduced:

- Application selection restricted to Clinic.
- Separate application identifier.
- Separate Docker image naming.
- Separate Jenkins workspace.
- Removal of the Ansible deployment stage.
- Removal of the OWASP ZAP runtime assessment stage.

The planned experimental image identifier was:

`cg-clinic-negative:1`

Deployment was intentionally disabled to ensure that the insecure application would not be executed even if the security assessments unexpectedly passed.

The experimental branch was not merged into `develop/v2`.

## 6. Experimental Variables

| Variable category | Description |
|---|---|
| Independent variable | Container runtime user |
| Control value | Non-root user with UID 10001 |
| Experimental value | Root user |
| Dependent variable | Security gate and pipeline execution results |
| Preserved conditions | Domain model, use cases, dependencies, generator logic and security scripts |

The experimental pipeline configuration differs from the control pipeline because of the isolation measures.

The experiment therefore evaluates the security rejection mechanism rather than a strictly identical end-to-end deployment process.

## 7. Expected Results

The initial expectation was that Trivy would identify the insecure Dockerfile configuration through the DS002 rule.

The expected outcome included:

- Successful model validation.
- Successful application generation.
- Successful generation conformance evaluation.
- Detection of root container execution.
- Non-zero security gate exit code.
- Jenkins FAILURE status.
- Preservation of available security reports.

An earlier rejection by another security gate was also considered a successful outcome for the general security enforcement objective.

## 8. Actual Pipeline Execution

The negative pipeline execution produced the following results.

| Pipeline stage | Actual result |
|---|---|
| Checkout | SUCCESS |
| Gitleaks | SUCCESS |
| Configure application | SUCCESS |
| Setup Python environment | SUCCESS |
| Validate design artifacts | SUCCESS |
| Generate application | SUCCESS |
| Verify generated application | SUCCESS |
| Evaluate generation conformance | SUCCESS |
| Semgrep | FAILURE |
| Build and test | SKIPPED |
| Build Docker image | SKIPPED |
| Trivy | SKIPPED |
| Ansible deployment | Intentionally disabled |
| OWASP ZAP | Intentionally disabled |
| Artifact archiving | SUCCESS |
| Final Jenkins status | FAILURE |

The insecure configuration was detected during static security analysis, before application compilation and Docker image creation.

## 9. Generation Conformance Results

The intentional security regression did not affect the measured structural conformance of the generated application.

| Metric | Result |
|---|---:|
| Generated project files | 20 |
| Total conformance checks | 49 |
| Passed checks | 49 |
| Failed checks | 0 |
| Generation conformance | 100% |
| Conformance status | SUCCESS |

The generation conformance evaluator does not assess the runtime user configuration of the generated Dockerfile.

Consequently, the generated application satisfied all implemented conformance checks despite containing an insecure container configuration.

## 10. Gitleaks Results

The Gitleaks assessment completed successfully.

| Metric | Result |
|---|---:|
| Commits scanned | 34 |
| Data scanned | Approximately 219210 bytes |
| Scanner execution time | 103 ms |
| Detected secrets | 0 |
| Security gate | PASS |

The intentionally introduced security regression did not contain committed credentials or other secrets.

## 11. Semgrep Results

Semgrep detected one blocking finding in the generated application.

### 11.1 Source Repository Assessment

| Metric | Result |
|---|---:|
| Rules loaded | 225 |
| Rules executed | 79 |
| Files scanned | 47 |
| Findings | 0 |
| Blocking findings | 0 |
| Exit code | 0 |

### 11.2 Generated Application Assessment

| Metric | Result |
|---|---:|
| Rules loaded | 225 |
| Rules executed | 56 |
| Files scanned | 20 |
| Findings | 1 |
| Blocking findings | 1 |
| Exit code | 1 |

The source repository assessment did not report the intentional regression in the generator template.

The generated application assessment detected the insecure instruction in the rendered Dockerfile.

This observation demonstrates the importance of assessing both generator source code and generated application artifacts.

## 12. Detected Security Violation

The exact security finding was extracted from the archived Semgrep JSON report.

| Parameter | Value |
|---|---|
| Defect ID | SEC-NEG-001 |
| Scanner | Semgrep 1.120.0 |
| Rule identifier | `dockerfile.security.last-user-is-root.last-user-is-root` |
| File | `/src/Dockerfile` |
| Line | 11 |
| Severity | ERROR |
| Detected instruction | `USER root` |
| Blocking status | Blocking |

The rule identifies the use of root as the final configured container user.

Running application processes as root increases the potential impact of container compromise.

The detected finding directly corresponds to the intentionally introduced security regression.

## 13. Security Gate Enforcement

The Semgrep script returned a non-zero exit code after detecting the blocking finding.

Relevant console output:

```text
Source scan exit code: 0
Generated scan exit code: 1
Semgrep security gate failed.
```

Jenkins subsequently skipped the remaining integration and image assessment stages.

```text
Stage "Build and test" skipped due to earlier failure(s)
Stage "Build Docker image" skipped due to earlier failure(s)
Stage "Trivy - Security quality gate" skipped due to earlier failure(s)
```

The final pipeline result was:

```text
ERROR: script returned exit code 1
Finished: FAILURE
```

The pipeline failure was caused by the detected security violation rather than a compilation error, scanner infrastructure failure or invalid domain model.

## 14. Execution Time

The observed execution interval was derived from Jenkins console timestamps.

| Metric | Value |
|---|---|
| First recorded stage timestamp | 22:17:56 |
| Security gate failure | 22:18:21 |
| Final recorded post-build timestamp | 22:18:22 |
| Observed console interval | Approximately 26 seconds |
| Jenkins-reported execution duration | 29 seconds |

The insecure configuration was rejected approximately 25 seconds after the first recorded stage timestamp.

The rejection occurred before Maven compilation and Docker image creation.

This demonstrates early termination of the tested pipeline execution.

However, the experiment does not quantify the exact computational resources saved through early rejection.

## 15. Positive and Negative Scenario Comparison

The positive Clinic v3 execution is compared with the controlled negative execution.

| Metric | Positive Clinic v3 | Negative experiment |
|---|---|---|
| Jenkins job | cg-cicd-v3 | cg-cicd-security-negative |
| Build | #2 | #1 |
| Runtime user instruction | USER 10001:10001 | USER root |
| Model validation | PASS | PASS |
| Generation conformance | 100% | 100% |
| Gitleaks findings | 0 | 0 |
| Semgrep source findings | 0 | 0 |
| Semgrep generated findings | 0 | 1 |
| Semgrep gate | PASS | FAIL |
| Maven build | SUCCESS | SKIPPED |
| Docker image build | SUCCESS | SKIPPED |
| Trivy gate | PASS | SKIPPED |
| Deployment | SUCCESS | Disabled |
| Jenkins result | SUCCESS | FAILURE |

Both generated applications achieved identical measured generation conformance.

The difference in security assessment results demonstrates that structural conformance and security compliance represent distinct evaluation dimensions.

## 16. Shift Left Security

The observed result supports the Shift Left Security principle.

Although the initial expectation was that Trivy would detect the insecure configuration after Docker image creation, Semgrep detected the violation directly in the generated Dockerfile.

The pipeline therefore terminated before the following operations:

- Java compilation.
- Automated application test execution.
- Application packaging.
- Docker image creation.
- Trivy image assessment.

This demonstrates the practical benefit of placing static security analysis immediately after application generation.

The result also illustrates the complementary nature of security assessment tools operating at different pipeline stages.

## 17. Experimental Evidence

The negative experiment produced the following security reports before pipeline termination:

- `security-reports/gitleaks.json`
- `security-reports/semgrep-source.json`
- `security-reports/semgrep-generated.json`

The generated application and generation conformance report were also archived.

No JUnit test results were produced because the Maven build and test stage was skipped.

No Trivy or OWASP ZAP reports were expected from this execution.

Jenkins post-build actions preserved available artifacts despite the security gate failure.

The console log and Semgrep JSON finding provide evidence supporting the experimental conclusions.

## 18. Acceptance Criteria Evaluation

| Acceptance criterion | Result |
|---|---|
| Controlled insecure configuration introduced | PASS |
| Original domain model remains valid | PASS |
| Application generation completes | PASS |
| Generation conformance remains at 100% | PASS |
| Intentional security violation detected | PASS |
| Blocking security finding produced | PASS |
| Security script returns non-zero exit code | PASS |
| Jenkins terminates with FAILURE | PASS |
| Subsequent integration stages skipped | PASS |
| Insecure application not deployed | PASS |
| Available security reports archived | PASS |
| Trivy negative blocking behavior verified | NOT TESTED |

The general negative security experiment satisfied its acceptance criteria.

The initial scanner-specific expectation was not verified because Semgrep rejected the configuration before Trivy could execute.

Overall experimental result: PASS.

## 19. Experimental Limitations

The experiment evaluates one intentionally introduced security regression.

It does not establish that the pipeline detects every possible insecure generated configuration.

The following limitations apply:

- Only the Clinic application was used.
- Only one controlled security regression was introduced.
- Only the negative blocking behavior of Semgrep was directly verified.
- Trivy did not execute because of the earlier Semgrep failure.
- Negative Gitleaks and OWASP ZAP scenarios were not evaluated.
- Deployment was removed from the experimental pipeline.
- The experiment does not independently verify deployment skipping in the unchanged Jenkinsfile.v3.
- External Semgrep rule collections were not fully frozen.
- The experiment was not repeated under controlled statistical conditions.

These limitations do not invalidate the observed Semgrep blocking behavior but restrict the scope of the conclusions.

## 20. Conclusions

The negative security experiment confirms that an intentionally introduced insecure configuration can be detected and rejected automatically within the CG/CI/CD architecture.

The tested application achieved 100% generation conformance but failed static security analysis because of root container execution.

Semgrep returned exit code 1, causing Jenkins to terminate the pipeline before compilation and Docker image creation.

The experiment supports the following conclusions:

1. Generation conformance alone is insufficient to establish security compliance.
2. Security quality gates provide an additional automated evaluation mechanism.
3. Static security analysis can identify insecure generated configuration before application compilation.
4. Jenkins can prevent subsequent integration stages from executing after a blocking security finding.
5. Experimental reports can be preserved automatically even when the pipeline fails.

The results support the integration of security-oriented verification into the Continuous Generation process.

The experiment confirms the implemented Semgrep rejection mechanism under the selected conditions. It does not establish complete security coverage or independently verify the negative blocking behavior of every integrated security tool.

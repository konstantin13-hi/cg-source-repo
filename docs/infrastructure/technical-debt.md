# CG/CI/CD — Technical Debt and Risk Register

**Audit date:** 2026-12-01  
**Baseline:** baseline-v1  
**Initial status:** Open

## 1. Purpose

This document identifies technical limitations, architectural weaknesses and operational risks of the existing CG/CI/CD prototype.

The identified issues provide a basis for incremental development and prioritization.

## 2. Technical Debt Register

| ID | Area | Current limitation | Priority |
|---|---|---|---|
| TD-01 | Access Control | Full Jenkins control for authenticated users | High |
| TD-02 | Privilege Management | Jenkins has root-equivalent access through Docker | High |
| TD-03 | Container Security | Application container uses the default root user | High |
| TD-04 | Network Security | Jenkins operates without TLS | High |
| TD-05 | Automation | GitHub webhook requests are blocked by the university firewall | Medium |
| TD-06 | Generator | Limited model validation and type verification | High |
| TD-07 | Generator | Obsolete generated source files may remain after model changes | High |
| TD-08 | Pipeline | Application-specific deployment configuration | High |
| TD-09 | Testing | Limited automated application test coverage | High |
| TD-10 | Evaluation | No independent model conformance evaluation | High |
| TD-11 | Security Testing | No dedicated automated security verification | High |
| TD-12 | Health Monitoring | Health check depends on a domain-specific API endpoint | Medium |
| TD-13 | Resource Management | No explicit memory or NanoCPU limits | Medium |
| TD-14 | Image Optimization | Docker image uses a full JDK base image | Medium |
| TD-15 | Retention | No confirmed automated image retention policy | Medium |
| TD-16 | Release Engineering | No automated deployment rollback | Medium |
| TD-17 | Observability | No dedicated CG/CI/CD monitoring stack | Medium |
| TD-18 | Research Metrics | No structured experimental metrics collection | High |
| TD-19 | Artifact Management | Generated source repository is required by the current pipeline | Medium |
| TD-20 | Reproducibility | Virtual machine provisioning is performed manually | Low |
| TD-21 | Concurrency | Deployment operations use shared container names and ports | Medium |

## 3. Proposed Remediation

| ID | Proposed solution |
|---|---|
| TD-01 | Configure least-privilege Jenkins authorization |
| TD-02 | Restrict privileged deployment execution and isolate untrusted builds |
| TD-03 | Configure a non-root container user |
| TD-04 | Introduce approved HTTPS access |
| TD-05 | Evaluate SCM polling or approved HTTPS webhook integration |
| TD-06 | Introduce formal model schema and semantic validation |
| TD-07 | Generate applications into clean output directories |
| TD-08 | Introduce application-specific configuration and reusable pipeline logic |
| TD-09 | Extend generator, integration and functional API tests |
| TD-10 | Implement independent model conformance verification |
| TD-11 | Integrate automated security testing tools |
| TD-12 | Introduce a standardized health endpoint and reusable health verification |
| TD-13 | Configure application-specific resource limits |
| TD-14 | Evaluate smaller JRE-based container images |
| TD-15 | Retain the three most recent verified stable versions per application |
| TD-16 | Implement controlled rollback to a previously verified image |
| TD-17 | Evaluate Prometheus and Grafana integration |
| TD-18 | Implement structured metrics collection and experimental reporting |
| TD-19 | Evaluate generated artifact archiving instead of mandatory Git publication |
| TD-20 | Consider optional Ansible-based provisioning |
| TD-21 | Prevent conflicting deployments and isolate application resources |

## 4. Remediation by Development Increment

| Increment | Related issues |
|---|---|
| Infrastructure security | TD-01, TD-02, TD-04 |
| Generator engineering | TD-06, TD-07 |
| Universal pipeline | TD-05, TD-08, TD-19, TD-21 |
| Automated evaluation | TD-09, TD-10 |
| DevSecOps | TD-03, TD-11 |
| Release engineering | TD-12, TD-13, TD-14, TD-15, TD-16 |
| Observability and research | TD-17, TD-18 |
| Optional infrastructure automation | TD-20 |

Infrastructure access risks should be addressed before granting additional users access to privileged Jenkins jobs.

Research metrics collection should begin during the baseline experiment and continue throughout development.

## 5. External Constraints

The university firewall restricts incoming network communication.

Opening additional external access requires institutional approval and appropriate HTTPS configuration.

The firewall restriction is an external infrastructure constraint rather than a defect in the CG/CI/CD implementation.

## 6. Prioritization Criteria

High-priority issues directly affect security, generator correctness, application quality or the scientific objectives of the project.

Medium-priority issues primarily affect operational reliability, maintainability and deployment efficiency.

Low-priority issues represent optional improvements that are not essential to the current proof of concept.

## 7. Definition of Done

A technical debt item can be considered resolved when:

- The proposed improvement has been implemented.
- Relevant automated tests or verification procedures have passed.
- The implementation has been reviewed.
- Documentation has been updated.
- Supporting evidence has been recorded.

## 8. Scope and Limitations

This register is based on the infrastructure audit, existing generator implementation and recorded pipeline behaviour.

It is not a comprehensive vulnerability assessment.

Priorities and proposed solutions may change based on experimental results, implementation requirements and available resources.

The primary research objective remains automated software generation from design artifacts within the CG/CI/CD process. Infrastructure improvements should support this objective.


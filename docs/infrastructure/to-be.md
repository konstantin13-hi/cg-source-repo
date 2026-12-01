# CG/CI/CD Infrastructure — To-Be

## 1. Objective

The objective is to develop the existing CG/CI/CD proof of concept into a reusable, secure and measurable framework for automated software generation, integration and deployment.

The framework should support multiple application domains without requiring a separate code generator for each application.

## 2. Target Architecture

The proposed CG/CI/CD workflow:

```text
Design Artifacts
       |
       v
Model Validation
       |
       v
Code Generation
       |
       v
Build and Automated Testing
       |
       v
Model Conformance Evaluation
       |
       v
Security Verification
       |
       v
Docker Image Creation
       |
       v
Container Security Verification
       |
       v
Deployment
       |
       v
Health Verification
       |
       v
Running Application
```

Metrics and evaluation results should be collected throughout the pipeline.

## 3. Multi-Application Support

The framework should support at least three application models:

| Application | Domain | Purpose |
|---|---|---|
| University | Education | Baseline and regression testing |
| Clinic | Healthcare | Experimental application |
| Warehouse | Logistics | Experimental application |

All applications should use the same generator and pipeline architecture.

Application-specific configuration should be separated from pipeline implementation.

## 4. Proposed Repository Structure

```text
cg-source-repo/
├── artifacts/
│   ├── university/
│   ├── clinic/
│   └── warehouse/
├── generator/
│   └── templates/
├── schemas/
├── tests/
│   ├── generator/
│   ├── conformance/
│   ├── integration/
│   └── security/
├── scripts/
├── evaluation/
├── docs/
├── Jenkinsfile
├── requirements.txt
└── README.md
```

The structure may evolve during implementation.

Generated application source code should be treated as a derived build artifact. The necessity of maintaining a separate generated application repository will be evaluated.

## 5. Generator Engineering

Planned improvements:

- Formal definition of the supported design artifact schema.
- Extended model validation.
- Explicit handling of supported data types and relationships.
- Validation of use cases and generated operations.
- Deterministic code generation.
- Prevention of obsolete generated files.
- Automated generator testing.
- Clear error reporting for unsupported model elements.

## 6. Universal Jenkins Pipeline

The pipeline should support:

- Application selection through configuration or parameters.
- Independent generation and deployment of multiple applications.
- Clean and reproducible build environments.
- Automated test result publication.
- Generated artifact archiving.
- Build traceability.
- Controlled concurrent execution.
- Configurable deployment parameters.

The stable baseline pipeline should remain available for experimental comparison.

## 7. Automated Evaluation

The generated application should be evaluated against its input design artifacts.

Evaluation should include:

- Generated entities and attributes.
- Entity relationships.
- REST API endpoints.
- Required and prohibited operations.
- Input validation.
- Compilation and application startup.
- Functional API behaviour.

Evaluation mechanisms should be sufficiently independent of the generator to detect generation errors.

## 8. DevSecOps

Proposed security verification tools:

| Tool | Purpose |
|---|---|
| Gitleaks | Secret detection |
| Semgrep | Static application security testing |
| Trivy | Dependency and container vulnerability scanning |
| OWASP ZAP | Dynamic application security testing |

Security verification should be integrated into appropriate pipeline stages.

The final selection of tools and security acceptance criteria will be determined during implementation.

Additional infrastructure security improvements should include:

- Least-privilege access control.
- Jenkins Matrix Authorization.
- Controlled access to credentials.
- Non-root application containers.
- Separation of trusted deployment tasks from untrusted development builds.

## 9. Release and Deployment Engineering

Planned improvements:

- Application-specific Docker images and containers.
- Configurable application ports.
- Universal application health checks.
- Container resource limits.
- Image and build artifact traceability.
- Retention of the three most recent stable application versions.
- Controlled cleanup of obsolete artifacts.
- Automated rollback following deployment verification failure.

Spring Boot Actuator is proposed as the standard application health endpoint.

## 10. Observability

The proposed monitoring stack includes:

- Prometheus.
- Grafana.
- Node Exporter.
- cAdvisor.
- Spring Boot Actuator and Micrometer.

Monitoring should support infrastructure, container, application and pipeline evaluation.

The monitoring stack is supplementary to the core research objectives and should be introduced according to project requirements and available resources.

## 11. Research Metrics

The following metrics should be considered:

| Category | Metrics |
|---|---|
| Model complexity | Entities, attributes, relationships, use cases |
| Generation | Generation duration, generated classes, lines of code |
| Integration | Build duration, test duration, test results |
| Conformance | Passed and failed model 

12. Incremental Development Plan

Increment

Scope

0 Infrastructure audit and baseline preservation

1 Baseline experiment

2 Generator engineering

3 Universal multi-application pipeline

4 Automated model conformance evaluation

5 DevSecOps integration

6 Release and deployment engineering

7 Observability and metrics

8 Experimental evaluation and scientific conclusions

Testing and documentation should accompany each implementation increment.

13. Infrastructure Constraints

The target solution should initially operate on the existing virtual machine.

The university firewall restricts incoming external communication. GitHub webhook integration remains dependent on approved network access and HTTPS configuration.

Infrastructure provisioning with Ansible may be considered as an optional improvement.

Kubernetes and additional virtual machines are not required for the initial implementation.

14. Expected Outcome

The expected outcome is a reusable CG/CI/CD framework capable of generating, validating, testing, securing and deploying applications from design artifacts.

The effectiveness of the framework should be evaluated experimentally using multiple application domains and measurable criteria.

All architectural elements described in this document represent proposed improvements rather than implemented functionality.
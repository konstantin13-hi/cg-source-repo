# CG/CI/CD Infrastructure — As-Is

**Audit date:** 2026-12-01  
**Baseline tag:** baseline-v1  
**Baseline commit:** b4e5dc4

## 1. Overview

The current infrastructure provides a working proof of concept of Continuous Generation, Integration and Deployment (CG/CI/CD).

The entire pipeline is executed on a single virtual machine using Jenkins, Python, Maven and Docker.

## 2. Hardware and Operating System

| Component | Configuration |
|---|---|
| Virtualization | KVM/QEMU |
| Architecture | x86_64 |
| Operating system | Ubuntu 24.04.5 LTS |
| Kernel | 6.8.0-147-generic |
| CPU | 8 vCPU |
| RAM | 15 GiB |
| Swap | 4 GiB |
| Root filesystem | 93 GiB |
| Available disk space | 79 GiB at audit time |

## 3. Software Stack

| Component | Version |
|---|---|
| Git | 2.43.0 |
| Python | 3.12.3 |
| pip | 24.0 |
| Java | OpenJDK 21.0.13.1 |
| Java application target | 17 |
| Maven | 3.8.7 |
| Docker | 29.1.3 |
| Jenkins | 2.580.1 |
| Spring Boot | 3.3.4 |
| PyYAML | 6.0.2 |
| Jinja2 | 3.1.4 |

Java 17 is also installed on the virtual machine. Docker Compose and Ansible are not currently available.

## 4. Repository Architecture

The project uses two GitHub repositories:

- `cg-source-repo` — design artifacts, generator, templates and Jenkins pipeline.
- `generated-app-repo` — generated application source code.

The stable baseline is preserved using the `baseline-v1` Git tag. Further development takes place on the `develop/v2` branch.

## 5. Pipeline Architecture

The current pipeline consists of the following stages:

1. Setup Python environment.
2. Validate design artifacts.
3. Clone generated application repository.
4. Generate application code.
5. Verify generated application.
6. Build and test generated application.
7. Package generated application.
8. Publish generated application.
9. Build Docker image.
10. Deploy application.
11. Perform health check.

The generator transforms YAML design artifacts into a Spring Boot application using Python and Jinja2 templates.

## 6. Jenkins Configuration

| Parameter | Value |
|---|---|
| Execution user | jenkins |
| JENKINS_HOME | /var/lib/jenkins |
| Executors | 2 |
| HTTP port | 8081 |
| Job | cg-cicd-pipeline |
| Pipeline definition | Pipeline script from SCM |
| Source branch | main |
| Script path | Jenkinsfile |
| Lightweight checkout | Enabled |
| Authentication | Jenkins internal user database |
| Authorization | Full control for authenticated users |
| Last successful build | 10 |
| Last failed build | 9 |

Jenkins communicates with GitHub using SSH.

The pipeline is currently triggered manually because incoming GitHub webhook requests are blocked by the university firewall.

## 7. Docker Environment

| Parameter | Value |
|---|---|
| Running container | generated-app |
| Current image | generated-app:10 |
| Base image | eclipse-temurin:17-jdk |
| Reported application image size | 776 MB |
| Application port | 8080 |
| Restart policy | unless-stopped |
| Network | Default bridge |
| Memory limit | Not configured |
| NanoCPU limit | Not configured |
| Container user | Default root user |
| Mounted storage | None |
| Docker healthcheck | Not configured |

At audit time, the running application consumed approximately 327 MiB of RAM.

The application uses an in-memory H2 database. Persistent application storage is not configured.

Application availability is verified by Jenkins using an HTTP request to `/api/students`.

## 8. Infrastructure Services

The following services are active:

- Jenkins
- Docker
- containerd
- OpenSSH

Jenkins, Docker and containerd are enabled at system startup. SSH uses socket activation.

## 9. Network and Security

| Service | Port |
|---|---|
| SSH | 22 |
| Generated application | 8080 |
| Jenkins | 8081 |

Incoming external communication is restricted by the university network firewall.

Jenkins currently uses HTTP without TLS. External webhook integration requires additional network configuration and HTTPS.

The Jenkins service account belongs to the Docker group, which provides root-equivalent access to the host through the Docker daemon.

## 10. Current Limitations

- End-to-end pipeline execution has been demonstrated for the University application.
- Application deployment and health checks contain application-specific configuration.
- Automated rollback is not implemented.
- Dedicated security testing stages are not implemented.
- Automated model conformance evaluation is not implemented.
- A Docker image retention policy has not been confirmed.
- Dedicated CG/CI/CD monitoring and research metrics are not implemented.
- Infrastructure provisioning is performed manually.

## 11. Baseline Status

The current CG/CI/CD pipeline has successfully completed code generation, compilation, testing, packaging, Docker image creation, deployment and application availability verification.

Build #10 represents the last successful execution recorded during the infrastructure audit.

This infrastructure configuration serves as the starting point for further development and experimental evaluation.

The infrastructure audit was based on configuration inspection, command output and existing build history. It does not constitute a comprehensive security audit, performance benchmark or reproducibility experiment.
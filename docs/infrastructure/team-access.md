# Team Access and Authorization

## 1. Purpose

This document describes the access control model introduced
to support collaborative development of the CG/CI/CD project.

The objective is to enable team collaboration while protecting
the existing infrastructure, experimental results and
administrative configuration.

## 2. Team roles

| Role | Responsibilities |
|---|---|
| Infrastructure administrator | Infrastructure, Jenkins administration, integration and deployment |
| Project developer | Generator development, models, tests, metrics and documentation |

The infrastructure administrator retains responsibility for
reviewing changes before executing them in the trusted
CI/CD environment.

## 3. Linux access

Individual Linux accounts were created for both additional
team members.

Each developer has:

- An individual username and password.
- A separate home directory.
- Restricted home directory permissions.
- Access to standard development tools.
- No administrative privileges.
- No membership in the Docker group.

Access to the following resources was restricted:

- Administrator home directory.
- Administrative project working directories.
- Jenkins home directory.
- Deployment retention state.
- Infrastructure backups.
- Docker daemon socket.

Filesystem permission checks confirmed that both developer
accounts could access their own home directories but could
not access the protected resources tested.

## 4. SSH and VPN

Remote access is provided through the university VPN
and the existing SSH service.

The existing password authentication mechanism was retained.

Individual temporary passwords were configured with mandatory
password changes at the first login.

No shared administrative account is required.

Successful SSH connections were reported for both developers.

No global SSH configuration changes were required.

## 5. Jenkins authorization

Jenkins was configured using Matrix-based Security.

The administrator retains administrative permissions.

Developer permissions are restricted to:

- Overall Read.
- Job Read.
- View Read.

Developers are not granted:

- Administrative permissions.
- Job configuration permissions.
- Build execution permissions.
- Pipeline replay permissions.
- Workspace access permissions.
- Credential management permissions.

Anonymous access is not granted.

Both developers reported successful access to Jenkins.

The configuration supports inspection of pipeline execution,
build history and available experimental results without
granting direct control over trusted pipeline execution.

## 6. GitHub collaboration

Individual GitHub accounts are used for collaboration.

Repository invitations were issued to both developers.

A repository ruleset was configured to protect the main
development and experimental pipeline branches.

Protected branches:

- main
- develop/v2
- experiment/security-gate-negative

The ruleset includes:

- Restricted branch updates.
- Restricted branch deletion.
- Pull request requirements.
- At least one approving review.
- Dismissal of stale approvals.
- Approval of the most recent reviewable changes.
- Conversation resolution requirements.
- Force push protection.

The repository administrator has a pull-request-only bypass.

This bypass must be used responsibly because it can permit
administrative exceptions to review requirements.

## 7. Development workflow

The intended development workflow is:

1. Create a feature branch from develop/v2.
2. Implement the assigned functionality.
3. Execute local validation and tests.
4. Commit and push the feature branch.
5. Open a pull request.
6. Review implementation and experimental evidence.
7. Resolve identified problems.
8. Merge approved changes.
9. Execute trusted Jenkins experiments.

Unreviewed developer branches must not be executed directly
by privileged Jenkins agents.

## 8. Verification results

| Verification | Result |
|---|---|
| Individual Linux accounts | PASS |
| Restricted administrative access | PASS |
| Docker socket access denied | PASS |
| Protected directory access denied | PASS |
| SSH configuration | PASS |
| Developer SSH login | Reported successful |
| Jenkins authorization configuration | PASS |
| Developer Jenkins login | Reported successful |
| GitHub branch protection configuration | PASS |
| Jenkins and Docker availability | PASS |
| Existing containers preserved | PASS |

Ten existing application containers remained running
during the final infrastructure verification.

## 9. Security limitations

- Jenkins currently uses HTTP rather than HTTPS.
- VPN connectivity does not replace application-level TLS.
- SSH tunneling is preferred for remote Jenkins access
  until HTTPS is available.
- Password authentication is less resistant to credential
  attacks than properly managed SSH keys.
- Shared Linux accounts are avoided, but the shared host
  does not provide complete workload isolation.
- Localhost services may remain accessible to local users.
- Jenkins build execution remains privileged through
  Docker group membership.
- Branch protection enforcement was not independently
  tested through unauthorized update attempts.
- Final acceptance of all GitHub invitations was not
  independently verified.
- A complete authorization and confidentiality audit
  was not performed.
- University authorization requirements must be respected.

## 10. Conclusion

The infrastructure supports individual developer access
and controlled collaboration.

Administrative operations and trusted CI/CD execution remain
under administrator control.

The implemented access model follows the principle of
least privilege within the limitations of a shared
development virtual machine.

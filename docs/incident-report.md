# FormFlow — Incident Report

## 1. Incident overview

| Field | Details |
|---|---|
| Incident ID | FF-INC-001 |
| Date | 2 December 2026 |
| Project | FormFlow |
| Environment | Production CI/CD |
| Affected services | GitHub Actions and Azure Identity |
| Incident | Azure federated authentication failure |
| Status | Resolved |

## 2. Incident description and symptoms

During the automated deployment of FormFlow, the GitHub Actions pipeline successfully built the application images, completed integration testing and published the images to Docker Hub.

However, the pipeline failed at the Azure authentication stage, preventing automated deployment to the production virtual machine.

The following error was recorded:

```text
AADSTS700213: No matching federated identity record
found for presented assertion subject.
```

### Business impact

- Automated delivery of new application releases was temporarily blocked.
- The deployment pipeline could not proceed to production.
- Previously deployed application containers were not modified by the failed execution.
- Additional troubleshooting was required before automated releases could resume.

## 3. Investigation

The investigation followed the pipeline execution sequence.

| Component investigated | Observation | Conclusion |
|---|---|---|
| Application build | Both images built successfully | Build failure ruled out |
| Integration testing | Application and database tests passed | Application failure ruled out |
| Docker Hub | Authentication and image publication succeeded | Registry failure ruled out |
| Azure authentication | AADSTS700213 returned | Authentication configuration identified as affected component |
| OIDC issuer | Matched GitHub's token issuer | Issuer mismatch ruled out |
| OIDC audience | Matched Azure's configured audience | Audience mismatch ruled out |
| Federated subject | GitHub supplied additional immutable identifiers | Subject mismatch identified |

## 4. Root cause

The Azure managed identity's federated credential was configured using a subject containing the GitHub repository owner, repository name and branch.

However, the actual OIDC token presented by GitHub Actions contained additional account and repository identifiers.

The configured subject and presented subject did not match exactly.

Azure therefore rejected the authentication request.

The failure was caused by incorrect federated identity configuration rather than an application, Docker or database defect.

## 5. Resolution

The existing Azure federated credential was updated to match the actual subject presented by GitHub Actions.

The following Azure CLI command was used, with the subject value taken directly from the failed workflow logs:

```bash
az identity federated-credential update \
  --name github-main \
  --identity-name formflow-gh-deploy \
  --resource-group formflow-prod-vm_group \
  --issuer "https://token.actions.githubusercontent.com" \
  --subject "<EXACT_GITHUB_OIDC_SUBJECT>" \
  --audiences "api://AzureADTokenExchange"
```

The existing managed identity and scoped permissions were retained.

The workflow was executed again, and Azure authentication completed successfully.

Subsequent SSH configuration issues were resolved separately before the complete pipeline succeeded.

## 6. Verification and recovery evidence

The final successful pipeline confirmed:

- Automated application build.
- Successful integration testing.
- Publication of versioned Docker images.
- Successful Azure OIDC authentication.
- Temporary authorization of GitHub runner SSH access.
- Successful SSH connection.
- Automated production deployment.
- Public application health and version verification.
- Removal of temporary SSH access.

The complete successful workflow execution took approximately 1 minute and 57 seconds.

## 7. Rollback and data integrity verification

Following successful automated deployment, the previous known-good release was restored using:

```bash
bash scripts/rollback.sh
```

| Verification | Result |
|---|---|
| Release before rollback | 46781212339-1 |
| Restored release | 46781613500-1 |
| Frontend health | Passed |
| Backend health | Passed |
| Database health | Passed |
| Records before rollback | 2 |
| Records after rollback | 2 |
| Database record comparison | Identical |

Both releases originated from the same Git commit but contained different release identifiers and image digests. The verification therefore demonstrates artifact-level rollback.

The existing PostgreSQL container and persistent database records were preserved.

## 8. Design reflection

This incident demonstrated that successful application testing does not guarantee successful production deployment. Infrastructure authentication must also be correctly configured and verified.

The separation of build, test, publication and deployment stages made it possible to isolate the failing component without unnecessarily modifying the application.

OpenID Connect reduces reliance on long-lived Azure credentials. However, its configuration must accurately match the identity claims presented by the CI/CD platform.

Immutable image digests, version verification and persistent database storage also improve deployment traceability and recovery.

## 9. Preventive measures

- Verify federated identity claims against the actual GitHub Actions token details.
- Use scoped Azure permissions rather than subscription-wide administrative access.
- Retain strict SSH host verification.
- Store deployment credentials in GitHub Secrets.
- Preserve known-good release manifests.
- Maintain integration tests and deployment health checks.
- Document authentication and deployment prerequisites.
- Rotate exposed or compromised credentials.

## 10. Known limitations

FormFlow uses a single production virtual machine. Consequently, infrastructure failure can interrupt application availability.

Application rollback restores frontend and backend images but does not reverse incompatible database schema changes.

The demonstrated rollback used different build artifacts from the same source commit.

The current deployment is an HTTP-based capstone demonstration and should not process confidential or real customer information.

## 11. Conclusion

The authentication incident was successfully diagnosed and resolved. Automated deployment was restored, and subsequent rollback verification demonstrated that FormFlow could recover a known-good application release while preserving existing database records.
# FormFlow — Phase 0: Design Worksheet

## Project Overview

FormFlow is a lightweight three-tier form-management application designed to demonstrate containerization, automated software delivery, production version tracking and reliable rollback.

The system addresses the client's need for frequent software releases, identifiable production versions and rapid recovery from unsuccessful deployments while operating within a limited infrastructure budget.

## 2.1 Tier Boundaries

### Frontend Container — Presentation Layer

The frontend container will contain HTML, CSS, JavaScript and an Nginx web server.

Its responsibilities include:

- Displaying the application interface.
- Collecting user input.
- Sending HTTP requests to the backend API.
- Displaying application responses.
- Forwarding API requests to the backend through Nginx.

The frontend will be publicly accessible through HTTP port 80. It will not contain database credentials or communicate directly with the database.

### Backend Container — Application Logic Layer

The backend container will contain Python, Flask, Gunicorn and the necessary application dependencies.

Its responsibilities include:

- Receiving and processing API requests.
- Validating user input.
- Executing application logic.
- Communicating with PostgreSQL.
- Returning structured JSON responses.
- Providing health-check and version-information endpoints.
- Recording application errors and operational events.

The backend will communicate with the frontend and database through Docker networks. Its application port will not be directly published to the internet.

### Database Container — Data Layer

The database container will run PostgreSQL.

Its responsibilities include:

- Storing form submissions.
- Retrieving application data.
- Maintaining data integrity.
- Processing database queries.

A persistent Docker volume will be attached to the database to preserve information when containers are recreated.

The database will communicate with the backend through a dedicated Docker network. Its port will not be publicly exposed.

### Architectural Justification

The three application tiers will run in separate containers to provide separation of concerns, independent application updates, improved maintainability, fault isolation, controlled network access and persistent data storage.

Separating the frontend from the backend and database allows presentation-layer changes to be implemented without unnecessarily modifying application logic or stored information.

The system follows a three-tier containerized architecture rather than a distributed microservices architecture. This approach provides sufficient separation while avoiding unnecessary operational complexity.

### Deployment Architecture and Trade-offs

All three containers will run on a single Azure Linux virtual machine and will be managed using Docker Compose.

The single-VM design reduces infrastructure costs and satisfies the client's requirement to avoid maintaining a second full staging environment.

However, the virtual machine remains a single point of failure. Local testing, automated integration tests, health checks, versioned container images and a documented rollback procedure will be used to reduce deployment risks.

Only the web application will be publicly accessible on port 80. Administrative SSH access will be secured and restricted appropriately.

The demonstration will use fictional test data rather than confidential or personal information.
## 2.2 Versioning and Tagging Strategy

### Image Versioning

FormFlow will use a combination of semantic versioning, Git commit-based tags and Docker image digests to ensure deployment traceability and reliable rollback.

Semantic versions will follow the MAJOR.MINOR.PATCH convention:

- MAJOR: Backward-incompatible changes.
- MINOR: Backward-compatible new features.
- PATCH: Backward-compatible bug fixes.

GitHub Actions will generate unique Docker image tags using the Git commit SHA, workflow run ID and run attempt number.

The frontend and backend images belonging to the same release will share a common release identifier.

Significant releases will additionally receive semantic version tags, such as v1.0.0, v1.1.0 and v1.1.1.

The latest tag will not be used as the sole deployment identifier.

### Production Version Identification

Every successful deployment will have a release manifest containing:

- Release identifier.
- Git commit SHA.
- Frontend image tag and digest.
- Backend image tag and digest.
- Deployment timestamp.
- Deployment verification result.

The production VM will deploy application images using their recorded digests to ensure that the exact intended artifacts are running.

The deployed version will be verified through application version endpoints, Docker inspection commands and the production release manifest.

### Rollback Procedure

If a new deployment fails:

1. Identify the failed production release.
2. Inspect application logs and health-check results.
3. Retrieve the last known-good release manifest.
4. Pull the previously verified frontend and backend images using their recorded digests.
5. Redeploy the previous release using Docker Compose and its corresponding deployment configuration.
6. Preserve the PostgreSQL persistent volume.
7. Verify container health and application functionality.
8. Record the rollback result and restored production version.

The previous application images will not be rebuilt during rollback.

Database schema changes must remain compatible with the previous application release or have a separate recovery procedure.

### Design Justification

This strategy enables frequent software releases while maintaining traceability, deployment consistency and rapid recovery.

It addresses the client's need to identify the exact production version and restore a previously working release without maintaining a second full staging environment.
## 2.3 Secrets Handling Plan

### Secret Inventory

The FormFlow application and its deployment pipeline will require the following credentials:

| Secret | Purpose | Storage Location |
|---|---|---|
| Database password | PostgreSQL authentication | Local and production .env files |
| Docker Hub access token | Authentication for publishing container images | GitHub Actions Secrets |
| SSH private key | Authentication for automated deployment to the Azure VM | GitHub Actions Secrets |

The corresponding SSH public key will be installed on the Azure Linux virtual machine.

### Local Development

Local database credentials will be stored in a .env file excluded from Git using .gitignore.

An .env.example file containing configuration variable names and non-sensitive placeholders will be committed to the repository to support reproducible application setup.

### CI/CD Secrets

GitHub Actions Secrets will securely store the Docker Hub access token and SSH private key.

The deployment workflow will reference these credentials at runtime instead of hardcoding them in workflow configuration files.

If private Docker Hub repositories are used, the production VM will require a separate, appropriately restricted registry credential.

### Production Secrets

Production database credentials will be stored in a protected environment file on the Azure Linux VM.

Linux file permissions will restrict access to authorized users.

The database password will be provided to the backend and PostgreSQL containers at runtime. It will not be provided to the frontend container.

### Security Controls

- No actual secrets will be hardcoded in application source code, Dockerfiles or pipeline configuration files.
- Secret files and private keys will be excluded from Git.
- Docker build contexts will be protected using appropriate .dockerignore rules.
- Credentials will not be printed in application or deployment logs.
- SSH authentication will use cryptographic keys and verified host identity.
- Credentials will be rotated immediately if exposed.
- Local and production database credentials will be different.

### Design Justification

This approach separates sensitive credentials from source code and container images while allowing automated application deployment.

Protected environment files and GitHub Actions Secrets provide a practical and cost-conscious secrets management approach for the capstone. A dedicated secrets management service, such as Azure Key Vault, may be considered as a future improvement.

## 2.4 Final Implementation Review and Design Deviations

Following the successful implementation and verification of FormFlow, the original design decisions were reviewed against the deployed system.

### Versioning Strategy

The original design proposed combining semantic versioning with Git commit-based release tags.

The final implementation uses unique tags containing the Git commit SHA, GitHub Actions run ID and run attempt number, together with immutable Docker image digests.

Semantic version tags were deferred because the implemented strategy already satisfies the client's requirements for precise release identification, deployment traceability and reliable rollback.

### Release Manifest

The implemented production release manifest contains the application release identifier, Git commit SHA and exact frontend and backend image references by digest.

Deployment timestamps and verification results are recorded separately in GitHub Actions execution logs rather than inside the release manifest.

### Extended Secrets Management

The original database credential design was improved by introducing separate PostgreSQL administrator and restricted application accounts.

Both production database passwords are stored in the protected environment file on the Azure VM.

The implementation also introduced separate administrator and CI/CD SSH keys, verified SSH host identity, Azure OpenID Connect authentication and scoped Azure RBAC permissions.

GitHub Actions temporarily authorizes its runner's SSH connection and removes the authorization after deployment.

The application repositories on Docker Hub are public, allowing the production VM to pull application images without requiring a separate registry credential.

### Integration Testing

A temporary integration testing environment is created within GitHub Actions before application images are published and deployed.

This provides pre-deployment verification without requiring a second permanent staging virtual machine.

### Rollback Verification

The rollback procedure was implemented using reusable deployment and rollback scripts.

Testing successfully restored a previous release identified by different image digests and a distinct release identifier.

Both releases originated from the same Git commit. The test therefore demonstrated artifact-level rollback rather than rollback between different source revisions.

All three application containers remained healthy, and both existing database records were preserved.

### Final Design Conclusion

The implemented system remains consistent with the original three-tier architecture and satisfies the client's core requirements for automated deployment, release traceability, reliable rollback and cost-conscious infrastructure.

The documented deviations do not change the fundamental architectural objectives of the project.
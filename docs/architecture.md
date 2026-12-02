# FormFlow — System Architecture

## 1. Project overview

FormFlow is a containerized three-tier web application designed to support frequent, automated and traceable software releases.

The solution addresses the client's need for continuous production updates, reliable version identification and rapid recovery without maintaining a separate paid staging environment.

## 2. Architecture diagram

```mermaid
flowchart TD
    U[Internet Users] -->|HTTP Port 80| N[Azure Network Security Group]

    subgraph VM[Azure Linux Virtual Machine]
        F[Nginx Frontend]
        B[Flask and Gunicorn Backend]
        D[PostgreSQL Database]
        V[(Persistent Docker Volume)]

        F -->|Application Network - Port 8000| B
        B -->|Internal Database Network - Port 5432| D
        D --> V
    end

    N --> F
    G[GitHub Repository] --> A[GitHub Actions]
    A --> T[Integration Tests]
    T --> H[Docker Hub]
    A -->|Authenticated SSH Deployment| VM
    H -->|Versioned Docker Images| VM
```

## 3. Technology stack

| Technology | Responsibility |
|---|---|
| HTML, CSS and JavaScript | User interface |
| Nginx | Static content and reverse proxy |
| Python and Flask | Backend application and API |
| Gunicorn | Python application server |
| PostgreSQL | Persistent application data |
| Docker | Application containerization |
| Docker Compose | Multi-container orchestration |
| Docker Hub | Container image registry |
| GitHub | Source code version control |
| GitHub Actions | Continuous integration and deployment |
| Microsoft Azure | Production infrastructure |
| Ubuntu Linux | Production operating system |
| Bash | Deployment and rollback automation |

## 4. Tier boundaries

### Frontend tier

The frontend container serves HTML, CSS and JavaScript through Nginx. It receives HTTP requests on port 80 and forwards API requests to the backend.

### Backend tier

The backend container handles business logic, input validation, database operations, health monitoring and application version reporting.

It communicates with the frontend and PostgreSQL through Docker networks.

### Database tier

The PostgreSQL container stores application submissions. Its data is retained using a persistent Docker volume.

The database is not directly exposed to the public internet.

### Separation rationale

Separating the three tiers improves maintainability, deployment flexibility, fault isolation and security. Frontend and backend images can be replaced without deleting persistent application data.

## 5. Networking architecture

The production environment uses two Docker networks:

- app-net: connects the frontend and backend.
- db-net: connects the backend and PostgreSQL through an internal network.

Only the frontend application port is published externally.

SSH access is restricted to authorized administrative and deployment connections.

## 6. Versioning and release management

Application images are tagged using the Git commit SHA, GitHub Actions run ID and run attempt.

Example:

```text
sha-COMMIT_SHA-run-RUN_ID-RUN_ATTEMPT
```

Production deployments reference exact image digests.

The release.env file records the deployed image references, application version and Git commit.

The live application version can be verified through:

```text
GET /api/version
```

Application and database connectivity can be verified through:

```text
GET /api/health
```

This prevents ambiguity about the application release running in production.

## 7. CI/CD architecture

GitHub Actions automatically performs the following operations:

1. Checks out the repository.
2. Generates a unique release version.
3. Builds frontend and backend images.
4. Starts an isolated integration test environment.
5. Verifies application health, version and database operations.
6. Publishes successfully tested images to Docker Hub.
7. Generates a production release manifest.
8. Authenticates to Azure using OpenID Connect.
9. Temporarily authorizes the runner's SSH connection.
10. Deploys the new release.
11. Verifies public application availability and version.
12. Removes temporary SSH access.

The temporary integration environment replaces the need for a second permanent staging VM.

## 8. Secrets handling

| Credential | Storage location |
|---|---|
| Production database administrator password | Protected .env file on Azure |
| Application database password | Protected .env file on Azure |
| Docker Hub access token | GitHub Actions Secrets |
| CI/CD SSH private key | GitHub Actions Secrets |
| Administrator SSH private key | Administrator's local SSH directory |
| Azure authentication | Federated managed identity using OIDC |

No operational secrets should be hardcoded in Dockerfiles, source code or committed environment files.

## 9. Rollback strategy

The deployment script preserves the previously successful release manifest.

When rollback is required, the rollback script redeploys the previous frontend and backend image digests.

The PostgreSQL volume is retained.

Rollback testing confirmed that both existing database records remained unchanged and all three containers were healthy.

## 10. Availability and cost management

FormFlow runs on a single Azure Linux virtual machine to minimize infrastructure expenses.

Docker is configured to start automatically, and production containers use restart policies.

The VM can be deallocated when not required. Persistent disk and public IP charges may continue.

## 11. Design limitations

- A single VM represents a single point of failure.
- The demonstration uses HTTP rather than production-grade HTTPS.
- Application rollback does not reverse incompatible database schema migrations.
- Release replacement can cause brief service interruption.
- The verified rollback restored distinct image artifacts originating from the same Git commit.

These limitations are accepted for the scope and budget of this capstone project.
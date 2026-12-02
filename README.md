# FormFlow — Dockerized Three-Tier Application with Full CI/CD

![Docker](https://img.shields.io/badge/Docker-Containerization-2496ED)
![Azure](https://img.shields.io/badge/Azure-Cloud-0078D4)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI%2FCD-2088FF)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1)
![Python](https://img.shields.io/badge/Python-Flask-3776AB)

## 1. Project overview

FormFlow is a three-tier web application developed and deployed as part of the TechCrush Cloud and DevOps Engineering Capstone Project.

The project demonstrates application containerization, cloud infrastructure provisioning, automated software delivery, integration testing, secure credential management, release versioning and reliable rollback.

The application allows users to submit information through a web interface, process submissions through a backend API and store records in a persistent PostgreSQL database.

## 2. Client requirements

FormFlow's founder requires a deployment solution that allows frequent application releases ahead of an investor demonstration while maintaining reliability, traceability and cost efficiency.

The solution must:

- Support frequent automated production deployments.
- Identify the exact application version running in production.
- Provide a reliable rollback mechanism.
- Preserve application data during deployment and recovery.
- Avoid the cost of maintaining a second permanent staging environment.

## 3. Live application

| Resource | URL |
|---|---|
| Application | http://172.202.30.39 |
| Health endpoint | http://172.202.30.39/api/health |
| Version endpoint | http://172.202.30.39/api/version |
| GitHub Actions | https://github.com/Sterepapa/formflow-individual-capstone/actions |
| Backend images | https://hub.docker.com/r/sterepapa/formflow-backend |
| Frontend images | https://hub.docker.com/r/sterepapa/formflow-frontend |

**Availability note:** The Azure VM may be deallocated outside working and assessment periods to minimize infrastructure costs.

This application is intended for demonstration purposes. Only fictional data should be submitted.

## 4. System architecture

```mermaid
flowchart TD
    U[Users and Web Browsers] -->|HTTP Port 80| NSG[Azure Network Security Group]

    subgraph AZ[Azure Virtual Machine - Ubuntu Linux]
        F[Nginx Frontend]
        B[Flask and Gunicorn Backend]
        D[PostgreSQL Database]
        V[(Persistent Database Volume)]

        F -->|Port 8000 - app-net| B
        B -->|Port 5432 - db-net| D
        D --> V
    end

    NSG --> F
    G[GitHub Repository] --> CI[GitHub Actions]
    CI --> T[Build and Integration Tests]
    T --> DH[Docker Hub]
    DH -->|Versioned Images| AZ
    CI -->|Secure SSH Deployment| AZ
```

### Tier responsibilities

| Tier | Technology | Responsibility |
|---|---|---|
| Frontend | HTML, CSS, JavaScript, Nginx | User interface and reverse proxy |
| Backend | Python, Flask, Gunicorn | Business logic, API and database operations |
| Database | PostgreSQL | Persistent storage of application submissions |

The tiers are separated into independent containers to improve maintainability, security, fault isolation and deployment flexibility.

Only the frontend application port is published externally. The backend and database communicate through Docker networks.

## 5. Technology stack

| Category | Tools |
|---|---|
| Version control | Git and GitHub |
| Containerization | Docker |
| Container orchestration | Docker Compose |
| Container registry | Docker Hub |
| CI/CD | GitHub Actions |
| Cloud infrastructure | Microsoft Azure |
| Operating system | Ubuntu Server 24.04 LTS |
| Automation | Bash |
| Backend development | Python, Flask and Gunicorn |
| Frontend development | HTML, CSS, JavaScript and Nginx |
| Database | PostgreSQL |
| Authentication | SSH and OpenID Connect |
| Testing | Automated API and database integration tests |

## 6. Repository structure

```text
formflow-individual-capstone/
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .dockerignore
├── frontend/
│   ├── css/
│   ├── js/
│   ├── index.html
│   ├── nginx.conf
│   ├── Dockerfile
│   └── .dockerignore
├── database/
│   ├── init.sql
│   └── app-role.sql
├── scripts/
│   ├── deploy.sh
│   └── rollback.sh
├── docs/
│   ├── phase-0-design.md
│   ├── architecture.md
│   ├── deployment-guide.md
│   └── incident-report.md
├── tests/
├── screenshots/
├── .env.example
├── .gitattributes
├── .gitignore
├── docker-compose.yml
├── docker-compose.prod.yml
└── README.md
```

## 7. Local development setup

### Prerequisites

- Git
- Docker Engine
- Docker Compose

Clone the repository:

```bash
git clone https://github.com/Sterepapa/formflow-individual-capstone.git

cd formflow-individual-capstone
```

Create the local environment configuration:

```bash
cp .env.example .env
```

Populate the environment file with suitable development database credentials.

Build and start the application:

```bash
docker compose up -d --build --wait
```

Verify the containers:

```bash
docker compose ps
```

Access the application:

```text
http://localhost:8080
```

Verify the API:

```bash
curl -fsS http://localhost:8080/api/health

curl -fsS http://localhost:8080/api/version
```

Stop the development environment:

```bash
docker compose down
```

The database volume is retained unless explicitly deleted.

## 8. Production deployment

The production environment is hosted on a Microsoft Azure virtual machine.

| Configuration | Value |
|---|---|
| Resource group | formflow-prod-vm_group |
| Virtual machine | formflow-prod-vm |
| Operating system | Ubuntu Server 24.04 LTS |
| Architecture | x86_64 |
| Public IP | 172.202.30.39 |
| Public application port | 80 |
| Administrative access | Restricted SSH |
| Container services | Frontend, backend and PostgreSQL |
| Data persistence | Docker named volume |

Production uses prebuilt Docker Hub images rather than building application images directly on the server.

The production configuration is defined in `docker-compose.prod.yml`.

For complete provisioning and deployment instructions, see the [Deployment and Operations Guide](docs/deployment-guide.md).

## 9. CI/CD pipeline

The GitHub Actions workflow automates the software delivery lifecycle.

```mermaid
flowchart TD
    A[Push to Main Branch] --> B[Checkout Repository]
    B --> C[Build Docker Images]
    C --> D[Integration Testing]
    D --> E{Tests Passed?}
    E -->|No| F[Stop Deployment]
    E -->|Yes| G[Push Versioned Images to Docker Hub]
    G --> H[Generate Release Manifest]
    H --> I[Authenticate to Azure using OIDC]
    I --> J[Temporarily Authorize SSH]
    J --> K[Deploy to Production VM]
    K --> L{Health and Version Checks}
    L -->|Failed| M[Attempt Automatic Recovery]
    L -->|Passed| N[Record Successful Release]
    M --> O[Remove Temporary SSH Access]
    N --> O
```

The temporary integration environment allows application testing before production deployment without maintaining an additional paid staging virtual machine.

The complete pipeline was successfully executed in approximately **1 minute and 57 seconds**.

Workflow configuration: [.github/workflows/ci-cd.yml](.github/workflows/ci-cd.yml)

## 10. Image versioning strategy

Application images use unique release tags rather than relying on the latest tag.

The automated tagging convention is:

```text
sha-<git-commit-sha>-run-<workflow-run-id>-<run-attempt>
```

Each release identifies:

- The exact Git source commit.
- The GitHub Actions workflow execution.
- The workflow execution attempt.

Production deployments reference exact Docker image digests.

The active release manifest is stored in:

```text
release.env
```

The previous successful release is preserved in:

```text
releases/previous.env
```

The live application version can be queried at any time:

```bash
curl -fsS http://172.202.30.39/api/version
```

This allows the team to identify the release running in production without relying on mutable image tags.

## 11. Rollback strategy

The deployment and rollback operations are implemented as reusable Bash scripts.

| Script | Responsibility |
|---|---|
| scripts/deploy.sh | Deploy, validate and preserve release configurations |
| scripts/rollback.sh | Restore the previous successful application release |

To perform a rollback, connect to the production VM and run:

```bash
cd ~/formflow

bash scripts/rollback.sh
```

Verify the restored release:

```bash
sudo docker ps

curl -fsS http://localhost/api/health

curl -fsS http://localhost/api/version
```

### Verified rollback results

| Verification | Result |
|---|---|
| Release before rollback | 46781212339-1 |
| Restored release | 46781613500-1 |
| Frontend health | Passed |
| Backend health | Passed |
| PostgreSQL health | Passed |
| Database records before rollback | 2 |
| Database records after rollback | 2 |
| Database record comparison | Identical |
| Application image rebuild required | No |

The rollback restored different image artifacts originating from the same Git commit. This demonstrates artifact-level rollback.

The persistent PostgreSQL volume and existing application records were retained throughout the operation.

## 12. Security and secrets management

The project implements the following security controls:

- SSH public-key authentication.
- Separate administrative and automated deployment SSH keys.
- Strict SSH host identity verification.
- Azure OpenID Connect authentication for GitHub Actions.
- Azure RBAC permissions scoped to the production network security group.
- Temporary GitHub runner SSH authorization.
- Separate frontend/backend and internal database networks.
- Restricted application database permissions.
- Non-root backend container execution.
- GitHub Secrets for CI/CD credentials.
- Protected production environment files.

Operational secrets must not be hardcoded in source code, Dockerfiles or committed configuration files.

The development configuration template is provided through `.env.example`.

Production database credentials are generated and stored separately on the Azure VM.

## 13. Testing and verification

The project was tested through local development, production verification and automated integration testing.

| Test | Observed result |
|---|---|
| Frontend container deployment | Passed |
| Backend container deployment | Passed |
| PostgreSQL container deployment | Passed |
| Docker Compose integration | Passed |
| Database connectivity | Passed |
| API health endpoint | Passed |
| Application version endpoint | Passed |
| Submission creation | Passed |
| Submission retrieval | Passed |
| Database persistence after container recreation | Passed |
| Docker Hub image publication | Passed |
| Automated Azure deployment | Passed |
| Public application API accessibility | Passed |
| Application rollback | Passed |
| Database persistence after rollback | Passed |

Automated integration tests are executed before application images are published and deployed.

## 14. Incident management

During implementation, an Azure federated identity configuration mismatch prevented GitHub Actions from authenticating to Azure.

The pipeline logs identified the error:

```text
AADSTS700213: No matching federated identity record
found for presented assertion subject.
```

The issue was resolved by updating the federated credential to match the identity subject presented by GitHub Actions.

Subsequent pipeline execution confirmed successful Azure authentication and automated production deployment after the remaining SSH configuration issues were resolved.

See the [Incident Report](docs/incident-report.md) for the investigation, root cause, resolution, verification and design reflection.

## 15. Design decisions

| Decision | Justification |
|---|---|
| Separate application containers | Independent deployment and clearer tier boundaries |
| Docker Compose | Lightweight orchestration suitable for a single VM |
| Unique image tags and digests | Reliable release identification and rollback |
| Persistent PostgreSQL volume | Preserve application data across deployments |
| Temporary CI test environment | Avoid maintaining a second paid staging VM |
| Azure Linux VM | Affordable infrastructure with administrative control |
| Reusable Bash scripts | Repeatable deployment and recovery |
| OIDC authentication | Avoid long-lived Azure authentication secrets |
| Restricted SSH access | Reduce unnecessary administrative exposure |

## 16. Project documentation

| Document | Description |
|---|---|
| [Phase 0 Design Worksheet](docs/phase-0-design.md) | Initial architecture, versioning and secrets handling decisions |
| [System Architecture](docs/architecture.md) | Detailed system design and component responsibilities |
| [Deployment and Operations Guide](docs/deployment-guide.md) | Infrastructure setup, deployment, verification and recovery |
| [Incident Report](docs/incident-report.md) | Incident investigation, resolution and lessons learned |
| [Screenshots](screenshots/) | Implementation, deployment, CI/CD and rollback evidence |

## 17. Implementation evidence

Project evidence includes screenshots and logs demonstrating:

- Azure infrastructure provisioning.
- Successful Docker container deployment.
- Application and database health verification.
- Versioned image publication to Docker Hub.
- Successful GitHub Actions workflow execution.
- Production application accessibility.
- Before and after rollback verification.
- Database record preservation.
- Incident diagnosis and resolution.

Evidence files are maintained in the screenshots directory.

## 18. Limitations and future improvements

The current implementation is intentionally scoped to the capstone requirements.

Known limitations include:

- A single virtual machine represents a single point of failure.
- The application uses HTTP rather than HTTPS.
- Container replacement may cause temporary service interruption.
- Application rollback does not reverse incompatible database schema changes.
- Infrastructure configuration changes are managed separately from application image deployment.

Potential future improvements include infrastructure as code, HTTPS configuration, centralized monitoring, automated database backups and highly available infrastructure.

These are future enhancements and are not presented as implemented features.

## 19. Project outcome

FormFlow successfully demonstrates the design, containerization, testing, cloud deployment and automated delivery of a three-tier application.

The project achieves traceable software releases, automated CI/CD, verified application rollback and persistent database storage while avoiding the additional cost of a permanent staging environment.

## 20. Author

**Samuel Oluwakorede Badejo**

TechCrush Cloud and DevOps Engineering Bootcamp

Individual Capstone Project — December 2026

GitHub: https://github.com/Sterepapa

---

Built with Docker, GitHub Actions, Microsoft Azure, Python and PostgreSQL.
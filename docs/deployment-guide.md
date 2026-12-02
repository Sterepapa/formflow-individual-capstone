# FormFlow — Deployment and Operations Guide

## 1. Repository

https://github.com/Sterepapa/formflow-individual-capstone

## 2. Prerequisites

- Git
- Docker Engine
- Docker Compose
- Azure subscription
- Azure CLI
- GitHub account
- Docker Hub account
- SSH client

## 3. Local deployment

Clone the repository:

```bash
git clone https://github.com/Sterepapa/formflow-individual-capstone.git

cd formflow-individual-capstone
```

Create the local environment configuration:

```bash
cp .env.example .env
```

Populate the environment file with appropriate development database credentials.

Start the application:

```bash
docker compose up -d --build --wait
```

Verify the containers:

```bash
docker compose ps
```

Access the development application at:

http://localhost:8080

## 4. Azure production infrastructure

| Resource | Configuration |
|---|---|
| Resource group | formflow-prod-vm_group |
| Virtual machine | formflow-prod-vm |
| Operating system | Ubuntu 24.04 LTS |
| Architecture | x86_64 |
| Public IP | 172.202.30.39 |
| Administrator | azureuser |
| Authentication | SSH public key |
| Application port | 80 |
| Administrative port | 22, restricted |

For a new environment, provision an affordable x64 Ubuntu VM with a persistent managed OS disk, public IP and network security group.

Allow public HTTP traffic on port 80 and restrict SSH to authorized sources.

Install Docker Engine and the Docker Compose plugin using Docker's official Ubuntu installation procedure:

https://docs.docker.com/engine/install/ubuntu/

Enable the Docker service:

```bash
sudo systemctl enable --now docker
```

## 5. Production configuration

Create the production deployment directory on the VM:

```bash
mkdir -p ~/formflow/database ~/formflow/releases ~/formflow/scripts
```

Transfer the following repository files into their corresponding directories:

- docker-compose.prod.yml
- database/init.sql
- database/app-role.sql
- scripts/deploy.sh
- scripts/rollback.sh

Create the production .env file on the VM before initializing PostgreSQL:

```bash
cd ~/formflow

if [ ! -e .env ]; then
    (
        umask 077
        printf 'DB_ADMIN_PASSWORD=%s\n' "$(openssl rand -hex 24)"
        printf 'DB_PASSWORD=%s\n' "$(openssl rand -hex 24)"
    ) > .env
fi

chmod 600 .env
```

Do not regenerate these credentials after database initialization without performing a corresponding password rotation.

## 6. Initial production release

Create release.env using existing published image digests and their corresponding release version.

The initial successful FormFlow release used:

```dotenv
BACKEND_IMAGE=sterepapa/formflow-backend@sha256:68891e76030062afa1b60f25f39d5a5dcf9a4ecb7ef03d33dfc51da7001b8f0f
FRONTEND_IMAGE=sterepapa/formflow-frontend@sha256:42d7a2064eb6638cc5e51d8e6e881c98cc48ce5e119aa0da0f9b5ff14483edec
APP_VERSION=sha-c2a4a63fba58be5a66e9e70611cabf64dcbded6f-local-20261201170533
GIT_COMMIT=c2a4a63fba58be5a66e9e70611cabf64dcbded6f
```

Validate the configuration:

```bash
sudo docker compose \
  --env-file .env \
  --env-file release.env \
  -f docker-compose.prod.yml config --quiet
```

Pull and deploy:

```bash
sudo docker compose \
  --env-file .env \
  --env-file release.env \
  -f docker-compose.prod.yml pull

sudo docker compose \
  --env-file .env \
  --env-file release.env \
  -f docker-compose.prod.yml up -d --wait
```

Verify:

```bash
curl -fsS http://localhost/api/health
curl -fsS http://localhost/api/version
```

Preserve the initial release manifest:

```bash
cp release.env releases/initial-release.env
```

## 7. Configure automated deployment

Create a dedicated deployment SSH key and authorize its public key on the production VM.

Create an Azure user-assigned managed identity with Network Contributor access scoped to the production network security group.

Configure a federated credential matching the actual GitHub Actions OIDC issuer, audience and main-branch subject.

Configure these GitHub Actions repository secrets:

| Secret | Purpose |
|---|---|
| DOCKERHUB_USERNAME | Registry username |
| DOCKERHUB_TOKEN | Registry read/write authentication |
| VM_HOST | Production public IP |
| VM_USER | SSH username |
| VM_SSH_KEY | Base64-encoded deployment private key |
| VM_KNOWN_HOSTS | Verified server host key entry |
| AZURE_CLIENT_ID | Managed identity client ID |
| AZURE_TENANT_ID | Azure tenant |
| AZURE_SUBSCRIPTION_ID | Azure subscription |
| AZURE_NSG_RG | NSG resource group |
| AZURE_NSG_NAME | Network security group name |

The deployment account must support unattended execution of the Docker Compose commands used by the deployment script.

The workflow is stored at:

```text
.github/workflows/ci-cd.yml
```

A push to main triggers automated build, testing, publication and deployment. The workflow can also be triggered manually.

Production Compose configuration and database initialization files must be provisioned before the first automated application deployment. Configuration changes are managed separately from application image updates.

## 8. Production verification

Application URL:

http://172.202.30.39

Health endpoint:

http://172.202.30.39/api/health

Version endpoint:

http://172.202.30.39/api/version

## 9. Rollback procedure

Connect to the VM using the administrator's authorized SSH key.

```bash
cd ~/formflow

cat release.env
cat releases/previous.env

curl -fsS http://localhost/api/version
```

Capture the existing submission records:

```bash
curl -fsS http://localhost/api/submissions \
  -o /tmp/submissions-before-rollback.json
```

Execute the rollback:

```bash
bash scripts/rollback.sh
```

Verify the restored application:

```bash
sudo docker ps
curl -fsS http://localhost/api/health
curl -fsS http://localhost/api/version
```

Verify database records:

```bash
curl -fsS http://localhost/api/submissions \
  -o /tmp/submissions-after-rollback.json

diff -u /tmp/submissions-before-rollback.json \
  /tmp/submissions-after-rollback.json
```

A successful rollback must restore the intended release, retain healthy containers and preserve existing database records.

Do not delete the production database volume.

## 10. Troubleshooting

| Symptom | Investigation |
|---|---|
| Application unavailable | Check VM status, HTTP NSG rule and frontend container |
| Backend unhealthy | Inspect backend logs and database connectivity |
| Database unhealthy | Check PostgreSQL logs and configuration |
| Docker Hub authentication failure | Verify registry username and access token |
| Azure authentication failure | Verify OIDC subject, audience and issuer |
| SSH authentication failure | Verify deployment key, host key and NSG rule |

Container logs:

```bash
cd ~/formflow

sudo docker compose \
  --env-file .env \
  --env-file release.env \
  -f docker-compose.prod.yml logs --tail=100
```

## 11. Cost management

Stop and deallocate the VM through Azure Portal when the application is not required.

Restart the VM before demonstrations or automated deployments.

Do not delete the VM, persistent disk or database volume before assessment.

This deployment is intended for demonstration using fictional application data only.
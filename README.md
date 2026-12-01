# CI/CD Pipeline → Azure

![CI/CD](https://github.com/saisrinivas02/cicd-pipeline-azure/actions/workflows/ci-cd.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.12-blue)
![Docker](https://img.shields.io/badge/docker-multi--stage-2496ED)
![Trivy](https://img.shields.io/badge/security-Trivy-1904DA)

A small Flask status API wrapped in a production-style **GitHub Actions** pipeline:
lint → test → build → smoke test → vulnerability scan → push to registry → deploy to Azure.

The app is intentionally simple; **the pipeline is the project.**

## Pipeline

```mermaid
flowchart LR
    A[Push / PR] --> B[Lint<br/>flake8]
    B --> C[Unit tests<br/>pytest + coverage ≥ 80%]
    C --> D[Docker build<br/>multi-stage, non-root]
    D --> E[Smoke test<br/>curl /health]
    E --> F[Trivy scan<br/>fail on HIGH/CRITICAL]
    F --> G[Push to GHCR<br/>:sha + :latest]
    G --> H[Deploy to<br/>Azure Web App]
```

| Stage | Runs on | What it does |
|---|---|---|
| Lint & test | every push / PR | flake8, pytest, fails if coverage < 80% |
| Build, scan & push | every push / PR | builds the image, runs it and hits `/health`, scans with Trivy; **pushes only from `main`** |
| Deploy | `main`, once Azure is configured | OIDC login to Azure (no stored passwords), deploys the image to App Service |

## Design decisions

- **Multi-stage Dockerfile, non-root user**: smaller image and smaller attack surface.
- **Image tagged with the commit SHA**: every deployment traces back to an exact commit; `latest` is just a convenience.
- **Smoke test before push**: a broken image never reaches the registry.
- **Trivy pinned to a safe version**: `aquasecurity/trivy-action` was hit by a supply-chain attack in March 2026 (CVE-2026-33634). The action is pinned to the immutable `0.35.0` release and the scanner to `v0.69.3`.
- **OIDC for Azure**: GitHub gets a short-lived token from Azure AD instead of storing a client secret.
- **Deploy job is opt-in**: it is skipped until `AZURE_WEBAPP_NAME` is set, so CI stays green without a cloud account.

## Endpoints

| Path | Description |
|---|---|
| `/` | hello message |
| `/health` | liveness check |
| `/api/info` | version, environment, uptime |
| `/metrics` | Prometheus metrics |

## Run locally

```bash
make install    # deps + dev tools
make lint test  # same checks as CI
make docker-build docker-run
curl localhost:8000/api/info
```

## Enable Azure deployment

1. Create an Azure Web App for Containers (Linux).
2. Create an app registration with a **federated credential** for this repo (`repo:saisrinivas02/cicd-pipeline-azure:environment:production`) and give it the `Website Contributor` role on the web app.
3. In the repo, add secrets `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID` and a variable `AZURE_WEBAPP_NAME`.
4. Push to `main`.

## Roadmap

- [ ] Add a staging environment with manual approval before production
- [ ] Publish SBOM and sign images with cosign
- [ ] Add JFrog Artifactory as an alternative registry

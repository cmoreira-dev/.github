# cmoreira.dev — HomeLab 🚀

My homelab organization: a **Kubernetes (Talos)** cluster running on Proxmox,
with workloads and infrastructure managed through **GitOps**.

**How the pieces fit together:**

- **Ingress** via NGINX Gateway Fabric (Gateway API).
- **GitOps** with Argo CD — every `gitops.*` repo (platform) and the `gitops/` folder of every `app.*` repo are reconciled automatically.
- **Two-tier IaC:**
  - *Tier 1* — base infra (AWS + Azure + Proxmox) in `iac.homelab-live-infra`,
    via Terragrunt/OpenTofu (GitHub Actions for the cloud, local `terragrunt` for Proxmox).
  - *Tier 2* — application dependencies, planned on pull request and applied on merge by the
    `terraform-gitops` GitHub Actions reusable workflow, from the `iac/` folder of each `app.*` repo (or `terraform/` of a platform `gitops.*` repo).
- **Secrets** via external-secrets ← AWS SSM Parameter Store.
- **Build & registry** — images to ECR, pushed by GitHub Actions with OIDC (no static keys).

📖 Full documentation: **[docs.cmoreira.dev](https://docs.cmoreira.dev)**

> `🔒` = private repository.

---

## 📚 Documentation

| Repo | Description |
|------|-------------|
| [docs.cmoreira.dev](https://github.com/cmoreira-dev/docs.cmoreira.dev) | Public platform notes (MkDocs) — patterns, decisions and lessons learned. Published at [docs.cmoreira.dev](https://docs.cmoreira.dev). Detailed docs live in each repo's `docs/`. |

## 🏗️ Infrastructure as Code

| Repo | Description |
|------|-------------|
| [iac.homelab-live-infra](https://github.com/cmoreira-dev/iac.homelab-live-infra) `🔒` | **Tier 1** — live state of the base infra (AWS + Azure + GCP + Cloudflare). Terragrunt + OpenTofu. |
| [iac-aws-ecr-pipeline](https://github.com/cmoreira-dev/iac-aws-ecr-pipeline) | Reusable Terraform module: ECR repositories (create-on-push) + the OIDC/IAM role for the build/push pipeline. |
| [iac-proxmox-lxc](https://github.com/cmoreira-dev/iac-proxmox-lxc) | Reusable Terraform module for Proxmox LXC containers. |
| [iac-argocd](https://github.com/cmoreira-dev/iac-argocd) | Reusable Terraform module: Argo CD as a Helm release. |
| [iac-proxmox-vm](https://github.com/cmoreira-dev/iac-proxmox-vm) | Reusable Terraform module: one guarded Proxmox VM (never destroyed or rebooted by a plan). |
| [iac-talos-cluster](https://github.com/cmoreira-dev/iac-talos-cluster) | Reusable Terraform module: renders the Talos machine configuration of a cluster (render only). |
| [iac-mail-routing](https://github.com/cmoreira-dev/iac-mail-routing) | Reusable Terraform module: Cloudflare Email Routing + inbound DNS, and AWS SES transactional mail (email only, not tied to one product). |
| [platform-bootstrap](https://github.com/cmoreira-dev/platform-bootstrap) `🔒` | Folded into `iac.homelab-live-infra` (`cluster/` units + `bootstrap/`); kept only as history and to be archived. |

## ⚙️ Platform Engineering & GitOps

| Repo | Description |
|------|-------------|
| [gitops.core-addons](https://github.com/cmoreira-dev/gitops.core-addons) `🔒` | Core cluster addons: cert-manager, NGINX Gateway Fabric, external-secrets, Renovate. A dependency of almost every other repo. |
| [gitops.ai-core-addons](https://github.com/cmoreira-dev/gitops.ai-core-addons) `🔒` | AI/GPU inference addons — Ollama, LiteLLM. |
| [gitops.kagent](https://github.com/cmoreira-dev/gitops.kagent) `🔒` | kagent (Kubernetes-native AI agents) with read-only agents on top of LiteLLM. |
| [gitops.monitoring](https://github.com/cmoreira-dev/gitops.monitoring) `🔒` | Observability stack (Prometheus, Grafana, Loki). |
| [gitops.cnpg](https://github.com/cmoreira-dev/gitops.cnpg) | CloudNativePG operator (PostgreSQL). |
| [gitops.headlamp](https://github.com/cmoreira-dev/gitops.headlamp) | Headlamp Kubernetes UI. |
| [gitops.generic-app-chart](https://github.com/cmoreira-dev/gitops.generic-app-chart) | Shared library Helm chart for homelab apps (Deployment + Service + HTTPRoute + ExternalSecret). |
| [app.backstage](https://github.com/cmoreira-dev/app.backstage) `🔒` | Internal developer portal: `portal/` (Backstage, golden path templates) and `gitops/` (official Helm chart + CNPG). |

## 🤖 Applications

### teupadel.com — AI padel movement analysis

| Repo | Description |
|------|-------------|
| [app.teupadel](https://github.com/cmoreira-dev/app.teupadel) `🔒` | `api/` (FastAPI: accounts, bolas, async analysis, reports), `processor/` (GPU pose estimation, YOLOv8n-pose / ONNX Runtime), `ui/` (Next.js SSR) and `gitops/` (Helm + CNPG). |

### Sara — ad-free chords & lyrics (`sara.cmoreira.dev`)

| Repo | Description |
|------|-------------|
| [app.sara](https://github.com/cmoreira-dev/app.sara) `🔒` | `api/` (FastAPI, resolves Cifra Club chords/lyrics), `ui/` (ad-free practice player) and `gitops/`. |

### psirenatalima.com

| Repo | Description |
|------|-------------|
| [app.psirenatalima](https://github.com/cmoreira-dev/app.psirenatalima) `🔒` | `ui/` (static Astro site) and `gitops/`. |

### rapporthub.pt

| Repo | Description |
|------|-------------|
| [app.rapporthub](https://github.com/cmoreira-dev/app.rapporthub) `🔒` | `ui/` (static institutional site) and `gitops/`. |

### Sucesso Recompensador

| Repo | Description |
|------|-------------|
| [app.sucessorecompensador](https://github.com/cmoreira-dev/app.sucessorecompensador) `🔒` | `ui/` (static one-page site, preview under cmoreira.dev) and `gitops/`. |

### Convert to 3D — photo to printable 3D model

| Repo | Description |
|------|-------------|
| [app.convert-to-3d](https://github.com/cmoreira-dev/app.convert-to-3d) `🔒` | Monorepo (`api/`, `ui/`, `gitops/`): photo to printable STL/3MF, self-hosted on the GPU node. First `app.*` repo (code + GitOps together). |

### Documents — household document service

| Repo | Description |
|------|-------------|
| [app.documents](https://github.com/cmoreira-dev/app.documents) `🔒` | `api/` (FastAPI, classifies contracts and answers with citations using local-only models), `iac/` (S3 bucket, Tier 2) and `gitops/` (Helm + CNPG). |

### Matrix agent

| Repo | Description |
|------|-------------|
| [app.matrix-agent](https://github.com/cmoreira-dev/app.matrix-agent) `🔒` | `api/` (Matrix bot in front of the kagent agents and the documents service) and `gitops/`. |

## 🧩 Org

| Repo | Description |
|------|-------------|
| [.github](https://github.com/cmoreira-dev/.github) | Org public profile (this README) and reusable workflows. |

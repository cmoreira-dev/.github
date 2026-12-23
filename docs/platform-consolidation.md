# Plan: consolidate the remaining platform repos

Status: accepted (2026-12-01). Follows [monorepo-migration.md](monorepo-migration.md), which moved the products to
`app.*` and left the platform repos alone. This plan folds the remaining single-purpose `gitops.*` repos into the
addon repos or into one `app.agents`, and retires the legacy docs repo.

## Target

| Repo after | Holds | Comes from |
|---|---|---|
| `gitops.core-addons` | cluster addons | + `gitops.headlamp`, `gitops.cnpg` |
| `gitops.ai-core-addons` | AI platform (Ollama, LiteLLM, kagent) | + `gitops.kagent` |
| `gitops.monitoring` | observability | unchanged (stays dedicated) |
| `helm-charts` | the `generic-app` chart (OCI `ghcr.io/cmoreira-dev/charts`) | rename of `gitops.generic-app-chart` |
| `app.agents` | chat and automation: Synapse, the Matrix bot, n8n, the local MCP server | `gitops.matrix`, `app.matrix-agent`, `gitops.n8n`, `local-agents` |
| removed | — | `docs.cmoreira-dev.github.io` (pages moved to the owning repos' `docs/`) |

Unchanged: the `iac-*` modules (one repo per module), `iac.homelab-live-infra`, `.github`, `docs.cmoreira.dev`,
and the product `app.*` repos.

### Why kagent is not in `app.agents`

The kagent chart renders a `ClusterRole` and a `ClusterRoleBinding`, and `kagent-crds` renders CRDs. Every child of an
`app.<x>` parent must use the project `app-<x>` (`project_guard`, live-infra `cluster/argocd`), and those projects
allow no cluster-scoped kind. Allowing `ClusterRoleBinding` there would let any merged pull request in `app.agents`
(ai-review auto-merges) bind any `ClusterRole`. kagent therefore stays a platform addon in the `homelab` project.

### Why `helm-charts` and not a `gitops.*` name

The chart is consumed as an OCI dependency (`oci://ghcr.io/cmoreira-dev/charts`), never through the repo name.
The `gitops.` prefix only made `gitops-repos` generate an empty Application for it. A rename keeps the repo ID, so
the GHCR package link, Actions access and GitHub redirects keep working.

## Recipe

Same as the per-wave recipe in [monorepo-migration.md](monorepo-migration.md#receita-por-wave-igual-para-cada-produto):

1. Import each old repo with history into a subfolder of the target (`git filter-repo --to-subdirectory-filter`).
2. Keep every Argo Application name; change only `repoURL` and `path`. Diff `helm template` old vs new (empty).
3. Old repo: add `argocd.argoproj.io/sync-options: Prune=false` to the child Applications, wait until it is live.
4. Old repo: empty `argocd/` (only `.gitkeep`). `gitops-repos` drops the old parent without cascade
   (`preserveResourcesOnDeletion`).
5. Target repo: add the Application manifests. Its parent adopts the Applications; an identical render creates no
   new pods. Check Synced/Healthy.
6. Remove `Prune=false`, archive the old repo (description `ARCHIVED <date>: moved to <repo>`). Delete later.

Addon targets (`gitops.core-addons`, `gitops.ai-core-addons`) keep their `argocd/` + `helm/` + `kustomize/` layout:
the imported folders land at `helm/<name>/`, `kustomize/<name>/`, `cnpg/<name>/`, docs at `docs/<name>.md`.

## Waves

| Wave | Change | Risk | Notes |
|---|---|---|---|
| A | rename `gitops.generic-app-chart` → `helm-charts` | low | empty Application `gitops.generic-app-chart` disappears; update references in docs |
| B | `gitops.headlamp`, `gitops.cnpg` → `gitops.core-addons` | medium | CNPG is the operator of every database: no render change allowed, Application names kept |
| C | `gitops.kagent` → `gitops.ai-core-addons` | medium | its CNPG cluster `db-kagent` moves with it |
| D | `gitops.matrix`, `app.matrix-agent`, `gitops.n8n`, `local-agents` → `app.agents` | high | Synapse PVC and two databases. Needs AppProject `app-agents` (namespaces `matrix`, `n8n`) and the repo in ECR `github_repos` (live-infra PR, human merge). `app-matrix-agent` project removed after |
| E | finish moving `docs.cmoreira-dev.github.io` pages, then delete it | low | workspace `CLAUDE.md` stops pointing at the legacy repo |

### `app.agents` layout

```
app.agents/
├── bot/              was app.matrix-agent api/ (Matrix bot, image matrix-agent)
├── local-agents/     was local-agents (MCP server, runs on the workstation, no image)
├── gitops/
│   ├── argocd/       matrix, db-matrix, matrix-agent, n8n, db-n8n (names unchanged)
│   ├── helm/         matrix, matrix-agent, n8n
│   ├── cnpg/         matrix, n8n
│   └── n8n-workflows/
├── docs/  mkdocs.yml  catalog-info.yaml  renovate.json  CLAUDE.md  README.md
└── .github/workflows/ci.yml
```

## Done when

- Argo Synced/Healthy with the same Application names, the image-updater writes back to `app.agents`.
- The old repos are archived and nothing in the cluster, AWS, Backstage, Renovate or `local-agents` config points
  at them.
- Workspace `CLAUDE.md`, `.github/profile/README.md` and the moved docs describe the new layout.

## Status

| Wave | State |
|---|---|
| A | done: `helm-charts` (helm-charts#15) |
| B | done 2026-12-22: `gitops.headlamp` decommissioned (Radar replaced Headlamp) and archived; `gitops.cnpg` imported (core-addons#109), Applications `cnpg-system` and `cnpg-barman-cloud-plugin` adopted by `gitops.core-addons` (cnpg#38, cnpg#39, core-addons#125) with no new pods, `gitops.cnpg` archived |
| C | replaced instead of moved, 2026-12-22: kagent's three agents moved to the ops-agent (`app.matrix-agent`); kagent Applications pruned; leftovers removed (ai-core-addons#71, core-addons#127, monitoring#59, app.matrix-agent#30, app.backstage#36); history in `app.matrix-agent` `ops-agent/docs/kagent-history.md`; `gitops.kagent` deleted by the owner |
| D | done 2026-12-23: `app.agents` built from the four repos with their history (`git filter-repo`); render diff 0 for all six Applications; cutover by `Prune=false` on the old Applications, then adoption by the `app.agents` parent (gitops.matrix#19/#20, gitops.n8n#35/#36, app.matrix-agent#31/#32, app.agents#2) with no new pods; old repos archived (local-agents#18). `app-matrix-agent` AppProject and ECR entry removed in live-infra |
| E | done 2026-12-22: every page moved or obsolete ([legacy-docs-inventory.md](legacy-docs-inventory.md)); leftovers fixed (iac.homelab-live-infra#102, gitops.core-addons#126); Backstage component removed and `docs.cmoreira-dev.github.io` archived (docs.cmoreira-dev.github.io#43); deleting it is the owner's call |

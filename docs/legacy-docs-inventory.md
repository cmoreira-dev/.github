# Inventário do repo de documentação legado

Destino de cada página do `docs.cmoreira-dev.github.io` (privado, pasta local `documentation/docs.cmoreira-dev`),
para o poder arquivar. Feito em 2026-11-29 sobre `origin/main` (`e038826`). Cada página existe em PT (`x.md`) e EN
(`x.en.md`); conta-se o par como uma página. Total: 38 páginas.

Estados:

- **migrada**: o repo dono já tem o equivalente no `docs/` (mesma estrutura, normalmente com conteúdo mais recente);
- **movida agora**: faltava ou estava desatualizada, com PR aberto no repo dono;
- **obsoleta**: descreve algo desativado ou só fazia sentido no site legado; não vai para lado nenhum.

Resumo: 31 migradas, 3 movidas agora, 4 obsoletas.

## Páginas

Caminhos relativos a `docs/docs/` no repo legado.

| Página | Estado | Destino |
|---|---|---|
| `index` | obsoleta | página inicial do site legado; o mapa vive no `CLAUDE.md` do workspace e no site público |
| `repos` | migrada | `gitops.core-addons` `docs/conventions/repos.md` |
| `argocd` | migrada | `gitops.core-addons` `docs/argocd.md` |
| `architecture/index` | migrada | `iac.homelab-live-infra` `docs/architecture/index.md` |
| `architecture/cluster` | migrada | `iac.homelab-live-infra` `docs/architecture/cluster.md` (ver pendências) |
| `architecture/networking` | migrada | `iac.homelab-live-infra` `docs/architecture/networking.md`; a última mudança do legado (#39, Sara em `sara.cmoreira.dev`) entra em [iac.homelab-live-infra#85](https://github.com/cmoreira-dev/iac.homelab-live-infra/pull/85) |
| `architecture/secrets` | migrada | `iac.homelab-live-infra` `docs/architecture/secrets.md`; a secção de autenticação humana (ainda Entra) é corrigida em [#85](https://github.com/cmoreira-dev/iac.homelab-live-infra/pull/85) |
| `architecture/auth` | movida agora | a página descrevia o Entra ID; reescrita para o Google Workspace (ADR 0002) em `iac.homelab-live-infra` `docs/architecture/auth.md`, [#85](https://github.com/cmoreira-dev/iac.homelab-live-infra/pull/85) |
| `iac/tiers` | migrada | `iac.homelab-live-infra` `docs/iac/tiers.md` |
| `iac/terragrunt` | migrada | `iac.homelab-live-infra` `docs/iac/terragrunt.md` |
| `iac/modules` | migrada | `iac.homelab-live-infra` `docs/iac/modules.md` |
| `iac/bootstrap` | migrada | identidades do pipeline em `iac.homelab-live-infra` `docs/iac/terragrunt.md`, `docs/iac/cluster.md` e `docs/runbooks/`; a parte do runner `rasp-ansible` e do k3s é obsoleta (runner desativado, `homelab-bootsrap-k3s` arquivado) |
| `gitops/pattern` | migrada | `gitops.core-addons` `docs/gitops/pattern.md` |
| `gitops/addons` | migrada | `gitops.core-addons` `docs/gitops/addons.md` |
| `gitops/renovate` | migrada | `gitops.core-addons` `docs/gitops/renovate.md` |
| `gitops/template` | obsoleta | `gitops.template` arquivado em 2026-11-28; o golden path do Backstage cria `app.<nome>` (ver pendências) |
| `gitops/burrito` | obsoleta | Burrito retirado em 2026-10-22; o Nível 2 é o workflow `terraform-gitops` (`docs/terraform-gitops.md` deste repo) |
| `gitops/backstage` | migrada | `app.backstage` `gitops/docs/backstage.md` |
| `gitops/backups` | movida agora | `gitops.cnpg` `docs/backups.md`, [gitops.cnpg#34](https://github.com/cmoreira-dev/gitops.cnpg/pull/34) (bases agora nos repos das apps, alertas já existem) |
| `kubernetes/generic-app-chart` | migrada | `gitops.core-addons` `docs/gitops/generic-app-chart.md` e `gitops.generic-app-chart` `docs/` |
| `cicd/build-registry` | migrada | `gitops.core-addons` `docs/cicd/build-registry.md` |
| `cicd/deploy-flow` | migrada | `gitops.core-addons` `docs/cicd/deploy-flow.md` |
| `conventions/ai-workflow` | migrada | `gitops.core-addons` `docs/conventions/ai-workflow.md` |
| `conventions/local-agents` | migrada | `local-agents` `docs/design.md` |
| `conventions/docs-maintenance` | obsoleta | descrevia como publicar o site legado; a regra atual está no `CLAUDE.md` do workspace (secção 1) e no `CLAUDE.md` do site público |
| `apps/n8n` | movida agora | `gitops.n8n` `docs/index.md` já cobria quase tudo (e mais atual); a tabela de configuração entra em [gitops.n8n#23](https://github.com/cmoreira-dev/gitops.n8n/pull/23) |
| `apps/sara` | migrada | `app.sara` `api/docs/overview.md` |
| `apps/sara-api` | migrada | `app.sara` `api/docs/api.md` |
| `apps/sara-ui` | migrada | `app.sara` `ui/docs/ui.md` |
| `apps/sara-backlog` | migrada | `app.sara` `api/docs/product/backlog.md` |
| `apps/teupadel` | migrada | `app.teupadel` `api/docs/overview.md` |
| `apps/teupadel-api` | migrada | `app.teupadel` `api/docs/api.md` |
| `apps/teupadel-ui` | migrada | `app.teupadel` `ui/docs/ui.md` |
| `apps/teupadel-processor` | migrada | `app.teupadel` `processor/docs/processor.md` |
| `products/teupadel-backlog` | migrada | `app.teupadel` `api/docs/product/backlog.md` |
| `products/teupadel-roadmap` | migrada | `app.teupadel` `api/docs/product/roadmap.md` |
| `products/teupadel-brand` | migrada | `app.teupadel` `api/docs/product/brand.md` |
| `products/teupadel-email-ses` | migrada | `app.teupadel` `api/docs/product/email.md` |

Os outros arquivos do repo (`mkdocs.yml`, `requirements.txt`, `renovate.json`, `.github/workflows/deploy-docs.yml`,
`README.md`, `CNAME`, `docs/CNAME`) são do site e morrem com ele. O `catalog-info.yaml` regista o componente `docs`
no Backstage.

## Alterações locais por commitar

O clone local está no branch `docs/account-redesign` com alterações não commitadas em `conventions/local-agents`,
`products/teupadel-backlog`, `products/teupadel-roadmap` e `repos` (PT e EN). Todas já estão nos repos donos
(`local-agents` `docs/design.md`, `app.teupadel` `api/docs/product/`, `gitops.core-addons` `docs/conventions/repos.md`),
em versão igual ou mais recente. Não precisam de ser commitadas no repo legado.

## Pendências

- Rever e fazer merge dos três PRs acima (o do `iac.homelab-live-infra` só com o teu OK: o merge dispara o workflow
  de apply, mesmo sem units alteradas).
- Podridão encontrada nos repos donos (não é bloqueio para arquivar): `iac.homelab-live-infra`
  `docs/architecture/cluster.md` ainda descreve o bootstrap por Ansible/k3s; `gitops.core-addons`
  `docs/gitops/template.md` descreve o `gitops.template` arquivado.
- Passos manuais de admin, para ti: descartar o branch local, apagar o `CNAME` (ou deixá-lo morrer com o arquivo),
  arquivar o repo no GitHub, tirar o componente `docs` do catálogo do Backstage se ele não sumir sozinho, e apagar
  do `CLAUDE.md` do workspace as referências ao repo legado (secção 1, passo 2 e mapa de pilares; secção 2).

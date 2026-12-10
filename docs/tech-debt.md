# Dívida técnica da org

Itens que não pertencem a um repo só. Cada repo tem o seu `docs/tech-debt.md` (ou backlog) para o resto.

## Rulesets dos `app.*` deixam os admins passar (2026-11-29)

`app-repos-main` e `app-convert-to-3d-main` exigem PR, aprovação do code owner e `ci-ok`, com bypass para
`OrganizationAdmin`. Os dois membros da org são admins e o argocd-image-updater escreve com o token pessoal de um admin,
por isso o ruleset protege contra tokens de automação e enganos, não contra um admin. O controlo forte é a política de
admissão `argocd-project-guard` (iac.homelab-live-infra `cluster/argocd`).

**Saída:** dar ao image-updater uma identidade própria (GitHub App ou utilizador de máquina, só com escrita em
`gitops/`) e pô-la no bypass; depois tirar o bypass amplo dos admins (ou deixá-lo só em `pull_request`).

**Estado (2026-11-29):** a identidade própria existe: GitHub App `image-updater-cmoreira-dev` (App ID 5979994,
instalada em todos os repos com Contents read/write + Metadata read; a chave privada está no SSM
`/homelab/argocd-image-updater/github-app-private-key`). O write-back passa para ela em gitops.core-addons
(`ImageUpdater` → Secret `argocd-image-updater-github-app`); o Secret do token pessoal fica como rollback. Falta:

1. Antes do merge do PR do core-addons: pôr a App (`actor_type: Integration`, `actor_id: 5979994`,
   `bypass_mode: always`) no bypass dos dois rulesets, mantendo o dos admins.
2. Verificar um write-back feito pela App (push em `main` de um `app.*` com ator `image-updater-cmoreira-dev[bot]`).
3. Passar `OrganizationAdmin` para `bypass_mode: pull_request`, apagar o `ExternalSecret` do token pessoal e os
   parâmetros `/homelab/argocd-image-updater/git-{username,token}`, e revogar o token no GitHub.

Resto: a App escreve em qualquer caminho dos repos (o GitHub não limita uma App a `gitops/`); o limite a `gitops/`
continua a ser só o que o image-updater faz, e o `argocd-project-guard` continua a ser o controlo forte.

## Criação de repos aberta aos membros (2026-11-28)

Os membros podem criar repos. Com os dois membros admins, restringir a owners muda pouco hoje, mas passa a importar com
o primeiro membro não-admin: um repo `app.*` novo é descoberto pelo `app-repos` (o `argocd-project-guard` e os
AppProjects limitam o que ele consegue fazer, mas não o impedem de existir).

**Saída:** "Repository creation" só para owners nas definições da org, antes de entrar alguém não-admin.

## Repo de documentação legado ainda vivo (2026-11-29)

`docs.cmoreira-dev.github.io` (privado, pasta local `documentation/docs.cmoreira-dev`) guarda as páginas detalhadas
antigas enquanto o conteúdo vai para o `docs/` de cada repo. O GitHub Pages já não está ativo, mas o `CNAME` ainda
aponta para o domínio do site público.

**Progresso (2026-11-29):** inventário página a página em [legacy-docs-inventory.md](legacy-docs-inventory.md).
Das 38 páginas, 31 já estavam nos repos donos, 4 são obsoletas (Burrito, `gitops.template`, a página inicial e a
manutenção do site legado) e 3 foram movidas agora, com PR aberto: `gitops.cnpg#34` (backups),
`iac.homelab-live-infra#85` (autenticação no Google e correções de Entra/Sara) e `gitops.n8n#23` (configuração). As
alterações locais por commitar no clone legado já estão nos repos donos.

**Falta:** merge desses três PRs; depois, à mão (admin): descartar o clone local, arquivar o repo, apagar o `CNAME`,
tirar o componente `docs` do Backstage e as referências ao repo legado no `CLAUDE.md` do workspace.

**Saída:** acabar a mudança das páginas para os repos donos e arquivar o repo.

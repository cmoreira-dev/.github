# ai-review: automated review and auto-merge

Pull requests are reviewed by Claude, acting as a GitHub App, and merge on their own when the review and CI pass.
No extra GitHub accounts: GitHub Apps do not take a paid seat.

## How it works

```
PR opened / pushed ──► ai-review (reviewer App)
                         ├─ protected path or diff too large ─► check fails: a human decides
                         └─ Claude verdict ─► review (APPROVE / REQUEST_CHANGES) + check `ai-review`
                                               │
                        auto-merge (merger App)◄┘ check passed and no `hold` label
                         └─ `gh pr merge --auto` ─► GitHub merges once every required check is green
```

| Piece | Where |
|---|---|
| Reusable workflow | `.github/workflows/ai-review.yml` (this repo) |
| Review script | `scripts/ai_review.py`, pinned SDK in `scripts/ai_review.requirements.txt` |
| Caller for each repo | `workflow-templates/ai-review.yml` (copy to `.github/workflows/ai-review.yml`) |

- **Two identities, two Apps.** The reviewer App posts the check and the review; it cannot write code. The merger
  App only turns on auto-merge; the merge itself still waits for every rule of the ruleset. GitHub does not let an
  identity approve its own pull request, so pull requests opened by people or agents (with a personal token) and
  Renovate are all reviewed by a different identity.
- **The gate is a check, not an approval.** CODEOWNERS only takes users and teams, so an App can never give a
  code-owner approval. The ruleset requires the `ai-review` check instead, pinned to the reviewer App, so no other
  workflow or token can post a passing `ai-review`.
- **The decision is bounded in code.** Protected paths and diffs over 200 000 characters fail the check before any
  model call, and a blocker or major finding turns an approval into a change request whatever the verdict says.
- **Only branches of the repo, only the reviewed commit.** Pull requests from forks fail to a human and never auto-merge. The diff and file list come from `compare/<base>...<head sha>`, so they match the commit the check is attached to, and auto-merge is turned on with `--match-head-commit`.
- **The pull request cannot change its own review.** The caller uses `pull_request_target`, so the workflow and the
  script come from the base branch and this repo's `main`. Nothing checks out or runs the pull request's code: the
  diff reaches the model only as text, and the prompt treats it as untrusted.
- **Every new push needs a new review.** The check is per head commit, so a push after an approval leaves the
  required check missing until the new review passes.

### Protected paths (always a human)

Default list (input `human-paths`, Python `fnmatch` on the lowercased path, where `*` also matches `/`):
`.github/*`, `*/.github/*` (workflows inside templates or skeletons), `codeowners`, `*/codeowners`, `renovate.json`, `claude.md`, `*/claude.md`, `agents.md`, `*/agents.md`, `.agents/*`, `*/.agents/*`, `.claude/*`, `*/.claude/*` (they steer the reviewer and every agent), `iac/*` (Terraform applies on merge), `*rbac*`,
`*clusterrole*`. A repo can pass its own list in the caller, and the patterns of its `.agents/protected-paths.txt` on
the default branch are always added; if that file cannot be read (other than missing), the check fails to a
human (see [ai-native-repos.md](ai-native-repos.md)).

A failed `ai-review` means "a human decides": an org admin merges through the ruleset bypass after reading the
pull request. Add the label `hold` to keep an approved pull request from merging (it turns auto-merge off);
removing it turns auto-merge back on if the check passed.

### Rollout

Every non-archived repo of the org runs ai-review with auto-merge (2026-11-29). To make a repo review-only, pass
`auto-merge: false` in its caller.

**`iac.homelab-live-infra` runs with auto-merge by the owner's decision** (live-infra PR #87): an approved pull
request merges and `apply.yml` applies it on every push to `main`, and the `iac-apply` environment has no
protection rule, so the ai-review approval is the only gate before an apply. Protected paths and the `hold` label
still stop it. The compensating control, if this ever needs a human again, is a required reviewer on the
`iac-apply` environment (or `auto-merge: false` in the caller).

The workflow-only rollout pull requests were merged with `[skip ci]` in the commit subject so they did not rebuild
images or run applies (a `.github/` change makes `app-changes` run every job). That was for those rollout merges
only; it is not a way to skip required checks.

The `.github` repo runs it from `.github/workflows/ai-review-self.yml` (`ai-review.yml` there is the reusable
workflow itself) and adds `scripts/*` and `workflow-templates/*` to its protected paths, so the reviewer can never
approve a change to itself.

### Repo conventions

The reviewer reads the repo's `AGENTS.md` from the default branch (not the pull request's base, which the author
may own), plus `CLAUDE.md` when it is more than the `@AGENTS.md` pointer, and holds the change to them. Both are
protected paths, so a pull request cannot change the conventions it is judged by.

## Setup

### 1. Create the two GitHub Apps (org owner, once)

Org settings → Developer settings → GitHub Apps → New GitHub App. For both: no webhook (untick Active),
"Only on this account", then generate a private key and install the App on **All repositories**.

| App | Repository permissions |
|---|---|
| `ai-reviewer-cmoreira-dev` | Checks: read and write · Pull requests: read and write · Contents: read · Metadata: read |
| `ai-merger-cmoreira-dev` | Contents: read and write · Pull requests: read and write · Checks: read · Metadata: read |

### 2. Org variables and secrets (Settings → Secrets and variables → Actions)

| Name | Kind | Value |
|---|---|---|
| `AI_REVIEWER_CLIENT_ID` | variable | the reviewer App's Client ID |
| `AI_REVIEWER_LOGIN` | variable | `ai-reviewer-cmoreira-dev[bot]` |
| `AI_MERGER_CLIENT_ID` | variable | the merger App's Client ID |
| `AI_REVIEWER_PRIVATE_KEY` | secret | the reviewer App's private key (.pem contents) |
| `AI_MERGER_PRIVATE_KEY` | secret | the merger App's private key |
| `ANTHROPIC_API_KEY` | secret | API key for the review (model `claude-opus-5-5`, effort `high`) |

### 3. Per repo

1. Copy `workflow-templates/ai-review.yml` to `.github/workflows/ai-review.yml` (Actions → New workflow shows it
   under "By cmoreira-dev"). Because of `pull_request_target`, it only runs once it is on `main`.
2. Settings → General → "Allow auto-merge" on.

### 4. Rulesets: no change needed

The `app-repos-main` ruleset requires a code-owner approval, and each `app.*` repo's CODEOWNERS owns only
`/gitops/argocd/`, `/.github/` and `/iac/`. Those paths are also ai-review protected paths, so the two rules fit:
owned paths wait for the owner, everything else merges on the ai-review approval and `ci-ok`. The pilot
(`app.sara` #11-#13, 2026-11-29) merged a docs change automatically, sent a `.github/` change to a human, and held a
pull request with `hold` until the label was removed.

Optional, not enabled: require the `ai-review` check itself (`{"context": "ai-review", "integration_id":
5979951}` in `required_status_checks`), so nothing outside the owned paths merges without the reviewer's approval.
The cost is that protected-path pull requests fail the check and always need the admin bypass.

## Known limits and follow-ups

- **Secrets reach any same-repo workflow.** The App keys and the API key are org secrets, readable by a
  `pull_request` workflow that a branch adds. Today this matches the threat model (authors are admins or agents with
  an admin token, who could bypass the ruleset anyway). When authors get their own non-admin identity, move the keys
  to a per-repo environment limited to `main`.
- **`.github` main has no ruleset.** It holds the reusable workflow every repo runs with the App keys (`@main`).
  Add a ruleset requiring a pull request there, or pin callers to a SHA.
- **The admin bypass stays.** Humans merge failed reviews through it. Once the image-updater has its own App
  (`docs/tech-debt.md`), narrow the admin bypass to pull requests only.
- **The Backstage `new-app` template** should render the caller workflow so new repos start with it.
- **Cost** is one Opus call per push to an open pull request; the step summary of each run and the Claude Console
  show usage.

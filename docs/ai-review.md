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
`.github/*`, `codeowners`, `*/codeowners`, `renovate.json`, `iac/*` (Terraform applies on merge), `*rbac*`,
`*clusterrole*`. A repo can pass its own list.

A failed `ai-review` means "a human decides": an org admin merges through the ruleset bypass after reading the
pull request. Add the label `hold` to keep an approved pull request from merging (it turns auto-merge off);
removing it turns auto-merge back on if the check passed.

### Where not to use it

Not in `iac.homelab-live-infra` or any repo whose merge applies infrastructure: merging there stays a human
decision (workspace `CLAUDE.md`, guardrails). Start with the `app.*` and `gitops.*` repos.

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

### 4. Ruleset (after a pilot repo has shown passing and failing reviews)

In `app-repos-main` (and later the other rulesets): drop the code-owner approval and require the check from the
reviewer App. `<APP_ID>` is the reviewer App's numeric App ID (not the Client ID).

```sh
gh api orgs/cmoreira-dev/rulesets/28304369 > /tmp/rs.json
jq --argjson app <APP_ID> '
  {name, target, enforcement, conditions, bypass_actors,
   rules: (.rules | map(
     if .type == "pull_request" then
       .parameters.require_code_owner_review = false
       | .parameters.require_extra_approval_for_unattributed_changes = false
       | .parameters.required_approving_review_count = 0
     elif .type == "required_status_checks" then
       .parameters.required_status_checks += [{"context": "ai-review", "integration_id": $app}]
     else . end))}' /tmp/rs.json > /tmp/rs-new.json
gh api -X PUT orgs/cmoreira-dev/rulesets/28304369 --input /tmp/rs-new.json
```

Every repo under the ruleset needs the caller workflow before this step, or its pull requests wait for an
`ai-review` check that never comes.

## Known limits and follow-ups

- **Secrets reach any same-repo workflow.** The App keys and the API key are org secrets, readable by a
  `pull_request` workflow that a branch adds. Today this matches the threat model (authors are admins or agents with
  an admin token, who could bypass the ruleset anyway). When authors get their own non-admin identity, move the keys
  to a per-repo environment limited to `main`.
- **The admin bypass stays.** Humans merge failed reviews through it. Once the image-updater has its own App
  (`docs/tech-debt.md`), narrow the admin bypass to pull requests only.
- **The Backstage `new-app` template** should render the caller workflow so new repos start with it.
- **Cost** is one Opus call per push to an open pull request; the step summary of each run and the Claude Console
  show usage.

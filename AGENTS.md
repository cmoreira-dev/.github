# .github: org profile, reusable workflows and shared agent kit

The org-level repo of `cmoreira-dev`. It holds the public org profile, the reusable GitHub Actions workflows every
other repo calls (`uses: cmoreira-dev/.github/.github/workflows/<name>.yml@main`), the workflow templates offered
under "By cmoreira-dev", and the shared kit of the AI-native repo layout. It is PUBLIC: never add internal hostnames,
IPs, account IDs, secret paths or private roadmap here.

## Map

| Path | What |
|---|---|
| `profile/readme.md` | public org profile; update it when a repo is added or removed |
| `.github/workflows/ai-review.yml`, `scripts/ai_review.py` | reusable automated review and auto-merge ([docs/ai-review.md](docs/ai-review.md)) |
| `.github/workflows/agent-guard.yml`, `scripts/agent_guard.py` | reusable protected-paths and layout gate ([docs/ai-native-repos.md](docs/ai-native-repos.md)) |
| `.github/workflows/app-*.yml` | reusable CI of the `app.*` monorepos (`ci-ok` gate) ([docs/app-repos.md](docs/app-repos.md)) |
| `.github/workflows/build-push-ecr.yml` | reusable image build and push to ECR with OIDC |
| `.github/workflows/terraform-gitops.yml` | reusable Tier 2 plan on PR, apply on merge ([docs/terraform-gitops.md](docs/terraform-gitops.md)) |
| `.github/workflows/*-self.yml` | this repo's own callers (the reusable files cannot call themselves by name) |
| `workflow-templates/` | callers copied into each repo |
| `agents-kit/`, `scripts/agents-kit-sync.sh` | canonical shared skills and pointer files for every repo |
| `docs/` | org-wide docs, tech debt, migration plans |

## Gates

```bash
python3 -m py_compile scripts/*.py
python3 -m unittest discover -s tests -v
python3 scripts/agent_guard.py layout .
```

CI runs the same in `.github/workflows/ci.yml`. A change to a reusable workflow reaches every repo on merge (callers
pin `@main`): read every caller's inputs before changing an input or a job name, and keep required check names
(`ai-review`, `ci-ok / ci-ok`) stable, because rulesets match them.

## Conventions

- Pin third-party actions to a full commit SHA with the version in a comment, as the existing workflows do.
- `pull_request_target` workflows never check out or run the pull request's code.
- Untrusted event fields (titles, bodies, branch names) reach `run:` only through `env:`.
- Shared skills change in `agents-kit/` first, then `scripts/agents-kit-sync.sh <repo dir>` in each repo.
- Code, comments, commit messages and these docs are in English.

## Guardrails

- `.agents/protected-paths.txt` lists what needs a human: everything here that runs in, or steers, every other repo.
  ai-review never approves a change to itself (`ai-review-self.yml`), and `agent-guard` fails on those paths.
- Never weaken a gate to make a pull request pass; never add a secret to a workflow input.
- Adding or removing a repo of the org: update `profile/readme.md`.

## Docs and memory

- [docs/PRODUCT.md](docs/PRODUCT.md): what this repo is for and who uses it.
- [docs/adr/](docs/adr/): decisions. [docs/LOG.md](docs/LOG.md): what shipped and how it was checked.
- [specs/](specs/): feature specs. [evals/](evals/README.md): how the review prompt and gates are tested.
- Skills: `.agents/skills/` (`write-spec`, `start-task`, `finish-task`).

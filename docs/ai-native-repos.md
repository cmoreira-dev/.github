# AI-native repos: one source of truth for every agent

Every active repo of the org follows the same layout, so any agent (Claude Code, Copilot, Codex, a local model)
finds the same brief, the same workflows and the same guardrails. Everything tool-specific is a pointer or a
symlink. Five layers:

| Layer | Files | Purpose |
|---|---|---|
| Instructions | `AGENTS.md`, `CLAUDE.md` (`@AGENTS.md`), `.github/copilot-instructions.md` | the one brief every agent reads |
| Specs | `specs/NNNN-slug/{requirements,design,tasks}.md` | what and why, how and what was rejected, small steps |
| Skills | `.agents/skills/{write-spec,start-task,finish-task}/SKILL.md`, `.claude/skills -> ../.agents/skills` | workflows any agent can run |
| Guardrails | `.github/CODEOWNERS`, `.github/workflows/ci.yml`, `.github/workflows/agent-guard.yml`, `.agents/protected-paths.txt`, `evals/` | a human signs off on risky paths; gates run in CI |
| Memory | `docs/PRODUCT.md`, `docs/adr/NNNN-*.md`, `docs/LOG.md` | what we build and for whom, why, what shipped and how it was checked |

```
<repo>/
├── AGENTS.md                         # the one brief every agent reads
├── CLAUDE.md                         # one line: @AGENTS.md
├── .github/
│   ├── copilot-instructions.md       # points at AGENTS.md
│   ├── CODEOWNERS                    # a human signs off on risky paths
│   └── workflows/
│       ├── ci.yml                    # the gates of AGENTS.md
│       └── agent-guard.yml           # fails PRs that touch protected paths; checks this layout
├── .agents/
│   ├── skills/{write-spec,start-task,finish-task}/SKILL.md
│   └── protected-paths.txt           # deploy, CI, infra, auth, secrets, migrations
├── .claude/skills -> ../.agents/skills
├── specs/NNNN-feature/{requirements,design,tasks}.md
├── docs/{PRODUCT.md, adr/NNNN-*.md, LOG.md}
└── evals/                            # prompts are code, so test them
```

Monorepos (`app.*`) keep a nested `AGENTS.md` per folder (`api/`, `ui/`, ...) when that folder has its own
commands and gotchas, with a `CLAUDE.md` pointer beside it. Docs that already live in `docs/` stay there; the three
memory files are added next to them.

## What each piece does

- **`AGENTS.md`** follows one outline: purpose, map, gates (the exact commands, the same ones `ci.yml` runs),
  conventions, guardrails, where the docs are. Keep it to what an agent needs live; reference material lives in
  `docs/`. It is a protected path: ai-review reads it from the default branch as the repo's conventions.
- **Skills** are shared and identical in every repo; canonical copies live in [`agents-kit/`](../agents-kit/)
  and `scripts/agents-kit-sync.sh <repo dir>` copies them. Change them here first, then sync.
- **`.agents/protected-paths.txt`**: one Python `fnmatch` pattern per line on the lowercased path (`*` also matches
  `/`), `#` comments. Both gates use it:
  - `agent-guard` (reusable workflow [`agent-guard.yml`](../.github/workflows/agent-guard.yml), script
    [`scripts/agent_guard.py`](../scripts/agent_guard.py)) fails a pull request that touches a pattern. It reads the
    list from the pull request's base commit, so a pull request cannot loosen its own gate.
  - ai-review adds the list (from the default branch) to its human-only paths, so it never approves or auto-merges
    such a pull request ([ai-review.md](ai-review.md)).
  A failed `agent-guard` means a human signs off: an owner merges after reading the pull request.
- **`CODEOWNERS`** names the owner on the same risky paths. In `app.*` repos the org ruleset requires a code-owner
  approval for them; elsewhere it requests the owner's review.
- **`ci.yml`** runs the gates of `AGENTS.md` on every pull request (typecheck, lint, tests, renders, `fmt`/`validate`).
  `app.*` repos keep the org `app-ci` gate (`ci-ok`).
- **`agent-guard` layout job** is the eval of the agent setup itself: it fails when `CLAUDE.md` stops being a
  pointer, a skill loses its frontmatter, the symlink breaks, or a memory file disappears. Run it locally with
  `python3 scripts/agent_guard.py layout <repo dir>`.
- **`evals/`** holds evaluations for the prompts a repo ships (agent prompts, review prompts, model instructions).
  A repo without prompts says so in `evals/README.md`.
- **`docs/LOG.md`**: newest first; each entry has the date, what shipped, how it was checked, and the pull request.
  The `finish-task` skill appends it.

## Adopting it in a repo

1. Move the existing `CLAUDE.md` into `AGENTS.md` (`git mv CLAUDE.md AGENTS.md`, per folder too); the sync refuses
   to run over a `CLAUDE.md` with content.
2. `scripts/agents-kit-sync.sh <repo dir>` (shared files, `CLAUDE.md` pointer, symlink, guard caller).
3. Write `.agents/protected-paths.txt`, `CODEOWNERS`, `ci.yml`, `docs/PRODUCT.md`, `docs/LOG.md`, the first ADR and
   `evals/README.md`.
4. `python3 scripts/agent_guard.py layout <repo dir>` must pass.

The rollout pull requests touch `CLAUDE.md`, `.github/` and `.agents/`, so ai-review sends them to a human. The
`agent-guard` protected check passes on them because the base commit has no list yet.

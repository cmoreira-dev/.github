# agents-kit

Canonical copies of the files every cmoreira-dev repo shares in the AI-native layout
([docs/ai-native-repos.md](../docs/ai-native-repos.md)). `scripts/agents-kit-sync.sh <repo dir>` copies them into a
repo; it overwrites only the shared files below and creates the repo-specific ones as stubs when they are missing.

| Kit file | Goes to | Shared or per repo |
|---|---|---|
| `CLAUDE.md` | `CLAUDE.md` | shared (one line: `@AGENTS.md`) |
| `github/copilot-instructions.md` | `.github/copilot-instructions.md` | shared |
| `skills/*/SKILL.md` | `.agents/skills/*/SKILL.md` | shared |
| (symlink) | `.claude/skills -> ../.agents/skills` | shared |
| `../workflow-templates/agent-guard.yml` | `.github/workflows/agent-guard.yml` | shared |
| `specs/README.md` | `specs/README.md` | shared |

Per repo, written by hand: `AGENTS.md`, `.agents/protected-paths.txt`, `.github/CODEOWNERS`,
`.github/workflows/ci.yml`, `docs/PRODUCT.md`, `docs/adr/`, `docs/LOG.md`, `evals/`.

Change a shared skill here first, then sync it to the repos; a skill edited in one repo only drifts.

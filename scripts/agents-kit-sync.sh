#!/usr/bin/env bash
# Copy the shared AI-native layout files (agents-kit/) into a repo checkout. See agents-kit/README.md.
# Usage: scripts/agents-kit-sync.sh <repo dir>
set -euo pipefail
kit="$(cd "$(dirname "$0")/../agents-kit" && pwd)"
templates="$(cd "$(dirname "$0")/../workflow-templates" && pwd)"
repo="${1:?usage: agents-kit-sync.sh <repo dir>}"
cd "$repo"

install -d .github/workflows .agents/skills specs docs/adr evals
# Never overwrite real instructions: move them first (git mv CLAUDE.md AGENTS.md), then sync.
if [ -f CLAUDE.md ] && [ ! -f AGENTS.md ] && [ "$(tr -d '[:space:]' < CLAUDE.md)" != "@AGENTS.md" ]; then
  echo "CLAUDE.md has content and there is no AGENTS.md: run 'git mv CLAUDE.md AGENTS.md' first, then sync." >&2
  exit 1
fi
cp "$kit/CLAUDE.md" CLAUDE.md
cp "$kit/github/copilot-instructions.md" .github/copilot-instructions.md
# The .github repo holds the reusable workflow under the same name: never overwrite a reusable workflow.
if ! grep -q 'workflow_call' .github/workflows/agent-guard.yml 2>/dev/null; then
  cp "$templates/agent-guard.yml" .github/workflows/agent-guard.yml
fi
cp "$kit/specs/README.md" specs/README.md
for skill in "$kit"/skills/*/; do
  name="$(basename "$skill")"
  install -d ".agents/skills/$name"
  cp "$skill/SKILL.md" ".agents/skills/$name/SKILL.md"
done
install -d .claude
if [ ! -L .claude/skills ]; then
  rm -rf .claude/skills
  ln -s ../.agents/skills .claude/skills
fi
[ -f .agents/protected-paths.txt ] || printf '# One fnmatch pattern per line (lowercased path, `*` also matches `/`).\n' > .agents/protected-paths.txt
echo "synced agents-kit into $repo"

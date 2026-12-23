# Log

What shipped and how it was checked, newest first. The `finish-task` skill adds an entry per change.

## 2026-12-23: kagent docs links

- **Shipped:** Profile: drop the deleted `gitops.kagent` row; `app.matrix-agent` lists `ops-agent/`.
- **Checked:** docs only; links resolve once app.matrix-agent#30 merges.

## 2026-12-22: AI-native repo layout and agent-guard

- **Shipped:** the shared kit (`agents-kit/`, `scripts/agents-kit-sync.sh`), the reusable `agent-guard` workflow and
  `scripts/agent_guard.py`, the `agent-guard` workflow template; ai-review now reads `AGENTS.md` and each repo's
  `.agents/protected-paths.txt`, and protects `AGENTS.md`, `.agents/` and `.claude/`; this repo adopted the layout
  (ADR 0001).
- **Checked:** `python3 -m unittest discover -s tests` (layout check and patterns), `python3 scripts/agent_guard.py
  layout .`, `py_compile` of the scripts; first run of `agent-guard` and `ci` on the pull request.

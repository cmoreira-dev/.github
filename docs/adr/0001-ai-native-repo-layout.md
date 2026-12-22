# 1. One AI-native layout for every repo

- **Status:** accepted
- **Date:** 2026-12-22

## Context

Agents of several vendors work in the org's repos. Instructions lived in `CLAUDE.md` files of uneven shape (some
repos had none), specs and decisions were scattered, and the only guardrail was ai-review's built-in list of
protected paths. Each tool reads its own file name, so instructions either drifted between copies or reached only
one tool.

## Decision

Every active repo follows one layout ([ai-native-repos.md](../ai-native-repos.md)) in five layers: instructions
(`AGENTS.md`, with `CLAUDE.md` and `copilot-instructions.md` as pointers), specs (`specs/NNNN-*/`), skills
(`.agents/skills/`, symlinked to `.claude/skills`), guardrails (`CODEOWNERS`, `ci.yml`, `agent-guard.yml`,
`.agents/protected-paths.txt`, `evals/`) and memory (`docs/PRODUCT.md`, `docs/adr/`, `docs/LOG.md`).

- The shared parts live once here (`agents-kit/`, reusable `agent-guard.yml`) and are copied, not edited per repo.
- `.agents/protected-paths.txt` is the single list of risky paths: `agent-guard` fails on it (read from the base
  commit) and ai-review adds it to its human-only paths (read from the default branch).
- ai-review reads `AGENTS.md` as the repo's conventions.

## Consequences

- One brief per repo; tool-specific files never carry content, so they cannot drift.
- Changes to `AGENTS.md`, `.agents/` and `.claude/` always need a human, like `CLAUDE.md` before.
- The `agent-guard` layout job fails a pull request that breaks the layout, which keeps it from rotting.
- Rolling it out touches protected paths in every repo, so each rollout pull request is merged by an owner.

## Alternatives rejected

- **Keep `CLAUDE.md` as the source and point the others at it:** ties the shared brief to one vendor's file name;
  `AGENTS.md` is the name most tools read.
- **A required ruleset check for `agent-guard`:** every protected-path pull request would then need the admin
  bypass, as ai-review already does; the ai-review gate already keeps them from auto-merging.
- **Skills only in this repo, fetched at runtime:** agents read skills from the working tree, so each repo needs
  its own copy; the sync script keeps the copies identical.

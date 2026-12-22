# Evals

Prompts are code, so they are tested. What this repo ships that steers a model, and how it is checked:

| Prompt or gate | Where | Eval |
|---|---|---|
| Layout and protected-path gate (no model) | `scripts/agent_guard.py` | `tests/test_agent_guard.py`, run by `ci.yml` |
| ai-review system prompt and verdict rules | `scripts/ai_review.py` | not automated yet: the pilot pull requests in [docs/ai-review.md](../docs/ai-review.md) are the manual cases |
| Shared skills | `agents-kit/skills/` | the `agent-guard` layout job checks their frontmatter in every repo |

## Next eval to add

`evals/ai-review/`: a handful of recorded diffs (a clean docs change, a leaked secret, a broken Helm value, a prompt
injection in the description) with the expected verdict, replayed against the prompt when it or the model changes.
It calls the model, so it runs on demand (`workflow_dispatch`), not on every pull request.

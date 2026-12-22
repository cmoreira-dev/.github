# Product: the org's shared automation

**What:** the one place that defines how every `cmoreira-dev` repo is built, reviewed and steered: the public org
profile, the reusable GitHub Actions workflows (image build and push, `app.*` CI, Tier 2 Terraform, ai-review,
agent-guard) and the shared kit of the AI-native repo layout (skills, pointers, guard).

**For whom:** the platform owner and the agents (Claude Code, Copilot, Codex, local models) that open pull requests
in the org's repos. Other repos consume it by calling its workflows `@main` and syncing its kit; visitors of the org
page read `profile/readme.md`.

**What good looks like:**
- a repo adopts a workflow by copying a template from `workflow-templates/`, with no per-repo logic;
- a pull request in any repo gets an automated review, its gates, and a human only where it matters;
- every agent finds the same brief (`AGENTS.md`), skills and guardrails in every repo.

**Out of scope:** application code, cluster state and live infrastructure (those live in the `app.*`, `gitops.*` and
`iac.*` repos).

#!/usr/bin/env python3
"""agent-guard: the cheap, model-free gate of the AI-native repo layout (docs/ai-native-repos.md).

Two checks, both run by the reusable workflow .github/workflows/agent-guard.yml:

- protected: fails when the pull request touches a path listed in `.agents/protected-paths.txt`. The list is read
  from the pull request's BASE commit, so a pull request cannot loosen the list it is judged by.
- layout: checks the pull request's tree keeps the layout every agent relies on (the eval of the agent setup):
  AGENTS.md, CLAUDE.md and copilot-instructions.md as pointers, the shared skills, the .claude/skills symlink, the
  specs/docs/evals folders.

Run `python3 agent_guard.py layout <repo dir>` locally to check a checkout. The `protected` check needs GH_TOKEN,
REPO, PR and BASE_SHA in the environment.
"""

from __future__ import annotations

import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path

POINTER = "@AGENTS.md"
SKILLS = ("write-spec", "start-task", "finish-task")
PROTECTED_FILE = ".agents/protected-paths.txt"


def parse_patterns(text: str) -> list[str]:
    """One fnmatch pattern per line, lowercased, `*` also matches `/`; `#` starts a comment."""
    patterns = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip().lower()
        if line:
            patterns.append(line)
    return patterns


def matches(path: str, patterns: list[str]) -> bool:
    # Also match path + "/": a symlink or submodule entry at a protected directory name (`.claude`) has no trailing
    # path, so `.claude/*` alone would miss it.
    candidates = (path.lower(), path.lower() + "/")
    return any(fnmatch.fnmatchcase(c, p) for c in candidates for p in patterns)


def gh(*args: str) -> str:
    return subprocess.run(["gh", "api", *args], check=True, capture_output=True, text=True).stdout


def check_protected() -> int:
    repo, pr, base = os.environ["REPO"], os.environ["PR"], os.environ["BASE_SHA"]
    try:
        text = gh(f"repos/{repo}/contents/{PROTECTED_FILE}?ref={base}", "-H", "Accept: application/vnd.github.raw")
    except subprocess.CalledProcessError as err:
        if "HTTP 404" not in (err.stderr or ""):
            # Fail closed: an outage must not read as "nothing is protected".
            print(f"::error::Could not read {PROTECTED_FILE} from the base commit: {(err.stderr or '').strip()}")
            return 1
        print(f"No {PROTECTED_FILE} on the base commit: nothing is protected yet.")
        return 0
    patterns = parse_patterns(text)
    pages = json.loads(gh(f"repos/{repo}/pulls/{pr}/files?per_page=100", "--paginate", "--slurp"))
    names = set()
    for page in pages:
        for f in page:
            names.add(f["filename"])
            if f.get("previous_filename"):
                names.add(f["previous_filename"])
    hits = sorted(n for n in names if matches(n, patterns))
    if not hits:
        print(f"No protected path touched ({len(names)} files checked against {len(patterns)} patterns).")
        return 0
    print(f"::error::This pull request touches protected paths ({PROTECTED_FILE}); a human must sign off:")
    for h in hits:
        print(f"  - {h}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as out:
            out.write("### Protected paths touched: a human signs off\n\n")
            out.write("".join(f"- `{h}`\n" for h in hits))
    return 1


def is_pointer(path: Path) -> bool:
    return path.is_file() and not path.is_symlink() and path.read_text(encoding="utf-8").strip() == POINTER


def frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            out[key.strip()] = value.strip()
    return out


def check_layout(root: Path) -> int:
    errors: list[str] = []

    agents = root / "AGENTS.md"
    if not agents.is_file() or len(agents.read_text(encoding="utf-8").strip()) < 200:
        errors.append("AGENTS.md is missing or nearly empty: it is the one brief every agent reads.")
    if not is_pointer(root / "CLAUDE.md"):
        errors.append(f"CLAUDE.md must contain exactly one line: {POINTER}")
    copilot = root / ".github/copilot-instructions.md"
    if not copilot.is_file() or "AGENTS.md" not in copilot.read_text(encoding="utf-8"):
        errors.append(".github/copilot-instructions.md must point at AGENTS.md.")
    if not (root / ".github/CODEOWNERS").is_file():
        errors.append(".github/CODEOWNERS is missing: a human signs off on risky paths.")
    if not (root / ".github/workflows/agent-guard.yml").is_file():
        errors.append(".github/workflows/agent-guard.yml is missing.")
    if not (root / ".github/workflows/ci.yml").is_file():
        errors.append(".github/workflows/ci.yml is missing: the gates must run in CI.")

    protected = root / PROTECTED_FILE
    if not protected.is_file() or not parse_patterns(protected.read_text(encoding="utf-8")):
        errors.append(f"{PROTECTED_FILE} is missing or lists no pattern.")

    for skill in SKILLS:
        f = root / ".agents/skills" / skill / "SKILL.md"
        if not f.is_file():
            errors.append(f".agents/skills/{skill}/SKILL.md is missing.")
            continue
        meta = frontmatter(f.read_text(encoding="utf-8"))
        if meta.get("name") != skill or not meta.get("description"):
            errors.append(f".agents/skills/{skill}/SKILL.md needs frontmatter with name: {skill} and a description.")

    link = root / ".claude/skills"
    if not link.is_symlink() or os.readlink(link) != "../.agents/skills":
        errors.append(".claude/skills must be a symlink to ../.agents/skills.")

    for folder in ("specs", "docs/adr", "evals"):
        if not (root / folder).is_dir():
            errors.append(f"{folder}/ is missing.")
    for doc in ("docs/PRODUCT.md", "docs/LOG.md"):
        if not (root / doc).is_file():
            errors.append(f"{doc} is missing.")
    if (root / "docs/adr").is_dir() and not any((root / "docs/adr").glob("[0-9][0-9][0-9][0-9]-*.md")):
        errors.append("docs/adr/ holds no NNNN-title.md record.")
    for spec in sorted(p for p in (root / "specs").glob("[0-9][0-9][0-9][0-9]-*") if p.is_dir()):
        for part in ("requirements.md", "design.md", "tasks.md"):
            if not (spec / part).is_file():
                errors.append(f"{spec.relative_to(root)}/{part} is missing.")

    # Nested CLAUDE.md (per folder of a monorepo) must also be pointers to the AGENTS.md beside them. Templates
    # (golden-path skeletons, the kit itself) are not checked.
    for nested in root.rglob("CLAUDE.md"):
        rel = nested.relative_to(root)
        if rel == Path("CLAUDE.md") or any(part in ("node_modules", ".git", "skeletons", "agents-kit") for part in rel.parts):
            continue
        if not is_pointer(nested) or not (nested.parent / "AGENTS.md").is_file():
            errors.append(f"{rel} must contain only {POINTER}, next to an AGENTS.md.")

    if errors:
        print("::error::The AI-native layout is incomplete (see docs/ai-native-repos.md in cmoreira-dev/.github):")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("AI-native layout OK.")
    return 0


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in ("protected", "layout"):
        print(__doc__)
        return 2
    if sys.argv[1] == "protected":
        return check_protected()
    return check_layout(Path(sys.argv[2] if len(sys.argv) > 2 else "."))


if __name__ == "__main__":
    sys.exit(main())

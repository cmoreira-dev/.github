"""Tests for scripts/agent_guard.py: pattern matching and the layout check (the eval of the agent setup)."""

import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import agent_guard  # noqa: E402


def make_repo(tmp: Path) -> Path:
    """A minimal repo that passes the layout check, built with the real sync script."""
    subprocess.run([str(ROOT / "scripts/agents-kit-sync.sh"), str(tmp)], check=True, capture_output=True)
    (tmp / "AGENTS.md").write_text("# repo\n\n" + "Brief for every agent. " * 20)
    (tmp / ".agents/protected-paths.txt").write_text("# comment\n.github/*\n")
    (tmp / ".github/CODEOWNERS").write_text("/.github/ @owner\n")
    (tmp / ".github/workflows/ci.yml").write_text("name: ci\n")
    (tmp / "docs/PRODUCT.md").write_text("# Product\n")
    (tmp / "docs/LOG.md").write_text("# Log\n")
    (tmp / "docs/adr/0001-adopt-layout.md").write_text("# 1. Adopt\n")
    (tmp / "evals/README.md").write_text("# Evals\n")
    return tmp


def layout(root: Path) -> tuple[int, str]:
    out = io.StringIO()
    with redirect_stdout(out):
        code = agent_guard.check_layout(root)
    return code, out.getvalue()


class SyncTests(unittest.TestCase):
    def test_sync_refuses_to_overwrite_real_instructions(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "CLAUDE.md").write_text("# real instructions\n")
            run = subprocess.run([str(ROOT / "scripts/agents-kit-sync.sh"), tmp], capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertEqual((Path(tmp) / "CLAUDE.md").read_text(), "# real instructions\n")


class PatternTests(unittest.TestCase):
    def test_parse_skips_comments_and_lowercases(self):
        self.assertEqual(agent_guard.parse_patterns("# c\n\nIAC/*  # infra\n.GitHub/*\n"), ["iac/*", ".github/*"])

    def test_star_matches_nested_paths(self):
        self.assertTrue(agent_guard.matches("gitops/argocd/app.yaml", ["gitops/argocd/*"]))
        self.assertTrue(agent_guard.matches("API/CLAUDE.md", ["*/claude.md"]))
        self.assertFalse(agent_guard.matches("docs/LOG.md", ["gitops/*", ".github/*"]))

    def test_bare_directory_entry_matches(self):
        # A symlink or submodule replacing a protected directory shows up as the bare name.
        self.assertTrue(agent_guard.matches(".claude", [".claude/*"]))
        self.assertTrue(agent_guard.matches("api/.agents", ["*/.agents/*"]))


class LayoutTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = make_repo(Path(self._tmp.name))

    def tearDown(self):
        self._tmp.cleanup()

    def test_complete_layout_passes(self):
        code, out = layout(self.repo)
        self.assertEqual(code, 0, out)

    def test_claude_md_must_be_a_pointer(self):
        (self.repo / "CLAUDE.md").write_text("# real instructions here\n")
        code, out = layout(self.repo)
        self.assertEqual(code, 1)
        self.assertIn("CLAUDE.md must contain exactly one line", out)

    def test_nested_claude_md_needs_agents_md_beside_it(self):
        (self.repo / "api").mkdir()
        (self.repo / "api/CLAUDE.md").write_text("@AGENTS.md\n")
        code, out = layout(self.repo)
        self.assertEqual(code, 1)
        self.assertIn("api/CLAUDE.md", out)
        (self.repo / "api/AGENTS.md").write_text("# api\n")
        self.assertEqual(layout(self.repo)[0], 0)

    def test_skill_needs_frontmatter(self):
        (self.repo / ".agents/skills/start-task/SKILL.md").write_text("no frontmatter\n")
        code, out = layout(self.repo)
        self.assertEqual(code, 1)
        self.assertIn("start-task", out)

    def test_claude_skills_must_be_the_symlink(self):
        (self.repo / ".claude/skills").unlink()
        (self.repo / ".claude/skills").mkdir()
        code, out = layout(self.repo)
        self.assertEqual(code, 1)
        self.assertIn("symlink", out)

    def test_spec_folder_needs_all_three_files(self):
        (self.repo / "specs/0001-invites").mkdir()
        (self.repo / "specs/0001-invites/requirements.md").write_text("# r\n")
        code, out = layout(self.repo)
        self.assertEqual(code, 1)
        self.assertIn("design.md", out)
        self.assertIn("tasks.md", out)

    def test_empty_protected_list_fails(self):
        (self.repo / ".agents/protected-paths.txt").write_text("# only a comment\n")
        self.assertEqual(layout(self.repo)[0], 1)


if __name__ == "__main__":
    unittest.main()

"""Tests for ai/claude/statusline-command.sh (stdlib unittest only)."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "claude" / "statusline-command.sh"


class StatusLineTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.repo = self.root / "repo"
        subprocess.run(["git", "init", "-q", "-b", "topic", str(self.repo)], check=True)
        gh = self.root / "gh"
        gh.write_text('#!/bin/sh\n[ -n "$PR" ] && printf "%s" "$PR"\n')
        gh.chmod(0o755)

    def status_line(self, pr=None):
        env = {"HOME": str(self.root), "PATH": f"{self.root}:{os.environ['PATH']}", "PR": json.dumps(pr) if pr else ""}
        out = subprocess.run(["bash", str(SCRIPT)], input=json.dumps({"cwd": str(self.repo)}), env=env,
                             capture_output=True, text=True, check=True)
        return out.stdout

    def test_shows_the_branch_and_no_pr(self):
        self.assertEqual(self.status_line(), "\033[36mtopic\033[0m \033[90m~/repo\033[0m\n")

    def test_shows_an_open_pr(self):
        line = self.status_line({"number": 7, "title": "Add CI", "state": "OPEN"})
        self.assertTrue(line.endswith(" \033[32mPR#7 Add CI\033[0m\n"), repr(line))

    def test_prints_backslash_codes_in_a_title_as_text(self):
        line = self.status_line({"number": 7, "title": r"\033[31mred\a", "state": "OPEN"})
        self.assertTrue(line.endswith("PR#7 \\033[31mred\\a\033[0m\n"), repr(line))


if __name__ == "__main__":
    unittest.main()

"""Tests for ai/claude/hooks/repo-state.py (stdlib unittest only)."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "claude" / "hooks" / "repo-state.py"


class RepoStateTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.env = {**os.environ, "PATH": f"{self.tmp}/bin:{os.environ['PATH']}", "GIT_CONFIG_GLOBAL": "/dev/null",
                    "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
                    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}
        self.gh("echo '[]'")
        self.git(self.tmp, "init", "-q", "--bare", "-b", "main", "origin.git")
        for name in ("mine", "other"):
            self.git(self.tmp, "clone", "-q", "origin.git", name)
        self.commit("other")
        self.git(self.tmp / "mine", "pull", "-q", "origin", "main")

    def gh(self, script):
        (self.tmp / "bin").mkdir(exist_ok=True)
        (self.tmp / "bin/gh").write_text(f"#!/bin/sh\n{script}\n")
        (self.tmp / "bin/gh").chmod(0o755)

    def git(self, cwd, *args):
        return subprocess.run(["git", *args], cwd=cwd, env=self.env, check=True, capture_output=True, text=True).stdout

    def commit(self, name):
        self.git(self.tmp / name, "commit", "-q", "--allow-empty", "-m", "x")
        self.git(self.tmp / name, "push", "-q", "origin", "HEAD:main")

    def hook(self, cwd):
        done = subprocess.run([str(HOOK)], input=json.dumps({"cwd": str(cwd)}), env=self.env, capture_output=True, text=True)
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        return json.loads(done.stdout)["hookSpecificOutput"]["additionalContext"] if done.stdout else ""

    def test_says_that_the_checkout_is_behind_a_commit_it_did_not_have(self):
        self.commit("other")
        text = self.hook(self.tmp / "mine")
        self.assertIn("0 commits ahead of and 1 behind `origin/main` (fetched now)", text)
        self.assertIn("not the current code", text)

    def test_lists_open_prs(self):
        self.gh("""echo '[{"number": 7, "title": "Round\\\\ntotals", "headRefName": "fix/cents", "isDraft": true}]'""")
        self.assertIn("#7 Round totals (`fix/cents`, draft)", self.hook(self.tmp / "mine"))

    def test_a_failed_gh_is_not_reported_as_no_open_prs(self):
        self.gh("exit 1")
        self.assertNotIn("PR", self.hook(self.tmp / "mine"))

    def test_a_failed_fetch_is_named(self):
        self.git(self.tmp / "mine", "remote", "set-url", "origin", str(self.tmp / "gone.git"))
        self.assertIn("git fetch failed", self.hook(self.tmp / "mine"))

    def test_silent_outside_a_repo(self):
        self.assertEqual(self.hook(self.tmp), "")


if __name__ == "__main__":
    unittest.main()

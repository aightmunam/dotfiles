"""Tests ai/bin/private-terms through real git commits and pushes (stdlib unittest only)."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "bin" / "private-terms"


class PrivateTermsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.home = root / "home"
        self.terms = self.home / ".agents" / "local" / "private-terms.txt"
        self.terms.parent.mkdir(parents=True)
        self.terms.write_text("# company\nacmecorp\n\n\\bwid#[0-9]\n")
        self.repo = root / "repo"
        self.git("init", "-q", "--bare", str(root / "remote.git"), cwd=root)
        self.git("init", "-q", "-b", "main", str(self.repo), cwd=root)
        self.git("remote", "add", "origin", str(root / "remote.git"))
        self.commit("a.txt", "clean\n", "start")
        self.git("push", "-q", "origin", "main")
        for hook, mode in [("pre-commit", "staged"), ("pre-push", "push")]:
            path = self.repo / ".git" / "hooks" / hook
            path.parent.mkdir(exist_ok=True)
            path.write_text(f'#!/bin/sh\nexec "{TOOL}" {mode} "$@"\n')
            path.chmod(0o755)

    def git(self, *args, cwd=None, ok=True):
        env = {"HOME": str(self.home), "PATH": os.environ["PATH"], "GIT_CONFIG_NOSYSTEM": "1",
               "GIT_AUTHOR_NAME": "dev", "GIT_AUTHOR_EMAIL": "dev@example.com",
               "GIT_COMMITTER_NAME": "dev", "GIT_COMMITTER_EMAIL": "dev@example.com"}
        out = subprocess.run(["git", *args], cwd=cwd or self.repo, env=env, capture_output=True, text=True)
        if ok:
            self.assertEqual(out.returncode, 0, out.stderr)
        return out

    def commit(self, name, text, message, *flags):
        (self.repo / name).write_text(text)
        self.git("add", name)
        self.git("commit", "-q", "-m", message, *flags)

    def test_push_blocks_a_term_that_a_later_commit_removed(self):
        self.commit("b.txt", "one\nlives at AcmeCorp\n", "add b", "--no-verify")
        self.commit("b.txt", "one\n", "clean b", "--no-verify")
        out = self.git("push", "origin", "main", ok=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("b.txt", out.stderr)

    def test_push_blocks_a_term_in_a_commit_message(self):
        self.commit("b.txt", "one\n", "fix wid#42", "--no-verify")
        out = self.git("push", "origin", "main", ok=False)
        self.assertNotEqual(out.returncode, 0)

    def test_commit_blocks_a_staged_term(self):
        (self.repo / "b.txt").write_text("ask AcmeCorp\n")
        self.git("add", "b.txt")
        out = self.git("commit", "-m", "add b", ok=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("b.txt: +ask AcmeCorp", out.stderr)

    def test_a_missing_or_empty_list_blocks_and_names_the_file(self):
        self.commit("b.txt", "one\n", "add b")
        for prepare in (lambda: self.terms.write_text("# nothing\n"), self.terms.unlink):
            prepare()
            out = self.git("push", "origin", "main", ok=False)
            self.assertNotEqual(out.returncode, 0)
            self.assertIn("cannot check: add one regex per line to ~/.agents/local/private-terms.txt", out.stderr)

    def test_clean_work_and_the_removal_of_a_term_pass(self):
        self.commit("b.txt", "ask AcmeCorp\n", "add b", "--no-verify")
        self.git("push", "-q", "--no-verify", "origin", "main")
        self.commit("b.txt", "ask the company\n", "clean b")
        self.git("push", "-q", "origin", "main")
        self.git("push", "-q", "origin", "main:refs/heads/copy")
        self.git("push", "-q", "origin", ":refs/heads/copy")


if __name__ == "__main__":
    unittest.main()

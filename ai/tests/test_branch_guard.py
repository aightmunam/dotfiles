"""Tests ai/claude/hooks/branch-guard.sh (stdlib unittest only)."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOK = str(Path(__file__).resolve().parent.parent / "claude" / "hooks" / "branch-guard.sh")


def git(cwd, *args):
    subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True)


class BranchGuardTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q", "-b", "master")
        git(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x")

    def _decision(self, command, cwd=None):
        payload = {
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "cwd": str(cwd or self.repo),
        }
        out = subprocess.run(
            ["bash", HOOK], input=json.dumps(payload), capture_output=True, text=True,
            env={**os.environ, "HOME": str(self.root)},
        )
        self.assertEqual(out.returncode, 0, out.stderr)
        if not out.stdout.strip():
            return "allow"
        return json.loads(out.stdout)["hookSpecificOutput"]["permissionDecision"]

    def test_asks_before_a_push_to_main_or_master(self):
        for command in [
            "git push",
            "git push origin",
            "git push -u origin HEAD",
            "git push origin master",
            "git push origin feat:main",
            "git push --force origin +HEAD:refs/heads/master",
            "git log -1 && git push 2>&1 | tail -1",
            f"git -C {self.repo} push",
        ]:
            self.assertEqual(self._decision(command), "ask", command)

    def test_follows_a_cd_into_another_repo(self):
        command = f"cd {self.repo} && git push"
        self.assertEqual(self._decision(command, cwd=self.root), "ask")

    def test_allows_a_push_of_a_feature_branch(self):
        git(self.repo, "checkout", "-q", "-b", "feat/x")
        for command in [
            "git push",
            "git push -u origin feat/x",
            "git push origin HEAD",
            "git status && git push",
        ]:
            self.assertEqual(self._decision(command), "allow", command)

    def test_asks_for_main_named_from_a_feature_branch(self):
        git(self.repo, "checkout", "-q", "-b", "feat/x")
        self.assertEqual(self._decision("git push origin main"), "ask")

    def test_asks_for_a_push_inside_shell_syntax(self):
        git(self.repo, "checkout", "-q", "-b", "feat/x")
        for command in [
            "(git push origin main)",
            "( (git push origin main) )",
            "out=$(git push origin main 2>&1)",
            'echo "$(git push origin main)"',
            "git push $(echo origin) main",
            "cd $(pwd) && git push origin main",
            "cd $(pwd) && git push origin HEAD:main",
            "{ git push origin main; }",
            "if ! git push origin main; then echo no; fi",
            "for i in 1 2; do git push origin main; done",
            "case $x in a) git push origin main;; esac",
            "time git push origin main",
            "sleep 1 & git push origin main",
            "nohup git push origin main &",
            "time -p git push origin main",
            "deploy() { git push origin main; }; deploy",
            "function deploy { git push origin main; }; deploy",
            "case $x in (a) git push origin main;; esac",
            "(case $x in a) git push origin main;; esac)",
        ]:
            with self.subTest(command=command):
                self.assertEqual(self._decision(command), "ask")

    def test_quoted_shell_characters_do_not_hide_a_push(self):
        git(self.repo, "checkout", "-q", "-b", "feat/x")
        for command in [
            'git push -o "title=Fix A & B" origin main',
            'git push -o "title=Fix a) and b)" origin main',
            'git -c user.name="A & B" push origin main',
            "echo '" + "(" * 1100 + ")" * 1100 + "'; git push origin main",
        ]:
            with self.subTest(command=command[:60]):
                self.assertEqual(self._decision(command), "ask")

    def test_asks_in_a_repo_path_with_shell_characters(self):
        for name in ["app (old)", "R&D"]:
            path = self.root / name
            self.repo.rename(path)
            self.repo = path
            for command in [f'cd "{path}" && git push', f'git -C "{path}" push']:
                with self.subTest(command=command):
                    self.assertEqual(self._decision(command, cwd=self.root), "ask")

    def test_a_cd_that_may_not_run_does_not_hide_a_push(self):
        for command in [
            "if [ -d missing ]; then cd missing; fi; git push",
            "for d in a b; do cd $d && git push; done",
        ]:
            with self.subTest(command=command):
                self.assertEqual(self._decision(command), "ask")

    def test_a_subshell_cd_ends_with_the_subshell(self):
        other = self.root / "other"
        other.mkdir()
        git(other, "init", "-q", "-b", "feat/x")
        git(other, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x")
        for command, cwd, decision in [
            (f"(cd {self.repo} && git push)", other, "ask"),
            (f"cd {self.repo} && (git push)", other, "ask"),
            (f"(cd {other} && git push)", self.repo, "allow"),
            (f"(cd {other} && ls); git push", self.repo, "ask"),
        ]:
            with self.subTest(command=command):
                self.assertEqual(self._decision(command, cwd=cwd), decision)

    def test_allows_a_feature_push_inside_shell_syntax(self):
        git(self.repo, "checkout", "-q", "-b", "feat/x")
        for command in ["(git push -u origin feat/x)", "if git push; then echo ok; fi", "git push 2>&1 & wait"]:
            with self.subTest(command=command):
                self.assertEqual(self._decision(command), "allow")

    def test_ignores_other_commands(self):
        for command in ["git status", "git pull", "ls push", "git commit -m push"]:
            self.assertEqual(self._decision(command), "allow", command)


if __name__ == "__main__":
    unittest.main()

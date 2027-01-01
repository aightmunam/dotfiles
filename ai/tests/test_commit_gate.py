"""Tests for ai/claude/hooks/commit-gate.sh (stdlib unittest only)."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOOK = str(HERE.parent / "claude" / "hooks" / "commit-gate.sh")
FIXTURE = json.loads((HERE / "fixtures" / "post_tool_use_bash.json").read_text())


class CommitGateTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        tmp = Path(self._tmp.name)
        self.home = tmp / "home"
        self.home.mkdir()
        self.repo = tmp / "repo"
        self.repo.mkdir()
        (self.repo / "pytest.ini").write_text("[pytest]\n")
        env = {**os.environ, "HOME": str(self.home)}
        for args in (["init", "-q"], ["add", "-A"]):
            subprocess.run(["git", "-C", str(self.repo), *args], check=True, env=env)

    def _run(self, payload):
        return subprocess.run(
            ["bash", HOOK],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            env={**os.environ, "HOME": str(self.home)},
        )

    def _commit_exit(self, command, stdout, stderr=""):
        post = json.loads(json.dumps(FIXTURE))
        post["cwd"] = str(self.repo)
        post["tool_input"]["command"] = command
        post["tool_response"]["stdout"] = stdout
        post["tool_response"]["stderr"] = stderr
        self.assertEqual(self._run(post).returncode, 0)
        pre = {
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "cwd": str(self.repo),
            "tool_input": {"command": "git commit -m x"},
        }
        return self._run(pre).returncode

    def test_wrapped_runners_stamp_only_real_commands(self):
        for command in ("env PYTHONDONTWRITEBYTECODE=1 pytest -q", "command pytest -q", "time pytest -q",
                        "uv run --with pyyaml python3 -m unittest -q", "uv run --no-project --with pytest pytest"):
            with self.subTest(command=command):
                (self.repo / "n").write_text(command)
                self.assertEqual(self._commit_exit(command, "OK"), 0)

    def test_skipped_runner_does_not_stamp(self):
        self.assertEqual(self._commit_exit("true || pytest", ""), 2)
        self.assertEqual(self._commit_exit("uv run --with pytest echo ok", "ok"), 2)

    def test_runner_argument_is_not_a_test(self):
        self.assertEqual(self._commit_exit("echo pytest", "pytest"), 2)
        self.assertEqual(self._pre("echo pytest && git commit -m x"), 2)

    def test_allow_empty_with_staged_changes_requires_tests(self):
        self.assertEqual(self._pre("git commit --allow-empty -m x"), 2)
        self.assertEqual(self._pre("git commit -m 'mention --allow-empty'"), 2)

    def test_failed_fingerprint_is_not_evidence(self):
        (self.repo / ".gitattributes").write_text("*.txt filter=missing\n")
        subprocess.run(["git", "-C", str(self.repo), "config", "filter.missing.required", "true"], check=True)
        (self.repo / "new.txt").write_text("cannot stage")
        self.assertEqual(self._commit_exit("pytest -q", "3 passed"), 2)

    def test_first_commit_needs_a_tested_tree(self):
        (self.repo / ".git/index").unlink()
        self.assertEqual(self._pre("git add -A && git commit -m initial"), 2)
        self.assertEqual(self._commit_exit("pytest", "3 passed"), 0)
        self.assertFalse((self.repo / ".git/index").exists())
        (self.repo / "new.py").write_text("x = 1")
        self.assertEqual(self._pre("git add -A && git commit -m initial"), 2)

    def test_plain_pytest_pass_stamps(self):
        self.assertEqual(self._commit_exit("pytest -q", "3 passed"), 0)

    def test_piped_pytest_does_not_stamp(self):
        self.assertEqual(
            self._commit_exit("pytest -q | tail -5", "1 failed, 2 passed"), 2
        )

    def test_pipe_to_tail_stamps_on_a_pass_summary(self):
        for cmd in ("pytest -q | tail -5", "pytest -q 2>&1 | tail -n 3"):
            with self.subTest(cmd):
                (self.repo / "n").write_text(cmd)
                self.assertEqual(self._commit_exit(cmd, "3 passed in 0.1s"), 0)

    def test_pipe_without_a_pass_summary_does_not_stamp(self):
        for cmd, out in (
            ("pytest -q | tail -5", ""),
            ("pytest -q | tail -5", "no tests ran"),
            ("pytest -q | tail -5; true", "3 passed"),
            ("pytest -q | grep passed", "3 passed"),
            ("npm test | tail -5", "# pass 3\n# fail 1"),
        ):
            with self.subTest(cmd=cmd, out=out):
                self.assertEqual(self._commit_exit(cmd, out), 2)

    def test_printed_exit_code_counts(self):
        cmd = 'pytest -q; echo "exit=$?"'
        self.assertEqual(self._commit_exit(cmd, "..\nexit=1"), 2)
        self.assertEqual(self._commit_exit("pytest -q | tail -1; echo $?", "x\n0"), 2)
        self.assertEqual(self._commit_exit(cmd + "; sed -i s/a/b/ f", "..\nexit=0"), 2)
        self.assertEqual(self._commit_exit(cmd, "..\nexit=0"), 0)

    def test_read_only_steps_after_the_run(self):
        ok = "3 passed in 0.1s\n M f\n+x"
        self.assertEqual(self._commit_exit("pytest -q; git status -s; git diff", ok), 0)
        (self.repo / "n").write_text("edited")
        self.assertEqual(self._commit_exit("sed -i s/a/b/ f && pytest -q\ngit diff", ok), 0)
        (self.repo / "n").write_text("piped")
        self.assertEqual(self._commit_exit("pytest -q 2>&1 | tail -15; git status -s; git diff 2>/dev/null", ok), 0)
        for cmd, out in (
            ("pytest -q; git status -s; git diff", "1 failed, 2 passed"),
            ("pytest -q; git status -s; git diff", "ImportError: x\n+3 passed"),
            ("pytest -q; sed -i s/a/b/ f; git diff", ok),
            ("pytest -q; git checkout f; git diff", ok),
            ("pytest -q; echo x > f; git diff", ok),
            ("pytest -q | tail -5; git show HEAD:f >f", ok),
            ("pytest -q | grep passed; git diff", ok),
            ("pytest -q; echo $(rm f)", ok),
            ("pytest -q; echo \"$(rm f)\"", ok),
            ("pytest -q a; pytest -q b; git diff", ok),
            ("(cd x && pytest -q); git diff", ok),
        ):
            with self.subTest(cmd=cmd, out=out):
                (self.repo / "n").write_text(cmd + out)
                self.assertEqual(self._commit_exit(cmd, out), 2)

    def test_redirect_before_a_very_long_command_does_not_stamp(self):
        cmd = "pytest -q; echo x > f\n" + "git status -s\n" * 20000
        self.assertEqual(self._commit_exit(cmd, "3 passed in 0.1s"), 2)

    def test_red_edit_green_in_one_command(self):
        cmd = 'pytest -q 2>&1\nsed -i s/a/b/ f\npytest -q 2>&1; echo "exit $?"; git status -sb; git diff'
        self.assertEqual(self._commit_exit(cmd, "1 failed\n1 failed\nexit 1"), 2)
        self.assertEqual(self._commit_exit(cmd, "1 failed\n1 passed\nexit 0"), 0)

    def _pre(self, command, cwd=None):
        return self._run({"hook_event_name": "PreToolUse", "tool_name": "Bash", "cwd": str(cwd or self.repo),
                          "tool_input": {"command": command}}).returncode

    def test_tests_joined_to_the_commit(self):
        for cmd in (
            "pytest -q && git commit -m x",
            "pytest -q 2>&1 && git add -A && git commit -m 'a; b | c'",
            "echo hi; pytest -q && git commit -m x",
        ):
            with self.subTest(cmd):
                self.assertEqual(self._pre(cmd), 0)
        for cmd in (
            "pytest -q; git commit -m x",
            "pytest -q\ngit commit -m x",
            "pytest -q | tail -3 && git commit -m x",
            "pytest -q || true && git commit -m x",
            "pytest -q && sed -i s/a/b/ f && git commit -m x",
            "git commit -m x && pytest -q",
            "git commit -m 'pytest -q && y'",
        ):
            with self.subTest(cmd):
                self.assertEqual(self._pre(cmd), 2)

    def test_repo_is_taken_from_the_command(self):
        other = self.repo.parent
        for cmd in ("cd {r}; git commit -m x", "cd {r}\ngit commit -m x", 'cd "{r}" && git commit -m x', "git -C {r} commit -m x"):
            with self.subTest(cmd):
                self.assertEqual(self._pre(cmd.format(r=self.repo), cwd=other), 2)

    def test_piped_with_pipefail_stamps_when_output_clean(self):
        self.assertEqual(
            self._commit_exit("set -o pipefail; pytest -q | tail -5", "3 passed"), 0
        )

    def test_semicolon_true_does_not_stamp(self):
        self.assertEqual(self._commit_exit("pytest -q; true", "3 passed"), 2)

    def test_or_true_does_not_stamp(self):
        self.assertEqual(self._commit_exit("pytest -q || true", "3 passed"), 2)

    def test_failure_summary_blocks(self):
        for out in (
            "2 failed, 1 passed",
            "FAILED (failures=1)",
            "test result: FAILED. 0 passed; 1 failed",
            "--- FAIL: TestX",
        ):
            with self.subTest(stdout=out):
                self.assertEqual(self._commit_exit("pytest -q", out), 2)

    def test_failure_in_stderr_blocks(self):
        self.assertEqual(
            self._commit_exit("python3 -m unittest", "", "FAILED (failures=1)"), 2
        )

    def test_zero_failed_does_not_block(self):
        self.assertEqual(self._commit_exit("pytest -q", "3 passed, 0 failed"), 0)

    def test_runner_then_and_chain_stamps(self):
        self.assertEqual(self._commit_exit("pytest -q && echo ok", "3 passed\nok"), 0)


@unittest.skipUnless(shutil.which("just"), "just not installed")
class CommitGateJustTest(CommitGateTest):
    """Same harness, but the repo has a justfile with lint and test recipes."""

    def setUp(self):
        super().setUp()
        (self.repo / "pytest.ini").unlink()
        (self.repo / "justfile").write_text("lint:\n    true\n\ntest:\n    true\n")
        env = {**os.environ, "HOME": str(self.home)}
        subprocess.run(["git", "-C", str(self.repo), "add", "-A"], check=True, env=env)

    # Inherited pytest tests do not apply here.
    for _name in [n for n in dir(CommitGateTest) if n.startswith("test_")]:
        locals()[_name] = None
    del _name

    def test_full_suite_with_heavy_run(self):
        self._commit_exit("just lint", "ok")
        self.assertEqual(self._commit_exit("~/.agents/bin/heavy-run echo just test", "just test"), 2)
        self.assertEqual(self._commit_exit("~/.agents/bin/heavy-run just test", "OK"), 0)

    def test_just_test_clean_stamps_both_needed(self):
        self.assertEqual(self._commit_exit("just lint && just test", "ok"), 0)

    def test_plain_just_test_with_lint_stamps_test(self):
        self._commit_exit("just lint", "ok")
        self.assertEqual(self._commit_exit("just test", "ok"), 0)

    def test_redirect_before_recipe_stamps_test(self):
        self._commit_exit("just lint", "ok")
        self.assertEqual(self._commit_exit("just 2>&1 test", "ok"), 0)

    def test_just_test_piped_does_not_stamp(self):
        self._commit_exit("just lint", "ok")
        self.assertEqual(self._commit_exit("just test | tail -5", "ok"), 2)

    def test_just_test_semicolon_true_does_not_stamp(self):
        self._commit_exit("just lint", "ok")
        self.assertEqual(self._commit_exit("just test; true", "ok"), 2)

    def test_just_test_or_true_does_not_stamp(self):
        self._commit_exit("just lint", "ok")
        self.assertEqual(self._commit_exit("just test || true", "ok"), 2)

    def test_just_check_semicolon_true_stamps_nothing(self):
        self.assertEqual(self._commit_exit("just check; true", "ok"), 2)

    def test_lint_and_test_joined_to_the_commit(self):
        self.assertEqual(self._pre("just test && git commit -m x"), 2)
        self.assertEqual(self._pre("just lint && just test && git commit -m x"), 0)
        self.assertEqual(self._pre("just check && git add a && git commit -m x"), 0)

    def test_just_check_clean_stamps_both(self):
        self.assertEqual(self._commit_exit("just check", "ok"), 0)


if __name__ == "__main__":
    unittest.main()

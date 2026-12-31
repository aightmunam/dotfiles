"""Tests for ai/claude/hooks/bash-guards.sh (stdlib unittest only).

Most guards come from upstream and are not in this repo, so stand-in guards
record their name. Each command in ACTS_ON is one that the real guard acts on.
No command here runs. The hook only reads it as text.
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "claude" / "hooks" / "bash-guards.sh"
GUARDS = [
    "no-sudo-guard", "scope-guard", "env-source-guard", "sf-prod-guard", "commit-gate",
    "destructive-guard", "secret-guard", "no-claude-attribution", "branch-guard",
]
ACTS_ON = {
    "no-sudo-guard": ["sudo ls", "cd x\n  sudo ls", "cd x\n\tsudo\tls"],
    "scope-guard": [
        "rm -rf /home/x", "cd x\nrm -rf ../y", "ls;rm -r ~/z", "x\trm --recursive /a",
        "RM Downloads", "del Desktop", "Remove-Item Documents",
    ],
    "env-source-guard": ["source .env", ". .env.local", "export $(cat .env)"],
    "sf-prod-guard": ["sf org open -o acme", "cd x\nsf\torg", "(sfdx force:org:open)", "a|sf org"],
    "commit-gate": ["git commit -m x", "git -C /r commit", "cd x\ngit commit"],
    "destructive-guard": [
        "rm -rf /", "cd x\nrm ~/y", "git reset --hard", "git  reset\t--hard", "git clean -fd",
        "a && git\tclean -x", "chmod -R 777 /", "find / -name x -delete",
    ],
    "secret-guard": ["git add .env", "git  add\tkey.pem", "git add id_rsa", "git add -A"],
    "no-claude-attribution": ["git commit -m x", "gh pr create", "gh\tpr edit 1", "GH API /x"],
    "branch-guard": ["git push", "git -C /r push origin main", "cd x\ngit push"],
}
HARMLESS = [
    "ls -la", "cat src/form.py", "grep -rn 'model' src", "python3 x.py --format json",
    "git status --short", "git log --oneline -5", "pnpm vitest run", "echo transform\necho alarm",
]


class BashGuardsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        shutil.copy(HOOK, self.dir)
        self.log = self.dir / "log"
        for guard in GUARDS:
            self.guard(guard, "")

    def guard(self, name, action):
        body = f'#!/bin/bash\npayload=$(cat)\necho {name} >> "{self.log}"\n{action}\n'
        (self.dir / f"{name}.sh").write_text(body)

    def run_hook(self, command, env=None, ascii_only=False):
        self.log.write_text("")
        payload = {"hook_event_name": "PreToolUse", "tool_name": "Bash",
                   "transcript_path": "/home/dev/.claude/projects/x.jsonl",
                   "tool_input": {"command": command}}
        result = subprocess.run(
            ["/bin/bash", str(self.dir / HOOK.name)], capture_output=True, text=True,
            input=json.dumps(payload, ensure_ascii=ascii_only), env=env or os.environ,
        )
        return result, self.log.read_text().split()

    def test_starts_each_guard_that_can_act(self):
        for guard, commands in ACTS_ON.items():
            for command in commands:
                with self.subTest(guard=guard, command=command):
                    self.assertIn(guard, self.run_hook(command)[1])

    def test_starts_no_guard_for_a_harmless_command(self):
        for command in HARMLESS:
            with self.subTest(command=command):
                result, started = self.run_hook(command)
                self.assertEqual((result.returncode, result.stdout, started), (0, "", []))

    def test_passes_the_payload_to_the_guard(self):
        self.guard("no-sudo-guard", 'jq -r .tool_input.command <<<"$payload" >&2; exit 2')
        self.assertEqual(self.run_hook("sudo 'a  b'\nls")[0].stderr, "sudo 'a  b'\nls\n")

    def test_a_block_wins_over_a_later_ask(self):
        self.guard("commit-gate", "echo BLOCKED >&2; exit 2")
        self.guard("branch-guard", 'echo \'{"permissionDecision":"ask"}\'')
        result, _ = self.run_hook("git commit -m x && git push")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (2, "", "BLOCKED\n"))

    def test_prints_one_json_decision_and_deny_wins_over_ask(self):
        self.guard("no-claude-attribution", 'echo \'{"permissionDecision":"deny"}\'')
        self.guard("branch-guard", 'echo \'{"permissionDecision":"ask"}\'')
        result, _ = self.run_hook("git commit -m x && git push")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), {"permissionDecision": "deny"})

    def test_a_guard_that_fails_does_not_stop_the_next_guard(self):
        self.guard("scope-guard", "exit 1")
        self.guard("destructive-guard", "exit 2")
        self.assertEqual(self.run_hook("rm -rf /")[0].returncode, 2)

    def test_starts_all_guards_when_it_cannot_trust_the_text(self):
        self.assertEqual(self.run_hook("ls é", ascii_only=True)[1], GUARDS)
        no_jq = self.dir / "bin"
        no_jq.mkdir()
        for tool in ("bash", "cat"):
            (no_jq / tool).symlink_to(shutil.which(tool))
        self.assertEqual(self.run_hook("ls", env={"PATH": str(no_jq)})[1], GUARDS)


if __name__ == "__main__":
    unittest.main()

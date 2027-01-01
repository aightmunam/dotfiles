"""Tests for ai/claude/hooks/delete-guard.py. The commands are shapes from real sessions."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "claude/hooks/delete-guard.py"

ALLOWED = [
    "rm -rf /tmp/probe",
    "rm -rf /private/tmp/claude-1/s/scratchpad/x /tmp/y.log",
    "rm -r /var/folders/2w/abc/T/export.AqXwu4",
    'T=/tmp/x.1; rm -rf "$T"',
    'T="/tmp/a b"; rm -rf "$T"',
    'rm -rf "$TMPDIR/x"',
    'D=$(mktemp -d) && rm -rf "$D"',
    "rm -rf node_modules dist",
    "rm -rf ./build",
    "rm -rf {repo}/build",
    "cd {repo} && rm -rf build",
    "cd {repo}/sub && rm ../notes.bak",
    "rm -rf {home}/wt/repo/name/node_modules",
    "rm ~/wt/repo/name/q.log",
    "rm {home}/drop/export.tar.gz",
    "git commit -m 'guard against rm -rf ~/ and /'",
    "cat > note.md <<'EOF'\nrm -rf ~/\ngit reset --hard\nEOF",
    "echo 'rm -rf /' > note.md",
    "echo ok  # don't rm -rf ~/ here",
    "wezterm ~/x",
    "git clean -n",
    "git reset --soft HEAD~1",
    "git commit -m 'why git reset --hard is blocked'",
    "grep -rn 'rm -rf ~/' .",
    "rm -f state.json 2>/dev/null",
    "for f in /tmp/a /tmp/b; do rm -rf $f; done",
    "find . -name '*.pyc' -delete",
    "find ~/project -name x",
]
BLOCKED = [
    "rm -rf /",
    "rm -rf /*",
    "rm -rf /etc/hosts",
    "rm -rf ~",
    "rm -rf ~/",
    "rm -rf ~/*",
    'rm -rf "$HOME"',
    "rm -rf ${HOME}/",
    "rm -rf /Users",
    "rm -rf {home}",
    "rm -rf {home}/project",
    "rm {home}/project",
    "rm -rf ~/project/$X",
    "rm -rf ~/Documents/x",
    "rm ~/.ssh/id_test",
    "rm -rf /tmp/../{home}/project",
    "rm -rf ../../project",
    "rm -rf .git",
    "cd ~ && rm -rf project",
    "cd /tmp && rm -rf {home}/project",
    "echo hi && rm -rf ~/project",
    "echo $(rm -rf ~/project)",
    'echo "$(rm -rf ~/project)"',
    "bash -c 'rm -rf ~/project'",
    "bash -lc 'X=~/project; rm -rf $X'",
    "bash <<EOF\nrm -rf ~/project\nEOF",
    "X=~/project; rm -rf $X",
    "command rm -rf ~/project",
    "/bin/rm -rf ~/project",
    "\\rm -rf ~/project",
    "ls | xargs -n 1 rm -rf ~/project",
    "if true; then rm -rf ~/project; fi",
    "for f in ~/project; do rm -rf $f; done",
    "rm -rf ~/project 2>&1",
    "rm -rf /tmp",
    "rm -rf {link}/project",
    "rm -rf ~/wt/repo/name",
    "rm -rf ~/wt/repo/review/pr1",
    "find ~ -name x -delete",
    "find ~/project -exec rm {} +",
    "git reset --hard",
    "cd sub && git -C . reset --hard origin/main",
    "git clean -fd",
    "chmod -R 777 /",
]


class DeleteGuardTest(unittest.TestCase):
    def setUp(self):
        # The fake home must not be in a temp folder, because the guard allows those.
        tmp = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        links = tempfile.TemporaryDirectory(dir="/tmp")
        self.addCleanup(tmp.cleanup)
        self.addCleanup(links.cleanup)
        self.home = Path(tmp.name).resolve() / "home"
        self.repo = self.home / "a/repo"
        self.link = Path(links.name) / "link"
        self.link.symlink_to(self.home)
        for d in ("project/src", "wt/repo/name/node_modules", "wt/repo/review/pr1/.git", "drop", "Documents/x",
                  ".ssh", "a/repo/sub", "a/repo/build"):
            (self.home / d).mkdir(parents=True)
        for f in ("drop/export.tar.gz", "wt/repo/name/q.log", ".ssh/id_test", "a/repo/notes.bak"):
            (self.home / f).write_text("x")
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)

    def run_hook(self, cmd):
        for key in ("home", "repo", "link"):
            cmd = cmd.replace("{" + key + "}", str(getattr(self, key)))
        data = {"tool_name": "Bash", "cwd": str(self.repo), "tool_input": {"command": cmd}}
        return subprocess.run([sys.executable, str(HOOK)], input=json.dumps(data), capture_output=True, text=True,
                              env={**os.environ, "HOME": str(self.home)})

    def check_all(self, commands, code):
        with ThreadPoolExecutor(8) as pool:
            for cmd, p in zip(commands, pool.map(self.run_hook, commands)):
                with self.subTest(cmd):
                    self.assertEqual(p.returncode, code, p.stderr)

    def test_allowed(self):
        self.check_all(ALLOWED, 0)

    def test_blocked(self):
        self.check_all(BLOCKED, 2)


if __name__ == "__main__":
    unittest.main()

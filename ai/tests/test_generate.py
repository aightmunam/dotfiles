"""Tests ai/generate.sh link cleanup (stdlib unittest only)."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

AI = Path(__file__).resolve().parent.parent


class GenerateCleanupTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.ai = root / "repo" / "ai"
        shutil.copytree(AI, self.ai, ignore=shutil.ignore_patterns("__pycache__", "local", "tests"))
        self.home = root / "home"
        self.home.mkdir()
        (self.home / ".codex" / "skills").mkdir(parents=True)  # a real dir: per-skill links

    def generate(self, path="/usr/bin:/bin"):
        # The default PATH has no claude, gemini or codex, so the MCP step skips each tool.
        env = {"HOME": str(self.home), "PATH": path}
        out = subprocess.run(["bash", str(self.ai / "generate.sh")], env=env,
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    def test_adds_each_mcp_server_with_the_arguments_of_each_tool(self):
        servers = {
            "local": {"command": "npx", "args": ["-y", "a b"], "env": {"KEY": "v 1"}},
            "remote": {"url": "https://example.test/mcp"},
        }
        (self.ai / "mcp" / "servers.json").write_text(json.dumps({"servers": servers}))
        bin_dir = self.home / "bin"
        bin_dir.mkdir()
        calls = self.home / "calls"
        for tool in ("claude", "gemini", "codex"):
            fake = bin_dir / tool
            fake.write_text(f'#!/bin/sh\nprintf "{tool}" >> "{calls}"\nprintf " <%s>" "$@" >> "{calls}"\n'
                            f'echo >> "{calls}"\n[ "$*" != "mcp add remote --url https://example.test/mcp" ]\n')
            fake.chmod(0o755)
        log = self.generate(f"{bin_dir}:/usr/bin:/bin")
        self.assertEqual([c for c in calls.read_text().splitlines() if "<add>" in c], [
            "claude <mcp> <add> <-s> <user> <-e> <KEY=v 1> <local> <--> <npx> <-y> <a b>",
            "gemini <mcp> <add> <-s> <user> <-e> <KEY=v 1> <local> <npx> <-y> <a b>",
            "codex <mcp> <add> <local> <--env> <KEY=v 1> <--> <npx> <-y> <a b>",
            "claude <mcp> <add> <-s> <user> <-t> <http> <remote> <https://example.test/mcp>",
            "gemini <mcp> <add> <-s> <user> <-t> <http> <remote> <https://example.test/mcp>",
            "codex <mcp> <add> <remote> <--url> <https://example.test/mcp>",
        ])
        self.assertIn("✓ local -> codex", log)
        self.assertIn("remote -> codex (add failed)", log)

    def test_keeps_a_remote_server_that_is_registered_at_the_same_url(self):
        servers = {"same": {"url": "https://example.test/mcp"}, "moved": {"url": "https://new.test/mcp"}}
        (self.ai / "mcp" / "servers.json").write_text(json.dumps({"servers": servers}))
        old = {"same": {"url": "https://example.test/mcp"}, "moved": {"url": "https://old.test/mcp"}}
        (self.home / ".claude.json").write_text(json.dumps({"mcpServers": old}))
        (self.home / ".gemini").mkdir()
        (self.home / ".gemini" / "settings.json").write_text(json.dumps({"mcpServers": old}))
        bin_dir = self.home / "bin"
        bin_dir.mkdir()
        calls = self.home / "calls"
        for tool in ("claude", "gemini", "codex"):
            fake = bin_dir / tool
            fake.write_text(f'#!/bin/sh\necho "{tool} $2 $*" >> "{calls}"\n'
                            'case "$*" in\n'
                            '"mcp get same --json") echo \'{"transport":{"url":"https://example.test/mcp"}}\' ;;\n'
                            '"mcp get moved --json") echo \'{"transport":{"url":"https://old.test/mcp"}}\' ;;\n'
                            'esac\n')
            fake.chmod(0o755)
        self.generate(f"{bin_dir}:/usr/bin:/bin")
        changes = [c for c in calls.read_text().splitlines() if c.split()[1] in ("add", "remove")]
        self.assertEqual([c for c in changes if "same" in c], [])
        self.assertEqual([" ".join(c.split()[:2]) for c in changes if "moved" in c], [
            "claude remove", "claude add", "gemini remove", "gemini add", "codex remove", "codex add"])

    def test_a_renamed_skill_leaves_no_old_link_or_command(self):
        self.generate()
        (self.ai / "skills" / "catch-up").rename(self.ai / "skills" / "old-name-test")
        self.generate()
        (self.ai / "skills" / "old-name-test").rename(self.ai / "skills" / "catch-up")
        self.generate()
        for path in [self.home / ".agents/skills/old-name-test",
                     self.home / ".codex/skills/old-name-test",
                     self.home / ".gemini/commands/old-name-test.toml"]:
            self.assertFalse(os.path.lexists(path), path)
        self.assertTrue((self.home / ".agents/skills/catch-up/SKILL.md").exists())
        self.assertTrue((self.home / ".gemini/commands/catch-up.toml").exists())

    def test_keeps_a_command_that_it_did_not_write(self):
        commands = self.home / ".gemini" / "commands"
        commands.mkdir(parents=True)
        (commands / "mine.toml").write_text('description = "x"\nprompt = "y"\n')
        self.generate()
        self.assertTrue((commands / "mine.toml").exists())

    def test_git_hooks_check_private_terms_and_keep_a_hook_it_did_not_write(self):
        repo = self.ai.parent
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        mine = repo / ".git" / "hooks" / "pre-commit"
        mine.parent.mkdir(exist_ok=True)
        mine.write_text("#!/bin/sh\necho mine\n")
        self.generate()
        self.generate()
        pre_push = repo / ".git" / "hooks" / "pre-push"
        self.assertTrue(pre_push.exists() and os.access(pre_push, os.X_OK), "no pre-push hook")
        out = subprocess.run([str(pre_push), "origin", "url"], input="", cwd=repo, text=True, capture_output=True,
                             env={"HOME": str(self.home), "PATH": os.environ["PATH"]})
        self.assertEqual(out.returncode, 1)  # no term list yet, so the push is blocked
        self.assertIn("private-terms.txt", out.stderr)
        self.assertEqual(mine.read_text(), "#!/bin/sh\necho mine\n")


if __name__ == "__main__":
    unittest.main()

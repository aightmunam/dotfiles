"""Check installer exit codes without touching the live home or network."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class InstallChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.env = {"HOME": str(self.root), "PATH": str(self.bin), "TMPDIR": str(self.root)}
        for name in ["sh", "bash", "mkdir", "rm", "mv", "chmod", "cp", "mktemp", "grep", "sed", "awk", "dirname", "jq"]:
            (self.bin / name).symlink_to(shutil.which(name))
        self.stub("uname", "echo Linux")
        self.stub("rig", "exit 0")
        (self.root / "ai/mcp").mkdir(parents=True)
        for file in ("Makefile", "ai/install-hooks.sh", "ai/verify.sh"):
            shutil.copy(ROOT / file, self.root / file)

    def stub(self, name, body):
        path = self.bin / name
        path.unlink(missing_ok=True)
        path.write_text("#!/bin/sh\n" + body + "\n")
        path.chmod(0o755)

    def invoke(self, *args):
        return subprocess.run(args, cwd=self.root, env=self.env, text=True, capture_output=True)

    def test_setup_stops_after_installer_failure(self):
        self.stub("curl", """for file do :; done
printf 'exit 9\\n' > "$file" """)
        result = self.invoke(shutil.which("make"), "setup")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / ".config/nix/nix.conf").exists())

    def test_codex_download_failure_warns_and_skips_partial_script(self):
        self.stub("curl", """echo 'echo partial > ran'
exit 1""")
        result = self.invoke(shutil.which("make"), "post-install")
        self.assertEqual(result.returncode, 0)
        self.assertIn("codex install failed", result.stdout)
        self.assertFalse((self.root / "ran").exists())

    def test_hook_move_failure_is_reported(self):
        self.stub("curl", 'echo hook > "$4"')
        self.stub("mv", "exit 1")
        result = self.invoke("bash", "ai/install-hooks.sh")
        self.assertEqual(result.returncode, 1)
        self.assertIn("3 item(s) failed", result.stderr)
        self.assertFalse(list((self.root / ".claude/hooks").glob("*.tmp")))

    def wiring(self):
        instructions = self.root / "ai/AGENTS.md"
        instructions.touch()
        store = self.root / ".agents/skills"
        store.mkdir(parents=True)
        for tool in ("claude", "codex", "gemini"):
            folder = self.root / f".{tool}"
            folder.mkdir()
            (folder / ("GEMINI.md" if tool == "gemini" else "AGENTS.md")).symlink_to(instructions)
            (folder / "skills").symlink_to(store)
        (self.root / "ai/mcp/servers.json").write_text('{"servers":{"demo":{}}}')

    def test_dead_link_fails_verification(self):
        self.wiring()
        (self.root / ".codex/AGENTS.md").unlink()
        self.assertNotEqual(self.invoke("bash", "ai/verify.sh").returncode, 0)

    def test_mcp_list_failure_is_not_an_empty_list(self):
        self.wiring()
        self.stub("codex", "exit 9")
        self.assertNotEqual(self.invoke("bash", "ai/verify.sh").returncode, 0)

    def test_require_canonical_mcp_servers_but_allow_local_extras(self):
        self.wiring()
        self.stub("claude", "echo 'local: /bin/demo'")
        self.assertNotEqual(self.invoke("bash", "ai/verify.sh").returncode, 0)
        self.stub("claude", "echo 'local: /bin/helper'; echo 'demo: /bin/tool'")
        self.assertEqual(self.invoke("bash", "ai/verify.sh").returncode, 0)

    def test_instruction_link_must_reach_shared_instructions(self):
        self.wiring()
        link = self.root / ".gemini/GEMINI.md"
        link.unlink()
        link.touch()
        self.assertNotEqual(self.invoke("bash", "ai/verify.sh").returncode, 0)

    def test_real_skills_directory_needs_each_shared_skill(self):
        self.wiring()
        skill = self.root / "ai/skills/demo"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").touch()
        (self.root / ".agents/skills/demo").symlink_to(skill)
        folder = self.root / ".codex/skills"
        folder.unlink()
        folder.mkdir()
        self.assertNotEqual(self.invoke("bash", "ai/verify.sh").returncode, 0)
        (folder / "demo").symlink_to(skill)
        self.assertEqual(self.invoke("bash", "ai/verify.sh").returncode, 0)

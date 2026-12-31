import os
import subprocess
import tempfile
import unittest
from pathlib import Path


class LegacySetup(unittest.TestCase):
    def test_missing_source_preserves_home_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            config = home / ".bashrc"
            config.write_text("local settings")
            vimrc = home / ".vimrc"
            vimrc.write_text("custom mappings")
            script = Path(__file__).resolve().parents[2] / "setup.sh"
            env = {"HOME": tmp, "PATH": os.environ["PATH"], "ZSH_CUSTOM": tmp}
            subprocess.run(
                ["bash", "-c", 'git() { exit 0; }; source "$1"', "bash", script],
                env=env, cwd=home, capture_output=True, check=True,
            )
            self.assertEqual(config.read_text(), "local settings")
            self.assertTrue((home / ".vimrc.backup").exists())
            self.assertEqual((home / ".vimrc.backup").read_text(), "custom mappings")
            self.assertEqual(vimrc.read_bytes(), (script.parent / ".vimrc").read_bytes())

"""Tests for nvim/getlsp.sh (stdlib unittest only)."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "nvim" / "getlsp.sh"
FAKE_CURL = """#!/usr/bin/env bash
out="${@: -1}"
case "$*" in
  *api.github.com*) printf '%s' "$LISTING" > "$out" ;;
  *) printf 'new' > "$out"; exit "$DOWNLOAD_EXIT" ;;
esac
"""


class GetLspTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "lsp").mkdir()
        self.config = self.root / "lsp" / "foo.lua"
        self.config.write_text("old")
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        for name, body in (("curl", FAKE_CURL), ("fzf", "#!/bin/sh\nhead -1\n")):
            (bin_dir / name).write_text(body)
            (bin_dir / name).chmod(0o755)

    def run_script(self, answer, download_exit=0):
        listing = [{"type": "file", "name": "foo.lua", "download_url": "https://example.test/foo.lua"}]
        env = {**os.environ, "PATH": f"{self.root / 'bin'}:{os.environ['PATH']}",
               "LISTING": json.dumps(listing), "DOWNLOAD_EXIT": str(download_exit)}
        return subprocess.run(["bash", str(SCRIPT)], input=answer, cwd=self.root, env=env,
                              capture_output=True, text=True).returncode

    def test_a_failed_download_keeps_the_existing_config(self):
        self.assertEqual(self.run_script("y", download_exit=18), 1)
        self.assertEqual(self.config.read_text(), "old")
        self.assertEqual([p.name for p in self.config.parent.iterdir()], ["foo.lua"])

    def test_yes_replaces_the_config_and_no_keeps_it(self):
        self.assertEqual(self.run_script("n"), 0)
        self.assertEqual(self.config.read_text(), "old")
        self.assertEqual(self.run_script("y"), 0)
        self.assertEqual(self.config.read_text(), "new")


if __name__ == "__main__":
    unittest.main()

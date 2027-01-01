"""Exercise the zsh entry point with a provider installer that detects overlap."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


class TerraformCache(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.env = dict(os.environ, HOME=tmp.name, ZDOTDIR=str(Path(__file__).resolve().parents[2]),
                        PATH=tmp.name + os.pathsep + os.environ["PATH"])
        self.env.pop("TF_PLUGIN_CACHE_DIR", None)
        terraform = self.home / "terraform"
        terraform.write_text("""#!/bin/sh
set -eu
echo "${TF_PLUGIN_CACHE_DIR-unset}"
[ "$1" = init ] || exit 0
mkdir "$TF_PLUGIN_CACHE_DIR/writing" || exit 42
sleep 0.3
rmdir "$TF_PLUGIN_CACHE_DIR/writing"
""")
        terraform.chmod(0o755)

    def test_concurrent_inits_reuse_one_cache_without_overlapping_writes(self):
        runs = [subprocess.Popen(["zsh", "-c", "terraform init"], env=self.env,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                for _ in range(2)]
        results = [run.communicate(timeout=15) for run in runs]
        for run, (out, err) in zip(runs, results):
            self.assertEqual(run.returncode, 0, err)
            self.assertEqual(out.strip(), str(self.home / ".cache/terraform/plugins"))

    def test_cache_is_local_to_init(self):
        output = subprocess.check_output(["zsh", "-c", "terraform validate"], env=self.env, text=True)
        self.assertEqual(output.strip(), "unset")

    def test_explicit_cache_is_preserved(self):
        cache = str(self.home / "custom cache")
        self.env["TF_PLUGIN_CACHE_DIR"] = cache
        output = subprocess.check_output(["zsh", "-c", "terraform -chdir=app init"], env=self.env, text=True)
        self.assertEqual(output.strip(), cache)

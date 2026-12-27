"""Tests for ai/bin/mem (stdlib unittest only). Each test runs the CLI on a temporary HOME."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = str(HERE.parent / "bin" / "mem")


class MemTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)

    def write(self, rel, text):
        path = self.home / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def memory(self, name, text, project="-Users-me-app"):
        return self.write(f".claude/projects/{project}/memory/{name}", text)

    def search(self, *args):
        return subprocess.run(
            [SCRIPT, "search", *args], capture_output=True, text=True,
            env={**os.environ, "HOME": str(self.home)},
        )

    def check(self):
        return subprocess.run(
            [SCRIPT, "check"], capture_output=True, text=True,
            env={**os.environ, "HOME": str(self.home)},
        )

    def page_map(self, *rows):
        self.write("thoughts/global/me/page-map.md", "".join(
            f"| T | https://x.net/wiki/spaces/A/pages/{page} | {checked} | none |\n"
            for page, checked in rows))

    def fake_atl(self, body):
        self.write(".agents/bin/atl", "#!/bin/sh\n" + body).chmod(0o755)

    def test_search_prints_the_path_of_a_matching_memory(self):
        self.memory("reload.md", "A dashboard reload kills the active runs.")
        self.memory("other.md", "Invoices need a tax number.")
        r = self.search("dashboard reload")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("~/.claude/projects/-Users-me-app/memory/reload.md", r.stdout)
        self.assertNotIn("other.md", r.stdout)

    def test_memories_and_thoughts_are_separate_lists(self):
        self.memory("reload.md", "A dashboard reload kills runs.")
        self.write("thoughts/repos/app/shared/plans/plan.md", "dashboard reload " * 50)
        r = self.search("dashboard reload")
        self.assertEqual(r.returncode, 0, r.stderr)
        memories, thoughts = r.stdout.split("## Thoughts")
        self.assertIn("## Memories", memories)
        self.assertIn("memory/reload.md", memories)
        self.assertIn("~/thoughts/repos/app/shared/plans/plan.md", thoughts)
        self.assertNotIn("plan.md", memories)

    def test_query_with_punctuation_is_plain_words(self):
        self.memory("ticket.md", "PLAN-999 needs a backfill.")
        r = self.search("PLAN-999: \"backfill")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("memory/ticket.md", r.stdout)

    def test_no_match_exits_1(self):
        self.memory("other.md", "Invoices need a tax number.")
        r = self.search("kubernetes")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertNotIn("other.md", r.stdout)

    def test_result_shows_the_matching_text(self):
        self.memory("reload.md", "Intro words. " * 60 + "A dashboard reload kills the active runs.")
        r = self.search("reload")
        self.assertIn("kills the active runs", r.stdout)

    def test_index_file_is_not_a_result(self):
        self.memory("MEMORY.md", "- [Reload](reload.md) dashboard reload kills runs")
        self.memory("reload.md", "A dashboard reload kills the active runs.")
        r = self.search("dashboard reload")
        self.assertIn("memory/reload.md", r.stdout)
        self.assertNotIn("memory/MEMORY.md", r.stdout)

    def test_words_in_the_file_name_match(self):
        self.memory("flaky_tests.md", "Run them alone first.")
        r = self.search("flaky")
        self.assertIn("memory/flaky_tests.md", r.stdout)

    def test_each_list_stops_at_five_unless_n_is_given(self):
        for i in range(8):
            self.memory(f"note{i}.md", "dashboard reload")
        self.assertEqual(self.search("reload").stdout.count("memory/note"), 5)
        self.assertEqual(self.search("-n", "7", "reload").stdout.count("memory/note"), 7)

    def test_file_with_invalid_utf8_does_not_stop_the_search(self):
        self.memory("bad.md", "").write_bytes(b"caf\xe9 dashboard reload")
        self.memory("good.md", "dashboard reload")
        r = self.search("reload")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("memory/good.md", r.stdout)
        self.assertIn("memory/bad.md", r.stdout)

    def test_query_with_no_words_is_wrong_usage(self):
        self.memory("reload.md", "dashboard reload")
        r = self.search("...")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)


    def test_check_lists_a_memory_that_names_a_missing_path(self):
        self.write("app/run.sh", "")
        self.memory("MEMORY.md", "- [Old](old.md)\n- [Good](good.md)")
        self.memory("old.md", "Start it with `~/app/gone.sh`.")
        self.memory("good.md", "Start it with `~/app/run.sh`.")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("memory/old.md: missing path ~/app/gone.sh", r.stdout)
        self.assertNotIn("good.md", r.stdout)


    def test_check_lists_a_memory_that_the_index_does_not_name(self):
        self.memory("MEMORY.md", "- [Good](good.md)")
        self.memory("good.md", "Fact.")
        self.memory("lost.md", "Fact.")
        r = self.check()
        self.assertIn("memory/lost.md: not in MEMORY.md", r.stdout)
        self.assertNotIn("good.md", r.stdout)


    def test_check_lists_a_mapped_page_edited_after_its_check(self):
        self.page_map(("11", "2026-05-01"), ("22", "2026-07-01"))
        self.fake_atl("echo Title; echo url; echo 'Last edit: 2026-06-01'")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("pages/11: edited 2026-06-01, checked 2026-05-01", r.stdout)
        self.assertNotIn("pages/22", r.stdout)


    def test_check_names_a_page_that_it_could_not_read(self):
        self.page_map(("11", "2026-05-01"))
        self.fake_atl("echo 'atl: no token' >&2; exit 2")
        r = self.check()
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("pages/11: could not be read", r.stdout)


if __name__ == "__main__":
    unittest.main()

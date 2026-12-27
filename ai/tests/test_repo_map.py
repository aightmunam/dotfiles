"""Tests for ai/bin/repo-map (stdlib unittest only). A fake `gh` on PATH replaces GitHub."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = str(HERE.parent / "bin" / "repo-map")


def repo(name, description=None, readme=None, language="Python", pushed="2026-03-04T10:00:00Z"):
    return {"name": name, "description": description, "pushedAt": pushed,
            "primaryLanguage": language and {"name": language},
            "readme": readme and {"text": readme}}


class RepoMapTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.notes_dir = self.home / "thoughts/global/munammubashir"
        self.notes_dir.mkdir(parents=True)

    def clone(self, directory, url):
        path = self.home / "Developer" / directory
        subprocess.run(["git", "init", "-q", str(path)], check=True)
        subprocess.run(["git", "-C", str(path), "remote", "add", "origin", url], check=True)

    def run_map(self, *repos, gh_exit=0):
        fake = self.home / "bin/gh"
        fake.parent.mkdir(exist_ok=True)
        (self.home / "gh.jsonl").write_text("".join(json.dumps(r) + "\n" for r in repos))
        fake.write_text(f'#!/bin/sh\ncat "$HOME/gh.jsonl"\nexit {gh_exit}\n')
        fake.chmod(0o755)
        return subprocess.run(
            [SCRIPT, "acme"], capture_output=True, text=True,
            env={**os.environ, "HOME": str(self.home),
                 "PATH": f"{fake.parent}:{os.environ['PATH']}"})

    def lines(self, *repos):
        r = self.run_map(*repos)
        self.assertEqual(r.returncode, 0, r.stderr)
        text = (self.notes_dir / "repo-map.md").read_text(encoding="utf-8")
        return [line for line in text.splitlines() if line.startswith("- ")]

    def test_a_line_has_the_name_language_push_date_and_description(self):
        self.assertEqual(self.lines(repo("billing", "Sends invoices")),
                         ["- billing (Python, pushed 2026-03-04): Sends invoices"])

    def test_the_first_readme_prose_follows_the_description(self):
        readme = ("# Billing\n\n[![CI](https://ci/x.svg)](https://ci)\n\n- a list item with many words in it\n\n"
                  "Creates [PDF](https://pdf) invoices for\nfinished orders.\n\nMore text about other things here.\n")
        self.assertEqual(self.lines(repo("billing", "Invoices", readme), repo("bare")), [
            "- billing (Python, pushed 2026-03-04): Invoices. Creates PDF invoices for finished orders.",
            "- bare (Python, pushed 2026-03-04): no description"])

    def test_a_note_replaces_the_text_from_github(self):
        (self.notes_dir / "repo-notes.md").write_text(
            "# Notes\n\n- billing: Owns invoices: PDF and email\n", encoding="utf-8")
        self.assertEqual(self.lines(repo("billing", "Template"), repo("billing-ui", "Web page")), [
            "- billing (Python, pushed 2026-03-04): Owns invoices: PDF and email",
            "- billing-ui (Python, pushed 2026-03-04): Web page"])

    def test_a_cloned_repo_shows_its_local_path(self):
        self.clone("money", "git@github.com:acme/billing.git")
        self.clone("web-fix", "https://github.com/acme/web")
        self.clone("web", "https://github.com/acme/web.git")
        self.clone("shop", "git@github.com:someone/shop.git")
        self.assertEqual(self.lines(repo("billing", "A"), repo("web", "B"), repo("shop", "C")), [
            "- billing (Python, pushed 2026-03-04, ~/Developer/money): A",
            "- web (Python, pushed 2026-03-04, ~/Developer/web): B",
            "- shop (Python, pushed 2026-03-04): C"])

    def test_a_failed_fetch_keeps_the_old_map(self):
        self.lines(repo("billing", "Old"))
        r = self.run_map(repo("billing", "New"), gh_exit=1)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Old", (self.notes_dir / "repo-map.md").read_text(encoding="utf-8"))

    def test_readme_prose_that_two_repos_share_is_left_out(self):
        shared = "# Template\n\nThis is our template for a web page.\n"
        self.assertEqual(self.lines(
            repo("portal", "Customer portal", shared), repo("shop", None, shared),
            repo("mail", None, "Sends all the mail of the shop.")), [
            "- portal (Python, pushed 2026-03-04): Customer portal",
            "- shop (Python, pushed 2026-03-04): no description",
            "- mail (Python, pushed 2026-03-04): Sends all the mail of the shop."])


if __name__ == "__main__":
    unittest.main()

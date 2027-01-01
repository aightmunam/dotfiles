"""Guard: ai/claude/lean.settings.json trims the first prompt and hides nothing the user relies on."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEAN = ROOT / "ai" / "claude" / "lean.settings.json"
TEMPLATE = ROOT / "ai" / "claude" / "settings.json"


class LeanSettingsTest(unittest.TestCase):
    def setUp(self):
        self.lean = json.loads(LEAN.read_text())

    def test_holds_only_the_two_switches(self):
        self.assertEqual(set(self.lean), {"skillOverrides", "deniedMcpServers"})

    def test_every_trimmed_skill_keeps_its_name(self):
        self.assertEqual(set(self.lean["skillOverrides"].values()), {"name-only"})

    def test_repo_skills_keep_their_descriptions(self):
        own = {p.parent.name for p in (ROOT / "ai" / "skills").glob("*/SKILL.md")}
        self.assertTrue(own)
        self.assertEqual(own & set(self.lean["skillOverrides"]), set())

    def test_skills_that_stop_loading_without_a_description_keep_it(self):
        self.assertEqual({"loop", "anthropic-skills:pdf"} & set(self.lean["skillOverrides"]), set())

    def test_docs_and_data_connectors_stay_available(self):
        denied = {s["serverName"] for s in self.lean["deniedMcpServers"]}
        self.assertEqual(denied, {"claude.ai Shopify", "claude.ai Google Calendar", "claude.ai Meetings"})

    def test_off_by_default(self):
        self.assertEqual(set(self.lean) & set(json.loads(TEMPLATE.read_text())), set())


if __name__ == "__main__":
    unittest.main()

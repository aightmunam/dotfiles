"""Tests for ai/claude/hooks/context-reminder.py (stdlib unittest only)."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOK = str(Path(__file__).resolve().parent.parent / "claude" / "hooks" / "context-reminder.py")


def usage_line(tokens, sidechain=False):
    return json.dumps({"type": "assistant", "isSidechain": sidechain, "message": {
        "model": "claude-opus-5-5", "usage": {
            "input_tokens": 10, "cache_creation_input_tokens": 0,
            "cache_read_input_tokens": tokens - 10, "output_tokens": 50}}})


COMPACT = json.dumps({"type": "system", "subtype": "compact_boundary"})


class ContextReminderTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.transcript = self.dir / "t.jsonl"

    def _run(self, lines, session="s1", thread=None, event="UserPromptSubmit", **extra):
        self.transcript.write_text("\n".join(lines) + "\n")
        payload = {"hook_event_name": event, "session_id": session,
                   "transcript_path": str(self.transcript), "prompt": "hi", **extra}
        env = {**os.environ, "TMPDIR": str(self.dir)}
        env.pop("T3CODE_THREAD_ID", None)
        if thread:
            env["T3CODE_THREAD_ID"] = thread
        out = subprocess.run(
            ["python3", "-I", HOOK], input=json.dumps(payload), capture_output=True,
            text=True, env=env)
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout) if out.stdout.strip() else {}

    def test_silent_below_150k(self):
        self.assertEqual(self._run([usage_line(140_000)]), {})

    def test_does_not_tell_the_model(self):
        self.assertNotIn("hookSpecificOutput", self._run([usage_line(160_000)]))

    def test_tells_the_user_above_150k(self):
        out = self._run([usage_line(160_000)])
        self.assertIn("160k", out["systemMessage"])

    def test_reminds_once_per_25k_band(self):
        self.assertTrue(self._run([usage_line(160_000)]))
        self.assertEqual(self._run([usage_line(165_000)]), {})
        self.assertTrue(self._run([usage_line(176_000)]))

    def test_compaction_resets_the_count(self):
        self.assertEqual(self._run([usage_line(160_000), COMPACT]), {})

    def test_reminds_again_after_compaction_and_regrowth(self):
        self.assertTrue(self._run([usage_line(160_000)]))
        self.assertEqual(self._run([usage_line(160_000), COMPACT]), {})
        self.assertTrue(self._run([usage_line(160_000), COMPACT, usage_line(155_000)]))

    def test_ignores_subagent_usage(self):
        self.assertEqual(self._run([usage_line(50_000), usage_line(180_000, sidechain=True)]), {})

    def test_t3_thread_tells_the_model_to_renew(self):
        out = self._run([usage_line(160_000)], thread="th-1")
        hook = out["hookSpecificOutput"]
        self.assertEqual(hook["hookEventName"], "UserPromptSubmit")
        self.assertIn("160k", hook["additionalContext"])
        self.assertIn("handoff/renew.md", hook["additionalContext"])
        self.assertNotIn("systemMessage", out)

    def test_t3_thread_hears_it_during_a_long_turn(self):
        out = self._run([usage_line(160_000)], thread="th-1", event="PostToolUse")
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "PostToolUse")

    def test_both_events_share_one_reminder_per_band(self):
        self.assertTrue(self._run([usage_line(160_000)], thread="th-1", event="PostToolUse"))
        self.assertEqual(self._run([usage_line(165_000)], thread="th-1"), {})

    def test_subagent_tool_call_is_silent_and_keeps_the_reminder(self):
        self.assertEqual(self._run([usage_line(160_000)], thread="th-1", event="PostToolUse",
                                   agent_id="a1"), {})
        self.assertTrue(self._run([usage_line(160_000)], thread="th-1", event="PostToolUse"))

    def test_tool_call_outside_t3_is_silent_and_keeps_the_reminder(self):
        self.assertEqual(self._run([usage_line(160_000)], event="PostToolUse"), {})
        self.assertIn("systemMessage", self._run([usage_line(160_000)]))

    def test_renewal_file_exists(self):
        skills = Path(__file__).resolve().parent.parent / "skills"
        self.assertTrue((skills / "handoff" / "renew.md").is_file())

    def test_seed_settings_run_the_hook_on_both_events(self):
        settings = Path(__file__).resolve().parent.parent / "claude" / "settings.json"
        hooks = json.loads(settings.read_text())["hooks"]
        for event in ("UserPromptSubmit", "PostToolUse"):
            commands = [h["command"] for entry in hooks.get(event, []) if "matcher" not in entry
                        for h in entry["hooks"]]
            self.assertTrue(any("context-reminder.py" in c for c in commands), event)

    def test_finds_the_count_behind_a_large_tool_result(self):
        big = json.dumps({"type": "user", "message": {"content": "x" * 600_000}})
        self.assertTrue(self._run([usage_line(160_000), big]))

    def test_seed_settings_skip_the_slow_python_shim(self):
        settings = Path(__file__).resolve().parent.parent / "claude" / "settings.json"
        hooks = json.loads(settings.read_text())["hooks"]
        commands = [h["command"] for event in hooks.values() for entry in event
                    for h in entry["hooks"] if "context-reminder.py" in h["command"]]
        for command in commands:
            self.assertTrue(command.startswith("/usr/bin/python3 -I "), command)

    def test_missing_transcript_is_silent(self):
        payload = {"session_id": "s", "transcript_path": str(self.dir / "nope.jsonl")}
        out = subprocess.run(["python3", "-I", HOOK], input=json.dumps(payload),
                             capture_output=True, text=True, env={**os.environ, "TMPDIR": str(self.dir)})
        self.assertEqual((out.returncode, out.stdout.strip()), (0, ""))


if __name__ == "__main__":
    unittest.main()

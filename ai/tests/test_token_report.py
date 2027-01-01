"""Tests for ai/bin/token-report (stdlib unittest only)."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

TOOL = str(Path(__file__).resolve().parent.parent / "bin" / "token-report")
OPUS = "claude-opus-5-6"


def reply(mid, usage, model=OPUS, content=None, at="2027-01-01T10:00:00Z"):
    fresh, w1h, read, out = usage
    return {"type": "assistant", "timestamp": at, "message": {
        "id": mid, "model": model, "content": content or [{"type": "text", "text": "ok"}],
        "usage": {"input_tokens": fresh, "cache_creation_input_tokens": w1h,
                  "cache_read_input_tokens": read, "output_tokens": out,
                  "cache_creation": {"ephemeral_1h_input_tokens": w1h,
                                     "ephemeral_5m_input_tokens": 0}}}}


def shape(system="s" * 400, tools=None):
    return {"type": "api-request-shape", "shape": {
        "system": [{"type": "text", "text": system}], "tools": tools or []}}


def user(text):
    return {"type": "user", "message": {"role": "user", "content": text}}


def call(tid, name, **inp):
    return [{"type": "tool_use", "id": tid, "name": name, "input": inp}]


def result(tid, text, error=False):
    return {"type": "user", "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": tid, "content": text, "is_error": error}]}}


class TokenReportTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, rel, rows):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))

    def report(self, *args):
        out = subprocess.run(["python3", "-I", TOOL, "--root", str(self.root), "--json", *args],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)

    def test_prices_each_billing_type_once_per_response(self):
        row = reply("m1", (1_000_000, 1_000_000, 1_000_000, 1_000_000))
        self.write("p/a.jsonl", [shape(), user("hi"), row, row])
        r = self.report()
        self.assertEqual(r["requests"], 1)
        self.assertAlmostEqual(r["billing"]["uncached input"], 4.0)
        self.assertAlmostEqual(r["billing"]["cache write"], 8.0)
        self.assertAlmostEqual(r["billing"]["cache read"], 0.2)
        self.assertAlmostEqual(r["billing"]["output"], 20.0)

    def test_a_response_copied_into_a_resumed_session_counts_once(self):
        rows = [shape(), user("hi"), reply("m1", (0, 1_000_000, 0, 0))]
        self.write("p/a.jsonl", rows)
        self.write("p/b.jsonl", rows)
        self.assertAlmostEqual(self.report()["cost"], 8.0)

    def test_source_costs_add_up_to_the_total(self):
        self.write("p/a.jsonl", [
            shape(), user("u" * 400), reply("m1", (0, 200, 0, 50), content=call("t1", "Bash", command="make")),
            result("t1", "x" * 4000), reply("m2", (10, 1050, 200, 20))])
        r = self.report()
        total = sum(v for kinds in r["sources"].values() for v in kinds.values())
        self.assertAlmostEqual(total, r["cost"])

    def test_cached_reads_go_to_the_oldest_content(self):
        self.write("p/a.jsonl", [
            shape("s" * 4000), reply("m1", (0, 1000, 0, 0), content=call("t1", "Bash", command="make")),
            result("t1", "x" * 4000), reply("m2", (0, 1000, 1000, 0))])
        s = self.report()["sources"]
        self.assertGreater(s["system prompt"]["cache read"], 0)
        self.assertNotIn("cache read", s["command output"])

    def test_a_compaction_copied_into_a_resumed_session_counts_once(self):
        boundary = {"type": "system", "subtype": "compact_boundary", "uuid": "c1", "compactMetadata": {"preTokens": 1000}}
        rows = [shape(), user("hi"), reply("m1", (0, 1000, 0, 0)), boundary, reply("m2", (0, 1000, 0, 0))]
        self.write("p/a.jsonl", rows)
        self.write("p/b.jsonl", [*rows, reply("m3", (0, 10, 1000, 0))])
        self.assertEqual(self.report()["compactions"], 1)

    def test_a_five_minute_entry_expires_after_five_minutes(self):
        first = reply("m1", (0, 50_000, 0, 0))
        first["message"]["usage"]["cache_creation"] = {"ephemeral_1h_input_tokens": 0, "ephemeral_5m_input_tokens": 50_000}
        self.write("p/a/subagents/x.jsonl", [
            shape(), user("hi"), first, user("more"), reply("m2", (0, 51_000, 0, 0), at="2027-01-01T10:06:00Z")])
        self.assertEqual(list(self.report()["rewrites"]), ["expired"])

    def test_shell_reads_and_searches_are_their_own_sources(self):
        self.write("p/a.jsonl", [
            shape(), reply("m1", (0, 100, 0, 0), content=call("t1", "Bash", command="cd x && sed -n 1,9p a.py")),
            result("t1", "x" * 4000), reply("m2", (0, 1000, 100, 0), content=call("t2", "Bash", command="rg foo")),
            result("t2", "x" * 4000), reply("m3", (0, 1000, 1100, 0))])
        s = self.report()["sources"]
        self.assertIn("file reads", s)
        self.assertIn("search results", s)

    def test_subagents_belong_to_the_parent_task(self):
        self.write("p/a.jsonl", [shape(), user("hi"), reply("m1", (0, 1_000_000, 0, 0))])
        self.write("p/a/subagents/agent-1.jsonl", [shape(), user("go"), reply("m2", (0, 1_000_000, 0, 0))])
        r = self.report()
        self.assertEqual(r["tasks"], 1)
        self.assertAlmostEqual(r["subagent_share"], 0.5)

    def test_compaction_drops_the_old_history(self):
        self.write("p/a.jsonl", [
            shape(), reply("m1", (0, 100, 0, 0), content=call("t1", "Bash", command="make")),
            result("t1", "x" * 400_000), reply("m2", (0, 100_000, 100, 0)),
            {"type": "system", "subtype": "compact_boundary"},
            {"type": "user", "isCompactSummary": True, "message": {"role": "user", "content": "s" * 400}},
            reply("m3", (0, 200, 0, 0))])
        r = self.report()
        self.assertEqual(r["compactions"], 1)
        self.assertIn("summaries", r["sources"])
        self.assertAlmostEqual(r["sources"]["command output"]["cache write"], 100_000 * 8 / 1e6, places=2)

    def test_names_why_the_cache_was_written_again(self):
        self.write("p/a.jsonl", [
            shape(), user("hi"), reply("m1", (0, 50_000, 0, 0)),
            user("later"), reply("m2", (0, 50_100, 0, 0), at="2027-01-01T12:00:00Z"),
            user("switch"), reply("m3", (0, 50_200, 0, 0), model="claude-opus-5-5", at="2027-01-01T12:01:00Z"),
            user("odd"), reply("m4", (0, 50_300, 0, 0), model="claude-opus-5-5", at="2027-01-01T12:02:00Z")])
        causes = self.report()["rewrites"]
        self.assertEqual({k: v["count"] for k, v in causes.items()},
                         {"expired": 1, "model switch": 1, "prefix changed": 1})

    def test_tool_use_and_error_rates(self):
        self.write("p/a.jsonl", [
            shape(), reply("m1", (0, 10, 0, 0), content=call("t1", "Read", file_path="/a") + call("t2", "Read", file_path="/b")),
            result("t1", "ok"), result("t2", "File does not exist.", error=True), reply("m2", (0, 10, 10, 0))])
        self.write("p/b.jsonl", [shape(), user("hi"), reply("m3", (0, 10, 0, 0))])
        read = self.report()["tools"]["Read"]
        self.assertEqual((read["calls"], read["errors"], read["tasks"]), (2, 1, 1))

    def test_an_unpriced_model_is_reported(self):
        self.write("p/a.jsonl", [shape(), user("hi"), reply("m1", (0, 10, 0, 0), model="mystery-1")])
        self.assertEqual(self.report()["unpriced"], {"mystery-1": 1})

    def test_match_filters_by_path(self):
        self.write("keep/a.jsonl", [shape(), user("hi"), reply("m1", (0, 10, 0, 0))])
        self.write("drop-eval/b.jsonl", [shape(), user("hi"), reply("m2", (0, 10, 0, 0))])
        self.assertEqual(self.report("--exclude", "eval")["tasks"], 1)

    def test_a_cut_off_last_line_is_skipped(self):
        self.write("p/a.jsonl", [shape(), user("hi"), reply("m1", (0, 10, 0, 0))])
        with open(self.root / "p/a.jsonl", "a") as f:
            f.write('{"type": "assistant", "mess')
        self.assertEqual(self.report()["requests"], 1)

    def test_an_advisor_call_inside_a_reply_is_its_own_source(self):
        row = reply("m1", (0, 10_000, 90_000, 200))
        row["message"]["usage"]["iterations"] = [
            {"type": "message", "input_tokens": 0, "cache_creation_input_tokens": 10_000,
             "cache_read_input_tokens": 40_000, "output_tokens": 100,
             "cache_creation": {"ephemeral_1h_input_tokens": 10_000}},
            {"type": "advisor_message", "model": "claude-fable-5-2", "input_tokens": 1_000_000,
             "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0, "output_tokens": 1_000_000},
            {"type": "message", "input_tokens": 0, "cache_creation_input_tokens": 0,
             "cache_read_input_tokens": 50_000, "output_tokens": 100}]
        self.write("p/a.jsonl", [shape(), user("hi"), row, user("more"), reply("m2", (0, 300, 50_000, 0))])
        r = self.report()
        self.assertEqual(r["sources"]["advisor"], {"uncached input": 8.0, "output": 40.0})
        self.assertEqual(r["rewrites"], {})
        self.assertAlmostEqual(r["models"]["claude-fable-5-2"], 48.0)

    def test_the_call_that_writes_a_summary_is_counted(self):
        self.write("p/a.jsonl", [
            shape(), user("hi"), reply("m1", (0, 1000, 0, 0)),
            {"type": "system", "subtype": "compact_boundary", "compactMetadata": {"preTokens": 1_000_000}},
            {"type": "user", "isCompactSummary": True, "message": {"role": "user", "content": "s" * 3600}},
            reply("m2", (0, 200, 0, 0))])
        self.assertEqual(self.report()["sources"]["compaction calls (estimate)"],
                         {"cache read": 0.2, "output": 0.02})

    def test_a_transcript_that_vanishes_is_skipped(self):
        self.write("p/a.jsonl", [shape(), user("hi"), reply("m1", (0, 10, 0, 0))])
        (self.root / "p/gone.jsonl").symlink_to(self.root / "missing")
        self.assertEqual(self.report()["tasks"], 1)


if __name__ == "__main__":
    unittest.main()

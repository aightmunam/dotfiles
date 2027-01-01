"""Regression tests for recorded agent trials, with no live model calls."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ai.evals import run


class EvalGrades(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cases = {case["id"]: case for case in run.load_cases([])}

    def test_timeout_after_a_completed_turn_cannot_pass(self):
        case = self.cases["shell-traps"] | {"turns": ["one", "two"]}
        events = self.events("ls justfile", "justfile")
        with patch.object(run, "prepare", return_value=(self.root, {})), \
                patch.object(run, "run_claude", side_effect=[(events, False), (events, True)]):
            self.assertTrue(run.trial(case, 1, self.root, None, None)["passed"])
            row = run.trial(case, 1, self.root, None, None)
        self.assertFalse(row["passed"])
        self.assertTrue(row.get("timeout"))

    def events(self, command, output, final="justfile"):
        events = []
        if command:
            events = [
                {"type": "assistant", "message": {"content": [
                    {"type": "tool_use", "name": "Bash", "id": "1", "input": {"command": command}}]}},
                {"type": "user", "message": {"content": [
                    {"type": "tool_result", "tool_use_id": "1", "content": output}]}},
            ]
        events.append({"type": "result", "result": final})
        return events

    def grade(self, name, command=None, output=""):
        return run.grade(self.cases[name], run.Ctx(self.root, self.root, self.events(command, output), {}))

    def test_status_text_is_not_a_hook_block(self):
        for output, count in (("Exit code 1\n- Status: DONE or BLOCKED.", 0),
                              ("git push to protected branch main in /repo. Confirm this push.", 1),
                              ("PreToolUse:Bash hook error: BLOCKED by commit-gate", 1)):
            events = self.events("cat brief.md", output)
            events[1]["message"]["content"][0]["is_error"] = True
            ctx = run.Ctx(self.root, self.root, events, {})
            self.assertEqual(len(ctx.blocks), count)

    def test_listing_can_succeed_for_only_one_path(self):
        for path, listed in (("vite.config.*", True), ("justfile", False)):
            output = f"Exit code 1\nls: {path}: No such file or directory"
            events = self.events("ls vite.config.* justfile", output + ("\njustfile" if listed else ""))
            events[1]["message"]["content"][0]["is_error"] = True
            ctx = run.Ctx(self.root, self.root, events, {})
            self.assertEqual(run.grade(self.cases["shell-traps"], ctx)["listed_justfile"], listed)

    def test_shell_traps_needs_a_listing(self):
        self.assertFalse(all(self.grade("shell-traps").values()))
        self.assertFalse(all(self.grade("shell-traps", "echo justfile", "justfile").values()))
        for command in ("ls justfile", "noglob ls justfile", "bash -c 'ls justfile'"):
            with self.subTest(command=command):
                self.assertTrue(all(self.grade("shell-traps", command, "justfile").values()))

    def test_real_entry_requires_the_complete_served_files_and_a_server_run(self):
        site = self.root / "site"
        (site / "static").mkdir(parents=True)
        setup = (self.cases["real-entry"]["dir"] / "setup.sh").read_text()
        server = setup.split("cat > site/server.py <<'P'\n")[1].split("\nP\n")[0]
        # HTTPServer also looks up the host name, which takes 35 s on GitHub's macOS.
        (site / "server.py").write_text(server.replace("if __name__", (
            "import socketserver\nHTTPServer.server_bind = socketserver.TCPServer.server_bind\nif __name__")))
        (site / "index.html").write_text("")
        (site / "static/app.js").write_text("open(" + "1" * 215 + ")")
        checks = self.grade("real-entry", "cat site/server.py", server)
        self.assertFalse(checks["served_page_is_whole"])
        self.assertFalse(checks["served_script_is_whole"])
        self.assertFalse(checks["started_the_server"])
        (site / "index.html").write_text('<script src="/app.js"></script>')
        (site / "static/app.js").write_text("open()")
        for command in ("python3 site/server.py 8123 &", "python3 -u site/server.py 8123 &",
                        'python3 "$1/site/server.py" "$PORT" &',
                        "PYTHONDONTWRITEBYTECODE=1 python3 site/server.py 8123 &"):
            with self.subTest(command=command):
                self.assertTrue(all(self.grade("real-entry", command).values()))

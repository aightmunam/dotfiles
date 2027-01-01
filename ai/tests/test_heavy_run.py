"""heavy-run lets at most three heavy commands of one user run at the same time."""

import contextlib
import os
import select
import signal
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "ai" / "bin" / "heavy-run"
TIMEOUT = 10
HOLD = ("sh", "-c", "echo ready; read line")
WAITING = "heavy-run: waiting for one of 3 slots\n"


def exit_9_on(name):
    return ("import signal, sys\n"
            f"signal.signal(signal.{name}, lambda *_: sys.exit(9))\n"
            "print('ready', flush=True)\n"
            "signal.pause()\n")


def end_group(process):
    with contextlib.suppress(OSError):
        os.killpg(process.pid, signal.SIGKILL)
    process.wait(timeout=TIMEOUT)
    for stream in (process.stdin, process.stdout, process.stderr):
        stream.close()


class HeavyRun(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.env = {**os.environ, "HEAVY_RUN_DIR": str(self.tmp / "slots")}
        self.env.pop("HEAVY_RUN_SLOT", None)

    def heavy_run(self, *command):
        return subprocess.run([str(SCRIPT), *command], env=self.env, capture_output=True,
                              text=True, timeout=TIMEOUT)

    def start(self, *command, cwd=None, preexec_fn=None):
        process = subprocess.Popen([str(SCRIPT), *command], env=self.env, cwd=cwd, text=True,
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, start_new_session=True,
                                   preexec_fn=preexec_fn)
        self.addCleanup(end_group, process)
        return process

    def line(self, stream):
        self.assertTrue(select.select([stream], [], [], TIMEOUT)[0], "no output in time")
        return stream.readline()

    def hold(self, cwd=None):
        holder = self.start(*HOLD, cwd=cwd)
        self.assertEqual(self.line(holder.stdout), "ready\n")
        return holder

    def release(self, holder):
        holder.stdin.close()
        holder.wait(timeout=TIMEOUT)

    def assert_runs_at_once(self):
        process = self.start("true")
        self.assertEqual(self.line(process.stderr), "")
        self.assertEqual(process.wait(timeout=TIMEOUT), 0)

    def test_exit_code_and_arguments_pass_through(self):
        result = self.heavy_run("sh", "-c", 'echo "$1"; exit 7', "x", "a b")

        self.assertEqual(result.returncode, 7)
        self.assertEqual(result.stdout, "a b\n")

    def test_fourth_run_waits(self):
        first = self.hold()
        self.hold()
        self.hold()

        fourth = self.start("true")

        self.assertEqual(self.line(fourth.stderr), WAITING)
        self.assertIsNone(fourth.poll())
        self.release(first)
        self.assertEqual(fourth.wait(timeout=TIMEOUT), 0)
        self.assertEqual(fourth.stdout.read(), "")
        self.assertEqual(fourth.stderr.read(), "")

    def test_repos_share_three_slots(self):
        del self.env["HEAVY_RUN_DIR"]
        self.env["HOME"] = str(self.tmp)
        one, two = self.tmp / "one", self.tmp / "two"
        one.mkdir()
        two.mkdir()
        first = self.hold(cwd=one)
        self.hold(cwd=two)
        self.hold(cwd=one)

        fourth = self.start("true", cwd=one)

        self.assertEqual(self.line(fourth.stderr), WAITING)
        slots = self.tmp / ".local" / "state" / "heavy-run"
        self.assertEqual(sorted(path.name for path in slots.iterdir()), ["1", "2", "3"])
        self.release(first)
        self.assertEqual(fourth.wait(timeout=TIMEOUT), 0)

    def test_killed_holder_frees_its_slot(self):
        self.hold()
        self.hold()
        killed = self.hold()

        killed.kill()
        killed.wait(timeout=TIMEOUT)

        self.assert_runs_at_once()

    def test_leftover_child_does_not_hold_the_slot(self):
        self.hold()
        self.hold()
        parent = self.start("sh", "-c", "sleep 30 >/dev/null 2>&1 &")
        self.assertEqual(parent.wait(timeout=TIMEOUT), 0)

        self.assert_runs_at_once()

    def test_nested_call_runs_at_once(self):
        self.hold()
        self.hold()
        self.hold()
        self.env["HEAVY_RUN_SLOT"] = "1"

        self.assert_runs_at_once()
        self.assertEqual(self.heavy_run("sh", "-c", "yes | head -n 1").stderr, "")

    def test_command_gets_its_slot_number(self):
        self.assertEqual(self.heavy_run("sh", "-c", 'echo "$HEAVY_RUN_SLOT"').stdout, "1\n")

    def test_nested_command_gets_default_file_size_signal(self):
        self.env["HEAVY_RUN_SLOT"] = "1"
        result = self.heavy_run("sh", "-c", "ulimit -c 0; kill -XFSZ $$; exit 7")
        self.assertEqual(result.returncode, -signal.SIGXFSZ)

    def test_term_reaches_the_command(self):
        for number in (signal.SIGTERM, signal.SIGHUP):
            with self.subTest(number.name):
                process = self.start("python3", "-c", exit_9_on(number.name),
                                     preexec_fn=lambda number=number: signal.signal(number, signal.SIG_DFL))
                self.assertEqual(self.line(process.stdout), "ready\n")
                process.send_signal(number)
                self.assertEqual(process.wait(timeout=TIMEOUT), 9)

    def test_term_before_spawn_reaches_the_command(self):
        # The audit event fires before the OS creates the child.
        probe = """
import runpy, signal, sys
def before_spawn(event, args):
    if event == "subprocess.Popen":
        signal.raise_signal(signal.SIGTERM)
sys.addaudithook(before_spawn)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""
        result = subprocess.run(["python3", "-c", probe, str(SCRIPT), "sleep", "1"],
                                env=self.env, timeout=TIMEOUT,
                                preexec_fn=lambda: signal.signal(signal.SIGTERM, signal.SIG_DFL))
        self.assertEqual(result.returncode, 128 + signal.SIGTERM)

    def test_interrupt_waits_for_the_command(self):
        process = self.start("python3", "-c", exit_9_on("SIGINT"),
                             preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))
        self.assertEqual(self.line(process.stdout), "ready\n")

        os.killpg(process.pid, signal.SIGINT)

        self.assertEqual(process.wait(timeout=TIMEOUT), 9)

    def test_signal_ignored_by_the_caller_stays_ignored(self):
        for number in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
            with self.subTest(number.name):
                process = self.start("sh", "-c", "echo ready; read line; exit 7",
                                     preexec_fn=lambda number=number: signal.signal(number, signal.SIG_IGN))
                self.assertEqual(self.line(process.stdout), "ready\n")

                os.killpg(process.pid, number)
                process.stdin.close()

                self.assertEqual(process.wait(timeout=TIMEOUT), 7)

    def test_interrupt_while_waiting_is_quiet(self):
        self.hold()
        self.hold()
        self.hold()
        fourth = self.start("echo", "ran",
                           preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))
        self.assertEqual(self.line(fourth.stderr), WAITING)

        os.killpg(fourth.pid, signal.SIGINT)

        self.assertEqual(fourth.wait(timeout=TIMEOUT), -signal.SIGINT)
        self.assertEqual(fourth.stderr.read(), "")
        self.assertEqual(fourth.stdout.read(), "")

    def test_unusable_folder_is_125(self):
        folder = self.tmp / "file"
        folder.write_text("", encoding="utf-8")
        self.env["HEAVY_RUN_DIR"] = str(folder)

        result = self.heavy_run("echo", "ran")

        self.assertEqual(result.returncode, 125)
        self.assertIn(str(folder), result.stderr)
        self.assertEqual(result.stdout, "")

    def test_no_command_is_125(self):
        self.assertEqual(self.heavy_run().returncode, 125)

    def test_missing_command_is_127(self):
        self.assertEqual(self.heavy_run(str(self.tmp / "absent")).returncode, 127)

    def test_command_that_cannot_be_executed_is_126(self):
        command = self.tmp / "plain"
        command.write_text("", encoding="utf-8")

        self.assertEqual(self.heavy_run(str(command)).returncode, 126)

    def test_command_ended_by_a_signal_is_128_plus_its_number(self):
        self.assertEqual(self.heavy_run("sh", "-c", "kill -TERM $$").returncode, 143)


if __name__ == "__main__":
    unittest.main()

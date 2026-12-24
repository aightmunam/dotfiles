"""Tests for ai/bin/plan-lint (stdlib unittest only)."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = str(HERE.parent / "bin" / "plan-lint")
FIXTURES = HERE / "fixtures"
GRIMOIRE = Path(os.environ.get("GRIMOIRE_DIR", Path.home() / "Developer" / "grimoire"))
HAVE_GRIMOIRE = (GRIMOIRE / ".venv" / "bin" / "python").exists()


def run(*args, **env):
    return subprocess.run(
        [SCRIPT, *args],
        capture_output=True,
        text=True,
        env={**os.environ, **env},
    )


@unittest.skipUnless(HAVE_GRIMOIRE, "Grimoire venv not installed")
class PlanLintTest(unittest.TestCase):
    def test_good_plan_exits_0(self):
        r = run(str(FIXTURES / "plan_good.md"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout, "")

    def test_bad_plan_exits_1_and_names_each_defect(self):
        path = str(FIXTURES / "plan_bad_path.md")
        r = run(path)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for text in (
            "ai/example/bare.py, not mentioned in the body",
            "ai/example/ghost.py, not mentioned in the body",
            "unknown change",
            'has no "## Phase 2" section',
        ):
            with self.subTest(text=text):
                self.assertIn(text, r.stdout)
        self.assertTrue(r.stdout.strip())
        self.assertTrue(all(l.startswith(path + ": ") for l in r.stdout.splitlines()))

    def test_plan_without_manifest_exits_1(self):
        body = (FIXTURES / "plan_good.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            bare = Path(tmp) / "bare.md"
            bare.write_text(body.split("\n---\n", 1)[1], encoding="utf-8")
            r = run(str(bare))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("kind: plan", r.stdout)

    def test_text_before_manifest_exits_1(self):
        body = (FIXTURES / "plan_good.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            late = Path(tmp) / "late.md"
            late.write_text("Here is the plan.\n\n" + body, encoding="utf-8")
            r = run(str(late))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("line 1", r.stdout)

    def test_good_steps_exit_0(self):
        r = run(str(FIXTURES / "plan_steps_good.md"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout, "")

    def test_bad_steps_exit_1_and_name_each_defect(self):
        path = str(FIXTURES / "plan_steps_bad.md")
        r = run(path)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        lines = r.stdout.splitlines()
        self.assertTrue(all(l.startswith(path + ": ") for l in lines), r.stdout)
        expected = [
            "line 20: Step 1: test step names no test in backticks",
            "line 20: Step 1: test step has no literal expected value",
            "line 21: Step 2: test step has no literal expected value",
            "line 22: Step 3: code step has no signature name(params) -> type",
            "line 23: Step 4: code step names no file path",
            "line 25: checkbox step: code step has no signature name(params) -> type",
            "line 25: checkbox step: code step names no file path",
            "line 26: checkbox step: test step names no test in backticks",
            "line 26: checkbox step: test step has no literal expected value",
            "line 27: checkbox step: code step has no signature name(params) -> type",
            "line 28: checkbox step: code step has no signature name(params) -> type",
            "line 29: checkbox step: code step has no signature name(params) -> type",
            "line 29: checkbox step: code step names no file path",
            "line 35: checkbox step: test step names no test in backticks",
        ]
        self.assertEqual([l[len(path) + 2:] for l in lines], expected)

    def test_non_utf8_file_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "latin1.md"
            bad.write_bytes(b"\xff\xfe not utf8 \x80")
            r = run(str(bad))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("internal error", r.stderr)


def phase_plan(*phases):
    """Build a plan from (blocked_by, files, consumes, produces) tuples."""
    manifest, body = [], []
    for n, (blocked, files, consumes, produces) in enumerate(phases, 1):
        manifest.append(f"  - id: P{n}\n    title: Part {n}\n    files:")
        manifest += [f'      - {{path: "{f}", change: modified}}' for f in files]
        body.append(f"## Phase {n}: Part {n}\n")
        if blocked is not None:
            body.append(f"**Blocked by:** {blocked}\n")
        body += [f"**File**: `{f}`\n" for f in files]
        body.append(f"**Interfaces:**\n- Consumes: {consumes}.\n- Produces: {produces}.\n")
    head = "---\nkind: plan\ntitle: T\nrepo: r\ndate: 2026-12-24\nstatus: draft\nphases:\n"
    graph = "```mermaid\nflowchart LR\n  a[\"A\"] --> b[\"B\"]\n```\n"
    return (head + "\n".join(manifest) + "\n---\n\n# T\n\n## Before -> After\n\n### Before\n" + graph
            + "\n### After\n" + graph + "\n" + "\n".join(body))


@unittest.skipUnless(HAVE_GRIMOIRE, "Grimoire venv not installed")
class PhaseOrderTest(unittest.TestCase):
    BASE = ("none.", ["a.ts"], "none", "`Panel`")

    def lint(self, *phases):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan.md"
            path.write_text(phase_plan(*phases), encoding="utf-8")
            r = run(str(path))
            return r.returncode, r.stdout.replace(f"{path}: ", "").splitlines()

    def test_independent_phases_pass_and_are_printed(self):
        got = self.lint(self.BASE, ("P1.", ["b.ts"], "`Panel` (P1)", "`B`"),
                        ("P1.", ["c.ts"], "`Panel` (P1)", "`C`"))
        self.assertEqual(got, (0, ["parallel: P2, P3"]))

    def test_shared_file_needs_a_blocker(self):
        got = self.lint(self.BASE, ("P1.", ["b.ts", "App.tsx"], "`Panel` (P1)", "`B`"),
                        ("P1.", ["c.ts", "App.tsx"], "`Panel` (P1)", "`C`"))
        self.assertEqual(got, (1, ["P2 and P3 both change App.tsx, and neither blocks the other"]))

    def test_shared_file_passes_through_a_chain(self):
        got = self.lint(("none.", ["a.ts", "App.tsx"], "none", "`Panel`"),
                        ("P1.", ["b.ts"], "`Panel` (P1)", "`B`"),
                        ("P2.", ["App.tsx"], "`B` (P2)", "`C`"))
        self.assertEqual(got, (0, []))

    def test_consumed_name_needs_a_blocker(self):
        for consumes in ("`Panel` (P1)", "`Panel`", "`Panel`\n  from the first part"):
            with self.subTest(consumes=consumes):
                got = self.lint(self.BASE, ("none.", ["b.ts"], consumes, "`B`"))
                self.assertEqual(got, (1, ["P2 consumes from P1, and P1 does not block it"]))

    def test_needless_blocker_fails_unless_it_has_a_reason(self):
        for blocked, want in (("P1.", (1, ["P2 is blocked by P1 with no consumed name and no (reason)"])),
                              ("P1 (user approval).", (0, []))):
            with self.subTest(blocked=blocked):
                self.assertEqual(self.lint(self.BASE, (blocked, ["b.ts"], "none", "`B`")), want)

    def test_shared_file_alone_is_not_a_reason_to_block(self):
        got = self.lint(self.BASE, ("P1.", ["App.tsx"], "`Panel` (P1)", "`B`"),
                        ("P2.", ["App.tsx"], "`Panel` (P1)", "`C`"))
        self.assertEqual(got, (1, ["P3 is blocked by P2 only by App.tsx: move the shared edit to an earlier "
                                   "phase that blocks both, or give a (reason)"]))

    def test_phase_id_after_the_blocker_list_fails(self):
        got = self.lint(self.BASE, ("none (parallel with P1).", ["b.ts"], "none", "`B`"),
                        ("P1. The last check also needs P2.", ["c.ts"], "`Panel` (P1)", "`C`"))
        self.assertEqual(got, (1, ["P3 names P2 after its **Blocked by:** list: put it in the list or in a (reason)"]))

    def test_consumes_without_a_colon_is_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan.md"
            text = phase_plan(self.BASE, ("P1.", ["b.ts"], "Panel from P1", "`B`"))
            path.write_text(text.replace("Consumes: Panel", "Consumes Panel"), encoding="utf-8")
            r = run(str(path))
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_missing_line_unknown_blocker_and_loop_fail(self):
        cases = (
            ((None, ["b.ts"], "none", "`B`"), "P2 has no readable **Blocked by:** line"),
            (("soon.", ["b.ts"], "none", "`B`"), "P2 has no readable **Blocked by:** line"),
            (("P9 (x).", ["b.ts"], "none", "`B`"), "P2 is blocked by P9, which is not in the plan"),
            (("P2 (x).", ["b.ts"], "none", "`B`"), "P2 blocks itself through a loop"),
        )
        for phase, want in cases:
            with self.subTest(want=want):
                self.assertEqual(self.lint(self.BASE, phase), (1, [want]))


class PlanLintEnvTest(unittest.TestCase):
    def test_missing_grimoire_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = run(str(FIXTURES / "plan_good.md"), GRIMOIRE_DIR=tmp)
        self.assertEqual(r.returncode, 2)
        self.assertIn("Grimoire", r.stderr)

    def test_grimoire_without_parser_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            bindir = Path(tmp) / ".venv" / "bin"
            bindir.mkdir(parents=True)
            (bindir / "python").symlink_to(shutil.which("python3"))
            r = run(str(FIXTURES / "plan_good.md"), GRIMOIRE_DIR=tmp)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("internal error", r.stderr)

    def test_help_exits_0_and_prints_usage(self):
        for flag in ("-h", "--help"):
            with self.subTest(flag=flag):
                r = run(flag)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertTrue(r.stdout.startswith("usage: plan-lint FILE..."), r.stdout)
                self.assertEqual(r.stderr, "")

    def test_missing_input_file_exits_2(self):
        r = run(str(FIXTURES / "does_not_exist.md"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("does_not_exist.md", r.stderr)


if __name__ == "__main__":
    unittest.main()

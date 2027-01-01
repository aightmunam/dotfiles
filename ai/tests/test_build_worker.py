"""Guard: each build brief makes the worker file read its first instruction.

The fenced brief is what a fresh agent sees. Its first line after the title
heading must send that agent to worker.md, which holds the rules that every
build dispatch shares. The file it names must exist next to the briefs.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD_DIR = ROOT / "ai" / "skills" / "build"
BRIEFS = ("brief-template.md", "reviewer-brief.md")
WORKER = "worker.md"
READ_LINE = f"Read <build dir>/{WORKER} before anything else."
FENCE_RE = re.compile(r"^````markdown\n(.*?)^````$", re.DOTALL | re.MULTILINE)


def first_instruction(text):
    """Return the first line of the fenced brief that is not blank or a heading."""
    match = FENCE_RE.search(text)
    if not match:
        return None
    for line in match.group(1).splitlines():
        if line.strip() and not line.startswith("#"):
            return line.strip()
    return None


def check_brief(path):
    first = first_instruction(path.read_text(encoding="utf-8"))
    if first != READ_LINE:
        return [f"{path.name}: first instruction is {first!r}, not {READ_LINE!r}"]
    return []


class BuildWorkerGuard(unittest.TestCase):
    def test_worker_file_exists(self):
        self.assertTrue((BUILD_DIR / WORKER).is_file(), f"missing {BUILD_DIR / WORKER}")

    def test_briefs_read_worker_first(self):
        for name in BRIEFS:
            with self.subTest(brief=name):
                self.assertEqual(check_brief(BUILD_DIR / name), [])


class BuildWorkerSelfCheck(unittest.TestCase):
    """The check must fail on a brief whose first instruction is something else."""

    def brief(self, tmp_name, body):
        path = Path(self.tmp) / tmp_name
        path.write_text(f"# T\n\n````markdown\n# Brief\n\n{body}\n````\n", encoding="utf-8")
        return path

    def setUp(self):
        import tempfile

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name

    def test_other_first_line_fails(self):
        path = self.brief("bad.md", f"## Goal\n\nDo the work.\n\n{READ_LINE}")
        self.assertEqual(len(check_brief(path)), 1)

    def test_read_line_first_passes(self):
        path = self.brief("good.md", f"{READ_LINE}\n\n## Goal\n\nDo the work.")
        self.assertEqual(check_brief(path), [])


if __name__ == "__main__":
    unittest.main()

"""Guard: ai/AGENTS.md stays under a byte budget.

Every Claude Code, Codex and Gemini session loads ai/AGENTS.md in full.
Each byte costs context in every session. Put task-specific judgment in
the skill or the principle file that needs it, not in AGENTS.md.
The budget is the size after the 2026-12-19 cut plus about 5%.
Raise it only with a reason in the commit message.
2026-12-31: raised from 13200 for the reply limits and `## Check the source`.
In Claude Code the output style and the repo-state hook did more for these than the
text did (ai/evals). The text stays for Codex and Gemini, which have neither.
"""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENTS_MD = ROOT / "ai" / "AGENTS.md"
BUDGET = 14300


def size_error(path, budget):
    """Return an error message when the file is over budget, else None."""
    size = len(path.read_bytes())
    if size <= budget:
        return None
    return (f"{path.relative_to(ROOT)} is {size} bytes, over its budget of {budget} bytes. "
            "Move task-specific text into a skill or a principle file, or raise BUDGET "
            "in ai/tests/test_agents_md_size.py with a reason.")


class AgentsMdSizeTest(unittest.TestCase):
    def test_agents_md_is_within_budget(self):
        error = size_error(AGENTS_MD, BUDGET)
        if error:
            self.fail(error)

    def test_guard_fails_over_budget(self):
        size = len(AGENTS_MD.read_bytes())
        error = size_error(AGENTS_MD, size - 1)
        self.assertIsNotNone(error)
        self.assertIn("ai/AGENTS.md", error)
        self.assertIn(f"{size} bytes", error)
        self.assertIn(f"budget of {size - 1} bytes", error)


if __name__ == "__main__":
    unittest.main()

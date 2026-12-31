"""draft-pr-gate opens a PR only for an opted-in repo with visual proof of this diff."""

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "ai" / "bin" / "draft-pr-gate"
FAKE_GH = """#!/bin/sh
echo "$@" >> "$GH_LOG"
case "$1 $2" in
  "pr list") printf '%s' "${GH_LIST-[]}" ; exit "${GH_LIST_EXIT-0}" ;;
  "pr create") echo https://github.com/acme/api/pull/7 ;;
esac
"""


def media(suffix):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / f"x{suffix}"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=64x64:d=1",
                        *(["-frames:v", "1"] if suffix == ".png" else []), str(path)], check=True)
        return path.read_bytes()


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg makes and checks the proof files")
class DraftPrGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.png, cls.mp4 = media(".png"), media(".mp4")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.repo = self.tmp / "api"
        self.repo.mkdir()
        self.log = self.tmp / "gh.log"
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        (bin_dir / "gh").write_text(FAKE_GH, encoding="utf-8")
        (bin_dir / "gh").chmod(0o755)
        self.repos = self.tmp / "pr-repos.txt"
        self.repos.write_text("# work\nacme/*\n", encoding="utf-8")
        self.body = self.tmp / "body.md"
        self.body.write_text("- body\n", encoding="utf-8")
        self.env = {
            **os.environ, "GH_LOG": str(self.log), "DRAFT_PR_REPOS": str(self.repos),
            "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
        }
        self.git("init", "-q", "-b", "main")
        self.git("remote", "add", "origin", "git@github.com:acme/api.git")
        origin = self.tmp / "origin.git"
        self.git("init", "-q", "--bare", str(origin))
        self.git("config", f"url.{origin}.insteadOf", "git@github.com:acme/api.git")
        self.commit("a.txt", "one\n")
        self.base = self.git("rev-parse", "HEAD").decode().strip()
        self.git("push", "-q", "origin", "main")
        self.git("switch", "-q", "-c", "feat/x")
        self.commit("a.txt", "two\n")
        self.git("push", "-q", "origin", "feat/x")
        self.root = self.repo / "thoughts" / "shared" / "reviews"
        (self.repo / ".git" / "info" / "exclude").write_text("thoughts\n", encoding="utf-8")
        self.plan = self.repo / "thoughts" / "shared" / "plans" / "2026-12-20-export.md"
        self.plan.parent.mkdir(parents=True)
        self.plan.write_text("---\nbase: main\n---\n# Export\n\n## Phase 1: Core\n\n## Phase 2: Route\n", encoding="utf-8")
        self.ledger = self.repo / "thoughts" / "shared" / "sdd" / "2026-12-20-export"
        self.verdict(1)
        self.verdict(2)
        self.prove()

    def verdict(self, phase, line="spec: PASS, quality: PASS", head=None):
        self.ledger.mkdir(parents=True, exist_ok=True)
        (self.ledger / f"phase-{phase}-verdict.md").write_text(
            f"{line}\nhead: {head or self.git('rev-parse', 'HEAD').decode().strip()}\n", encoding="utf-8")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, env=self.env, check=True,
                              capture_output=True).stdout

    def commit(self, name, text):
        (self.repo / name).write_text(text, encoding="utf-8")
        self.git("add", name)
        self.git("commit", "-q", "-m", name)

    def diff_hash(self):
        return hashlib.sha1(self.git("diff", self.base)).hexdigest()

    def prove(self, outcome="VERIFIED", proof=("ui.png",), data=None, adversary="claude and codex",
              name="2026-12-22-self-x.md", date="2026-12-22", branch="feat/x",
              plan="thoughts/shared/plans/2026-12-20-export.md"):
        digest = self.diff_hash()
        folder = self.root / "proof" / digest[:12]
        folder.mkdir(parents=True, exist_ok=True)
        for item in proof:
            (folder / item).write_bytes(self.png if data is None else data)
        lines = "\n".join(f"- `{folder / item}`: the page shows the export" for item in proof)
        (self.root / name).write_text(
            f'---\nkind: self-review\ndate: {date}\nbranch: {branch}\nadversary: {adversary}\nbase_sha: "{self.base}"\n'
            f'diff_hash: "{digest}"\noutcome: {outcome}\nplan: {plan}\n---\n\n# Proof\n\n{lines or "None."}\n\n'
            "# Attention\n\nNone.\n", encoding="utf-8")
        return folder

    def run_gate(self, *args, cwd=None, **env):
        return subprocess.run([sys.executable, str(SCRIPT), *(args or ("check",))],
                              cwd=cwd or self.repo, env={**self.env, **env},
                              capture_output=True, text=True)

    def open(self, **env):
        return self.run_gate("open", "--title", "Add export", "--body-file", str(self.body), **env)

    def gh_calls(self):
        return self.log.read_text(encoding="utf-8").splitlines() if self.log.exists() else []

    def assert_blocked(self, result, text, code=1):
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertIn(text, result.stdout)
        self.assertFalse([c for c in self.gh_calls() if c.startswith("pr create")])

    def test_open_creates_a_draft(self):
        result = self.open()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        create = [c for c in self.gh_calls() if c.startswith("pr create")]
        self.assertEqual(len(create), 1)
        self.assertIn("--draft", create[0].split())
        self.assertIn("pull/7", result.stdout)

    def test_check_passes_and_creates_nothing(self):
        result = self.run_gate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ui.png", result.stdout)
        self.assertFalse([c for c in self.gh_calls() if c.startswith("pr create")])

    def test_video_counts_as_proof(self):
        self.prove(proof=("run.mp4",), data=self.mp4)
        self.assertEqual(self.run_gate().returncode, 0)

    def test_repo_not_listed_is_off(self):
        self.repos.write_text("other/*\n", encoding="utf-8")
        self.assert_blocked(self.open(), "PRs are off for acme/api", code=3)

    def test_missing_list_is_off(self):
        self.repos.unlink()
        self.assert_blocked(self.open(), "PRs are off for acme/api", code=3)

    def test_exclusion_wins_over_a_wildcard(self):
        self.repos.write_text("!acme/api\nacme/*\n", encoding="utf-8")
        self.assert_blocked(self.open(), "PRs are off for acme/api", code=3)

    def test_no_proof_blocks(self):
        self.prove(proof=())
        self.assert_blocked(self.open(), "no screenshot or video")

    def test_log_is_not_visual_proof(self):
        self.prove(proof=("curl.txt",), data=b"HTTP 200\n")
        self.assert_blocked(self.open(), "no screenshot or video")

    def test_text_named_png_blocks(self):
        self.prove(data=b"HTTP 200\n")
        self.assert_blocked(self.open(), "is not a complete image or video")

    def test_missing_proof_file_blocks(self):
        (self.prove() / "ui.png").unlink()
        self.assert_blocked(self.open(), "does not exist")

    def test_proof_of_an_older_diff_blocks(self):
        old = self.prove() / "ui.png"
        self.commit("a.txt", "three\n")
        folder = self.prove(proof=())
        doc = self.root / "2026-12-22-self-x.md"
        doc.write_text(doc.read_text(encoding="utf-8").replace("None.", f"- `{old}`: the page"), encoding="utf-8")
        self.assertNotEqual(old.parent, folder)
        self.assert_blocked(self.open(), "is not in the proof folder of this diff")

    def test_change_after_prove_blocks(self):
        self.commit("a.txt", "three\n")
        self.assert_blocked(self.open(), "changed after `prove`")

    def test_uncommitted_change_blocks(self):
        (self.repo / "a.txt").write_text("dirty\n", encoding="utf-8")
        self.prove()
        self.assert_blocked(self.open(), "uncommitted")

    def test_untracked_file_blocks(self):
        (self.repo / "new.py").write_text("x = 1\n", encoding="utf-8")
        self.assert_blocked(self.open(), "uncommitted")

    def test_pass_with_open_low_findings_passes(self):
        low = "\n- Low app.py:1: a name is unclear."
        for quality, code in (("PASS", 0), ("FAIL", 1)):
            with self.subTest(quality=quality):
                line = f"spec: PASS, quality: {quality}"
                head = self.git("rev-parse", "HEAD").decode().strip()
                (self.ledger / "phase-2-verdict.md").write_text(f"{line}\nhead: {head}\n{low}\n", encoding="utf-8")
                result = self.run_gate()
                self.assertEqual(result.returncode, code, result.stdout + result.stderr)

    def test_failed_phase_blocks(self):
        for line in ("spec: PASS, quality: FAIL", "spec: FAIL, quality: PASS"):
            with self.subTest(line=line):
                self.verdict(2, line)
                self.assert_blocked(self.open(), "phase 2 has no reviewer PASS")

    def test_phase_with_no_verdict_blocks(self):
        (self.ledger / "phase-1-verdict.md").unlink()
        self.assert_blocked(self.open(), "phase 1 has no reviewer PASS")

    def test_missing_plan_blocks(self):
        for plan in ("none", "thoughts/shared/plans/gone.md"):
            with self.subTest(plan=plan):
                self.prove(plan=plan)
                self.assert_blocked(self.open(), "cannot find the plan")

    def test_plan_with_no_phases_blocks(self):
        self.plan.write_text("# Export\n", encoding="utf-8")
        self.assert_blocked(self.open(), "has no `## Phase` heading")

    def test_absolute_plan_path_passes(self):
        self.prove(plan=str(self.plan))
        self.assertEqual(self.run_gate().returncode, 0)

    def test_not_verified_blocks(self):
        for outcome in ("NOT VERIFIED", "INCONCLUSIVE"):
            with self.subTest(outcome=outcome):
                self.prove(outcome=outcome)
                self.assert_blocked(self.open(), f"outcome is {outcome}")

    def test_inline_adversary_blocks(self):
        self.prove(adversary="inline (no dispatch tool)")
        self.assert_blocked(self.open(), "adversaries did not both run")

    def test_missing_adversary_blocks(self):
        for value in ("codex missing", ""):
            with self.subTest(value=value):
                self.prove(adversary=value)
                self.assert_blocked(self.open(), "adversaries did not both run")

    def test_truncated_media_blocks(self):
        for name, data in (("ui.png", self.png[:8]), ("ui.png", self.png[:len(self.png) // 2]),
                           ("run.mp4", self.mp4[:len(self.mp4) // 2])):
            with self.subTest(name=name, size=len(data)):
                self.prove(proof=(name,), data=data)
                self.assert_blocked(self.open(), "is not a complete image or video")

    def test_base_that_the_proof_does_not_cover_blocks(self):
        self.git("switch", "-q", "-c", "feat/child")
        self.base = self.git("rev-parse", "HEAD").decode().strip()
        self.commit("c.txt", "child\n")
        self.git("push", "-q", "origin", "feat/child")
        self.prove(branch="feat/child")
        self.assert_blocked(self.open(), "the proof starts at")
        self.assertEqual(self.run_gate("check", "--base", "feat/x").returncode, 0)

    def test_stacked_plan_sets_the_pr_base(self):
        self.git("switch", "-q", "-c", "feat/child")
        self.base = self.git("rev-parse", "HEAD").decode().strip()
        self.commit("c.txt", "child\n")
        self.git("push", "-q", "origin", "feat/child")
        self.plan.write_text("---\nbase: feat/x\n---\n## Phase 1: Core\n", encoding="utf-8")
        self.prove(branch="feat/child")
        self.assertEqual(self.open().returncode, 0)
        self.assertIn("--base feat/x", self.gh_calls()[-1])

    def test_unknown_base_blocks(self):
        self.assert_blocked(self.run_gate("check", "--base", "gone"), "cannot fetch gone from origin")

    def test_plan_with_no_base_blocks(self):
        self.plan.write_text("## Phase 1: Core\n", encoding="utf-8")
        self.assert_blocked(self.open(), "the plan has no base field")

    def test_older_plan_with_base_branch_passes(self):
        self.plan.write_text("---\nbase_branch: main\n---\n## Phase 1: Core\n", encoding="utf-8")
        self.assertEqual(self.open().returncode, 0)
        self.assertIn("--base main", self.gh_calls()[-1])

    def test_base_that_moved_on_origin_only_blocks(self):
        origin = self.tmp / "origin.git"
        self.git("update-ref", "refs/heads/main", "refs/heads/feat/x", cwd=origin)
        self.assert_blocked(self.open(), "the proof starts at")

    def test_new_commit_on_the_base_passes(self):
        self.git("switch", "-q", "-c", "other", "main")
        self.commit("other.txt", "merged by a colleague\n")
        self.git("push", "-q", "origin", "other:main")
        self.git("switch", "-q", "feat/x")
        self.assertEqual(self.open().returncode, 0)

    def test_verdict_for_a_commit_outside_the_branch_blocks(self):
        self.git("commit", "-q", "--amend", "-m", "reworded")
        self.git("push", "-q", "-f", "origin", "feat/x")
        self.prove()
        self.assert_blocked(self.open(), "phase 1 was reviewed at")

    def test_verdict_with_no_commit_blocks(self):
        (self.ledger / "phase-2-verdict.md").write_text("spec: PASS, quality: PASS\n", encoding="utf-8")
        self.assert_blocked(self.open(), "phase 2 names no reviewed commit")

    def test_verdict_for_an_earlier_commit_of_the_branch_passes(self):
        self.commit("b.txt", "phase 2\n")
        self.verdict(2)
        self.git("push", "-q", "origin", "feat/x")
        self.prove()
        self.assertEqual(self.open().returncode, 0)

    def test_empty_diff_blocks(self):
        self.git("reset", "-q", "--hard", "main")
        self.verdict(1)
        self.verdict(2)
        self.prove()
        self.assert_blocked(self.open(), "the diff is empty")

    def test_exclusion_with_a_space_is_off(self):
        self.repos.write_text("acme/*\n! acme/api\n", encoding="utf-8")
        self.assert_blocked(self.open(), "PRs are off", code=3)

    def test_heading_that_is_not_a_phase_is_ignored(self):
        self.plan.write_text("---\nbase: main\n---\n## Phase 1: Core\n\n## Phase dependency graph\n\n"
                             "```\n## Phase 9: example\n```\n", encoding="utf-8")
        self.assertEqual(self.run_gate().returncode, 0)

    def test_proof_heading_in_command_output_is_ignored(self):
        self.prove()
        doc = self.root / "2026-12-22-self-x.md"
        doc.write_text(doc.read_text(encoding="utf-8").replace(
            "\n# Proof", "\n```\n# Proof\nnone\n```\n\n# Proof", 1), encoding="utf-8")
        self.assertEqual(self.run_gate().returncode, 0)

    def test_tracked_thoughts_read_the_ledger_of_the_worktree(self):
        (self.repo / ".git" / "info" / "exclude").write_text("", encoding="utf-8")
        self.git("add", "thoughts/shared/plans", "thoughts/shared/sdd")
        self.git("commit", "-q", "-m", "ledger")
        self.prove()
        (self.repo / ".git" / "info" / "exclude").write_text("reviews\n", encoding="utf-8")
        self.git("switch", "-q", "main")
        tree = self.tmp / "wt"
        self.git("worktree", "add", "-q", str(tree), "feat/x")
        self.assertEqual(self.run_gate(cwd=tree).returncode, 0)

    def test_newest_doc_of_this_branch_counts(self):
        self.prove(name="2026-12-20-self-x.md", date="2026-12-20", outcome="NOT VERIFIED")
        self.prove(name="2026-12-23-self-y.md", date="2026-12-23", branch="feat/y", outcome="NOT VERIFIED")
        self.assertEqual(self.run_gate().returncode, 0)

    def test_no_prove_doc_blocks(self):
        (self.root / "2026-12-22-self-x.md").unlink()
        self.assert_blocked(self.open(), "no prove doc")

    def test_unpushed_commit_blocks(self):
        self.commit("b.txt", "new\n")
        self.prove()
        self.assertEqual(self.run_gate().returncode, 0)
        self.assert_blocked(self.open(), "push first")

    def test_existing_pr_blocks(self):
        self.assert_blocked(self.open(GH_LIST='[{"number": 5, "state": "OPEN"}]'), "PR #5 (OPEN) exists")

    def test_failed_pr_lookup_blocks(self):
        self.assert_blocked(self.open(GH_LIST_EXIT="1"), "gh pr list failed")

    def test_default_branch_blocks(self):
        self.git("switch", "-q", "main")
        self.prove(branch="main")
        self.assert_blocked(self.open(), "not a feature branch")

    def test_detached_head_blocks(self):
        self.git("switch", "-q", "--detach")
        self.assert_blocked(self.open(), "not a feature branch")

    def test_unreadable_origin_blocks(self):
        self.git("config", "remote.origin.url", "nowhere")
        self.assert_blocked(self.open(), "cannot read owner/repo")

    def test_worktree_reads_the_main_checkout_docs(self):
        self.git("switch", "-q", "main")
        tree = self.tmp / "tree"
        self.git("worktree", "add", "-q", str(tree), "feat/x")
        result = self.run_gate(cwd=tree)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()

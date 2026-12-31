"""wt-sweep removes only worktrees whose work is merged and that nobody uses."""

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "wt-sweep"
FAKE_GH = """#!/bin/sh
printf '%s' "${GH_LIST-[]}"
exit "${GH_EXIT-0}"
"""
FOUR_DAYS = 4 * 24 * 3600


class WtSweep(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        (bin_dir / "gh").write_text(FAKE_GH, encoding="utf-8")
        (bin_dir / "gh").chmod(0o755)
        self.env = {
            **os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
        }
        self.repo = self.tmp / "api"
        self.repo.mkdir()
        origin = self.tmp / "origin.git"
        self.git("init", "-q", "-b", "main")
        self.git("init", "-q", "--bare", "-b", "main", str(origin))
        self.git("remote", "add", "origin", str(origin))
        (self.repo / ".gitignore").write_text("node_modules\n.env\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "one")
        self.git("push", "-q", "origin", "main")
        self.git("remote", "set-head", "origin", "main")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, env=self.env, check=True,
                              capture_output=True, text=True).stdout.strip()

    def worktree(self, name, commit=False, idle=FOUR_DAYS):
        path = self.tmp / "wt" / name
        self.git("worktree", "add", "-q", str(path), "-b", name)
        if commit:
            (path / "b.txt").write_text(name, encoding="utf-8")
            self.git("add", ".", cwd=path)
            self.git("commit", "-q", "-m", name, cwd=path)
        self.age(path, idle)
        return path

    def age(self, path, seconds):
        then = time.time() - seconds
        git_dir = Path(self.git("rev-parse", "--absolute-git-dir", cwd=path))
        for file in (git_dir / "HEAD", git_dir / "index", git_dir / "logs" / "HEAD"):
            os.utime(file, (then, then))

    def sweep(self, *args, prs=(), gh_exit=0):
        env = {**self.env, "GH_LIST": json.dumps(list(prs)), "GH_EXIT": str(gh_exit)}
        return subprocess.run([sys.executable, str(SCRIPT), str(self.repo), *args], env=env,
                              capture_output=True, text=True)

    def assert_kept(self, path, reason, **options):
        run = self.sweep("--remove", **options)
        self.assertIn(f"keep    {path}  ({reason}", run.stdout, run.stderr)
        self.assertTrue(path.is_dir())

    def hook(self, action, **payload):
        hook = SCRIPT.parents[1] / f"claude/hooks/worktree-{action}.sh"
        return subprocess.run(["bash", hook], input=json.dumps(payload),
                              env={**self.env, "HOME": str(self.tmp)}, text=True, capture_output=True)

    def test_paired_hooks_remove_only_the_shared_thoughts_link(self):
        thoughts = self.repo / "thoughts"
        thoughts.mkdir()
        note = thoughts / "note"
        note.write_text("shared")
        created = self.hook("create", cwd=str(self.repo), name="paired")
        self.assertEqual(created.returncode, 0, created.stderr)
        path = Path(created.stdout.strip())
        link = path / "thoughts"
        self.assertTrue(link.is_symlink())
        draft = path / "draft"
        draft.write_text("unsaved")
        self.assertNotEqual(self.hook("remove", worktree_path=str(path)).returncode, 0)
        self.assertEqual(draft.read_text(), "unsaved")
        self.assertEqual(link.readlink(), thoughts)
        draft.unlink()
        removed = self.hook("remove", worktree_path=str(path))
        self.assertEqual(removed.returncode, 0, removed.stderr)
        self.assertFalse(path.exists())
        self.assertEqual(note.read_text(), "shared")

    def test_remove_hook_preserves_unrelated_thoughts_link(self):
        path = self.worktree("hook")
        link = path / "thoughts"
        link.symlink_to(self.tmp / "private")
        self.assertNotEqual(self.hook("remove", worktree_path=str(path)).returncode, 0)
        self.assertEqual(link.readlink(), self.tmp / "private")
        link.unlink()
        self.assertEqual(self.hook("remove", worktree_path=str(path)).returncode, 0)
        self.assertFalse(path.exists())

    def test_remove_hook_keeps_shared_link_when_locked(self):
        path = self.worktree("locked-hook")
        thoughts = self.repo / "thoughts"
        thoughts.mkdir()
        (path / "thoughts").symlink_to(thoughts)
        self.git("worktree", "lock", str(path))
        self.assertNotEqual(self.hook("remove", worktree_path=str(path)).returncode, 0)
        self.assertEqual((path / "thoughts").readlink(), thoughts)

    def test_a_dry_run_names_a_merged_worktree_and_removes_nothing(self):
        path = self.worktree("done")
        run = self.sweep()
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn(f"remove  {path}", run.stdout)
        self.assertTrue(path.is_dir())

    def test_remove_deletes_a_merged_worktree_and_keeps_its_branch(self):
        path = self.worktree("done")
        run = self.sweep("--remove")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertFalse(path.exists())
        self.assertEqual(self.git("branch", "--list", "done", "--format=%(refname:short)"), "done")

    def test_a_squash_merged_head_is_removed(self):
        path = self.worktree("squashed", commit=True)
        head = self.git("rev-parse", "HEAD", cwd=path)
        self.sweep("--remove", prs=[{"state": "MERGED", "headRefOid": head}])
        self.assertFalse(path.exists())

    def test_a_commit_after_the_merged_pr_keeps_the_worktree(self):
        path = self.worktree("later", commit=True)
        self.assert_kept(path, "not merged", prs=[{"state": "MERGED", "headRefOid": "0" * 40}])

    def test_an_unmerged_worktree_is_kept(self):
        self.assert_kept(self.worktree("new", commit=True), "not merged")

    def test_a_changed_file_keeps_the_worktree(self):
        path = self.worktree("dirty")
        (path / ".gitignore").write_text("node_modules\n.env\nx\n", encoding="utf-8")
        self.assert_kept(path, "uncommitted or untracked files")

    def test_an_untracked_file_keeps_the_worktree(self):
        path = self.worktree("notes")
        (path / "notes.md").write_text("x", encoding="utf-8")
        self.assert_kept(path, "uncommitted or untracked files")

    def test_hidden_index_changes_keep_the_worktree(self):
        for flag in ("--assume-unchanged", "--skip-worktree"):
            with self.subTest(flag=flag):
                path = self.worktree(flag[2:])
                self.git("update-index", flag, ".gitignore", cwd=path)
                (path / ".gitignore").write_text("local-only", encoding="utf-8")
                self.age(path, FOUR_DAYS)
                self.assert_kept(path, "hidden index entries")

    def test_a_regular_file_named_like_a_cache_directory_is_kept(self):
        path = self.worktree("ordinary")
        (path / "node_modules").write_text("handwritten", encoding="utf-8")
        self.assert_kept(path, "ignored files: node_modules")

    def test_an_ignored_symlink_keeps_the_worktree(self):
        path = self.worktree("links")
        (path / "node_modules").symlink_to("../private")
        self.assert_kept(path, "ignored files: node_modules")

    def test_an_open_pr_keeps_the_worktree(self):
        path = self.worktree("open")
        self.assert_kept(path, "open PR", prs=[{"state": "OPEN", "headRefOid": "0" * 40}])

    def test_unreadable_prs_keep_the_worktree(self):
        self.assert_kept(self.worktree("offline"), "cannot read its PRs", gh_exit=1)

    def test_a_recent_worktree_is_kept(self):
        self.assert_kept(self.worktree("recent", idle=3600), "used in the last 3 days")

    def test_a_locked_worktree_is_kept(self):
        path = self.worktree("locked")
        self.git("worktree", "lock", str(path))
        self.assert_kept(path, "locked")

    def test_a_worktree_that_a_process_runs_in_is_kept(self):
        path = self.worktree("busy")
        (path / "node_modules").mkdir()
        process = subprocess.Popen(["sleep", "60"], cwd=path / "node_modules")
        self.addCleanup(process.wait)
        self.addCleanup(process.kill)
        self.assert_kept(path, "in use")

    def test_an_ignored_file_that_no_tool_can_rebuild_keeps_the_worktree(self):
        path = self.worktree("secrets")
        (path / ".env").write_text("x", encoding="utf-8")
        self.assert_kept(path, "ignored files: .env")
        self.sweep("--remove", "--drop", ".env")
        self.assertFalse(path.exists())

    def test_installed_dependencies_do_not_keep_the_worktree(self):
        path = self.worktree("deps")
        (path / "node_modules").mkdir()
        (path / "node_modules" / "a.js").write_text("x", encoding="utf-8")
        self.sweep("--remove")
        self.assertFalse(path.exists())

    def test_the_main_checkout_is_never_listed(self):
        self.age(self.repo, FOUR_DAYS)
        self.assertNotIn(f"{self.repo} ", self.sweep("--remove").stdout + " ")
        self.assertTrue(self.repo.is_dir())


if __name__ == "__main__":
    unittest.main()

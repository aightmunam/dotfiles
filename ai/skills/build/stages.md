# Stages: Resume and Finish

`build` owns the run from the first phase to the draft PR. The user starts it one time.

## Limits from the user

- "build only": stop after the full suite. Do not run `prove`.
- "no PR": stop after `prove`. Do not run the gate.
- With no limit, run each stage below.

## Resume

A plan with `status: in-progress` is a run that stopped. Do not ask if you can resume. Do not build a finished phase again.

1. Find the worktree and the branch of the plan with `git worktree list`. Use them. Do not make new ones.
2. Look for uncommitted edits in the worktree. Find when they changed. If a file changed in the last 15 minutes, another session can own it. Stop and report the files. If a `<ledger>/phase-<n>-breaks.md` has a `broken` row, the edit in its input file is a break that did not finish. Run `git restore <input file>` in the worktree of that phase, and set the row to `open`. For other older edits, run `git stash push -u -m "<plan> resume"` and name the stash in the output.
3. Read the ledger and `git log`. If the `head` of a verdict is not in the plan branch, merge it first. Then find each phase with no `<ledger>/phase-<n>-verdict.md`. More than one can be open when phases ran in parallel. A FAIL verdict is a phase that used its three fix rounds. Do not start it again unless the user asks.
4. For each such phase that can start now: if it has a commit, start at step 5 of the loop with a fresh reviewer. If it has no commit, start at step 3 of the loop.
5. If each phase has a verdict, go to the stages below. Start at the first stage with no result for the current diff.

## After the last phase

1. **Low findings.** Collect the Low findings from each verdict file. With none, go to Suite. If `<ledger>/low-findings.md` exists, go to Suite.
   - Give all of them to one fresh implementer in one brief. Run the touched tests of each phase that it changed.
   - Give the diff of this round to one fresh reviewer. A finding of Medium or higher goes to step 6 of the loop. If step 6 stops with one open, revert the commits of this round.
   - Do not do a break pass for this round. Do not start a round for a new Low finding. Write a Deviation row for it.
   - Write each Low finding and its commit, or the reason that it stays, to `<ledger>/low-findings.md`. Do not change a phase verdict.
2. **Suite.** Run the full suite one time. A failure is a finding for step 6 of the loop.
3. **Prove.** Commit all work. Run the `prove` skill in this session. If `prove` asks a question, or its outcome is not VERIFIED, stop there. Give its reply.
4. **Commit.** If `prove` made a fix, commit it. The proof must belong to the final diff.
5. **Gate.** Run `~/.agents/bin/draft-pr-gate check` in the worktree. Never write around its answer.

| Exit | Meaning | Action |
|---|---|---|
| 0 | You can open a draft PR. | Run the `pr` skill in chain mode. |
| 1 | Something blocks the PR. | Stop. Give the reason that it printed. Do not push. |
| 2 | The gate has a setup error. | Stop. Give the error. Do not push. |
| 3 | The user opens no PRs in this repo. | Finish. Do not push. Do not offer a PR and do not ask. |

When exit 1 names a phase with no reviewer PASS, give the open findings of that phase. Do not edit the verdict.
When exit 1 says that the reviewed commit is not in this branch, a rebase or an amend changed the commits. Give the diff of that phase to a new reviewer. Then write the verdict again from its answer.

When exit 1 names missing or stale proof, capture it one time with `../prove/visual-proof.md`. Add it to the prove doc. Run the gate again. If nothing in the change is visible, stop and say so.

6. **Show.** Show each proof file in the last message as `![<claim>](<absolute path>)`. Do this for each exit code. The user looks at the proof there.

Do not edit `pr-repos.txt`. The user owns that list.

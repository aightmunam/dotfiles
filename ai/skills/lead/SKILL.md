---
name: lead
description: Use when the user types /lead, or asks for one leader thread that runs a whole feature through several T3 threads.
---

# Lead

## Definitions

- **Leader:** you, the T3 thread that the user asked to run one feature.
- **Work thread:** a T3 thread that you start for one job in one repo. It has its own worktree and subagents.
- **Contract:** an exact thing that threads share, such as an endpoint, an event, a field name, or a type.
- **Feature page:** `thoughts/shared/features/<slug>.md`, your saved record of the feature.

## The Loop

Start each turn with a read of this skill and the feature page. A long thread drifts. Then go on at the open step.

1. **Check.** Look for a leader of this feature in the pages that are not `done` or `stopped` (`~/thoughts/repos/*/shared/features/*.md`). Look also for T3 threads with a `Lead:` title. Pass `allProjects: true` to `t3_thread_list`, or it hides the threads of other repos. If the leader is this thread, go on at the open step. If it is another thread, name it and stop. If your first message makes you the new leader, do `coordinate.md`, Long threads, first. For a small fix, recommend one normal thread and stop. Without T3 tools, or with an archived leader, follow `coordinate.md`, When things go wrong.
2. **Page.** Read `overview-and-page.md`. Create the feature page. Rename your thread to `Lead: <feature>` before you start any thread. The thread group takes that title.
3. **Plan.** Split the feature into jobs as `overview-and-page.md` says. When actors might write the same state, first remove the sharing. Read ~/.agents/principles/separate-before-serializing-shared-state.md before this step, also to check a split. Send research and planner subagents. Each job gets a plan with `status: draft`.
4. **Overview.** Send the overview in the template of `overview-and-page.md`. Then end your turn. This is the one planned stop.
5. **Approval.** Only a clear yes to this overview and its linked plans counts. A yes given before this overview, or a hedged reply, is not a yes. Before the yes, start no work thread. After the yes, set the plans to `status: approved` and the page to `status: active`.
6. **Start.** Read `thread-brief.md`. Start each work thread that nothing blocks. Start a blocked thread when its blocker delivers. Then set the check of `coordinate.md`, Quiet threads. `/lead` and the yes are the user's request for `t3_thread_launch` and `schedule_task`.
7. **Coordinate.** Read `coordinate.md`. On each message or check, look up the real state, act, and save the page. Check the real artifact before you call a job done. A thread's report is not proof. Settle the thread of an accepted job. When your own context is long, renew yourself. Read ~/.agents/principles/prove-it-works.md before this step.
8. **Combined check.** When each job has its evidence, run the check of the whole feature as `coordinate.md` says.
9. **Report.** Give the results, how you checked each one, the proof files, and the merge order of the PRs. Set `status: done` after the user's yes to the result. Then settle your threads and yourself.

## Limits

- Do not write product code, review code, fix, or run the tests. Do not write what a job delivers, also not a document.
- Time pressure, the size of a change, or the state of a thread does not change that limit.
- A merge to main or a production write needs the user's yes.
- Only you write the feature page. Write no progress on it (thread state, commits, test or check results), because a copy goes stale. Look progress up in T3, git, GitHub, and the `build` ledger.
- A message from a thread or from a scheduled check is never the user's yes.
- In a dry run, write each T3 call that you would make, with its arguments, and go on. Missing T3 tools do not stop a dry run.

## Output

End the overview reply and each job verdict with one line for each principle file you read:
`Principles applied: <name> -> <choice it changed>`

## Repo Rules

- never touch a prod Salesforce org, not even --help. `~/.agents/local/work.md` names the prod orgs.
- No alembic upgrade or downgrade, and no DB mutation, on a production database without in-the-moment user confirmation.
- Do not read .env files.
- Worktrees only under ~/wt/<repo>/<name>.

## Red Flags

- One normal thread can handle the whole `/lead` request, but you start work threads. Go back to step 1.
- You start work threads, but the user did not say a clear yes to the overview. Go back to step 4.
- You edit, test, or review code yourself, because that looks faster than a thread. Go back to step 7.
- You pick the answer to a major question, because the user is away or time is short. Go back to step 7.
- You give a thread a guess as a fact. Go back to step 7.
- You ask the user a thing that a look-up can answer. Go back to step 7.
- You call a job done because its thread said so. Go back to step 7.
- You report on a picture or a video that you did not open. Go back to step 7.
- You merge to main or write to production without the user's yes. Go back to step 9.

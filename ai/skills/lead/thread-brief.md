# Start a work thread

Loop step 6 uses this file.

## Brief

The brief goes in `message`. It points to files and does not retell them. Fill each slot:

```
Goal: <this job in one or two sentences>. It ends with <result>.
Plan: <path>. Feature page: <path>. Leader thread id: <id>. Worktree: <path>.
Contracts that you provide: <exact, or none>. Contracts that you use: <exact, or none>.
Run the <skill> skill. <`No PR.` when the job does not end in one>
Work only in your repo and worktree. The feature page is read-only for you. Start no T3 thread, with one
exception: when your context is long, replace yourself as ~/.agents/skills/handoff/renew.md says.
Do not agree a contract change with another thread. Send it to the leader.
Where a skill says to ask the user, send the question to the leader. Say what you already checked.
If the user writes to you directly, do what they say. Send the leader each decision in the user's exact words.
Message the leader only when you finished, you are stuck, you have a question, a contract must
change, or a fresh thread replaces you.
A finished message holds: result, review verdict path, test command with its result, each proof file
with its absolute path and claim, commit SHA, PR link when there is one, open concerns.
When the job is a document or an answer, have a fresh reviewer subagent check each claim against its source.
Then say that no test applies.
```

Run `build` when the job has a plan with code. Otherwise run the skill that fits the job.

## Worktree

Each job gets its own worktree, also a job that ends in a document or an answer.

```
git -C <repo path> worktree add ~/wt/<repo>/<name> -b <branch> <base branch>
```

If the worktree exists because an earlier start failed, use it again.

## Start call

1. Get the `projectId` of the repo with `t3_project_list()`.
2. Look for an earlier start: `t3_thread_list({allProjects: true, titleContains, clientRequestId})`. The `clientRequestId` is `lead-<slug>-<job>`, the same on each retry.
3. On a hit, use that thread and do not start again. On a miss, start with the same key, because an earlier start can still be in flight.

```
t3_thread_launch({title, projectId, message, clientRequestId, notifyOnCompletion: true,
  workspaceStrategy: {type: "existing_worktree", worktreePath}})
```

4. Write the thread id on the feature page right after the call.

A thread that you start joins your group. It needs no grouping call.

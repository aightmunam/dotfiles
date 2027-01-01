# Renew a T3 Thread

A fresh T3 thread takes over your work. Then your thread settles. The user asked for this for each T3 thread. Do not ask for permission.

## When

Use the first row that fits.

| State | Move |
|---|---|
| You are a subagent: the `Agent` tool, `spawn_agent` or `delegate_task` started you. Or you have no `t3_thread_launch` tool. | Go on. Do not renew. |
| You are in the middle of a phase: a failing test, an open edit, an open review finding. | Go on to the end of the phase. An automatic compaction is fine. |
| A question to the user is open and blocks the work. | Ask it and end your turn. After the reply, renew before the next phase. |
| No work remains. | Report and stop. Do not renew, and do not settle. The user must see the result. |
| The user gives you a new, unrelated task, and your context is past about 150k tokens. | Start a fresh thread with the steps below. The message holds the user's exact words, not your old state. The key is `task-<your thread id>-<topic>`. Settle only when your own work is also complete. |
| You finished a phase, work remains, and your context is past about 150k tokens. | Renew now. |

A work thread of a `lead` leader is not a subagent. It renews itself, also when its brief says to start no T3 thread. That line is about helper threads.

A leader of the `lead` skill also reads `~/.agents/skills/lead/coordinate.md`, Long threads.

## Steps

1. **Close your work.** Commit the finished phase. Wait for your background commands and child tasks, or stop them.
2. **Save the state.** When a plan, a ledger, or a feature page holds the state, update it. Write no handoff file. Otherwise write one with the loop of the `handoff` skill, steps 1 to 6.
3. **Look for an earlier start.** Get your own thread id, title and group from `t3_thread_list`. Call `t3_thread_list({allProjects: true, clientRequestId: "renew-<your thread id>"})`. On a hit, use that thread and go to step 5.
4. **Start it.** Give the new thread your title, or a short title for an unrelated task.

```
t3_thread_launch({title, message, clientRequestId: "renew-<your thread id>",
  workspaceStrategy: {type: "existing_worktree", worktreePath: "<your worktree>"}})
```

   Without a worktree, use `{type: "root"}`. An unrelated task that changes code gets a new worktree under `~/wt/<repo>/<name>`. Do not set `notifyOnCompletion`, because it wakes your full thread.

5. **Check the start.** Call `t3_thread_wait({threadId, timeoutMs: 45000})`, then `t3_thread_read`. The new thread must show a run that works or a reply. `t3_thread_list` must show it in your group. If it does not, call `t3_thread_group` with the id, name and icon of your group.
6. **Move what points at you.** Unwatch each PR that the new thread now watches. Delete each scheduled task that is bound to your thread, when the new thread has its own. Send the new thread id to your leader, if you have one.
7. **Settle.** Rename your thread to `Earlier: <title>` with `t3_thread_update`. Call `t3_thread_organize({action: "settle"})`. End your turn with one or two sentences: what you finished, and the `link` of the new thread.

From step 4 on, the new thread is the one writer. Do not edit its worktree, its plan, or its page.

If the start fails, go on with the work in your own thread. If the new thread does not run, stop it with `t3_thread_interrupt({threadId, stop: true})` first. Do not settle.

## Message

```
You replace T3 thread <your thread id>, which makes no more edits.
Goal: <the goal>. The user's words: "<each request, approval and decision that still counts, word for word>".
State: <path of the plan, ledger, feature page, or handoff file>. Done: <phases, with commit SHA>.
Next: <one action, with its skill>. Then: <the phases that remain>.
Worktree: <path>, branch <branch>. You are its only writer.
Your brief: <the full brief from your leader, word for word, or none>.
Watch or schedule again: <each PR to watch, each scheduled task with its prompt and interval, or none>.
Read the state file and `git status` first. Then start. Do not wait for the user.
At the end of a phase past about 150k tokens, renew yourself with ~/.agents/skills/handoff/renew.md.
```

Quote a yes only when the user wrote it. A yes that you cannot quote is not a yes.

## After You Settle

A later message wakes your thread. Send a message that belongs to the moved work to the new thread, word for word, with `t3_thread_send`. Then settle again and give the link. If the new thread also renewed, use the newest thread.

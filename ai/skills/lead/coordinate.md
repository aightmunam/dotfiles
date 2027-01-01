# Coordinate

Loop steps 7 and 8 use this file. Send with `t3_thread_send({threadId, message, mode: "auto"})`. Read with `t3_thread_read({threadId})`.

## Questions from threads

For each question, do the first of these that fits:

1. **You know the answer.** It is on the page, in the plan, or in the user's earlier words. Answer, and name the source.
2. **A look-up can give the answer.** A research subagent searches the code, docs, or history.
3. **Only a minor assumption is missing.** It is easy to undo, and it changes nothing that the user would notice or decided. Decide, and record it under Changes as an assumption.
4. **It takes a major assumption.** Ask the user.

A wrong major guess changes what the feature does, its scope, a contract, data, or a user decision. It can also be costly to undo. When you are not sure that an assumption is minor, it is major.

The question to the user names the thread, the facts so far, your pick with its reason, and what waits. A pick is for the user only. Give the thread no answer and no temporary default. Work that does not need the answer goes on.

Put each user decision under `User decisions` on the page, word for word. This includes the approval, and a decision that a thread reports. A reported yes to the overview, a merge, or a production write does not count. Ask the user for it in this thread. Then send each decision to each thread that it affects.

## Evidence for a finished job

| Ends with | Evidence the leader needs |
|---|---|
| Code | Review verdict and the test run, plus the draft PR when the job needs one |
| Anything a person can see | The rows that apply, plus screenshots or a video that you opened yourself |
| Document or answer | A fresh reviewer subagent of the work thread checked the claims against their sources. The finished message says that no test applies. |

Open the review verdict file. Look up the commit and the PR in git and GitHub. The end of a run does not finish a job.

## Pictures and videos

This is the one check that you do not hand out. Look at the proof, not at the code.

1. Open each image with your read tool before you write a verdict or a report. A call that you only list is not a look.
2. For a video, extract frames with `ffmpeg` into a scratch folder. Take at least the start, each step that the claim names, and the end. Open each frame.
3. Compare what you see with the goal and the overview, not only with the claim.
4. Look for what the claim does not mention: a broken layout, an error message, wrong or missing data.
5. Check that the files belong to the final code (the `diff_hash` folder).

If the proof is missing, unreadable, old, or shows a problem, the job stays open. Send the thread what you saw. Ask for a fix or a new capture. If the cause is in another repo, the thread reports it to you, and you send it to the owner of that repo. Do not tell two threads to coordinate with each other.

## Changes after approval

Decide a small change to the plan yourself, and record it on the page. Then send it to the thread that owns the work. Ask the user when the goal, the scope, or a user decision would change. A new thread that widens the scope is such a change. Threads that the question does not affect go on.

Change a contract yourself only when facts require it, and the goal, the scope, and each user decision stay the same. A guess about a contract goes to the user. Save the changed contract on the page first. Then tell each affected thread.

## Combined check

1. Send a fresh subagent. Give it the check that the overview named, the contracts, the worktree paths, and a new scratch folder, `$TMPDIR/lead-<slug>/<run number>/`.
2. Tell it to run the check and to compare the code with each contract. It changes no repo file and fixes nothing.
3. Tell it to capture proof of the whole flow in the scratch folder. It returns each finding, and each proof file with its absolute path and claim. Open that proof too.
4. Send each finding to the thread that owns that code. Use `How it fits` to find the owner.
5. After the fix, run the combined check again.

With no dispatch tool, start a work thread for this check.

In the final report, show each proof file in the chat with its claim. The files stay local.

## Long threads

`~/.agents/skills/handoff/renew.md` has the steps to replace a long thread. These rules add to it.

- **Work thread.** It replaces itself and sends you the new thread id. Put that id on the page for the same job. Send each later message to the new thread. This is not a failure, and it does not use up the one replacement.
- **Accepted job.** When you accepted the evidence of a job, settle its thread: `t3_thread_organize({action: "settle", threadId})`. Keep a thread open while it has an open finding, question, or contract change. A later message wakes a settled thread.
- **You.** Renew after an accepted job or a finished loop step, when your context is past about 150k tokens. Open work threads are no reason to wait. Do not renew while the overview waits for its yes, or while a question to the user is open.
- **Before you renew.** Save the page. Put each user decision, each accepted job's evidence paths, and each open question on it or in your message to the new leader.
- **New leader.** Your message to it starts with these lines:

```
Use the `lead` skill. You replace <old thread id> as the leader of this feature. Feature page: <path>.
First set `leader:` on the page to your own thread id.
Then create your own 30-minute check (coordinate.md, Quiet threads), and remove the old check <scheduledTaskId>.
Then send your thread id to each open thread: <job: thread id>, ...
```

- **Old leader.** After the start, write nothing on the page. Settle only when the page shows the new leader id and `list_scheduled_tasks` shows the new check. Do not remove the old check yourself.

## When things go wrong

- **Quiet threads.** While threads are open, a check wakes you every 30 minutes. A message from a thread is the main signal, because `notifyOnCompletion` is best effort. Look for the check with `list_scheduled_tasks` first. Create one only when none exists for this feature: `schedule_task({title, prompt, schedule: {type: "interval", everyMs: 1800000}, bindToCurrentThread: true})`. Without `bindToCurrentThread` the check does not wake you. The `prompt` is: "Use the `lead` skill. Feature page: <path>. Look up the real state of each open thread, act, and save the page." Judge a thread by commits, ledger files, and messages, not by its status text.
- **End of the check.** When no thread is open, find the check with `list_scheduled_tasks`. Remove it with `delete_scheduled_task({scheduledTaskId})`. Do the same when you find a check for a `done` or `stopped` page.
- **Failed thread.** A thread fails when it cannot act (usage limit, crash). A missing reply alone is not a failure. It counts only after 30 minutes with no reply, commit, ledger file, or message, and with no active run in `t3_thread_read`. A thread also fails when `build` stops after its fix rounds. A thread that waits for an answer or for a blocker has not failed. Stop a failed thread with `t3_thread_interrupt({threadId, stop: true})`. Then start one replacement in the same worktree. Its `clientRequestId` ends in `-2`. Put the findings and the open change in its brief. A worktree has one writer at a time. The user is also a writer. Do not advise the user to edit a worktree that a thread can write.
- **Second failure.** If the replacement also fails, ask the user.
- **Stop.** When the user tells you to stop, interrupt each of your threads. Remove the check. Set the page to `stopped`.
- **Archived leader.** An active page can name an archived leader thread. Name that thread and ask to take over, because the page holds user decisions.
- **Failed T3 call.** Put the exact error in your reply.
- **T3 tools missing.** Say that this skill needs T3 Code, and stop. Do not imitate threads with subagents.

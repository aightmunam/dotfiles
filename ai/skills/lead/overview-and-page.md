# Overview and feature page

Loop steps 2 to 4 use this file.

## How the whole fits together

Work this out for each feature. No fixed chain, order, number of threads, or test environment exists. Before the overview, answer these questions:

- What does each part do, and what does it need from the others?
- If one part changes, which others does that affect?
- What shows the user that the whole feature works, and where can that run?

Put the answers in the overview and on the feature page. Keep them as short as the feature allows. A feature with one part needs one line.

## Splitting work into jobs

- Each repo of the feature gets at least one work thread. No thread works in two repos.
- Use one thread for each repo by default.
- Add a second thread in a repo only when its part can be built and merged separately. It must edit none of the same files.
- Each job ends as the overview says: draft PR, branch, document, or answer. Not all work needs a PR.
- Write each contract exactly in the overview. Only the leader changes a contract.

## Subagents of the leader

Send one research subagent for each open area. Give it the goal of the feature, the repo, and the question. Send one planner subagent for each job. Give it only this brief:

```
Goal of the feature: <one sentence>. Your job: <job> in <repo>. It ends with <result>.
Contracts that the job provides and uses: <exact text, or none>.
Use the `make-plan` skill. Write the plan in `thoughts/shared/plans/` of <repo>.
Keep `status: draft`, also when no question is open.
Do not ask the user. Send each open question back to the leader in your answer.
```

With no dispatch tool, do the research and the plans yourself.

Answer the planner questions that facts can answer. Put each other question in the row `Risks and product choices`, with your pick.

To change a draft plan, send its planner the same brief, the plan path, and the change. Send a known gap in a plan to its planner before you send the overview. Name each choice that the change adds in the overview. The user approves nothing unseen.

## Overlap

Before the overview, compare the planned files with the plans of other active feature pages. Put each overlap in the overview with a proposed order.

## Overview template

```
<Feature>: <goal in one sentence>
| Thread | Repo | Job | Ends with | Waits for | Plan |
How it fits together: <what each part does and passes on>
Shared between threads: <exact contracts, or none>
How the whole is checked: <what is run, where, and what picture or video shows it>
Risks and product choices: <each with the leader's pick, its cost, and how to undo it, or none>
Not included: <what the user might expect but will not get>
Decision: approve this overview and the plans it links?
```

## Feature page template

The page goes in `thoughts/shared/features/<slug>.md` of the repo that holds most of the work. `<slug>` is the feature name in kebab-case.

```
---
kind: feature
status: planning | active | done | stopped
leader: <thread id>
date: YYYY-MM-DD
---
# <Feature>
## Goal
## Threads        (per thread: title, thread id, repo, job, how it ends, plan path, blocked by)
## How it fits    (the parts, what each needs from the others, how the whole is checked)
## Contracts      (what the threads share, exact)
## User decisions (date, the user's exact words, what it settled)
## Changes        (small changes the leader made after approval, with the reason)
## Open questions
## Lessons
```

- Find your thread id for `leader:` with `t3_thread_list({allProjects: true, titleContains})`.
- Keep the page at about two pages. Put long material in linked files.
- Under `Open questions`, write the question and the facts. Your pick stays off the page, because threads read it.
- A newer decision replaces the older one and keeps its date.

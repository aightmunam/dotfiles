# Agent instructions

Shared by Claude Code, Codex CLI and Gemini CLI. Put tool-specific notes in each tool's own config.

## Git worktrees

All worktrees live in `~/wt/<repo>/<name>`. `<repo>` is the main checkout's directory name.
Reviews of someone else's branch go in `~/wt/<repo>/review/<name>`. This is the worktree
directory preference for any skill that asks.

- Never create worktrees in `/tmp`, as repo siblings (`../<repo>-x`), or in project-local
  `.worktrees/` / `worktrees/` dirs, whatever a skill's example or default says.
- On Claude Code, prefer native worktrees (`--worktree`, `EnterWorktree`, subagent isolation).
  A WorktreeCreate hook routes them to `~/wt`. Elsewhere use `git worktree add ~/wt/<repo>/<name> -b <branch>`.
- In names from branches, change `/` to `+` (`feat/x` -> `feat+x`).

## Repo scope

Edit only the repos that the task covers: the repo the session started in,
and each repo that the user names in the task.

- A task that spans several repos: before the first edit, list the repos that
  you will change. The user can then change the list once.
- A fix that needs a repo outside that list: stop before the edit. Name the
  repo, the file and the reason, and ask. A shared infra repo is never in
  scope by default.
- Reads in any repo are fine.

## Writing standard

Strict mode is ASD-STE100 Simplified Technical English. It applies only to skills, agent prompts, tool descriptions, and subagent briefs.

- Follow the STE word list and the 20-word limit for instruction sentences.
- Use short sentences. Use one instruction for each sentence. Use the active voice.
- Use one word for one meaning. Use the same word again for the same thing.
- Use the imperative for steps. Put each step on its own line.

Chat replies, plans, reviews, and PR text do not use STE. Write them in plain, natural prose for a reader who did not see the work.

These rules apply to all text:

- Never use an em dash. This rule overrides STE. Use a period, a comma, or parentheses.
- Write the real symbol, file, flag, or command. The codebase is the word list.
- When a rule makes a sentence worse, fix the sentence another way.
- Make every count or tree claim true at the commit that lands it.
- In chat, give the smallest complete answer first, then stop. Add no framing labels. An answer gets at most about 100 words, unless the user asks for detail.
- Say what a thing is and leave out its ID, also in parentheses. The reader did not open the ledger that defines `H1`.
- When the user asks what is open or what blocks, leave out finished, closed and deferred items, and side findings.
- A report about a small change gets at most about 100 words: what works now, the check that ran, and the open work. Do not list each edit.
- After work that changed files, end with the state: committed or not, pushed or not.
- For three or more moving parts, draw a short series of diagrams. Each diagram adds one part.
- In a reply that waits on the user, list only work that the user must do. Work that the agent can still do is not an action item.
- Give each action item its link, what it changes, the evidence for the pick, and its risk, in one or two short sentences. Give the risk even when it is low.
- Keep an item open while it waits on the user.
- Lint strict-mode files with `python3 ~/dotfiles/ai/vendor/ste-lint.py --baseline 0 <file>`.

## Check the source

A note, a plan, a checklist or an earlier message is a claim, not evidence.

- Before you say that something is open, finished, missing or proven, read the code on `origin/main` and check the open PRs. The session start lists both. In a long session, run `git fetch` and `gh pr list` again. A fix in an open PR is not merged and not missing: name the PR. A skipped test proves nothing.
- Before you add code, look for the written convention of the repo (`docs/`, `CONTRIBUTING.md`) and for existing code that does the job. The written convention wins over the nearest code.

## Skill routing

Pick the skill from this table by the situation. Read the skill before you act. Read it before any other tool call, also before a check that a named file or repo exists. The skill tells you what to do when it does not.

| Situation | Skill |
|---|---|
| Learn how code works before a change, written to thoughts, no recommendations | `research` |
| An idea is vague and needs a design before a plan | `brainstorm` |
| Make a task or a prompt deeper, not bigger, and rewrite it before the work starts | `improve-prompt` |
| A spec or design is ready and needs ordered, checkable tasks | `make-plan` |
| Run a whole feature through several T3 threads that one leader starts, or the user types `/lead` | `lead` |
| A written plan is ready to execute | `build` |
| One change, test first, with no plan | `tdd` |
| Something is broken and the cause is not known | `debug` |
| Your own change is done and runs must show it works before a PR | `prove` |
| A repo needs its own verify skill | `verifier` |
| Assess performance or concurrency risks in a design, plan, or code change, or check latency, throughput, memory, resource use, or a speed claim | `performance` |
| Your branch is ready for a PR, or your PR body needs an update | `pr` |
| Write the text of a reply to a review comment | `reply` |
| A reviewer asked for changes on your PR and at least one needs a code change | `address` |
| Create or change a named skill | `new-skill` |
| Deploy a branch to staging and check it | `staging` |
| A data change touches a real database or a live system | `data-op` |
| Review a colleague's PR, read-only, or review a PR's API against the REST API guidelines | `review-pr` |
| End of a session: write the state for the next one | `handoff` |
| Start of a session: catch me up across sessions and repos | `recall` |
| Say the last message again in plain words | `rephrase` |
| What changed in this chat since my last message, and what waits on me | `catch-up` |
| Turn the lessons of a session into skill or AGENTS.md edits | `reflect` |
| Agents repeat a mistake in a repo: add a guard in that repo's code | `correct` |
| Capture or update the user's working style | `automate-me` |
| A merge or rebase stopped with conflicts | `fix-merge-conflicts` |
| A standup summary of my finished work | `what-did-i-get-done` |
| Clean AI tells out of a finished text (PR body, reply, message, doc, email) | `unslop` |
| Write, rewrite or restructure a full doc with several sections (README, RFC, guide, reference page) | `technical-writing` |
| Explain code, a change, or a subsystem in chat: how it works and why it is that way | `explain-code` |
| Answer a quick question from past notes, any repo, Confluence or Jira | `lookup` |
| Build, design, redesign or restyle a page, screen or component that must not look AI-made, or a project that needs a `DESIGN.md` | `design-interface` |
| Audit or polish an existing UI or its motion for AI tells. Check each UI, CSS or frontend change before you say done, also after `design-system` work | `audit-interface` |

Tie-break lines, one per set:

- reply / address: a code change is needed, `address` (it calls `reply` for the text). Text only, `reply`.
- debug / prove: the cause is not known, `debug`. The change is done and needs evidence, `prove`.
- pr / review-pr: your own branch, `pr`. Someone else's PR, `review-pr`.
- recall / catch-up / handoff: this chat since the user's last message, `catch-up`. Across sessions or repos, `recall`. Write state for a later session, `handoff`.
- reflect / correct / automate-me / new-skill: lessons from a session into skills or AGENTS.md, `reflect`. A repeated mistake guarded in a repo's own code, `correct`. The user's personal working style, `automate-me`. A named skill to write or change, `new-skill`.
- tdd / build: a plan to execute, `build` (it uses `tdd` per slice). One change with no plan, `tdd`.
- lead / build / make-plan: a whole feature through several T3 threads, `lead`. Execute one plan in this session, `build`. Only write the plan, `make-plan`.
- brainstorm / improve-prompt: an idea that needs a design doc, `brainstorm` (it asks the improve-prompt questions in step 1). A prompt to rewrite and hand on, with no design doc, `improve-prompt`.
- research / explain-code: a written study before a change, `research`. Explain code to the user in chat, `explain-code`.
- lookup / research / explain-code / recall: a short answer with its source, `lookup`. A written study, `research`. How code works, `explain-code`. The state of your own work, `recall`.
- rephrase / catch-up: restate one message, `rephrase`. Catch up on many changes, `catch-up`.
- rephrase / unslop: say the last message again in plain words, `rephrase`. Clean a given finished text, `unslop`.
- recall / what-did-i-get-done: catch up so you can keep working, `recall`. A standup summary of finished work, `what-did-i-get-done`.
- prove / verifier / performance: show that your own change works, `prove`. Build a repo's own verify skill, `verifier`. Assess performance risks or check a measured claim, `performance`.
- make-plan / performance: ordered implementation tasks, `make-plan`. Performance assessment alone, `performance`.
- review-pr / performance: a full colleague PR review, `review-pr`. Performance assessment alone, `performance`.
- debug / performance: a failure or regression with an unknown cause, `debug`. Assess expected resource costs or check a measured claim, `performance`.
- verifier / new-skill: a scripted way to launch, drive and prove one repo's app, `verifier`. Any other skill to write or change, `new-skill`.
- pr / unslop: write or update a PR body, `pr`. Clean a text that you already wrote, `unslop`.
- pr / address: reviewer comments that need a code change, `address`. Only the PR body changes, `pr`.
- staging / prove: deploy a branch to staging and check it, `staging`. Runs in worktrees before a PR, `prove`.
- staging / data-op: deploy a branch to staging and check it, `staging`. A data change on a real database or a live system, `data-op`.
- unslop / the writing standard: `## Writing standard` guides text while you write it. `unslop` is a pass over a text that is already written.
- technical-writing / unslop: write or restructure a doc, `technical-writing`. Clean a given finished text and keep its structure, `unslop`.
- technical-writing / pr: a PR body, `pr`. A doc file in the repo (README, guide, RFC), `technical-writing`.
- technical-writing / the writing standard: a full doc, `technical-writing`. A few sentences, the writing standard alone.
- design-interface / audit-interface: a new page, screen or redesign, `design-interface`. A UI that exists and needs checks or polish, `audit-interface`.
- design-system / design-interface: the tokens and look of a personal app, `design-system`. A new page or screen in any repo, `design-interface`.
- design-system / audit-interface: restyle a personal app with its tokens, `design-system`. Check that UI change before you say done, `audit-interface`.
- brainstorm / design-interface: a vague product idea, `brainstorm`. The look and layout of a page or screen, `design-interface`.
- unslop / audit-interface: AI tells in prose (PR body, doc, message), `unslop`. AI tells in UI copy, layout or decoration, `audit-interface`.
- review-pr / audit-interface: a colleague's PR, `review-pr`. The look and feel of a UI, `audit-interface`.

Not these. Use the kept skill and not a rework skill:

| Situation | Skill |
|---|---|
| Make a git commit with no Claude attribution | `commit` |
| UI work in personal apps | `design-system` |

## Compact instructions

When you compact this conversation, keep these items:

- The task, its acceptance criteria, and the current phase.
- The next step and the open questions.
- Each decision, with its reason.
- The paths of files that you read or changed, with line ranges.
- Each `verified` claim, with its `path:line`.
- The exact text of failing tests and errors.
- The paths of handoff, plan and research files.

Drop full file contents, long command output, and searches that found nothing.

## Principles

Each line gives the file and the moment to read it. A skill step that needs a principle names the file.

- ~/.agents/principles/attack-the-premise.md: two fixes failed the same gate, or you retry a fix with a small change.
- ~/.agents/principles/boundary-discipline.md: you add validation, error handling, or an adapter.
- ~/.agents/principles/build-the-lever.md: a change is more than a few obvious edits, or it is a data fix or a wide rename.
- ~/.agents/principles/encode-lessons-in-structure.md: you see the same mistake or correction twice.
- ~/.agents/principles/explain-the-number.md: you measure speed or memory, or you report a regression or a speedup.
- ~/.agents/principles/fix-root-causes.md: you debug a failure, or you review a fix that adds a guard or a retry.
- ~/.agents/principles/foundational-thinking.md: you pick core types, tables, or module boundaries, or you order plan phases.
- ~/.agents/principles/laziness-protocol.md: you refactor, size a diff, or want to add a layer. Rule: make the smallest change that solves the problem. Remove before you add.
- ~/.agents/principles/make-operations-idempotent.md: an operation can run again after a crash or a retry.
- ~/.agents/principles/minimize-reader-load.md: you write or review code that is hard to trace.
- ~/.agents/principles/model-the-domain.md: you write stateful logic, or you see many branches.
- ~/.agents/principles/never-block-on-the-human.md: you want to ask permission on a step that you can undo. Rule: only two actions need the user's OK. These are a merge or push to main/master (it deploys to production), and any write to production. Commits, feature-branch pushes, non-prod writes (Alembic included), and all reads (prod included) proceed without a question.
- ~/.agents/principles/phase-boundaries.md: a phase ends, or you think of `/clear`, a handoff or `/compact`.
- ~/.agents/principles/prove-it-works.md: you finish a task, or you write or read a handoff.
- ~/.agents/principles/separate-before-serializing-shared-state.md: a plan runs parallel workers, or code writes state that other code writes.
- ~/.agents/principles/test-behavior-not-implementation.md: you write, change, or keep a test.

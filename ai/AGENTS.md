# Agent instructions

Canonical instruction file shared across Claude Code, Gemini CLI, and Codex CLI.
Everything here applies to every agent. Tool-specific notes live in each tool's
own config, not here.

## Git worktrees

All worktrees live in one place: `~/wt/<repo>/<name>`, where `<repo>` is the
main checkout's directory name. Reviews of someone else's branch go under
`~/wt/<repo>/review/<name>`. This is the declared worktree directory preference
for any skill that asks.

- Never create worktrees in `/tmp`, as siblings of the repo (`../<repo>-x`),
  or in project-local `.worktrees/` / `worktrees/` dirs, whatever a skill's
  example or default says.
- On Claude Code, native worktrees (`--worktree`, `EnterWorktree`, subagent
  isolation) are already routed to `~/wt` by a WorktreeCreate hook; prefer
  them. Elsewhere use `git worktree add ~/wt/<repo>/<name> -b <branch>`.
- Use `/` -> `+` in names derived from branches (`feat/x` -> `feat+x`).

## Repo scope

Edit only the repos that the task covers: the repo the session started in,
and each repo that the user names in the task.

- A task that spans several repos: before the first edit, list the repos that
  you will change. The user can then change the list once.
- A fix that needs a repo outside that list: stop before the edit. Name the
  repo, the file and the reason, and ask. A shared infra repo is never in
  scope by default.
- Reads in any repo are fine.

## Context7 for library docs

Use the Context7 MCP to fetch current documentation whenever the user asks about
a library, framework, SDK, API, CLI tool, or cloud service, even well-known ones
like React, Next.js, Prisma, Express, Tailwind, Django, or Spring Boot. This
covers API syntax, configuration, version migration, library-specific debugging,
setup instructions, and CLI tool usage. Use it even when you think you know the
answer; training data may not reflect recent changes. Prefer it over web search
for library docs.

Do not use it for: refactoring, writing scripts from scratch, debugging business
logic, code review, or general programming concepts.

Steps:
1. Start with `resolve-library-id` using the library name and the user's
   question, unless the user gives an exact ID in `/org/project` format.
2. Pick the best match by exact name, description relevance, code-snippet count,
   source reputation (High/Medium preferred), and benchmark score. If results
   look off, try alternate names or rephrase (e.g. "next.js" not "nextjs"). Use
   version-specific IDs when a version is mentioned.
3. `query-docs` with the selected ID and the user's full question (not single
   words).
4. Answer using the fetched docs.

## Writing standard

Write in ASD-STE100 Simplified Technical English. There are two modes.

- Strict mode: skills, agent prompts, tool descriptions, and subagent briefs.
- Flavored mode: chat replies, plans, reviews, and PR text.
- Use short sentences. Use one instruction for each sentence. Use the active voice.
- Use one word for one meaning. Use the same word again for the same thing.
- Use the imperative for steps. Put each step on its own line.
- Strict mode follows the STE word list and the 20-word limit for instruction sentences.
- Flavored mode keeps the structure but allows project terms and natural phrasing.
- Never use an em dash. This rule overrides STE. Use a period, a comma, or parentheses.
- Write the real symbol, file, flag, or command. The codebase is the word list.
- When a rule makes a sentence worse, fix the sentence another way.
- Make every count or tree claim true at the commit that lands it.
- In chat, give the smallest complete answer first. Add no framing labels.
- For three or more moving parts, draw a short series of diagrams. Each diagram adds one part.
- In a reply that waits on the user, list only work that the user must do. Work that the agent can still do is not an action item.
- Give each action item its link, what it changes, the evidence for the pick, and its risk. Give the risk even when it is low.
- Keep an item open while it waits on the user.
- Lint strict-mode files with `python3 ~/dotfiles/ai/vendor/ste-lint.py --baseline 0 <file>`.

## Skill routing

Pick the skill from this table by the situation. Read the skill before you act. Read it before any other tool call, also before a check that a named file or repo exists. The skill tells you what to do when it does not.

| Situation | Skill |
|---|---|
| Learn how code works before a change, written to thoughts, no recommendations | `research` |
| An idea is vague and needs a design before a plan | `brainstorm` |
| Make a task or a prompt deeper, not bigger, and rewrite it before the work starts | `improve-prompt` |
| A spec or design is ready and needs ordered, checkable tasks | `make-plan` |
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
| Build, design, redesign or restyle a page, screen or component that must not look AI-made, or a project that needs a `DESIGN.md` | `design-interface` |
| Audit or polish an existing UI or its motion for AI tells. Check each UI, CSS or frontend change before you say done, also after `design-system` work | `audit-interface` |

Tie-break lines, one per set:

- reply / address: a code change is needed, `address` (it calls `reply` for the text). Text only, `reply`.
- debug / prove: the cause is not known, `debug`. The change is done and needs evidence, `prove`.
- pr / review-pr: your own branch, `pr`. Someone else's PR, `review-pr`.
- recall / catch-up / handoff: this chat since the user's last message, `catch-up`. Across sessions or repos, `recall`. Write state for a later session, `handoff`.
- reflect / correct / automate-me / new-skill: lessons from a session into skills or AGENTS.md, `reflect`. A repeated mistake guarded in a repo's own code, `correct`. The user's personal working style, `automate-me`. A named skill to write or change, `new-skill`.
- tdd / build: a plan to execute, `build` (it uses `tdd` per slice). One change with no plan, `tdd`.
- brainstorm / improve-prompt: an idea that needs a design doc, `brainstorm` (it asks the improve-prompt questions in step 1). A prompt to rewrite and hand on, with no design doc, `improve-prompt`.
- research / explain-code: a written study before a change, `research`. Explain code to the user in chat, `explain-code`.
- rephrase / catch-up: restate one message, `rephrase`. Catch up on many changes, `catch-up`.
- rephrase / unslop: say the last message again in plain words, `rephrase`. Clean a given finished text, `unslop`.
- recall / what-did-i-get-done: catch up so you can keep working, `recall`. A standup summary of finished work, `what-did-i-get-done`.
- prove / verifier / performance: show that your own change works, `prove`. Build a repo's own verify skill, `verifier`. Assess performance risks or check a measured claim, `performance`.
- make-plan / performance: ordered implementation tasks, `make-plan` (uses performance assessment). Performance assessment alone, `performance`.
- review-pr / performance: full colleague PR review, `review-pr` (uses performance assessment). Performance assessment alone, `performance`.
- debug / performance: a failure or regression with an unknown cause, `debug`. Assess expected resource costs or check a measured claim, `performance`.
- verifier / new-skill: a scripted way to launch, drive and prove one repo's app, `verifier`. Any other skill to write or change, `new-skill`.
- pr / unslop: write or update a PR body, `pr`. Clean a text that you already wrote, `unslop`.
- pr / address: reviewer comments that need a code change, `address`. Only the PR body changes, `pr`.
- staging / prove: Deploy a branch to staging and check it, `staging`. Prove your own change with runs in worktrees before a PR, `prove`.
- staging / data-op: Deploy a branch to staging and check it, `staging`. A data change on a real database or a live system, `data-op`.
- unslop / the writing standard: the `## Writing standard` section in this file guides text while it is written. `unslop` is a pass over a text that is already written.
- technical-writing / unslop: write or restructure a doc, `technical-writing` (it runs `unslop` at the end). Clean a given finished text and keep its structure, `unslop`.
- technical-writing / pr: a PR body, `pr`. A doc file in the repo (README, guide, RFC), `technical-writing`.
- technical-writing / the writing standard: a full doc, `technical-writing` (it adds one mode for each section, headings, live counts). A few sentences, the writing standard alone.
- design-interface / audit-interface: a new page, screen or redesign, `design-interface` (it runs the `audit-interface` loop at the end). A UI that exists and needs checks or polish, `audit-interface`.
- design-system / design-interface: the tokens and look of a personal app, `design-system`. A new page or screen in any repo, `design-interface` (it reads `design-system` first for a personal app).
- design-system / audit-interface: restyle a personal app with its tokens, `design-system`. Check that UI change before you say done, `audit-interface`.
- brainstorm / design-interface: a vague product idea, `brainstorm`. The look and layout of a page or screen, `design-interface`.
- unslop / audit-interface: AI tells in prose (PR body, doc, message), `unslop`. AI tells in UI copy, layout or decoration, `audit-interface`.
- review-pr / audit-interface: a colleague's PR, `review-pr`. The look and feel of a UI, `audit-interface`.

Not these. Use the kept skill and not a rework skill:

| Situation | Skill |
|---|---|
| Make a git commit with no Claude attribution | `commit` |
| UI work in personal apps | `design-system` |

## Context and sessions

Sources: Anthropic context engineering, Matt Pocock `PHASE-BOUNDARIES.md`, Addy Osmani `context-engineering`, pstack `guard-the-context-window`.

Decide only at a completed phase boundary, not at a token count. Do not compact in the middle of a phase. At each boundary, go down this list and stop at the first yes. Tell the user the move and the reason.

1. **Continue.** The next phase needs this phase as a primary source, or the next phase fits in the smart zone (about 150k tokens). Research, brainstorm and make-plan for one change are the normal case.
2. **`/clear`.** The next task does not need this context. An example is a new, unrelated task.
3. **Handoff file.** The work moves to a new harness, a new repo, a colleague, or a side task. Use `handoff` only for these.
4. **Subagent.** The task needs no steering, for example a review or a bulk read. Send it to a subagent and keep this session.
5. **`/compact` with a focus.** The context is relevant, but the next phase does not fit. Give a focus, for example `/compact keep the endpoint design`.

Other rules:

- Start a fresh session for each build slice. Read the plan, the research doc and `git status` first.
- Trust the `verified` claims of a research doc at its SHA. Read the code again only for files that `git diff --stat <sha>..HEAD` shows.
- Send bulk reading to subagents. Keep their conclusions in the main session, not the files.

### Compact instructions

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
- ~/.agents/principles/prove-it-works.md: you finish a task, or you write or read a handoff.
- ~/.agents/principles/separate-before-serializing-shared-state.md: a plan runs parallel workers, or code writes state that other code writes.
- ~/.agents/principles/test-behavior-not-implementation.md: you write, change, or keep a test.

---
name: build
description: Use when a written plan is ready to execute. Use when the user asks you to build, execute, or implement a plan from make-plan, phase by phase.
---

# Build

## Definitions

- **Plan:** a `make-plan` plan in `thoughts/shared/plans/`. Each phase has its files, its interfaces, and its touched tests.
- **Brief:** the file that one implementer reads for one phase. You fill `brief-template.md`.
- **Ledger:** the folder `thoughts/shared/sdd/<plan>/` next to the plan. `<plan>` is the plan file name without `.md`. Put each brief, report, diff file, and reviewer brief of the run in the ledger.
- **Red:** the new test fails on its assertion with the value that you predicted. An import error, a collection error, a syntax error, or a wrong argument count is not red.
- **Receipt:** one line under the phase in the plan: `Fail-first: <test id> expected <x> got <y>`.
- **Deviation:** one row in `## Deviations` at the end of the plan, for each decision that the plan did not make. Rows are append-only. A wrong row gets a new row that replaces it. The evidence is a pointer (SHA, `file:line`, PR number), not prose.
- **Touched tests:** the test command of the phase. The plan or the test card `~/.agents/test-cards/<repo>.md` gives it.

You own the run. The implementer writes the code of a phase.

## The Loop

**First, read `brief-template.md` and `worker.md`. Then read each principle file that it names.** Steps 4 and 5 apply them. Do this also in a dry run.

1. **Read.** Read the plan once, in full. If its header says `status: in-progress`, read `stages.md` and follow Resume. For any other status except `approved`, stop and report it. A draft is not the user's yes. Read the test card. If it is missing, take the test commands from the repo config and say so. Work in `~/wt/<repo>/<name>` off the base branch of the plan. Set the plan to `status: in-progress`.
2. **Check names.** Compare each `Consumes` line with the `Produces` line of an earlier phase. For each mismatch, pick one name. Write a Deviation row for it. Do not change the phase text.
3. **Brief.** Fill `brief-template.md` for the next phase. Add the interfaces from earlier phases and each Deviation row that touches the phase. Read each principle file that the brief names.
4. **Dispatch.** When actors might write the same state, first remove the sharing. Read ~/.agents/principles/separate-before-serializing-shared-state.md before this step. Record the base SHA. Give the brief to one fresh implementer on the smaller model. In Claude Code, set `model: "sonnet"`. In Codex, keep the default model. Run phases in parallel only when `~/.agents/bin/plan-lint <plan>` names them on one `parallel:` line. Then each phase gets its own worktree, on a branch from the plan branch.
5. **Review.** Check input at the system boundary and trust typed data inside. Keep business logic in pure functions. Read ~/.agents/principles/boundary-discipline.md before this step. Write the diff from the base SHA to a file. Read the diff, not only the report. Run the touched tests yourself. For browser tests, obey the limit in `Slow commands` of `worker.md`. Do not break a check in this step. Step 7 does it one time for the phase. A concern about missing coverage is a finding. Check that the receipt shows red by the definition. For each `Assumed:` line in the report, open the cited `file:line`, or find the value in the phase text. If the source does not state the value, that is a finding. An `Open:` line means NEEDS_CONTEXT. Answer it from the plan in a new brief. If the plan has no answer, ask the user one question, with a recommended answer. If the report calls a failure a base problem, run that test at the base SHA in a detached worktree. A pass there makes it a finding. When the diff file exists, give one fresh `reviewer` the phase text, the brief, the report, and the diff file. Use `reviewer-brief.md`. If no `reviewer` type exists, use a general-purpose agent. With no dispatch tool, do the reviewer brief yourself, after your own review. Then write `review: inline` in the output.
6. **Fix.** A finding with no severity counts as Medium. A Low finding starts no fix round. Record it in step 7. Give each finding of Medium or higher to a new fresh implementer on the stronger model. In Claude Code, set `model: "opus"`. Send the brief, the report, the findings, and the branch. After each fix round, do step 5 again with a new fresh reviewer. Stop after three fix rounds on one phase. Then write a Deviation row for each open finding.
7. **Record.** Go on only when the reviewer gives PASS for the spec and for quality, or when step 6 stops. If step 6 did not stop, do the break pass of the phase now, as below. Check that the receipt is under the phase in the plan. The implementer writes it with `tdd`. Do not write it a second time. Commit the phase. Write `<ledger>/phase-<n>-verdict.md`. Its first line is `spec: <PASS or FAIL>, quality: <PASS or FAIL>`, from the last reviewer. Its second line is `head: <full head SHA>`. Then write each open finding, also each Low finding of an earlier round. Merge a parallel phase into the plan branch with `git merge --no-ff` when it has its verdict. Do not wait for the other phases. Then run the touched tests of each merged phase. Never write PASS for a phase that step 6 stopped. `prove` ticks the plan boxes and sets `status: done`. Never do either. Go to step 3 for the next phase.
   - **Break pass.** Do it one time for each phase, in the worktree of the phase. Commit the phase first. For each check that proves the phase, write one `open` row in `<ledger>/phase-<n>-breaks.md`, with the test name and the input file. If the file exists, continue at its first `open` row. Do one row at a time. Write `broken` in the row. Change the input in that one tracked file. Run only the test that must fail, by name. Undo the change with `git restore <input file>`. Write `fails` or `still passes` in the row. At the end, `git status --short` must show none of these input files. Each `still passes` row with no fix commit is a Medium finding. Give all of them together to step 6. This fix round counts toward the limit of three. The fix shows its own red run with `tdd`. Then write the fix commit in the row. Never set a finished row to `open` again.
8. **Finish.** After the last phase, read `stages.md`. Fix the Low findings together in one round. Then run the full suite once. Then run each stage in it (`prove`, the gate, a draft PR) without a question. Give the output template at the end.

## Rules

- **Touched tests per step.** The full suite runs once, at the end, before the merge point. Obey `Slow commands` in `worker.md` for your own commands too.
- **Reach the assertion.** If the new test stops before its assertion, add the smallest stub (the name, or the new parameter). Run it again. Only then write the receipt.
- **Use the sibling skills.** Each test-first step uses `tdd`. A failure with a cause that is not known uses `debug`.
- **A gamed gate is a reset.** If an implementer weakens a test or skips a check, reset the branch to the base SHA. Make the brief stricter. Dispatch again on the stronger model. This counts as a fix round.
- **A wrong gate gets its own change.** Fix the gate in a separate commit, with a Deviation row. Never go around it.
- **Proceed on reversible work.** Only a merge or push to main/master, and a production write, need the user's OK.
- **No dispatch tool.** Do each phase yourself. The brief is your instruction. Read each principle file that it names.
- **Cannot write files.** Put each brief, command, receipt, and Deviation row in your answer.

## Output Template

```
Plan: `<path>` (status: in-progress). Worktree: `<path>` on `<branch>`.
| Phase | Commits | Implementer | Receipt | Review | Touched tests |
| P<n> | <base7>..<head7> | <model of first dispatch>, <fix rounds> fix | Fail-first: <test id> expected <x> got <y> | spec <PASS or FAIL>, quality <PASS or FAIL>, <reviewer or inline> | `<command>`: <result> |
Deviations added: <count>. <one line each, with its pointer>.
Full suite: `<command>`: <result>. It ran once.
Prove: <outcome>, <doc path>, or "not run: <the user's limit>".
PR: <draft url | none: <the gate's reason> | none: PRs are off for this repo | not run: <the user's limit>>
Proof: <each file as ![<claim>](<absolute path>), or none>
Principles applied: <name> -> <choice it changed>, one for each principle file that you read.
```

## Repo Rules

- never touch a prod Salesforce org, not even --help. `~/.agents/local/work.md` names the prod orgs.
- No alembic upgrade or downgrade, and no DB mutation, on a production database without in-the-moment user confirmation.
- Do not read .env files.
- Worktrees only under ~/wt/<repo>/<name>.

## Red Flags

- A receipt shows an import, collection, or type error. Go back to Rules (reach the assertion).
- A step ran the full suite before the last phase. Go back to step 7.
- A phase started with no brief. Go back to step 3.
- You changed the text of a phase, or edited a Deviation row. Go back to step 2.
- Your output names a principle file that you did not open in this session. Go back to the start of the loop.
- You accepted a phase from its report alone. Go back to step 5.
- You went to the next phase with no reviewer verdict for spec and quality. Go back to step 5.
- You accepted an `Assumed:` line and did not open its cited `file:line`. Go back to step 5.
- You wrote phase code while a dispatch tool was there. Go back to step 4.
- You continued on a plan that was not `approved` or `in-progress`. Go back to step 1.
- You stopped after the last phase, and the user set no limit. Go back to step 8.
- You ticked a plan box or set `status: done`. Go back to step 7.
- An answer with no `Principles applied:` line. Go back to step 8.

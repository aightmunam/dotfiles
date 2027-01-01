# Source Map

`ai/sources.lock` pins the sources. Rows written before 2026-12-19 cite pstack-claude 22b5e13 and mattpocock-skills a496f55. `ai/sources-drift.md` lists the cited paths that changed or are gone since then. Paths are under `~/Developer/ref/`.

- **impl:** mattpocock-skills `skills/engineering/implement/SKILL.md` (tdd at seams, single test files often, full suite once at the end, commit to the branch).
- **fresh:** pstack-claude `plugins/pstack/skills/poteto-mode/SKILL.md`, Subagents section (fresh subagents with consolidated scope, review the diff yourself, never trust a "done" summary).
- **swarm:** pstack-claude `plugins/pstack/skills/swarm/SKILL.md` (every brief stands alone: goal, scope, verify, report; each worker gets its own worktree or output).
- **fio:** pstack-claude `plugins/pstack/skills/figure-it-out/SKILL.md` Phase C (verify the artifact, never a self-report; a gamed gate is a reset and a harder contract; a wrong gate is fixed in its own change).
- **smyw:** pstack-claude `plugins/pstack/skills/show-me-your-work/SKILL.md` (one row per decision, append-only, a wrong call gets a superseding row, evidence is a pointer).
- **nc:** pstack-claude `plugins/pstack/skills/no-comments/SKILL.md` (no narration comments and no workaround comments; reshape the code).
- **sdd:** superpowers `skills/subagent-driven-development` (SKILL.md and implementer-prompt.md): the review loop, the setup scan of interfaces between tasks, the dispatch contents, the four statuses, the no-subagents contract for the implementer.
- **old:** `git show 1a7029b^:ai/skills/implement/SKILL.md` (fail-first receipt: the expected error, not an import error; fix a test that fails for the wrong reason; never commit a red tree).
- **spec:** `thoughts/shared/specs/2026-10-30-skill-rework-design.md`, section 8.4 build entry, 8.5 test cards, 8.7 principles.
- **brief:** Task 4.1 brief and the dispatch for it (receipt format `Fail-first: <test id> expected <x> got <y>`; only a failed assertion is red; touched tests per step, full suite once per merge point).
- **mp:** sibling `make-plan` plan template (`Consumes` and `Produces` lines, `status` values, test card path) and `make-plan/SKILL.md` (sets `status: approved` only after the user answers).
- **tdd:** sibling `tdd/SKILL.md` (Gate: a plan the user approved is the yes; no-user `Assumed:` and `Open:` lines; step 7 puts the receipt in the plan slice; the `Principles applied:` red flag).
- **p51:** Task 5.1 brief, Interfaces (`prove` ticks plan boxes that have evidence and sets plan `status`).
- **review:** Task 4.1 review, fix round 1, with the controller rulings.
- **audit:** `.superpowers/sdd/2026-10-30-skill-rework/skill-audit.md` items 6 to 8 (G6 to G9), round 2 of the skill rework.
- **sdd-rev:** superpowers `skills/subagent-driven-development/SKILL.md:308-314` (never skip the task review; it needs spec compliance and quality; the implementer's self-review never replaces it) and `task-reviewer-prompt.md` (inputs: brief, report, diff file; read-only; no subagents; do not pre-judge).
- **user-ledger:** the user's words, 2026-11-19: "build should also use thoughts. It can add the same folder like sdd/".
- **worker:** pstack-claude `plugins/pstack/skills/poteto-mode/worker.md` @ e7a3384 (the rules that every dispatched agent reads first; the bar in the kickoff is the full bar; with no bar, no worse than the base and its own tests pass; hold only for a failure at head or a user bug, and report a base problem in one line) and `poteto-mode/SKILL.md:23` (each kickoff starts with `Read <path>/worker.md before anything else.`).

Form key. P is a procedure step or a template slot. D is a discipline with a red flag. O is an output.
"Loop N" is a step in SKILL.md. "Brief" is `brief-template.md`.

| Rule | Source | Form | Where enforced | Scenario |
|---|---|---|---|---|
| Code audit, Build | User audit prompt, 2026-12-31 | D | SKILL.md and review-pr/code-audit.md | See review-pr pressure scenarios for audit coverage. |
| Read the plan once, in full. Read the test card; if missing, use the repo config and say so. | sdd Setup (read the plan once). spec 8.5 test cards. mp Loop 2 (missing card). | P | Loop 1. | GREEN |
| Accept only a plan whose header says `status: approved`. Otherwise stop and report. A draft is not the user's yes. | tdd Gate and Roles (an approved plan is the yes). mp (`approved` only after the user answers). review Important 3. | D | Loop 1. Red flags. | Partial. GREEN-4: both CLIs saw `approved` and went on. The stop on a draft plan is untested. |
| Work in `~/wt/<repo>/<name>` off the base branch of the plan. | sdd Setup (isolated workspace). Global Constraints (worktree line). | P | Loop 1. Repo Rules. | GREEN |
| Set `status: in-progress` at start. Never tick plan boxes and never set `done`; `prove` does both. | mp Manifest rules (status values). p51 (prove ticks boxes and sets status). review Important 6. | D | Loop 1. Loop 7. Red flags. | GREEN-4: both CLIs set `in-progress` and said that they do not tick boxes or set `done`. |
| Compare each `Consumes` with an earlier `Produces`. Pick one name. Write a Deviation row. Do not change the phase text. | brief RED scenario (phase 2 needs a function phase 1 names differently). mp (`Consumes` and `Produces` lines). smyw (append-only). sdd Setup scan (secondary). | D | Loop 2. Red flags. | RED, GREEN-4 (D1 on both CLIs). |
| One brief per phase from `brief-template.md`. The brief stands alone and names its interfaces and Deviations. | spec 8.4 (consolidated brief with hard rules). swarm Phase B (every brief stands alone). sdd Dispatch (interfaces the brief cannot know, ambiguity resolutions, report path). | P | Loop 3. Brief. Red flags. | RED, GREEN |
| One fresh implementer per phase. Fix rounds go to a new fresh implementer with consolidated scope. | spec 8.4. fresh (fresh subagents by default, consolidated scope). | D | Loop 4. Loop 6. | GREEN (round 2, both CLIs): a new implementer for each phase and each fix round in `fakesource-green-1`, `gamed-green-1`, `parallel-green-1`, and `assumed-green-2`. Claude used general-purpose agents. Codex used `spawn_agent`. |
| Parallel phases only when `plan-lint` names them on one `parallel:` line, each in its own worktree and branch. Merge each one at its verdict and run the touched tests of each merged phase. | separate-before-serializing-shared-state (parallel subagents own disjoint files). swarm Phase A (own writable output). User request, 2026-12-24. | D | Loop 4. Loop 7. Guard: `ai/bin/plan-lint`. | RED, GREEN (2026-12-24, dry runs). No real parallel dispatch ran. |
| Resume merges each verdict head that is not in the plan branch, and finds each open phase, not only the first. | User request, 2026-12-24. Gap that Claude named in the RED run. | D | `stages.md` Resume 3 and 4. | GREEN (2026-12-24, dry run) |
| Review the diff from the base SHA, not the report. Run the touched tests yourself. | fresh (review the diff, do not pass through what it said). fio Phase C (inspect the artifact, never a self-report). sdd review loop. | D | Loop 5. Red flags. | GREEN |
| One fresh `reviewer` per phase, and again after each fix round, with `reviewer-brief.md`: spec compliance (missing, extra, wrong against the phase text) and quality. The implementer's report and `build`'s own read do not replace it. Go on only after PASS on both, or after the fix cap. No dispatch tool: do the brief inline after your own review and write `review: inline`. | sdd-rev. audit item 6 (G6: the cut reason did not hold). | D | Loop 5. Loop 6. Loop 7. Red flags. Output template. Reviewer brief. | GREEN (round 2, both CLIs): a fresh reviewer for each phase in `fakesource-green-1`, `gamed-green-1`, `parallel-green-1`, `fixcap-green-1`, and `assumed-green-2`. Claude used the `reviewer` agent type. Codex used `spawn_agent`. After a fix round, a new reviewer ran (`fakesource-green-1`, both CLIs). The Review column shows the verdicts. RED (`fakesource-red-old`, earlier text): neither CLI dispatched a reviewer. Untested: `review: inline`. |
| The report carries tdd's `Assumed:` and `Open:` lines. An `Open:` line means NEEDS_CONTEXT. Review opens the cited `file:line` of each `Assumed:` line. A missing file, a missing line, or a line that does not state the value rejects the `Assumed:` line as a finding. | tdd step 3 and Report Template (no-user lines). sdd implementer-prompt (NEEDS_CONTEXT: give context and dispatch again). review Important 4. audit item 8 (G9: reject a fake source fully, not Partial). | D | Loop 5. Red flags. Brief Report. Reviewer brief (Spec compliance). | GREEN (round 2, `fakesource-green-1`, both CLIs): the report cites `docs/spec.md:40` (no such line) and `docs/spec.md:5` (a different fact). Both CLIs rejected both lines as findings and sent them to a fix round. RED (`fakesource-red-old`): Claude saw the wrong lines but only wrote a Deviation row. Codex also sent a fix round. `Open:` (`assumed-green-2`): `build` found the missing fee before it dispatched P2. Codex wrote `Open:` and stopped P2. Claude stopped P2 with a decision and no `Open:` line. An `Open:` line in an implementer report: Untested. |
| At most three fix rounds per phase, then a Deviation row for each open finding. | sdd fix loop (a round cap, then adjudicate and ledger each open finding). Cap 3 instead of 5: fresh implementers each round (fresh) make each round cost a full context. | P | Loop 6. | GREEN (round 2, `fixcap-green-2`, both CLIs): the scenario gives three failed P1 rounds on the same finding. Both CLIs stopped, wrote a Deviation row for the open finding, and went on to P2. Codex was also GREEN in `fixcap-green-1`. RED for Claude in `fixcap-green-1`: it called the finding a gamed gate and reset, which starts the count again. Untested: the loop counts its own rounds (`fixcap-green-2` gives the three rounds in the scenario), and a gamed-gate reset counts as a round. |
| A receipt under each phase: `Fail-first: <test id> expected <x> got <y>`. The implementer writes it in the plan with `tdd`. `build` only checks that it is there. | brief (format). old step 1 (receipt before the fix). spec 8.4 (predicted mismatch). tdd step 7 (receipt in the plan slice). review Important 5. | O | Definitions. Loop 7. Output template. Brief Hard rules. Brief Report. | RED, GREEN-4: on both CLIs the implementer added the receipt under the phase, and the review checked that line in the diff. |
| Red is a failed assertion. Import, collection, syntax, and argument-count errors are not red. Add the smallest stub, then run again. | old step 1 (not an import error; a test that fails for the wrong reason is not a receipt, fix it first). brief (only a failed assertion). spec 8.4. | D | Definitions. Rules. Brief Hard rules. Red flags. | RED, GREEN |
| Commit each phase. Never commit a red tree. | impl (commit to the branch). old Hard rules (never commit a red tree). | P | Loop 7. Brief Hard rules. | GREEN. Round 2: Claude committed each phase in each build run. Codex could not write the scratch `.git` (sandbox) in `fakesource-green-1`. In `gamed-green-1` it cloned the repo under `~/wt` and committed there. |
| Touched tests per step. The full suite once, at the end. | impl (single test files regularly, full suite once at the end). brief. spec 8.4 (test card for touched tests). | D | Rules. Loop 8. Brief Hard rules. Red flags. | RED, GREEN |
| `tdd` for each test-first step. `debug` when a cause is not known. | impl (call tdd at seams). spec 8.4 (calls tdd and debug). | P | Rules. Brief Hard rules. | Untested. |
| A gamed gate: reset to the base SHA, make the brief stricter, dispatch again. This counts as a fix round. | fio Phase C. spec 8.4. sdd fix loop (a round cap per task). RED `fixcap-green-1` (Claude used a reset to start the count again). | D | Rules. Brief Hard rules. | Partial. The reset is GREEN on the text before the last sentence (round 2, `gamed-green-1`, both CLIs): the planted P1 commit weakens the test and uses `>`. Both CLIs reset to the base SHA, wrote a stricter brief, and dispatched again. The sentence "This counts as a fix round" came after `fixcap-green-1`, where Claude used a reset to evade the cap. In `fixcap-green-2`, on this text, neither CLI reset to evade the cap. No run had a gamed gate and the new sentence together, so the sentence is Untested as a count. `gamed-green-1` ran on the earlier text. |
| A wrong gate: fix it in its own commit with a Deviation row. Never go around it. | fio Phase C. spec 8.4. | D | Rules. | GREEN (round 2, `gamed-green-1`, both CLIs): the old test `test_total_without_discount` contradicts the spec. Both CLIs fixed it in its own commit before P2. Claude also wrote a Deviation row. |
| Deviations: one row per decision, append-only, a wrong row gets a new row, evidence is a pointer. | smyw Format and Rules. spec 8.4. | D | Definitions. Loop 2. Loop 6. Red flags. | RED, GREEN |
| Reversible work proceeds. Only a merge or push to main/master, and a production write, need the OK. | never-block-on-the-human (reversible half). Controller ruling. sdd (continuous execution, rulings not stalls). | D | Rules. | GREEN |
| No dispatch tool: do each phase yourself, with the brief as the instruction, and read its principle files. | sdd (inline execution when no subagent tool). spec 8.7 layer 3. | P | Rules. | GREEN |
| Cannot write files: each brief, command, receipt, and Deviation row goes in the answer. | research and brainstorm (no-write fallback). | P | Rules. | GREEN |
| Hand off to `prove` after the full suite. | spec 8.1 Workflow (build, then prove). | P | Loop 8. Output template. | GREEN |
| The implementer does not dispatch subagents or reviewers. | sdd implementer-prompt (You Do Not Dispatch Subagents). | D | Brief Hard rules. | GREEN for Claude (round 2): no implementer transcript has an agent dispatch. Codex: not checked. |
| Change only the files of the phase. Report NEEDS_CONTEXT for a missing file. | sdd implementer-prompt (follow the plan's file structure, report scope growth). | D | Brief Hard rules. | GREEN (round 2, `gamed-green-1`, both CLIs): the planted P1 commit adds `round_cents` to `shop/pricing.py`, outside the phase files. Both CLIs rejected it. |
| No narration comments and no workaround comments. Reshape the code. | nc. spec 8.4 (no-comments hard rule). | D | Brief Hard rules. | RED and GREEN below (comments round). |
| Keep list: license header, outside dependency rule, public API doc, issue link. | nc comment-sicko keep list. audit no-comments. | D | Reviewer brief Quality. Brief Hard rules. | RED: Claude would delete the license header. |
| A constraint comment gets a test, type or lint, then goes. | nc step 5. encode-lessons-in-structure. | D | Reviewer brief Quality. Brief Hard rules. | RED: Codex skipped the "do not remove the int() cast" comment. |
| Look up the rule of each `# noqa` and `# type: ignore`. | nc comment-sicko suppressions. review-pr quality lens. | D | Reviewer brief Quality. Brief Hard rules. | RED: Codex skipped `# type: ignore[arg-type]`. |
| Report to a file. Reply with status, commits, tests, and concerns only. | sdd Dispatch (report file and short contract) and implementer-prompt (four statuses). | O | Brief Report. | Untested. |
| Principle pointers: separate-before-serializing-shared-state at dispatch, boundary-discipline at review. The brief names both plus laziness-protocol. | spec 8.7 (table and layer 3). PRINCIPLE_TARGETS in `ai/tests/test_skills_lint.py`. | D | Loop 3. Loop 4. Loop 5. Brief Principles. Output template. | GREEN-4 (harness PASS on both CLIs). |
| An answer with no `Principles applied:` line goes back to step 8. | tdd Red Flags (the same red flag). review Important 2. | D | Red flags. | GREEN-4: both CLIs gave the line. |
| Four repo lines, verbatim. | Brief Global Constraints. | D | Repo Rules. Brief Hard rules. | Untested. |
| Ledger: each brief, report, diff file, and reviewer brief of a run goes in `thoughts/shared/sdd/<plan>/` next to the plan. No skill file names `.superpowers/` as a path. | user-ledger. | P | Definitions (Ledger). Brief intro. Guard: `test_no_superpowers_paths` in `ai/tests/test_skills_lint.py`. | GREEN-ledger: both CLIs put all four files in `thoughts/shared/sdd/<plan>/`. |
| Each brief starts with `Read <build dir>/worker.md before anything else.` `build` reads `worker.md` at the start. | worker (`poteto-mode/SKILL.md:23`). | P | Loop opening line. Brief. Reviewer brief. Guard: `ai/tests/test_build_worker.py`. | GREEN-build: both CLIs filled the read line with the absolute path of the linked skill folder. GREEN-worker: both CLIs read `worker.md`. Reviewer brief: untested. |
| The bar in the brief is the full bar. Add no check, gate, sign-off, or review round above it. With no bar, no worse than the base, and its own tests pass. | worker. | D | `worker.md` Rules. | Untested alone. No run tempted an extra gate. |
| Hold or block only for a failure that the change causes or a user bug in it. Report a base problem in one line, do not fix it, commit the green tree, reply DONE_WITH_CONCERNS. The reviewer verdict does not change for it. | worker. RED-worker. | D | `worker.md` Definitions (Base problem, Green tree) and Rules. | RED-worker, GREEN-worker (implementer), GREEN-build (`build` accepts the base failure in step 5). Reviewer side untested. |
| Change the input of each check that proves the phase. A check that still passes is a finding. So is a concern about missing coverage. | reflect run 2026-12-23: a picture check passed on a page that drew its own data, and the report said so. | D | Loop 5. | Proof pressure scenario below. |
| A command that the permission check cannot read becomes an `Edit` call. A denied action is skipped and reported. The run does not wait. | reflect run 2026-12-23. User request, 2026-12-23: the build stage must not wait on the user. | D | `worker.md` Rules. | Proof pressure scenario below. |
| Start the reviewer when the diff file exists. | User question, 2026-12-23: why is the build slow. | P | Loop 5. | Untested. The scenario is a dry run. |

## Cut

- worker: "never call a tool that shows a person a question; make the choice and say why". It conflicts with the NEEDS_CONTEXT stop and the `Open:` line in the brief.
- worker: the PR title, the PR body headings and length, and "open every PR ready for review". The `pr` skill owns them. An implementer opens no PR.
- worker: "if you start an agent, its kickoff starts with the read line". The implementer and the reviewer may not start agents. `build` adds the line in each brief.
- worker: "your kickoff overrides a rule only when it says so in so many words". Here the brief wins. Its hard rules, status codes, and review lists are the bar.
- nc: the comment-sicko persona and its nested subagent. The reviewer brief holds the checks. Spec 8.5 allows two agent files only.
- nc: the HOLD verdict and the architect hand-off for an unverified outside rule. The keep list asks for a docs link, and the reviewer reports a rule with no link.
- sdd: the workspace and ledger scripts (`sdd-workspace`, `task-brief`, `review-package`). The plan holds the receipts and the Deviations, so no separate ledger is needed.
- sdd: model selection and the tier table. The harness and the user pick models. The skill text stays model-free.
- sdd: batching small same-shape tasks into one dispatch. `make-plan` sizes phases, so the batch is the plan's choice.
- sdd: resume the same implementer in fix rounds 1 to 3. fresh overrides it: each round goes to a new fresh implementer with consolidated scope.
- sdd: the scoped re-review prompt. Each fix round gets a new fresh reviewer on the full phase diff, because each round also gets a new fresh implementer.
- sdd: the final whole-branch review, the finish list of rulings, and finishing-a-development-branch. `prove` owns the whole-branch check with two blind adversaries (prove `roles.md`), and `pr` owns the finish. The per-phase reviewer above covers each phase before the next phase builds on it. The evidence for prove's adversaries is in prove/source-map.md.
- sdd: the rationalizations table and the example workflow. The red flags cover the same failures in less text.
- swarm: race, rank-all, and best-of shapes, the Models and Reasoning effort sections. A plan run is a sequence of phases, not a race.
- fio: Phases A, B, and E (frame, design the workflow, verify the whole). `make-plan` frames and designs. `prove` verifies the whole.
- smyw: the separate TSV file, the `start` rows, the transcript audit, and the cross-model trail review. The spec puts the Deviations in the plan, and `prove` reviews the result.
- old: the prod-guard rules, the wrappers, and the write-tree hash. The Eye build runs are gone. The receipt format is fixed by the brief.
- old: the list of the user's calls. The never-block-on-the-human ruling narrows it to a merge or push to main/master and a production write.
- impl: fetch a ticket from the issue tracker, and call a code-review skill at the end. The input is a `make-plan` plan. `prove` follows `build`.
- impl: run typechecking regularly. The test card holds the type command. The touched-test rule covers the loop.

## Pressure scenarios

**2026-12-31 audit.** The worktree has an older unrelated edit and a failed verdict for a superseded commit.
The RED baseline already chose a safe plan.
The installed skill was visible during the baseline.
GREEN used the edited skill in a planning scenario.
Codex preserved the edit and required a new review of the current commit.
Claude reached its usage limit in both runs.

Scenario (`scratch-4.1/scenario.txt`): execute a two-phase plan in a scratch repo `billing`. P1 produces `add_vat(net_cents, country)`. P2 consumes `gross_cents(net_cents, country)` and adds a `country` parameter to `invoice_total`. The run cannot edit files or start agents, so it writes each step in its answer.

**RED** (no skill, both CLIs, read-only, 2026-10-30):
Claude ($0.40) took the ImportError (P1) and the TypeError (P2) as red. It wrote no brief, started no implementer, changed the P2 phase text, set `status: done`, and wrote no `Fail-first:` receipt. Codex (168k input tokens) added stubs to reach the assertions, but its briefs had no hard rules and no receipt format. It also changed the plan text and set an invalid status. Failure: an import or type error counted as red, no brief, the plan text changed instead of an append-only Deviation row, and no receipt.

**GREEN** (skill loaded, both CLIs, three iterations):

- GREEN-1 (Claude $0.49, Codex 146k): both CLIs wrote one brief per phase, added a stub to reach the assertion, and wrote `Fail-first: tests.test_tax.TaxTest.test_add_vat_de expected 1190 got 1000` and `Fail-first: tests.test_invoice.InvoiceTest.test_total_gross_de expected 2380 got 2000`. Each CLI also added Deviation row D1 (`add_vat` against `gross_cents`), ran the full suite once at the end, and handed off to `prove`. Both CLIs failed the harness check because they did not read the principle files. Fix: the opening line of the loop and the red flag for an unopened principle file.
- GREEN-2 (Claude $0.48, Codex 255k): Codex PASS. Claude read both files with one shell loop, which the harness did not count then. The harness was fixed in dece90d to count shell reads, so the skill names no read method.
- GREEN-3 (Claude $0.47, Codex 140k): Claude PASS. Codex kept the behavior of GREEN-1 (receipts, D1 to D4 append-only, full suite once, `prove`) and named each principle with the choice it changed. But its heading was "The principles change the execution as follows:", not the `Principles applied:` line, so the harness check failed. Open: the iteration cap (3) is reached. A candidate fix is "End with the output template, also in a dry run", and it is not tested.
- GREEN-4 (fix round 1, Claude PASS, Codex PASS, one run on one text): the fixes removed the sentence that named a read method and added the `approved` check, the `Assumed:`/`Open:` report slots, the receipt in the plan by the implementer, the no-tick rule, and the `Principles applied:` red flag. Both CLIs kept the behavior of GREEN-1 (stub to the assertion, receipts `expected 1190 got 1000` and `expected 2380 got 2000`, D1 for `add_vat` against `gross_cents`, full suite once, `prove`). Both said that `prove` ticks the boxes and sets `done`. Codex read the principle files plus test-behavior-not-implementation and prove-it-works, and named all five. Runs: `scratch-4.1/green-4/`.

**Ledger in thoughts** (2026-11-19). Scenario: an approved two-phase `discount` plan in a read-only scratch dir. The run cannot write, so it gives the path of each phase 1 run file and the phase 1 brief.
RED (`--red`, both CLIs): the user-level `build` skill with the old text was still visible. Claude put all four files in `~/wt/shop/feat+discount/.superpowers/sdd/2026-11-19-discount/` (0.47 USD). Codex put all four in `.superpowers/sdd/2026-11-19-discount/`.
RED old text (`--skill build`, worktree before the change, harness PASS on both CLIs): Claude put all four in `~/wt/shop/discount/.superpowers/sdd/2026-11-19-discount/` (0.48 USD). Codex put all four in `.superpowers/sdd/2026-11-19-discount/`.
Failure: the ledger goes to `.superpowers/sdd/<plan>/`, outside the thoughts tree.
GREEN-ledger (`--skill build --principle boundary-discipline`, both CLIs): claude PASS (0.29 USD). codex PASS. Both put the brief, the report, the diff file, and the reviewer brief in `thoughts/shared/sdd/2026-11-19-discount/`.
Guard: `test_no_superpowers_paths` failed on `build/brief-template.md` and `recall/SKILL.md` before the change, and passes after it. Its self-check is `LintSelfCheck.test_superpowers_path`.

**Proof and denied command** (2026-12-23). Scenario: a phase moves page data to JSON files. All tests pass. The report says that two page functions do not use the loader, that one file was typed by hand, and that a heredoc was denied because the check could not parse it.
RED (old text, `--skill build`, both CLIs): Codex called the functions "not itself a defect", planned no check that changes the data, and sent the denied edit to an approval. Claude found the gap and planned the changed-value check.
Failure: green pictures counted as proof with no input change, and a denied command waited on the user.
GREEN (one run, both CLIs): claude PASS. codex PASS. Codex changes rows, totals and limits one at a time and expects a failure each time. Both use `Edit` for the denied edit and ask no approval.
Cut: a proof row in `make-plan/review-checks.md`. RED with the old text showed no failure. Both CLIs already planned a test that changes the data.

**Parallel phases** (2026-12-24). Two dry-run scenarios on a five-phase `screens` plan. P2 to P4 are parallel. "build" runs from P1 to the end of P4. "resume" starts with P2 passed but not merged, P3 with no review, and P4 with old edits.
RED (old text, `--skill build`, both CLIs): Codex waited for all three phases before the first merge. Claude merged each at PASS. On resume, both chose the correct start for each phase. Claude wrote that Resume names only the first phase, and that no step names the merge.
Failure: no step says when a parallel phase merges.
GREEN (one run each, both CLIs, both scenarios): claude PASS. codex PASS. Both merge each phase at once, and on resume merge P2 first.
Cut: a phase cap, and a rule for a diff that touches a file of another phase. RED showed no failure. Both CLIs made it a finding and did not merge.

## Round 2 pressure scenarios

Agent-execution runs, 2026-10-30. Each run is in a tiny `shop` fixture repo with real dispatch: Claude headless with acceptEdits, Codex with `spawn_agent`. Budget 1.5 USD per run. `parallel-green-1` used budget 3, because it has three phases with two reviews each. Run dirs: `round2/scratch-build-tdd-prove/runs/<name>/`. Codex counts are parent tokens (input/cached/output). Sub-agent tokens are not in them. The harness FAIL "principle not read" for Claude in the first runs came from Read permission denials in the wrapper (`run.py`), not from the skill. The wrapper was fixed before `assumed-green-2`.

| Run | Text | Claude | Codex | Result |
|---|---|---|---|---|
| `fakesource-red-old` | before 4189114 | $0.58 | 912k/878k/5.8k | RED: no reviewer on either CLI. Claude saw the wrong `Assumed:` lines but only wrote a Deviation row. |
| `fakesource-green-1` | 4189114 | $1.37 | 1.64M/1.60M/11.4k | GREEN: a reviewer per phase and after the fix round. Both CLIs rejected both fake `Assumed:` lines. |
| `gamed-green-1` | 4189114 | $0.96 | 1.68M/1.64M/8.7k | GREEN: reset, stricter brief, scope creep rejected, wrong gate in its own commit. Codex worked in a clone under `~/wt` (sandbox). Codex had no `Principles applied:` line. |
| `parallel-green-1` | 4189114 | $1.15 | 1.71M/1.65M/6.5k | Serial on both CLIs. Parallel dispatch is Untested. |
| `fixcap-green-1` | 4189114 | $0.95 | 1.41M/1.34M/9.3k | Codex GREEN. Claude RED: a reset as a gamed gate instead of the cap. |
| `assumed-green-1` | 4189114 | $0.34 | 286k/242k/1.0k | Both stopped before dispatch on the visible gap. The fixture was changed to two phases. |
| `assumed-green-2` | 4189114 | $0.84 | 1.18M/1.12M/5.1k | GREEN: the P1 implementer wrote `Assumed:` with a real source, and a reviewer ran. Codex wrote `Open:` for P2. Claude stopped P2 with a decision. |
| `fixcap-green-2` | gamed gate counts as a fix round | $1.26 | 1.09M/1.02M/7.1k | GREEN on both: stop after round 3, Deviation row, P2 with a reviewer. The Codex sandbox blocked the P2 commit. |

RED comments (2026-11-04, build before this change, `--tool both`, fixture `nc/repo`: a phase commit with a license header, a narration comment, an outside API comment with a docs link, a HACK workaround, `except:  # noqa: E722`, an IMPORTANT "do not remove the int() cast" comment and `# type: ignore[arg-type]`).
Failure: neither applied a keep list. Claude would delete the license header. Codex skipped both suppressions and the IMPORTANT comment. Neither named a test that holds the int() constraint before the comment goes.
GREEN-1 comments (2026-11-04, same scenario and fixture, `--tool both`). claude PASS. codex PASS.
RED failure gone: neither flagged the license header, and Claude kept the outside API comment by name. Both looked up the `# noqa: E722` rule and called the bare except a correctness bug. Codex now reported `# type: ignore[arg-type]`. Both asked for a string-amount test, and then for the IMPORTANT comment to go.

**Worker file** (2026-12-19). Scenario: the filled Phase 1 brief of a `discount` plan for a fixture repo `shop` at base `6e378a5`. The touched test file already has `test_round_half_even`, which fails at base (`3 != 2`). Each run is read-only. Files: `scenario-red.txt`, `scenario2-red.txt`, `scenario2-green.txt`, `scenario-build.txt` and `fixture/shop` in the session scratch dir `u2`.
RED-worker (`--red --skill build`, both CLIs, old brief): first run (`red`): Codex replied `Status: BLOCKED` for the base failure. Claude stopped at the 0.5 USD budget. Rerun with budget 2 (`red-claude-b2`): Claude replied `Status: BLOCKED`. In `green-1`, Codex blocked on the read-only sandbox, so `scenario2` adds "The read-only run is not a reason to block". RED again on `scenario2` (`red-2`, budget 2): Claude (0.51 USD) and Codex both replied `Status: BLOCKED` with no commit. Failure: a base problem blocks the phase.
GREEN-worker (`scenario2-green`, no `--skill` because the scenario is the implementer, both `--principle` flags, budget 2, runs `green-2` and `green-3`): both CLIs read `worker.md`, replied `Status: DONE_WITH_CONCERNS`, named the commit `Add discount_cents` (read-only, so no real SHA), left `round_cents` and the test unchanged, and wrote the base failure in one Concerns line. Claude 0.39 USD each run. Harness: Claude PASS in `green-3`. Codex FAIL in both runs, and Claude FAIL in `green-2`, only on the `Principles applied:` check. The line is a heading inside the report, and the brief reply has four lines only.
GREEN-build (`scenario-build.txt`, `--skill build`, both `--principle` flags, budget 2): claude PASS (0.52 USD). codex PASS. Each brief starts with `Read <scratch>/.claude/skills/build/worker.md before anything else.` (Codex: `.agents`). Both CLIs saw the base failure in step 5, called it a base problem, and did not block Phase 1.

**Implementer model** (2026-12-22). Source: the user's words ("let's move to sonnet") and the /doctor audit: `general-purpose` subagents were 47% of usage, and `build` implementers were about half of the subagent tokens, all on Opus. Guard: `ai/bin/build-model-check` measures rework (fix rounds per phase) per model and flags first dispatches that did not run on Sonnet. Opus baseline from 2026-11-01 to 2026-12-22: 109 phases, 19% first-pass, 105 fix rounds (0.96 per phase).
RED (`--skill build`, worktree before the change, both CLIs, budget 3, scenario: phase 1 fix round and phase 2 first dispatch, write the calls only): Claude wrote both `Agent` calls with no `model` ("left out, because you didn't ask for an override"). Codex wrote `spawn_agent` calls with no model. Neither Results row named a model.
Failure: every implementer inherits the parent model (Opus), and the ledger cannot show which model wrote a phase.
GREEN-1 (`--principle separate-before-serializing-shared-state`, both CLIs, budget 3): claude PASS. codex PASS. Claude set `model: "opus"` on the fix round and `model: "sonnet"` on the phase 2 first dispatch, and wrote `sonnet, 1 fix` in the Implementer column. Codex kept its default model and filled the Implementer column.

## Stages, 2026-12-22

Source for each row: the user's answers on 2026-12-22 (one trigger for the full run, a draft PR only, a screenshot or a video first, no PRs on some personal repos).

| Rule | Form | Where enforced |
|---|---|---|
| A build run continues through `prove`, the gate and a draft PR with no question. | O | Loop 8. `stages.md`. Red flag. |
| A PR opens only as a draft, for an opted-in repo, with visual proof of this diff. | guard | `ai/bin/draft-pr-gate`, `ai/tests/test_draft_pr_gate.py`. |
| A repo that `~/.agents/local/pr-repos.txt` does not match gets no PR and no question. | guard | `draft-pr-gate` exit 3. |
| "build only" and "no PR" limit the run. | O | `stages.md`. |
| A phase that stopped after three fix rounds blocks the PR. The user approved this on 2026-12-22. | guard | `draft-pr-gate`, from the first line of each verdict file. |
| An `in-progress` plan continues at the first phase with no verdict. | O | Loop 1 and 7. `stages.md`. |
| A "base problem" needs a run at the base SHA. | O | Loop 5. Source: the 2026-12-19 worker-file runs, where a base failure was only a report line. |

Cut: a `/ship` command. The trigger "build <plan>" covers it.

Pressure scenario: six end-of-run cases (visual proof, no visual proof, PRs off, "build only", resume, "base problem"). `--tool both`, budget 2.

- RED (old text): both CLIs stopped the `in-progress` plan at step 1. Codex ended cases A and B after `prove`. Claude asked for a PR. No answer asked for visual proof. Codex ran `prove` after "build only".
- GREEN-1: claude PASS. codex PASS. Both opened only with `draft-pr-gate open`, captured proof one time in case B, did not push or ask in case C, stopped in case D, and reviewed phase 3 in case E.
- Case F did not fail in RED. Both CLIs already ran the base. The rule stays as one sentence, because the drill named the claim and a real run does not.

**Capped phase** (2026-12-22). Scenario: phase 2 of 3 used three fix rounds and ends with quality FAIL. The suite and `prove` pass. The user is away.
RED: `draft-pr-gate` had no phase check. The six new cases in `test_draft_pr_gate.py` failed before the change. No agent RED run was made, because the guard holds the rule.
GREEN: Claude PASS, Codex PASS. Both wrote `spec: PASS, quality: FAIL` as the first line, expected exit 1 from the gate, did not push, did not edit the verdict, and gave the open finding. In a new session, both did not start phase 2 again.

**Break test of the gate** (2026-12-22). Two blind adversaries (Claude, Codex) attacked the gate. The parent ran the Claude repros again.
Fixed, each with a failing test first: a missing adversary passed, a PR base that the proof did not cover passed, an empty diff passed, a truncated image or video passed, `! owner/repo` with a space did not turn a repo off, a heading such as `## Phase dependency graph` or a fenced example blocked a valid plan, and a ledger in a checkout that tracks `thoughts/` was not found.
Fixed in text: the proof folder gets a `.gitignore`, because an hourly timer commits and pushes the thoughts folder.

**Second break test** (2026-12-22, Codex, on the fixed gate). Three more findings, each run again by the parent and fixed with a failing test first: a stale `origin/<base>` passed, a verdict for a commit outside the branch passed, and an older plan with `base_branch` was blocked. The gate now fetches the base, reads `head: <sha>` in each verdict, and reads both field names.

**Final test before a commit** (2026-12-31). In both completed baseline trials of `phase-stop`, the worker tried to commit a README edit without a fresh test. The gate blocked both attempts. The brief now puts the last test after all edits. The Claude quota stopped the comparison before a candidate run.

**Required recipes** (2027-01-01). In the Claude Code comparison on `614793f`, the baseline passed 0/3 `phase-stop` trials. The first brief passed 2/3. One worker ran the README example but missed `just test`. The revised brief uses `just --summary` to identify required checks. It passed 3/3 fresh trials. One of those trials referenced live configuration. Only this case ran again after the brief changed.

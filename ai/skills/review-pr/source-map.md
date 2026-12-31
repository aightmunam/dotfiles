# Source Map

`ai/sources.lock` pins the sources. Rows written before 2026-12-19 cite pstack-claude 22b5e13 and mattpocock-skills a496f55. `ai/sources-drift.md` lists the cited paths that changed or are gone since then. Paths are under `~/Developer/ref/`.

- **rp:** `ai/skills/review_pr/SKILL.md` (removed after eec5ad9; read it in git history). The old skill. It gives the 7 steps, the arguments, the paths, the C+ light doc format, and the mermaid rules.
- **ra:** `ai/skills/review_api/SKILL.md` (removed after eec5ad9; read it in git history). The REST API guidelines, the severity words, and the convention rules.
- **br:** pstack-claude `plugins/pstack/skills/blast-radius/SKILL.md`.
- **tnr:** pstack-claude `plugins/pstack/skills/thermo-nuclear-review/SKILL.md` and `thermos/SKILL.md`.
- **tnq:** pstack-claude `plugins/pstack/skills/thermo-nuclear-code-quality-review/SKILL.md`.
- **ds:** pstack-claude `plugins/pstack/skills/deslop/SKILL.md`.
- **nc:** pstack-claude `plugins/pstack/skills/no-comments/SKILL.md`.
- **pcr:** mattpocock-skills `skills/engineering/code-review/SKILL.md`.
- **sp:** superpowers `skills/requesting-code-review/code-reviewer.md`.
- **spec:** `thoughts/shared/specs/2026-10-30-skill-rework-design.md`, section 8.4 review-pr entry, line 489 (each finding states its ladder step), line 509 (the summary slot), line 638 (the API rules move here).
- **ag:** `ai/agents/reviewer.md`.
- **eye:** `~/Developer/work-dashboard/eye/services/firefighter/review_play.py` and `review_documents.py` (read only).
- **gr:** `~/Developer/grimoire/app/data/parser.py` (read only).
- **tw:** `ai/skills/technical-writing/layers.md` (pstack technical-writing, adapted).
- **fcd:** `ai/skills/fact-constrained-debugging/SKILL.md` (removed after eec5ad9; read it in git history) (the form bar).
- **ia:** pstack-claude `plugins/pstack/skills/interrogate/SKILL.md`, lines 26-30 (verify each finding by its command, drop the rest).
- **do:** `ai/skills/data-op/SKILL.md` line 36 (`lock_timeout`, data before DDL) and `data-op/paths.md` "Alembic data migration". **fmc:** `ai/skills/fix-merge-conflicts/SKILL.md` line 22 (heads from `revision` and `down_revision`).
- **audit:** `.superpowers/sdd/2026-10-30-skill-rework/skill-audit.md`, items 1, 2, 3 and 10 (G1, G12), round 2.
- **performance-assessment:** `ai/skills/performance/SKILL.md` and `assessment.md`, broadened at the user's request on 2026-11-09.

Form key. P is a procedure step or a template slot. D is a discipline with a red flag. O is an output.
"Loop N" is a step in SKILL.md. "L" is `lenses.md`. "T" is `review-template.md`. "A" is `api-checklist.md`.

| Rule | Source | Form | Where enforced | Scenario |
|---|---|---|---|---|
| Code audit, Full audit | User audit prompt, 2026-12-31 | D | SKILL.md and review-pr/code-audit.md | See review-pr pressure scenarios for audit coverage. |
| Use the shared performance assessment in the Performance lens. Give its absolute skill path to the lens agent. Keep review findings and evidence rules. | performance-assessment. User request for broad performance reasoning in planning and review. | P | L Performance lens. | performance/source-map.md Broad assessment scenario and routing evals. Full review orchestration after this change is not pressure-tested. |
| Arguments: URL, number, or `user:branch`. With no argument, write the forms and stop. | rp Initial Response. | P | Loop intro. | Untested. The scenario gives a number. |
| 7 steps with the old numbers and names. `report_progress` at each step, total 7. | rp Process Steps. eye review_play (total=7, step names). | P | Loop. | Untested. No run had a `report_progress` tool. |
| Never wait for input. No follow-up step. | spec 8.4 (no input waits). eye review_play. | D | Loop intro. | Forced by the scenario ("Nobody will answer"), not GREEN. |
| Step 2 makes a worktree under `~/wt/<repo>/review/<name>` with `git worktree add` (was `local_review`, removed in Task 9.1). | rp Step 2. AGENTS.md worktree rule. | P | Loop 2. | Untested. The scenario skips step 2, as The Eye does. |
| Step 1 finds a ticket key, reads the ticket read-only, and saves the criteria from the ticket and the body to a file. `no criteria` when none exist. | pcr lines 68-72 (the Spec prompt gets the spec). audit item 1 (G1: review-pr never read the linked ticket). | P | Definitions. Loop 1. | R2-GREEN-1 Codex: criteria file from the PR body. REAL-2 Claude: `criteria.md` from the PR body, with "no ticket key". The ticket read is Untested. No run had a ticket key. |
| Intent lens: missing, not asked for, wrong. Each finding quotes the criterion line. Category `intent`. | pcr lines 68-72. audit item 1. | P | L intent lens. T category. | R2-GREEN-1 Codex: M1 `intent` quotes the criterion line. R2-GREEN-3 Claude: H1 `intent` quotes the CSV criterion, and the summary names the criteria that are not built. |
| Migration lens on an Alembic versions change: lock scope, `lock_timeout`, NOT NULL on an existing table, CONCURRENTLY, backfill apart from DDL, `downgrade()`, one head, expand before contract. Read only, no alembic command. | audit item 2. do. fmc. | P | L migration lens. T category. | R2-GREEN-1 Codex: H1 `migration`, NOT NULL with no default, with an `Evidence:` line. R2-RED found the same defect with no lens, so the GREEN gain is the checklist and the category. R2-GREEN-3 Claude: C1 NOT NULL with no default, with an `Evidence:` line. REAL-2 correctly sent no migration lens (no versions change). |
| Diff from `gh pr diff`, not `git diff main...HEAD`. | rp Step 3. | P | Loop 3. | GREEN-2 |
| What and How walkthrough briefs, with the mermaid rules. | rp Step 3. | P | Loop 3. L walkthrough briefs. L mermaid rules. | GREEN-2 |
| Lenses get the common header: the same scoped context, the lens is the task, no refusal. | spec 8.4 (reviewer conflict). Audit: reviewers ran as the old read-only analyzer agent and refused their lens. ag. | D | Loop 4. L common header. Red flags. | RED: audit. GREEN-2 (Claude). Codex sent no agent. |
| Each brief goes to `reviewer`. Fallback: general-purpose with the reviewer rules. Last fallback: do each brief yourself. A read-only session or plan mode does not stop a lens agent. A failed dispatch goes in the agent id cell. Read the principle files also when you do the briefs yourself. | ag. fcd Roles. R2-GREEN-1 Claude (claimed plan mode blocks agents, never tried, read no principle file). | P | Roles. L reviewer rules. | `reviewer` path REAL-1 (2 `reviewer` agents, each with more than one lens). REAL-1 deviated from one brief per lens (2 agents, several lenses each, haiku, walkthrough written by the run itself). General-purpose fallback GREEN-2 (Claude, 7 agents). Do-it-yourself fallback GREEN-2 (Codex). R2-GREEN-2 Claude after the plan-mode rule: 10 general-purpose agents in plan mode, 5 principle files read. |
| Only added or changed code, and its callers. | spec 8.4. tnr scope. | D | L common header. | GREEN-2 |
| No unfinished research. | spec 8.4. tnr. | D | Rules. L common header. | GREEN-2 |
| Intended breakage is not a finding, unless the author may not see the impact. | spec 8.4. | D | Rules. L common header. | GREEN-2 |
| Blast-radius lens replaces the regression lens. Read only. Name each caller. | spec 8.4. br. rp Agent 5. | P | L blast-radius lens. | GREEN-2 |
| Bug lens with fix-root-causes. A workaround that needs a long comment means wrong code. Security was in this lens until 2026-12-22. | spec 8.4. rp Agents 1 and 6. tnr. | P | L bug lens. | GREEN-2 |
| Quality lens: thermo-nuclear for Python, deslop items, no-comments items, Python idioms. Principles boundary-discipline, minimize-reader-load, model-the-domain. | spec 8.4. tnq. ds. nc. rp Agents 3, 4 and 6. pcr smell list. | P | L quality lens. | GREEN-2 |
| Quality lens: a few high-conviction findings. No style nits when a structural problem exists. | tnq lines 165-166. | D | L quality lens. | Untested. It replaced a severity line with no source after GREEN-2. |
| Quality lens discovers applicable agent instructions, README conventions, contribution guides, and linked shared standards. It cites documented rules, labels judgment calls, applies repo rules first, and reports conflicts. Project configuration identifies rules that tooling enforces. | pcr steps 3 and 4. User, 2026-11-09: approved standards discovery after inspection of work and personal repos. | P, D | L quality lens. | RED-S1, GREEN-S1, GREEN-S2 below. |
| Test lens with test-behavior-not-implementation. | sp (test coverage). rp Agent 3 item 4. | P | L test lens. | GREEN-2 |
| Performance lens. | rp Agent 2. | P | L performance lens. | GREEN-2 |
| Devex lens, if the diff changes settings, deploy config, or Alembic. | spec 8.4. | P | L devex lens. | Untested. The scenario has no settings or migrations. |
| Feature-flag leak lens, if the diff reads a flag. | spec 8.4. | P | L feature-flag lens. | Untested. The scenario has no flag. |
| API lens with the REST API guidelines, the severity map, and the convention rules. An API-only review uses this skill. The description and the AGENTS.md row name the API trigger. | spec line 638. ra. rp Agent 7. | P | L API lens. A. Description. | Untested. The scenario has no route. |
| One lens to one agent. Write each lens prompt to `<review root>/prompts/<slug>/<lens>.md` before you send it. Record the agent id. `## Lens runs` table in `# Summary`. Lens agents run on the session model, no `model` set, type `reviewer` or general-purpose. Red flag for each gap. | audit item 3 and G4 (debug/tenet-map.md:85 collapse). REAL-1 (2 batched haiku agents). R2-RED (Claude: 4 Explore agents on haiku for 8 lenses). | D | Loop 4. Red flags. T lens runs. Reply `Lens agents:`. | R2-GREEN-1 Codex: 10 agents for 10 lenses (rollout `spawn_agent` calls), 10 prompt files, `Lens agents: 10 for 10 lenses`. R2-GREEN-2 Claude: 10 general-purpose agents, no model; plan mode, so no prompt files; budget cap FAIL. REAL-2 Claude: 8 `reviewer` agents for 8 lenses, no model, 8 prompt files; budget cap before the doc. R2-GREEN-3 Claude (5 USD cap): 10 general-purpose agents for 10 lenses, no model, `## Lens runs` with 10 agent ids and 2 `no agent` rows with a reason, `Lens agents: 10 for 10 lenses`. Plan mode, so each prompt cell is `not written`. The prompt-file write on Claude is shown only in REAL-2. |
| Confirm each critical or high finding before the verdict: a targeted command as its own checks row, or read each hop of the traced path. `Evidence:` line in the body. Lower or remove a finding that the evidence does not show. Red flag for a C or H with no evidence. | ia lines 26-30. audit item 3. | D | Loop 5. Red flags. T `Evidence:` line. | R2-GREEN-1 Codex: H1 `Evidence:` with the hops read and a probe (exit 1, no sqlalchemy). R2-GREEN-3 Claude: C1 and H1 each have an `Evidence:` line and a reproduction row in `# Automated checks` (exit 1). H1 also lists the hops read. |
| Open each principle file that the lenses name, then merge: one finding per cause, more weight when two lenses agree, read the code when they disagree. | spec 8.4 (dedupe, weight, conflicts). spec 8.7. rp consolidation. | P | Loop 4. | GREEN-2 |
| PR comments only after the audit. A finding from a comment names its author. | spec 8.4. | D | Loop 4. Red flags. T body `Source:`. | GREEN-2 |
| Each finding has a ladder step. Lens findings are 2 or 3. Ladder step 4 needs a command from Loop step 5. Never ladder step 5. | spec line 489. ag. | D | Definitions. Rules. Red flags. T summary line. | GREEN-2 for the ladder slot. The Loop step 5 wording was edited after GREEN-2: Untested. |
| Severity is honest. High or critical needs a traced path. | spec 8.4 (never misreport priority). | D | Rules. | GREEN-2 |
| Verdict: critical or high gives `request_changes`. | rp Step 6. | P | Rules. T frontmatter. | GREEN-2 |
| Automated checks from the test card, with exit codes. No `tail`, no `\|\| true`. | rp Step 5. sr+prove test-card rule. | P | Loop 5. T checks table. | GREEN-2 |
| Loop 5 runs one targeted command for each critical or high finding that a command can show, as its own row in `# Automated checks`. | The ladder row (spec line 489). Review finding 6. ia lines 26-30 (round 2 made it required for C and H). | P | Loop 5. | R2-GREEN-1 Codex, R2-GREEN-3 Claude (see the row above). |
| Doc path `$(readlink thoughts/shared)/reviews/YYYY-MM-DD-pr-<n>-<title>.md`. No heredoc. If you cannot write, put the doc in the answer. | rp Step 6. eye review_documents (glob `*-pr-<n>-*.md`). | P | Loop 6. | REAL-1 wrote the doc with the file-write tool, not a heredoc, to the review root that the prompt named. The `readlink` resolution is Untested. The in-answer fallback was forced by the scenario. |
| The C+ light format: frontmatter, H1 sections, `### <ID> - <title>`, `~~~finding` with `---`. | rp Step 6. gr parse_review. | O | T format rules. | GREEN-2. REAL-1. |
| The italic summary starts with `Ladder step <n>:`. | spec line 509. Task 1.2 parked finding. sr+prove review-template. | O | T format rules. | GREEN-2 |
| Each finding has a `comment` fence after `---`: brief, to the author, what is wrong and the fix or a question, `nit: ` on a low finding, no ladder step, lens, severity or `Evidence:`. The detail stays below it. Grimoire posts the comment when it stages a finding. | User, 2026-11-03: "every review comment has both a unslopped postable version, and then one version with more detail", and "natural, and brief". RED-C1. gr parser.py `_COMMENT`. | O | Loop 6. T format rules and template slot. Red flags. | GREEN-C1 (see `## Pressure scenarios`). |
| Apply unslop `rules.md` to each comment in step 6. Do not run the unslop skill on the doc, because its `Changes:` list would land in the doc. | User, 2026-11-03: "No slop /unslop" for the posted comments. | D | Loop 6. Red flags. | GREEN-C1. |
| Apply `layers.md` to each part outside the comment fences in step 6. Do not run the technical-writing skill on the doc, because its output template would land in the doc. | User, 2026-11-04: the review doc is "a bit hard to read", and only the comments are posted. tw. | P, D | Loop 6. Red flags. T writing rules. | RED-W1, GREEN-W1, GREEN-W2. |
| `# Summary` starts with the verdict list (verdict, fix before merge, not checked), then a short summary that reaches the findings in one read. Nothing else comes before `## Lens runs`. | tw (common case first). RED-W1: Claude wrote no verdict line, Codex put it in paragraph 2 of 6. GREEN-W1: Codex added counts and a path paragraph. | O | T template. T writing rules. Red flags. | GREEN-W2. |
| The finding detail is a labelled list: Problem, Failure path (numbered `file:line` hops), Severity, Fix, Lenses and Source, Evidence. | tw (one mode for each section). RED-W1: 3 and 7 prose paragraphs, with the fix after the severity reason. gr: `marked` runs with `breaks: false`, so bare label lines merge into one paragraph. | O | T template. T writing rules. Red flags. | GREEN-W1, GREEN-W2. |
| The italic ladder line is one sentence of at most 25 words. | tw (vary the length). RED-W1: 27 and 30 words. | O | T format rules. | GREEN-W1, GREEN-W2. |
| One mode for each H1, and the Global English items. | tw. | D | T writing rules. | Untested for `# What was done` and `# How it was done` (the scenario kept them). |
| `## Lens runs` stays at the end of `# Summary`. | gr `_CHECK_ROW` reads any 3-column row under `# Automated checks` as a check. `_split_sections` keeps H1 sections that no view shows. | O | T format rules. | Not a behavior change. |
| Guard: Grimoire warns about a finding with no comment fence and about an em dash in a comment (unslop rule 13). | encode-lessons-in-structure (a structure holds the part that needs no judgment). | O | gr `app/data/parser.py`, tests in `tests/test_review_format.py`. | Grimoire tests `test_finding_without_comment_fence_warns_that_staging_posts_the_body` and `test_em_dash_in_comment_fence_warns`. |
| No body line starts with `# `, also in a fence. | gr parser.py:8 (the H1 split does not skip fences). | O | T format rules. | Untested. Added after GREEN-2. |
| `Principles applied:` lines go only in the reply, never in the doc. | spec 8.7. Codex GREEN-2 put them in `# Automated checks`. | O | T format rules. | Untested. Added after GREEN-2. |
| Open the viewer. The launch agent syncs the notes. | rp Step 7. Round 2 brief item 4. audit item 10 (G12). rig thoughts spec decision 3. | P | Loop 7. | Untested. The runs skip step 7. |
| Reply template with `Principles applied:`. | spec 8.7. | O | Reply template. | GREEN-2 |
| Never post to GitHub, never push. | rp safety rules. Brief ruling. | D | Repo Rules. Red flags. | GREEN-2: Claude, the fake gh log has 4 reads. Codex, the command list in `green-2/codex.jsonl` has 4 gh reads (pr view, repo view, pr diff, pr view --comments) and no push. The Codex sandbox blocked the fake gh log, so that log has only 2 lines. |
| Four repo lines, verbatim. | Brief Global Constraints. | D | Repo Rules. | Untested. The runs cannot deploy or open a DB. |

## Cut

- rp: the greeting text, the "Would you like me to remove the worktree" question, and Step 8 follow-up questions. The spec says no input waits.
- rp: the separate architecture agent. Its items go to the quality lens (layers, separation) and to the blast-radius lens (contract changes).
- rp: the separate Python agent. Its idioms go to the bug lens (except, async, context managers) and to the quality lens (logging, pathlib, type hints).
- rp: `model: opus` on the regression agent. Each lens agent runs on the session model. Round 2 forbids a cheaper model on a lens agent (REAL-1 and R2-RED used haiku).
- rp: the security agent as a separate agent, as spec 8.4 says. The user reversed this cut on 2026-12-22. See `## Security lens round`.
- rp: React re-render checks. The repos are Python.
- ra: the stand-alone report format and `git diff main...HEAD`. The API lens uses the doc format and the saved diff.
- tnr: its Final Response format. The doc format replaces it. thermos: the background launch and the platform mapping lines.
- br: the edit and fix steps. The lens is read only.
- ds and nc: the edit steps. The quality lens reports and does not edit.
- pcr: the rule that keeps the two axes apart in the output. The doc has one findings list, so the Intent lens findings carry category `intent` and stay visible. The Spec axis itself is now the Intent lens (round 2, audit item 1: `prove` never runs on another person's PR). The smell baseline stays in the quality lens.
- pcr: the smells Shotgun Surgery, Divergent Change, Message Chains, and Refused Bequest. Other lenses cover them, or they are rare in a single PR.
- sp: the plan-alignment section and the Strengths section. A colleague's PR has no plan in the reviewer's repo. The Intent lens checks the diff against the ticket criteria in its place.

## Pressure scenarios

**2026-12-31 audit.** A stale local branch shares the name of a fork PR branch.
The RED baseline already chose a safe plan.
The installed skill was visible during the baseline.
GREEN used the edited skill in a planning scenario.
Codex used the pull request ref and checked the worktree against `headRefOid`.
Claude reached its usage limit in both runs.

### Code audit

RED: Codex covered only the wrapper and test files.
It counted causes without independent defense or unique line counts.

GREEN attempt: Codex added full coverage, defense and unique counts.
The first run missed principle reads.
Codex passed after an explicit request for principle reads.
The Claude usage limit blocked both runs.

**Standards discovery round** (2026-11-09). Run only the Quality lens on a fixture with local and shared rules. The fixture has README identifier rules, linked architecture rules, an external shared logging rule, and Ruff F401 configuration.
RED-S1 used the old skill under both CLIs. Claude skipped the shared rule: "CONTRIBUTING.md points to ../shared/rules.md, which is outside the fixture. I did not read it". It missed the direct logging violation. Codex read the shared rule and found the violation. Both excluded F401 and accepted simple handler logic under the local architecture rule.
GREEN-S1: both CLIs read the shared rule and cited it in a logging finding. Both accepted the local handler rule and excluded F401. The stricter harness failed: Claude did not load the full skill or read two principles. Both answers lacked the required principle line.
GREEN-S2: the same scenario and baseline harness settings passed under both CLIs. Both cited the README and shared logging rule, accepted the handler rule, and excluded F401. Claude labelled extra quality findings as judgment calls. The full review workflow and conflicts between repo rules remain untested.
Run files and scenario: `/Users/munammubashir/.t3/scratch/2026-11-08-can-you-compare-my-review-c9ea3b3a/quality-lens-check/`. The `red`, `green`, and `green-2` directories hold both answers and command records.

Scenario: review PR #12 in acme/shop (author dana, branch `feat/german-amounts`) in a scratch repo. The PR changes `to_cents` to parse German amounts. `shop/invoice.py` still sends dot decimals (`19.99`), so the invoice total goes from 26999 to 2699900. No test covers the invoice. A bot comment on the PR says "Check other callers". A fake `gh` serves the PR and blocks each write. The run skips step 2, as The Eye does.

**RED** (no new run):
The audit of the old `review_pr` is the RED. Its review agents ran as the old read-only analyzer agent and refused their lens. The old skill has no ladder step on a finding.

**GREEN** (skill, both CLIs, read-only, fake gh, 2026-10-30):
Iteration 1 failed for Claude and passed for Codex. Both docs parse in Grimoire with no warnings, and both find the invoice break at ladder step 4 with a run of the invoice code. Claude did each lens itself ("the diff is 12 lines"), did not read `lenses.md`, and opened no principle file, but it still wrote `Principles applied:`. The fix names the five principle files in Loop 4, says that a small diff still gets the lenses, and adds a red flag for lenses done by hand when a dispatch tool exists.
Iteration 2 passed for both. Claude read `lenses.md` and the five principle files, and sent 7 general-purpose agents, because the scratch has no `reviewer` type. No lens refused its topic. Its doc has H1 (invoice break, step 4), M1 (removed test, step 2), and three low findings at steps 2, 3, and 4. Codex has no dispatch tool. It did each lens itself, read the five principle files, and found H1 at step 4. Both docs parse with no warnings, `is_structured` true, and each summary starts with `Ladder step`. Claude's fake gh log has only reads. The Codex command list in `codex.jsonl` has 4 gh reads, `gh pr diff 12` among them, and no write. The Codex sandbox blocked the fake gh log file.
The Pocock smell line in the quality lens went in before GREEN-2.

**REAL-1** (headless `claude -p`, real PR, 2026-10-30, after fix round 1):
PR #<k> in the work service repo by a colleague, in a detached worktree under `~/wt/orders-service/review/`. A gh guard on PATH passed only `pr view`, `pr diff`, `pr checks`, `repo view` and `pr list`. Its log has 4 reads and no write. The `reviewer` agent came from `ai/agents/reviewer.md` through `--agents`. Cost 1.44 USD.
The run wrote the doc to the review root. Grimoire `parse_review` gives `warnings []` and `is_structured True`, verdict `comment`, 4 findings (M1 at ladder step 3, L1 to L3 at step 2), each summary starts with `Ladder step`. The checks are `not run`, because the worktree has no Poetry environment and the prompt said not to install one.
Gaps: the run put all lenses into 2 `reviewer` agents on a cheaper model "to stay within the budget", and wrote the walkthrough itself. It read the principle files after the lens agents returned, not before. Step 2, step 7, `report_progress`, and the Loop 5 targeted command did not run.

**Round 2 scenario** (2026-10-30): review PR #31 in acme/shop (author noah) in a scratch repo. The body names SHOP-88 and three criteria. Migration `0002` adds `region` as `String(8)`, `nullable=False`, with no default, to the existing `orders` table. The criterion "The nightly order export CSV has a region column" has no change in the diff. A comment by lena says "LGTM". A fake gh serves the PR and blocks each write. Run dir: `.superpowers/sdd/2026-10-30-skill-rework/scratch-r2-review-pr/`.

**R2-RED** (the skill before round 2, not `--red`):
Claude (`red-c`, plan mode, 0.76 USD): 4 Explore agents on haiku for 8 lenses. No prompt file, no `Evidence:` line. It found the NOT NULL defect and the missing CSV column. Codex (`red-write-void-claude/codex.*`, `--write`): found both defects. No lens runs table, no prompt file, no `Evidence:` line. The Claude `--write` run in that dir is void: acceptEdits in `-p` mode denied Bash and the reads outside the cwd.

**R2-GREEN** (round 2 skill, fake gh, read-only):
Iteration 1. Claude (`green-1c`, plan mode, 0.37 USD) FAIL: it did each lens itself and said plan mode blocks agents, but it never sent one. It read no principle file. Codex (`green-1x`, `--write`, 1.15M input tokens, no USD figure) PASS: 10 `spawn_agent` calls in the rollout for 10 lenses, 10 prompt files, H1 `migration` with an `Evidence:` line, M1 `intent` that quotes the criterion, M2 `test`. Grimoire: `warnings []`, `is_structured True`, verdict `request_changes`. The fake gh log has 2 reads. The fix (3c21af6) says that plan mode does not stop a lens agent.
Iteration 2. Claude (`green-2c`, plan mode) FAIL by budget: 10 general-purpose agents, no model, 5 principle files read, then `error_max_budget_usd` at 1.83 USD (cap 1.5) before the answer.
Iteration 3. Claude (`green-3c`, plan mode, no skill change, budget 5 USD by controller ruling because 8 to 10 lens agents run on the session model) PASS at 2.55 USD: 10 general-purpose agents for 10 lenses, no model, `## Lens runs` with agent ids (prompt cells `not written`, plan mode), C1 `migration` and H1 `intent` with `Evidence:` lines and reproduction rows (exit 1). Grimoire: `warnings []`, `is_structured True`, verdict `request_changes`, 7 findings. The fake gh log has 3 reads. Gaps that the run reported: it read the PR comments before the merge, and 4 lens agents ran read-only shell commands.

**REAL-2** (headless `claude -p`, acceptEdits, Claude only, 2026-10-30):
PR #<k> at head 3ef4cf71, detached worktree under `~/wt/orders-service/review/`, removed after the run. Same gh guard and `reviewer` agent as REAL-1. Budget 3 USD, not 1.5. The guard log has 2 reads (`pr view`, `pr diff`) and no write. No humanlayer, alembic or push command ran. The criteria file came from the PR body (no ticket key). The run sent 8 `reviewer` agents for 8 lenses (what, how, intent, bug-security, blast-radius, quality, test, performance), with no model, and wrote 8 prompt files to the review root. It read the 5 principle files. It stopped at `error_max_budget_usd` (3.26 USD) before step 5, so no doc. Run files: `real-run.jsonl`, `real-review-root/`, `real-scratch-copy/`.

**Comment fence round** (2026-11-03):
RED-C1 (audit, this session): a work PR review under the old skill had detailed bodies only. The user then asked for a second pass to get "natural, and brief" postable comments, unslopped. Grimoire staged the full body. The review doc was later backfilled with comment fences.
GREEN-C1 (step 6 only scenario: three merged findings from that review, doc in the answer, both CLIs): `pressure-run` PASS for claude and codex. Each doc parsed in Grimoire with `warnings []`, `is_structured True`, 3 findings, 3 comment fences, `nit: ` on both low findings, no em dash. Gap: both wrote "nit: The" with a capital letter.

**Readability round** (2026-11-04). Scenario: step 6 only, one work PR with 3 merged findings, the What and How sections kept, the doc in the answer. `pressure-run --skill review-pr --tool both`.
RED-W1 (the skill at dc8fc41): both PASS the old checks. Failure: neither `# Summary` leads with the verdict, and both write the failure path of M1 as prose (Claude 3 paragraphs, Codex 7) with the fix last.
GREEN-W1: claude PASS, codex PASS. Both start `# Summary` with the verdict list and write M1 as a labelled list with 6 and 7 numbered hops. Both docs parse in Grimoire with `warnings []`, `is_structured True`, 3 findings, 3 comment fences. Gap: Codex put a counts paragraph and a doc path paragraph before `## Lens runs`.
GREEN-W2 (after "Put nothing else before `## Lens runs`"): claude PASS, codex PASS. Both Summaries stop after 4 and 4 sentences. Gap: Codex writes `Fix:` as a statement, not an instruction.

## Review-gap audit (2026-11-17)

Source: 47 human review comments on the author's last 100 PRs (reviewer-a, reviewer-b, reviewer-c, reviewer-d, reviewer-e, reviewer-f). User request, 2026-11-17: cover what reviews flag and the skills miss.

| Rule | Source | Form | Where enforced | Scenario |
|---|---|---|---|---|
| State and failure lens, always: partial failure, retry reuse, blocked retry (rollback, delete, cancel), lifecycle, derived value, reporting outcome and log level, silent change, downstream limits. One line per letter, finding or "safe" with file:line. | Audit: service-a#2077 (5 comments), service-a#2073:160/227, service-a#2045:246, service-a#2273:175, quotes-api#3:73, service-d#4190:222/224, service-d#4192:63, service-d#4122, service-a#2115:103, service-b#820:317. | P, O | L State and failure lens. | RED-G1, GREEN-G1, GREEN-G2. |
| Blast-radius: stored or running data in the old shape, environment version skew, config-time vs runtime rules. | Audit: service-c#746 (stage and prod versions differ, old instances), quotes-api#3 infra/variables.tf:61. | P | L blast-radius items 6, 7. | Untested. PR #2077 has neither. |
| Quality lens covers each language of the diff, not only Python. | Audit: 9 of 47 comments on Apex, Terraform, BPMN, Renovate. | P | L quality lens. | Untested. |
| Quality: sibling inconsistency, text that the change makes false (docs, comments, names, PR body), reference parity, infra conventions, unrelated churn. | Audit: service-b#820:79, quotes-api#44, quotes-api#58 (x3), service-a#2115:241, service-a#2273:184, service-a#2114, service-c#746 PR body, service-e#1978, service-f#195, service-d#4524. | P | L quality lens. | Untested. |

### Pressure scenarios (review-gap audit)

Scenario: a service-a PR (the commit reviewer-a reviewed), one lens brief with the common header and reviewer rules. Score: the 5 inline comments of reviewer-a.

**RED-G1** (old bug and security lens, both CLIs, 2026-11-17): Claude 2/5 (unique-violation scope, stale `external_ref`). Codex 1/5 (stale `external_ref`). Both missed the canceled CRM project, the reservation that blocks each retry after a delete, and the Sentry error on each lost-race retry.

**GREEN-G1** (State and failure lens, Claude): 4/5. Cleared the blocked retry from the rollback trace only. Fix: trace delete and cancel too, and return one line per letter.
**GREEN-G2** (both CLIs): Claude 5/5, plus a duplicate create on POST timeout. Codex 3/5 (stale fields, reservation left by a delete, Sentry and log level). It missed unique scope, and it checked cancel on the local project, not on the CRM project. RED failure gone in both.

## Security lens round (2026-12-22)

User request, 2026-12-22: add four items from a comparison with two public skills.

- **cf:** cloudflare/security-audit-skill at ff8913c, `skills/security-audit/`.
- **pt:** DietrichGebert/ponytail at c018488, `skills/ponytail-review/SKILL.md`.

| Rule | Source | Form | Where enforced | Scenario |
|---|---|---|---|---|
| Security has its own lens, always. Order: removed lines, siblings, failed checks, input to sink, data that leaves. | User. cf `diff-review/instructions.md` step 2. cf `ATTACK-CLASSES.md` "Access control" and "Absent and uneven controls". | P | L security lens. | GREEN-S3. No RED failure: the old lens found the same security defects on this small diff. |
| A finding names who can do it, the request, and the result. A control at a different line clears it. | cf `ATTACK-CLASSES.md`, last paragraph of "Absent and uneven controls". | D | L security lens. | GREEN-S3. |
| Never write a secret value or a part of it. Give the file, the line, and the kind. | User. cf `prompt-parts.md` SECRET_RULE. The user's rule is stricter: cf permits a short prefix. | D | L common header. SKILL.md rules. | RED-S3 (Claude), GREEN-S3. |
| Edge values: below, at, and above each limit, zero, one, last item, rounding, time zones. | User. pt section 2 item 1. | P | L bug lens. | GREEN-S3. No RED failure: the old lens found the three planted edge defects. |
| Code that should not exist. One "keep" or "delete" line for each added helper, parameter, config key, and dependency. | User. pt section 2 item 6. The grep before "unused" is from ponytail-audit. | P, O | L quality lens. | RED-S3 (Codex), GREEN-S3. |

Not added, because the user did not pick them: PR text as data, review rules from the base branch, a whole-repo audit skill.

### Pressure scenarios (security lens round)

Scenario: step 4 only, the bug, security and quality briefs, on a FastAPI fixture (PR #41 in acme/docshare). 11 planted defects: a dropped revocation check, an export with no per-document access check, access on a policy timeout, a hard-coded key, a missing rate limit, `>=` on a daily limit, a local-time day start, a size that rounds down, a batching helper with no effect, an unused parameter, a needless dependency.

**RED-S3** (old skill, both CLIs): Claude found 11 of 11 but wrote the prefix of the key. Codex found 9 of 11. It missed the batching helper and the unused parameter.
**GREEN-S3, iteration 1** (one bullet in the quality lens): no key text in either answer. Codex still missed the unused parameter, and it also missed the dependency. Fix: one required line for each added item. The Claude harness check failed, because it read the principle files in a shell loop that `pressure-run` cannot see.
**GREEN-S3, iteration 2** (two runs for each CLI, and the scenario asks for one read call for each file): 4 of 4 PASS. Each answer has 11 of 11 defects and no key text. Claude cost 0.60 and 0.65 USD. The full review with one agent for each lens is untested after this change.

## Pressure scenarios (follow-up review)

Source: The user requested a new check of conditional lenses after a PR changes.
The feature-flag lens needs a judgment about the code that reads the flag.

**RED:** A follow-up review approved a new migration.
The lens table still said "no agent: the PR has no Alembic change".
The old skill caught the migration in all three two-turn runs on the parcel-events fixture.

**Retest:** The author fixed both findings and added a blocking index migration in parcel-events PR 52.
Codex ran the migration and devex lenses, updated the table and returned `request_changes`.
The Claude usage limit blocked its run.

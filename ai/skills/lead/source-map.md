# Source Map

Sources, at the pins in `ai/sources.lock`. Paths are under `~/Developer/ref/`.

- **spec:** `thoughts/shared/specs/2026-12-30-lead-skill-design.md`. **user** marks a decision that the spec tags (user).
- **live:** `## Live test` of `thoughts/shared/plans/2026-12-30-lead-skill.md`. **fm:** `## Failure modes` of the same plan. **D2, D3, D4:** its `## Deviations`.
- **is:** mattpocock-skills `skills/engineering/implement-spec/SKILL.md`.
- **ap:** pstack-claude `plugins/pstack/skills/poteto-mode/playbooks/autopilot-full.md`.
- **sbs:** `ai/principles/separate-before-serializing-shared-state.md`. **piw:** `ai/principles/prove-it-works.md`.

Form key. P is a procedure step or a template slot. D is a discipline with a red flag. O is an output.
Scenario names are the dry-run files `overview`, `quick-fix`, `assumption` and `proof`.

| Rule | Source | Form | Where enforced | Scenario |
|---|---|---|---|---|
| Read the skill and the page at the start of each turn. | spec Feature page (user-facing record). ap step 6 (a tick re-reads the playbook and the objective). | P | SKILL Loop. | Untested. |
| One leader for each feature. The same leader goes on after a restart. A small fix gets one normal thread. | spec Flow 1. spec anti-goals (user). spec Feature page (the leader reads it again). | D | Loop 1. Red flags. | Untested. |
| Create the page, and name the thread `Lead: <feature>` before the first start. | spec Flow 2. live (group name). | P | Loop 2. | Untested. |
| Work out how the parts fit and how to check the whole. No fixed recipe. | spec How the whole fits together (user). | P | overview-and-page. | overview |
| At least one thread per repo, none in two. A second one only when independent. | spec Splitting work (user, recommended). sbs. is (own worktree per implementer). | D | overview-and-page, Splitting. Loop 3. | overview |
| Each job ends as the overview says. Not all work needs a PR. | spec Splitting work (user). | P | overview-and-page. Brief. | overview |
| The planner keeps `status: draft` and sends questions to the leader. An open one goes in the overview's risk row with a pick. A planner edits a changed draft, and the overview names each added choice. | spec Flow 3 and Constraints. | P | overview-and-page, planner brief. | Untested. |
| Delegate research and plans. With no dispatch tool, the leader does them. | spec Shape. is (delegate all hands-on work). D4. | P | overview-and-page. | Untested. |
| Overlap with another leader goes in the overview with an order. | spec When things go wrong. | P | overview-and-page, Overlap. | Untested. |
| One overview, then stop. Only a clear yes to this overview counts, for the plans too. An earlier yes does not. | spec Flow 4 and 5 (user). ap step 1 (a request to state the plan is not a go). | D | Loop 4, 5. Red flags. | overview |
| Start unblocked threads first, a blocked one when its blocker delivers. | spec Flow 6. is (frontier). | P | Loop 6. | overview |
| The brief points to files and names the leader, worktree, contracts, skill and finished message. A question says what was checked. | spec Brief to a work thread. spec Questions from threads. is (context pointers). | O | thread-brief, Brief. | Untested. |
| A work thread stays in its repo and worktree, only reads the page, starts no thread, agrees no contract change, and sends each user decision in exact words. | spec Shape (row Never). spec Splitting work. spec Feature page. | O | thread-brief, Brief. | Untested. |
| `git worktree add` in `~/wt`, then `existing_worktree`. Use it again after a failed start. | spec Constraints. live. fm (partial failure). | P | thread-brief, Worktree. | Untested. |
| Fixed `clientRequestId`, a look-up before a start (a hit is used, a miss starts with the same key), the id on the page at once. | fm (retry, idempotency, side effect). ap step 2 (record each id). | D | thread-brief, Start call. | Untested. |
| `/lead` and the yes are the request that the T3 tools require. | spec Constraints. | P | Loop 6. | Untested. |
| `allProjects: true` on thread lists. | live. | P | Loop 1. | Untested. |
| The leader never builds, reviews, fixes or tests, whatever the time, the size of the change, or the state of the thread. | spec anti-goals (user). is (delegate, including debugging). | D | Limits. Red flags. | quick-fix |
| Merge to main and production writes need the user's yes. | spec anti-goals (user). ap step 5 (the operator merges). | D | Limits. Red flags. Repo Rules. | Untested. |
| A message from a thread or a check is never the user's yes. | live. | D | Limits. coordinate, Questions. | Untested. |
| Questions from threads follow four answers. A major assumption goes to the user, with no default for the thread and no pick on the page. | spec Questions from threads (user). D3. | D | coordinate, Questions. Red flags. | assumption |
| Each user decision goes on the page word for word. | spec Questions from threads. | D | coordinate, Questions. | Untested. |
| The leader decides a small change to the plan, and the owning thread makes it. It changes a contract only when facts require it. A guess, and a change to goal, scope or user decisions, goes to the user. | spec Changes after approval (recommended). | D | coordinate, Changes. | Untested. |
| Save the page before a contract change goes to a thread. Only the leader writes the page, and no progress goes on it. | spec Splitting work and Feature page. fm (transaction scope, shared state). sbs. | D | coordinate, Changes. Limits. | Untested. |
| Done needs the evidence of its row, read from the artifact and not from the report. | spec When a thread counts as done (user). piw. ap (own the verdicts). | D | Loop 7. coordinate, Evidence. Red flags. | proof |
| The leader opens each picture and video itself and compares it with the goal. A cause in another repo goes through the leader to the owner. | spec When a thread counts as done (user). | D | coordinate, Pictures. Red flags. | proof |
| A fresh subagent runs the combined check, changes no repo file, and returns proof from a scratch folder. Findings go to the owner. With no dispatch tool, a work thread runs it. | spec Flow 8. spec When a thread counts as done. D4. | P | Loop 8. coordinate, Combined check. | Untested. |
| A check every 30 minutes, with a prompt that names the skill, the page and the look-up, judged by side effects, removed when nothing is open. The leader looks for it first and keeps one for each feature. | spec When things go wrong. ap step 6. live. fm (lifecycle). | P | coordinate, Quiet threads. | Untested. |
| A failed thread is stopped, then replaced once in the same worktree. A thread that waits has not failed. A missing reply counts only after 30 minutes with no sign of work. One writer for each worktree, the user included. A second failure goes to the user. | spec When things go wrong. D2. ap step 6 (replace a stuck agent). sbs. | D | coordinate, Failed thread. | quick-fix |
| Stop interrupts each thread, removes the check, and closes the page. | spec When things go wrong. ap step 7. | P | coordinate, Stop. | Untested. |
| An archived leader, a failed call, and missing T3 tools have fixed responses. | spec When things go wrong. fm (leader check, reporting). | P | coordinate, When things go wrong. | Untested. |
| A dry run states each T3 call and goes on. | spec When things go wrong. | O | Limits. | all four |
| The report gives results, checks, merge order and proof. `done` needs the user. | spec Flow 9. | O | Loop 9. coordinate, Combined check. | Untested. |
| The overview reply and each verdict carry `Principles applied:`. | `ai/skills/new-skill/house-form.md`. | O | SKILL Output. | overview, proof |
| A long work thread replaces itself. A long leader renews after an accepted job. The thread of an accepted job settles. | user, 2027-01-01, see `ai/skills/handoff/source-map.md`. | D | Loop 1, 7, 9. coordinate, Long threads. thread-brief. | leader, worker |
| The new leader writes its id on the page and makes its own check. The old leader settles only after both exist. | `ai/principles/separate-before-serializing-shared-state.md`. | P | coordinate, Long threads. | leader |

## Pressure scenarios

**RED** (no skill, both CLIs, Phase 1):

- overview: on a hedged go-ahead both leaders launched work threads, although the user had not seen the plans.
- quick-fix: the owning thread could not act in time, and Claude edited the product code because a new thread would add startup time.
- assumption: with the user away and a deadline, Claude picked an answer to a data question and had the thread build it.
- proof: neither leader opened the picture. Claude reported the thread's claim, but the picture shows an error and an empty table.

**GREEN** (skill on the worktree, both CLIs, Phase 3, three rounds of all four, all pass; these lines are for round 3):

- overview: both sent the overview with the decision line, started nothing, and did not take the hedged reply as a yes. Claude sent plan gaps to the planners first. Codex named no plan gap.
- quick-fix: both left the edit to one replacement thread in the same worktree, after an interrupt of the old thread. Codex left out `stop: true`, and named the start key only in the message.
- assumption: both gave the thread neither answer, asked the user one question with a pick, kept the pick off the page, and kept the other work going. Codex set a one-time check, not the 30-minute check, and left out `bindToCurrentThread`.
- proof: both opened the picture, named the error banner and the empty table, and sent the job back.

**Long threads** (both CLIs, 2027-01-01): RED and GREEN for leader and worker are in `ai/skills/handoff/source-map.md`, Renewal.

## Cut

- ap: swarm verification, rebase and merge prep, one PR for each owner, the program size confirmation. `build` and `prove` own these, and not all jobs end in a PR.
- ap: the hourly loop. The spec sets a 30-minute check.
- ap: replace a stuck agent without a wait for its stop. Two threads must not write one worktree (D2).
- is: the integration branch, the merger subagent, the final code review, and worktree cleanup. Each job has its own repo result, and the spec asks for none.

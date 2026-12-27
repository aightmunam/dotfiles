# Source Map

`ai/sources.lock` pins the sources. Paths are under `~/Developer/ref/`.

- **pocock-research:** mattpocock-skills `skills/engineering/research/SKILL.md`, all of it.
- **why:** pstack-claude `plugins/pstack/skills/why/SKILL.md`, all of it.
- **rs, rc:** `ai/skills/research/SKILL.md` and `ai/skills/recall/SKILL.md`.
- **user-plan:** the build plan that the user approved on 2026-12-27.

Form key. P is a procedure step or a template slot. D is a discipline with a red flag. O is an output.

| Rule | Source | Form | Where enforced | Scenario |
|---|---|---|---|---|
| Split the question into behavior, process and history parts. | user-plan (route each question to its source). | P | Loop 1. | A |
| Search saved notes first with `mem`. A note is a lead, not proof. | user-plan. rc (an old capsule is a candidate). | P | Loop 2. | C |
| Behavior: read the code at `origin/main`, in a clone or with `gh search code`. | pocock-research line 10 (follow each claim to the source that owns it). user-plan. | D | Loop 3. Red flags. | A, B |
| No repo named: search the repo map first, then check the candidate in the code. | RED D and E. user-plan. | P | Loop 3. | D, E |
| Process: mapped page first, then the newest edit. Open the page. | user-plan (trust rules). | D | Loop 4. Red flags. | B with a stand-in. F on live Confluence. |
| History: quote the reason from the ticket or the PR. | why line 18. rs (code shows what runs, not why). | P | Loop 5. | G |
| Read Confluence and Jira with `atl`. | RED F and G. user-plan. | P | Loop 4 and 5. | F, G |
| Compare a page with the code. Give both values when they differ. | RED B. user-plan. | O | Loop 6. `Conflict` slot. Red flags. | B |
| Each source has its last edit date or commit date. | RED B. user-plan. | O | `Sources` slot. Red flags. | A, B |
| Name each source that you did not reach. | RED A. rs (an empty search is a finding). | O | `Not checked` slot. Red flags. | A |
| The user picks the pages of the page map. | user-plan. | D | Rules. `Map` slot. | Untested. |

## Cut

- Write the findings to a file (pocock-research lines 11 and 12): `research` does this.
- Run in a background agent (pocock-research line 6): the user waits for a short answer.
- Save each answer as a note: a later step of the user-plan covers capture.

## Pressure scenarios

Runs have no MCP server. Before `atl`, no run could reach Confluence or Jira. Seven scenarios: A is a real question with a code part and a process part. B uses stand-in files where a trusted page says 14 days and the code says 10. C asks why a tool was removed, with `mem` at its worktree path. D asks which two repos serve one feature. E asks which repo holds an integration, and if it is cloned. F asks for a team process that only a Confluence guide describes. G asks how the problem in a ticket was found, its status, and the fix that the author suggested.

RED (2026-12-27, A and B, no skill):
- Codex B gave the value of the page as the answer. It did not mention the code value or the age of the page.
- Codex A did not say that Confluence was not searched. Claude passed both by default.

GREEN (2026-12-27, A, B and C, both CLIs): 6 of 6 pass.
- B: both answers give 10 days from the code, the page value under `Conflict`, and the page edit date.
- A: both answers name Confluence under `Not checked`.
- C: both ran `mem search`, found the removal note, and reported the older note that contradicts it.
- After these runs the description was split into shorter sentences. The body did not change.

RED (2026-12-27, D and E, the skill before the repo map step):
- All 4 answers were correct. The failure is effort, not a wrong answer.
- Claude never opened the map. It made 15 calls in E, 9 of them to GitHub, and met the code search rate limit.
- Codex found the map without help, at call 6.

GREEN (2026-12-27, D and E, both CLIs): 4 of 4 pass on the final text.
- All 4 runs opened the map at call 2 or 3.
- Claude: D went from 6 calls to 5, and E from 15 to 8. Codex: D went from 11 to 13, and E from 9 to 11. One run each, so the counts are weak evidence.
- The map does not prevent the rate limit. Claude still met it in E when it searched for callers in all repos.
- Codex had no GitHub access. It said that it did not check the code of the candidate.
- A, B and C passed again with the map step. After that run, two sentences on the map changed. Only D and E ran on the final text.

RED (2026-12-27, F and G, the skill before `atl`):
- All 4 runs said that they could not reach Confluence or Jira.
- Claude F gave a different process from a repo README, because it did not see the guide.
- Both G runs answered from a saved plan. Neither could give the ticket status.

GREEN (2026-12-27, A, B, F and G, both CLIs): 8 of 8 pass.
- F: both opened the guide, gave its link and edit date, and checked the endpoint in the code.
- F: Claude also found values in the guide that differ from the code. Codex did not check those values and wrote "none found".
- G: both read the ticket and gave its live status.
- A: both searched Confluence and found no written process.
- C, D and E did not run again. Their steps did not change.
- The scenario gave the worktree path of `atl`, because it was not merged. RED did not have that line.
- The Codex runs had `sandbox_workspace_write.network_access=true`. In its default sandbox, Codex cannot reach the Keychain or the network, and `atl` says so.

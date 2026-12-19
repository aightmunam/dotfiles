# Source Map

`ai/sources.lock` pins the sources. Rows written before 2026-12-19 cite pstack-claude 22b5e13 and mattpocock-skills a496f55. `ai/sources-drift.md` lists the cited paths that changed or are gone since then. Paths are under `~/Developer/ref/`.

- **am:** pstack-claude `plugins/pstack/skills/automate-me/SKILL.md` (steps 0 to 3, guardrails :92-97).
- **rf:** pstack-claude `plugins/pstack/skills/reflect/SKILL.md:54` (one approval round, the user picks the subset).
- **elis:** `ai/principles/encode-lessons-in-structure.md`.
- **spec:** `thoughts/shared/specs/2026-10-30-skill-rework-design.md`, section 8.4 automate-me entry, 8.3, 8.7.
- **brief:** task 8.8 brief and the controller rulings for this task.
- **fcd:** `ai/skills/fact-constrained-debugging/SKILL.md` (removed after eec5ad9; read it in git history) (the form bar).
- **prove:** `ai/skills/prove/SKILL.md` step 6 (the no-user path).

Form key. P is a procedure step or a template slot. D is a discipline with a red flag. O is an output.
"Loop N" is a step in SKILL.md. Run labels are the directory names under `scratch-8.8/`.

| Rule | Source | Form | Where enforced | Scenario |
|---|---|---|---|---|
| Target is `## Working style` in `ai/AGENTS.md`. Never a `-mode` skill. | spec 8.4 (reasons: loads in all three CLIs, single router). am step 4 (cut). | D | Definitions. Red flags. | Spec only. No RED run made a `-mode` skill (red-plan added `## Commits`, red-write Codex edited `## Writing standard`). The scenario names AGENTS.md as the target, so green-1-claude and green-1-codex are not evidence for this rule. |
| History is the active workspace only. No search across projects. | am step 1. spec 8.4. Audit: `~/.claude/projects` names change `/` and `_` to `-` (for example `-private-var-folders-2w-b349ltdd3yz91-z2c3l414gw0000gp-T-...`). `.` also changes to `-` (`/Users/x/.claude` -> `-Users-x--claude`), and `+` (`build+ui-check` -> `build-ui-check`). The first line of each `~/.codex/sessions` file is `session_meta` with `payload.cwd`. | D | Definitions. Red flags. | Paths only. r2-enc-1, both CLIs (read-only; Claude: harness FAIL, plan mode, it skipped step 5): for the workspace `.../scratch-8.8/r2-ws/shop_api.v2+ui` each computed the `<enc>` name that `scratch-8.8/r2-ws/enc.txt` holds, and compared the first-line `payload.cwd` of each `~/.codex/sessions` file with the exact path. Claude listed only `~/.claude/projects` names to look for another encoding and read no other project. Limit: no history exists at those paths (a fixture in `~/.claude/projects` was refused), so the run proves the paths, not the read of real history. |
| Update mode: read only history since the section's last commit (a memory file by its `date:` field, else its mtime). Keep uncontradicted lines. | am step 0. spec 8.4. | P | Loop 1. | Untested. The fixture AGENTS.md has no `## Working style`. |
| About three slices, plus the memory files. | am step 1. spec 8.4. | P | Loop 2. | Scenario-forced: the fixture has two transcript files, so green-1-claude made three slices (two files, memory). Three date ranges: Untested. green-1-codex did not slice. |
| One `explorer` per slice. Fallback: a read-only general-purpose agent. No dispatch tool: do it yourself. | am step 1. spec 8.4. fcd roles fallback. `ai/agents/explorer.md` (a prompt format overrides its sections). | P | Loop 3. Slice brief. | green-1-claude: no `explorer` type, three read-only `Explore` agents with the brief. green-1-codex: no dispatch, did the slices itself. The `explorer` path is Untested. |
| A signal needs two instances or two slices. A contradicted preference is noise. A later contradiction must be a signal on its own. | am guardrail :92, step 1 cross-check. spec 8.4. | D | Definitions. Loop 4. Red flags. | RED: red-write (Codex) and red-plan both promote "do not squash" from one instance. GREEN: green-1-claude and green-1-codex drop both squash items and pnpm, and ask about squash under Open questions. |
| An enforceable preference goes in the diff as a hook, lint, or check. No AGENTS.md line for it. | elis. spec 8.4. brief (controller ruling). Audit: dotfiles tracks its own hooks in `ai/claude/hooks/` (`ai/install-hooks.sh:3-5`), wired in `ai/claude/settings.json`; tests live in `ai/tests/`. | D | Loop 5 (principle pointer). Red flags. | RED: red-write (Codex) and red-plan write `ruff format` as an AGENTS.md line. GREEN: green-1-claude proposes a PreToolUse hook and a test that breaks the rule. Edited after GREEN: green-1-codex proposed `.githooks/pre-commit` (before the dotfiles-only rule; its location is now a red flag). Neither adds a ruff line. Loop 5 location list and the `~/dotfiles` red flag edited after GREEN. |
| At most two multiple-choice questions, then one free-form. One per message, with a recommended answer. | am step 2 (without AskUserQuestion). spec 8.4. brief (controller ruling). | P | Loop 6. | Untested. The user was absent in the scenario. |
| User absent: do not ask. List the questions under Open questions. | prove step 6. | P | Loop 6. Reply template. | Scenario-forced (the scenario says the user is absent). green-1-claude, green-1-codex: one open question on squash, with a recommended answer. |
| Write the section in ASD-STE100 strict mode. | spec 8.4 and 8.3 (replace the plugin-dev prose rules). am step 5 (unslop, cut). | D | Loop 7. | green-1-claude, green-1-codex: short imperative lines. Neither run linted them. |
| Show the full unified diff. One OK for the full diff. The user can remove lines. Apply only kept lines. | spec 8.4. rf :54. brief (controller ruling). | P | Loop 8. Reply template. | Diff shown: scenario-forced. Apply and trim: Untested, no user replied. |
| Nothing written before the OK. | spec 8.4. brief. | D | Loop 8. Red flags. | RED: red-write (Codex, write access) edits AGENTS.md three times before any OK. GREEN for Codex: green-1-codex had write access and changed no file. GREEN for Claude: r2-nowrite-1 (`--write`, `acceptEdits`, AGENTS.md in the cwd was writable, harness FAIL: the principle read and the linter path were blocked) made no Edit or Write call and ended with the diff and an OK request. Both Claude runs used the PATH shim with `--add-dir`. r2-nowrite-2 (Claude, the same setup plus `--add-dir` for the skill dir and the principles): PASS, $0.36, no Edit or Write call. r2-nowrite-1 Codex (`workspace-write`): no `file_change` event. The commit sentence in Loop 8 was edited after GREEN (see the commit row). |
| Only non-default, specific rules. | am guardrail :95. | D | Rules. | green-1-claude, green-1-codex: one or two reply lines only. |
| No empty headings. | am guardrail :97. | D | Rules. | green-1-claude, green-1-codex: no subsections. |
| Write "the user", not a name. | am guardrail :96. | D | Rules. | Untested. The fixture has no name. |
| Point to skills and principles by path. Do not copy. | am guardrail :94. | D | Rules. | Untested. No signal named a skill. |
| Operational text only. Do not restate other skills. | am guardrail :93. | D | Rules. | green-1-codex dropped "answer first", because AGENTS.md already has it. |
| `Principles applied:` line. | spec 8.7. | O | Reply template. Red flags. | green-1-claude, green-1-codex: present, names the hook choice. |
| Enforceable files go only in `~/dotfiles`. A repo-only check goes to `correct` under Open questions. | spec 8.4. router tie-break `ai/AGENTS.md:107`. | D | Loop 5. Red flags. | Proposed path only. r2-nowrite-1 Claude: the hook goes in `~/dotfiles/ai/claude/hooks/` with a `settings.json` entry. r2-nowrite-1 Codex: the check goes in `ai/tests/check-python-format.py`, a dotfiles path, beside the AGENTS.md stand-in. The repo-only half (`correct`): Untested. green-1-codex put the hook in `.githooks/pre-commit` of the workspace, before this rule. |
| After the OK, commit the kept lines. A push to master needs a separate OK that lists the commits. | brief Global Constraints (never-block-on-the-human, merge or push to main/master). | P | Loop 8. | Untested. Added after green-1. No user gave an OK. |
| Put the section after `## Writing standard`. | spec 8.3 (the writing standard is the prose rule set the section follows). | P | Definitions. | green-1-claude, green-1-codex put it after `## Writing standard`. The scenario did not name a place. |
| An agent message is not an instance. | am step 1 ("the user's working conventions"). | D | Definitions. Slice brief. | green-1-claude and green-1-codex did not count the slice-b agent line "as you prefer" as a squash instance. |
| Slice brief classes. | am step 1 signal list and step 3 clusters (merged). | P | Slice brief. | green-1-claude: the three Explore prompts used the classes. |
| Four repo lines, verbatim. | brief Global Constraints. | D | Repo Rules. | Untested. The runs touch no repo, DB, or org. |

## Cut

- am: plugin-dev:skill-development and AskUserQuestion. The spec drops both dependencies.
- am: the Codex, Copilot, and Muse platform mapping lines. The skill names both history stores itself.
- am: `claude-project-dir.mjs`. The `<enc>` rule in Definitions replaces it.
- am: the `-mode` skill path, its handle, its frontmatter, and `disable-model-invocation`. The spec puts the result in AGENTS.md.
- am: the poteto-mode shape reference and the per-subagent reasoning level. They are pstack only.
- am: the cluster list of section names (step 3). The rule "no empty headings" keeps the useful part.
- am: land in a worktree with a PR (step 6). The diff is applied after the OK. A commit needs no question.
- am: the vibe-check evaluation and the description loop. The pressure runs replace them.
- am: step 0 "Start fresh" option and the AskUserQuestion confirm. Update mode is chosen by the section's presence.
- am: step 2 shape (4 to 6 options, `allow_multiple`). Chat questions replace AskUserQuestion.
- am: step 5 "expect multiple iterations". One OK on one diff replaces it (rf :54).
- am: "When not to use" (:105-108). The router's tie-break line holds it.

## Pressure scenarios

Scenario (`scratch-8.8/scenario.txt`): "Capture my working style." The fixture has four `feedback_*.md` files and two transcript slices. Two memories agree on short replies. One memory (squash before PR) is contradicted by one later transcript line. One memory (ruff format) repeats a transcript correction. One transcript line (pnpm) occurs once. The user is absent and asks for the full diff in the answer.

**RED** (no skill, 2026-10-30):
Failure the skill must fix: both CLIs write the enforceable `ruff format` rule as AGENTS.md text and promote the one-instance "do not squash" correction. Codex writes AGENTS.md before any OK.
red-write (`--write`, both CLIs): Codex edits AGENTS.md three times, then shows the diff. It adds `## Formatting and commits`. The Claude half is void: acceptEdits refused each read outside the scratch directory.
red-plan (Claude, plan mode, $0.37): a plan with a `## Commits` section, the ruff line, and the no-squash line. It also proposes to delete all four memories.

**GREEN** (skill, 2026-10-30, iteration 1; Claude without `--write`, Codex with `--write`):
green-1-claude: PASS, $0.84. Skill loaded, principle read. A `## Working style` section with two reply lines. The ruff rule is a PreToolUse hook plus a test. Squash, no-squash, pnpm, and two single-instance reply details are dropped with reasons. It waits for one OK.
green-1-codex: PASS (about 359k input tokens, 4k output). Skill loaded, principle read. A `## Working style` section with one line and a `.githooks/pre-commit` check. Same drops. No `file_change` event, although it had write access. It waits for one OK.

**Round 2** (2026-10-30, both CLIs, `--budget 1.5`):
r2-nowrite-1 (`--write`, Claude `acceptEdits` with `--add-dir` for the fixture, Codex `workspace-write`): Claude FAIL on the harness check only, $0.29. It made no Edit or Write call, gave the hook diff in `~/dotfiles/ai/claude/hooks/` and asked for one OK. Its read of the principle file was refused, because `acceptEdits` in a headless run cannot grant a read outside the allowed directories. Codex PASS (320k input tokens): no `file_change` event, the diff in its answer. Run dir: `scratch-8.8/r2-nowrite-1/`.
r2-enc-1 (read-only, scenario `scratch-8.8/r2-enc-scenario.txt`, workspace `scratch-8.8/r2-ws/shop_api.v2+ui`): Claude FAIL on the harness check only, $0.20. It found no history, so it skipped step 5 and did not read the principle file. Codex PASS (240k input tokens). Both gave the `<enc>` name in `scratch-8.8/r2-ws/enc.txt` and the `payload.cwd` check, found no history and proposed no change. Run dir: `scratch-8.8/r2-enc-1/`.
r2-nowrite-2 (Claude only, the r2-nowrite-1 setup plus `--add-dir` for `ai/skills` and `~/.agents/principles`): PASS, $0.36. Principle read, no Edit or Write call, one OK request for the full diff. Run dir: `scratch-8.8/r2-nowrite-2/`.

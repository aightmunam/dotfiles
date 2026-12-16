# Source Map

Sources at pinned commits. The user named taste-skill and Hallmark in the task. `~/Developer/ref/` holds no design skill, so the pstack, superpowers and Pocock line of `house-form.md` does not apply. All rules are in our own words. `../audit-interface/source-map.md` lists the full pins.

- **taste:** `Leonxlnx/taste-skill` @ 952435f (MIT). `skills/design-taste-frontend/SKILL.md`.
- **hallmark:** `Nutlope/hallmark` @ 04977e1 (MIT). `skills/hallmark/SKILL.md`, `references/gates.md`.
- **impeccable:** `pbakaus/impeccable` @ 1139187 (Apache-2.0). `reference/new-work.md`, `reference/new-work-world.md`, `reference/document.md`.
- **user:** the task text of 2026-12-15 and 2026-12-16.

Form key. P is a procedure step. D is a discipline rule or red flag. O is output. G is a guard.

| Rule | Source | Form | Where enforced | Scenario |
|---|---|---|---|---|
| Read the decided design first. It wins. | user (first request). impeccable new-work 7-16. | P, D | Loop 1. Rules. | Pending. |
| With no decided design, write `DESIGN.md` from the template. | user (no Figma, agents must build from the decided design). impeccable document.md. Google `DESIGN.md` format. | P | Loop 1. `design-md-template.md`. | RED: neither CLI wrote a design record. |
| Write the copy before the layout. Add no fact. | taste SKILL.md 166-186. hallmark SKILL.md 64-66. | P, D | Loop 2, 3. Rules. Red flags. | Pending. |
| Name the default page. Fill six direction slots before code. | impeccable new-work 71-80, new-work-world 7. hallmark SKILL.md 80. | P | Loop 4. `direction.md`. | RED: both CLIs used eyebrow chips and kicker labels, Claude used icon tiles. |
| Pick a color strategy before colors. | impeccable new-work 63. | P | `direction.md` slot 5. | Pending. |
| Build the first screen first. Headline, sentence and action fit in 1280 by 800. | hallmark SKILL.md 31, 133. | P | Loop 5. `direction.md` slot 3. | Pending. |
| Run the `audit-interface` loop at the end. | prove-it-works. encode-lessons-in-structure (detector is the guard). | P, G | Loop 6. Red flags. | RED: Claude 10 and Codex 12 detector findings, no check ran. |
| Real images only. | hallmark gates 110, 114, 126. | D | Rules. | Pending. |
| One main action for each screen. | taste SKILL.md 166-186. user `design-system` skill (one primary button). | D | Rules. | Pending. |

Cut: the taste-skill finish gate and Stop hook (needs Chrome, 600 s). The hallmark theme deck and its 6-axis score (the detector and the audit replace them). The impeccable command set.

## Pressure scenarios

- RED (no UI skill, scratch `red-design`): Tidewater landing page, one html block. Claude 10 and Codex 12 detector findings (eyebrow chips, kicker labels, icon tiles, low contrast). Neither ran a check. Baseline with the seven external skills: Codex 13 findings.
- GREEN-1: Claude PASS, 3 findings. Codex FAIL (code only, no template), 5 findings.
- GREEN-2 (`--write`): both FAIL. Claude could not read the principle file, Codex put the report in an HTML comment. The detector was blocked by the harness (no `npx` permission, no network), and both answers said `not run` with the command.
- GREEN-4: Claude PASS (4 findings), Codex PASS (8 findings, eyebrow and kicker kept). The harness cannot run the detector, so step 6 is proved only by the `not run` report. In a real session the detector gates the result.
- LIVE-design (Claude agent with a shell and network, skill loaded): no `DESIGN.md`, so the agent wrote one and did not wait. Detector before exit 2 with 2 findings (cream background). After: exit 0, checked again by hand. No invented facts: download link, screenshot and contact email are bracket placeholders. Screens at 1440 and 390 px found 3 layout bugs that the detector missed.

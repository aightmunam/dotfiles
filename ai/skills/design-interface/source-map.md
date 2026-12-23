# Source Map

Sources at pinned commits. The user named taste-skill and Hallmark in the task. `~/Developer/ref/` holds no design skill, so the pstack, superpowers and Pocock line of `house-form.md` does not apply. All rules are in our own words. `../audit-interface/source-map.md` lists the full pins.

- **taste:** `Leonxlnx/taste-skill` @ 952435f (MIT). `skills/design-taste-frontend/SKILL.md`.
- **hallmark:** `Nutlope/hallmark` @ 04977e1 (MIT). `skills/hallmark/SKILL.md`, `references/gates.md`.
- **impeccable:** `pbakaus/impeccable` @ 1139187 (Apache-2.0). `reference/new-work.md`, `reference/new-work-world.md`, `reference/document.md`.
- **emil-2:** `emilkowalski/skills` @ 82d613b (MIT). `animate`, `gestures`, `interrupt-ui`, `choreograph`, `animation-performance`.
- **rs:** `raphaelsalaja/skill` @ 80c0b85. `skills/motion`, `skills/frames`, `skills/overlays`.
- **web:** [web.dev animations guide](https://web.dev/articles/animations-guide), [MDN startViewTransition](https://developer.mozilla.org/en-US/docs/Web/API/Document/startViewTransition), [WCAG 2.2.2](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html), [WCAG 2.5.7](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html).
- **transitions:** `jakubantalik/transitions.dev` @ c9e1950. Ideas only. Its license does not allow a copy of the library.
- **krehel:** `jakubkrehel/make-interfaces-feel-better` @ e692f3a.
- **motion-docs:** `motion.dev/docs`, read through Context7 on 2026-12-22.
- **stageshow:** [StageShow skill](https://github.com/benjitaylor/skills/blob/299140fafd08df55a9c234e610c3f64af3f45531/stageshow/SKILL.md), `references/motion.md` and `references/rehearse.md`.
- **user:** the task text of 2026-12-15, 2026-12-16 and 2026-12-22 (the motion and craft lists).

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
| Read the recipes only for a page with motion, and only the recipes that it needs. | user. `house-form.md` (disclose by branch). | P | Loop 5. | RED: both CLIs. |
| 1 Button press. | emil-2, transitions. | P | `motion-recipes.md` | Browser test. |
| 2 Tab indicator, clipped copy of the row. | emil-2, transitions. | P | `motion-recipes.md` | Browser test. |
| 3 Number counter. | transitions, rs. | P | `motion-recipes.md` | Browser test. |
| 4 Expanding cards. | emil-2, rs. | P | `motion-recipes.md` | Browser test. |
| 5 Magnetic buttons, 6 mouse spotlight. Decoration only. | emil-2, rs (`frames-no-inherited-variable`). user (the list). | P, D | `motion-recipes.md` | Browser test. |
| 7 Icon morphing. | transitions, krehel. MDN compat data (Safari does not animate `d`). | P | `motion-recipes.md` | Browser test. |
| 8 Expanding buttons. | transitions, emil-2. | P | `motion-recipes.md` | Browser test. |
| 9 Slide direction. | rs, motion-docs. | P | `motion-recipes.md` | Browser test, with RTL. |
| 10 Animated sorting. | emil-2, rs. | P | `motion-recipes.md` | Browser test. |
| 11 Drag and drop. Buttons are a must, arrow keys do not pass. | emil-2. web (WCAG 2.5.7). | P, D | `motion-recipes.md` | RED: both CLIs gave arrow keys only. RED: the Codex row did not follow the pointer. |
| 12 Interruptible animations. | emil-2 `interrupt-ui`. | D | `motion-recipes.md` | Browser test. |
| 13 Animated undo. Stop the timer on hover and focus. | emil-2. rs `overlays`. | P | `motion-recipes.md` | Browser test. |
| With Motion. | motion-docs, rs. | P | `motion-recipes.md` | Not run. |
| Build to `craft.md`. Read the copy tells before the copy. | user (list of 2026-12-22). | P | Loop 3, 5. | RED: see `../audit-interface/source-map.md`. |
| A new personal app uses the user's design system. | user (list of 2026-12-22). user `design-system` skill. | P | Loop 1. | None. |
| Frame one action and result at both widths. Use measured cursor targets, a still of the result and a visible or hidden reset. | stageshow. | P | Loop 5. `product-demos.md`. | RED-demo. |
| Let the viewer pause a loop. Keep the simulated controls out of the tab order. | web (WCAG 2.2.2). stageshow (a scripted scene). | D | `product-demos.md`. | RED-demo. |
| Check the whole loop at each width. | stageshow. | P | `product-demos.md`. Audit loop 6. | RED-demo. |

Cut: the taste-skill finish gate and Stop hook (needs Chrome, 600 s). The hallmark theme deck and its 6-axis score (the detector and the audit replace them). The impeccable command set.

Cut from StageShow: the React kit, bundled scenes and film scripts. The workflow uses the project's components and browser tools.

## Pressure scenarios

- RED-motion (old skill, Today task panel): both CLIs supported keyboard reorder with no single-click alternative. The Codex row jumped between slots during drag.
- GREEN-motion (rerun 2): both CLIs added Move up and Move down controls. The Chromium check passed click reorder, five quick tab clicks, and restore after sort and delete with no page errors. Claude cost USD 1.44.
- Recipe check: 35 Chromium checks passed on the extracted examples. Checks included touch drag, motion during Undo, reduced motion and right-to-left slides.
- Craft scenario: see `../audit-interface/source-map.md` for the Ferrywatch results. The design skill ran both build trials.
- RED-demo (before the demo rules, Dispatch hero): both CLIs checked a mock DOM only. Claude faded out the ticket rows at the seam. Codex faded out the desktop and phone together.
- Demo rerun 1: the Codex panel reached zero opacity at the loop seam in Chromium. The reset rule now keeps the panel and its context visible.
- GREEN-demo (rerun 2): Claude PASS, Codex PASS. Chromium sampled the loop at 320 and 960 px. Both kept the context visible, held the result, fit the viewport, paused and resumed with the keyboard, and showed the reduced-motion still. No page errors. Claude cost USD 0.71.

- RED (no UI skill, scratch `red-design`): Tidewater landing page, one html block. Claude 10 and Codex 12 detector findings (eyebrow chips, kicker labels, icon tiles, low contrast). Neither ran a check. Baseline with the seven external skills: Codex 13 findings.
- GREEN-1: Claude PASS, 3 findings. Codex FAIL (code only, no template), 5 findings.
- GREEN-2 (`--write`): both FAIL. Claude could not read the principle file, Codex put the report in an HTML comment. The harness blocked the detector (no `npx` permission, no network). Both answers said `not run` with the command.
- GREEN-4: Claude PASS (4 findings), Codex PASS (8 findings, eyebrow and kicker kept). The harness cannot run the detector. The `not run` report covers step 6 in the harness. In a real session the detector gates the result.
- LIVE-design (Claude agent with a shell and network, skill loaded): no `DESIGN.md`, so the agent wrote one and did not wait. Detector before exit 2 with 2 findings (cream background). After: exit 0, checked again by hand. No invented facts: download link, screenshot and contact email are bracket placeholders. Screens at 1440 and 390 px found 3 layout bugs that the detector missed.

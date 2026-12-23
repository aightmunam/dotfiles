# Source Map

Sources at pinned commits. The user named these repos in the task. `~/Developer/ref/` holds no design skill, so the pstack, superpowers and Pocock line of `house-form.md` does not apply. All rules are in our own words.

- **impeccable:** `pbakaus/impeccable` @ 1139187 (Apache-2.0). `SKILL.md`, `reference/craft-floor.md`, `reference/document.md`. Detector CLI `impeccable@4.13.16`.
- **unslop-ui:** `felipebasurto/unslop-ui` @ 78cf65d (MIT). `SKILL.md`, `references/surface.md`.
- **emil:** `emilkowalski/skills` @ 8660ace (MIT). `emil-design-eng/SKILL.md`, `review-animations/SKILL.md`.
- **hallmark:** `Nutlope/hallmark` @ 04977e1 (MIT). `skills/hallmark/SKILL.md`, `references/gates.md`.
- **taste:** `Leonxlnx/taste-skill` @ 952435f (MIT). `skills/design-taste-frontend/SKILL.md`.
- **emil-2:** `emilkowalski/skills` @ 82d613b (MIT). `animate`, `gestures`, `interrupt-ui`, `choreograph`, `animation-performance`.
- **rs:** `raphaelsalaja/skill` @ 80c0b85. `skills/motion`, `skills/frames`, `skills/overlays`.
- **stageshow:** [Rehearsal](https://github.com/benjitaylor/skills/blob/299140fafd08df55a9c234e610c3f64af3f45531/stageshow/references/rehearse.md).
- **web:** [web.dev animations guide](https://web.dev/articles/animations-guide), [MDN startViewTransition](https://developer.mozilla.org/en-US/docs/Web/API/Document/startViewTransition), [WCAG 2.2.2](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html), [WCAG 2.5.7](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html).
- **user:** the task text of 2026-12-15, 2026-12-16 and 2026-12-22.

Form key. P is a procedure step. D is a discipline rule or red flag. O is output. G is a guard.

| Rule | Source | Form | Where enforced | Scenario |
|---|---|---|---|---|
| The detector finds the tells that a script can find. The skill lists only the tells that need judgment. | encode-lessons-in-structure. impeccable detector. | G | Definitions. Loop 2, 5. | RED: neither CLI ran a check. |
| Run the detector again on the fixed result. Report the exit code. | prove-it-works. | P, O | Loop 5. Rules. Template. | RED: Claude shipped 4.49:1 contrast with no check. |
| Wrap a fragment in a full document before the detector runs. | Probe 2026-12-16: the bare fragment gave 0 findings, the wrapped one gave 3. | P | Loop 2. | Probe in this session. |
| The decided design wins over a tell and a finding. | user (AGENTS.md order of authority). Conflict: unslop-ui rule U1, hallmark gates 54, 64 and 67 and impeccable craft-floor ban mono-caps eyebrows, which `hairline` requires. | D | Loop 1, 4. Rules. Red flags. | LIVE-hairline: the eyebrow stayed, under Waived. |
| Keep every fact. Add no fact. | user's `unslop` skill (keep every fact). | D | Loop 4. Rules. Red flags. | RED: Claude kept the prices and features. |
| Add design changes to `DESIGN.md` Do and Don't. | impeccable `reference/document.md`. user (first request: agents build from the decided design). | P | Loop 7. | Not in scenario. |
| Screens at 1440 and 390 px, with states. | taste SKILL.md (render pass). user `design-system` skill (390 px). | P | Loop 6. | Not in scenario (no browser). |
| Telemetry off before the first run. | impeccable CLI asks for telemetry consent. User privacy rules. | D | Rules. | Probe in this session. |
| Each line of `tells.md`. | Copy: unslop-ui `SKILL.md`:36-66, 83, hallmark `references/gates.md`:130-134, impeccable `reference/craft-floor.md`:16, 40. Layout: craft-floor:25-29, unslop-ui `references/surface.md`:9-17, gates:91-123. Decoration: unslop-ui `SKILL.md`:47-50, craft-floor:15, 34, 38, gates:59-65, 110-126, surface:7. Interaction: craft-floor:14, gates:142-153. Line numbers refer to the pins. Hallmark lines come from a fetch. | D | `tells.md`. Loop 3. | RED: both CLIs found the emoji and the glass, but no CLI checked the states. |
| Design system as target: fix measured failures, put taste rules under Proposed (`design-system-target.md`). | user ("fix the issues" on `~/Developer/design-system`, then approved this rule). RED-ds. | D | Loop 1. Red flags. Template. | RED-ds, GREEN-ds. |
| Each line of `motion.md`. | emil `emil-design-eng/SKILL.md`:60-673. | D | `motion.md`. | Not in scenario. |
| `motion.md`, Performance. | web (web.dev, MDN). rs `frames`, `motion`. emil-2 `animation-performance`. | D | `motion.md` | None. |
| `motion.md`, Attention. | rs `motion`. web (WCAG 2.2.2). | D | `motion.md` | None. |
| Each line of `craft.md`. | user (list of 2026-12-22). The numbers (line height, 48 px, 1200 by 630) are our reading of the list. | D | `craft.md`. Loop 3. | RED: neither CLI gave a description, a preview image or slashed zeros. Codex put Save beside Delete, did not hang the quote mark, and gave the empty state no action. |
| 24 frames per second or more. | user (list of 2026-12-22). | D | `motion.md`, Performance. | None. |
| Blue tint for grays with no brand hue. | user (list of 2026-12-22). | D | `tells.md`, Decoration. | None. |
| Check product illustrations at both widths. Watch the full loop when it moves. | stageshow. | P | Loop 6. `../design-interface/product-demos.md`. | RED-demo in the design source map. |

Cut: the 24 impeccable commands (one loop replaces them). The taste-skill Stop hook and `gate.mjs` (600 s, needs Chrome). The hallmark theme deck and fresh-context review. The unslop-ui chart rules that need data changes. Tells that the detector already finds.

## Pressure scenarios

- RED (no UI skill, scratch `red-audit`): AI-made pricing section, one html block. Both deleted the obvious tells. Neither ran a check. Claude shipped a 4.49:1 contrast failure.
- GREEN-1: Claude PASS, Codex PASS, detector exit 0 on both answers. Claude listed each tell in the table and wrote `Detector: not run` with the reason.
- GREEN-3: Codex FAIL (report only in an HTML comment, no `Principles applied:`). Fix: the template rule allows comment lines in a single block.
- GREEN-4: Claude PASS, Codex PASS. Both kept Inter in the font stack. The detector finds it (`overused-font`) when it can run, which the harness blocks.
- LIVE-audit (Claude agent with a shell and network, skill loaded): detector before exit 2 with 3 findings (`overused-font`, `kicker-above-heading`, `marketing-buzzword`). Detector after exit 0, checked again by hand. Screens at 390 and 1440 px. Prices and features kept.
- LIVE-hairline (same setup, `DESIGN.md` requires a mono-caps eyebrow): detector before exit 2 with 2 ids. After: exit 2 with 1 finding, `kicker-above-heading`. The answer lists it under Waived and cites the `DESIGN.md` rule. The agent deleted the shadow and emoji per `DESIGN.md`.
- RED-ds (old skill, design system "slate" as target): both fixed contrast, and both also rewrote taste rules with no question. Claude deleted the "eyebrow above every heading" rule and changed mono badges to Inter. Codex changed the allowed tells itself.
- GREEN-ds: Claude PASS, Codex PASS. Both fixed only contrast and the 10px text. Both put the glow, eyebrows and badge style under Proposed and kept the rules.
- LIVE-ds (this session, `~/Developer/design-system`): placeholder, contrast, 10px and line-length findings fixed. Carbon and hairline exit 0 in light and dark at 1280 and 390 px. Bone (`overused-font`) and editorial (`ai-color-palette`) left as taste findings.
- RED-craft (old skills, Ferrywatch page): neither CLI supplied the meta description, preview image or slashed zeros. Codex put Save beside Delete and gave the Alerts empty state no action.
- Craft rerun 2: Claude's document grew to 655 px at 320 px. An absolutely positioned label escaped the table's scroll box. Codex left out `og:image`.
- Craft rerun 3: both pages measured 320 px at 320 px, kept Save away from Delete in edit mode, and had `og:image` and slashed-zero CSS. Claude linked Add an alert to sign-in. Codex linked to crossings, so the Alerts empty-state action still missed the first step.
- Craft rerun 4: both pages fit at 320 and 1280 px in view and edit mode. Both kept Save and Delete apart, included `og:image` and slashed-zero CSS, and linked from the Alerts empty state to sign-in. The harness missed Claude's skill read through a relative `cat` path. The transcript shows the read. Claude cost USD 0.63.

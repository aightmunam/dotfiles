# Source drift at the 2026-12-19 pin bump

`sources.lock` moved pstack-claude from 22b5e13 to e7a3384 and mattpocock-skills from a496f55 to 349eb10. superpowers did not move.
Source-map rows written before this bump cite the old SHAs. Read a cited file at its old SHA with `git -C ~/Developer/ref/<repo> show <sha>:<path>`.
This table lists each cited path that changed. `GONE` means upstream deleted it. Rows are `repo | change | path | citing skills`.
Upstream deleted the pstack Orchestrate playbook and `check-plan.mjs` in e36d113 and cut most skills to a few rules each. No principle rule changed in meaning.

| Repo | Change | Path | Cited by |
|---|---|---|---|
| pstack | 1f, 4+ | `plugins/pstack/skills/automate-me/SKILL.md` | automate-me |
| pstack | 1f, 6+, 2- | `plugins/pstack/skills/babysit/SKILL.md` | address,staging |
| pstack | 1f, 4+, 2- | `plugins/pstack/skills/benchmark-checklist/SKILL.md` | performance |
| pstack | 1f, 2+, 2- | `plugins/pstack/skills/blast-radius/SKILL.md` | review-pr |
| pstack | 1f, 4+ | `plugins/pstack/skills/create-verification-skill` | verifier |
| pstack | 1f, 3+, 1- | `plugins/pstack/skills/deslop/SKILL.md` | pr,review-pr |
| pstack | 1f, 10+ | `plugins/pstack/skills/figure-it-out/SKILL.md` | build,make-plan |
| pstack | 1f, 1+ | `plugins/pstack/skills/fix-ci/SKILL.md` | address,staging |
| pstack | 3f, 7+, 121- | `plugins/pstack/skills/how` | explain-code,research |
| pstack | 1f, 3+, 1- | `plugins/pstack/skills/interrogate/SKILL.md` | brainstorm,review-pr |
| pstack | 1f, 4+ | `plugins/pstack/skills/maintain-verification-skill/SKILL.md` | verifier |
| pstack | 1f, 15+, 1- | `plugins/pstack/skills/no-comments/SKILL.md` | build,review-pr |
| pstack | 1f, 7+, 20- | `plugins/pstack/skills/poteto-mode/playbooks/babysit.md` | staging |
| pstack | 1f, 5+, 150- | `plugins/pstack/skills/poteto-mode/playbooks/multi-phase-plan.md` | make-plan |
| pstack | GONE | `plugins/pstack/skills/poteto-mode/scripts/check-plan.mjs` | make-plan |
| pstack | 1f, 28+, 70- | `plugins/pstack/skills/poteto-mode/SKILL.md` | brainstorm,build |
| pstack | 1f, 4+, 10- | `plugins/pstack/skills/principle-attack-the-premise/SKILL.md` | principles/attack-the-premise |
| pstack | 1f, 2+, 25- | `plugins/pstack/skills/principle-boundary-discipline/SKILL.md` | principles/boundary-discipline |
| pstack | 1f, 7+, 16- | `plugins/pstack/skills/principle-build-the-lever/SKILL.md` | principles/build-the-lever |
| pstack | 1f, 5+, 9- | `plugins/pstack/skills/principle-explain-the-number/SKILL.md` | principles/explain-the-number |
| pstack | 1f, 5+, 12- | `plugins/pstack/skills/principle-fix-root-causes/SKILL.md` | principles/fix-root-causes |
| pstack | 1f, 3+, 11- | `plugins/pstack/skills/principle-foundational-thinking/SKILL.md` | principles/foundational-thinking |
| pstack | 1f, 4+, 11- | `plugins/pstack/skills/principle-make-operations-idempotent/SKILL.md` | data-op,principles/make-operations-idempotent |
| pstack | 1f, 5+, 8- | `plugins/pstack/skills/principle-minimize-reader-load/SKILL.md` | principles/minimize-reader-load |
| pstack | 1f, 4+, 13- | `plugins/pstack/skills/principle-model-the-domain/SKILL.md` | principles/model-the-domain |
| pstack | 1f, 5+, 15- | `plugins/pstack/skills/principle-prove-it-works/SKILL.md` | principles/prove-it-works |
| pstack | 1f, 2+, 7- | `plugins/pstack/skills/principle-separate-before-serializing-shared-state/SKILL.md` | principles/separate-before-serializing-shared-state |
| pstack | 1f, 4+, 8- | `plugins/pstack/skills/principle-test-behavior-not-implementation/SKILL.md` | principles/test-behavior-not-implementation |
| pstack | 1f, 11+, 3- | `plugins/pstack/skills/recall/SKILL.md` | handoff,recall |
| pstack | GONE | `plugins/pstack/skills/reflect/references/judgment-reviewer.md` | reflect |
| pstack | GONE | `plugins/pstack/skills/reflect/references/synthesizer.md` | new-skill,reflect |
| pstack | 1f, 22+, 58- | `plugins/pstack/skills/reflect/SKILL.md` | automate-me,reflect |
| pstack | 1f, 1+, 1- | `plugins/pstack/skills/sharpen/SKILL.md` | brainstorm,improve-prompt |
| pstack | 1f, 13+, 2- | `plugins/pstack/skills/show-me-your-work/SKILL.md` | build |
| pstack | 1f, 5+, 1- | `plugins/pstack/skills/swarm/SKILL.md` | build |
| pstack | 1f, 3+, 1- | `plugins/pstack/skills/teach/SKILL.md` | explain-code |
| pstack | 1f, 33+, 69- | `plugins/pstack/skills/technical-writing/SKILL.md` | pr,technical-writing |
| pstack | 1f, 33+, 69- | `plugins/pstack/skills/technical-writing` | research |
| pstack | 1f, 28+, 50- | `plugins/pstack/skills/unslop/SKILL.md` | catch-up,pr,reply,unslop |
| pstack | 13f, 4+, 821- | `plugins/pstack/skills/why` | explain-code,research |
| pocock | 1f, 6+, 6- | `skills/engineering/code-review/SKILL.md` | make-plan,review-pr |
| pocock | 1f, 3+, 3- | `skills/engineering/implement/SKILL.md` | build |
| pocock | 1f, 1+, 1- | `skills/engineering/retro/SKILL.md` | address |
| pocock | 1f, 1+ | `skills/engineering/tdd` | tdd |
| pocock | 1f, 2+, 2- | `skills/engineering/to-tickets/SKILL.md` | make-plan |
| pocock | 1f, 2+, 2- | `skills/productivity/grilling/SKILL.md` | brainstorm |
| pstack | GONE | `how/references/explorer-prompt.md`, `explainer-prompt.md` | explain-code, research |
| pstack | GONE | `why/references/epistemics.md`, `investigator-prompt.md`, `synthesizer-prompt.md` | explain-code, research |
| pstack | GONE | `poteto-mode/scripts/check-plan.mjs` | make-plan |
| pstack | GONE | `reflect/references/synthesizer.md`, `judgment-reviewer.md`, `tooling-reviewer.md`, `divergent-reviewer.md` | new-skill, reflect |

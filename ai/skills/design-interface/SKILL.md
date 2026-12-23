---
name: design-interface
description: Use when the user asks to build, design, redesign or restyle a page, screen, landing page, website or component. Use when a new UI must not look AI-made or templated. Use when a project has no DESIGN.md and needs a decided design before UI work.
---

# Design Interface

## Definitions

- **Decided design:** the design rules of the project. For a personal app, the `design-system` skill gives them. In another repo, they are in `DESIGN.md`, the tokens, or a design system skill of the repo.
- **Default page:** the page that a model makes for this kind of product with no direction. Example: centered hero, eyebrow label, three icon cards, call to action.
- **Direction:** six decisions written before code. `direction.md` gives the slots.

## Loop

**First, read `direction.md`.**

1. **Decided design.** Read it. It wins over each rule in this skill. A new personal app uses the user's design system from the `design-system` skill. With no decided design, write `DESIGN.md` from `design-md-template.md`. Tell the user to approve it. Do not wait for the approval.
2. **Facts.** List the facts that the user gave: product, reader, main action. Do not add a fact, a number, a quote or a customer name.
3. **Copy.** Read `## Copy` in `../audit-interface/tells.md`. Write all the copy before the layout. Use only the facts from step 2.
4. **Direction.** Write the default page for this product in one line. Fill each slot in `direction.md`. Each slot must differ from the default page.
5. **Build.** Read `../audit-interface/craft.md` and build to it. Build the first screen first: headline, one sentence, main action. Then build the rest. If the page has motion, first read `../audit-interface/motion.md`. Then read `motion-recipes.md` for the interactions that the page needs.
   For a requested product illustration or scripted demo, read `product-demos.md`.
6. **Audit.** Run the `audit-interface` loop on the result. Stop when the detector exit code is 0, or the decided design allows each finding left.

Prove the result on the real artifact. Do not infer it from a proxy, a self-report, or "it compiles". Read ~/.agents/principles/prove-it-works.md before step 6, read the file alone.

## Rules That Shape the Output

- **The decided design wins.** A rule of the decided design beats each rule here and each detector finding.
- **No invented facts.** Write a placeholder in brackets for a fact that you do not have, for example `[number of users]`.
- **One main action for each screen.** Other actions are secondary or text links.
- **Images.** Use a real screenshot or photograph. If none exists, use type and space. For a requested product illustration or scripted demo, follow `product-demos.md`.

- **The template is the full answer.** Put the code block inside the template. If the user allows only one code block, put each template line in a comment at the top of that block. Keep the `Principles applied:` line.
- **No shell, no claim.** If the detector cannot run, write `not run`, the reason, and the exact command for the user.

## Red Flags

- You wrote code before the direction slots. Go back to step 4.
- The page matches the default page in the first screen. Go back to step 4.
- The page shows a fact that the user did not give. Go back to step 3.
- You say "done" and the detector did not run on the result. Go back to step 6.
- The answer is only code, with no template lines. Go back to the output template.
- The answer has no `Principles applied:` line, or text after it. Go back to step 6.

## Repo Rules

- never touch a prod Salesforce org, not even --help. `~/.agents/local/work.md` names the prod orgs.
- No alembic upgrade or downgrade, and no DB mutation, on a production database without in-the-moment user confirmation.
- Do not read .env files.
- Worktrees only under ~/wt/<repo>/<name>.

## Output Template

```
Decided design: <source path, or "DESIGN.md written, waits on approval">.
Default page: <one line>.
Direction: <the six slots, one line each>.
Placeholders: <each bracket placeholder, or "none">.
Detector: before fixes exit <code>, <n> findings. After fixes exit <code>, <n> findings.
Waived: <finding and the rule of the decided design, or "none">.
<the code>
Principles applied: prove-it-works -> <choice it changed>
```

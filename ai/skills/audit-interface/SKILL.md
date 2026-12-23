---
name: audit-interface
description: Use when a UI, page, screen or component looks AI-made, generic or templated. Use when the user asks to audit, polish, critique or de-slop an existing interface or its motion. Use before you report a UI change as finished.
---

# Audit Interface

## Definitions

- **Decided design:** the design rules of the project. For a personal app, the `design-system` skill gives them. In another repo, they are in `DESIGN.md`, the tokens, or a design system skill of the repo.
- **Detector:** the command `npx --yes impeccable@4.13.16 detect <path-or-url>`. Exit 2 means findings. Exit 0 means no findings.
- **Tell:** a pattern that shows the UI came from a model. The detector finds some tells. `tells.md` lists the tells that need judgment.

## Loop

**First, read `tells.md` and `craft.md`.** If the audit covers motion, also read `motion.md`.

1. **Decided design.** Read it. List each of its rules that allows a tell (for example, mono-caps labels in `hairline`). With no decided design, write "none". If the audit target is the design system itself, read `design-system-target.md`.
2. **Detect.** Run the detector on the files or the running URL. For an HTML fragment, wrap it in a full document in a scratch file first. Save the findings and the exit code.
3. **Scan.** Read the UI for each tell in `tells.md` and each rule in `craft.md`. Note the place and the tell, or the rule that fails.
4. **Fix.** Fix each finding, each tell and each failed rule. Keep every fact and the meaning of the copy. Do not fix a tell that the decided design allows. Write it as waived.
5. **Detect again.** Run the detector again on the fixed result. Repeat steps 4 and 5 until the exit code is 0, or the decided design allows each finding left.
6. **Look.** If a browser tool exists, take screenshots at 1440 px and 390 px wide. At 320 px, check that `document.documentElement.scrollWidth` is not more than `innerWidth`. Check the states: hover, focus, empty, error, long text.
   For a product illustration or scripted demo, use the checks in `../design-interface/product-demos.md`.
7. **Record.** If the user changed a design rule in this session, add each change to `DESIGN.md` under `### Do:` or `### Don't:`.

Prove the result on the real artifact. Do not infer it from a proxy, a self-report, or "it compiles". Read ~/.agents/principles/prove-it-works.md before step 5, read the file alone.

## Rules That Shape the Output

- **The decided design wins.** A rule of the decided design beats a tell and a detector finding.
- **Change the look, not the facts.** Do not add prices, features or claims. Use only facts from the input.
- **Exit codes only.** Report the detector exit code. Do not report "clean" from your own reading.
- **Telemetry stays off.** Before the first run on a machine, run `npx --yes impeccable@4.13.16 telemetry off`.

- **The template is the full answer.** Put the code block inside the template. If the user allows only one code block, put each template line in a comment at the top of that block. Keep the `Principles applied:` line.
- **No shell, no claim.** If the detector cannot run, write `not run`, the reason, and the exact command for the user.

## Red Flags

- The target is the design system, and you changed a taste rule. Undo it. Put it under Proposed.

- You report the audit and the detector did not run on the fixed result. Go back to step 5.
- You removed a pattern that the decided design requires. Go back to step 1.
- The fix adds a fact that the input does not have. Go back to step 4.
- A finding is gone from the report but not from the code. Go back to step 4.
- The answer is only code, with no template lines. Go back to the output template.
- The answer has no `Principles applied:` line, or text after it. Go back to step 7.

## Repo Rules

- never touch a prod Salesforce org, not even --help. `~/.agents/local/work.md` names the prod orgs.
- No alembic upgrade or downgrade, and no DB mutation, on a production database without in-the-moment user confirmation.
- Do not read .env files.
- Worktrees only under ~/wt/<repo>/<name>.

## Output Template

```
Decided design: <source path, or "none">. Allowed tells: <list, or "none">.
Detector before: exit <code>, <n> findings.
| Place | Tell, craft rule or finding id | Fix |
|---|---|---|
Waived: <finding, and the rule of the decided design that allows it, or "none">.
Proposed: <taste rule of the audited design system, and the change, or "none">.
Detector after: exit <code>, <n> findings.
Screens: <widths and states checked, or "no browser tool">.
<the fixed code>
Principles applied: prove-it-works -> <choice it changed>
```

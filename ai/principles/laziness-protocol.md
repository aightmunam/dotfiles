# Laziness protocol

Source: pstack-claude plugins/pstack/skills/principle-laziness-protocol/SKILL.md and plugins/pstack/skills/principle-subtract-before-you-add/SKILL.md @ e7a33843782be4657b28b1207c24a51cb722d96e
Source: DietrichGebert/ponytail skills/ponytail/SKILL.md @ c018488 (the order of options, the bug fix rule, the never-cut list)

Key sentence: Make the smallest change that solves the problem. Remove before you add.

## Order of options

Read the code that the change touches first. Then take the first option that fully works:

1. Skip the code if no one asked for it.
2. Use a helper, component, or pattern that the codebase has.
3. Use the standard library or a platform feature.
4. Use an installed dependency.
5. Write one line, if a reader understands it immediately.
6. Write the minimum code that works.

## Rules

- Consolidate decisions. Do not repeat one choice in many places. Keep one source of truth and pass the result as a simple value.
- Minimize the diff. Fewer lines are better than elegant boilerplate.
- Remove first. Remove dead code, redundant validators, and stub references before you build on the base.
- Cut before you polish. Reach the minimum, then improve quality.
- Design for the use that you see. Do not design for edge cases that no one met.
- Add no validator, parser, or guard that the spec does not need. The never-cut list is the exception.
- Never cut these: validation at trust boundaries, error handling that prevents data loss, security, accessibility, and anything that the user asked for.
- For a bug fix, find every caller of the function first. Then fix the root cause one time in the shared code.
- If a reference or a file has no new content, remove it. Do not leave a stub.
- Leave the design a little simpler than you found it, with the same or a smaller surface.
- Do not add an abstraction, a layer, or a flag that only one caller uses.

## When it applies

- You refactor, size a diff, or sequence an addition or a rewrite.
- You want to add a layer, a wrapper, or a new parameter.

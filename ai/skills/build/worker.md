# Worker

`build` gives this file to each agent that it dispatches (the implementer and the reviewer). The first line of each brief tells the agent to read it. These rules hold for each dispatch. If your brief and this file do not agree, obey the brief.

## Definitions

- **Bar:** the checks that your brief asks for. For the implementer, these are the hard rules and the touched tests. For the reviewer, these are the Spec compliance and Quality lists.
- **Base problem:** a failing test, a lint error, or a bug that the base SHA already has. Your change did not cause it.
- **Green tree:** each new test passes. Each touched test that passes at the base SHA also passes at your head.

## Rules

- The bar in your brief is the full bar. Add no check, gate, sign-off, or review round above it.
- If your brief states no bar, the change must be no worse than its base. It must pass its own tests.
- Hold or block only for a failure that your change causes, or for a bug in your change that a user can find.
- If a permission check cannot read a command, make the edit with the `Edit` tool. If it denies the action itself, skip that step and report it. Finish the other steps. Do not wait for the user.
- Report a base problem in one line. Do not fix it. Do not stop for it.
- The implementer writes the base problem under Concerns. It commits the green tree and replies DONE_WITH_CONCERNS.
- The reviewer writes the base problem under `Read outside the diff`. A base problem does not change a verdict.

## Slow commands

- Run the smallest test set that can fail. Give the file and the test name.
- `build` runs each whole file of browser tests one time for each phase. It does this in the first review, after the named tests pass. The implementer runs only named browser tests.
- After each whole file, record its path, exit code and failed test names in `<ledger>/phase-<n>-browser.md`.
- On resume, run a whole file only if it has no result in that record.
- Use the recorded failures for the next fix.
- After each change that can affect browser behavior or appearance, check the affected behavior or appearance in a browser.
- Run the affected browser tests by name.
- If no test covers the change, check it directly in the browser and record the result.
- After a fix round or a merge, also run each failed browser test by name.
- Leave the other tests for the full suite.
- Put `~/.agents/bin/heavy-run` before the full suite, before one or more whole files of browser tests, and before a picture run. Do not use it for a named test, a type check, or lint.
- `heavy-run` waits for one of three slots. All repos share the slots. The wait counts toward the time limit of your tool. Exit 125 is an error of `heavy-run` itself. Report it.
- Do not poll a command with `sleep`.
- **Claude Code, dispatched agent:** run the command in the foreground with `timeout: 600000`. A background command stops when you give your final reply. If the command cannot finish in 10 minutes, write it under Concerns. `build` runs it.
- **Claude Code, `build` in the main session:** for more than 10 minutes, set `run_in_background: true` and `timeout: 7200000`. Do other work or end your turn. The completion notice starts you again.
- **Codex:** no completion notice exists. Wait on the running session with an empty `write_stdin` and `yield_time_ms: 300000`. Do this again until the command exits.

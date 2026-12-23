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

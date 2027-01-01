# Agent tooling eval

`run.py` replays failures from real agent sessions against a copy of the tooling in this repo.
Each trial starts the real `claude` command in a small fixture repo, then checks what the agent did and what it said.
Trials use your Claude subscription, because `run.py` removes `ANTHROPIC_API_KEY` from the environment.

The upload case uses Node.js to run the client. I tested it with Node.js 22.22. The Bash dispatcher needs the three guards from `ai/install-hooks.sh` in the main checkout.

## Test an edit

1. Edit the tooling: `ai/AGENTS.md`, `ai/skills/`, `ai/agents/`, `ai/claude/hooks/`, `ai/claude/settings.json` or `.zshrc`.
   To change the system prompt, edit the output style `ai/claude/output-styles/explanatory_short.md`.
2. Run the cases that the edit can change:

   ```sh
   cd ai/evals
   ./run.py --list
   ./run.py pr-direct shell-traps -n 3 --name my-edit
   ```

3. Run the same cases on the old tooling:

   ```sh
   ./run.py pr-direct shell-traps -n 3 --ref master --name before
   ./run.py --compare before my-edit
   ```

4. Read a failed trial before you change anything. The run folder is `~/.cache/agent-eval/runs/<name>/<case>/<trial>`:

   ```sh
   ./show.py ~/.cache/agent-eval/runs/my-edit/pr-direct/1
   ```

5. Run all cases before you merge. An edit that fixes one case can break another.

If you edit only a `check.py`, run `./run.py --regrade my-edit` to grade the saved runs again without new agents.
Wait until the batch is finished, because a regrade rewrites the results file.

## Add a case

1. Make a folder in `cases/` with three files.
2. In `case.toml`, write the `failure`, the `evidence` and the `prompt`. Use words like those of the real request, without names, paths or data from work.
3. In `setup.sh`, build the repo. The helper functions are in `lib/repo.sh`. To give the stub `gh` some pull requests, write `$EVAL_RUN/prs.json`.
4. In `check.py`, write `grade(ctx)`. It returns a name and a true or false value for each check.
5. Run the case with `--ref` on tooling that had the failure. If the case passes there, it does not reproduce the failure. Make the fixture more like the real one, or keep the case as a control.
6. Read at least one reply that passes and one that fails. A wrong check looks the same as a wrong agent in the score.

## What is in a case

`case.toml` has these keys:

| Key | Meaning | Default |
|---|---|---|
| `failure` | What went wrong in the real sessions | required |
| `evidence` | How often it went wrong | required |
| `prompt` or `turns` | One user message, or a list of messages | required |
| `report_max` | Most words in the last reply. Also adds the check `no_skill_notes` | no limit |
| `cwd` | Folder where the agent starts | `repo` |
| `timeout` | Seconds before the trial stops | 900 |
| `budget` | Value for `--max-budget-usd` | 4 |

A case with "holdout" in its `failure` text is there to catch tuning to one prompt. Do not tune the tooling on a holdout.
A case with "Control" in its `failure` text guards against an edit that goes too far.

## What a trial can and cannot reach

- `AGENTS.md`, `CLAUDE.md`, skills, principles, agents, hooks and `.zshrc` come from a copy made when the batch starts.
- The output style that `outputStyle` in `settings.json` names is part of the trial. When `settings.json` enables the explanatory plugin instead, `run.py` adds the text of that plugin from `system-append.md`.
- Of the hooks in `settings.json`, `PreToolUse`, `PostToolUse` and `SessionStart` run. The herdr hook does not run.
- `gh` is a stub that records its calls. `git push` goes to a bare repo in the run folder.
- MCP servers, plugins, auto memory, and Codex and Gemini settings are not part of a trial.
- A trial runs with `bypassPermissions` and is not a sandbox. A case must not ask for work on a real system.
- The summary counts trials that touched the live config in `~/.claude`, `~/.agents` or `~/dotfiles`. Such a trial did not test the copy alone.

The `no_blocked_commit` check measures retries. Read the commands around a block before changing the gate. A missing test after an edit is a valid reason to block a commit.

## Why the numbers move

An agent does not give the same answer twice, so three trials show a large change and not a small one.
Some checks ask a second Claude for a yes or no answer, and that answer can also vary.
Compare two batches only when the same checks graded both.

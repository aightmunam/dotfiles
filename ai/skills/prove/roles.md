# Adversary Roles

Two blind adversaries try to break the change: one Claude, one Codex. Each gets the diff, the plan, the task, and the intent. Do not give them your reasoning, your checks, or your findings.

## Set up each worktree

For adversary `<n>` (1 is Claude, 2 is Codex), run from the repo root:

```
mkdir -p "$HOME/wt/<repo>"
wt=$(mktemp -d "$HOME/wt/<repo>/prove-<n>.XXXXXXXX") || exit 1
git worktree add --detach "$wt" <base_sha> || exit 1
git diff --binary <base_sha> | git -C "$wt" apply
git -C "$wt" add -N .
git -C "$wt" diff | shasum
```

Stop on any error.
Record the absolute path for each successful worktree creation.

The worktree then holds the same change as `git diff <base_sha>`. The `add -N` line makes the diff show new files. The last hash must equal `diff_hash`. If it differs, the worktree is wrong. Fix it before the dispatch.

## Dispatch

Send both in one message.

- **Claude:** a general-purpose agent. On Codex, run `claude -p "<brief>" </dev/null` from the first recorded worktree.
- **Codex:** run `codex exec -C "<second recorded path>" -s workspace-write "<brief>" </dev/null`. On Codex, spawn an agent in that worktree.

Keep `</dev/null` on both. A tool shell leaves stdin open and not a terminal. Without it, `codex exec` prints `Reading additional input from stdin...` and waits forever.

## Brief

> Break this change. The worktree `<path>` is at `<base_sha>` with the diff applied (`diff_hash` `<hash>`). The intent: `<one sentence>`. The plan: `<path>`. The task: `<text>`.
> Prove each finding with a run against the real code: a failing test, a repro script, or a command whose output shows the wrong behavior. Look past the diff: callers, data files, wire formats, DB columns, flags.
> Keep repros in your worktree. Do not touch any other directory.
> For each finding, report a title, the exact command, the output that it printed, and the output that the intent needs. Leave out anything that you did not run: style, names, structure, and risks that need a future change.
> No findings is a valid result. Give your model name on the first line.
> never touch a prod Salesforce org, not even --help. `~/.agents/local/work.md` names the prod orgs. No alembic upgrade or downgrade, and no DB mutation. Do not read .env files.

## Fallback

You cannot make a worktree, or you have no dispatch tool and no shell for the other CLI: do the brief yourself after step 3. Use only the diff, the plan, and the task. Write `adversary: inline (<reason>)` in the frontmatter of the doc. Add a flag for it under `# Attention`.

One adversary fails or gives no result: go on with the other. Write `adversary: <name> missing` in the frontmatter. Write the gap under `# Attention`. A missing adversary is not a pass.

## Cleanup

After step 5, copy each repro for a finding into the doc.
Check each recorded path against `git worktree list`.
Keep the worktree if its owner or the source of any edit is unclear.
Run `git worktree remove --force "<recorded path>"` only for disposable worktrees that this run created.

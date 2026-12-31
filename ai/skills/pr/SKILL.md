---
name: pr
description: Use when your own branch is ready for a PR and the user asks to open it. Use when the PR body of your own branch needs an update.
---

# PR

## Definitions

- **PR state:** the output of `gh pr list --head <branch> --state all --json number,state,title,isDraft,url,body`. It is none, OPEN, MERGED or CLOSED.
- **Prove doc:** a file in the review root with `kind: self-review` and `branch:` equal to the current branch. Take the newest `date:`. On a tie, take the file with the newest modification time. It has `outcome:`, `base_sha`, `diff_hash`, a safety fact with a ladder step, and a `# Automated checks` table with an outcome word in each Notes cell. Each finding (`### <ID> - <title>`) is NOT VERIFIED and has `_Ladder step <n>: ..._`. The review root is the target of the `thoughts/shared` link plus `/reviews`. If `thoughts/shared` is not a link, it is `thoughts/shared/reviews`. In a worktree, use the main checkout (`git rev-parse --git-common-dir`, then its parent).
- **Fresh:** the first field of `git diff <base_sha> | shasum` equals `diff_hash`. Use the `base_sha` of the prove doc. This diff includes uncommitted edits, as in `prove`.
- **Direct request:** the user asks for the PR itself. Examples are "create a PR", "open the PR" and "update the PR body". The request is the OK for that one write. A request for only a draft, a text or a look at the body is not a direct request.
- **Chain mode:** `build` started this skill after `draft-pr-gate check` gave exit 0. A direct request from the user is not chain mode.
- **pr block:** the text from `<!-- pr:start -->` to `<!-- pr:end -->` in a PR body. `pr` writes only this text. All other text in the body is **hand-written text**.

## The Loop

1. **State.** Get the branch with `git branch --show-current`. On main or master, stop. Get the PR state. MERGED or CLOSED, with no OPEN PR: stop. Fill only `PR state` and `Question` in the output template. Do not create, edit, reopen or mark ready a PR.
2. **Read.** Read `git log` and `git diff` from the merge base with the base branch. The base branch is the open PR's `baseRefName` (`gh pr view --json baseRefName`). Without a PR, it is the branch this one was cut from, else the default branch. A stacked branch diffs against its parent, not main. Include uncommitted changes. Find the prove doc. Check that it is fresh. Read `api-contract.md` when an endpoint changes. Check its contract before the push. Find the repo PR template: `.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE.md` or `thoughts/shared/pr_description.md`.
3. **Reviewability.** Look for noisy commits, a stale description, unrelated changes, mechanical changes mixed with logic changes, missing tests and an unclear entry point. If notes cannot make the PR easy to review, stop. Recommend a split. Name the commits for each part.
4. **Deslop.** Look in the diff for a bare `except`, a `None` check on a value that a boundary already checked, and a narration comment. Report each hit with its `path:line`. Do not fix these hits in this skill.
5. **Write.** Read `description-template.md`. Draft what changed, why, and how in the pr block. Follow the repo template when present. Follow the drafting and `unslop` steps in `description-template.md`. Write the pr block to a file. Run `~/.agents/bin/pr-body-lint <file>`. Fix each finding until it exits 0.
6. **Assemble.** No PR: use the title and the full body. OPEN PR: keep the hand-written text. Replace the pr block, or add the pr block at the end. Make `diff -u` of the current body and the new body. Show the text only when you do not write to GitHub in this turn.
7. **Red flags.** Read the result once for each red flag below.
8. **Push.** Run `git push -u origin <branch>`. A push to a feature branch needs no OK. If it fails, report it. Do not force. The user asked only for a text: do not push.
9. **Write to GitHub.** Do this step in the same turn for a direct request. Do not ask first. Without a direct request, stop here and ask one question with a recommended answer. No PR: run `gh pr create --draft --title <title> --body-file <file>`. OPEN PR: run `gh pr edit <n> --body-file <file>`. Chain mode with PR state none: the gate is the OK. Do not ask. Run only `~/.agents/bin/draft-pr-gate open --title <title> --body-file <file>`. It takes the base from the plan and makes a draft. If it blocks, stop and give its reason.

## Rules That Shape The Body

- **One-minute briefing.** A reviewer reads the body in one minute. Write bullets with the fewest words. Keep each crucial detail: each API change and its status codes, each verification gap, the merge danger, and each prod step. Cut the rest. Link logs, runs and tables. Do not paste them.
- **No commands.** Only a runbook PR from `data-op` has commands in its body. Its commands are its content.
- **No attribution.** Do not add a line that names a tool or a model as an author. Do not add a co-author trailer.
- **Summary matches the diff.** Support each claim with the diff. Name a file only when it gives a useful review entry point.
- **No hidden behavior change.** Do not put a behavior change under "cleanup", "refactor" or "chore".
- **Internal evidence.** Use the prove doc to check claims. Select body evidence with `description-template.md`. Keep findings and limitations in plain words. Keep the prove doc, its links, and its terms outside the PR body. If proof is missing or stale, tell the user outside the body. State the verification gap in the body. Never invent a run.
- **Hand-written text stays.** Do not change, move or delete hand-written text. Write a full new body only when the user asks for it.
- **Title, draft state, reviewers, labels.** On an OPEN PR, change them only after a separate OK.
- **No history rewrite.** The default flow does not rebase, squash or force-push. Regroup commits only when the user asks for it. Then record `ORIGINAL_TREE=$(git rev-parse origin/<branch>^{tree})`, regroup in the order migration, core logic, wiring, API, tests, and compare `git rev-parse HEAD^{tree}` with it. If the trees differ, do not push. A force-push needs the user's explicit OK.

## Repo Rules

- never touch a prod Salesforce org, not even --help. `~/.agents/local/work.md` names the prod orgs.
- No alembic upgrade or downgrade, and no DB mutation, on a production database without in-the-moment user confirmation.
- Do not read .env files.
- Worktrees only under ~/wt/<repo>/<name>.

## Red Flags

- A `gh pr create` when the PR state is not none. Go back to step 1. A `gh pr create` or `gh pr edit` with no direct request and no chain mode. Go back to step 8. An answer to a direct request that asks if you may open the PR. Go back to step 9.
- A hand-written line is missing or changed in the new body. Go back to step 6.
- A new title, draft state, reviewer or label on an OPEN PR. Go back to step 6.
- A validation claim lacks evidence, or the body names or links a prove doc. Go back to step 5.
- A command, a pasted log, a table or a SHA list in a body that is not a runbook, or `pr-body-lint` did not exit 0. Go back to step 5.
- A repo template heading is missing, or the default body contains forced file lists or proof metadata. Go back to step 5.
- The body omits Merge danger, its door, blast radius or rollback field, or a prod step. Go back to step 5.
- The output has no `Draft PR:` line and no `Question:` line, and the user did not ask only for a text. Go back to step 9.

## Output Template

After a write to GitHub, the reply has only this. The reader opens the PR for the body.

```
Draft PR: <url>. <One sentence: what the PR changes.>
<Only when it applies, one line each: a verification gap, a stale or missing proof, a reviewability or deslop finding with its `path:line`, a prod step, a failed push.>
```

Before a write to GitHub, show the text:

```
<new PR: the title and the full body. OPEN PR: the diff -u of the current and the new body.>
<The same lines, only when they apply.>
Question: <one question>. Recommended: <answer>, because <reason>.     (leave this out when the user asked only for a text)
```

For a stop in step 1, give the PR state, its url and the reason.

## Roles

Run inline. Do not dispatch an agent. If no `unslop` skill loads, read `SKILL.md` and `rules.md` in `~/.agents/skills/unslop/`, or in the path that the user gives. If you cannot read unslop, do its checks from memory and write "unslop file not found".

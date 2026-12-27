---
name: lookup
description: Use when the user asks a quick question whose answer is in past notes, another repo, Confluence or Jira. Use when the user asks which repo or service does something, or who owns it. Use when the user asks for a team process, a policy, or an earlier decision.
---

# Lookup

## Definitions

- **Source:** a place that can hold the answer: saved notes, code, Confluence, or Jira.
- **Page map:** `~/thoughts/global/munammubashir/page-map.md`. It lists the Confluence pages that the user trusts, one row for each topic.
- **Repo map:** `~/thoughts/global/munammubashir/repo-map.md`. It has one line for each company repo: purpose, last push, and clone path. `~/.agents/bin/repo-map <org>` writes it again.
- **`<org>`:** the GitHub org on the `GitHub org` line of `~/.agents/local/work.md`.
- **Behavior question:** it asks what a system does. Code is the authority.
- **Process question:** it asks what people must do, or who decides. A page is the authority.

## The Loop

1. **Split.** Write each part of the question. Mark each part as behavior, process, or history. One question can have parts of each type.
2. **Notes first.** Run `~/.agents/bin/mem search <words>`. Open each note that fits. A note is a lead. Check its claim in steps 3 to 5.
3. **Behavior: read the code.** If the question does not name the repo, search the repo map first with `rg -i '<word>|<word>'`. The map gives candidates. Check each candidate in the code. If the line has a clone path, read `origin/main` or `origin/master` there with `git grep` and `git show`. If it has no clone path, read the repo with `gh api`. If the map has no candidate, search all clones in `~/Developer`. Then run `gh search code --owner <org> <words>`. Read the line that decides the answer, and get its commit date.
4. **Process: read the page.** Look in the page map. Then search Confluence with `~/.agents/bin/atl pages <words>`. Open the page with `~/.agents/bin/atl page <id>`, because a search snippet is not a source. Get its link and its last edit date. Use a mapped page before other pages. Then use the page with the newest edit.
5. **History: read the ticket or the PR.** Find the ticket with `~/.agents/bin/atl issues <words>`. Read it with `~/.agents/bin/atl issue <key>`. Read a PR with `gh pr view`. Quote the reason that the author wrote.
6. **Compare.** When a page or a note states what a system does, read the code for that fact also. When they differ, give both values.
7. **Answer.** Fill the template.

## Rules That Shape the Answer

- **Every source has a date.** An old page can still be correct. The reader must see its age.
- **A missing source is part of the answer.** When you cannot reach a source, name it under `Not checked`. Do not say that a page does not exist when you did not search Confluence.
- **No reliable source, no answer.** Say that you did not find it, and name each place that you searched.
- **Read only.** Do not change a page, a ticket, or a repo.
- **The user picks trusted pages.** When a page that is not in the map gave the answer, name it on the `Map` line. Add the row only after the user says yes.

## Output Template

```
<the answer in one to four sentences>

Sources:
- <link or path:line> (<last edit date or commit date>)
Conflict: <each source and its value, and which one you used | none>
Not checked: <each source that you did not reach, and why | none>
Map: <page to add>     (only when an unmapped page gave the answer)
```

## Repo Rules

- never touch a prod Salesforce org, not even --help. `~/.agents/local/work.md` names the prod orgs.
- No alembic upgrade or downgrade, and no DB mutation, on a production database without in-the-moment user confirmation.
- Do not read .env files.
- Worktrees only under ~/wt/<repo>/<name>.

## Red Flags

- A number or a rule about system behavior comes only from a page or a note. Go back to step 3.
- Two sources differ and the `Conflict` line says none. Go back to step 6.
- A source has no date. Go back to the step that read it.
- You did not search Confluence for a process part, and `Not checked` does not name it. Go back to step 4.
- You cite a page that you did not open. Go back to step 4.

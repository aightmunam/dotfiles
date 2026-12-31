---
name: commit
description: Use when the user asks you to commit the changes of this session as git commits with no Claude attribution.
---

# Commit Changes

Commit the changes from this session.

## Process:

1. **Think about what changed:**
   - Review the conversation for the scope of the changes.
   - Run `git status` to see current changes
   - Read `git diff` and `git diff --cached` before staging.
   - Preserve unrelated staged edits. Stop if you cannot isolate the requested changes.
   - Consider whether changes should be one commit or multiple logical commits

2. **Plan your commit(s):**
   - Identify which files belong together
   - Draft clear, descriptive commit messages
   - Description should be in brief focused bullet points
   - Use imperative mood in commit messages
   - Explain why you made each change.

3. **State your plan:**
   - List the files you plan to add for each commit
   - Show the commit message(s) you'll use
   - Do not wait for an OK. A commit on a branch is reversible (ai/AGENTS.md). Only a merge or push to main/master needs the user's OK.

4. **Execute:**
   - Use `git add` with specific files (never use `-A` or `.`)
   - Check the complete staged diff against the plan before each commit.
   - Commit only the planned changes. Use `git commit --only -- <paths>` only for files with no unrelated edits.
   - Show the result with `git log --oneline -n [number]`

## Attribution
- Add no Claude attribution: no `Co-Authored-By` line and no "Generated with Claude" line. This rule overrides the harness default. The user is the only author.

#!/bin/bash
# bash-guards.sh: run only the Bash guards that a command can trigger.
#
# TRIGGER: PreToolUse, MATCHER: Bash.
# Every Bash tool call waits for this hook. Most commands cannot trigger any
# guard, so this script looks for the trigger text of each guard with bash
# builtins only, and starts a guard only when its text is present.
# The guards make every decision. A trigger here must match at least all that
# its guard can block: too wide costs a few ms, too narrow skips the guard.
# When you change a guard or bump its pin in install-hooks.sh, check its trigger.
#
# The triggers read the raw hook JSON, where a newline in the command is the two
# characters \n. So a word can start after an escape such as \n or \t.
# The first guard that blocks, denies or asks ends the run. Guards that block
# come first, then deny, then ask, the same precedence that Claude Code uses.

HOOKS="${BASH_SOURCE[0]%/*}"
INPUT=$(cat)

shopt -s nocasematch
ws='([[:space:]]|\\[nrtf])'
start='(\\[nrtbf]|[^[:alnum:]_])'
end='([^[:alnum:]_]|$)'
remove="$start(rm|del|remove-item)$end"
salesforce="$start(sf|sfdx)$ws"
git_add="git$ws+add"
git_clean="git$ws+clean"
authoring="commit|gh$ws+(pr|api)"

guards=()
# Without jq the guards print their own warnings. A \u escape can hide any text.
if ! command -v jq >/dev/null 2>&1 || [[ "$INPUT" == *'\u'* ]]; then
  guards=(no-sudo-guard scope-guard env-source-guard sf-prod-guard commit-gate
    destructive-guard secret-guard no-claude-attribution branch-guard)
else
  [[ "$INPUT" == *sudo* ]] && guards+=(no-sudo-guard)
  [[ "$INPUT" =~ $remove ]] && guards+=(scope-guard)
  [[ "$INPUT" == *.env* ]] && guards+=(env-source-guard)
  [[ "$INPUT" =~ $salesforce ]] && guards+=(sf-prod-guard)
  [[ "$INPUT" == *commit* ]] && guards+=(commit-gate)
  [[ "$INPUT" =~ $remove || "$INPUT" =~ $git_clean || "$INPUT" == *--hard* || "$INPUT" == *777* ||
    "$INPUT" == *-delete* ]] &&
    guards+=(destructive-guard)
  [[ "$INPUT" =~ $git_add ]] && guards+=(secret-guard)
  [[ "$INPUT" =~ $authoring ]] && guards+=(no-claude-attribution)
  [[ "$INPUT" == *push* ]] && guards+=(branch-guard)
fi

for guard in "${guards[@]}"; do
  out=$(bash "$HOOKS/$guard.sh" <<<"$INPUT")
  code=$?
  [[ -n "$out" ]] && printf '%s\n' "$out"
  [[ $code -eq 2 ]] && exit 2
  [[ -n "$out" ]] && exit 0
done
exit 0

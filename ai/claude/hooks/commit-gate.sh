#!/usr/bin/env bash
# commit-gate: block `git commit` unless lint and tests passed on the exact
# working tree being committed. Replaces verify-before-commit, verify-before-done,
# test-before-commit and guard-test-required (all warn-only or broken).
#
# One script, two events (register it on both, matcher "Bash"):
#   PostToolUse: a successful lint/test command stamps a marker with a
#                fingerprint of the working tree (a git tree hash).
#   PreToolUse:  `git commit` is blocked (exit 2) unless the required markers
#                exist and still match the current fingerprint.
# A fingerprint (not an mtime or an Edit hook) means edits made by any route,
# Edit/Write or sed, invalidate the evidence, and staging alone does not.
#
# Required checks: `just lint` / `just test` when the justfile has those recipes
# (`just check` / `just ci` count as both); otherwise any test runner below.
# A run whose exit code is hidden still counts when its output proves the pass: a
# pass summary through `| tail` or before read-only git steps, or a printed exit
# code of 0 (`; echo $?`).
# `just lint && just test && git commit` in one command counts too.
# Repos with neither a justfile nor a recognisable test setup are not gated.
set -uo pipefail

INPUT=$(cat)
CMD=$(jq -r '.tool_input.command // empty' <<<"$INPUT")
[ -z "$CMD" ] && exit 0

ASSIGN='[[:alpha:]_][[:alnum:]_]*=[^[:space:];&|]+[[:blank:]]+'
UV_FLAGS='((--no-project|--isolated|--frozen|--locked|--with(=|[[:blank:]]+)[^[:space:];&|]+)[[:blank:]]+)*'
START=$'(^|[;&|\n])[[:blank:]]*'"($ASSIGN|(command|time|env)[[:blank:]]+)*"
START+='(([^[:space:];&|]*/)?heavy-run[[:blank:]]+)?'
START+="(poetry[[:blank:]]+run[[:blank:]]+|uv[[:blank:]]+run[[:blank:]]+$UV_FLAGS)?"
JUST_CI_RE="$START"'just[[:space:]]+(check|ci)([^[:alnum:]_]|$)'
JUST_LINT_RE="$START"'just[[:space:]]+lint([^[:alnum:]_]|$)'
JUST_TEST_RE="$START"'just[[:space:]]+test([^[:alnum:]_]|$)'
# Bare test runners that stamp `test`.
RUNNER_RE="$START"'(pytest|python[0-9.]*[[:space:]]+-m[[:space:]]+(pytest|unittest)|tox|(npm|yarn|pnpm|bun)[[:space:]]+(run[[:space:]]+)?test|go[[:space:]]+test|cargo[[:space:]]+test)([^[:alnum:]_]|$)'

# Every Bash call runs this hook. Stop before the git and hash work when the
# command is no commit and no check.
RUN_CMD="${CMD//2>&1/}"
[[ "$CMD" == *commit* || "$RUN_CMD" =~ $JUST_CI_RE || "$RUN_CMD" =~ $JUST_LINT_RE \
   || "$RUN_CMD" =~ $JUST_TEST_RE || "$RUN_CMD" =~ $RUNNER_RE ]] || exit 0

EVENT=$(jq -r '.hook_event_name // empty' <<<"$INPUT")
STATE="$HOME/.claude/state/commit-gate"

# Resolve the directory the command runs in: hook cwd, or a leading `cd X` (then && ; or newline).
DIR=$(jq -r '.cwd // empty' <<<"$INPUT"); [ -z "$DIR" ] && DIR=$PWD
if [[ "$CMD" =~ ^[[:space:]]*cd[[:space:]]+([^[:space:];&|]+)[[:blank:]]*(\&\&|\;|$'\n') ]]; then
  target="${BASH_REMATCH[1]//[\"\']/}"; target="${target/#\~/$HOME}"
  [[ "$target" = /* ]] || target="$DIR/$target"
  DIR="$target"
fi
if [ "$EVENT" = PreToolUse ] && [[ "$CMD" =~ (^|[;\&|[:space:]])git[[:space:]]+-C[[:space:]]+([^[:space:]]+)[[:space:]]+commit ]]; then
  target="${BASH_REMATCH[2]//[\"\']/}"; target="${target/#\~/$HOME}"
  [[ "$target" = /* ]] || target="$DIR/$target"
  DIR="$target"
fi
ROOT=$(git -C "$DIR" rev-parse --show-toplevel 2>/dev/null) || exit 0
KEY=$(printf '%s' "$ROOT" | shasum | cut -c1-12)

# Tree hash of the whole working tree (tracked + untracked, .gitignore honoured),
# built in a throwaway index so the real index is untouched. Independent of HEAD,
# so one tested tree can be split into several commits.
fingerprint() {
  # Before the first git add, Git needs a missing index path, not an empty file.
  local tmp real result
  tmp=$(mktemp -d) || return 1
  (
    export GIT_INDEX_FILE="$tmp/index"
    real=$(git -C "$ROOT" rev-parse --absolute-git-dir)/index || exit 1
    if [ -f "$real" ]; then cp "$real" "$GIT_INDEX_FILE" || exit 1; fi
    git -C "$ROOT" add -A >/dev/null 2>&1 && git -C "$ROOT" write-tree 2>/dev/null
  )
  result=$?
  rm -f "$tmp/index" "$tmp/index.lock"
  rmdir "$tmp"
  return "$result"
}

has_recipe() {
  # Capture first: under pipefail, grep -q closing the pipe early would fail the pipeline.
  local s; s=$(cd "$ROOT" && just --summary 2>/dev/null) || return 1
  grep -qxF -- "$1" <<<"${s// /$'\n'}"
}

# 0 when the exit code of the test runner in $CMD is hidden: between the runner
# and the next `&&` there is a `|` (without pipefail), a `;`, or a `||`.
# $1 is the regex (with a trailing boundary group) that finds the runner.
hidden_exit() {
  [[ "$CMD" =~ $1 ]] || return 1
  # The last char of the match is the word boundary; keep it, it may be `;` or `|`.
  local m="${BASH_REMATCH[0]}" b="${BASH_REMATCH[${#BASH_REMATCH[@]}-1]}"
  local rest="$b${CMD#*"$m"}"
  rest="${rest%%&&*}"
  # Quoted strings may hold | or ; (pytest -k "a|b"); drop them first.
  rest=$(sed -E "s/\"[^\"]*\"//g; s/'[^']*'//g" <<<"$rest")
  if [[ "$rest" == *"||"* || "$rest" == *";"* ]] || { [[ "$rest" == *"|"* ]] && ! grep -q 'pipefail' <<<"$CMD"; }; then
    proven_pass "$rest" && return 1
    return 0
  fi
  return 1
}

# The line that a runner prints for a pass.
SUMMARY_RE='(^|[^[:alnum:]_])[1-9][0-9]* passed|^OK( \(.*\))?$|^test result: ok|^(# |ℹ )fail 0$|^All checks passed!$'

# 0 when the output proves the pass that the command line hides. $1 is the text after the runner.
proven_pass() {
  local rest="$1" out
  out=$(jq -r '.tool_response.stdout // empty' <<<"$INPUT")
  # `pytest | tail -5`: the end of the output holds the summary of the runner.
  [[ "$rest" =~ ^[^\|\;]*\|[[:space:]]*tail([[:space:]]+-[^[:space:]\|\;]+|[[:space:]]+[0-9]+)*[[:space:]]*$ ]] || return 1
  grep -qE "$SUMMARY_RE" <<<"$out"
}

# 0 when the text before `git commit` runs check $1, and only `&&` and harmless steps come after it.
runs_first() {
  local pre re part last seen=1
  pre=$(sed -E "s/\"[^\"]*\"/Q/g; s/'[^']*'/Q/g; s/2>&1//g" <<<"$CMD" | tr '\n' ';' \
    | sed -E 's/(^|[;&|[:space:]])git([[:space:]]+-C[[:space:]]+[^[:space:]]+)?[[:space:]]+commit.*/\1/')
  [[ "$pre" == *"||"* ]] && return 1
  case "$1" in lint) re="$JUST_LINT_RE" ;; *) re="$JUST_TEST_RE" ;; esac
  while IFS= read -r part; do
    last="${part##*[;&|]} "
    if [[ "$last" =~ $JUST_CI_RE || "$last" =~ $re ]] || { [ "$1" = test ] && [[ "$last" =~ $RUNNER_RE ]]; }; then
      seen=0
    elif [ $seen = 0 ] && ! [[ "$part" =~ ^[[:space:]]*((git[[:space:]]+(add|status|diff|log|branch)|echo|just[[:space:]]+(lint|test)|cd)([[:space:]][^\;\&\|]*)?)?$ ]]; then
      return 1
    fi
  done < <(awk '{gsub(/&&/, "\n"); print}' <<<"$pre")
  return $seen
}

# 0 when the captured output shows a failing run, whatever the exit code was.
output_failed() {
  # Capture first: under pipefail, grep -q closing the pipe early would fail the pipeline.
  local out; out=$(jq -r '.tool_response.stdout // empty, .tool_response.stderr // empty' <<<"$INPUT")
  grep -qE '(^|[^[:alnum:]_])[1-9][0-9]* (failed|errors?)([^[:alnum:]_]|$)|^(# |ℹ )fail [1-9]|^FAILED \(|test result: FAILED|^--- FAIL' <<<"$out"
}

# 0 when each step in $1 only reads. A redirect or a `$(...)` can write, so it does not count.
read_only() {
  local step
  [[ "$1" == *'$('* || "$1" == *'`'* ]] && return 1
  # Not a pipe: under pipefail, grep -q closing it early would hide the redirect.
  grep -q '[<>]' < <(sed -E "s/\"[^\"]*\"//g; s/'[^']*'//g; s,2>[[:space:]]*/dev/null,,g" <<<"$1") && return 1
  while IFS= read -r step; do
    [[ "$step" =~ ^[[:space:]]*((git[[:space:]]+(add|status|diff|log|branch|show)|echo)([[:space:]].*)?)?$ ]] || return 1
  done < <(sed -E "s/\"[^\"]*\"/Q/g; s/'[^']*'/Q/g" <<<"$1" | tr ';&|' '\n\n\n')
}

# 0 when runner $1 ran once, `;` or a newline and only read-only steps follow it, and the output
# has a pass summary (`just test; git status; git diff`). Diff lines do not count as a summary.
then_read_only() {
  local after m
  [[ "$CMD" =~ $1 ]] || return 1
  m="${BASH_REMATCH[0]}"; after="${BASH_REMATCH[${#BASH_REMATCH[@]}-1]}${CMD#*"$m"}"
  [[ "$after" =~ $1 ]] && return 1
  [[ "$after" =~ ^[^\;\|\&$'\n'\)]*(\|[[:blank:]]*tail[[:blank:]0-9n-]*)?[\;$'\n'](.*)$ ]] || return 1
  read_only "${BASH_REMATCH[2]}" || return 1
  output_failed && return 1
  jq -r '.tool_response.stdout // empty, .tool_response.stderr // empty' <<<"$INPUT" | grep -v '^[-+ ]' | grep -E "$SUMMARY_RE" >/dev/null
}

# 0 when the last run of runner $1 is followed by `; echo $?`, that line shows 0, and only
# read-only steps come after it. Earlier runs may fail: red, edit, green in one command.
exit_shown() {
  local after="$CMD" m label found=1 out
  while [[ "$after" =~ $1 ]]; do
    m="${BASH_REMATCH[0]}"; after="${BASH_REMATCH[${#BASH_REMATCH[@]}-1]}${after#*"$m"}"; found=0
  done
  [ $found = 0 ] || return 1
  [[ "$after" =~ ^[^\;\|\&$'\n']*[\;$'\n'][[:space:]]*echo[[:space:]]+\"?([A-Za-z_:=\ -]*)\$\?\"?(.*)$ ]] || return 1
  label="${BASH_REMATCH[1]}"
  read_only "${BASH_REMATCH[2]}" || return 1
  out=$(jq -r '.tool_response.stdout // empty' <<<"$INPUT" | grep -E "^[[:space:]]*${label}[0-9]+[[:space:]]*$" | tail -1)
  [[ "$out" =~ ^[^0-9]*0[[:space:]]*$ ]]
}

# 0 when runner $1 ran in this call and passed.
passed() {
  local CMD="$RUN_CMD"
  [[ "$CMD" =~ $1 ]] || return 1
  # A fallback can succeed without ever starting the runner.
  local before="${CMD%%"${BASH_REMATCH[0]}"*}${BASH_REMATCH[1]}"
  [[ "$before" == *"||"* ]] && return 1
  { exit_shown "$1" || then_read_only "$1"; } && return 0
  ! output_failed && ! hidden_exit "$1"
}

stamp() { mkdir -p "$STATE" && fingerprint >"$STATE/$KEY-$1"; }

case "$EVENT" in
PostToolUse)
  # Only successful runs reach PostToolUse; skip interrupted ones defensively.
  [ "$(jq -r '.tool_response.interrupted // false' <<<"$INPUT")" = "true" ] && exit 0
  passed "$JUST_CI_RE" && { stamp lint; stamp test; }
  passed "$JUST_LINT_RE" && stamp lint
  passed "$JUST_TEST_RE" && stamp test
  passed "$RUNNER_RE" && stamp test
  exit 0
  ;;
PreToolUse)
  grep -qE '(^|[;&|[:space:]])git([[:space:]]+-C[[:space:]]+[^[:space:]]+)?[[:space:]]+commit\b' <<<"$CMD" || exit 0
  # Fixups that change no code (message rewording) need no fresh evidence.
  grep -qE 'commit[[:space:]].*--amend[[:space:]].*--only' <<<"$CMD" && exit 0
  if [[ "$CMD" == *--allow-empty* ]] && git -C "$ROOT" diff --cached --quiet && git -C "$ROOT" diff --quiet; then
    exit 0
  fi

  need=()
  if [ -f "$ROOT/justfile" ] || [ -f "$ROOT/Justfile" ]; then
    has_recipe lint && need+=(lint)
    has_recipe test && need+=(test)
  elif [ -f "$ROOT/pyproject.toml" ] || [ -f "$ROOT/pytest.ini" ] || [ -f "$ROOT/go.mod" ] \
       || [ -f "$ROOT/Cargo.toml" ] || { [ -f "$ROOT/package.json" ] && grep -q '"test"' "$ROOT/package.json"; }; then
    need+=(test)
  fi
  [ ${#need[@]} -eq 0 ] && exit 0

  now=$(fingerprint) missing=()
  for n in "${need[@]}"; do
    [[ -n "$now" && "$(cat "$STATE/$KEY-$n" 2>/dev/null)" = "$now" ]] || runs_first "$n" || missing+=("$n")
  done
  [ ${#missing[@]} -eq 0 ] && exit 0

  {
    echo "BLOCKED by commit-gate: no passing ${missing[*]} for the current working tree of $ROOT."
    echo "Run them (e.g. 'just ${missing[0]}') with nothing after them that hides the exit code, then commit. Any edit after a run invalidates it."
    echo "If they cannot run here (missing services, known-red suite), stop and ask the user instead of retrying."
  } >&2
  exit 2
  ;;
esac
exit 0

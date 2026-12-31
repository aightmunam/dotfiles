#!/usr/bin/env bash
# Drift check: confirm the cross-tool config actually reaches each agent.
# Run via `make verify-ai`.
set -uo pipefail
failed=0
ai=$(dirname "${BASH_SOURCE[0]}")

echo "== instruction + skills symlinks =="
for l in "$HOME/.claude/AGENTS.md" "$HOME/.gemini/GEMINI.md" "$HOME/.codex/AGENTS.md"; do
  if [[ "$l" -ef "$ai/AGENTS.md" ]]; then
    echo "  OK   $l"
  else
    echo "  Missing or incorrect instructions: $l"
    failed=1
  fi
  skills="${l%/*}/skills"
  if [[ ! -d "$skills" ]]; then
    echo "  Missing directory: $skills"
    failed=1
    continue
  fi
  for skill in "$ai"/skills/*/SKILL.md; do
    [[ -f "$skill" ]] || continue
    if [[ ! "$skills/${skill#"$ai"/skills/}" -ef "$skill" ]]; then
      echo "  Missing or incorrect skill in $skills: $skill"
      failed=1
    fi
  done
done

echo "== MCP servers per tool (should match ai/mcp/servers.json) =="
want="$(jq -r '.servers | keys[]' "$ai/mcp/servers.json")" || failed=1
echo "  expected: ${want:-none}"
for t in claude gemini codex; do
  if command -v "$t" >/dev/null 2>&1; then
    echo "  $t:"
    if ! listing=$("$t" mcp list 2>/dev/null); then
      echo "    mcp list failed" >&2
      failed=1
      continue
    fi
    printf '%s\n' "$listing" | sed 's/^/    /'
    while IFS= read -r name; do
      [ -n "$name" ] || continue
      if ! awk -v name="$name" '
        { sub(/^[[:space:]]*/, ""); sub(/^[^[:alnum:]_.-]+[[:space:]]+/, "") }
        $1 == name || $1 == name ":" { found=1 }
        END { exit !found }
      ' <<<"$listing"; then
        echo "    missing: $name" >&2
        failed=1
      fi
    done <<<"$want"
  else
    echo "  $t: not installed"
  fi
done

echo "== memory hooks =="
check_rc=0
rig mem install --check || check_rc=$?
status_rc=0
rig mem status || status_rc=$?
if (( check_rc != 0 )); then exit "$check_rc"; fi
if (( status_rc != 0 )); then exit "$status_rc"; fi
exit "$failed"

#!/usr/bin/env bash
#
# Install the Claude Code hooks that are NOT versioned in this repo because they
# come from upstream sources. Custom, user-authored hooks live in claude/hooks/
# and ARE tracked. This script restores everything else into ~/.claude/hooks/,
# which settings.json (versioned) references by path:
#   - tool-managed hooks (herdr) that their own tools create/overwrite
#   - upstream safety hooks from yurukusa/claude-code-hooks (pinned)
#   - upstream safety hooks from yurukusa/cc-safe-setup      (pinned)
#
# Upstream hooks are plain shell scripts (they read hook JSON via jq/python3/node),
# so they are fetched as raw files rather than through the interactive installer,
# keeping this non-interactive and leaving our versioned settings.json authoritative.
#
# Idempotent. Run standalone or via `make install`. Bump the *_REF pins to update.
# claude/hooks/bash-guards.sh starts these guards only on trigger text. After a
# bump, check that its triggers still cover all that each guard blocks.
set -uo pipefail

ok()   { echo "   ✓ $1"; }
skip() { echo "   • $1"; }
warn() { echo "   ⚠️  $1"; }

# Real failures (install/fetch errors, not benign skips) bump this; the script
# exits non-zero when it is set so `make post-install`'s `|| warn` surfaces it.
fail_total=0

dest="$HOME/.claude/hooks"
mkdir -p "$dest"
echo "==> Claude hooks -> $dest"

# --- tool-managed hooks -----------------------------------------------------
echo "-> herdr hook (herdr integration install claude)"
if ! command -v herdr >/dev/null 2>&1; then
  skip "herdr not on PATH — run 'make build' first, then re-run"
elif herdr integration install claude >/dev/null 2>&1; then
  ok "installed/updated"
else
  warn "herdr integration install failed — run: herdr integration install claude"; fail_total=$((fail_total + 1))
fi

# --- helper: fetch a list of hook files from a raw base URL -----------------
fetch_hooks() {
  local label="$1" base="$2"; shift 2
  local total=$#
  echo "-> $label ($total hooks)"
  if ! command -v curl >/dev/null 2>&1; then warn "curl not found — skipped"; fail_total=$((fail_total + total)); return 0; fi
  local h got=0 fails=()
  for h in "$@"; do
    if curl -fsSL "$base/$h" -o "$dest/$h.tmp" 2>/dev/null &&
       chmod +x "$dest/$h.tmp" && mv "$dest/$h.tmp" "$dest/$h"; then
      got=$((got + 1))
    else
      rm -f "$dest/$h.tmp" 2>/dev/null; fails+=("$h")
    fi
  done
  if [ "${#fails[@]}" -eq 0 ]; then
    ok "$got/$total fetched"
  else
    warn "$got/$total fetched — failed: ${fails[*]}"; fail_total=$((fail_total + ${#fails[@]}))
  fi
}

# --- yurukusa/claude-code-hooks (pinned) ------------------------------------
CCH_REF="4e62261f5036a0b166aba65c502258710d5f8322"
fetch_hooks "yurukusa/claude-code-hooks @ ${CCH_REF:0:7}" \
  "https://raw.githubusercontent.com/yurukusa/claude-code-hooks/${CCH_REF}/hooks" \
  secret-guard.sh

# --- yurukusa/cc-safe-setup (pinned, examples/) -----------------------------
CCS_REF="07f676f8960cffca8e16767e1b1c90ef813905e9"
fetch_hooks "yurukusa/cc-safe-setup @ ${CCS_REF:0:7}" \
  "https://raw.githubusercontent.com/yurukusa/cc-safe-setup/${CCS_REF}/examples" \
  env-source-guard.sh no-sudo-guard.sh

if [ "$fail_total" -ne 0 ]; then
  echo "==> hooks: $fail_total item(s) failed — see warnings above; re-run: bash ai/install-hooks.sh" >&2
  exit 1
fi
echo "==> hooks done."

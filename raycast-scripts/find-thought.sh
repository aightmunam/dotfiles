#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Find Thought
# @raycast.mode fullOutput

# Optional parameters:
# @raycast.icon :brain:
# @raycast.argument1 { "type": "text", "placeholder": "search query", "optional": true }
# @raycast.packageName Thoughts

# Documentation:
# @raycast.description Fuzzy search ~/thoughts notes
# @raycast.author Munam Mubashir

query="${1:-}"
thoughts_repo="$HOME/thoughts"

if [[ ! -d "$thoughts_repo" ]]; then
  echo "No thoughts repository found at $thoughts_repo"
  exit 1
fi

echo "Searching thoughts for: ${query:-'(all files)'}"
echo "---"

if [[ -n "$query" ]]; then
  results=$(rg --files-with-matches --no-messages "$query" "$thoughts_repo" 2>/dev/null | head -15)
else
  results=$(find "$thoughts_repo" -type f -name "*.md" -not -path "*/\.*" -print0 2>/dev/null | \
    xargs -0 ls -t 2>/dev/null | head -15)
fi

if [[ -z "$results" ]]; then
  echo "No thoughts found"
  exit 0
fi

echo "$results" | while read -r file; do
  relpath="${file#$thoughts_repo/}"
  title=$(grep -m1 -E "^#|^[A-Za-z]" "$file" 2>/dev/null | head -1 | sed 's/^#* *//')
  if [[ -n "$title" ]]; then
    echo "$relpath  ->  $title"
  else
    echo "$relpath"
  fi
done

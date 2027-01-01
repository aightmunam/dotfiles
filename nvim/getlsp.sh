#!/usr/bin/env bash

GHAPI="https://api.github.com"
REPO="neovim/nvim-lspconfig"

API_URL="$GHAPI/repos/$REPO/contents/lsp"

TMP_JSON="/tmp/nvim_lspconfig_lsp_files.json"

curl -s "$API_URL" -o "$TMP_JSON"

if [ ! -s "$TMP_JSON" ]; then
  echo "Failed to fetch file from api."
  exit 1
fi

NAMES=$(jq -r '.[] | select(.type == "file") | .name' "$TMP_JSON")

SELECTED=$(echo "$NAMES" | fzf --prompt="Select LSP config: " --height=~80% --layout=reverse --border --exit-0)

if [ -z "$SELECTED" ]; then
  echo "No client selected."
  exit 0
fi

URL=$(jq -r --arg name "$SELECTED" '.[] | select(.name == $name) | .download_url' "$TMP_JSON")

if [ -z "$URL" ]; then
  echo "Failed to find download URL for $SELECTED"
  exit 1
fi

DEST_PATH="lsp/$SELECTED"

if [ -f "$DEST_PATH" ]; then
  read -r -n 1 -p "File '$DEST_PATH' already exists. Overwrite? (y/N) " REPLY
  echo

  if [[ "$REPLY" != [yY] ]]; then
    echo "Operation cancelled."
    exit 0
  fi
fi

echo "Downloading $SELECTED..."

# A failed download must not replace the existing file.
if curl -fSL "$URL" -o "$DEST_PATH.tmp" && mv "$DEST_PATH.tmp" "$DEST_PATH"; then
  echo "Saved as $SELECTED"
else
  rm -f "$DEST_PATH.tmp"
  echo "Failed to download $SELECTED"
  exit 1
fi

#!/usr/bin/env bash
set -euo pipefail
script=$(mktemp)
trap 'rm -f "$script"' EXIT

{
  cat <<'LUA'
local keys, closed = {}, {}
local function noop() end
local omniwm = {
    keymap = { set = function(key, action) keys[key] = action end, mode = noop },
    cmd = setmetatable({}, { __index = function() return noop end }),
    dispatch = function(target, action, id)
        if target == "window" and action == "close" then table.insert(closed, id) end
    end,
}
LUA
  cat omniwm/init.luau
  cat <<'LUA'
local windows = { { id = "a" }, { id = "b" } }
for _, key in { "Option+Shift+Q", "Delete" } do
    table.clear(closed)
    keys[key]({ workspaceWindows = windows })
    assert(#closed == 0, key .. " closed " .. #closed .. " windows without focus")
    keys[key]({ workspaceWindows = windows, windowId = "a" })
    assert(#closed == 1 and closed[1] == "b")
end
LUA
} > "$script"
luau "$script"

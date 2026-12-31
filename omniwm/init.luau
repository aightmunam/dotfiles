--!strict
-- AeroSpace [mode.main.binding] and [mode.service.binding], ported to OmniWM.
-- Shortcuts here override any OmniWM default that uses the same chord.
-- OmniWM defaults on other chords stay active (Option+Arrows focus,
-- Control+Option+Space palette, Option+` quake terminal, and so on).

local wm = omniwm
local cmd = wm.cmd
local bind = wm.keymap.set

-- Focus and move: alt-hjkl, alt-shift-hjkl
type Dir = "left" | "down" | "up" | "right"
local dirs: { [string]: Dir } = { H = "left", J = "down", K = "up", L = "right" }
for key, dir in dirs do
	bind("Option+" .. key, cmd.focus(dir))
	bind("Option+Shift+" .. key, cmd.move(dir))
end

-- join-with: alt-shift-arrows.
-- OmniWM `move` already joins/extracts in Dwindle, so this matches alt-shift-hjkl.
local arrows: { [string]: Dir } = { ["Left Arrow"] = "left", ["Down Arrow"] = "down", ["Up Arrow"] = "up", ["Right Arrow"] = "right" }
for key, dir in arrows do
	bind("Option+Shift+" .. key, cmd.move(dir))
end

-- Layout
bind("Option+Control+Shift+F", cmd.toggleFullscreen()) -- fullscreen
bind("Option+Control+F", cmd.toggleFocusedWindowFloating()) -- layout floating tiling
bind("Option+Slash", cmd.toggleSplit()) -- layout tiles horizontal vertical
bind("Option+Comma", cmd.toggleColumnTabbed()) -- layout accordion (Niri workspaces only)
bind("Option+Shift+Minus", cmd.resizeFocused("shrink")) -- resize smart -50
bind("Option+Shift+Equal", cmd.resizeFocused("grow")) -- resize smart +50

-- Close
bind("Option+X", cmd.closeFocusedWindow())

local function closeOthers(ctx: ConfigContext)
	if not ctx.windowId then
		return
	end
	for _, window in ctx.workspaceWindows or {} do
		if window.id ~= ctx.windowId then
			wm.dispatch("window", "close", window.id)
		end
	end
end
bind("Option+Shift+Q", closeOthers, { reads = { "workspaceWindows" } })

-- Workspaces. Named AeroSpace workspaces map to numbers (see settings.luau).
local workspaces: { [string]: number } = {
	["1"] = 1, ["2"] = 2, ["3"] = 3, ["4"] = 4, ["5"] = 5,
	C = 6, -- Code
	B = 7, -- Browser
	S = 8, -- Slack
	M = 9, -- Mail
	P = 11, -- Music (Spotify, YouTube Music)
	T = 12, -- Terminal (Herdr, editors, terminals)
}
for key, n in workspaces do
	bind("Option+" .. key, cmd.switchWorkspace(n))
	-- AeroSpace: move-node-to-workspace N --focus-follows-window
	-- (AeroSpace had no alt-shift-5; this adds it.)
	bind("Option+Shift+" .. key, function()
		wm.dispatch(cmd.moveToWorkspace(n))
		wm.dispatch(cmd.switchWorkspace(n))
	end)
end

bind("Option+Tab", cmd.switchWorkspace("back-and-forth")) -- workspace-back-and-forth

-- Jump to one app, wherever its window is.
--   App not focused: focus its most recently used window (any workspace).
--   App already focused: go back to the window you came from.
--   App has no window: launch it.
local function jumpTo(bundleId: string)
	return function(ctx: ConfigContext)
		local bestId: string? = nil
		local bestRank = math.huge
		for _, row in ctx.windows or {} do
			local rank = row.focusRank or (math.huge - 1)
			if row.bundleId == bundleId and rank < bestRank then
				bestId, bestRank = row.id, rank
			end
		end
		if bestId == nil then
			wm.openApp(bundleId)
		elseif bestId == ctx.windowId then
			wm.dispatch(cmd.focus("previous"))
		else
			wm.dispatch("window", "focus", bestId)
		end
	end
end
bind("Option+A", jumpTo("com.t3tools.t3code"), { reads = { "windows" } }) -- AI: T3 Code
bind("Option+D", jumpTo("dev.herdr.app"), { reads = { "windows" } }) -- herDr

-- Media keys that work from any app.
bind("Control+Option+P", cmd.mediaPlayPause())
bind("Control+Option+N", cmd.mediaNext())
bind("Control+Option+B", cmd.mediaPrevious())

-- move-workspace-to-monitor --wrap-around next.
-- OmniWM moves by direction and has no wrap-around. Two displays side by side
-- work if the second one is on the right.
bind("Option+Shift+Tab", function(ctx: ConfigContext)
	if ctx.workspace then
		wm.dispatch("workspace", "move-to-monitor", ctx.workspace, "right", { force = true })
	end
end)

-- Service mode: alt-shift-semicolon, then one key. Escape leaves the mode.
-- AeroSpace esc = reload-config: OmniWM reloads on save, so Escape only exits.
local service = wm.keymap.mode("service", { oneShot = true })
bind("Option+Shift+Semicolon", service)
bind("R", cmd.balanceSizes(), { mode = "service" }) -- flatten-workspace-tree (closest match)
bind("F", cmd.toggleFocusedWindowFloating(), { mode = "service" })
bind("Delete", closeOthers, { mode = "service", reads = { "workspaceWindows" } })

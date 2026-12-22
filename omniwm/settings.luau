--!strict
-- OmniWM settings, first ported from the old AeroSpace config.
-- Linked to ~/.config/omniwm by home-manager/modules/darwin.nix.
--
-- OmniWM workspace names must be positive integers, so the AeroSpace named
-- workspaces become numbers with a display name:
--   Code = 6, Browser = 7, Slack = 8, Mail = 9, Music = 11, Terminal = 12
-- The Option+C/B/S/M/P/T shortcuts in init.luau target those numbers.

local settings: OmniWMSettings = {
	general = {
		-- AeroSpace 'tiles' is an i3-style tree. Dwindle (BSP) is the closest match.
		-- Option+Shift+L is unbound here; run "Toggle Workspace Layout" from the
		-- command palette (Control+Option+Space) to try Niri scrolling on a workspace.
		defaultLayoutType = "dwindle",
		-- Press Option+S on Slack again to go back where you were.
		workspaceAutoBackAndForth = true,
		-- Lets omniwmctl talk to OmniWM (scripts, debugging).
		ipcEnabled = true,
		animationsEnabled = false,
	},

	-- AeroSpace: on-focus-changed = "move-mouse window-lazy-center"
	focus = {
		moveMouseToFocusedWindow = true,
		crossesMonitorAtEdge = true,
	},

	-- AeroSpace: inner 10, outer 10 on every edge
	gaps = {
		size = 10,
		outer = { left = 10, right = 10, top = 10, bottom = 10 },
	},

	-- Replaces the JankyBorders `borders` call in after-startup-command.
	-- Floating windows get their own colour so you can tell them apart.
	borders = {
		enabled = true,
		width = 5,
		color = { red = 225 / 255, green = 227 / 255, blue = 228 / 255, alpha = 1 }, -- #e1e3e4
		floatingColor = { red = 138 / 255, green = 173 / 255, blue = 244 / 255, alpha = 1 }, -- #8aadf4
	},

	-- Two ways of working:
	--   MacBook alone: every workspace shows on the MacBook. A workspace whose
	--     display is missing moves to the nearest connected display.
	--   MacBook + monitor: the monitor holds focus work (Code, Browser,
	--     3, 4). The MacBook holds chat and background apps (Slack, Mail, Music,
	--     1, 2, 5). Option+S then opens Slack without covering your code.
	-- Ranking the built-in display first makes it Main and the monitor Secondary,
	-- wherever the macOS menu bar sits.
	monitors = {
		ranking = {
			{ name = "Built-in Retina Display", displayUUID = "37D8832A-2D66-02CA-B9F7-8F30A301B230" },
		},
	},

	-- Monitor: "main" is the MacBook, "secondary" the external monitor (see monitors.ranking).
	workspaces = {
		{ id = "E21D6F7C-4EFF-4F70-97ED-E72710945E53", name = "1", layoutType = "default", monitorAssignment = { type = "main" } },
		{ id = "0811B451-D9AB-467E-984F-441A7832737A", name = "2", layoutType = "default", monitorAssignment = { type = "main" } },
		{ id = "6335EBBA-6E7F-4199-9C59-CBD992ACD66A", name = "3", layoutType = "default", monitorAssignment = { type = "secondary" } },
		{ id = "B7E9D064-8A39-4ADF-BD0C-31C3905AFEB5", name = "4", layoutType = "default", monitorAssignment = { type = "secondary" } },
		{ id = "2D43D5CC-487D-47AB-9FBE-C246EA6F5558", name = "5", layoutType = "default", monitorAssignment = { type = "main" } },
		{ id = "FD2EBF76-406C-4AF4-8656-FB75A895C5AD", name = "6", displayName = "Code", layoutType = "default", monitorAssignment = { type = "secondary" } },
		{ id = "4FE5FF33-625E-41FC-BBB0-EDE25701A73F", name = "7", displayName = "Browser", layoutType = "default", monitorAssignment = { type = "secondary" } },
		{ id = "E14A4950-039A-4729-B91E-2F9064B7D5B5", name = "8", displayName = "Slack", layoutType = "default", monitorAssignment = { type = "main" } },
		{ id = "2C83F19A-A9AD-400B-BD5F-C60542369F9F", name = "9", displayName = "Mail", layoutType = "default", monitorAssignment = { type = "main" } },
		{ id = "9C1E5B7A-3D42-4F8E-A6B1-7E2C0D9F4A13", name = "11", displayName = "Music", layoutType = "default", monitorAssignment = { type = "main" } },
		{ id = "D1544D78-D56B-4C2D-A031-681E4B94EDB2", name = "12", displayName = "Terminal", layoutType = "default", monitorAssignment = { type = "secondary" } },
	},

	-- AeroSpace [[on-window-detected]] rules.
	appRules = {
		{ bundleId = "com.apple.finder", layout = "float" },
		{ bundleId = "us.zoom.xos", layout = "float" },
		{ bundleId = "com.surfshark.vpnclient.macos.direct", layout = "float" },
		{ bundleId = "com.apple.mail", assignToWorkspace = "9", assignToWorkspaceForAllWindows = true },

		-- Code (6): T3 Code alone.
		{ bundleId = "com.t3tools.t3code", assignToWorkspace = "6", assignToWorkspaceForAllWindows = true },

		-- Terminal (12): Herdr, its web UI (a Helium web app), editors, terminals.
		-- The web app rule sits above the Helium rule so it does not land on Browser.
		{ bundleId = "dev.herdr.app", assignToWorkspace = "12", assignToWorkspaceForAllWindows = true },
		{ bundleId = "net.imput.helium.app.limaepdifknlnnbdhbibdligigehmilp", assignToWorkspace = "12", assignToWorkspaceForAllWindows = true },
		{ bundleId = "dev.zed.Zed", assignToWorkspace = "12", assignToWorkspaceForAllWindows = true },
		{ bundleId = "com.googlecode.iterm2", assignToWorkspace = "12", assignToWorkspaceForAllWindows = true },
		{ bundleId = "com.github.wez.wezterm", assignToWorkspace = "12", assignToWorkspaceForAllWindows = true },

		-- Browser (7)
		{ bundleId = "com.google.Chrome", assignToWorkspace = "7", assignToWorkspaceForAllWindows = true },
		{ bundleId = "net.imput.helium", assignToWorkspace = "7", assignToWorkspaceForAllWindows = true },

		{ bundleId = "com.tinyspeck.slackmacgap", assignToWorkspace = "8", assignToWorkspaceForAllWindows = true },

		-- Music (11): Spotify and the YouTube Music web app (Brave).
		{ bundleId = "com.spotify.client", assignToWorkspace = "11", assignToWorkspaceForAllWindows = true },
		{ bundleId = "com.brave.Browser.app.cinhimbnkkaeohfgghhklpknlkffjgod", assignToWorkspace = "11", assignToWorkspaceForAllWindows = true },
	},
	windowSwitcher = {
		enabled = true,
	},
	statusBar = {
		enabled = false,
	},
	island = {
		enabled = true,
	},
	workspaceBar = {
		enabled = false,
	},
}

return settings

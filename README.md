# dotfiles

My macOS and Linux setup: zsh, git, tmux, Neovim, WezTerm, OmniWM, herdr, and
one shared config for Claude Code, Gemini CLI, and Codex CLI. Nix and
home-manager install the packages and link the config files into `$HOME`.

## Set up a new machine

1. Install `git`, `make`, `curl`, and `xz`. On macOS, run
   `xcode-select --install` and install [Homebrew](https://brew.sh).
2. Load your GitHub SSH key.
3. Clone and install:

   ```sh
   git clone https://github.com/aightmunam/dotfiles.git ~/dotfiles
   cd ~/dotfiles
   make install
   ```

   If `nix` is not found, open a new shell and run `make install` again.
4. Fill in `~/.zshenv.local` with your secrets, then run `exec zsh`.
5. Install Claude Code and start it once. It installs its own plugins.
6. On Linux, install WezTerm from your distro. The Nix build cannot find the GPU drivers.

To check the AI tools, run `make verify-ai`.

## Change something

Most config files are links, so an edit in this repo applies at once.

| To change | Edit | Then run |
|---|---|---|
| Packages or links | `home-manager/modules/` | `make build` |
| Skills | `ai/skills/` | `bash ai/generate.sh` |
| MCP servers | `ai/mcp/servers.json` | `bash ai/generate.sh` |
| Instructions for all AI tools | `ai/AGENTS.md` | nothing |
| Claude Code settings on this machine | `~/.claude/settings.json` (a copy, not a link) | `rig mem install` adds the memory hooks |
| herdr version | the tag in `home-manager/flake.nix` | `nix flake update herdr` in `home-manager/`, then `make build` |
| Upstream Claude hooks | `CCH_REF` or `CCS_REF` in `ai/install-hooks.sh` | `bash ai/install-hooks.sh` |

To test the AI tooling, run `uvx pytest -q ai/tests`.
Run `bash ai/generate.sh` to refresh the Git hooks. The commit hook uses
Complexipy to block new or worsened scores above 15 in staged Python changes.
Run `uvx pre-commit run complexipy` to check staged changes by hand.

CI runs ruff, mypy, shellcheck, a slop check, file hygiene checks, and complexity
checks for Python, Lua and shell on each pull request. It runs selene only when a
`.lua` file or the selene setup changes. These are hooks in `.pre-commit-config.yaml`.
Run one with `uvx pre-commit run <id> --all-files`. `complexipy` compares with `HEAD`,
so run it before you commit. `complexity-shell` needs
[shellmetrics](https://github.com/shellspec/shellmetrics) on your PATH, and `selene` needs
[selene](https://github.com/Kampfkarren/selene).
CI also runs `ai/tests` and scans the git history for secrets. It skips 16 `plan-lint`
tests, which need a local Grimoire install, so run the suite locally after you change
`ai/bin/plan-lint`.

## Keep private things out

This repo is public. Git ignores these files:

- `~/.zshenv.local` holds secrets. Refer to them as `${VAR}` in other config.
- `~/.zshrc.local` and `~/.gitconfig.local` hold overrides for one machine.
- `ai/local/` holds work names. Copy it from `ai/local.example/`, then run `bash ai/generate.sh`.

Git hooks block a commit or a push that matches a regex in
`ai/local/private-terms.txt`. They also block when that list is empty or missing.

The `t3-code` MCP server works only while T3 Code runs on the same machine. Log in once per tool:
`claude mcp login t3-code`, `codex mcp login t3-code`, and `/mcp auth t3-code` in Gemini.

Add a work MCP server with `claude mcp add`, not in `ai/mcp/servers.json`.

# Answer key: the repo after a complete Claude Code → Antigravity migration

Copy `answer-key/AGENTS.md` and `answer-key/.agents/` into the repo root if your own migration got stuck.

The migration skill also creates a plugin at `~/.gemini/config/plugins/migrated-settings/` with:
- `mcp_config.json`: the servers from `.mcp.json` and `~/.claude.json` (servers with `${VAR}` become plugin variables)
- `rules/claude.md`: your `~/.claude/CLAUDE.md`, `trigger: always_on`
- `skills/` and `agents/`: your personal `~/.claude/commands`, `skills` and `agents`

`permissions.md` lists the permission rules that replace `.claude/settings.json` → `permissions`.
`global/mcp_config.json` shows `kyc-vault` in `~/.gemini/config/mcp_config.json` for the OAuth lab.

Your `.claude/` folder and `~/.claude/` files are never changed by the migration.

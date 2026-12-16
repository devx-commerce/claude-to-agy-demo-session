# Personal Claude Code settings (sample)

Antigravity's migration imports your **personal** Claude Code setup automatically:
`~/.claude/CLAUDE.md`, `~/.claude/commands/`, `~/.claude/skills/`, `~/.claude/agents/` and the MCP servers in `~/.claude.json`.

If you already use Claude Code, your own files are imported. Nothing here is required.
If you have no personal setup and want to see it migrate, add these samples **without overwriting anything you have**:

```bash
mkdir -p ~/.claude/commands
[ -f ~/.claude/CLAUDE.md ] || cp claude-user-settings/CLAUDE.md ~/.claude/CLAUDE.md
[ -f ~/.claude/commands/standup.md ] || cp claude-user-settings/commands/standup.md ~/.claude/commands/standup.md
claude mcp add --scope user time -- uvx mcp-server-time --local-timezone=Asia/Kolkata   # optional, needs Claude Code
```

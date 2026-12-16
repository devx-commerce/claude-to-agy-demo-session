# Permission rules that replace `.claude/settings.json` → `permissions`

Claude Code: `Bash(prefix:*)` and `Read(path)`. Antigravity: `command(prefix)`, `read_file(path)`, `mcp(server/tool)`.
Priority is **Deny > Ask > Allow**, layered on top of your permission preset.

| Claude Code | Antigravity | List |
|---|---|---|
| `Bash(python -m unittest:*)` | `command(python -m unittest)` | Allow |
| `Bash(git diff:*)` | `command(git diff)` | Allow |
| `Bash(git log:*)` | `command(git log)` | Allow |
| `Bash(curl -X DELETE:*)` | `command(curl -X DELETE)` | Deny |
| `Read(./.env)`, `Read(./.env.*)`, `Read(./secrets/**)`, `Read(**/*.pem)`, `Read(./audit.log.jsonl)` | The `read_file` hook in `.agents/hooks.json` (works with relative paths). File rules need absolute paths, e.g. `read_file(/Users/<you>/loan-origination-service/secrets)` | Deny |
| `allowed-tools: Bash(git diff:*)` in a command | Same allow rule as above | Allow |

Where: the App's permission settings (allow, ask and deny lists). For the CLI and headless runs: `~/.gemini/antigravity-cli/settings.json`

```json
{"permissions": {"allow": ["command(python -m unittest)", "command(git diff)", "command(git log)"],
                 "deny": ["command(curl -X DELETE)"]}}
```

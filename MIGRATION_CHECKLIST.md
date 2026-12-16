# Claude Code → Antigravity migration checklist (25 items)

Tick each row after you check it in Antigravity.
**Auto** = the built-in `/migrate-agent-settings` skill imports it (documented). **Agent** = you ask the agent to do it (Lab 1.2).
Project-level `.claude/` items aren't in the documented import, so they're marked Agent; if the skill offers them, review and accept.

| # | Claude Code item | Type | Where it should land in Antigravity | How | Done |
|---|---|---|---|---|---|
| 1 | `CLAUDE.md` | Project memory | `AGENTS.md` (Antigravity reads `AGENTS.md`/`GEMINI.md`, not `CLAUDE.md`). Drop Claude-only lines (`/compact`, Shift+Tab) | Agent | ☐ |
| 2 | `@docs/architecture.md` in `CLAUDE.md` | Import syntax | Plain reference: "See docs/architecture.md". `@` imports aren't expanded | Agent | ☐ |
| 3 | `lending/CLAUDE.md` | Nested memory | `.agents/rules/islamic-finance.md`, `trigger: glob`, `globs: "**/lending/murabaha.py"` (rules folder is flat) | Agent | ☐ |
| 4 | `CLAUDE.local.md` | Personal project notes | `.agents/rules/local-notes.md` (`always_on`) and add it to `.gitignore` | Agent | ☐ |
| 5 | `.claude/rules/00-security-baseline.md` | Always-loaded rule | `.agents/rules/00-security-baseline.md`, `trigger: always_on` | Agent | ☐ |
| 6 | `.claude/rules/python-service-style.md` | Path-scoped rule (`paths:`) | `trigger: glob`, `globs: "**/lending/**/*.py, **/api/**/*.py"` | Agent | ☐ |
| 7 | `.claude/rules/naming-conventions.md` | Rule with no frontmatter | Add `trigger: always_on`. A rule with no frontmatter is silently ignored | Agent | ☐ |
| 8 | `.claude/commands/write-tests.md` | Command with `$ARGUMENTS` | Skill `.agents/skills/write-tests/SKILL.md`; `$ARGUMENTS` becomes "the file or function the user names" | Agent | ☐ |
| 9 | `.claude/commands/review-pr.md` | Command with `!` bash + `allowed-tools` | Skill; `!`git diff --stat`` becomes an instruction to run it; `allowed-tools` becomes a permission rule | Agent | ☐ |
| 10 | `.claude/commands/release-notes.md` | Command | Skill `release-notes` | Agent | ☐ |
| 11 | `.claude/commands/release-checklist.md` | Command | Skill `release-checklist` | Agent | ☐ |
| 12 | `.claude/skills/money-and-rounding/` | Skill | `.agents/skills/money-and-rounding/` (same `SKILL.md` format) | Agent | ☐ |
| 13 | `.claude/skills/start-local-stack/` | Skill | `.agents/skills/start-local-stack/` | Agent | ☐ |
| 14 | `.claude/agents/code-reviewer.md` | Subagent | `.agents/agents/code-reviewer.md`: tools mapped (`Read, Grep, Glob` → `read_file`, `Bash` → `run_command`), `subagent: true`, `mainAgent: false`; `model`/`color` dropped | Agent | ☐ |
| 15 | `.claude/agents/compliance-auditor.md` | Subagent | `.agents/agents/compliance-auditor.md`, same mapping | Agent | ☐ |
| 16 | `.claude/settings.json` → `hooks` + `.claude/hooks/*.py` | Hooks | `.agents/hooks.json`; matchers `Bash` → `run_command`, `Read` → `read_file`, `Edit/Write` → `edit_file/write_file`; scripts print `{"decision": "deny"}` and **exit 0** (exit 2 does nothing: non-zero exits are ignored) | Agent | ☐ |
| 17 | `.claude/settings.json` → `permissions` | Allow / deny lists | Antigravity permission rules: `command(python -m unittest)`, `command(git diff)` allow; `command(curl -X DELETE)` deny; secret files covered by the `read_file` hook | Agent | ☐ |
| 18 | `.mcp.json` → `loan-api` | HTTP MCP | MCP config with `serverUrl`; then `enabledTools` read-only list (Lab 4) | Auto | ☐ |
| 19 | `.mcp.json` → `repo-docs` | stdio MCP | Same `command` / `args` | Auto | ☐ |
| 20 | `.mcp.json` → `kyc-vault` | HTTP MCP with OAuth | Plugin MCP; moved to `~/.gemini/config/mcp_config.json` in Lab 4 | Auto | ☐ |
| 21 | `.mcp.json` → `github` / `los-postgres` | MCP with `${VAR}` | Plugin **variables**; plugin starts **disabled** until you fill them in | Auto | ☐ |
| 22 | `.mcp.json` → `credit-bureau-sandbox` | **SSE** MCP | Not supported. Use Streamable HTTP or bridge with `npx -y mcp-remote <url>` | Flagged | ☐ |
| 23 | `~/.claude/CLAUDE.md` | Personal memory | Plugin `rules/claude.md`, `trigger: always_on` | Auto | ☐ |
| 24 | `~/.claude/commands`, `skills`, `agents`; `~/.claude.json` MCP | Personal items | Plugin `skills/`, `agents/`, `mcp_config.json` | Auto | ☐ |
| 25 | `.github/workflows/claude-review.yml` | Headless `claude -p` | `agy -p "..." --output-format json`; pre-grant commands in `~/.gemini/antigravity-cli/settings.json` | Agent | ☐ |

**After migrating MCP, it still won't run until:**
1. Your admin has turned **MCP servers** on and added the server to **Allowed server configuration** (Gemini Enterprise console).
2. The `migrated-settings` plugin is **enabled** in **Customizations > Installed** (it starts disabled if a server needs a token).
3. You approve the first tool call (MCP tools default to **Ask**).

**Claude Code plugins** (`~/.claude/plugins/`): import them with `agy plugin import claude` (user-scope installs only), then `agy plugin list`.

## OAuth MCP lab: `kyc-vault`
| Step | What to check | Done |
|---|---|---|
| 1 | After `/migrate-agent-settings`, `kyc-vault` is in the plugin's `mcp_config.json`. Move it to `~/.gemini/config/mcp_config.json` and refresh | ☐ |
| 2 | Admin allowlist without `kyc-vault` (`admin/ge-mcp-allowlist.json`): **Blocked by Admin Policy**. Paste `admin/ge-mcp-allowlist.with-kyc-vault.json` and save: it unblocks | ☐ |
| 3 | `kyc-vault` shows **Auth Needed**. **Authenticate**, sign in, paste the code back. `whoami` and `get_kyc_status` appear | ☐ |

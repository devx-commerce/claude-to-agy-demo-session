# Loan Origination Service (workshop sample)

A small, realistic lending service with a **heavy Claude Code setup**, used to practise migrating to Google Antigravity.
All data is synthetic. Python 3.11+, standard library only (the MCP servers need two packages).

## What's inside
| Path | What it is |
|---|---|
| `lending/` | EMI, amortization, FOIR eligibility, Murabaha, KYC masking, audit trail |
| `api/` | Internal Loan Origination API (`python -m api.server`, port 8000) + `openapi.yaml` |
| `web/calculator.html` | Customer-portal EMI calculator, served at `http://127.0.0.1:8000/calculator` |
| `tools/loan_api_mcp.py` | The API as a read-only MCP server (port 8001) |
| `tools/kyc_vault_mcp.py` | KYC Vault MCP server that needs OAuth sign-in (port 8003) |
| `tests/` | Unit tests. **One fails on purpose** (ticket LOS-1423) |
| `CLAUDE.md`, `lending/CLAUDE.md`, `CLAUDE.local.md`, `.claude/`, `.mcp.json` | The Claude Code setup you will migrate |
| `.github/workflows/claude-review.yml` | Headless Claude Code (`claude -p`) review, manual trigger |
| `claude-user-settings/` | Optional personal settings (`~/.claude/...`) if you have none of your own |
| `MIGRATION_CHECKLIST.md` | 25 items to tick off after migrating |
| `answer-key/` | The expected result. Use it only if you are stuck |

### The Claude Code setup
| Item | Path |
|---|---|
| Project memory, with an `@import` | `CLAUDE.md` |
| Nested memory for a sub-folder | `lending/CLAUDE.md` |
| Personal project notes | `CLAUDE.local.md` |
| Rules: always loaded, path-scoped, no frontmatter | `.claude/rules/*.md` |
| Slash commands (`$ARGUMENTS`, `!` bash, `allowed-tools`) | `.claude/commands/*.md` |
| Skills | `.claude/skills/*/SKILL.md` |
| Subagents | `.claude/agents/*.md` |
| Hooks (exit code 2 blocks), permissions, env | `.claude/settings.json`, `.claude/hooks/*.py` |
| MCP servers: http, stdio, tokens, SSE | `.mcp.json` |

## Before the workshop (10 minutes)
1. Install **Python 3.11+**, **Node.js 20+** (for `npx`), **Google Chrome 144+**, and the **Antigravity App** (latest).
2. Unzip this folder. Optional: open it in **Claude Code** once (`claude` in the folder) to see the setup working before you migrate.
3. Check the code runs: `python -m unittest discover -s tests -t .` should show 15 tests, **1 failure** (that's expected).
4. Optional, for the MCP lab: `python -m pip install -r requirements-dev.txt`

## OAuth MCP lab (10 minutes)
Shows what an MCP server with OAuth needs before Antigravity can use it. Sign-in is a local demo page: no real accounts, no secrets.

Start it from the repo root: `python tools/kyc_vault_mcp.py` (needs `requirements-dev.txt`). Endpoint: `http://127.0.0.1:8003/mcp`.

1. **Config.** `/migrate-agent-settings` brings `kyc-vault` over from `.mcp.json` into the `migrated-settings` plugin. Move the entry to `~/.gemini/config/mcp_config.json` (**Settings > Customizations > Open MCP Config**), then refresh.
2. **Allowlist.** With a Gemini Enterprise licence, the admin decides which MCP servers run: **Gemini Enterprise > Settings > AI developer tools > Security > Edit > MCP servers**. Paste `admin/ge-mcp-allowlist.json` first: `kyc-vault` shows **Blocked by Admin Policy**. Paste `admin/ge-mcp-allowlist.with-kyc-vault.json` and save: it unblocks.
3. **Sign in.** `kyc-vault` shows **Auth Needed**. App: **Customizations > Installed > MCP Servers > Authenticate**. CLI: `/mcp`, pick `kyc-vault`, **Authenticate**. Sign in on the LOS page, copy the code Antigravity shows and paste it back.

Restarting `kyc_vault_mcp.py` forgets every sign-in (tokens are kept in memory), so authenticate again after a restart. References: [Migrate from Claude Code](https://antigravity.google/docs/migration/claude-code/), [Antigravity MCP docs](https://antigravity.google/docs/mcp/).

## Lab 7: a mini ticket-to-PR agent (headless, then SDK)
Ticket `tickets/LOS-1452.json`: the eligibility check accepts negative EMIs. The same flow is built twice:

| | Headless (`agy -p`) | SDK (`google-antigravity`) |
|---|---|---|
| Run | `bash agents/ticket_agent_headless.sh LOS-1452` | `python agents/ticket_agent_sdk.py LOS-1452`, or step by step in `runbooks/ticket_to_pr_sdk.ipynb` |
| Needs | `agy` signed in once, `gh auth login` for the PR | `pip install -r requirements-agents.txt` + `gcloud auth application-default login` + `GOOGLE_CLOUD_PROJECT` (or `GEMINI_API_KEY`) |
| Guardrails | `agents/settings/*.settings.json` permissions, repo hooks and rules from Lab 1 | Policies, a Python hook, a call budget |
| Typed result | `--json-schema agents/schemas/*.json` | `response_schema` (Pydantic) |

Both use `agents/gate.py` to re-run the tests and the ticket's acceptance check independently, ask a person to approve,
then commit on `ticket/LOS-1452`, write `out/LOS-1452/PR.md`, and open a pull request with `agents/open_pr.sh`
(needs `gh auth login`; without write access it pushes to your fork; without `gh` it stops at `PR.md`). The agent itself never pushes.
Expected fix: `answer-key/tickets/LOS-1452/`.
Check the SDK configs without calling a model: `python agents/ticket_agent_sdk.py --check`.

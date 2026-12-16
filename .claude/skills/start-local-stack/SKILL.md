---
name: start-local-stack
description: Use when the user asks to set up, install or start the local Loan Origination stack (API, calculator, MCP server).
---
# Start the local stack
1. Install dev dependencies: `python -m pip install -r requirements-dev.txt`
2. Start the API and calculator in the background: `python -m api.server` (port 8000). Check `http://127.0.0.1:8000/v1/emi?principal=100000&annual_rate=12&months=12` returns an `emi`.
3. Start the MCP server in the background: `python tools/loan_api_mcp.py` (port 8001, endpoint `/mcp`).
4. Report the two URLs. Don't stop either process unless asked.

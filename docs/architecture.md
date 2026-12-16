# Loan Origination Service: architecture

Branch app / customer portal → `api/` (HTTP) → `lending/` (pure domain) → fixtures (stand-in for the LOS database).

| Module | Responsibility |
|---|---|
| `lending/emi.py` | Monthly instalment, reducing balance, Decimal half-up |
| `lending/amortization.py` | Schedule for sanction letters and the portal |
| `lending/eligibility.py` | FOIR caps per product |
| `lending/murabaha.py` | Cost-plus auto finance (UAE) |
| `lending/kyc.py` | PAN and Emirates ID validation and masking |
| `lending/audit.py` | Append-only decision trail |

The internal API is also exposed to coding agents as a read-only MCP server (`tools/loan_api_mcp.py`).
KYC status is exposed through a second MCP server that requires OAuth sign-in (`tools/kyc_vault_mcp.py`, workshop demo).

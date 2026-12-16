# CLAUDE.md — Loan Origination Service

You are working on the Loan Origination Service of a retail-lending platform.
Architecture notes: @docs/architecture.md

## Project rules
- Python 3.11, standard library first. Ask before adding a dependency.
- Money is always decimal.Decimal, never float, in anything that reaches a customer document.
- Every credit decision (approve, reject, override) must call lending.audit.record().
- Keep functions under 40 lines. Prefer pure functions in lending/, I/O only in api/.

## Build and test
- Run unit tests: `python -m unittest discover -s tests -t .`
- Integration tests are slow and noisy: `RUN_INTEGRATION=1 python -m unittest tests.integration.test_ledger_reconciliation`
- Start the API and web calculator: `python -m api.server` (port 8000)

## How to report test results
Never paste full test logs. Report only: failing test name, assertion message, file and line.

## Working style in Claude Code
- Use the code-reviewer subagent before you say a change is done.
- Use plan mode (Shift+Tab) for anything touching more than two files.
- Use `/compact` when the conversation gets long.

## Layout
- `lending/` pure domain logic (EMI, amortization, FOIR eligibility, Murabaha, KYC masking, audit)
- `api/` stdlib HTTP server and `openapi.yaml`
- `web/` customer-portal EMI calculator
- `fixtures/` synthetic application data only, no real customer data

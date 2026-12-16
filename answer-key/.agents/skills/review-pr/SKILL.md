---
name: review-pr
description: Use when the user asks to review their changes, the current diff, or a PR like a senior lending engineer.
---
# Review my changes like a senior lending engineer
First run `git diff --stat` to list the changed files (Claude Code injected this with `!`), then read the full `git diff`.
Check, in this order:
1. Money handled with Decimal and rounded only at the boundary.
2. No unmasked identifiers in logs, responses or fixtures.
3. Every credit decision writes an audit record.
4. Tests added for the change.
Output a short table: file, line, issue, severity (blocker / should-fix / nit).

---
description: Review the current diff like a senior lending engineer
allowed-tools: Bash(git diff:*), Bash(git log:*)
---
# Review my changes like a senior lending engineer

Changed files: !`git diff --stat`

Review the current diff. Check, in this order:
1. Money handled with Decimal and rounded only at the boundary.
2. No unmasked identifiers in logs, responses or fixtures.
3. Every credit decision writes an audit record.
4. Tests added for the change.
Output a short table: file, line, issue, severity (blocker / should-fix / nit).

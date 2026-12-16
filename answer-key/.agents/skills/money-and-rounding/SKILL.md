---
name: money-and-rounding
description: Use when changing EMI, amortization, interest, profit, or any rounding of money amounts.
---
# Money and rounding
- Round only at the instalment boundary, never inside the loop.
- The final instalment absorbs rounding residue so the closing balance is exactly 0.00.
- Sanction letters and the portal must show the same EMI to the paise.
- Add a regression test for every rounding bug, named after the ticket (e.g. `test_los_1423_...`).

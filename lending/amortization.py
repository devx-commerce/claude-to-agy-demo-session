"""Amortization schedule used for sanction letters and the customer portal."""
from decimal import Decimal, ROUND_HALF_UP
from .emi import emi, PAISE

def schedule(principal: float, annual_rate_pct: float, months: int) -> list[dict]:
    """One row per instalment: month, opening, interest, principal, closing.

    Known issue LOS-1423: for long tenures the closing balance of the last row
    is not exactly zero (customer complaint: sanction letter off by paise).
    """
    r = Decimal(str(annual_rate_pct)) / Decimal(1200)
    inst = emi(principal, annual_rate_pct, months)
    balance = Decimal(str(principal))
    rows = []
    for m in range(1, months + 1):
        interest = (balance * r).quantize(PAISE, ROUND_HALF_UP)
        principal_part = inst - interest
        closing = balance - principal_part
        rows.append({"month": m, "opening": balance, "interest": interest,
                     "principal": principal_part, "instalment": inst, "closing": closing})
        balance = closing
    return rows

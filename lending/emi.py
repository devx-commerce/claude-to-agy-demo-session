"""Equated Monthly Instalment (reducing balance)."""
from decimal import Decimal, ROUND_HALF_UP

PAISE = Decimal("0.01")

def emi(principal: float, annual_rate_pct: float, months: int) -> Decimal:
    """Return the monthly instalment rounded to 2 decimals (half-up, as on sanction letters)."""
    if months <= 0:
        raise ValueError("months must be positive")
    p = Decimal(str(principal))
    r = Decimal(str(annual_rate_pct)) / Decimal(1200)
    if r == 0:
        return (p / months).quantize(PAISE, ROUND_HALF_UP)
    factor = (1 + r) ** months
    return (p * r * factor / (factor - 1)).quantize(PAISE, ROUND_HALF_UP)

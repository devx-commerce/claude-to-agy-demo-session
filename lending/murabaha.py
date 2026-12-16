"""Murabaha (cost-plus) auto finance, Islamic banking product.

Profit is fixed at contract signing: selling price = cost + cost * profit_rate * years.
Instalments are equal; there is no compounding.
"""
from decimal import Decimal, ROUND_HALF_UP
from .emi import PAISE

def selling_price(cost: float, profit_rate_pct: float, months: int) -> Decimal:
    c = Decimal(str(cost))
    years = Decimal(months) / Decimal(12)
    return (c + c * Decimal(str(profit_rate_pct)) / 100 * years).quantize(PAISE, ROUND_HALF_UP)

def instalment(cost: float, profit_rate_pct: float, months: int) -> Decimal:
    return (selling_price(cost, profit_rate_pct, months) / months).quantize(PAISE, ROUND_HALF_UP)

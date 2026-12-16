"""Product configuration. In production this comes from the product catalogue service."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Product:
    code: str
    currency: str
    min_amount: float
    max_amount: float
    min_tenure_months: int
    max_tenure_months: int
    max_foir: float  # Fixed Obligations to Income Ratio cap, 0.50 = 50%

PRODUCTS = {
    "HL-RETAIL-IN": Product("HL-RETAIL-IN", "INR", 500_000, 50_000_000, 60, 360, 0.55),
    "PL-SALARIED-IN": Product("PL-SALARIED-IN", "INR", 50_000, 4_000_000, 12, 84, 0.50),
    "AUTO-MURABAHA-AE": Product("AUTO-MURABAHA-AE", "AED", 20_000, 500_000, 12, 60, 0.50),
}

def get_product(code: str) -> Product:
    try:
        return PRODUCTS[code]
    except KeyError:
        raise ValueError(f"unknown product code: {code}") from None

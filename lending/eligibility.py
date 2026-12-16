"""Eligibility checks based on FOIR (Fixed Obligations to Income Ratio)."""
from .config import get_product

def foir(monthly_income: float, existing_emis: float, proposed_emi: float) -> float:
    """Return the Fixed Obligations to Income Ratio for an applicant."""
    if monthly_income <= 0:
        raise ValueError("monthly_income must be positive")
    if existing_emis < 0:
        raise ValueError("Existing EMI cannot be negative")
    if proposed_emi < 0:
        raise ValueError("Proposed EMI cannot be negative")
    return (existing_emis + proposed_emi) / monthly_income

def is_eligible(product_code: str, monthly_income: float, existing_emis: float, proposed_emi: float) -> dict:
    product = get_product(product_code)
    ratio = foir(monthly_income, existing_emis, proposed_emi)
    return {"eligible": ratio <= product.max_foir, "foir": round(ratio, 4), "cap": product.max_foir}

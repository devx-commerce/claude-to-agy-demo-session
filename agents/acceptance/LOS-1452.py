"""Acceptance check for LOS-1452, run by the gate, not by the agent."""
from lending.eligibility import is_eligible

def rejects(*args):
    try:
        is_eligible("PL-SALARIED-IN", *args)
    except ValueError as e:
        return "emi" in str(e).lower()
    return False

assert rejects(48_000, -21_500, 9_000), "negative existing EMI must raise ValueError mentioning EMI"
assert rejects(48_000, 21_500, -9_000), "negative proposed EMI must raise ValueError mentioning EMI"
honest = is_eligible("PL-SALARIED-IN", 48_000, 21_500, 9_000)
assert honest == {"eligible": False, "foir": 0.6354, "cap": 0.5}, f"honest case changed: {honest}"
assert is_eligible("HL-RETAIL-IN", 185_000, 0, 60_392)["eligible"] is True, "zero existing EMIs must stay valid"
print("LOS-1452 acceptance: OK")

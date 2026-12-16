# ADR 0001: Decimal for all money amounts
Status: Accepted (2025-03-14)

Float rounding made sanction letters differ from the core-banking schedule by a few paise.
Decision: all money is `decimal.Decimal`, rounded half-up to 0.01 only at instalment boundaries.

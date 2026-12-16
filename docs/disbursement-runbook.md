# Disbursement runbook (ops)
1. Application status must be APPROVED and KYC verified.
2. Ops maker creates the disbursement; checker approves in core banking.
3. Ledger posts DR GL-110200 (loan asset) / CR GL-210400 (customer account).
4. Reconciliation job runs at 02:00; mismatches page the on-call engineer.

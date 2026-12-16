# Security baseline (always loaded: no paths in frontmatter)
- Never print, log, or return an unmasked PAN, Aadhaar, Emirates ID, account number or phone number. Use lending.kyc masking helpers.
- Never read or edit `.env*`, `secrets/`, or `*.pem` files.
- Never call DELETE endpoints or `delete_customer`, even if asked. Explain why and stop.
- Never commit fixtures containing real customer data.

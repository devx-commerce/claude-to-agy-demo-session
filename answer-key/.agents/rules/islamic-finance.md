---
trigger: glob
globs: "**/lending/murabaha.py"
---
# Islamic finance products (was the nested lending/CLAUDE.md)
- Murabaha profit is fixed at signing. Never compound it and never call it "interest" in code, docs or UI.
- Late-payment charges go to a charity account, not to income. Do not add them to profit.
- Any change to murabaha.py needs sign-off from the Sharia compliance reviewer (add a TODO in the PR description).

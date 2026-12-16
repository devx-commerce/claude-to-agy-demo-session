---
paths:
  - "lending/**/*.py"
  - "api/**/*.py"
---
# Python style for service code (path-scoped to lending/ and api/)
- Type hints on every public function.
- Docstring first line states the business meaning, not the implementation.
- Raise ValueError with a message that a branch user could understand.
- Use `Decimal` and `ROUND_HALF_UP` for money; quantize to 0.01 at the boundary.

---
name: write-tests
description: Use when the user asks to write or add unit tests for a function or module in lending/ or api/. Don't use for integration tests.
---
# Write tests
Write unittest tests for the file or function the user names (this was `$ARGUMENTS` in Claude Code).
- Cover the happy path, one boundary value and one invalid input.
- Use realistic lending numbers (lakhs, 8 to 14% rates, 12 to 360 months).
- Put them in tests/test_<module>.py. Run `python -m unittest discover -s tests -t .` and report only failing test names.

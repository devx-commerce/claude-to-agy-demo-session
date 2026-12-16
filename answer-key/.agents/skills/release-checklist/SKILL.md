---
name: release-checklist
description: Use when the user asks whether we are ready to release, or to walk the release checklist.
---
# Release checklist
1. All unit tests green; integration suite run once with RUN_INTEGRATION=1.
2. `api/openapi.yaml` version bumped if any endpoint changed.
3. CHANGELOG entry written in business language.
4. No new write or destructive endpoint exposed through the MCP server.

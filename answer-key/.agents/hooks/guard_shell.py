"""Antigravity PreToolUse hook (matcher run_command): block destructive shell commands.
Ported from .claude/hooks/guard_shell.py. Claude Code blocks with exit code 2; Antigravity ignores
non-zero exits (fail-open), so this prints {"decision": "deny"} and exits 0.
Antigravity sends camelCase JSON on stdin; we scan the whole payload so we don't depend on field names."""
import json, sys
payload = sys.stdin.read()
blocked = ["rm -rf", "git push --force", "DROP TABLE", "curl -X DELETE"]
hit = next((b for b in blocked if b in payload), None)
if hit:
    print(json.dumps({"decision": "deny", "reason": f"Blocked by team shell guard: '{hit}' is not allowed."}))
else:
    print(json.dumps({"decision": "allow"}))

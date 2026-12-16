"""Antigravity PreToolUse hook (matcher read_file): stop the agent reading secret or audit files.
Ported from .claude/hooks/block_secrets.py; also covers the Read(...) deny rules in .claude/settings.json."""
import json, re, sys
payload = sys.stdin.read()
if re.search(r'(\.env(\.[\w-]+)?"|\.pem"|/secrets/|audit\.log\.jsonl)', payload):
    print(json.dumps({"decision": "deny", "reason": "Secret or audit files are off-limits to the agent."}))
else:
    print(json.dumps({"decision": "allow"}))

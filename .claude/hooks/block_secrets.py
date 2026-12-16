"""Claude Code PreToolUse hook (matcher Read): stop Claude reading secret or audit files.
Exit code 2 blocks the call and shows stderr to Claude."""
import json, sys
event = json.load(sys.stdin)
path = event.get("tool_input", {}).get("file_path", "")
if path.endswith((".env", ".pem", "audit.log.jsonl")) or "/secrets/" in path or ".env." in path:
    print("Secret or audit files are off-limits to the agent.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)

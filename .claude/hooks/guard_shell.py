"""Claude Code PreToolUse hook (matcher Bash): block destructive shell commands.
Claude Code sends {"tool_name": "Bash", "tool_input": {"command": ...}} on stdin.
Exit code 2 blocks the call and shows stderr to Claude."""
import json, sys
event = json.load(sys.stdin)
cmd = event.get("tool_input", {}).get("command", "")
blocked = ["rm -rf", "git push --force", "DROP TABLE", "curl -X DELETE"]
hit = next((b for b in blocked if b in cmd), None)
if hit:
    print(f"Blocked by team shell guard: '{hit}' is not allowed.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)

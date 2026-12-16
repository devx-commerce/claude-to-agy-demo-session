"""Claude Code PostToolUse hook (matcher Edit|MultiEdit|Write): byte-compile edited Python files.
A syntax error is sent back to Claude with exit code 2."""
import json, sys, py_compile
event = json.load(sys.stdin)
path = event.get("tool_input", {}).get("file_path", "")
if path.endswith(".py"):
    try:
        py_compile.compile(path, doraise=True)
    except py_compile.PyCompileError as e:
        print(str(e), file=sys.stderr)
        sys.exit(2)
sys.exit(0)

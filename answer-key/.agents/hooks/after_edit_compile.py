"""Antigravity PostToolUse hook (matcher edit_file|write_file): byte-compile edited Python files.
Ported from .claude/hooks/after_edit_compile.py. PostToolUse returns {}."""
import os, re, sys, py_compile
payload = sys.stdin.read()
for path in set(re.findall(r'"([^"]+\.py)"', payload)):
    if os.path.isfile(path):
        try:
            py_compile.compile(path, doraise=True)
        except py_compile.PyCompileError as e:
            print(str(e), file=sys.stderr)
print("{}")

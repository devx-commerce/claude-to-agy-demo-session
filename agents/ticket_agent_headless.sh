#!/usr/bin/env bash
# Mini ticket-to-PR agent with headless Antigravity (agy -p). No SDK code: a shell script around the CLI.
# Usage (repo root):  bash agents/ticket_agent_headless.sh LOS-1452
# Needs: agy signed in once (run `agy` interactively), git, python 3.10+.
set -euo pipefail
ID="${1:-LOS-1452}"
TAG=$(echo "${ID//-/_}" | tr '[:upper:]' '[:lower:]')
OUT="out/$ID"; mkdir -p "$OUT"
json() { python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(eval(sys.argv[2], {}, {'d': d}))" "$@"; }
# Stop if an agent turn ended without the structured answer (for example a denied command or a subagent still running).
need_output() { json "$1" "d['structured_output']" >/dev/null 2>&1 || { echo "No structured answer in $1:"; json "$1" "d.get('response') or d.get('denied_actions')"; exit 1; }; }

echo "== 0. Branch (the script does git, never the agent)"
[ -d .git ] || { git init -q && git add -A && git commit -qm "Baseline before $ID"; }
git checkout -q -B "ticket/$ID"
python3 agents/ticket_files.py snapshot "$ID"   # so the commit holds only what the agent changes

echo "== 1. Intake + fix"
agy -p "You are fixing ticket $ID. Read tickets/$ID.json and follow its acceptance criteria exactly.
Change only the files you need, add regression tests named test_${TAG}_..., then run
python -m unittest discover -s tests -t . (the LOS-1423 failure is known; ignore it). Do not commit.
Do not call subagents: a separate review step runs after you. Run one command at a time (no && or |), only: python3 -m unittest, git status, git diff, git log, git show, ls, cat, grep, find, head, wc." \
  --output-format json --json-schema agents/schemas/fix.schema.json \
  --settings agents/settings/fix.settings.json --mode accept-edits --print-timeout 15m > "$OUT/fix.json"
need_output "$OUT/fix.json"
CONV=$(json "$OUT/fix.json" "d['conversation_id']")

echo "== 2. Independent gate (one retry with the failure)"
if ! python3 agents/gate.py "$ID" > "$OUT/gate.json"; then
  echo "Gate failed: $(json "$OUT/gate.json" "d['report']") -> asking the agent to fix it"
  agy -p "An independent check failed: $(json "$OUT/gate.json" "d['report']"). Fix it and rerun the tests. Do not call subagents. Run one command at a time (no && or |), only: python3 -m unittest, git status, git diff, git log, git show, ls, cat, grep, find, head, wc." \
    --conversation "$CONV" --output-format json --json-schema agents/schemas/fix.schema.json \
    --settings agents/settings/fix.settings.json --mode accept-edits --print-timeout 15m > "$OUT/fix.json"
  need_output "$OUT/fix.json"
  python3 agents/gate.py "$ID" > "$OUT/gate.json" || { echo "Gate failed twice. Stopping."; cat "$OUT/gate.json"; exit 1; }
fi
echo "Gate: $(json "$OUT/gate.json" "d['report']")"

echo "== 3. Review (read-only; applies the code-reviewer checklist if Lab 1 created it)"
agy -p "Review the change for ticket $ID: run git diff and read the changed files. If .agents/agents/code-reviewer.md
exists, apply its checklist yourself; do not start subagents (this headless turn would end before they report). Check Decimal/rounding, masked identifiers, audit records, tests, and that the change stays within the ticket.
Approve only if there are no blockers. Do not edit anything. Run one command at a time (no && or |), only: python3 -m unittest, git status, git diff, git log, git show, ls, cat, grep, find, head, wc." \
  --output-format json --json-schema agents/schemas/review.schema.json \
  --settings agents/settings/review.settings.json --print-timeout 10m > "$OUT/review.json"
need_output "$OUT/review.json"

echo "== 4. Human approval"
git --no-pager diff --stat
echo "Fix:    $(json "$OUT/fix.json" "d['structured_output']['summary']")"
echo "Review: approved=$(json "$OUT/review.json" "d['structured_output']['approved']")  findings=$(json "$OUT/review.json" "len(d['structured_output']['findings'])")"
read -r -p "Type 'approve' to commit: " ANSWER
[ "$ANSWER" = "approve" ] || { echo "Not approved. Changes left uncommitted on ticket/$ID."; exit 2; }

echo "== 5. Release: local commit + PR description, then the pull request (needs gh)"
CHANGED=$(python3 agents/ticket_files.py changed "$ID")   # only the agent's files, not earlier labs' work
[ -n "$CHANGED" ] || { echo "The agent changed no files. Nothing to commit."; exit 1; }
echo "$CHANGED" | while IFS= read -r f; do git add -A -- "$f"; done
git commit -qm "$ID: $(json "$OUT/fix.json" "d['structured_output']['summary']")"
python3 - "$ID" "$OUT" <<'PY'
import json, sys
tid, out = sys.argv[1], sys.argv[2]
fix = json.load(open(f"{out}/fix.json"))["structured_output"]
rev = json.load(open(f"{out}/review.json"))["structured_output"]
gate = json.load(open(f"{out}/gate.json"))
lines = [f"# {tid}: {fix['summary']}", "", f"**Root cause:** {fix['root_cause']}", "",
         "**Files changed:** " + ", ".join(fix["files_changed"]), "**Tests added:** " + ", ".join(fix["tests_added"]),
         f"**Independent gate:** {gate['report']}", f"**Agent review:** approved={rev['approved']}"]
lines += [f"- {f['severity']}: {f['file']}: {f['issue']}" for f in rev["findings"]]
lines += ["", "Human approval: yes", "", "_Generated by the headless ticket agent (agy -p)._"]
open(f"{out}/PR.md", "w").write("\n".join(lines) + "\n")
print(f"Wrote {out}/PR.md")
PY
echo "Done: branch ticket/$ID, commit $(git rev-parse --short HEAD)."
bash agents/open_pr.sh "$ID"

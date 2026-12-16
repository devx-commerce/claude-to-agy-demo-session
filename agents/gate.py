"""Independent gate: never trust the agent's own report. Re-runs the tests and the ticket's acceptance check.

Usage: python agents/gate.py LOS-1452        (exit 0 = pass)
"""
import json, pathlib, re, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[1]
KNOWN_FAILURES = {"test_schedule_closes_to_zero_for_25_year_loan"}  # LOS-1423, fixed in Lab 2


def check(ticket_id: str) -> tuple[bool, str]:
    """Return (passed, short report) for a ticket."""
    run = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", ".", "-v"],
                         cwd=REPO, capture_output=True, text=True)
    results = dict(re.findall(r"^(test\w+) \(.+?\) \.\.\. (\w+)", run.stderr, re.M))
    failing = sorted(n for n, r in results.items() if r in ("FAIL", "ERROR") and n not in KNOWN_FAILURES)
    tag = ticket_id.lower().replace("-", "_")
    ticket_tests = {n: r for n, r in results.items() if tag in n}
    problems = []
    if failing:
        problems.append("failing tests: " + ", ".join(failing))
    if not ticket_tests:
        problems.append(f"no regression test named test_{tag}_...")
    elif any(r != "ok" for r in ticket_tests.values()):
        problems.append(f"{tag} tests not passing: {ticket_tests}")
    acc = REPO / "agents" / "acceptance" / f"{ticket_id}.py"
    if acc.exists():
        a = subprocess.run([sys.executable, str(acc)], cwd=REPO, capture_output=True, text=True,
                           env={"PYTHONPATH": str(REPO), "PATH": ""})
        if a.returncode != 0:
            problems.append("acceptance check failed: " + (a.stderr.strip().splitlines() or ["?"])[-1])
    report = (f"{len(results)} tests, ticket tests: {sorted(ticket_tests) or 'none'}. "
              + ("; ".join(problems) if problems else "All checks passed."))
    return (not problems, report)


if __name__ == "__main__":
    ok, report = check(sys.argv[1] if len(sys.argv) > 1 else "LOS-1452")
    print(json.dumps({"passed": ok, "report": report}))
    sys.exit(0 if ok else 1)

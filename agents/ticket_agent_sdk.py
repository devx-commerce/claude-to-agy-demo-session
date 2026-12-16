"""Mini ticket-to-PR agent built with the Antigravity SDK (google-antigravity).

Usage (repo root):  python agents/ticket_agent_sdk.py [TICKET_ID] [--check]
  --check  build the agent configs and exit, without calling a model (no credentials needed)
Auth: GOOGLE_CLOUD_PROJECT (+ `gcloud auth application-default login`) or GEMINI_API_KEY.
"""


import asyncio, json, os, pathlib, subprocess, sys
from typing import Literal, Optional
from pydantic import BaseModel
from google.antigravity import Agent, BuiltinTools, CapabilitiesConfig, LocalAgentConfig, hooks, policy, types


def find_repo() -> pathlib.Path:
    """The repo root: the folder that holds tickets/ and lending/."""
    start = pathlib.Path(__file__).resolve().parent if "__file__" in globals() else pathlib.Path.cwd()
    for folder in (start, *start.parents):
        if (folder / "tickets").is_dir() and (folder / "lending").is_dir():
            return folder
    raise SystemExit("Run this from inside the loan-origination-service folder.")


REPO = find_repo()
sys.path.insert(0, str(REPO / "agents"))
import gate  # the independent check, shared with the headless script

TICKET_ID = next((a for a in sys.argv[1:] if a.startswith("LOS-")), os.environ.get("TICKET", "LOS-1452"))
OUT = REPO / "out" / TICKET_ID
OUT.mkdir(parents=True, exist_ok=True)
print(f"Repo: {REPO}\nTicket: {TICKET_ID}")


def model_access() -> dict:
    """Gemini Enterprise Agent Platform with your gcloud login, or a Gemini API key for quick tests."""
    if os.environ.get("GOOGLE_CLOUD_PROJECT"):
        return {"vertex": True, "project": os.environ["GOOGLE_CLOUD_PROJECT"],
                "location": os.environ.get("GOOGLE_CLOUD_LOCATION", "global")}
    if os.environ.get("GEMINI_API_KEY"):
        return {}  # the SDK reads GEMINI_API_KEY itself
    if "--check" in sys.argv:
        return {"api_key": "check-only"}
    raise SystemExit("Set GOOGLE_CLOUD_PROJECT (after `gcloud auth application-default login`) or GEMINI_API_KEY.")


def get_ticket(ticket_id: str) -> dict:
    """Fetch a ticket by ID from the ticket system: title, description, acceptance criteria and file hints."""
    path = REPO / "tickets" / f"{ticket_id}.json"
    if not path.exists():
        raise ValueError(f"No ticket called {ticket_id}.")
    return json.loads(path.read_text())


SAFE_COMMANDS = ("python -m unittest", "python3 -m unittest", "git diff", "git status", "ls", "grep", "cat")
READ_ONLY_COMMANDS = ("git diff", "git status", "ls", "grep", "cat")
PROTECTED = ("lending/murabaha.py", "api/", "fixtures/", "agents/", "tickets/", ".agents/", ".git/")


def _command_ok(args: dict, allowed: tuple) -> bool:
    cmd = str(args.get("CommandLine", "")).strip()
    chained = any(t in cmd for t in ("&&", "||", ";", "|", ">", "`", "$("))
    return not chained and any(cmd == a or cmd.startswith(a + " ") for a in allowed)


def _outside_repo(args: dict) -> bool:
    """True if a file tool targets a path outside the repo (relative paths are inside the workspace)."""
    for value in args.values():
        if isinstance(value, str) and value.startswith(("/", "~", "file://")):
            target = pathlib.Path(os.path.expanduser(value.removeprefix("file://"))).resolve()
            if not target.is_relative_to(REPO):
                return True
    return False


def command_policies(allowed: tuple, file_tools: tuple, tools: tuple = ()) -> list:
    """Policies are fail-closed: every tool the agent may use needs an allow rule.
    File tools stay in the repo; run_command only for the allowed prefixes.
    (policy.workspace_only() is not used: in SDK 0.1.24 it denies every file tool.)"""
    return [
        *[policy.deny(t, when=_outside_repo, reason="Only files inside the repo.") for t in file_tools],
        *[policy.allow(t) for t in (*file_tools, *tools, "finish")],
        policy.allow("run_command", when=lambda a: _command_ok(a, allowed)),
        policy.deny("run_command", when=lambda a: not _command_ok(a, allowed),
                    reason="Only these commands are allowed: " + ", ".join(allowed)),
    ]


@hooks.pre_tool_call_decide
async def stay_in_scope(call: types.ToolCall) -> types.HookResult:
    """Business rule in code: no edits to compliance-sensitive files or to the agent's own grader."""
    if call.name in ("edit_file", "create_file"):
        target = json.dumps(call.args)
        hit = next((p for p in PROTECTED if p in target), None)
        if hit:
            return types.HookResult(allow=False, message=f"{hit} is out of scope for the ticket agent; a person must change it.")
    return types.HookResult(allow=True)


@hooks.post_tool_call
async def audit(result: types.ToolResult) -> None:
    """Write one line per tool call: name and whether it failed."""
    with open(OUT / "audit.jsonl", "a") as f:
        f.write(json.dumps({"tool": result.name, "error": bool(result.error)}) + "\n")


class FixResult(BaseModel):
    root_cause: str
    files_changed: list[str]
    tests_added: list[str]
    summary: str  # one line, business language, used as the commit message


class Finding(BaseModel):
    file: str
    line: Optional[int] = None
    issue: str
    severity: Literal["blocker", "should-fix", "nit"]


class Review(BaseModel):
    approved: bool
    findings: list[Finding]


def reviewer_instructions() -> str:
    """The code-reviewer subagent's instructions from Lab 1 (answer key if Lab 1 wasn't done)."""
    for p in (REPO / ".agents/agents/code-reviewer.md", REPO / "answer-key/.agents/agents/code-reviewer.md"):
        if p.exists():
            return p.read_text().split("---", 2)[-1].strip()
    return "Review the git diff like a senior lending engineer."


def fixer_config() -> LocalAgentConfig:
    return LocalAgentConfig(
        **model_access(),
        workspaces=[str(REPO)],
        system_instructions=("You are an autonomous ticket agent for the Loan Origination Service. Follow AGENTS.md "
                             "and .agents/rules. Make the smallest change that meets the acceptance criteria. "
                             "Never commit, push or install anything."),
        tools=[get_ticket],
        policies=command_policies(SAFE_COMMANDS, ("view_file", "create_file", "edit_file"), tools=("get_ticket",)),
        hooks=[stay_in_scope, audit],
        capabilities=CapabilitiesConfig(
            enabled_tools=[BuiltinTools.VIEW_FILE, BuiltinTools.CREATE_FILE, BuiltinTools.EDIT_FILE,
                           BuiltinTools.RUN_COMMAND, BuiltinTools.FINISH],
            enable_subagents=False),
        budget_config=types.BudgetConfig(max_model_calls=40, max_tool_calls=80),
        response_schema=FixResult,
    )


def reviewer_config() -> LocalAgentConfig:
    return LocalAgentConfig(
        **model_access(),
        workspaces=[str(REPO)],
        system_instructions=reviewer_instructions(),
        policies=command_policies(READ_ONLY_COMMANDS, ("view_file",)),
        hooks=[audit],
        capabilities=CapabilitiesConfig(
            enabled_tools=[BuiltinTools.VIEW_FILE, BuiltinTools.RUN_COMMAND, BuiltinTools.FINISH],
            enable_subagents=False),
        budget_config=types.BudgetConfig(max_model_calls=20, max_tool_calls=40),
        response_schema=Review,
    )


def as_model(model, value):
    return value if isinstance(value, model) else model.model_validate(value)


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()


def start_branch() -> None:
    if not (REPO / ".git").exists():
        git("init", "-q"); git("add", "-A"); git("commit", "-qm", f"Baseline before {TICKET_ID}")
    git("checkout", "-q", "-B", f"ticket/{TICKET_ID}")
    subprocess.run([sys.executable, str(REPO / "agents" / "ticket_files.py"), "snapshot", TICKET_ID], cwd=REPO, check=True)
    print("On branch", git("branch", "--show-current"))


async def fix_ticket():
    """Run the fixer, verify independently, retry once with the failure. Returns (FixResult, passed, report)."""
    async with Agent(fixer_config()) as agent:
        response = await agent.chat(
            f"Use get_ticket to read {TICKET_ID}. Fix it exactly as the acceptance criteria say. Add regression tests "
            f"named test_{TICKET_ID.lower().replace('-', '_')}_..., then run python -m unittest discover -s tests -t . "
            "(the LOS-1423 failure is known; ignore it).")
        fix = as_model(FixResult, await response.structured_output())
        passed, report = gate.check(TICKET_ID)
        if not passed:
            print("Gate failed:", report, "-> one retry")
            response = await agent.chat(f"An independent check failed: {report}. Fix it and rerun the tests.")
            fix = as_model(FixResult, await response.structured_output())
            passed, report = gate.check(TICKET_ID)
        print("Tokens used:", agent.conversation.total_usage)
    (OUT / "fix.json").write_text(fix.model_dump_json(indent=2))
    print(fix.model_dump_json(indent=2))
    print("Gate:", report)
    return fix, passed, report


async def review_change() -> Review:
    async with Agent(reviewer_config()) as agent:
        response = await agent.chat(
            f"Review the change for ticket {TICKET_ID}: run git diff and read the changed files. Check Decimal and "
            "rounding, masked identifiers, audit records, tests, and that the change stays within the ticket. "
            "Approve only if there are no blockers.")
        review = as_model(Review, await response.structured_output())
    (OUT / "review.json").write_text(review.model_dump_json(indent=2))
    print(review.model_dump_json(indent=2))
    return review


def release(fix: FixResult, review: Review, report: str) -> None:
    """Commit on the ticket branch, write the PR description, then push and open the PR with gh."""
    print(git("--no-pager", "diff", "--stat"))
    print(f"Fix: {fix.summary}\nReview: approved={review.approved}, findings={len(review.findings)}")
    if input("Type 'approve' to commit: ").strip() != "approve":
        print(f"Not approved. Changes left uncommitted on ticket/{TICKET_ID}.")
        return
    changed = subprocess.run([sys.executable, str(REPO / "agents" / "ticket_files.py"), "changed", TICKET_ID],
                             cwd=REPO, capture_output=True, text=True, check=True).stdout.split()
    if not changed:
        print("The agent changed no files. Nothing to commit.")
        return
    git("add", "-A", "--", *changed)  # only the agent's files, not earlier labs' work
    git("commit", "-qm", f"{TICKET_ID}: {fix.summary}")
    lines = [f"# {TICKET_ID}: {fix.summary}", "", f"**Root cause:** {fix.root_cause}", "",
             "**Files changed:** " + ", ".join(fix.files_changed), "**Tests added:** " + ", ".join(fix.tests_added),
             f"**Independent gate:** {report}", f"**Agent review:** approved={review.approved}"]
    lines += [f"- {f.severity}: {f.file}: {f.issue}" for f in review.findings]
    lines += ["", "Human approval: yes", "", "_Generated by the SDK ticket agent (google-antigravity)._"]
    (OUT / "PR.md").write_text("\n".join(lines) + "\n")
    print(f"Committed {git('rev-parse', '--short', 'HEAD')} on ticket/{TICKET_ID}. PR description: {OUT / 'PR.md'}")
    # Push and open the pull request with gh (same script as the headless agent; skips cleanly without gh).
    subprocess.run(["bash", str(REPO / "agents" / "open_pr.sh"), TICKET_ID], cwd=REPO, check=False)


async def main() -> None:
    start_branch()
    fix, passed, report = await fix_ticket()
    if not passed:
        raise SystemExit(f"The gate failed twice; nothing to release. See {OUT}")
    review = await review_change()
    release(fix, review, report)


if __name__ == "__main__":
    if "--check" in sys.argv:
        for name, cfg in (("fixer", fixer_config()), ("reviewer", reviewer_config())):
            print(f"{name}: {len(cfg.policies)} policies, {len(cfg.hooks)} hooks, "
                  f"tools={[t.value for t in cfg.capabilities.enabled_tools]}, budget={cfg.budget_config.max_model_calls} calls")
        print("Configs OK (no model called).")
    else:
        asyncio.run(main())

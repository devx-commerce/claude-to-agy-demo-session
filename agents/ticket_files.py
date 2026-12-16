"""Which files did the ticket agent change? So the commit (and the PR) holds only the ticket's work,
not whatever else was uncommitted from earlier labs.

Usage (repo root):
  python3 agents/ticket_files.py snapshot LOS-1452   # before the agent starts
  python3 agents/ticket_files.py changed LOS-1452    # after: prints one path per line
"""
import hashlib, json, pathlib, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[1]


def dirty_files() -> dict:
    """Uncommitted files (changed, new or deleted) with a hash of their current content."""
    out = subprocess.run(["git", "status", "--porcelain", "-uall", "-z"], cwd=REPO,
                         capture_output=True, text=True, check=True).stdout
    files = {}
    for entry in filter(None, out.split("\0")):
        path = entry[3:]
        p = REPO / path
        files[path] = hashlib.sha1(p.read_bytes()).hexdigest() if p.is_file() else None
    return files


def main(action: str, ticket_id: str) -> None:
    snap = REPO / "out" / ticket_id / "before.json"   # out/ is git-ignored
    if action == "snapshot":
        snap.parent.mkdir(parents=True, exist_ok=True)
        snap.write_text(json.dumps(dirty_files()))
        return
    before = json.loads(snap.read_text()) if snap.exists() else {}
    for path, digest in sorted(dirty_files().items()):
        if before.get(path, "new") != digest:
            print(path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "LOS-1452")

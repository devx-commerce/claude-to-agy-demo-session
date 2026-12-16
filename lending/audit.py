"""Append-only audit trail (JSON lines). Regulated: every decision must be traceable."""
import json, time, pathlib

AUDIT_FILE = pathlib.Path("audit.log.jsonl")

def record(event: str, application_id: str, actor: str, **details) -> dict:
    entry = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "event": event,
             "application_id": application_id, "actor": actor, "details": details}
    with AUDIT_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, default=str) + "\n")
    return entry

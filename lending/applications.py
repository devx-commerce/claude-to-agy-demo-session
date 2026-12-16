"""Read-only access to the synthetic application fixtures."""
import json, pathlib
from .kyc import mask_pan, mask_emirates_id

_DATA = pathlib.Path(__file__).resolve().parent.parent / "fixtures" / "applications.json"

def _load() -> list[dict]:
    return json.loads(_DATA.read_text(encoding="utf-8"))

def get_application(app_id: str) -> dict | None:
    for a in _load():
        if a["application_id"] == app_id:
            out = dict(a)
            if "pan" in out:
                out["pan"] = mask_pan(out["pan"])
            if "emirates_id" in out:
                out["emirates_id"] = mask_emirates_id(out["emirates_id"])
            return out
    return None

def list_applications(status: str | None = None) -> list[dict]:
    return [{"application_id": a["application_id"], "product": a["product"], "status": a["status"]}
            for a in _load() if status is None or a["status"] == status]

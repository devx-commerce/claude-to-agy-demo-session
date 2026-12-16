"""KYC helpers. Never log or return unmasked identifiers."""
import re

PAN_RE = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
EMIRATES_ID_RE = re.compile(r"^784-\d{4}-\d{7}-\d$")

def is_valid_pan(pan: str) -> bool:
    return bool(PAN_RE.match(pan or ""))

def mask_pan(pan: str) -> str:
    if not is_valid_pan(pan):
        raise ValueError("invalid PAN format")
    return "XXXXX" + pan[5:9] + "X"

def mask_emirates_id(eid: str) -> str:
    if not EMIRATES_ID_RE.match(eid or ""):
        raise ValueError("invalid Emirates ID format")
    return "784-XXXX-XXXXXXX-" + eid[-1]

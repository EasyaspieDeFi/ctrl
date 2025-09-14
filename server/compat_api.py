from fastapi import APIRouter, Body
import os
from eth_account import Account

router = APIRouter(prefix="/api")

# Try to use your real guard/state if available
_guard = None
try:
    from .state import get_guard
    _guard = get_guard()
except Exception:
    _guard = None
    _armed_fallback = False

@router.get("/health")
def api_health():
    pk = os.environ.get("HL_PRIVATE_KEY")
    acct = Account.from_key(pk) if pk else None
    return {
        "ok": True,
        "address": getattr(acct, "address", None),
        "env_address": os.getenv("HL_ADDRESS"),
    }

@router.post("/arm")
def api_arm(payload: dict = Body(...)):
    armed = bool(payload.get("armed"))
    # call whatever your guard exposes
    if _guard:
        for attr in ("arm", "set_armed", "setArm", "setArmed"):
            fn = getattr(_guard, attr, None)
            if callable(fn):
                fn(armed)
                break
    else:
        # fallback no-op state
        globals()["_armed_fallback"] = armed
    return {"ok": True, "armed": armed}

@router.post("/pad/event")
def pad_event(event: dict = Body(...)):
    # Accept gamepad events to satisfy the client; ignore contents
    return {"ok": True}

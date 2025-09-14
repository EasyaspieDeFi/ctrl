from fastapi import FastAPI, HTTPException, Header
import os
from .state import get_guard
from .routers_hl import router as hl_router
from .routers_lighter import router as lighter_router

app = FastAPI()

@app.get("/status")
def status():
    g = get_guard()
    return {"ok": True, "armed": g.armed, "exchanges": ["HL","LIGHTER"]}

def _check_csrf(csrf: str | None):
    key = os.getenv("CTRL_CSRF_KEY")
    if key and csrf != key:
        raise HTTPException(status_code=403, detail="Bad CSRF")

@app.post("/arm/on")
def arm_on(csrf: str | None = Header(None, alias="X-CTRL-CSRF")):
    _check_csrf(csrf)
    g = get_guard()
    g.armed = True
    return {"ok": True, "armed": True}

@app.post("/arm/off")
def arm_off(csrf: str | None = Header(None, alias="X-CTRL-CSRF")):
    _check_csrf(csrf)
    g = get_guard()
    g.armed = False
    return {"ok": True, "armed": False}

app.include_router(hl_router, prefix="/hl", tags=["hl"])
app.include_router(lighter_router, prefix="/lighter", tags=["lighter"])

# ---- guaranteed health probe ----
from fastapi import APIRouter
_router = APIRouter()
@_router.get("/health")
def _health():
    import os
    from eth_account import Account
    from hyperliquid.exchange import Exchange
    pk = os.environ.get("HL_PRIVATE_KEY")
    acct = Account.from_key(pk) if pk else None
    return {
        "ok": True,
        "address": acct.address if acct else None,
        "env_address": os.getenv("HL_ADDRESS"),
        "state_ok": True,
    }
app.include_router(_router)
# ---------------------------------
from .ctrl_health import router as _ctrl_router
app.include_router(_ctrl_router)
from .compat_api import router as _compat_router
app.include_router(_compat_router)

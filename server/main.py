from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from typing import Optional
import os

from models import ArmRequest, OrderRequest, PadEvent
from guard import get_guard

guard = get_guard()

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# ---- Security: header token (optional) ----
API_TOKEN = os.getenv("API_TOKEN", "").strip()
def require_token(x_api_token: Optional[str] = Header(default=None)):
    if not API_TOKEN:
        return
    if x_api_token != API_TOKEN:
        raise HTTPException(status_code=401, detail="bad token")

# ---- Button mapping & binds ----
GAMEPAD_BUTTON_MAP = {
    "0":"A","1":"B","2":"X","3":"Y","4":"LB","5":"RB","6":"LT","7":"RT",
    "8":"BACK","9":"START","10":"LS","11":"RS","12":"DUP","13":"DDOWN",
    "14":"DLEFT","15":"DRIGHT","16":"GUIDE"
}
ACTION_BINDS = {
    ("press","A"):  {"symbol":"HL:ETH","side":"buy","qty":0.0003},
    ("press","B"):  {"symbol":"HL:ETH","side":"sell","qty":0.0003},
    ("press","RB"): {"symbol":"HL:HYPE","side":"buy","qty":5},
    ("press","LB"): {"symbol":"HL:HYPE","side":"sell","qty":5},
}

# ---- Helpers (single source of truth) ----
def _do_arm(req: ArmRequest):
    guard.armed = bool(req.armed)
    return {"ok": True, "armed": guard.armed}

def _do_order_market(req: OrderRequest):
    dry = not guard.armed
    try:
        res = guard.broker.place_market(req, dry_run=dry)
        return {"ok": True, "armed": guard.armed, "result": res}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"broker_error: {e}")

def _do_pad_event(evt: PadEvent):
    norm_btn = GAMEPAD_BUTTON_MAP.get(evt.button, evt.button)
    normalized = {**evt.dict(), "button": norm_btn}
    print("PAD EVENT:", normalized)
    key = (evt.type, norm_btn)
    if key in ACTION_BINDS:
        order = OrderRequest(**ACTION_BINDS[key])
        return _do_order_market(order)
    return {"ok": True, "armed": guard.armed}

# ---- Public health ----
@app.get("/api/health")
def health():
    return {"ok": True, "armed": guard.armed, "exchanges": ["HL", "LIGHTER"]}

# ---- Official API routes (with token if set) ----
@app.post("/api/arm", dependencies=[Depends(require_token)])
def arm(req: ArmRequest): return _do_arm(req)

@app.post("/api/order/market", dependencies=[Depends(require_token)])
def order_market(req: OrderRequest): return _do_order_market(req)

@app.post("/api/pad/event", dependencies=[Depends(require_token)])
def pad_event(evt: PadEvent): return _do_pad_event(evt)

# ---- Compat routes (no redirects) ----
@app.post("/arm", dependencies=[Depends(require_token)])
def arm_compat(req: ArmRequest): return _do_arm(req)

@app.post("/order/market", dependencies=[Depends(require_token)])
def order_market_compat(req: OrderRequest): return _do_order_market(req)

@app.post("/pad/event", dependencies=[Depends(require_token)])
def pad_event_compat(evt: PadEvent): return _do_pad_event(evt)

# ---- Static client at /client ----
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/client", StaticFiles(directory=static_dir, html=True), name="client")

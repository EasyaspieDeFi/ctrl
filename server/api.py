# server/api.py
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import time

from .config import LIVE_MODE, SUPPORTED
from .hl_client import HLClient
from .broker import place_order, panic_close

app = FastAPI()

# CORS for your domains (add others if needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://ctrl.onpointalgos.com",
        "http://localhost:3000",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

hl = HLClient()

# ---------------- Models ----------------
class OrderIn(BaseModel):
    symbol: str
    side: str            # "buy" | "sell"
    qty: float
    price: float | None = None

class ArmIn(BaseModel):
    armed: bool

ARMED = False

# ---------------- Core API ----------------
@app.get("/api/ping")
async def ping():
    return {"ok": True, "ts": int(time.time() * 1000)}

@app.get("/api/symbols")
async def symbols():
    # HYPE is included via server/config.py SUPPORTED
    return {"symbols": SUPPORTED}

@app.get("/api/status")
async def api_status():
    return {"ok": True, "armed": ARMED, "live": LIVE_MODE, "symbols": SUPPORTED}

@app.get("/api")
async def api_root():
    return {"ok": True, "endpoints": ["ping", "symbols", "arm", "order", "panic-close", "status"]}

@app.post("/api/arm")
async def arm(req: ArmIn):
    global ARMED
    ARMED = bool(req.armed)
    return {"ok": True, "armed": ARMED}

@app.post("/api/order")
async def order(req: OrderIn):
    if not ARMED:
        return {"ok": False, "error": "System not armed"}
    return await place_order(
        hl,
        symbol=req.symbol,
        side=req.side,
        qty=req.qty,
        price=req.price,
        live=LIVE_MODE,
    )

@app.post("/api/panic-close")
async def panic():
    return await panic_close(hl)

# ------------- Legacy/compat shims (used by some UIs) -------------
def _json_body(req: Request) -> dict:
    # tolerant JSON/body reader
    async def _read():
        try:
            return await req.json()
        except Exception:
            body = (await req.body()) or b"{}"
            try:
                return json.loads(body.decode())
            except Exception:
                return {}
    return _read()

def _boolify(v):
    if isinstance(v, bool): return v
    if isinstance(v, (int, float)): return v != 0
    if isinstance(v, str): return v.strip().lower() in ("1", "true", "yes", "on")
    return False

# /arm (no /api) with {"armed":true} or {"enabled":true}
@app.post("/arm")
async def arm_compat(req: Request):
    data = await _json_body(req)
    val = data.get("armed", data.get("enabled"))
    return await arm(ArmIn(armed=_boolify(val)))

# Old “paper” path some builds use
@app.post("/hl/paper/order")
async def order_paper_compat(req: Request):
    data = await _json_body(req)
    symbol = data.get("symbol") or data.get("asset") or data.get("ticker")
    side   = data.get("side")   or data.get("action")
    qty    = data.get("qty")    or data.get("quantity") or data.get("size")
    price  = data.get("price")
    if symbol is None or side is None or qty is None:
        return {"ok": False, "error": "missing fields (need symbol, side, qty)"}
    try:
        qty = float(qty)
    except Exception:
        return {"ok": False, "error": "qty must be numeric"}
    # Force paper regardless of LIVE_MODE
    if not ARMED:
        return {"ok": False, "error": "System not armed"}
    return await place_order(hl, symbol=symbol, side=side, qty=qty, price=price, live=False)

# Old “live” path
@app.post("/hl/order")
async def order_live_compat(req: Request):
    data = await _json_body(req)
    symbol = data.get("symbol") or data.get("asset") or data.get("ticker")
    side   = data.get("side")   or data.get("action")
    qty    = data.get("qty")    or data.get("quantity") or data.get("size")
    price  = data.get("price")
    if symbol is None or side is None or qty is None:
        return {"ok": False, "error": "missing fields (need symbol, side, qty)"}
    try:
        qty = float(qty)
    except Exception:
        return {"ok": False, "error": "qty must be numeric"}
    return await order(OrderIn(symbol=symbol, side=side, qty=qty, price=price))

# Some builds ping /health
@app.get("/health")
async def health_compat():
    return await ping()

# Some builds send controller events to /pad/event (we just ack)
@app.post("/pad/event")
async def pad_event_sink():
    return {"ok": True}

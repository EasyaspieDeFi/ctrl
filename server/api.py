# server/api.py
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict
import json, time

# Config + clients
from .config import LIVE_MODE, SUPPORTED
from .hl_client import HLClient
from .broker import place_order as broker_place_order, panic_close as broker_panic_close

app = FastAPI()

# --- CORS for your UIs (adjust as needed) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://ctrl.onpointalgos.com",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

hl = HLClient()

# ------------- Models -------------
class OrderIn(BaseModel):
    symbol: str
    side: str            # "buy" | "sell"
    qty: float
    price: float | None = None

class ArmIn(BaseModel):
    armed: bool

ARMED = False

# ---- Paper-mode book (very simple running avg) ----
# { "ETH": {"qty": 0.003, "avg": 2450.0}, ... }
PAPER_BOOK: Dict[str, Dict[str, float]] = {}

def _now_ms() -> int:
    return int(time.time() * 1000)

def _norm_symbol(s: str) -> str:
    return (s or "").upper()

def _update_paper_book(symbol: str, side: str, qty: float, price: float) -> Dict[str, float]:
    """Update in-memory paper position and return a 'fill' payload."""
    symbol = _norm_symbol(symbol)
    pos = PAPER_BOOK.get(symbol, {"qty": 0.0, "avg": price})
    cur_qty, cur_avg = float(pos["qty"]), float(pos["avg"])

    if side == "buy":
        # if same direction or flat: average in
        if cur_qty >= 0:
            new_qty = cur_qty + qty
            new_avg = (cur_qty * cur_avg + qty * price) / new_qty if new_qty else price
            PAPER_BOOK[symbol] = {"qty": new_qty, "avg": new_avg}
        else:
            # reducing short
            new_qty = cur_qty + qty  # qty>0
            PAPER_BOOK[symbol] = {"qty": new_qty, "avg": cur_avg if new_qty else price}
    else:  # sell
        if cur_qty <= 0:
            new_qty = cur_qty - qty
            new_avg = (abs(cur_qty) * cur_avg + qty * price) / abs(new_qty) if new_qty else price
            PAPER_BOOK[symbol] = {"qty": new_qty, "avg": new_avg}
        else:
            # reducing long
            new_qty = cur_qty - qty
            PAPER_BOOK[symbol] = {"qty": new_qty, "avg": cur_avg if new_qty else price}

    return {
        "ts": _now_ms(),
        "symbol": symbol,
        "side": side,
        "qty": qty,
        "price": price,
        "pos_after": PAPER_BOOK[symbol]["qty"],
    }

# ------------- Core routes -------------
@app.get("/api/ping")
async def ping():
    return {"ok": True, "ts": _now_ms()}

@app.get("/api/symbols")
async def symbols():
    return {"symbols": SUPPORTED}

@app.post("/api/arm")
async def arm(req: ArmIn):
    global ARMED
    ARMED = bool(req.armed)
    return {"ok": True, "armed": ARMED}

@app.post("/api/order")
async def order(req: OrderIn):
    if not ARMED:
        return {"ok": False, "error": "System not armed"}

    symbol = _norm_symbol(req.symbol)
    if symbol not in SUPPORTED:
        return {"ok": False, "error": f"Unsupported symbol {symbol}"}

    side = req.side.lower().strip()
    if side not in ("buy", "sell"):
        return {"ok": False, "error": "side must be 'buy' or 'sell'"}

    qty = float(req.qty)
    if qty <= 0:
        return {"ok": False, "error": "qty must be > 0"}

    # If price not provided, use $1 placeholder (matches your logs)
    price = float(req.price) if req.price is not None else 1.0

    if LIVE_MODE:
        # Delegate to your real broker code
        return await broker_place_order(
            hl, symbol=symbol, side=side, qty=qty, price=req.price, live=LIVE_MODE
        )

    # Paper mode: update in-memory book and echo a fill
    fill = _update_paper_book(symbol, side, qty, price)
    return {"ok": True, "fill": fill}

@app.post("/api/panic-close")
async def panic_close():
    """
    Close all open positions. In paper mode, compute a simple realized PnL
    against the current (placeholder) price.
    """
    if LIVE_MODE:
        # Whatever your real broker returns
        resp = await broker_panic_close(hl)
        return resp

    # Paper: loop positions and flatten at close_price
    close_price = 1.0  # keep consistent with your current paper fills
    results = []
    total_pnl = 0.0

    for symbol, pos in list(PAPER_BOOK.items()):
        qty = float(pos.get("qty", 0.0))
        avg = float(pos.get("avg", close_price))
        if qty == 0:
            continue

        if qty > 0:
            # Long → sell to close
            closed_qty = qty
            side = "sell"
            pnl = (close_price - avg) * closed_qty
        else:
            # Short → buy to close
            closed_qty = -qty
            side = "buy"
            pnl = (avg - close_price) * closed_qty

        # zero the position
        PAPER_BOOK[symbol] = {"qty": 0.0, "avg": close_price}

        results.append({
            "symbol": symbol,
            "closed_qty": round(closed_qty, 12),
            "side": side,
            "avg_entry": avg,
            "exit_price": close_price,
            "pnl": round(pnl, 8),
        })
        total_pnl += pnl

    return {"ok": True, "mode": "paper", "total_pnl": round(total_pnl, 8), "results": results}

@app.get("/api/positions")
async def positions():
    """Inspect the simple paper-mode book."""
    return {"ok": True, "live": LIVE_MODE, "book": PAPER_BOOK}

# ---------- Convenience / status ----------
@app.get("/api/status")
async def api_status():
    return {"ok": True, "armed": ARMED, "live": LIVE_MODE, "symbols": SUPPORTED}

# Reply at /api so bare requests don’t 404
@app.get("/api")
async def api_root():
    return {"ok": True, "endpoints": ["ping", "symbols", "arm", "order", "panic-close", "status", "positions"]}

# ---------- Compat shims (legacy UI) ----------
def _boolify(v):
    if isinstance(v, bool): return v
    if isinstance(v, (int, float)): return v != 0
    if isinstance(v, str): return v.strip().lower() in ("1", "true", "yes", "on")
    return False

@app.post("/arm")
async def arm_compat(req: Request):
    try:
        data = await req.json()
    except Exception:
        body = (await req.body()) or b"{}"
        data = json.loads(body.decode())
    val = data.get("armed", data.get("enabled"))
    return await arm(ArmIn(armed=_boolify(val)))

@app.post("/hl/order")
async def order_compat(req: Request):
    try:
        data = await req.json()
    except Exception:
        body = (await req.body()) or b"{}"
        data = json.loads(body.decode())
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

@app.get("/status")
async def status_compat():
    return await api_status()

@app.get("/api/status2")
async def status2():
    return await api_status()

from fastapi import APIRouter, HTTPException
import os
from .paper_broker import PaperBroker
from .models import OrderRequest
from .hl_api_broker import HLApiBroker

router = APIRouter()

# --- meta + user (unchanged / stub) ---
@router.get("/meta")
def meta():
    return {"ok": True, "network": os.getenv("HL_NETWORK", "testnet"),
            "note": "stub meta until HL API client wired"}

@router.get("/user")
def user():
    return {"ok": True, "account": os.getenv("HL_ACCOUNT_ADDRESS"),
            "note": "stub user until HL API client wired"}

# --- paper (kept for testing) ---
_paper = PaperBroker()

@router.post("/paper/order")
def paper_order(req: OrderRequest):
    fill = _paper.order(req.symbol, req.side, req.qty, req.price)
    return {"ok": True, "fill": fill}

@router.get("/paper/positions")
def paper_positions():
    return {"ok": True, "positions": _paper.positions}

# --- live via HL API keys (no seed/PK on server) ---
use_live = os.getenv("HL_LIVE","0").lower() in ("1","true","yes")
_live = HLApiBroker()

def ensure_live_ready():
    if not use_live:
        raise HTTPException(400, "HL live disabled (set HL_LIVE=1)")
    if not _live.ready():
        raise HTTPException(400, "HL API keys missing (set HL_API_KEY / HL_API_SECRET)")

@router.post("/live/order")
def live_order(req: OrderRequest):
    ensure_live_ready()
    resp = _live.order(req.symbol, req.side, req.qty, req.price)
    return {"ok": True, "tx": resp}

@router.get("/live/positions")
def live_positions():
    ensure_live_ready()
    resp = _live.positions()
    return {"ok": True, "positions": resp}

from fastapi import APIRouter, HTTPException, Header
import os
from .state import get_guard
from .models import OrderRequest

router = APIRouter()

@router.get("/meta")
def meta():
    return {"ok": True, "network": os.getenv("HL_NETWORK","testnet"), "note": "stub meta until HL SDK wired"}

@router.get("/user")
def user():
    return {"ok": True, "account": os.getenv("HL_ACCOUNT_ADDRESS"), "note": "stub user until HL SDK wired"}

@router.post("/paper/order")
def paper_order(req: OrderRequest, csrf: str | None = Header(None, alias="X-CTRL-CSRF")):
    key = os.getenv("CTRL_CSRF_KEY")
    if key and csrf != key:
        raise HTTPException(status_code=403, detail="Bad CSRF")
    g = get_guard()
    if not g.armed:
        raise HTTPException(status_code=400, detail="Not armed")
    fill = g.broker.order(req.symbol, req.side, req.qty, req.price)
    return {"ok": True, "fill": fill}

@router.get("/paper/positions")
def paper_positions():
    g = get_guard()
    return {"ok": True, "positions": g.broker.positions}

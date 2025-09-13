from fastapi import Depends
from fastapi import APIRouter
import os
from .models import PaperOrder
from .state import get_guard
from .secure import require_csrf

router = APIRouter()

@router.get("/meta")
def meta():
    return {"ok": True, "network": os.getenv("HL_NETWORK", "testnet"), "note": "stub meta until HL SDK wired"}

@router.get("/user")
def user():
    return {"ok": True, "account": os.getenv("HL_ACCOUNT_ADDRESS", None), "note": "stub user until HL SDK wired"}

# --- Paper trading ---
@router.post("/paper/order")
def paper_order(order: PaperOrder, _: bool = Depends(require_csrf)):
    g = get_guard()
    # Even in paper, require explicit ARM to prevent accidental orders
    if not g.armed:
        return {"ok": False, "error": "DISARMED"}
    return g.broker.place(symbol=order.symbol, side=order.side, qty=order.qty, price=order.price)

@router.get("/paper/positions")
def paper_positions():
    return {"ok": True, "positions": get_guard().broker.get_positions()}

@router.get("/paper/trades")
def paper_trades():
    return {"ok": True, "trades": get_guard().broker.get_trades()}

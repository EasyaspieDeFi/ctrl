import os
from fastapi import APIRouter, Header, HTTPException
from .models import OrderRequest
from .state import get_guard

router = APIRouter(prefix="/hl/paper", tags=["hl-paper"])

def _check_csrf(csrf: str | None):
    want = os.getenv("CTRL_CSRF_KEY", "")
    if not want:
        return  # allow if unset (dev)
    if not csrf or csrf != want:
        raise HTTPException(status_code=403, detail="CSRF")

@router.get("/positions")
def positions():
    g = get_guard()
    return {"ok": True, "positions": g.broker.positions}

@router.post("/order")
def order(body: OrderRequest, x_ctrl_csrf: str | None = Header(default=None, convert_underscores=False)):
    _check_csrf(x_ctrl_csrf)
    g = get_guard()
    if not g.armed:
        raise HTTPException(status_code=409, detail="Not armed")
    fill = g.broker.order(body.symbol, body.side, body.qty, body.price)
    return {"ok": True, "fill": fill}

@router.post("/flat/{symbol}")
def flat(symbol: str, x_ctrl_csrf: str | None = Header(default=None, convert_underscores=False)):
    _check_csrf(x_ctrl_csrf)
    g = get_guard()
    if not g.armed:
        raise HTTPException(status_code=409, detail="Not armed")
    fill = g.broker.flat(symbol)
    return {"ok": True, "fill": fill}

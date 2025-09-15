from typing import Optional
from .hl_client import HLClient
from .config import SUPPORTED, QTY_MIN, LIVE_MODE


def normalize_symbol(sym: str) -> str:
    s = sym.strip().upper()
    if not s.endswith("-PERP"):
        s += "-PERP"
    return s


def is_supported(symbol: str) -> bool:
    return symbol.strip().upper() in SUPPORTED


def build_order(symbol: str, side: str, qty: float, price: Optional[float], live: bool) -> dict:
    if qty < QTY_MIN:
        raise ValueError(f"qty too small (min {QTY_MIN})")

    if live:
        # Default MARKET unless a real limit price is provided (not 1)
        if price is not None and price > 0 and price != 1:
            return {"symbol": normalize_symbol(symbol), "side": side, "qty": qty, "type": "limit", "price": price}
        else:
            return {"symbol": normalize_symbol(symbol), "side": side, "qty": qty, "type": "market"}
    else:
        # Paper mode echoes a “virtual fill”
        return {"symbol": symbol.upper(), "side": side, "qty": qty, "price": price or 1, "type": "paper"}


async def place_order(client: HLClient, *, symbol: str, side: str, qty: float, price: Optional[float], live: bool):
    if not is_supported(symbol):
        raise ValueError(f"symbol {symbol} not supported (add to SUPPORTED in config.py)")

    body = build_order(symbol, side, qty, price, live)
    if body["type"] == "paper":
        # simulate an immediate fill
        return {
            "ok": True,
            "fill": {
                "ts": __import__("time").time_ns() // 1_000_000,
                "symbol": symbol.upper(),
                "side": side,
                "qty": qty,
                "price": body.get("price", 1),
                "pos_after": qty if side == "buy" else -qty,
            },
        }

    # Live route
    try:
        res = await client.place_order(body)
        return {"ok": True, "order": res}
    except Exception as e:
        return {"ok": False, "error": str(e)}


async def panic_close(client: HLClient):
    """
    Close all open positions at market.
    - In paper mode: return a harmless no-op result.
    - In live mode: try to fetch positions; if the endpoint is missing (404), treat as no open positions.
    """
    # Paper: don't call exchange at all
    if not LIVE_MODE:
        return {"ok": True, "results": [], "mode": "paper"}

    # Live: fetch positions, tolerate 404/missing endpoint
    try:
        pos = await client.get_positions()
    except Exception as e:
        msg = str(e)
        if "404" in msg or "Not Found" in msg:
            # No positions endpoint available; assume nothing to close
            return {"ok": True, "results": [], "note": "positions endpoint not found"}
        return {"ok": False, "error": msg}

    results = []
    for p in (pos or []):
        try:
            # Be tolerant of different payload shapes
            symbol = (p.get("symbol") or p.get("market") or "").upper()
            side_field = str(p.get("side", "")).lower()
            qty_val = p.get("qty", p.get("size", 0))
            qty = abs(float(qty_val or 0))
            if qty <= 0 or not symbol:
                continue

            # If position side is "long", we SELL to close; otherwise BUY to close
            side = "sell" if side_field in ("long", "buy", "longs") else "buy"

            order = build_order(symbol, side, qty, price=None, live=True)
            res = await client.place_order(order)
            results.append({"symbol": symbol, "ok": True, "result": res})
        except Exception as e:
            results.append({"symbol": p.get("symbol", ""), "ok": False, "error": str(e)})

    return {"ok": True, "results": results}


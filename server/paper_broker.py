def build_order(symbol: str, side: str, qty: float, price: float | None = None, live: bool = False):
    """Construct order dict for live vs paper mode."""
    if live:
        # Default to MARKET unless a real price is supplied
        if price and price > 0 and price != 1:
            return {
                "symbol": normalize_symbol(symbol),
                "side": side,
                "qty": qty,
                "type": "limit",
                "price": price
            }
        else:
            return {
                "symbol": normalize_symbol(symbol),
                "side": side,
                "qty": qty,
                "type": "market"
            }
    else:
        # paper fill for testing
        return {
            "symbol": symbol.upper(),
            "side": side,
            "qty": qty,
            "price": price or 1,
            "type": "paper"
        }

def normalize_symbol(sym: str) -> str:
    s = sym.strip().upper()
    if not s.endswith("-PERP"):
        s += "-PERP"
    return s

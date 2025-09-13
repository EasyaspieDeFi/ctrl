from dataclasses import dataclass, field
from typing import Dict, List, Any
from time import time

@dataclass
class PaperBroker:
    positions: Dict[str, float] = field(default_factory=dict)  # symbol -> size
    trades: List[dict] = field(default_factory=list)           # append-only

    def place(self, *, symbol: str, side: str, qty: float, price=None) -> dict:
        # super simple: market fills at given price or synthetic mid
        px = float(price) if price is not None else 1.0  # you can swap in a meta price later
        signed = qty if side == "buy" else -qty
        self.positions[symbol] = self.positions.get(symbol, 0.0) + signed
        fill = {
            "ts": int(time()*1000),
            "symbol": symbol,
            "side": side,
            "qty": qty,
            "price": px,
            "pos_after": self.positions[symbol],
        }
        self.trades.append(fill)
        return {"ok": True, "fill": fill}

    def get_positions(self) -> Dict[str, float]:
        return dict(self.positions)

    def get_trades(self) -> List[dict]:
        return list(self.trades[-100:])  # last 100

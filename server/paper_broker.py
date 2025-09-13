from dataclasses import dataclass, field
from time import time
from typing import Dict

@dataclass
class PaperBroker:
    positions: Dict[str, float] = field(default_factory=dict)

    def _px(self, symbol: str, price: float | None) -> float:
        return float(price) if price is not None else 1.0

    def order(self, symbol: str, side: str, qty: float, price: float | None = None):
        px = self._px(symbol, price)
        pos = self.positions.get(symbol, 0.0)
        if side == "buy":
            pos += qty
        else:
            pos -= qty
        self.positions[symbol] = pos
        return {
            "ts": int(time()*1000),
            "symbol": symbol,
            "side": side,
            "qty": qty,
            "price": px,
            "pos_after": pos,
        }

import os
from dataclasses import dataclass

@dataclass
class HLApiBroker:
    def __post_init__(self):
        self.network = os.getenv("HL_NETWORK", "testnet")
        self.key     = os.getenv("HL_API_KEY")
        self.secret  = os.getenv("HL_API_SECRET")
        self.base    = os.getenv("HL_API_BASE", "").strip() or "https://api.hyperliquid.xyz"
        self.dry     = os.getenv("HL_DRY_RUN","1").lower() in ("1","true","yes","y")

    def ready(self):
        return bool(self.key and self.secret)

    # ---- Replace these with actual HL endpoints when you’re ready ----
    def order(self, symbol: str, side: str, qty: float, price: float|None=None):
        if self.dry:
            return {"dry_run": True, "network": self.network, "symbol": symbol,
                    "side": side, "qty": qty, "price": price}
        raise NotImplementedError("Wire the real HL order API here")

    def positions(self):
        if self.dry:
            return {"dry_run": True, "positions": {}}
        raise NotImplementedError("Wire the real HL positions API here")

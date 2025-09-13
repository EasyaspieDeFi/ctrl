# Paper broker that simulates fills; doubles as a facade for real broker later.
from typing import Optional, Dict, Any
from models import OrderRequest

class PaperBroker:
    def __init__(self):
        pass

    def place_market(self, order: OrderRequest, dry_run: bool = False) -> Dict[str, Any]:
        # In the future, if not dry_run, call your real exchange here
        symbol = order.symbol.split(":")[-1]  # allow "HL:ETH" or just "ETH"
        result = {
            "symbol": symbol,
            "side": order.side,
            "qty": order.qty,
            "price": None,
            "status": "ACK",
            "dry_run": dry_run,
        }
        print(f"[BROKER:{'DRY' if dry_run else 'LIVE'}] MARKET => {result}")
        return result

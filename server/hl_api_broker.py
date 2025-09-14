# /opt/controller-trader-ctrl/server/hl_api_broker.py
import os
from hyperliquid.info import Info
from hyperliquid.utils import constants
from hyperliquid.exchange import Exchange

class HLApiBroker:
    def __init__(self):
        self.network = os.getenv("HL_NETWORK", "testnet")
        self.dry = os.getenv("HL_DRY_RUN", "1").lower() in ("1", "true", "yes", "y")
        self.sk = os.getenv("HL_PRIVATE_KEY")  # required for live trading

        if self.network == "mainnet":
            self.api_url = constants.MAINNET_API_URL
        else:
            self.api_url = constants.TESTNET_API_URL

        # info always safe to use (no signing)
        self.info = Info(self.api_url, skip_ws=True)

        # only build Exchange if we have a private key
        self.exchange = None
        if not self.dry and self.sk:
            self.exchange = Exchange(self.api_url, self.sk)

    def place_market(self, symbol: str, side: str, qty: float):
        """
        Market order (buy/sell). Dry-run returns a dict.
        """
        if self.dry or not self.exchange:
            return {
                "dry_run": True,
                "network": self.network,
                "symbol": symbol,
                "side": side,
                "qty": qty,
                "price": None,
            }

        # live order
        is_buy = side.lower() == "buy"
        try:
            result = self.exchange.market_order(symbol, is_buy, qty)
            return {
                "dry_run": False,
                "network": self.network,
                "symbol": symbol,
                "side": side,
                "qty": qty,
                "result": result,
            }
        except Exception as e:
            return {
                "ok": False,
                "error": str(e),
                "symbol": symbol,
                "side": side,
                "qty": qty,
            }

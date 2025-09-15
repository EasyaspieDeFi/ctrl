import os
import httpx

HL_BASE = os.getenv("HL_BASE", "https://api.hyperliquid.xyz")
HL_KEY  = os.getenv("HL_API_KEY", "")
HL_SEC  = os.getenv("HL_API_SECRET", "")

class HLClient:
    def __init__(self):
        self.session = httpx.AsyncClient(timeout=10)
        # If HL needs headers/signing, add it here.
        self.headers = {
            "Authorization": f"Bearer {HL_KEY}" if HL_KEY else ""
        }

    async def list_markets(self):
        # Adapt to actual endpoint shape
        r = await self.session.get(f"{HL_BASE}/v1/markets", headers=self.headers)
        r.raise_for_status()
        return r.json()

    async def get_positions(self):
        r = await self.session.get(f"{HL_BASE}/v1/positions", headers=self.headers)
        r.raise_for_status()
        return r.json()  # expected: [{symbol, qty, side}, ...]

    async def place_order(self, order: dict):
        # Adapt URL/body to HL spec
        r = await self.session.post(f"{HL_BASE}/v1/order", json=order, headers=self.headers)
        if r.status_code >= 400:
            try:
                data = r.json()
            except Exception:
                data = {"error": r.text}
            raise RuntimeError(f"order failed: {data}")
        return r.json()

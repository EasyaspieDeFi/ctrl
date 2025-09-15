import os

LIVE_MODE = os.getenv("LIVE_MODE", "false").lower() in ("1", "true", "yes")
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

# Trading defaults
SUPPORTED = ["ETH", "BTC", "SOL", "HYPE"]   # add more here
QTY_MIN = 0.0001
TRIGGER_AXIS_THRESHOLD = 0.6   # analog trigger threshold for “pressed”
PANIC_DEBOUNCE_SEC = 0.30      # 300ms

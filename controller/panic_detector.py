# controller/panic_detector.py
import time
from dataclasses import dataclass

@dataclass
class HoldConfig:
    PANIC_BUTTON_INDEX: int = 13  # D-pad Down (adjust if your index differs)
    HOLD_MS: int = 700            # how long to hold before firing
    DEBOUNCE_MS: int = 1000       # cooldown after it fires
    LOG_DEBUG: bool = False

class HoldToPanic:
    """
    Fires when PANIC_BUTTON_INDEX is continuously True for HOLD_MS.
    Requires a per-frame snapshot of button states (list[bool]).
    """
    def __init__(self, cfg: HoldConfig = HoldConfig()):
        self.cfg = cfg
        self._down_since: float | None = None
        self._last_fire: float = 0.0
        self._last_seen: bool = False

    def update(self, buttons: list[bool]) -> bool:
        now = time.time()
        debounced = (now - self._last_fire) * 1000 < self.cfg.DEBOUNCE_MS

        is_down = False
        try:
            is_down = bool(buttons[self.cfg.PANIC_BUTTON_INDEX])
        except Exception:
            is_down = False

        # Track first time we see it down
        if is_down:
            if self._down_since is None:
                self._down_since = now
                if self.cfg.LOG_DEBUG:
                    print("[panic] button down start")
            else:
                held_ms = (now - self._down_since) * 1000
                if not debounced and held_ms >= self.cfg.HOLD_MS:
                    self._last_fire = now
                    if self.cfg.LOG_DEBUG:
                        print(f"[panic] long-press fired after {int(held_ms)} ms")
                    # reset to avoid multiple fires during the same hold
                    self._down_since = now  # keep 'down' but reset threshold window
                    return True
        else:
            if self._down_since is not None and self.cfg.LOG_DEBUG and self._last_seen:
                print("[panic] button released")
            self._down_since = None

        self._last_seen = is_down
        return False

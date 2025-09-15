# controller/gamepad_loop.py
"""
Gamepad loop with PANIC on a single press of D-pad Down.

Requires your read_state_callable() to return:
    (buttons: list[bool], axes: list[float])
We compute edges and trigger PANIC the moment PANIC_BTN goes True.
"""

import os
import time
import asyncio
import httpx
from typing import List

# ---- Config (override with env if needed) ----
API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
PANIC_BTN = int(os.getenv("PANIC_BTN", "13"))            # D-pad Down by default
DEBOUNCE_SEC = float(os.getenv("DEBOUNCE_SEC", "0.50"))  # 500 ms cooldown

_last_fire_ts = 0.0

async def send_panic():
    async with httpx.AsyncClient(timeout=5) as s:
        r = await s.post(f"{API_BASE}/api/panic-close")
        r.raise_for_status()
        print("PANIC RESULT:", r.json())

def _compute_just_pressed(curr: List[bool], prev: List[bool]) -> List[int]:
    """Return indices that transitioned False -> True this frame."""
    n = max(len(curr), len(prev))
    out = []
    for i in range(n):
        c = curr[i] if i < len(curr) else False
        p = prev[i] if i < len(prev) else False
        if c and not p:
            out.append(i)
    return out

async def loop(read_state_callable):
    """
    Your read_state_callable must return (buttons, axes) each frame.
    - buttons: list[bool]
    - axes:    list[float] (ignored here)
    """
    print("Polling started. Press any controller button.")
    prev_buttons: List[bool] = []

    while True:
        try:
            buttons, axes = read_state_callable()
        except Exception as e:
            print("read_state_callable error:", e)
            await asyncio.sleep(0.05)
            continue

        if not isinstance(buttons, list):
            buttons = list(buttons)

        # Edge detection & logging
        just_pressed = _compute_just_pressed(buttons, prev_buttons)
        for idx in just_pressed:
            print(f"Button {idx} pressed")

            # PANIC on single press of PANIC_BTN
            if idx == PANIC_BTN:
                global _last_fire_ts
                now = time.time()
                if now - _last_fire_ts >= DEBOUNCE_SEC:
                    _last_fire_ts = now
                    print("PANIC: Closing all positions…")
                    # fire without blocking the input loop
                    asyncio.create_task(send_panic())

        prev_buttons = buttons[:]  # copy for next frame
        await asyncio.sleep(0.02)  # ~50 Hz

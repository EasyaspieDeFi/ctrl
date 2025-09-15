# controller/gamepad.py
import time
import asyncio
import httpx
from typing import Iterable, Optional, Dict

from .hotkeys import (
    L1_BUTTONS, R1_BUTTONS, LT_BUTTONS, RT_BUTTONS,
    LT_AXIS_INDEX, RT_AXIS_INDEX,
    TRIGGER_AXIS_THRESHOLD, PANIC_WINDOW_SEC, PANIC_DEBOUNCE_SEC,
)
from ..server.config import API_BASE_URL  # if config is under server/
# If your config is under server/config.py. If not, change to: from ..config import API_BASE_URL

class PanicComboDetector:
    """
    Tracks state/timestamps for LT + RT + L1 + R1 and fires when all four are pressed
    within PANIC_WINDOW_SEC, using both button events and analog axes.
    """
    def __init__(self):
        self.last_pressed: Dict[str, float] = {"LT": 0.0, "RT": 0.0, "L1": 0.0, "R1": 0.0}
        self._last_fire: float = 0.0

    def _mark(self, name: str):
        self.last_pressed[name] = time.time()

    def on_button_event(self, button_index: int, pressed: bool):
        if not pressed:
            return
        if button_index in LT_BUTTONS:
            self._mark("LT")
        if button_index in RT_BUTTONS:
            self._mark("RT")
        if button_index in L1_BUTTONS:
            self._mark("L1")
        if button_index in R1_BUTTONS:
            self._mark("R1")

    def on_axes_snapshot(self, axes: Iterable[float]):
        axes = list(axes or [])
        # Treat analog triggers as pressed if beyond threshold
        if len(axes) > LT_AXIS_INDEX and axes[LT_AXIS_INDEX] is not None:
            if float(axes[LT_AXIS_INDEX]) > TRIGGER_AXIS_THRESHOLD:
                self._mark("LT")
        if len(axes) > RT_AXIS_INDEX and axes[RT_AXIS_INDEX] is not None:
            if float(axes[RT_AXIS_INDEX]) > TRIGGER_AXIS_THRESHOLD:
                self._mark("RT")

    def check_and_maybe_fire(self, now: Optional[float] = None) -> (bool, str):
        """
        Returns (fired, reason_or_debug).
        Fires if all four controls were pressed within the window and debounce passed.
        When it does NOT fire, returns a helpful debug string.
        """
        t = now or time.time()
        window = PANIC_WINDOW_SEC
        missing = []
        for name in ("LT", "RT", "L1", "R1"):
            if t - self.last_pressed[name] > window:
                missing.append(name)

        if missing:
            return (False, f"combo not ready; missing/too old: {','.join(missing)}")

        if (t - self._last_fire) < PANIC_DEBOUNCE_SEC:
            return (False, "combo debounced")

        self._last_fire = t
        return (True, "combo fired")


async def send_panic_close(session: httpx.AsyncClient, api_base: str):
    r = await session.post(f"{api_base}/api/panic-close", timeout=5.0)
    r.raise_for_status()
    return r.json()


async def poll_gamepad(read_inputs_callable, api_base: str = API_BASE_URL, symbol="ETH", qty=0.001, price=None):
    """
    read_inputs_callable() must return:
        - events: a list of tuples like ("button", index, pressed_bool) and/or ("axes", [floats])
                  You can adapt your existing reader: push a single ("axes", axes) per frame,
                  and ("button", idx, True/False) for edges.
    """
    detector = PanicComboDetector()
    async with httpx.AsyncClient() as s:
        print("Polling started. Press any controller button.")
        while True:
            events = read_inputs_callable()  # ← integrate your current input source here
            # Accept either a single tuple or a list:
            if isinstance(events, tuple):
                events = [events]

            had_axes = False
            for ev in events:
                if not ev:
                    continue
                if ev[0] == "button":
                    _, idx, pressed = ev
                    # Keep your existing log:
                    if pressed:
                        print(f"Button {idx} pressed")
                    detector.on_button_event(int(idx), bool(pressed))
                elif ev[0] == "axes":
                    _, axes = ev
                    had_axes = True
                    detector.on_axes_snapshot(axes)

            # If your reader doesn’t emit axes every frame, you can call a separate getter here
            if not had_axes and hasattr(read_inputs_callable, "axes"):
                detector.on_axes_snapshot(read_inputs_callable.axes())

            fired, info = detector.check_and_maybe_fire()
            if fired:
                print("PANIC COMBO → closing all positions")
                try:
                    res = await send_panic_close(s, api_base)
                    print("PANIC RESULT:", res)
                except Exception as e:
                    print("PANIC error:", e)
            else:
                # Helpful one-line debug when any of the four isn't fresh
                # Comment this out if it becomes too chatty:
                # print(f"[panic debug] {info}")
                pass

            await asyncio.sleep(0.02)  # ~50 Hz

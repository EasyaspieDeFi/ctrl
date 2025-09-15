# controller/hotkeys.py

# Some drivers map bumpers as 4/5; others as 10/11 (seen in your log)
L1_BUTTONS = {4, 10}
R1_BUTTONS = {5, 11}

# Triggers: many pads map them as buttons 6/7; some as axes (e.g., axes[2], axes[5])
LT_BUTTONS = {6}
RT_BUTTONS = {7}

# Axis indices to also treat as “pressed if > threshold”
LT_AXIS_INDEX = 2
RT_AXIS_INDEX = 5

# Analog trigger threshold for “pressed”
TRIGGER_AXIS_THRESHOLD = 0.6

# Max time window for “simultaneous” presses (seconds)
PANIC_WINDOW_SEC = 0.35

# Debounce to prevent rapid re-firing (seconds)
PANIC_DEBOUNCE_SEC = 0.75

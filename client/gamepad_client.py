import os, requests, time
from inputs import get_gamepad

API = os.getenv("CONTROLLER_API_BASE", "http://127.0.0.1:8080/api")

def send_pad_event(evt):
    url = f"{API}/pad/event"
    print("[PAD] POST ->", url, evt)
    r = requests.post(url, json=evt, timeout=3)
    r.raise_for_status()

print("Polling gamepad...")
while True:
    events = get_gamepad()
    for e in events:
        if e.ev_type == "Key" and e.state == 1:  # button pressed
            evt = {"idx": 0, "button": e.code, "type": "press", "value": 1}
            send_pad_event(evt)
        elif e.ev_type == "Key" and e.state == 0:  # button released
            evt = {"idx": 0, "button": e.code, "type": "release", "value": 0}
            send_pad_event(evt)
    time.sleep(0.01)

// Maps controller inputs → API calls. PANIC on D-pad Down (index 13).
(function () {
  // Button map (Xbox-style indices; your logs showed DPAD_DOWN = 13)
  const BTN = {
    A:0, B:1, X:2, Y:3,
    LB:4, RB:5,
    BACK:8, START:9,
    GUIDE:10, LSTICK:11, RSTICK:12,
    DPAD_UP:12, DPAD_DOWN:13, DPAD_LEFT:14, DPAD_RIGHT:15
  };

  // UI helpers (optional)
  const log = window.log || ((...a)=>console.log(...a));
  const getQtyInput = () =>
    document.querySelector('#qty') ||
    document.querySelector('input[name="qty"]') ||
    document.querySelector('input[data-role="qty"]');

  // State
  let armed = false;

  async function arm(on) {
    try {
      const r = await API.arm(on);
      armed = !!r.armed;
      log(`${on ? 'ARM ON' : 'ARM OFF'} → ${JSON.stringify(r)}`);
    } catch (e) {
      log(`${on ? 'ARM ON' : 'ARM OFF'} failed: ${e}`);
    }
  }

  function getSymbol() {
    if (typeof window.getSelectedSymbol === 'function') return window.getSelectedSymbol();
    const sel =
      document.querySelector('#symbol') ||
      document.querySelector('select[name="symbol"]') ||
      document.querySelector('select[data-role="symbol"]');
    return sel ? sel.value : 'ETH';
  }

  function getQty() {
    const el = getQtyInput();
    const v = el ? parseFloat(el.value || el.getAttribute('value') || '0.001') : 0.001;
    return isFinite(v) && v > 0 ? v : 0.001;
  }

  function setQty(v) {
    const el = getQtyInput();
    if (el) el.value = String(v);
    log(`Qty ${v >= (getQty()||0) ? '↑' : '↓'}`);
  }

  async function order(side) {
    try {
      const r = await API.order({ symbol: getSymbol(), side, qty: getQty() });
      if (r.ok === false) throw new Error(r.error || 'order failed');
      log(`${side.toUpperCase()} → ${JSON.stringify(r)}`);
    } catch (e) {
      log(`${side.toUpperCase()} failed: ${e}`);
    }
  }

  async function panic() {
    try {
      const r = await API.panic();
      log(`PANIC → ${JSON.stringify(r)}`);
    } catch (e) {
      log(`PANIC failed: ${e}`);
    }
  }

  // Qty bump helpers (± step or +/-1 step from a “step” input)
  function bumpQty(dir) {
    const el = getQtyInput();
    const stepEl =
      document.querySelector('#qtyStep') ||
      document.querySelector('input[name="qtyStep"]') ||
      document.querySelector('input[data-role="qty-step"]');

    const step = stepEl ? parseFloat(stepEl.value || stepEl.getAttribute('value') || '0.001') : 0.001;
    const cur  = getQty();
    const next = Math.max(0, parseFloat((cur + dir * step).toFixed(8)));
    setQty(next);
  }

  // Expose a single-press PANIC on D-pad Down, plus basic mapping
  const prior = window.onGamepadFrame;
  window.onGamepadFrame = async (buttons, axes, justPressed) => {
    if (typeof prior === 'function') {
      try { prior(buttons, axes, justPressed); } catch (e) { console.error(e); }
    }
    if (!Array.isArray(justPressed)) return;

    for (const i of justPressed) {
      switch (i) {
        case BTN.A:         order('buy'); break;
        case BTN.B:         order('sell'); break;
        case BTN.LB:        bumpQty(-1);  break;
        case BTN.RB:        bumpQty(+1);  break;
        case BTN.START:     arm(true);    break;  // ARM ON
        case BTN.BACK:      arm(false);   break;  // ARM OFF
        case BTN.DPAD_DOWN: panic();      break;  // PANIC
        default: break;
      }
    }
  };

  // Optional: boot ping so Console shows connection on load
  window.API_bootPing && window.API_bootPing(log);
})();

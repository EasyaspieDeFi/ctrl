// web/testpad.js
// App logic: panic on single press of D-pad Down; keep your ARM/BUY/SELL flow intact via /api/*.

(function () {
  // Helpers pulled from index.html if present
  const jpost = async (path, body) => {
    // index.html routes /arm to /api/arm etc.; keep same convention:
    const url = path.startsWith('/api/') ? path : `/api${path}`;
    const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) });
    return r.json();
  };
  const log = window.log || ((...a) => console.log(...a));

  // --- PANIC on single press of D-pad Down ---
  const PANIC_BTN = 13;     // change if your Down is a different index
  const DEBOUNCE_MS = 800;
  let lastPanicAt = 0;

  async function panicClose() {
    try {
      log('PANIC: Closing all positions…');
      const res = await jpost('/panic-close', {});
      log('PANIC RESULT → ' + JSON.stringify(res));
    } catch (e) {
      log('PANIC failed: ' + e);
    }
  }

  // Quantity step bindings you already use (L1/L2 etc.) can live elsewhere;
  // we won’t touch them here, just panic on D-pad Down.
  window.onGamepadFrame = function (buttons, axes, justPressed) {
    for (const idx of justPressed) {
      // Panic on single press
      if (idx === PANIC_BTN) {
        const now = Date.now();
        if (now - lastPanicAt > DEBOUNCE_MS) {
          lastPanicAt = now;
          void panicClose();
        }
      }
    }
  };
})();

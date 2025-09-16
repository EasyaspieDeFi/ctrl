// Lightweight Gamepad poller → calls window.onGamepadFrame(buttons, axes, justPressed)
(function () {
  const POLL_MS = 16;
  let prevButtons = [];

  function getState() {
    const pads = navigator.getGamepads ? navigator.getGamepads() : [];
    const gp = pads && pads[0];
    if (!gp) return { buttons: [], axes: [] };
    const buttons = gp.buttons.map(b => ({ pressed: !!b.pressed, value: +b.value || 0 }));
    const axes = gp.axes ? gp.axes.slice() : [];
    return { buttons, axes };
  }

  function computeJustPressed(curr, prev) {
    const out = [];
    const n = Math.max(curr.length, prev.length);
    for (let i = 0; i < n; i++) {
      const c = curr[i]?.pressed || false;
      const p = prev[i]?.pressed || false;
      if (c && !p) out.push(i);
    }
    return out;
  }

  function tick() {
    const { buttons, axes } = getState();
    const justPressed = computeJustPressed(buttons, prevButtons);

    // Edge log (optional): if window.log exists, use it
    for (const idx of justPressed) {
      if (window.log) window.log(`Button ${idx} pressed`);
      else console.log(`Button ${idx} pressed`);
    }

    if (typeof window.onGamepadFrame === 'function') {
      try { window.onGamepadFrame(buttons, axes, justPressed); }
      catch (e) { console.error('onGamepadFrame error', e); }
    }

    prevButtons = buttons;
    setTimeout(tick, POLL_MS);
  }

  function start() {
    if (window.log) window.log('Polling started. Press any controller button.');
    else console.log('Polling started. Press any controller button.');
    tick();
  }

  window.addEventListener('gamepadconnected', start);
  // If already connected (Chrome), kick off shortly after load
  setTimeout(() => {
    const pads = navigator.getGamepads ? navigator.getGamepads() : [];
    if (pads && pads[0]) start();
  }, 250);
})();


(() => {
  const logEl = document.getElementById('log');
  const log = (m) => { logEl.textContent += m + "\n"; console.log('[testpad]', m); };
  let started = false, chosen;

  window.addEventListener('gamepadconnected', e => log('event: connected ' + e.gamepad.id));
  window.addEventListener('gamepaddisconnected', e => log('event: disconnected ' + e.gamepad.id));

  document.getElementById('start').addEventListener('click', () => {
    started = true;
    log('started polling… now PRESS ANY BUTTON on the pad');
  });

  function frame() {
    if (started) {
      const pads = (navigator.getGamepads ? Array.from(navigator.getGamepads()) : []).filter(Boolean);
      if (!chosen && pads.length) {
        chosen = pads.find(p => p.mapping === 'standard') || pads[0];
        if (chosen) log(`detected: ${chosen.id} (index ${chosen.index}, buttons=${chosen.buttons.length}, axes=${chosen.axes.length}, mapping=${chosen.mapping||'n/a'})`);
      }
      if (chosen) {
        const b = chosen.buttons.map((x,i)=>x.pressed?i:null).filter(x=>x!==null);
        if (b.length) log('buttons pressed: ' + b.join(','));
      }
    }
    requestAnimationFrame(frame);
  }
  frame();
})();

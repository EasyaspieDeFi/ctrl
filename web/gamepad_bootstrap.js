(() => {
  // Write to your on-page log() if present, else console
  const pageLog = (m) => (window.log ? window.log(m) : console.log('[gp]', m));

  let started = false, announced = false, chosen;

  function startPolling(manual = false) {
    if (started) return;
    started = true;
    pageLog('Gamepad polling started' + (manual ? ' (manual)' : '') + '… press any controller button');
    requestAnimationFrame(function loop() {
      const pads = navigator.getGamepads ? Array.from(navigator.getGamepads()).filter(Boolean) : [];
      if (!announced && pads.length) {
        chosen = pads.find(p => p.mapping === 'standard') || pads[0];
        if (chosen) {
          announced = true;
          window.__pad = chosen;
          pageLog(`Detected gamepad: ${chosen.id} (index ${chosen.index}, buttons ${chosen.buttons.length}, axes ${chosen.axes.length}, mapping=${chosen.mapping||'n/a'})`);
          window.dispatchEvent(new CustomEvent('pad:connected', { detail: { id: chosen.id, index: chosen.index } }));
        }
      }
      // Keep looping even after detection; your app reads buttons elsewhere
      requestAnimationFrame(loop);
    });
  }

  // Visible UI so you can explicitly trigger a user gesture even if the app stops propagation
  function addKickButton() {
    if (document.getElementById('gp-kick')) return;
    const b = document.createElement('button');
    b.id = 'gp-kick';
    b.textContent = 'Enable Controller';
    Object.assign(b.style, {
      position:'fixed', right:'16px', bottom:'16px',
      zIndex: 999999, padding:'10px 14px', borderRadius:'10px',
      boxShadow:'0 2px 10px rgba(0,0,0,.2)', border:'1px solid #ddd',
      background:'#fff', cursor:'pointer', font:'14px system-ui, sans-serif'
    });
    b.addEventListener('click', () => startPolling(true), { capture:true });
    document.body.appendChild(b);
  }

  // Treat ANY user gesture as permission; use capture so stopPropagation doesn't block us
  ['click','pointerdown','keydown','touchstart'].forEach(evt =>
    window.addEventListener(evt, () => startPolling(false), { capture:true, once:true, passive:true })
  );

  // Native events from the browser
  window.addEventListener('gamepadconnected', e => { pageLog('Event: gamepadconnected ' + e.gamepad.id); startPolling(false); }, { capture:true });
  window.addEventListener('gamepaddisconnected', e => { pageLog('Event: gamepaddisconnected ' + e.gamepad.id); started=false; announced=false; chosen=undefined; }, { capture:true });

  // Add the visible button after DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', addKickButton, { once:true });
  } else {
    addKickButton();
  }

  // Absolute last resort: start after a short delay if the page already had interaction
  setTimeout(() => {
    if (!started && (document.hasFocus() || document.visibilityState === 'visible')) {
      pageLog('FYI: auto-arming gamepad polling after delay');
      startPolling(false);
    }
  }, 1500);
})();

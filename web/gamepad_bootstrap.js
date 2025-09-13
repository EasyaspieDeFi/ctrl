(() => {
  const CSRF = '97fb219f44502d27f7a428dc3dec2112';
  const pageLog = (m) => (window.log ? window.log(m) : console.log('[gp]', m));

  async function api(path, opts={}) {
    const res = await fetch('/api'+path, {
      credentials: 'include',  // works fine with Basic Auth
      headers: {'X-CTRL-CSRF': CSRF, 'Content-Type':'application/json'},
      ...opts,
    });
    if (!res.ok) throw new Error('HTTP '+res.status);
    return res.json();
  }

  // convenience actions (call these on button press)
  window.ctrlApi = {
    status: () => api('/status'),
    armOn:  () => api('/arm/on',  {method:'POST'}),
    armOff: () => api('/arm/off', {method:'POST'}),
    buy: (symbol, qty, price=null) =>
      api('/hl/paper/order', {method:'POST', body: JSON.stringify({symbol, side:'buy', qty, price})}),
    sell: (symbol, qty, price=null) =>
      api('/hl/paper/order', {method:'POST', body: JSON.stringify({symbol, side:'sell', qty, price})}),
    positions: () => api('/hl/paper/positions'),
  };

  // minimal polling to prove it works without touching your UI wiring:
  let started=false, chosen;
  function poll() {
    if (!started) return;
    const pads = (navigator.getGamepads && navigator.getGamepads()) ? Array.from(navigator.getGamepads()).filter(Boolean) : [];
    if (!chosen && pads.length) chosen = pads.find(p=>p.mapping==='standard') || pads[0];
    if (chosen) {
      const b = chosen.buttons.map((x,i)=>x.pressed?i:null).filter(i=>i!==null);
      if (b.includes(0)) { // A -> buy tiny
        window.ctrlApi.buy('BTC-PERP', 0.001).then(r=>pageLog('BUY', r)).catch(e=>pageLog('BUY fail', e));
      }
      if (b.includes(1)) { // B -> sell tiny
        window.ctrlApi.sell('BTC-PERP', 0.001).then(r=>pageLog('SELL', r)).catch(e=>pageLog('SELL fail', e));
      }
      if (b.includes(9)) { // START -> toggle arm
        window.ctrlApi.status().then(s => {
          const go = s.armed ? 'off' : 'on';
          return window.ctrlApi['arm'+(go==='on'?'On':'Off')]().then(r=>pageLog('ARM '+go.toUpperCase(), r));
        }).catch(e=>pageLog('ARM fail', e));
      }
    }
    requestAnimationFrame(poll);
  }
  window.startGamepad = () => { started=true; pageLog('Polling gamepad...'); poll(); };
})();

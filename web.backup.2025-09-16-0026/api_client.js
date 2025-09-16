// Minimal client for your FastAPI. Defaults to same-origin /api.
(function () {
  const API = {};
  let BASE = `${location.origin}/api`;

  API.getBase = () => BASE;
  API.setBase = (u) => { BASE = String(u).replace(/\/+$/,''); };

  async function jget(path) {
    const r = await fetch(`${BASE}${path}`, { credentials: 'omit' });
    if (!r.ok) throw new Error(`${path} ${r.status}`);
    return r.json();
  }
  async function jpost(path, body) {
    const r = await fetch(`${BASE}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'omit',
      body: JSON.stringify(body ?? {})
    });
    if (!r.ok) throw new Error(`${path} ${r.status}`);
    return r.json();
  }

  API.ping      = () => jget('/ping');
  API.symbols   = () => jget('/symbols');
  API.status    = () => jget('/status');
  API.arm       = (armed) => jpost('/arm', { armed, enabled: armed }); // compat
  API.order     = (o) => jpost('/order', o); // {symbol, side, qty, price?}
  API.panic     = () => jpost('/panic-close');

  // Export
  window.API = API;

  // Optional: quick boot ping log helper
  window.API_bootPing = async (logFn) => {
    try {
      const r = await API.ping();
      logFn && logFn(`Boot ping → ${JSON.stringify(r)}`);
    } catch (e) {
      logFn && logFn(`Boot ping error ${e}`);
    }
  };
})();

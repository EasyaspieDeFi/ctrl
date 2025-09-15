// Populate the Symbol dropdown from /api/symbols (ensures HYPE shows up)
(function () {
  async function populate() {
    // Try common selectors; adjust if your select has a different id/name.
    const sel =
      document.querySelector('#symbol') ||
      document.querySelector('select[name="symbol"]') ||
      document.querySelector('select[data-role="symbol"]');

    if (!sel) return;

    // keep current selection if present
    const current = sel.value || sel.getAttribute('data-current') || '';

    try {
      const { symbols } = await window.API.symbols();
      sel.innerHTML = '';
      for (const s of symbols) {
        const opt = document.createElement('option');
        opt.value = s;
        opt.textContent = s;
        sel.appendChild(opt);
      }
      if (current && [...sel.options].some(o => o.value === current)) {
        sel.value = current;
      }
      // expose getter for other scripts
      window.getSelectedSymbol = () => sel.value;
    } catch (e) {
      console.error('populate symbols failed', e);
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', populate);
  } else {
    populate();
  }
})();

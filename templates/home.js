'use strict';
(() => {
  const filters = document.getElementById('plan-filters');
  if (!filters) return;
  const search = document.getElementById('plan-search');
  const currency = document.getElementById('plan-currency');
  const budget = document.getElementById('plan-budget');
  const count = document.getElementById('plan-count');
  const empty = document.getElementById('plan-empty');
  const rows = Array.from(document.querySelectorAll('[data-plan]'));
  function update() {
    const q = search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    const cur = currency.value;
    budget.disabled = cur === 'all';
    const max = cur !== 'all' && budget.value.trim() !== '' && Number.isFinite(budget.valueAsNumber)
      ? budget.valueAsNumber : Infinity;
    let n = 0;
    for (const row of rows) {
      const matches = (cur === 'all' || row.dataset.currency === cur)
        && Number(row.dataset.price) <= max
        && q.every(term => row.dataset.search.toLowerCase().includes(term));
      row.hidden = !matches;
      if (matches) n++;
    }
    count.textContent = n + ' of ' + rows.length + ' published plans · '
      + (cur === 'all' ? 'Original currencies grouped separately' : cur + ' · Lowest listed prices first');
    empty.hidden = n !== 0;
  }
  filters.hidden = false;
  search.addEventListener('input', update);
  currency.addEventListener('change', update);
  budget.addEventListener('input', update);
  document.getElementById('plan-reset').addEventListener('click', () => {
    search.value = ''; currency.value = 'all'; budget.value = ''; update();
  });
  update();
})();

(() => {
  const form = document.getElementById('u15-cost-form');
  if (!form) return;
  const by = (id) => document.getElementById('u15-' + id);
  const price = by('price');
  const preset = by('preset');
  const output = by('cost-result');
  const money = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 });
  let usingExample = false;
  preset.addEventListener('change', () => {
    usingExample = Boolean(preset.value);
    price.value = preset.value;
    output.textContent = usingExample ? 'Dated example loaded. Replace it with today’s checkout price if available.' : '';
  });
  price.addEventListener('input', () => { preset.value = ''; usingExample = false; output.textContent = ''; });
  for (const id of ['adapter', 'fees', 'bank', 'exchange']) by(id).addEventListener('input', () => { output.textContent = ''; });
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    if (!form.reportValidity()) return;
    const cents = (id) => Math.round(Number(by(id).value || 0) * 100);
    const base = cents('price');
    const discounts = cents('bank') + cents('exchange');
    if (discounts > base) {
      output.textContent = 'Bank discount and exchange credit cannot exceed the phone price. Check the amounts.';
      return;
    }
    const total = base + cents('adapter') + cents('fees') - discounts;
    const remaining = 1500000 - total;
    const budget = remaining > 0 ? money.format(remaining / 100) + ' below ₹15,000.'
      : remaining === 0 ? 'Exactly ₹15,000, not below it.'
        : money.format(-remaining / 100) + ' over ₹15,000.';
    output.textContent = (usingExample ? 'Estimated total using dated example: ' : 'Estimated checkout total: ')
      + money.format(total / 100) + '. ' + budget;
  });
  form.addEventListener('reset', () => { usingExample = false; output.textContent = ''; });
})();

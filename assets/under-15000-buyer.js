(() => {
  const form = document.getElementById('u15-cost-form');
  if (!form) return;
  const by = (id) => document.getElementById('u15-' + id);
  const price = by('price');
  const preset = by('preset');
  const output = by('cost-result');
  const cap = Number(form.dataset.budget || 15000);
  const hindi = form.dataset.locale === 'hi-IN';
  const choose = (en, hi) => hindi ? hi : en;
  const ceiling = '₹' + cap.toLocaleString('en-IN');
  const money = new Intl.NumberFormat(hindi ? 'hi-IN' : 'en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 });
  let usingExample = false;
  preset.addEventListener('change', () => {
    usingExample = Boolean(preset.value);
    price.value = preset.value;
    output.textContent = usingExample ? choose('Dated example loaded. Replace it with today’s checkout price if available.', 'पुरानी कीमत चुनी गई। आज की कीमत पता हो तो उसे लिखें।') : '';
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
      output.textContent = choose('Bank discount and exchange credit cannot exceed the phone price. Check the amounts.', 'बैंक और एक्सचेंज की कुल छूट फ़ोन की कीमत से अधिक नहीं हो सकती।');
      return;
    }
    const total = base + cents('adapter') + cents('fees') - discounts;
    const remaining = Math.round(cap * 100) - total;
    const diff = money.format(Math.abs(remaining) / 100);
    const budget = remaining > 0 ? choose(diff + ' below ' + ceiling + '.', ceiling + ' से ' + diff + ' कम।')
      : remaining === 0 ? choose('Exactly ' + ceiling + ', not below it.', 'ठीक ' + ceiling + ', उससे कम नहीं।')
        : choose(diff + ' over ' + ceiling + '.', ceiling + ' से ' + diff + ' ज़्यादा।');
    output.textContent = (usingExample
      ? choose('Estimated total using dated example: ', 'पुरानी कीमत के आधार पर अनुमान: ')
      : choose('Estimated checkout total: ', 'अनुमानित कुल खर्च: '))
      + money.format(total / 100) + '. ' + budget;
  });
  form.addEventListener('reset', () => { usingExample = false; output.textContent = ''; });
})();

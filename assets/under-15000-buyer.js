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
  const mode = by('mode');
  const checkout = by('checkout');
  const estimateFields = by('estimate-fields');
  const checkoutFields = by('checkout-fields');
  const addExtras = by('add-extras');
  const extraFields = by('extra-fields');
  const syncExtras = () => {
    if (!addExtras) return;
    extraFields.hidden = !addExtras.checked;
    extraFields.disabled = !addExtras.checked;
    output.textContent = '';
  };
  if (addExtras) {
    syncExtras();
    addExtras.addEventListener('change', syncExtras);
    by('accessories').addEventListener('input', () => { output.textContent = ''; });
  }
  const syncMode = () => {
    if (!mode) return;
    const estimate = mode.value === 'estimate';
    estimateFields.hidden = !estimate;
    estimateFields.disabled = !estimate;
    checkoutFields.hidden = estimate;
    checkout.disabled = estimate;
    output.textContent = '';
  };
  const chargerEstimate = by('add-charger-estimate');
  if (chargerEstimate) {
    chargerEstimate.addEventListener('click', () => {
      addExtras.checked = true;
      syncExtras();
      by('adapter').value = chargerEstimate.dataset.amount;
      const currentPrice = mode.value === 'checkout' ? checkout : price;
      if (currentPrice.value === '') {
        output.textContent = 'Charger estimate added. Enter the store amount or phone price to see your total.';
        currentPrice.focus();
      } else {
        form.requestSubmit();
      }
    });
  }
  if (mode) {
    syncMode();
    mode.addEventListener('change', syncMode);
    checkout.addEventListener('input', () => { output.textContent = ''; });
  }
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
    const checkoutMode = mode && mode.value === 'checkout';
    const base = cents(checkoutMode ? 'checkout' : 'price');
    const discounts = checkoutMode ? 0 : cents('bank') + cents('exchange');
    if (discounts > base) {
      output.textContent = choose('Bank discount and exchange credit cannot exceed the phone price. Check the amounts.', 'बैंक और एक्सचेंज की कुल छूट फ़ोन की कीमत से अधिक नहीं हो सकती।');
      return;
    }
    const extras = !addExtras ? cents('adapter') : addExtras.checked ? cents('adapter') + cents('accessories') : 0;
    const total = base + extras + (checkoutMode ? 0 : cents('fees')) - discounts;
    const remaining = Math.round(cap * 100) - total;
    const diff = money.format(Math.abs(remaining) / 100);
    const budget = remaining > 0 ? choose(diff + ' below ' + ceiling + '.', ceiling + ' से ' + diff + ' कम।')
      : remaining === 0 ? choose('Exactly ' + ceiling + ', not below it.', 'ठीक ' + ceiling + ', उससे कम नहीं।')
        : choose(diff + ' over ' + ceiling + '.', ceiling + ' से ' + diff + ' ज़्यादा।');
    if (mode) {
      const prefix = checkoutMode ? 'Total based on your store amount: '
        : usingExample ? 'Estimate using dated phone price: ' : 'Estimate based on entered amounts: ';
      const note = !checkoutMode && !by('fees').value ? ' Unknown store fees not included.' : '';
      output.textContent = prefix + money.format(total / 100) + '. ' + budget + note;
      return;
    }
    output.textContent = (usingExample
      ? choose('Estimated total using dated example: ', 'पुरानी कीमत के आधार पर अनुमान: ')
      : choose('Estimated checkout total: ', 'अनुमानित कुल खर्च: '))
      + money.format(total / 100) + '. ' + budget;
  });
  form.addEventListener('reset', () => {
    usingExample = false;
    output.textContent = '';
    if (mode) {
      // The reset event fires before native controls return to their defaults.
      // Restore the values governing visibility now; native reset clears amounts.
      mode.value = 'checkout';
      if (addExtras) addExtras.checked = false;
      syncMode();
      syncExtras();
    }
  });
})();

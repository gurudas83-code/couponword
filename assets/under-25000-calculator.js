(() => {
  'use strict';
  const form = document.getElementById('u25-cost-form');
  if (!form) return;
  const by = key => document.getElementById('u25-' + key);
  const mode = by('mode');
  const output = by('cost-result');
  const preset = by('preset');
  const hi = form.dataset.locale === 'hi-IN';
  const pick = (en, hindi) => hi ? hindi : en;
  const formatter = new Intl.NumberFormat(form.dataset.locale, {
    style: 'currency', currency: 'INR', minimumFractionDigits: 0, maximumFractionDigits: 2
  });
  const money = cents => formatter.format(cents / 100);
  const budget = Number(form.dataset.budget) * 100;
  let dated = false;
  const extraKeys = ['delivery', 'bank', 'exchange', 'estimate-extra'];

  function applyMode() {
    const estimate = mode.value === 'estimate';
    for (const [key, hide] of [['checkout-fields', estimate], ['estimate-fields', !estimate]]) {
      by(key).hidden = hide;
      by(key).disabled = hide;
    }
    output.textContent = '';
  }

  function read(key, required = false) {
    const input = by(key);
    const normalized = input.value.trim().replace(/^₹\s*/, '')
      .replace(/[०-९]/g, digit => String(digit.charCodeAt(0) - 0x966));
    if (!normalized && !required) return 0;
    const validGrouping = /^(?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})+,\d{3})(?:\.\d{1,2})?$/;
    const rupees = Number(normalized.replace(/,/g, ''));
    if (!validGrouping.test(normalized) || rupees < (required ? 0.01 : 0) || rupees > 1000000) {
      input.setCustomValidity(pick('Enter a valid amount in rupees, up to 10,00,000.',
        'रुपये में सही रकम लिखें, अधिकतम 10,00,000।'));
      input.reportValidity();
      input.focus();
      return null;
    }
    return Math.round(rupees * 100);
  }

  mode.addEventListener('change', applyMode);
  preset.addEventListener('change', () => {
    dated = Boolean(preset.value);
    by('base').value = preset.value;
    for (const key of ['base', ...extraKeys]) {
      by(key).setCustomValidity('');
      if (key !== 'base') by(key).value = '';
    }
    output.textContent = dated ? pick('Dated example loaded. Fees and discounts from the previous example were cleared.',
      'पुरानी कीमत का उदाहरण लगा दिया। पिछले उदाहरण के शुल्क और छूट हटा दिए हैं।') : '';
  });

  form.addEventListener('input', event => {
    if (event.target === preset || event.target === mode) return;
    event.target.setCustomValidity?.('');
    output.textContent = '';
    if (event.target === by('base')) {
      dated = false;
      preset.value = '';
    }
  });

  form.addEventListener('submit', event => {
    event.preventDefault();
    const estimate = mode.value === 'estimate';
    const keys = estimate ? ['base', ...extraKeys] : ['payable', 'checkout-extra'];
    const values = [];
    for (const [index, key] of keys.entries()) {
      const value = read(key, index === 0);
      if (value === null) return;
      values.push(value);
    }
    const [base, next, bank = 0, exchange = 0, extra = 0] = values;
    if (estimate && bank + exchange > base) {
      output.textContent = pick('Bank and exchange discounts cannot add up to more than the phone price.',
        'बैंक और एक्सचेंज की कुल छूट फ़ोन की कीमत से ज़्यादा नहीं हो सकती।');
      return;
    }
    const total = estimate ? base + next + extra - bank - exchange : base + next;
    const gap = budget - total;
    const comparison = gap === 0 ? pick('Exactly at the budget.', 'ठीक बजट के बराबर।')
      : gap > 0 ? pick(money(gap) + ' under budget.', 'बजट से ' + money(gap) + ' कम।')
      : pick(money(-gap) + ' over budget.', 'बजट से ' + money(-gap) + ' ज़्यादा।');
    const prefix = !estimate ? pick('Your total: ', 'आपका कुल खर्च: ')
      : dated ? pick('Dated example, not a current price: ', 'पुरानी कीमत का उदाहरण, आज की कीमत नहीं: ')
      : pick('Estimated total: ', 'अनुमानित कुल खर्च: ');
    const note = estimate && !by('delivery').value.trim()
      ? pick(' Delivery or store fees not entered.', ' डिलीवरी या दुकान का शुल्क नहीं जोड़ा गया है।') : '';
    output.textContent = prefix + money(total) + '. ' + comparison + note;
  });

  form.addEventListener('reset', event => {
    event.preventDefault();
    dated = false;
    mode.value = 'checkout';
    preset.value = '';
    for (const field of form.querySelectorAll('input')) {
      field.value = '';
      field.setCustomValidity('');
    }
    applyMode();
  });
  applyMode();
})();

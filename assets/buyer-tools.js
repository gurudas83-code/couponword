/* Local buyer calculations. No storage, raw searches, prices or user input in analytics. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const hi = document.documentElement.lang.startsWith('hi');
  const t = (en, hindi) => hi ? hindi : en;
  const money = sum => '₹' + sum.toLocaleString('en-IN');
  const mark = detail => document.dispatchEvent(new CustomEvent('cw-guide-result', {detail}));
  const read = (el, optional = false) => {
    if (el.validity.badInput || !el.validity.valid) return NaN;
    if (optional && el.value === '') return 0;
    const n = el.valueAsNumber;
    return Number.isSafeInteger(n) && n >= +el.min && n <= 10000000 ? n : NaN;
  };
  function total(inputs, out, isTv = false, budget = false) {
    const sum = inputs.reduce((s, input, i) => s + read(input, isTv && i > 0), 0);
    if (!Number.isFinite(sum)) {
      out.textContent = t('Enter whole rupees. Leave out discounts that require a card or exchange.',
        'रकम पूरे रुपयों में भरें। कार्ड या एक्सचेंज वाली छूट अलग रखें।');
      return;
    }
    let verdict = '';
    if (budget) {
      if (sum < 10000) verdict = ' • बजट में है। ₹10,000 से ' + money(10000 - sum) + ' कम।';
      else if (sum === 10000) verdict = ' • ठीक ₹10,000 है। “₹10,000 से कम” में शामिल नहीं।';
      else verdict = ' • बजट से ' + money(sum - 10000) + ' ऊपर।';
    }
    out.textContent = t('Total ', 'कुल ') + money(sum) + verdict;
  }
  if ($('phone-total')) {
    const select = $('bp-model'), price = $('bp-phone'), fee = $('bp-extra'), delivery = $('bp-delivery');
    const storeFee = $('bp-store-fee'), costs = [price, fee, delivery, storeFee];
    function update() { total(costs, $('bp-total'), false, true); }
    function pick() {
      const opt = select.selectedOptions[0];
      const included = opt.dataset.box === 'yes';
      $('bp-example').hidden = opt.value !== 'box-samsung-galaxy-f05';
      price.value = opt.dataset.amount;
      fee.value = included ? '0' : '';
      delivery.value = '';
      storeFee.value = '';
      $('bp-link').href = '/hi/guides/charger-in-box/#' + opt.value;
      $('bp-proof').textContent = (price.value ? 'दर्ज दाम • '+opt.dataset.date+'। ' : (opt.dataset.date || '') + 'अपनी दुकान का दाम भरें। ') +
        (included ? 'इस पैक में चार्जर दर्ज है।' : 'अडैप्टर अलग है। पुराना काम करे तो 0 भरें।') + ' स्टोर फ़ीस और डिलीवरी जाँचें। मुफ़्त हों तो 0 भरें।';
      update();
    }
    select.addEventListener('change', pick);
    costs.forEach(el => {
      el.addEventListener('input', update);
      el.addEventListener('change', () => {
        if (costs.every(i => Number.isFinite(read(i)))) mark('phone_total');
      });
    });
    pick();
  }
  if ($('tv-all-in')) {
    const inputs = [0,1,2,3,4].map(i => $('tv-bill-'+i));
    const update = () => total(inputs, $('tv-all-in'), true);
    inputs.forEach(i => {
      i.addEventListener('input', update);
      i.addEventListener('change', () => {
        if (inputs.every((v,j) => Number.isFinite(read(v,j > 0)))) mark('tv_total');
      });
    });
    update();
  }
  if (!$('cb-find')) return;
  const query = $('cb-find'), result = $('box-result'), desc = $('box-match'), status = $('cb-none');
  const price = $('cb-phone'), extra = $('cb-extra');
  const charge = () => total([price, extra], $('cb-total'));
  price.addEventListener('input', charge); extra.addEventListener('input', charge);
  function normalize(value) {
    return value.toLowerCase().normalize('NFKC').replace(/[०-९]/g, digit => digit.charCodeAt(0)-2406)
      .replace(/सैमसंग/g,'samsung').replace(/गैलेक्सी/g,'galaxy').replace(/रेडमी/g,'redmi')
      .replace(/लावा/g,'lava').replace(/पोको/g,'poco').replace(/आईफोन|आईफ़ोन/g,'iphone')
      .replace(/पिक्सेल|पिक्सल/g,'pixel').replace(/वनप्लस/g,'oneplus').replace(/\+/g,' plus ')
      .replace(/[^a-z0-9]+/g,' ').trim();
  }
  const flat = s => normalize(s).replace(/ /g,'');
  const records = Array.from(document.querySelectorAll('[data-box-state]'), el => {
    const name = el.textContent.trim();
    return {el, row:el.closest('tr'), key:flat(name), name};
  });
  const pending = Array.from($('cb-pending').options, x => ({name:x.value,key:flat(x.value)}));
  const groups = Array.from(document.querySelectorAll('.pf-scroll')).filter(el=>el.querySelector('[data-box-state]'));
  const yesHead = groups.find(b=> b.querySelector('[data-box-state="yes"]'))?.previousElementSibling?.previousElementSibling;
  const sections = groups.map(el => ({el, head:el.previousElementSibling}));
  let timer, selected;
  function reveal(record) {
    if (record === selected) return;
    selected = record;
    desc.replaceChildren(); result.hidden = !record;
    if (!record) return;
    const {el, row, name} = record;
    const heading = document.createElement('h3');
    const link = el.querySelector('a').cloneNode(true);
    heading.append(link);
    const data = el.dataset;
    const state = {yes:t('Charger listed','चार्जर साथ है'),no:t('Adapter sold separately','चार्जर अलग है'),
      unlisted:t('Check with seller. The list is silent.','सूची में ज़िक्र नहीं है। विक्रेता से पूछें।')}[data.boxState];
    const line = document.createElement('p');
    const limit = data.boxLimit ? t('Phone accepts up to ','फ़ोन की सीमा ') + data.boxLimit + ' W' : t('Phone limit unconfirmed','फ़ोन की सीमा अपुष्ट');
    // The visible cell also contains a variant label and one or two source links.
    const listed = data.boxState === 'yes' && data.boxWatts;
    line.textContent = [state + (listed ? ' · '+listed+' W' : ''),limit].join(' • ');
    row.querySelectorAll('.cb-src').forEach(source => line.append(source.cloneNode(true)));
    desc.append(heading,line);
    const details = document.createElement('p');
    details.textContent = data.boxProof || (data.boxState==='no' ? row.cells[2].childNodes[0].textContent : '');
    if (details.textContent) desc.append(details);
    if (data.boxPin || data.boxNotice) {
      const stock = document.createElement('p');
      stock.textContent = row.cells[3].firstChild.textContent + ' · ' + row.cells[3].querySelector('small').textContent;
      desc.append(stock);
    } else if (data.boxPrice) {
      const date = document.createElement('p');
      date.textContent = t('Price seen on ', 'दाम की जाँच • ') + row.cells[3].querySelector('small').textContent;
      desc.append(date);
    }
    const permalink = document.createElement('a');
    permalink.href = '#'+el.id;
    permalink.textContent = t('Link to this model', 'इस मॉडल का लिंक');
    desc.append(permalink);
    price.value = data.boxPrice || '';
    extra.value = data.boxState==='yes'?'0':'';
    charge();
  }
  function matches(r, key, words) {
    return r.key.includes(key) || (words.length > 1 && words.every(w=>r.key.includes(w)));
  }
  function filter(event) {
    const key = flat(query.value), words = normalize(query.value).split(' ');
    const active = !!query.value.trim();
    const found = records.filter(r=> !active || (key && matches(r,key,words)));
    const another = active && key ? pending.filter(r=>matches(r,key,words)) : [];
    const precise = found.filter(r => r.key.endsWith(key));
    const exact = found.find(r => r.key===key) || (key.length>=3 && precise.length===1 ? precise[0] : null);
    const pendingExact = another.find(r=>r.key===key);
    const chosen = active && !pendingExact ? exact || (found.length===1 && !another.length ? found[0] : null) : null;
    records.forEach(r => r.row.hidden = !found.includes(r));
    sections.forEach(({el,head})=>{
      el.hidden = !el.querySelector('tbody tr:not([hidden])');
      if (head && /^H[23]$/.test(head.tagName)) head.hidden = el.hidden;
    });
    if (yesHead && yesHead.tagName === 'H2') yesHead.hidden = !found.some(r => r.el.dataset.boxState==='yes');
    reveal(chosen);
    const rest = pendingExact ? [pendingExact] : another.slice(0,4);
    status.textContent = !active ? '' : [
      found.length ? t('Matches: ','मिले मॉडल • ')+found.length : '',
      rest.length ? t('Box unverified • ','बॉक्स की पुष्टि बाकी • ')+rest.map(x=>x.name).join(', ') : '',
      (!found.length && !another.length) ? t('No match. Try a brand and model number.', 'कोई मॉडल नहीं मिला। ब्रांड और मॉडल नंबर लिखें।') : ''
    ].filter(Boolean).join(' · ');
    clearTimeout(timer);
    if (active && event) timer=setTimeout(()=>mark(found.length ? 'charger_match' : 'charger_miss'), 850);
  }
  query.addEventListener('input', filter);
  function openAnchor() {
    const record = records.find(r => '#'+r.el.id===location.hash);
    if (!record) return;
    query.value = record.name;
    filter(); reveal(record);
    requestAnimationFrame(()=>result.scrollIntoView({block:'start'}));
  }
  window.addEventListener('hashchange',openAnchor);
  openAnchor();
})();

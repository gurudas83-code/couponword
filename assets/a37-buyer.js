(() => {
  'use strict';
  const root = document.querySelector('#content.a37-page');
  if (!root) return;

  // Keep ordinary links usable without script and support Back, Forward and old fragment URLs.
  const tabs = Array.from(root.querySelectorAll('.a37-tap'));
  const buy = root.querySelector('.a37-buy');
  const panels = root.querySelectorAll('.a37-panel');
  let current, opener;
  function selectSection() {
    let id = location.hash.slice(1);
    try { id = decodeURIComponent(id); } catch { /* Leave malformed fragments alone. */ }
    const target = document.getElementById(id);
    const panel = target && target.closest('.a37-panel');
    const prior = current;
    current = tabs.find(a => panel && a.getAttribute('aria-controls') === panel.id);
    for (const tab of tabs) tab.setAttribute('aria-expanded', String(tab === current));
    buy.setAttribute('aria-expanded', String(panel?.id === 'a37-prices'));
    for (const p of panels) {
      p.hidden = p !== panel;
      p.classList.toggle('a37-open', p === panel);
    }
    if (panel) {
      if (opener?.getAttribute('aria-controls') !== panel.id) opener = current;
      if (target.closest('.a37-question') && search.value) {
        search.value = '';
        filter();
      }
      const sheet = panel.querySelector('.cw-spec-sheet > details');
      if (sheet) sheet.open = true;
      for (let el = target; el && el !== panel; el = el.parentElement) {
        if (el.tagName === 'DETAILS') el.open = true;
      }
      panel.querySelector('h2').focus({preventScroll: true});
      target.scrollIntoView({block: 'start'});
    } else if (prior && (!id || id === 'a37-overview')) {
      (opener || prior).focus({preventScroll: true});
      opener = null;
      root.querySelector('#a37-overview').scrollIntoView({block: 'start'});
    }
  }
  for (const a of [...tabs, buy]) {
    a.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      opener = a;
      if (a === buy && location.hash === a.hash) {
        event.preventDefault();
        selectSection();
        return;
      }
      if (a !== current) return;
      event.preventDefault();
      location.hash = 'a37-overview';
    });
  }

  // Compare calendar dates in India even when the reader is in another time zone.
  const label = root.querySelector('[data-check-day]');
  function priceLabel() {
    const today = new Intl.DateTimeFormat('sv-SE', {timeZone: 'Asia/Kolkata'}).format(new Date());
    label.textContent = today === label.dataset.checkDay ? 'Lowest we found today' : 'Lowest checked price';
  }
  priceLabel();
  window.addEventListener('pageshow', priceLabel);
  document.addEventListener('visibilitychange', priceLabel);

  const search = root.querySelector('#a37-query');
  const more = root.querySelector('.a37-more');
  const summary = more.querySelector('summary');
  const original = summary.textContent;
  const count = root.querySelector('.a37-count');
  const clean = str => str.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
  const items = Array.from(root.querySelectorAll('.a37-question'), el => ({
    el, extra: more.contains(el), text: clean(el.textContent)
  }));
  function filter() {
    const terms = search.value.split(/\s+/).map(clean).filter(Boolean);
    let found = 0, extra = 0;
    for (const item of items) {
      item.el.hidden = !terms.every(term => item.text.includes(term));
      if (item.el.hidden) continue;
      found++;
      if (item.extra) extra++;
    }
    more.hidden = !extra;
    more.open = Boolean(terms.length && extra);
    summary.textContent = terms.length ? 'More matching questions (' + extra + ')' : original;
    count.textContent = !terms.length ? '' : !found ? 'No matches. Try battery, camera or eSIM.'
      : found === 1 ? '1 question found' : found + ' questions found';
  }
  search.closest('label').hidden = false;
  search.addEventListener('input', filter);
  if (search.value) filter();
  window.addEventListener('hashchange', selectSection);
  selectSection();

  const photo = root.querySelector('.a37-photo');
  if (typeof HTMLDialogElement !== 'undefined' && HTMLDialogElement.prototype.showModal) {
    photo.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const dialog = document.createElement('dialog');
      dialog.className = 'a37-zoom';
      dialog.setAttribute('aria-label', 'Galaxy A37 5G original photo');
      const close = document.createElement('button');
      close.type = 'button';
      close.textContent = 'Close photo ×';
      close.addEventListener('click', () => dialog.close());
      dialog.addEventListener('click', e => { if (e.target === dialog) dialog.close(); });
      dialog.addEventListener('close', () => dialog.remove(), {once: true});
      dialog.append(photo.querySelector('img').cloneNode(), close);
      document.body.appendChild(dialog);
      dialog.showModal();
    });
  }
})();

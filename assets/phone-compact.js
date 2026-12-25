(() => {
  'use strict';
  const root = document.querySelector('main.pc-page');
  if (!root) return;
  const words = document.documentElement.lang.startsWith('hi')
    ? {today: 'आज देखा दाम', last: 'पिछली बार देखा दाम', close: 'फ़ोटो बंद करें ×'}
    : {today: 'Price checked today', last: 'Last checked price', close: 'Close photo ×'};

  // Keep ordinary links usable without script and support Back, Forward and old fragment URLs.
  const tabs = Array.from(root.querySelectorAll('.pc-tap'));
  const buy = root.querySelector('.pc-buy');
  const panels = root.querySelectorAll('.pc-panel');
  let current, opener;
  function selectSection() {
    let id = location.hash.slice(1);
    try { id = decodeURIComponent(id); } catch { /* Leave malformed fragments alone. */ }
    const target = document.getElementById(id);
    const panel = target && target.closest('.pc-panel');
    const prior = current;
    current = tabs.find(a => panel && a.getAttribute('aria-controls') === panel.id);
    for (const tab of tabs) tab.setAttribute('aria-expanded', String(tab === current));
    buy.setAttribute('aria-expanded', String(panel?.id === 'pc-prices'));
    for (const p of panels) {
      p.hidden = p !== panel;
      p.classList.toggle('pc-open', p === panel);
    }
    if (panel) {
      if (opener?.getAttribute('aria-controls') !== panel.id) opener = current;
      const sheet = panel.querySelector('.cw-spec-sheet > details, #india-phone-evidence-audit, .pf-all, #source-linked-specs');
      if (panel.id === 'pc-specs' && sheet) sheet.open = true;
      for (let el = target; el && el !== panel; el = el.parentElement) {
        if (el.tagName === 'DETAILS') el.open = true;
      }
      panel.querySelector('h2').focus({preventScroll: true});
      target.scrollIntoView({block: 'start'});
    } else if (prior && (!id || id === 'pc-overview')) {
      (opener || prior).focus({preventScroll: true});
      opener = null;
      root.querySelector('#pc-overview').scrollIntoView({block: 'start'});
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
      location.hash = 'pc-overview';
    });
  }

  // Compare calendar dates in India even when the reader is in another time zone.
  const label = root.querySelector('[data-check-day]');
  function priceLabel() {
    const today = new Intl.DateTimeFormat('sv-SE', {timeZone: 'Asia/Kolkata'}).format(new Date());
    label.textContent = today === label.dataset.checkDay ? words.today : words.last;
  }
  if (label) priceLabel();
  if (label) window.addEventListener('pageshow', priceLabel);
  if (label) document.addEventListener('visibilitychange', priceLabel);

  window.addEventListener('hashchange', selectSection);
  selectSection();

  const photos = typeof HTMLDialogElement !== 'undefined' && HTMLDialogElement.prototype.showModal
    ? root.querySelectorAll('.pc-photo') : [];
  for (const photo of photos) {
    photo.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const dialog = document.createElement('dialog');
      dialog.className = 'pc-zoom';
      dialog.setAttribute('aria-label', photo.querySelector('img').alt);
      const close = document.createElement('button');
      close.type = 'button';
      close.textContent = words.close;
      close.addEventListener('click', () => dialog.close());
      dialog.addEventListener('click', e => { if (e.target === dialog) dialog.close(); });
      dialog.addEventListener('close', () => dialog.remove(), {once: true});
      dialog.append(photo.querySelector('img').cloneNode(), close);
      document.body.appendChild(dialog);
      dialog.showModal();
    });
  }
})();
// A page kept open or cached past an offer's last day must not go on showing it.
(function () {
  function expire() {
    document.querySelectorAll(".pc-offers [data-cw-bank-expiry]").forEach(function (row) {
      if (Number(row.dataset.cwBankExpiry) > Date.now() / 1000) return;
      var box = row.closest(".pc-offers");
      row.remove();
      if (box.classList.contains("pc-saves") && !box.querySelector("li")) box.remove();
    });
  }
  expire();
  window.addEventListener("pageshow", expire);
})();

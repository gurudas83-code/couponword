/* Homepage boxes: one open at a time, with working Back, Forward and direct links. */
(() => {
  'use strict';
  const nav = document.getElementById('home-boxes');
  if (!nav) return;
  const tabs = [...nav.querySelectorAll('.hb-tap')];
  const panels = [...document.querySelectorAll('.hb-panel')];
  let current = null;

  function show(panel, target) {
    const before = current;
    current = panel;
    for (const p of panels) p.classList.toggle('hb-open', p === panel);
    for (const t of tabs) t.setAttribute('aria-expanded', String(!!panel && t.getAttribute('aria-controls') === panel.id));
    if (panel) {
      for (let el = target; el && el !== panel; el = el.parentElement) if (el.tagName === 'DETAILS') el.open = true;
      panel.querySelector('.hb-head h2').focus({preventScroll: true});
      target.scrollIntoView({block: 'start'});
    } else if (before) {
      const tab = tabs.find(t => t.getAttribute('aria-controls') === before.id);
      if (tab) tab.focus({preventScroll: true});
      nav.scrollIntoView({block: 'nearest'});
    }
  }

  function follow() {
    const id = location.hash.slice(1);
    // A search or a phone opened from search has its own address: leave the boxes as they are.
    if (id && id !== 'home-boxes' && !document.getElementById(id)) return;
    const target = id && document.getElementById(id);
    const panel = target && target.closest('.hb-panel');
    if (panel) show(panel, target);
    else if (!id || id === 'home-boxes') show(null);
  }

  for (const t of tabs) {
    t.setAttribute('aria-expanded', 'false');
    t.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      if (current && t.getAttribute('aria-controls') === current.id) {
        event.preventDefault();
        location.hash = 'home-boxes';
      } else if (location.hash === t.hash) {
        event.preventDefault();
        follow();
      }
    });
  }
  window.addEventListener('hashchange', follow);
  follow();
})();

/* Guide pages in boxes: one open at a time, with working Back, Forward and old direct links. */
(() => {
  'use strict';
  const nav = document.getElementById('bx-boxes');
  if (!nav) return;
  const tabs = [...nav.querySelectorAll('.bx-tap')];
  const panels = [...document.querySelectorAll('.bx-panel')];
  let current = null;

  function show(panel, target) {
    const before = current;
    current = panel;
    for (const p of panels) p.classList.toggle('bx-open', p === panel);
    for (const t of tabs) t.setAttribute('aria-expanded', String(!!panel && t.getAttribute('aria-controls') === panel.id));
    if (panel) {
      for (let el = target; el && el !== panel; el = el.parentElement) if (el.tagName === 'DETAILS') el.open = true;
      // A box that holds a single fold opens it, so one tap is enough.
      const only = panel.children.length === 2 && panel.children[1].matches('details') && panel.children[1];
      if (only) only.open = true;
      if (target === panel) panel.querySelector('.bx-head h2').focus({preventScroll: true});
      target.scrollIntoView({block: 'start', behavior: 'instant'});
    } else if (before) {
      const tab = tabs.find(t => t.getAttribute('aria-controls') === before.id);
      if (tab) tab.focus({preventScroll: true});
      nav.scrollIntoView({block: 'nearest', behavior: 'instant'});
    }
  }

  function follow() {
    let id = location.hash.slice(1);
    try { id = decodeURIComponent(id); } catch { /* Leave malformed fragments alone. */ }
    const target = id && document.getElementById(id);
    const panel = target && target.closest('.bx-panel');
    if (panel) show(panel, target);
    else if (!id || id === 'bx-boxes') show(null);
  }

  for (const t of tabs) t.setAttribute('aria-expanded', 'false');
  // The same address twice fires no hashchange, so a closed box would stay closed.
  document.addEventListener('click', event => {
    const a = event.target.closest('a[href^="#"]');
    if (!a || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (a.matches('.bx-tap') && current && a.getAttribute('aria-controls') === current.id) {
      event.preventDefault();
      location.hash = 'bx-boxes';
    } else if (a.hash === location.hash) {
      event.preventDefault();
      follow();
    }
  });
  window.addEventListener('hashchange', follow);
  follow();
})();

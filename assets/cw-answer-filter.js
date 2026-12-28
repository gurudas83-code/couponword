(() => {
  'use strict';
  const form = document.getElementById('cw-answer-search');
  const input = document.getElementById('cw-answer-query');
  const list = document.getElementById('cw-answer-links');
  const status = document.getElementById('cw-answer-count');
  if (!form || !input || !list || !status) return;
  const groups = [...list.querySelectorAll('h2')].map(heading => [heading, heading.nextElementSibling]);
  function normalize(value) {
    return value.toLowerCase().normalize('NFKC')
      .replace(/(\d),(?=\d{3}\b)/g, '$1')
      .replace(/\b(\d+)\s*k\b/g, (_, number) => String(Number(number) * 1000))
      .replace(/[₹-]/g, ' ').replace(/\s+/g, ' ').trim();
  }
  function render() {
    const terms = normalize(input.value).split(' ').filter(Boolean);
    let count = 0;
    for (const [heading, items] of groups) {
      let hits = 0;
      for (const item of items.children) {
        const words = normalize(heading.textContent + ' ' + item.textContent + ' ' + (item.dataset.terms || ''));
        item.hidden = !terms.every(term => words.includes(term));
        if (!item.hidden) hits++;
      }
      heading.hidden = items.hidden = hits === 0;
      count += hits;
    }
    status.textContent = !terms.length ? '' : count ? count + (count === 1 ? ' matching question' : ' matching questions') : 'No matches. Try a feature or a budget.';
  }
  form.hidden = false;
  form.addEventListener('submit', event => event.preventDefault());
  input.addEventListener('input', render);
  // A topic jump should always lead to its full group, even after a search.
  document.querySelectorAll('a[href^="#answers-"]').forEach(anchor => {
    anchor.addEventListener('click', () => {
      if (!input.value) return;
      input.value = '';
      render();
    });
  });
})();

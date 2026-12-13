(() => {
  'use strict';
  const form = document.getElementById('cw-answer-search');
  const input = document.getElementById('cw-answer-query');
  const list = document.getElementById('cw-answer-links');
  const status = document.getElementById('cw-answer-count');
  if (!form || !input || !list || !status) return;
  const groups = [...list.querySelectorAll('h2')].map(heading => [heading, heading.nextElementSibling]);
  function render() {
    const terms = input.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const [heading, items] of groups) {
      let hits = 0;
      for (const item of items.children) {
        const words = (heading.textContent + ' ' + item.textContent).toLowerCase();
        item.hidden = !terms.every(term => words.includes(term));
        if (!item.hidden) hits++;
      }
      heading.hidden = items.hidden = hits === 0;
      count += hits;
    }
    status.textContent = !terms.length ? '' : count ? count + ' matching questions' : 'No matches. Try a model or a broader term.';
  }
  form.hidden = false;
  form.addEventListener('submit', event => event.preventDefault());
  input.addEventListener('input', render);
})();

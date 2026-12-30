// Filter the question box on a TV page. Without script every answer stays readable.
(() => {
  'use strict';
  const box = document.querySelector('main.tb-page #pc-questions');
  const label = box && box.querySelector('.tb-find');
  if (!label) return;
  const input = label.querySelector('input'), count = box.querySelector('.tb-count');
  const groups = Array.from(box.querySelectorAll('details'));
  const first = groups.map(g => g.open);
  const plain = text => text.toLowerCase().replace(/\b(?:feet|foot)\b/g, 'ft');
  const hindi = document.documentElement.lang.startsWith('hi');
  label.hidden = false;
  input.addEventListener('input', () => {
    const words = plain(input.value).split(/\s+/).filter(Boolean);
    let shown = 0;
    groups.forEach((group, i) => {
      let hits = 0;
      for (const item of group.querySelectorAll('.tb-q')) {
        const text = plain(item.textContent);
        item.hidden = !words.every(word => text.includes(word));
        if (!item.hidden) hits++;
      }
      group.hidden = !hits;
      group.open = words.length ? hits > 0 : first[i];
      shown += hits;
    });
    count.textContent = !words.length ? '' : hindi
      ? (shown ? `${shown} जवाब मिले` : 'यहाँ जवाब नहीं मिला। एक शब्द लिखें, जैसे “आवाज़”।')
      : (shown ? `${shown} answer${shown === 1 ? '' : 's'} found` : 'No answer here yet. Try one word, such as “sound”.');
  });
})();

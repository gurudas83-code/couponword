"use strict";
(() => {
  const hub = document.querySelector(".phone-hub");
  if (!hub) return;
  const filter = hub.querySelector(".phone-hub-filter");
  const query = filter.querySelector("#phone-hub-query");
  const clear = filter.querySelector("#phone-hub-clear");
  const status = filter.querySelector("#phone-hub-status");
  const empty = hub.querySelector(".phone-hub-empty");
  const groups = [...hub.querySelectorAll("[data-phone-brand]")];
  const cards = groups.flatMap(group => [...group.querySelectorAll("[data-phone-search]")]);
  const fold = value => String(value).normalize("NFKC").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
  const indexed = cards.map(card => [card, fold(card.dataset.phoneSearch)]);
  function update() {
    const terms = fold(query.value).split(/\s+/).filter(Boolean);
    let count = 0;
    for (const [card, text] of indexed) {
      card.hidden = !terms.every(term => text.includes(term));
      if (!card.hidden) count += 1;
    }
    for (const group of groups) group.hidden = !group.querySelector("[data-phone-search]:not([hidden])");
    status.textContent = terms.length ? count + " of " + cards.length + " phones match." : cards.length + " phones.";
    empty.hidden = count !== 0;
  }
  filter.hidden = false;
  query.addEventListener("input", update);
  query.addEventListener("search", update);
  clear.addEventListener("click", () => {
    query.value = "";
    update();
    query.focus();
  });
  hub.querySelector(".phone-hub-brand-nav").addEventListener("click", event => {
    const a = event.target.closest("a");
    if (!a) return;
    const group = document.getElementById(a.hash.slice(1));
    if (group && group.hidden) {
      query.value = "";
      update();
    }
  });
  update();
})();

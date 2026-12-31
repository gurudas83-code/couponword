"use strict";

document.addEventListener("click", (event) => {
  const trigger = event.target.closest("[data-phone-dialog]");
  if (!trigger) return;

  const dialog = document.getElementById(trigger.dataset.phoneDialog);
  const card = trigger.closest(".phone-watch-card");
  const prices = dialog.querySelector(".phone-watch-dialog-prices");
  if (!prices.hasChildNodes()) {
    const photo = card.querySelector("figure.phone-watch-image");
    if (photo) {
      const image = photo.cloneNode(true);
      const imageButton = image.querySelector("button");
      imageButton.replaceWith(imageButton.firstElementChild);
      document.getElementById(dialog.getAttribute("aria-labelledby")).after(image);
    }
    const reference = card.querySelector(".phone-watch-reference");
    if (reference) prices.append(reference.cloneNode(true));
    prices.append(card.querySelector(".phone-watch-details ul").cloneNode(true));
    // The card holds the one copy of the sheet; a phone with its own page shows its summary and links there.
    const sheet = card.querySelector(".phone-watch-allspecs dl"), parts = [];
    if (sheet) {
      const copy = sheet.cloneNode(true);
      let source = null;
      for (const row of copy.children) {
        const fact = row.querySelector("dd");
        source = fact.querySelector("a") || source;
        if (source && !fact.querySelector("a")) fact.append(" ", source.cloneNode(true));
        fact.querySelector("a")?.setAttribute("aria-label", row.querySelector("dt").textContent + " source");
      }
      parts.push(copy);
    } else {
      for (const part of card.querySelectorAll(".phone-watch-specs, .phone-watch-internal-link")) parts.push(part.cloneNode(true));
    }
    dialog.querySelector("h3").after(...parts);
    const brand = card.querySelector(".phone-watch-brand-reference");
    if (brand) prices.append(brand.cloneNode(true));
  }
  dialog.showModal();
});

function refreshBrandPrices() {
  for (const note of document.querySelectorAll("[data-brand-checked]")) {
    const checked = Date.parse(note.dataset.brandChecked + "T00:00:00+05:30");
    const age = Date.now() - checked;
    if (!Number.isFinite(age) || age < 0 || age >= 2 * 86400000) {
      note.replaceChildren(note.querySelector("a"), " · Recheck price and stock");
      delete note.dataset.brandChecked;
    }
  }
}
refreshBrandPrices();
document.addEventListener("visibilitychange", refreshBrandPrices);
window.setInterval(refreshBrandPrices, 60000);

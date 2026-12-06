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
  }
  dialog.showModal();
});

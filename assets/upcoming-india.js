"use strict";
/* Upcoming phones: open a phone's pamphlet from its name. Without this file the #details- links still work. */
(() => {
  const pamphlet = (id) => {
    const node = id && document.getElementById(id);
    return node && node.matches("dialog.uc-pamphlet") ? node : null;
  };
  const here = location.pathname + location.search;

  function open(dialog, addToHistory) {
    if (dialog.open) return;
    document.querySelectorAll("dialog.uc-pamphlet[open]").forEach((other) => other.close());
    dialog.showModal();
    dialog.scrollTop = 0;
    if (addToHistory) history.pushState({ucPamphlet: true}, "", here + "#" + dialog.id);
  }

  function followHash() {
    const dialog = pamphlet(decodeURIComponent(location.hash.slice(1)));
    if (dialog) open(dialog, false);
    else document.querySelectorAll("dialog.uc-pamphlet[open]").forEach((other) => other.close());
  }

  document.querySelectorAll("dialog.uc-pamphlet").forEach((dialog) => {
    dialog.addEventListener("close", () => {
      if (location.hash !== "#" + dialog.id) return;
      if (history.state && history.state.ucPamphlet) history.back();
      else history.replaceState(null, "", here);
    });
  });

  document.addEventListener("click", async (event) => {
    const target = event.target;
    const link = target.closest("[data-uc-open]");
    if (link && !(event.ctrlKey || event.metaKey || event.shiftKey || event.button)) {
      const dialog = pamphlet(link.dataset.ucOpen);
      if (dialog) { event.preventDefault(); open(dialog, true); }
      return;
    }
    const dialog = target.closest("dialog.uc-pamphlet");
    if (!dialog) return;
    if (target === dialog || target.closest("[data-uc-close]")) {
      event.preventDefault();
      dialog.close();
    } else if (target.closest("[data-uc-print]")) {
      window.print();
    } else if (target.closest("[data-uc-share]")) {
      const name = target.closest("[data-uc-share]").dataset.ucShare;
      const url = "https://coupon-world.in/phones/upcoming-india/#" + dialog.id;
      const text = name + ": India launch date and confirmed details";
      if (navigator.share) navigator.share({title: name, text, url}).catch(() => {});
      else window.open("https://wa.me/?text=" + encodeURIComponent(text + " " + url), "_blank", "noopener");
    }
  });
  window.addEventListener("popstate", followHash);
  window.addEventListener("hashchange", followHash);

  const today = new Intl.DateTimeFormat("en-CA", {timeZone: "Asia/Kolkata"}).format(new Date());
  document.querySelectorAll("[data-uc-launch]").forEach((node) => {
    const days = Math.round((Date.parse(node.dataset.ucLaunch) - Date.parse(today)) / 86400000);
    if (days < 0) return;
    node.textContent = days === 0 ? "Today" : days === 1 ? "Tomorrow" : "In " + days + " days";
    node.hidden = false;
  });
  if (location.hash) followHash();
})();

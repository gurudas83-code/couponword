(function () {
  "use strict";
  // A saved quote is useful only while its original check remains recent.
  // No network, paid lookup, rewritten timestamps, or price-based quality score.
  function refreshWatchAge() {
    document.querySelectorAll("[data-watch-price-checked]").forEach(function (card) {
      var checked = Date.parse(card.getAttribute("data-watch-price-checked"));
      var gap = card.querySelector("[data-watch-gap]");
      var other = gap ? Date.parse(gap.getAttribute("data-watch-gap")) : checked;
      var now = Date.now();
      var maxAge = 36 * 60 * 60 * 1000;
      if (!Number.isFinite(checked) || !Number.isFinite(other) ||
          Math.max(checked, other) > now || now - Math.min(checked, other) > maxAge) {
        card.querySelector("[data-watch-amount]").textContent = "Check current price";
        card.querySelector("[data-watch-status]").textContent = "Saved check · recheck stock";
        if (gap) gap.hidden = true;
        card.classList.add("cw-watch-stale");
      }
    });
  }
  refreshWatchAge();
  document.addEventListener("visibilitychange", refreshWatchAge);
  window.setInterval(refreshWatchAge, 60000);
}());

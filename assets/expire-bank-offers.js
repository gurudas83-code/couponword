(function () {
  function expire() {
    const now = Date.now() / 1000;
    document.querySelectorAll(".cw-conditional-bank").forEach((section) => {
      section.querySelectorAll("[data-cw-bank-expiry]").forEach((row) => {
        if (Number(row.dataset.cwBankExpiry) <= now) row.remove();
      });
      if (!section.querySelector("[data-cw-bank-expiry]")) section.remove();
    });
  }
  expire();
  window.addEventListener("pageshow", expire);
  document.addEventListener("visibilitychange", expire);
})();

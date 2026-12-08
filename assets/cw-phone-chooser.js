/* 3-step phone checker for /guides/smartphone-buying-guide/.
   Applies the guide's checks to recorded facts in /data/phone_chooser.json.
   A fact that is not recorded is shown as "?" and never counted as a pass.
   Results are filters, not a ranking. */
(function () {
  "use strict";
  var root = document.getElementById("chooser");
  if (!root) return;
  var CHECKS = {
    five_g: "5G", amoled: "AMOLED/OLED", hz120: "120 Hz+", battery: "5,000 mAh+",
    charging: "33 W+ charging", ois: "OIS", ip: "IP54+", updates: "4+ yrs updates"
  };
  var PRESETS = {
    everyday: ["five_g", "battery"], camera: ["ois", "amoled"], gaming: ["hz120", "charging", "amoled"],
    battery: ["battery", "charging"], longterm: ["updates", "ip"]
  };
  var state = { budget: "25000", use: "everyday", must: PRESETS.everyday.slice(), shown: 12 };
  var phones = [];
  var statusEl = document.getElementById("bg-status");
  var resultsEl = document.getElementById("bg-results");

  function esc(text) {
    return String(text == null ? "" : text).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function rupees(n) { return "₹" + Number(n).toLocaleString("en-IN"); }
  function result(check, f) {
    switch (check) {
      case "five_g": return f.five_g;
      case "amoled": return f.amoled;
      case "hz120": return f.refresh_hz == null ? null : f.refresh_hz >= 120;
      case "battery": return f.battery_mah == null ? null : f.battery_mah >= 5000;
      case "charging": return f.charging_w == null ? null : f.charging_w >= 33;
      case "ois": return f.ois;
      case "ip":
        if (!f.ip) return null;
        var d = f.ip.slice(2);
        return /^\d\d$/.test(d) && +d[0] >= 5 && +d[1] >= 4;
      case "updates": return f.security_years == null ? null : f.security_years >= 4;
    }
    return null;
  }
  function syncControls() {
    root.querySelectorAll("[data-budget]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.budget === state.budget)); });
    root.querySelectorAll("[data-use]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.use === state.use)); });
    root.querySelectorAll(".bg-must input").forEach(function (box) { box.checked = state.must.indexOf(box.value) >= 0; });
  }
  function card(item) {
    var p = item.phone;
    var rows = state.must.map(function (c) {
      var r = result(c, p.facts);
      var cls = r === true ? "yes" : r === false ? "no" : "unk";
      var mark = r === true ? "✓" : r === false ? "✕" : "?";
      return '<li class="ck-' + cls + '"><span aria-hidden="true">' + mark + "</span> " + esc(CHECKS[c]) +
        (r == null ? " <small>not recorded</small>" : "") + "</li>";
    }).join("");
    var price = p.price ? '<p class="bg-r-price">' + rupees(p.price) + " <small>seen at " + esc(p.retailer || "a store") +
      (p.price_checked ? " on " + esc(p.price_checked) : "") + " · dated, not today's price</small></p>"
      : '<p class="bg-r-price bg-muted">No dated price recorded · check the store</p>';
    var link = p.url ? '<a href="' + esc(p.url) + '">Full specifications →</a>'
      : '<a href="/?q=' + encodeURIComponent(p.name) + '#mobileResearchSearch">Open in phone search →</a>';
    var stores = (p.retail || []).map(function (r) {
      return '<a class="bg-store" href="' + esc(r.url) + '" target="_blank" rel="nofollow sponsored noopener noreferrer">' +
        esc((r.direct ? "Go to " : "") + r.retailer) + " ↗</a>";
    }).join("");
    var chip = p.facts.chipset ? '<p class="bg-r-chip">' + esc(p.facts.chipset) + "</p>" : "";
    return '<article class="bg-r"><h4>' + esc(p.name) + "</h4>" + chip + price + '<ul class="bg-checks">' + rows + "</ul>" + link +
      (stores ? '<p class="bg-stores">' + stores + "</p>" : "") + "</article>";
  }
  function render() {
    syncControls();
    if (!phones.length) return;
    var budget = state.budget ? Number(state.budget) : null;
    var inBudget = phones.filter(function (p) { return budget == null || (p.price != null && p.price <= budget); });
    var scored = [], failed = 0;
    inBudget.forEach(function (p) {
      var res = state.must.map(function (c) { return result(c, p.facts); });
      if (res.some(function (r) { return r === false; })) { failed += 1; return; }
      scored.push({ phone: p, yes: res.filter(function (r) { return r === true; }).length,
                    unk: res.filter(function (r) { return r == null; }).length });
    });
    scored.sort(function (a, b) {
      return b.yes - a.yes || a.unk - b.unk || (a.phone.price || 9e9) - (b.phone.price || 9e9) ||
        a.phone.name.localeCompare(b.phone.name);
    });
    var budgetText = budget == null ? "any budget" : "a dated price up to " + rupees(budget);
    statusEl.textContent = scored.length + " phones with " + budgetText + " pass every must-have you ticked" +
      (failed ? " (" + failed + " others in this budget fail at least one)" : "") +
      ". Sorted by checks confirmed, then price. Not a ranking. Store links: “Go to” is a matched product page; the others search the model, so confirm the variant.";
    if (!scored.length) {
      resultsEl.innerHTML = '<p class="bg-empty">No phone in our research passes all of these together. Untick one must-have or raise the budget.' +
        (budget != null ? " Many phones have no dated price yet; try “Any budget” to see them." : "") + "</p>";
      return;
    }
    resultsEl.innerHTML = '<div class="bg-r-grid">' + scored.slice(0, state.shown).map(card).join("") + "</div>" +
      (scored.length > state.shown ? '<button type="button" class="bg-more" data-more>Show ' + Math.min(12, scored.length - state.shown) + " more</button>" : "");
  }
  root.addEventListener("click", function (event) {
    var t = event.target.closest("button");
    if (!t) return;
    if (t.dataset.budget !== undefined) { state.budget = t.dataset.budget; state.shown = 12; }
    else if (t.dataset.use) { state.use = t.dataset.use; state.must = PRESETS[state.use].slice(); state.shown = 12; }
    else if (t.hasAttribute("data-more")) { state.shown += 12; }
    else return;
    render();
  });
  root.addEventListener("change", function (event) {
    if (!event.target.matches(".bg-must input")) return;
    state.must = Array.prototype.filter.call(root.querySelectorAll(".bg-must input"), function (b) { return b.checked; })
      .map(function (b) { return b.value; });
    state.shown = 12;
    render();
  });
  document.addEventListener("click", function (event) {
    var link = event.target.closest("[data-preset]");
    if (!link || !PRESETS[link.dataset.preset]) return;
    state.use = link.dataset.preset; state.must = PRESETS[state.use].slice(); state.shown = 12;
    render();
  });
  syncControls();
  fetch("/data/phone_chooser.json", { credentials: "same-origin" })
    .then(function (r) { if (!r.ok) throw new Error("load"); return r.json(); })
    .then(function (data) { phones = data.phones || []; render(); })
    .catch(function () { statusEl.textContent = "The phone list could not load. Browse phone specifications instead."; });
})();

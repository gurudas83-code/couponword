/* 3-step phone checker for /guides/smartphone-buying-guide/.
   Applies the guide's checks to recorded facts in /data/phone_chooser.json.
   A fact that is not recorded is shown as "?" and never counted as a pass.
   Results are filters, not a ranking. */
(function () {
  "use strict";
  // "Before you pay" checklist: ticks are kept on this device only.
  var list = document.querySelector(".bg-checklist[data-store]");
  if (list) {
    var key = list.dataset.store, boxes = list.querySelectorAll("input[type=checkbox]");
    var saved = document.querySelector(".bg-saved");
    var load = function () { try { return JSON.parse(localStorage.getItem(key) || "[]"); } catch (e) { return []; } };
    var save = function () {
      var on = [];
      boxes.forEach(function (b, i) { if (b.checked) on.push(i); });
      try { if (on.length) localStorage.setItem(key, JSON.stringify(on)); else localStorage.removeItem(key); } catch (e) {}
      if (saved) saved.hidden = !on.length;
    };
    load().forEach(function (i) { if (boxes[i]) boxes[i].checked = true; });
    if (saved) saved.hidden = !load().length;
    list.addEventListener("change", save);
    var clear = document.querySelector(".bg-clear");
    if (clear) clear.addEventListener("click", function () { boxes.forEach(function (b) { b.checked = false; }); save(); });
  }
  var root = document.getElementById("chooser");
  if (!root) return;
  var HI = root.dataset.lang === "hi";
  var CHECKS = HI ? {
    five_g: "5G", amoled: "AMOLED/OLED", hz120: "120 Hz+", battery: "5,000 mAh+",
    charging: "33 W+ चार्जिंग", ois: "OIS", ip: "IP54+", updates: "4+ साल अपडेट"
  } : {
    five_g: "5G", amoled: "AMOLED/OLED", hz120: "120 Hz+", battery: "5,000 mAh+",
    charging: "33 W+ charging", ois: "OIS", ip: "IP54+", updates: "4+ yrs updates"
  };
  var L = HI ? {
    notRec: "दर्ज नहीं", unpub: "कंपनी यह नहीं बताती",
    tip: function (label, n) { return "सुझाव: “" + label + "” हटाएँ तो " + n + " फोन दिखेंगे"; }, seenAt: " देखी गई ", on: " पर, ", dated: "तारीख़ वाली क़ीमत, आज की नहीं", aStore: "किसी स्टोर",
    noPrice: "तारीख़ वाली क़ीमत दर्ज नहीं · स्टोर पर देखें", full: "पूरी स्पेसिफिकेशन →", search: "फोन सर्च में खोलें →",
    go: function (r) { return r.direct ? r.retailer + " पर जाएँ" : r.retailer; },
    anyBudget: "कोई भी बजट", upTo: function (b) { return b + " तक की तारीख़ वाली क़ीमत"; },
    status: function (n, bt, failed) {
      return n + " फोन (" + bt + ") आपकी टिक की हुई हर ज़रूरी शर्त पूरी करते हैं" +
        (failed ? " (इस बजट के " + failed + " दूसरे फोन कम से कम एक शर्त में फेल)" : "") +
        "। क्रम: पक्के चेक, फिर क़ीमत। यह रैंकिंग नहीं है। “? दर्ज नहीं” वाला चेक गिना नहीं जाता। स्टोर लिंक: “पर जाएँ” मिलाया हुआ प्रोडक्ट पेज है; बाक़ी मॉडल की सर्च हैं, वेरिएंट मिला लें।";
    },
    empty: "हमारी रिसर्च का कोई फोन ये सब शर्तें एक साथ पूरी नहीं करता। एक शर्त हटाएँ या बजट बढ़ाएँ।",
    emptyBudget: " कई फोन की तारीख़ वाली क़ीमत अभी दर्ज नहीं; उन्हें देखने के लिए “कोई भी बजट” चुनें।",
    more: function (n) { return n + " और दिखाएँ"; }, fail: "फोन की सूची लोड नहीं हुई। फोन स्पेसिफिकेशन पेज देखें।"
  } : {
    notRec: "not recorded", unpub: "maker doesn't publish",
    tip: function (label, n) { return "Tip: untick “" + label + "” to see " + n + " phones"; }, seenAt: " seen at ", on: " on ", dated: "dated, not today's price", aStore: "a store",
    noPrice: "No dated price recorded · check the store", full: "Full specifications →", search: "Open in phone search →",
    go: function (r) { return (r.direct ? "Go to " : "") + r.retailer; },
    anyBudget: "any budget", upTo: function (b) { return "a dated price up to " + b; },
    status: function (n, bt, failed) {
      return n + " phones with " + bt + " pass every must-have you ticked" +
        (failed ? " (" + failed + " others in this budget fail at least one)" : "") +
        ". Sorted by checks confirmed, then price. Not a ranking. A check marked “? not recorded” is not counted. Store links: “Go to” is a matched product page; the others search the model, so confirm the variant.";
    },
    empty: "No phone in our research passes all of these together. Untick one must-have or raise the budget.",
    emptyBudget: " Many phones have no dated price yet; try “Any budget” to see them.",
    more: function (n) { return "Show " + n + " more"; }, fail: "The phone list could not load. Browse phone specifications instead."
  };
  var FACT = { five_g: "five_g", amoled: "amoled", hz120: "refresh_hz", battery: "battery_mah",
    charging: "charging_w", ois: "ois", ip: "ip", updates: "security_years" };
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
        (r == null ? " <small>" + ((p.unpublished || {})[FACT[c]] ? L.unpub : L.notRec) + "</small>" : "") + "</li>";
    }).join("");
    var price = p.price ? '<p class="bg-r-price">' + rupees(p.price) + " <small>" +
      (HI ? esc(p.retailer || L.aStore) + " पर" + (p.price_checked ? " " + esc(p.price_checked) + " को" : "") + " देखी गई · " + L.dated
          : "seen at " + esc(p.retailer || L.aStore) + (p.price_checked ? " on " + esc(p.price_checked) : "") + " · " + L.dated) + "</small></p>"
      : '<p class="bg-r-price bg-muted">' + L.noPrice + "</p>";
    var link = p.url ? '<a href="' + esc(p.url) + '">' + L.full + "</a>"
      : '<a href="/?q=' + encodeURIComponent(p.name) + '#mobileResearchSearch">' + L.search + "</a>";
    var stores = (p.retail || []).map(function (r) {
      return '<a class="bg-store" href="' + esc(r.url) + '" target="_blank" rel="nofollow sponsored noopener noreferrer">' +
        esc(L.go(r)) + " ↗</a>";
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
    var budgetText = budget == null ? L.anyBudget : L.upTo(rupees(budget));
    statusEl.textContent = L.status(scored.length, budgetText, failed);
    // Few results: name the one must-have whose removal opens up the most phones.
    var tip = "";
    if (scored.length < 3 && state.must.length > 1) {
      var best = null;
      state.must.forEach(function (c) {
        var rest = state.must.filter(function (x) { return x !== c; });
        var n = inBudget.filter(function (p) { return !rest.some(function (x) { return result(x, p.facts) === false; }); }).length;
        if (n > scored.length && (!best || n > best.n)) best = { c: c, n: n };
      });
      if (best) tip = '<button type="button" class="bg-tip" data-drop="' + best.c + '">' + esc(L.tip(CHECKS[best.c], best.n)) + "</button>";
    }
    if (!scored.length) {
      resultsEl.innerHTML = tip + '<p class="bg-empty">' + L.empty + (budget != null ? L.emptyBudget : "") + "</p>";
      return;
    }
    resultsEl.innerHTML = tip + '<div class="bg-r-grid">' + scored.slice(0, state.shown).map(card).join("") + "</div>" +
      (scored.length > state.shown ? '<button type="button" class="bg-more" data-more>' + L.more(Math.min(12, scored.length - state.shown)) + "</button>" : "");
  }
  root.addEventListener("click", function (event) {
    var t = event.target.closest("button");
    if (!t) return;
    if (t.dataset.budget !== undefined) { state.budget = t.dataset.budget; state.shown = 12; }
    else if (t.dataset.use) { state.use = t.dataset.use; state.must = PRESETS[state.use].slice(); state.shown = 12; }
    else if (t.hasAttribute("data-more")) { state.shown += 12; }
    else if (t.dataset.drop) { state.must = state.must.filter(function (c) { return c !== t.dataset.drop; }); state.shown = 12; }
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
    .catch(function () { statusEl.textContent = L.fail; });
})();

/* Budget x priority finder for /guides/phone-budget-guides/.
   Same rules as python/guide_hub.py: dated prices only, an unrecorded fact is "?"
   and never a pass, results are a filter (checks confirmed, fewer unknowns, lower price), not a ranking. */
(function () {
  "use strict";
  var root = document.getElementById("finder");
  if (!root) return;
  var LABELS = { five_g: "5G", amoled: "AMOLED/OLED", hz120: "120 Hz+", battery: "5,000 mAh+",
    charging: "33 W+ charging", ois: "OIS camera", ip: "IP54+", updates: "4+ yrs updates" };
  var PRIORITIES = {
    allround: ["All-rounder", ["five_g", "battery"], "/guides/smartphone-buying-guide/", "smartphone buying guide"],
    camera: ["Camera", ["ois", "amoled"], "/seo/camera-phone-buying-guide.html", "camera guide"],
    battery: ["Battery", ["battery", "charging"], "/seo/battery-phone-buying-guide.html", "battery guide"],
    gaming: ["Gaming", ["hz120", "charging", "amoled"], "/seo/gaming-phone-buying-guide.html", "gaming guide"],
    display: ["Display", ["amoled", "hz120"], "/seo/phone-display-buying-guide.html", "display guide"],
    longterm: ["Keep 4–5 years", ["updates", "ip"], "/seo/phone-software-support-guide.html", "software support guide"]
  };
  var statusEl = document.getElementById("hub-status");
  var resultsEl = document.getElementById("hub-results");
  var nextEl = document.getElementById("hub-next");
  var phones = null, shown = 6;
  var state = { band: root.querySelector('[data-band][aria-pressed="true"]'), priority: "allround" };

  function esc(t) {
    return String(t == null ? "" : t).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function rupees(n) { return "₹" + Number(n).toLocaleString("en-IN"); }
  function readable(iso) {
    var d = new Date(iso + "T00:00:00");
    return isNaN(d) ? iso : d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
  }
  function check(c, f) {
    switch (c) {
      case "five_g": case "amoled": case "ois": return f[c] == null ? null : f[c];
      case "hz120": return f.refresh_hz == null ? null : f.refresh_hz >= 120;
      case "battery": return f.battery_mah == null ? null : f.battery_mah >= 5000;
      case "charging": return f.charging_w == null ? null : f.charging_w >= 33;
      case "ip":
        var d = (f.ip || "").slice(2);
        return /^\d\d$/.test(d) ? (+d[0] >= 5 && +d[1] >= 4) : null;
      case "updates": return f.security_years == null ? null : f.security_years >= 4;
    }
    return null;
  }
  function card(p, checks) {
    var rows = checks.map(function (c) {
      var r = check(c, p.facts);
      var cls = r === true ? "yes" : r === false ? "no" : "unk";
      var mark = r === true ? "✓" : r === false ? "✕" : "?";
      return '<li class="ck-' + cls + '"><span aria-hidden="true">' + mark + "</span> " + esc(LABELS[c]) +
        (r == null ? " <small>not recorded</small>" : "") + "</li>";
    }).join("");
    var link = p.url ? '<a href="' + esc(p.url) + '">Full specifications →</a>'
      : '<a href="/?q=' + encodeURIComponent(p.name) + '#mobileResearchSearch">Open in phone search →</a>';
    var chip = p.facts.chipset && !/^[\d.\s]*GHz$/i.test(p.facts.chipset) ? '<p class="hub-r-chip">' + esc(p.facts.chipset) + "</p>" : "";
    return '<article class="hub-r"><h3>' + esc(p.name) + "</h3>" + chip +
      '<p class="hub-r-price">' + rupees(p.price) + " <small>seen at " + esc(p.retailer || "a store") +
      (p.price_checked ? " on " + esc(readable(p.price_checked)) : "") + "</small></p>" +
      '<ul class="hub-checks">' + rows + "</ul>" + link + "</article>";
  }
  function render() {
    root.querySelectorAll("[data-band]").forEach(function (b) { b.setAttribute("aria-pressed", String(b === state.band)); });
    root.querySelectorAll("[data-priority]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.priority === state.priority)); });
    var pr = PRIORITIES[state.priority], checks = pr[1];
    var band = state.band, floor = Number(band.dataset.band), cap = band.dataset.cap ? Number(band.dataset.cap) : null;
    var label = band.textContent;
    nextEl.innerHTML = 'Next: <a href="' + esc(band.dataset.guide) + '">' + esc(label) + ' budget guide</a> · <a href="' +
      esc(pr[2]) + '">' + esc(pr[3]) + '</a> · <a href="/compare/">compare two phones</a>';
    if (!phones) return;
    var passed = [], failed = 0;
    phones.forEach(function (p) {
      if (!p.price || p.price < floor || (cap != null && p.price >= cap)) return;
      var res = checks.map(function (c) { return check(c, p.facts); });
      if (res.indexOf(false) >= 0) { failed += 1; return; }
      passed.push({ p: p, yes: res.filter(function (r) { return r === true; }).length,
                    unk: res.filter(function (r) { return r == null; }).length });
    });
    passed.sort(function (a, b) {
      return b.yes - a.yes || a.unk - b.unk || a.p.price - b.p.price || a.p.name.localeCompare(b.p.name);
    });
    statusEl.textContent = passed.length + (passed.length === 1 ? " phone" : " phones") + " with a dated price in " + label + " pass every " +
      pr[0].toLowerCase() + " check" + (failed ? " (" + failed + (failed === 1 ? " other fails" : " others fail") + " at least one)" : "") + ".";
    if (!passed.length) {
      resultsEl.innerHTML = '<p class="hub-empty">No phone with a dated price in this range passes these checks together. Try a different priority, the next budget up, or <a href="/#mobileResearchSearch">search all phones</a>.</p>';
      return;
    }
    resultsEl.innerHTML = '<div class="hub-r-grid">' + passed.slice(0, shown).map(function (x) { return card(x.p, checks); }).join("") + "</div>" +
      (passed.length > shown ? '<button type="button" class="hub-more" data-more>Show ' + Math.min(6, passed.length - shown) + " more</button>" : "");
  }
  root.addEventListener("click", function (e) {
    var t = e.target.closest("button");
    if (!t) return;
    if (t.dataset.band !== undefined) { state.band = t; shown = 6; }
    else if (t.dataset.priority) { state.priority = t.dataset.priority; shown = 6; }
    else if (t.hasAttribute("data-more")) { shown += 6; }
    else return;
    render();
  });
  fetch("/data/phone_chooser.json", { credentials: "same-origin" })
    .then(function (r) { if (!r.ok) throw new Error("load"); return r.json(); })
    .then(function (d) { phones = d.phones || []; render(); })
    .catch(function () { statusEl.textContent = "Live filtering could not load. The list below is the default; open a budget guide instead."; });
})();

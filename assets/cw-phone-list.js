/* Filters, sorting and side-by-side comparison on the one list of all phones. */
(function () {
  "use strict";
  var tools = document.querySelector(".cwl-tools"); if (!tools) return;
  var hi = document.documentElement.lang.indexOf("hi") === 0, T = function (en, h) { return hi ? h : en; };
  var cards = [].slice.call(document.querySelectorAll(".repo-phone")), sections = [].slice.call(document.querySelectorAll(".repo-brand"));
  var query = document.getElementById("repo-query"), budget = document.getElementById("cwl-budget"), need = document.getElementById("cwl-need"), sort = document.getElementById("cwl-sort"), count = document.getElementById("repo-count");
  var brands = document.querySelector(".repo-brands"), more = document.querySelector(".cwl-more"), flat = document.querySelector(".cwl-flat"), STEP = 24, shown = STEP;
  var home = cards.map(function (c) { return c.parentNode; });
  // The figures sit in one attribute, in this order (python/page_slimming.py writes it).
  var FIGURES = ["mah", "hz", "w", "inch", "main", "uw", "front", "ip", "ois", "sec", "price"];
  var facts = new Map(cards.map(function (c) {
    var f = {}, parts = (c.getAttribute("data-f") || "").split("|"), line = c.querySelector(".repo-facts"), price = c.querySelector(".repo-price");
    FIGURES.forEach(function (key, i) { f[key] = parts[i] || ""; });
    f.line = line ? line.textContent : "";
    // The line of facts opens with the processor, unless the maker does not name one.
    var first = f.line.split(" · ")[0].trim(); f.chip = /^[\d.,]+[\s-]*(inch|इंच|mAh|MP)|^[45]G$|^(Camera|कैमरा) /i.test(first) ? "" : first;
    f.note = price ? price.textContent.split(" · ").slice(1).join(" · ") : "";
    return [c, f];
  }));
  function n(card, key) { return Number(facts.get(card)[key]) || 0; }
  var needs = {
    battery: function (c) { return n(c, "mah") >= 6000; }, fast: function (c) { return n(c, "w") >= 45; }, smooth: function (c) { return n(c, "hz") >= 120; },
    ois: function (c) { return facts.get(c).ois === "1"; }, water: function (c) { return /IP6[789]/.test(facts.get(c).ip); }, updates: function (c) { return n(c, "sec") >= 5; }
  };
  function range() { var p = (budget.value || "").split("-"); return p.length === 2 ? [Number(p[0]), Number(p[1])] : null; }
  function active() { return query.value.trim() || budget.value || need.value || sort.value; }
  function state() {
    var p = new URLSearchParams(); if (query.value.trim()) p.set("q", query.value.trim()); if (budget.value) p.set("budget", budget.value); if (need.value) p.set("need", need.value); if (sort.value) p.set("sort", sort.value);
    history.replaceState(null, "", location.pathname + (String(p) ? "#" + p : ""));
  }
  function run(keep) {
    if (!keep) shown = STEP;
    var words = query.value.toLowerCase().trim().split(/\s+/).filter(Boolean), r = range(), on = !!active();
    var hits = cards.filter(function (c) {
      var text = (c.getAttribute("data-name") + " " + (c.getAttribute("data-words") || "") + " " + facts.get(c).line + " " + facts.get(c).ip).toLowerCase(), tight = text.replace(/\s+/g, "");
      return words.every(function (w) { return text.indexOf(w) >= 0 || tight.indexOf(w) >= 0; }) && (!r || (n(c, "price") >= r[0] && n(c, "price") <= r[1])) && (!need.value || needs[need.value](c));
    });
    if (sort.value || r) {
      var key = sort.value || "price", up = key === "price";
      hits = hits.filter(function (c) { return n(c, key); }).sort(function (a, b) { return up ? n(a, key) - n(b, key) : n(b, key) - n(a, key); });
    }
    cards.forEach(function (c, i) { c.hidden = true; if (c.parentNode !== home[i]) home[i].appendChild(c); });
    flat.hidden = !on;
    hits.forEach(function (c, i) { c.hidden = i >= shown; if (on) flat.appendChild(c); });
    if (!on) cards.forEach(function (c, i) { home[i].appendChild(c); });
    sections.forEach(function (s) { s.hidden = on || !s.querySelector(".repo-phone:not([hidden])"); });
    if (brands) brands.hidden = !!on;
    more.hidden = hits.length <= shown; more.textContent = T("Show more phones", "और फ़ोन दिखाएँ") + " (" + (hits.length - shown) + ")";
    count.textContent = on ? (hits.length ? T(hits.length + (hits.length === 1 ? " phone" : " phones") + " found", hits.length + " फ़ोन मिले") + (r || sort.value === "price" ? T(". Prices are from the date on each card.", "। दाम हर कार्ड पर लिखी तारीख के हैं।") : "") : T("No phone matches. Remove one filter, or check the spelling.", "कोई फ़ोन नहीं मिला। एक फ़िल्टर हटाएँ या नाम फिर से लिखें।")) : "";
  }
  function change() { run(); state(); }
  query.addEventListener("input", change);
  [budget, need, sort].forEach(function (s) { s.addEventListener("change", change); });
  document.getElementById("cwl-reset").addEventListener("click", function () { query.value = budget.value = need.value = sort.value = ""; change(); });
  more.addEventListener("click", function () { shown += STEP * 2; run(true); });
  // A brand chip or a phone link shows the whole list and jumps there.
  function jump(id) { var el = id && document.getElementById(id); if (!el || !(el.matches(".repo-phone,.repo-brand"))) return false; query.value = budget.value = need.value = sort.value = ""; shown = cards.length; run(true); el.scrollIntoView({behavior: "instant", block: "start"}); return true; }
  document.addEventListener("click", function (e) { var a = e.target.closest && e.target.closest('a[href^="#"]'); if (a && jump(decodeURIComponent(a.getAttribute("href").slice(1)))) { e.preventDefault(); history.replaceState(null, "", a.getAttribute("href")); } });
  function start() {
    var hash = decodeURIComponent(location.hash.slice(1)); if (hash && jump(hash)) return;
    var p = new URLSearchParams(location.hash.slice(1));
    query.value = p.get("q") || ""; need.value = p.get("need") || ""; sort.value = p.get("sort") || ""; budget.value = p.get("budget") || "";
    [budget, need, sort].forEach(function (s) { if (s.selectedIndex < 0) s.value = ""; });
    run();
  }
  window.addEventListener("hashchange", start);

  /* Compare two or three phones without leaving the list. */
  var picked = [], bar = document.createElement("div"); bar.className = "cwl-bar"; bar.hidden = true; bar.setAttribute("role", "status");
  var label = document.createElement("span"), go = document.createElement("button"), clear = document.createElement("button");
  go.type = clear.type = "button"; go.textContent = T("Compare", "तुलना करें"); clear.textContent = T("Clear", "हटाएँ"); clear.className = "cwl-clear"; bar.appendChild(label); bar.appendChild(clear); bar.appendChild(go); document.body.appendChild(bar);
  function name(c) { return c.querySelector("h3").textContent; }
  function refresh() { bar.hidden = !picked.length; go.disabled = picked.length < 2; go.style.opacity = picked.length < 2 ? .5 : 1; label.textContent = picked.length < 2 ? T("Pick one more phone to compare", "तुलना के लिए एक फ़ोन और चुनें") : picked.map(name).join(T(" and ", " और ")); }
  cards.forEach(function (c) {
    var l = document.createElement("label"), box = document.createElement("input"); l.className = "cwl-pick"; box.type = "checkbox"; l.appendChild(box); l.appendChild(document.createTextNode(T("Compare", "तुलना में जोड़ें")));
    box.addEventListener("change", function () {
      if (box.checked) { if (picked.length === 3) { var old = picked.shift(); old.querySelector(".cwl-pick input").checked = false; } picked.push(c); } else picked = picked.filter(function (x) { return x !== c; });
      refresh();
    });
    c.insertBefore(l, c.querySelector("h3").nextSibling);
  });
  clear.addEventListener("click", function () { picked.forEach(function (c) { c.querySelector(".cwl-pick input").checked = false; }); picked = []; refresh(); });
  var ROWS = [["price", T("Price seen", "देखा गया दाम"), "₹", "", -1], ["inch", T("Screen", "स्क्रीन"), "", T(" inch", " इंच"), 0], ["hz", T("Refresh rate", "रिफ्रेश रेट"), "", " Hz", 1], ["chip", T("Processor", "प्रोसेसर"), "", "", 0], ["mah", T("Battery", "बैटरी"), "", " mAh", 1], ["w", T("Charging", "चार्जिंग"), "", " W", 1], ["main", T("Main camera", "मुख्य कैमरा"), "", " MP", 0], ["uw", T("Ultrawide", "अल्ट्रावाइड"), "", " MP", 1], ["ois", "OIS", "", "", 0], ["front", T("Front camera", "सेल्फी कैमरा"), "", " MP", 0], ["ip", T("Water and dust", "पानी और धूल"), "", "", 0], ["sec", T("Security updates", "सिक्योरिटी अपडेट"), "", T(" years", " साल"), 1]];
  var dialog;
  go.addEventListener("click", function () {
    if (dialog) dialog.remove();
    dialog = document.createElement("dialog"); dialog.className = "cwl-dialog"; dialog.setAttribute("aria-label", T("Phone comparison", "फ़ोन की तुलना"));
    var wrap = document.createElement("div"), table = document.createElement("table"), head = table.createTHead().insertRow(), body = table.createTBody(); wrap.className = "cwl-scroll";
    head.appendChild(document.createElement("th"));
    picked.forEach(function (c) { var th = document.createElement("th"), a = c.querySelector("h3 a"); if (a) { var b = document.createElement("a"); b.href = a.href; b.textContent = name(c); th.appendChild(b); } else th.textContent = name(c); head.appendChild(th); });
    ROWS.forEach(function (r) {
      var values = picked.map(function (c) { return facts.get(c)[r[0]]; }); if (!values.some(Boolean)) return;
      var tr = body.insertRow(), th = document.createElement("th"), known = values.filter(Boolean).map(Number), best = r[4] && known.length === values.length && Math.min.apply(null, known) !== Math.max.apply(null, known) ? (r[4] > 0 ? Math.max : Math.min).apply(null, known) : null; th.textContent = r[1]; tr.appendChild(th);
      values.forEach(function (v, i) {
        var td = tr.insertCell(), text = !v ? T("Not recorded", "दर्ज नहीं") : r[0] === "ois" ? (v === "1" ? T("Yes", "हाँ") : T("No", "नहीं")) : r[2] + (/^\d{4,}$/.test(v) ? Number(v).toLocaleString("en-IN") : v) + r[3];
        td.textContent = text; if (r[0] === "price" && v) { var s = document.createElement("small"); s.style.display = "block"; s.textContent = facts.get(picked[i]).note; td.appendChild(s); }
        if (best !== null && Number(v) === best) td.className = "cwl-best";
      });
    });
    wrap.appendChild(table); dialog.appendChild(wrap);
    var p = document.createElement("p"); p.textContent = T("Green marks the higher recorded figure, or the lower price seen. It is not a test result. Check that the prices are for the same RAM and storage.", "हरा रंग ज़्यादा दर्ज आँकड़ा या कम देखा गया दाम दिखाता है; यह टेस्ट का नतीजा नहीं है। देख लें कि दाम एक जैसी RAM और स्टोरेज के हैं।"); dialog.appendChild(p);
    var x = document.createElement("button"); x.type = "button"; x.textContent = T("Close", "बंद करें"); x.onclick = function () { dialog.close(); }; dialog.appendChild(x);
    document.body.appendChild(dialog); dialog.showModal();
  });
  start(); refresh();
})();

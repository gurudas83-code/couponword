/* Homepage search: suggestions, spelling, Hindi/Hinglish budgets, and TV, earbuds
   and charger lookups. Phone matching itself stays in mobile-research-preview.js.
   Local only: one small index of pages that exist in this build, no paid API. */
(function (root) {
  "use strict";
  var STOP = /^(?:a|an|the|and|or|of|for|in|with|to|is|me|my|best|good|top|new|latest|buy|price|prices|cost|rate|india|indian|specs?|specifications?|review|details?|under|below|within|upto|budget|rs|inr|phones?|mobiles?|smartphones?|smart|tvs?|television|earbuds?|earphones?|headphones?|buds|chargers?|adapter|ka|ki|ke|ko|se|mein|wala|wale|wali|hai|chahiye|accha|acha|which|what|how|show|find|want|need)$/;
  // Ordinary words that must never be "corrected" into a phone name.
  var PLAIN = ("camera battery gaming display screen software support update updates storage memory charging charge fast wireless " +
    "waterproof water dust curved small compact large light slim rugged parents student office college amoled android inch " +
    "noise cancelling cancellation foldable folding bank power power-bank cable watch tablet laptop between compare versus without " +
    "exclude except should clean better quality photo video selfie night speaker audio colour color black white blue green red " +
    "today stock offer offers deal deals coupon online amazon flipkart croma reliance cheap cheapest sasta value money").split(" ");

  function fold(value) {
    return String(value == null ? "" : value).toLowerCase()
      .replace(/(\d)\s*(?:["″”]|inches\b)/g, "$1 inch").replace(/[’']/g, "")
      .replace(/[^a-z0-9ऀ-ॿ]+/g, " ").replace(/\s+/g, " ").trim();
  }
  function words(value) { return fold(value).split(" ").filter(Boolean); }
  function keywords(value) { return words(value).filter(function (w) { return !STOP.test(w); }); }

  function near(a, b, limit) {  // optimal string alignment distance <= limit
    if (Math.abs(a.length - b.length) > limit) return false;
    var prev2, prev = [], row, i, j;
    for (j = 0; j <= b.length; j++) prev[j] = j;
    for (i = 1; i <= a.length; i++) {
      row = [i];
      for (j = 1; j <= b.length; j++) {
        row[j] = Math.min(prev[j] + 1, row[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) row[j] = Math.min(row[j], prev2[j - 2] + 1);
      }
      prev2 = prev; prev = row;
    }
    return prev[b.length] <= limit;
  }

  function vocabulary(index) {
    var counts = {};
    index.forEach(function (item) {
      if (item.k === "guide") return;
      words(item.n).forEach(function (w) { if (/^[a-z]{4,}$/.test(w)) counts[w] = (counts[w] || 0) + 1; });
    });
    return counts;
  }
  function correct(query, vocab) {
    var changed = false;
    var fixed = words(query).map(function (w) {
      if (!/^[a-z]{4,}$/.test(w) || vocab[w] || STOP.test(w) || PLAIN.indexOf(w) >= 0) return w;
      var best = null;
      Object.keys(vocab).forEach(function (v) {
        if (v[0] === w[0] && near(w, v, w.length >= 8 ? 2 : 1) && (!best || vocab[v] > vocab[best])) best = v;
      });
      if (best) { changed = true; return best; }
      return w;
    }).join(" ");
    return changed ? fixed : null;
  }

  function category(query) {
    var q = " " + fold(query) + " ";
    if (/ (?:tv|tvs|television|televisions|टीवी|टेलीविजन) /.test(q) || / \d{2} ?inch /.test(q) && !/phone|mobile/.test(q)) return "tv";
    if (/ (?:earbuds?|earphones?|headphones?|tws|buds|ईयरबड्स|ईयरबड|हेडफोन) /.test(q)) return "earbuds";
    if (/ (?:chargers?|adapter|power ?bank|चार्जर|पावरबैंक) /.test(q) && !/ (?:with|in box|ke saath) /.test(q)) return "accessory";
    return "phone";
  }

  // "20000 to 25000", "20k-25k", "20000 se 25000 phone" -> the range wording the matcher reads.
  function range(query) {
    var text = String(query).toLowerCase().replace(/,/g, "");
    var m = text.match(/(?:₹|rs\.?\s*)?(\d+(?:\.\d+)?)\s*(k|thousand|hazar|हजार|हज़ार)?\s*(?:to|-|–|se|से|and)\s*(?:₹|rs\.?\s*)?(\d+(?:\.\d+)?)\s*(k|thousand|hazar|हजार|हज़ार)?(?![\w])/);
    if (!m || /\b(?:gb|mah|hz|mp|inch)\b/.test(m[0])) return null;
    var high = Number(m[3]) * (m[4] ? 1000 : 1), low = Number(m[1]) * (m[2] || (m[4] && Number(m[1]) < 1000) ? 1000 : 1);
    if (low < 1000 || high < 1000 || low >= high || high > 400000) return null;
    var rest = text.replace(m[0], " ").replace(/\b(?:between|from|ke|beech|under)\b/g, " ").replace(/\s+/g, " ").trim();
    return ((/phone|mobile/.test(rest) ? rest : rest + " phone") + " between " + low + " and " + high).trim();
  }

  function score(item, keys) {
    var name = words(item.n), extra = item.t ? words(item.t) : [], total = 0;
    for (var i = 0; i < keys.length; i++) {
      var key = keys[i], hit = 0;
      if (name.indexOf(key) >= 0) hit = 3;
      else if (extra.indexOf(key) >= 0) hit = 2;
      else if (i === keys.length - 1 && name.some(function (w) { return w.indexOf(key) === 0; })) hit = 1;
      if (!hit) return 0;
      total += hit;
    }
    return total * 100 - name.length;
  }
  function find(index, query, kind, limit) {
    var keys = kind === "guide" ? words(query).filter(function (w) { return w.length > 2 && !/^(?:the|and|for|with|best|good|phones?|mobiles?)$/.test(w); }) : keywords(query);
    if (!keys.length) return [];
    return index.filter(function (item) { return !kind || item.k === kind; })
      .map(function (item) { return {item: item, score: score(item, keys)}; })
      .filter(function (x) { return x.score > 0; })
      .sort(function (a, b) { return b.score - a.score || a.item.n.localeCompare(b.item.n); })
      .slice(0, limit || 6).map(function (x) { return x.item; });
  }

  // Guides for a need, trying all words first and then the most specific one.
  var NEED = {waterproof: "water", "ip68": "water", curved: "display", photo: "camera", selfie: "camera", pubg: "bgmi", mummy: "parents", papa: "parents", college: "students", student: "students"};
  function guidesFor(index, query) {
    var asked = fold(query).split(" ").map(function (w) { return NEED[w] || w; }), rows = find(index, asked.join(" "), "guide", 4);
    for (var i = 0; !rows.length && i < asked.length; i++) if (asked[i].length > 3 && !STOP.test(asked[i])) rows = find(index, asked[i], "guide", 4);
    return rows;
  }

  // "A36 या A56", "S25 or S26": two model names with "or" between them is a comparison.
  function versus(query) {
    return String(query || "").replace(/([a-z]+\s?\d{1,3}[a-z+]*(?:\s+(?:5g|pro|plus|ultra|lite|fe|max))*)\s+(?:या|ya|or)\s+(?=(?:[a-z]+\s+){0,3}[a-z]*\d{1,3})/gi, "$1 vs ");
  }
  // The TV sizes closest to one we do not list, nearest first.
  function nearestTvs(index, size, limit) {
    return index.filter(function (x) { return x.k === "tv" && /\b\d+ inch\b/.test(x.t || ""); })
      .map(function (x) { return {item: x, gap: Math.abs(Number(x.t.match(/\b(\d+) inch\b/)[1]) - size)}; })
      .sort(function (a, b) { return a.gap - b.gap; }).slice(0, limit).map(function (x) { return x.item; });
  }

  var core = {versus: versus, nearestTvs: nearestTvs, guidesFor: guidesFor, fold: fold, correct: correct, vocabulary: vocabulary, category: category, range: range, find: find, keywords: keywords};
  root.CouponWorldHomeSearch = core;
  if (typeof document === "undefined") return;

  var input = document.getElementById("heroSearch"), button = document.getElementById("heroSearchButton");
  var list = document.getElementById("cwSearchSuggestions"), answer = document.getElementById("cwSearchAnswer");
  if (!input || !button || !list || !answer) return;
  var index = null, vocab = {}, loading = null, active = -1, shown = [], replaying = false, turn = 0;

  function load() {
    if (!loading) loading = fetch("/data/home_search_index.json?v=20261223", {credentials: "same-origin"})
      .then(function (r) { if (!r.ok) throw Error("index"); return r.json(); })
      .then(function (rows) { index = rows; vocab = vocabulary(rows); })
      .catch(function () { loading = null; });
    return loading;
  }
  input.addEventListener("focus", load, {once: true});
  if (root.requestIdleCallback) root.requestIdleCallback(load, {timeout: 3000}); else root.setTimeout(load, 1500);

  var KIND = {phone: "Phone", tv: "TV", earbuds: "Earbuds", accessory: "Charging", guide: "Guide"};
  function link(item) {
    var a = document.createElement("a"), kind = document.createElement("small");
    a.href = item.u; a.textContent = item.n; kind.textContent = KIND[item.k] || ""; a.appendChild(kind);
    return a;
  }

  /* suggestions */
  function close() { list.hidden = true; list.textContent = ""; shown = []; active = -1; input.setAttribute("aria-expanded", "false"); input.removeAttribute("aria-activedescendant"); }
  function suggest() {
    var q = input.value.trim();
    if (!index || q.length < 2) return close();
    var kind = category(q), rows = find(index, q, kind, 6);
    if (kind === "phone" && rows.length < 6) {
      ["tv", "earbuds", "accessory"].forEach(function (k) { rows = rows.concat(find(index, q, k, 2)); });
    }
    if (rows.length < 6) rows = rows.concat(find(index, q, "guide", 2));
    shown = rows.slice(0, 6); active = -1; list.textContent = "";
    if (!shown.length) return close();
    shown.forEach(function (item, i) {
      var li = document.createElement("li"); li.id = "cw-suggest-" + i; li.setAttribute("role", "option"); li.setAttribute("aria-selected", "false");
      var text = document.createElement("span"), kindLabel = document.createElement("small");
      text.textContent = item.n; kindLabel.textContent = KIND[item.k]; li.appendChild(text); li.appendChild(kindLabel);
      li.addEventListener("mousedown", function (e) { e.preventDefault(); });
      li.addEventListener("click", function () { root.location.href = item.u; });
      list.appendChild(li);
    });
    list.hidden = false; input.setAttribute("aria-expanded", "true"); input.removeAttribute("aria-activedescendant");
  }
  input.addEventListener("input", function () { if (index) suggest(); else { var p = load(); if (p) p.then(suggest); } });
  input.addEventListener("blur", close);
  function move(step) {
    active = (active + step + shown.length + 1) % (shown.length + 1);
    if (active === shown.length) active = -1;
    Array.prototype.forEach.call(list.children, function (li, i) { li.setAttribute("aria-selected", String(i === active)); });
    if (active >= 0) input.setAttribute("aria-activedescendant", "cw-suggest-" + active); else input.removeAttribute("aria-activedescendant");
  }

  /* results */
  function clearAnswer() { answer.hidden = true; answer.textContent = ""; }
  function say(title, note, items, more) {
    answer.textContent = "";
    var h = document.createElement("h3"); h.textContent = title; answer.appendChild(h);
    if (note) { var p = document.createElement("p"); p.textContent = note; answer.appendChild(p); }
    if (items && items.length) {
      var ul = document.createElement("ul");
      items.forEach(function (item) { var li = document.createElement("li"); li.appendChild(link(item)); ul.appendChild(li); });
      answer.appendChild(ul);
    }
    (more || []).forEach(function (m) {
      var el = document.createElement(m.run ? "button" : "a");
      if (m.run) { el.type = "button"; el.addEventListener("click", m.run); } else el.href = m.url;
      el.className = "btn btn-ghost"; el.textContent = m.label; answer.appendChild(el);
    });
    answer.hidden = false;
  }
  function reveal() {
    var section = document.getElementById("mobileResearchSearch");
    if (section) section.scrollIntoView({behavior: "instant", block: "start"});
  }
  // A comparison tile fills the shortlist above it, so take the reader there.
  document.addEventListener("click", function (event) {
    var tile = event.target.closest && event.target.closest('.cw-versus[href*="#mobileResearchSearch"]');
    if (!tile || event.ctrlKey || event.metaKey || event.shiftKey || event.button) return;
    toComparison();
  });
  function toComparison() {
    var tries = 0;
    (function show() {
      var box = document.getElementById("mobileResearchCompare");
      if (box && !box.hidden && box.getClientRects().length && box.textContent.trim()) {
        box.scrollIntoView({behavior: "instant", block: "start"});
        box.tabIndex = -1; box.focus({preventScroll: true});
      } else if (++tries < 30) setTimeout(show, 100); else reveal();
    }());
  }
  if (/^#mobileResearchSearch\?q=.*(\+|%20)vs(\+|%20)/i.test(root.location.hash)) toComparison();
  function resetPhones() { var r = root.CouponWorldMobileResearch; if (r) r.clear(); }
  function phones(query) {  // hand over to the existing phone search
    input.value = query; replaying = true;
    // Not button.click(): browsers ignore that while a scripted click is still running.
    try { button.dispatchEvent(new MouseEvent("click", {bubbles: true, cancelable: true})); } finally { replaying = false; }
  }
  function matches() { return document.querySelectorAll("#mobileResearchResults [data-mobile-model-card]").length; }

  function other(kind, query) {
    var size = kind === "tv" && (fold(query).match(/\b(\d{2,3}) ?inch\b/) || fold(query).match(/\b(32|40|42|43|48|50|55|65|75|85|98|100)\b/) || [])[1];
    var rows = find(index, query, kind, 8), exact = rows.length > 0;
    if (!rows.length && size) rows = find(index, size + " inch", "tv", 8);
    var missing = size && !rows.length;
    if (missing) rows = nearestTvs(index, Number(size), 4);
    if (!rows.length) rows = index.filter(function (x) { return x.k === kind; }).slice(0, 6);
    var label = {tv: "TVs", earbuds: "earbuds", accessory: "chargers and power banks"}[kind];
    var more = [];
    if (kind === "tv") {
      if (size && [32, 42, 43, 55, 65, 75].indexOf(Number(size)) >= 0) more.push({label: "All " + size + "-inch TVs", url: "/tvs/" + size + "-inch/"});
      more.push({label: "Full TV list", url: "/tvs/"});
    } else more.push({label: kind === "earbuds" ? "Compare 20 earbuds" : "All chargers and power banks", url: kind === "earbuds" ? "/accessories/earbuds-20/" : "/accessories/"});
    var specific = keywords(query).length > 0;
    resetPhones();
    say(missing ? "We do not list a " + size + "-inch TV yet. Closest sizes" : exact || !specific ? "Our " + label : "No exact match. These are our " + label,
      "Open one to see its specifications and sources. Check today’s price at the store.", rows, more);
    reveal();
  }

  function run(raw) {
    var id = ++turn, research = root.CouponWorldMobileResearch;
    close();
    var q = versus(raw).trim();
    if (!q) { clearAnswer(); input.focus(); return; }
    clearAnswer();
    var parser = root.CouponWorldQueryParser, compare = /\b(?:vs\.?|versus|compare)\b/i.test(q);
    var kind = category(q);
    if (kind !== "phone" && !compare) {
      var show = function () { if (id !== turn) return; if (index) other(kind, q); else phones(q); };
      if (index) show(); else (load() || Promise.resolve()).then(show);
      return;
    }
    var ranged = range(q), next = ranged || q;
    if (!ranged && parser && research) {
      var parsed = parser.modulate(q);
      if (parsed.budget != null || /[ऀ-ॿ]/.test(q)) next = research.assistantQuery(parsed);
    }
    var fixed = index && !compare ? correct(next, vocab) : null;
    if (fixed) next = fixed;
    var named = index && !compare ? find(index, next, "phone", 4) : [];
    var known = research && (research.isResearchQuery(next) || named.length);
    if (!known) {
      var finish = function () {
        if (id !== turn) return;
        var guides = index ? guidesFor(index, next) : [];
        var late = index ? find(index, correct(next, vocab) || next, "phone", 4) : [];
        resetPhones();
        if (late.length) say("Phones matching “" + q + "”", "", late);
        else if (guides.length) say("Guides for “" + q + "”", "", guides);
        else say("No match for “" + q + "”", "Try a phone name like Galaxy A56, a budget like “under 20000”, or “55 inch TV”.", [],
          [{label: "Browse all phones", url: "/phones/all/"}, {label: "Help me choose", url: "/guides/smartphone-buying-guide/#chooser"}]);
        reveal();
      };
      if (index) finish(); else (load() || Promise.resolve()).then(finish);
      return;
    }
    // Names the phone catalogue knows by page but not by brand word ("s26 ultra").
    if (named.length && !research.isResearchQuery(next)) next = named.length === 1 ? named[0].n : next + " phone";
    phones(next);
    var pair = compare && index ? find(index, q, "guide", 1) : [];
    if (pair.length) { say("We have compared these two", "", pair); return; }
    var notes = [];
    if (fixed) notes.push("Showing results for “" + fixed + "”.");
    var budget = /\b(?:under|between|below|within)\b/i.test(next);
    if (!matches()) {
      var intent = guidesFor(index || [], q);
      if (named.length) say("Phone pages that match", notes.join(" "), named);
      else if (intent.length) say("These guides may help", notes.join(" "), intent);
      else if (!budget && !compare) say("No match for “" + q + "”", "Try a phone name, a budget like “under 20000”, or use the filters below.", [], [{label: "Browse all phones", url: "/phones/all/"}]);
    } else if (fixed || (named.length && !budget)) {
      var direct = budget ? [] : named.filter(function (x) { return x.u.indexOf("#") < 0; }).slice(0, 3);
      if (fixed || direct.length) say(direct.length ? "Open the full page" : "Spelling corrected", notes.join(" "), direct);
    }
    var cap = next.match(/\bunder (\d{4,6})\b/);
    if (cap && Number(cap[1]) > 5000 && !document.querySelector("#mobileResearchResults .research-top3-result, #mobileResearchResults .research-budget-primary-grid [data-mobile-model-card]") &&
        !/full budget/.test(next)) {
      say("No dated price in the ₹5,000 band just below this budget", "", [], [{
        label: "Show every phone below ₹" + Number(cap[1]).toLocaleString("en-IN"),
        run: function () { clearAnswer(); phones(next + " full budget"); }
      }]);
    }
  }

  document.addEventListener("click", function (e) {
    if (replaying || !e.target.closest) return;
    if (e.target.closest("#heroSearchButton")) { e.preventDefault(); e.stopPropagation(); run(input.value); }
    else if (e.target.closest("[data-mobile-query],#mobileResearchSearchButton,#researchClearSearch")) { turn++; clearAnswer(); close(); }
  }, true);
  input.addEventListener("keydown", function (e) {
    if (e.isComposing) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { if (shown.length) { e.preventDefault(); move(e.key === "ArrowDown" ? 1 : -1); } }
    else if (e.key === "Escape") { if (shown.length) { e.preventDefault(); close(); } }
    else if (e.key === "Enter") {
      e.preventDefault(); e.stopImmediatePropagation();
      if (active >= 0 && shown[active]) root.location.href = shown[active].u; else run(input.value);
    }
  }, true);
}(typeof window !== "undefined" ? window : globalThis));

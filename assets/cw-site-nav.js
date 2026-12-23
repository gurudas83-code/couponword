/* Site-wide search panel. Without JavaScript the button is an ordinary link to the homepage search. */
(function () {
  "use strict";
  var opener = document.querySelector("[data-cwg-search]"); if (!opener) return;
  var hi = opener.getAttribute("data-cwg-search") === "hi", panel, input, list, note, index = null;
  // Keep the current section visible in the sideways menu.
  var here = document.querySelector(".cwg-nav [aria-current]"); if (here) here.parentNode.scrollLeft = Math.max(0, here.offsetLeft - 60);
  var tab = document.querySelector(".cwg-tabs [aria-current]"); if (tab) tab.parentNode.scrollLeft = Math.max(0, tab.offsetLeft - 30);
  var WORDS = {"सैमसंग":"samsung","गैलेक्सी":"galaxy","रेडमी":"redmi","आईफोन":"iphone","वनप्लस":"oneplus","रियलमी":"realme","पोको":"poco","विवो":"vivo","वीवो":"vivo","ओप्पो":"oppo","मोटोरोला":"motorola","मोटो":"moto","आईकू":"iqoo","नथिंग":"nothing","पिक्सल":"pixel","लावा":"lava","नोट":"note","प्रो":"pro","टीवी":"tv","ईयरबड्स":"earbuds","इंच":"inch"};
  function words(v) {
    return String(v).toLowerCase().normalize("NFC").replace(/[०-९]/g, function (c) { return c.charCodeAt(0) - 0x966; })
      .replace(/[^a-z0-9ऀ-ॿ+]+/g, " ").trim().split(" ").filter(Boolean).map(function (w) { return WORDS[w] || w; });
  }
  function draw() {
    var q = words(input.value); list.textContent = "";
    if (!q.length) { note.textContent = hi ? "मॉडल, टीवी साइज़ या गाइड का नाम लिखें।" : "Type a model, a TV size or a guide name."; return; }
    if (!index) return;
    var joined = q.join("");
    var rows = index.map(function (r) {
      var hay = words(r.n + " " + (r.t || "") + " " + r.k), text = " " + hay.join(" "), hit = q.filter(function (w) { return text.indexOf(" " + w) >= 0; }).length;
      if (hit < q.length && hay.join("").indexOf(joined) < 0) return null;
      return [(r.k === "guide" ? 5 : 0) + r.n.length / 100, r];
    }).filter(Boolean).sort(function (a, b) { return a[0] - b[0]; }).slice(0, 8);
    rows.forEach(function (row) {
      var r = row[1], li = document.createElement("li"), a = document.createElement("a"), s = document.createElement("small");
      a.href = hi && r.h ? r.h : r.u; a.textContent = r.n;
      s.textContent = {phone: hi ? "फ़ोन" : "Phone", tv: hi ? "टीवी" : "TV", earbuds: hi ? "ईयरबड्स" : "Earbuds", guide: hi ? "गाइड" : "Guide", accessory: hi ? "एक्सेसरी" : "Accessory"}[r.k] || "";
      a.appendChild(s); li.appendChild(a); list.appendChild(li);
    });
    note.textContent = rows.length ? (hi ? "Enter दबाकर बजट या ज़रूरत के हिसाब से भी खोजें।" : "Press Enter to search by budget or need as well.") : (hi ? "सीधा नाम नहीं मिला। Enter दबाएँ, पूरी खोज खुलेगी।" : "No page with that name. Press Enter for the full search.");
  }
  function close() { panel.hidden = true; document.documentElement.style.overflow = ""; opener.focus(); }
  function open(event) {
    event.preventDefault();
    if (!panel) {
      panel = document.createElement("div"); panel.className = "cwg-find"; panel.setAttribute("role", "dialog"); panel.setAttribute("aria-modal", "true"); panel.setAttribute("aria-label", hi ? "साइट में खोजें" : "Search the site");
      var form = document.createElement("form"), row = document.createElement("div"), x = document.createElement("button");
      row.className = "cwg-row"; input = document.createElement("input"); input.type = "search"; input.setAttribute("aria-label", hi ? "क्या खोजना है" : "Search"); input.placeholder = hi ? "जैसे Galaxy A56 या 55 इंच टीवी" : "e.g. Galaxy A56 or 55 inch TV"; input.autocomplete = "off";
      x.type = "button"; x.textContent = hi ? "बंद करें" : "Close"; x.onclick = close;
      list = document.createElement("ul"); note = document.createElement("p"); note.setAttribute("aria-live", "polite");
      row.appendChild(input); row.appendChild(x); form.appendChild(row); form.appendChild(list); form.appendChild(note); panel.appendChild(form); document.body.appendChild(panel);
      input.addEventListener("input", draw);
      form.addEventListener("submit", function (e) { e.preventDefault(); var q = input.value.trim(); if (!q) return; location.href = "/#mobileResearchSearch?q=" + encodeURIComponent(q); if (location.pathname === "/") location.reload(); });
      panel.addEventListener("click", function (e) { if (e.target === panel) close(); });
      panel.addEventListener("keydown", function (e) {
        if (e.key === "Escape") close();
        if (e.key === "Tab") { var f = panel.querySelectorAll("input,button,a"), first = f[0], last = f[f.length - 1]; if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); } else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); } }
      });
      fetch("/data/home_search_index.json").then(function (r) { return r.json(); }).then(function (d) { index = d; draw(); }).catch(function () { note.textContent = hi ? "Enter दबाएँ, पूरी खोज खुलेगी।" : "Press Enter for the full search."; });
    }
    panel.hidden = false; document.documentElement.style.overflow = "hidden"; input.focus(); draw();
  }
  opener.addEventListener("click", open);
})();

/* "Send on WhatsApp" under the page title. The visitor picks who gets it; nothing is sent by the page itself. */
(function () {
  "use strict";
  var h1 = document.querySelector("main h1") || document.querySelector("h1"), path = location.pathname;
  if (!h1 || path === "/" || path === "/hi/" || /about-coupon-world/.test(path) || document.querySelector(".cwg-share")) return;
  var hi = document.documentElement.lang.slice(0, 2) === "hi", canonical = document.querySelector('link[rel="canonical"]');
  var url = (canonical ? canonical.href : location.origin + path) + "?utm_source=whatsapp&utm_medium=share";
  var title = h1.textContent.replace(/\s+/g, " ").trim(), a = document.createElement("a");
  a.className = "cwg-share"; a.target = "_blank"; a.rel = "noopener nofollow";
  a.href = "https://wa.me/?text=" + encodeURIComponent(title + "\n" + url);
  a.textContent = hi ? "WhatsApp पर भेजें" : "Send on WhatsApp";
  h1.insertAdjacentElement("afterend", a);
})();

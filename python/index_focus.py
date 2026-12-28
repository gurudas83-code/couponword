"""Last content pass aimed at Search Console's "not indexed" reasons.

GSC export 2026-12-22: 64 crawled but not indexed, 296 discovered but never
crawled, 7 not found, 4 noindex. What this step changes, and why:

* Topic guides all carried one identical list of phone prices, so more than
  half of each page was the same text. Each now has a table that answers its
  own question, counted from the phones and dated prices on this site.
* Retired addresses that have a real successor forward to it. Goods we no
  longer cover stay a 404 on purpose; that is the correct answer for them.
* Old single-listing phone pages (/products/...) forward to the phone's page.
* Finished pages of new phones, each the only page for its model, were still
  held at noindex. Those with a full sourced sheet are released.
* Every sitemap entry gets a last-changed date that the page itself supports.

It adds no claims: every figure is counted from published facts at build time.
"""
from __future__ import annotations

import html
import json
import re
from datetime import date
from pathlib import Path

from python.phone_fact_pages import CSS, day, num, rupees
from python.phone_list_facts import _key

SITE = "https://coupon-world.in"
# The day the wording of guides and generated phone pages last changed.
# Move it forward only when their text really changes.
REVISED = "2026-12-22"
esc = lambda v: html.escape(str(v), quote=True)

# Address that no longer has a page -> the page that answers the same need.
SUCCESSORS = {
    "/seo/best-mobile-under-15000.html": "/phones/under-15000/",
    "/seo/best-earbuds-under-2000.html": "/guides/earbuds-buying-guide/",
    "/products/boat-airdopes-311-pro-tws-earbuds-32/": "/products/boat-airdopes-311-pro-tws-earbuds-b0cz3zpd8b/",
    "/products/keyboard-case-for-samsung-galaxy-tab-a11-tab-a9-plus-11-folio-cover-sm-2/": "/products/keyboard-case-for-samsung-galaxy-tab-a11-tab-a9-plus-11-folio-cover-sm-b0dm69148r/",
    "/products/echo-dot-5th-gen-26/": "/products/echo-dot-5th-gen-b09b8xjdw5/",
}
BANDS = ((0, 15000), (15000, 20000), (20000, 30000), (30000, 50000), (50000, 10 ** 9))


def _file(root: Path, route: str) -> Path:
    path = root / route.lstrip("/")
    return path / "index.html" if route.endswith("/") else path


def _forwarded(markup: str) -> bool:
    return bool(re.search(r"http-equiv=[\"']?refresh", markup, re.I))


# --- tables that belong to one topic ---------------------------------------

def _table(head: list[str], rows: list[list[str]], label: str) -> str:
    top = "".join(f'<th scope="col">{h}</th>' for h in head)
    body = "".join(f'<tr><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in rows)
    return (f'<div class="pf-scroll" tabindex="0" role="region" aria-label="{esc(label)}"><table class="pf-table">'
            f"<thead><tr>{top}</tr></thead><tbody>{body}</tbody></table></div>")


def _band(low: int, high: int, hi: bool) -> str:
    if not low:
        return f"{rupees(high)} से कम" if hi else f"Under {rupees(high)}"
    if high > 10 ** 7:
        return f"{rupees(low)} से ऊपर" if hi else f"Above {rupees(low)}"
    return f"{rupees(low)}–{rupees(high)}"


def _link(p: dict, root: Path, hi: bool) -> str:
    url = p["u"]
    if hi and _file(root, "/hi" + url.split("#")[0]).is_file() and "#" not in url:
        url = "/hi" + url
    return f'<a href="{esc(url)}">{esc(p["n"])}</a>'


def _by_band(phones: list[dict], columns, hi: bool, label: str) -> str:
    """One row per price band; each cell counts phones whose figure is recorded."""
    rows = []
    for low, high in BANDS:
        group = [p["s"] for p in phones if p.get("p") and low <= p["p"][0] < high]
        cells = []
        for _, _, field, test in columns:
            known = [s[field] for s in group if s.get(field) not in (None, "")]
            hits = sum(bool(test(v)) for v in known)
            cells.append((f"{len(known)} में से {hits}" if hi else f"{hits} of {len(known)}") if known else "–")
        rows.append([_band(low, high, hi), *cells])
    return _table(["दाम" if hi else "Price seen", *[c[1] if hi else c[0] for c in columns]], rows, label)


def _top(phones, key, count, root, hi, show) -> list[list[str]]:
    ranked = sorted((p for p in phones if p.get("p") and "#" not in p["u"] and isinstance(p["s"].get(key), (int, float))),
                    key=lambda p: (-p["s"][key], p["p"][0]))
    return [[_link(p, root, hi), show(p["s"][key]), f'{rupees(p["p"][0])}<br><small>{day(p["p"][2], hi)}</small>'] for p in ranked[:count]]


def _offers(root: Path, phones: list[dict]) -> list[dict]:
    """Flat list of dated in-stock prices with an exact memory variant."""
    data = json.loads((root / "data/retailer_price_observations.json").read_text("utf-8"))["models"]
    by_name = {_key(p["n"]): p for p in phones}
    flat = []
    for key, variants in data.items():
        phone = by_name.get(_key(key.replace("|", " ")))
        if not phone:
            continue
        for v in variants:
            for o in v.get("offers", []):
                price, seen = o.get("price"), str(o.get("observed_at") or "")[:10]
                if isinstance(price, (int, float)) and price > 0 and re.fullmatch(r"\d{4}-\d\d-\d\d", seen) and o.get("availability") == "in_stock":
                    flat.append({"phone": phone, "ram": v.get("ram_gb"), "rom": v.get("storage_gb"), "color": v.get("color") or "",
                                 "store": str(o.get("retailer") or "").title(), "price": int(price), "seen": seen})
    return flat


def _pairs(offers, same: str, step: str) -> list[tuple[dict, dict]]:
    """The smallest and next size of one phone, same store and same day, so the gap is the memory."""
    found = {}
    for a in offers:
        for b in offers:
            if (a["phone"] is b["phone"] and a["store"] == b["store"] and a["seen"] == b["seen"] and a[same] and a[same] == b[same]
                    and a[step] and b[step] and a[step] < b[step] and a["price"] < b["price"]):
                old = found.get(a["phone"]["n"])
                rank = (a[step], b[step], a["price"], b["price"])
                if not old or rank < old[0]:
                    found[a["phone"]["n"]] = (rank, a, b)
    return [(a, b) for _, a, b in sorted(found.values(), key=lambda x: x[0][2])]


def _spread(rows: list[tuple[dict, dict]], count: int) -> list[tuple[dict, dict]]:
    """Cheap to dear, evenly, instead of only the cheapest phones."""
    if len(rows) <= count:
        return rows
    return [rows[round(i * (len(rows) - 1) / (count - 1))] for i in range(count)]


def _median(values: list[int]) -> int:
    values = sorted(values)
    middle = len(values) // 2
    return values[middle] if len(values) % 2 else round((values[middle - 1] + values[middle]) / 2)


def _memory(offers, root, hi, step) -> tuple[str, str]:
    same = "ram" if step == "rom" else "rom"
    pairs = _pairs(offers, same, step)
    if len(pairs) < 3:
        return "", ""
    size = lambda o: f'{num(o["ram"])}/{num(o["rom"])} GB'
    rows = [[_link(a["phone"], root, hi), f'{size(a)}: {rupees(a["price"])}', f'{size(b)}: {rupees(b["price"])}', rupees(b["price"] - a["price"]), f'{esc(a["store"])}, {day(a["seen"], hi)}']
            for a, b in _spread(pairs, 10)]
    gap = rupees(_median([b["price"] - a["price"] for a, b in pairs]))
    head = (["फ़ोन", "छोटा वेरिएंट", "बड़ा वेरिएंट", "फ़र्क", "कहाँ, कब देखा"] if hi else ["Phone", "Smaller version", "Larger version", "Gap", "Store and day"])
    if step == "rom":
        title = "ज़्यादा स्टोरेज के लिए कितना देना पड़ता है" if hi else "What the larger storage costs"
        text = (f"{len(pairs)} फ़ोनों में RAM वही थी, सिर्फ़ स्टोरेज अलग था, और दोनों दाम एक ही दुकान पर एक ही दिन देखे गए। बीच का फ़र्क {gap} निकला।" if hi else
                f"For {len(pairs)} phones we saw two storage sizes with the same RAM, in the same store, on the same day. The middle gap was {gap}.")
    else:
        title = "असली RAM बढ़ाने का दाम" if hi else "What more physical RAM costs"
        text = (f"{len(pairs)} फ़ोनों में स्टोरेज वही था, सिर्फ़ असली RAM अलग थी, और दोनों दाम एक ही दुकान पर एक ही दिन देखे गए। बीच का फ़र्क {gap} निकला। वर्चुअल RAM फ़ोन के स्टोरेज से ही बनती है, इसलिए वह बड़े वेरिएंट की जगह नहीं ले सकती।" if hi else
                f"For {len(pairs)} phones we saw two RAM sizes with the same storage, in the same store, on the same day. The middle gap was {gap}. Virtual RAM is carved out of the storage you already have, so it does not replace the larger version.")
    return title, f"<p>{text}</p>" + _table(head, rows, title)


def _stores(offers, root, hi) -> tuple[str, str]:
    """One phone and memory size in two stores, seen at most two days apart; the lowest price of each store."""
    groups: dict = {}
    for o in offers:
        if o["ram"] and o["rom"]:
            groups.setdefault((o["phone"]["n"], o["ram"], o["rom"]), []).append(o)
    best = {}
    for key, seen in groups.items():
        for a in seen:
            for b in seen:
                if a["store"] == b["store"] or a["price"] > b["price"] or abs((date.fromisoformat(a["seen"]) - date.fromisoformat(b["seen"])).days) > 2:
                    continue
                cheapest = all(min(o["price"] for o in seen if o["store"] == x["store"] and o["seen"] == x["seen"]) == x["price"] for x in (a, b))
                rank = (min(a["seen"], b["seen"]), b["price"] - a["price"])
                if cheapest and (key[0] not in best or rank > best[key[0]][0]):
                    best[key[0]] = (rank, a, b)
    best = {k: v[1:] for k, v in best.items()}
    pairs = sorted(best.values(), key=lambda x: x[0]["price"] - x[1]["price"])
    if len(pairs) < 3:
        return "", ""
    apart = sum(b["price"] != a["price"] for a, b in pairs)
    title = "एक ही फ़ोन, दो दुकानें: दाम कितना बदला" if hi else "Same phone, two stores: how far prices were apart"
    differed = ("सभी में" if apart == len(pairs) else f"इनमें से {apart} में") if hi else ("every one of them" if apart == len(pairs) else f"{apart} of them")
    text = (f"{len(pairs)} फ़ोनों में RAM और स्टोरेज एक था और दोनों दुकानें दो दिन के अंदर देखी गईं। हर दुकान का सबसे कम दाम लिया है, रंग अलग हो सकता है। {differed} दाम अलग निकला। सबसे बड़े फ़र्क नीचे हैं।" if hi else
            f"For {len(pairs)} phones we saw the same RAM and storage in two stores within two days. Each figure is that store’s lowest price, and the colour may differ. The price differed for {differed}. The widest gaps are below.")
    head = ["फ़ोन और वेरिएंट", "कम दाम", "ज़्यादा दाम", "फ़र्क"] if hi else ["Phone and version", "Lower", "Higher", "Gap"]
    rows = [[f'{_link(a["phone"], root, hi)}<br><small>{num(a["ram"])}/{num(a["rom"])} GB</small>', *(f'{rupees(o["price"])} {esc(o["store"])}<br><small>{day(o["seen"], hi)}</small>' for o in (a, b)),
             rupees(b["price"] - a["price"])] for a, b in pairs[:10] if a["price"] != b["price"]]
    return title, f"<p>{text}</p>" + _table(head, rows, title)


def _variants(offers, root, hi) -> tuple[str, str]:
    phones: dict = {}
    for o in offers:
        if o["ram"] and o["rom"]:
            old = phones.setdefault(o["phone"]["n"], {}).get((o["ram"], o["rom"]))
            if not old or (o["seen"], -o["price"]) > (old["seen"], -old["price"]):
                phones[o["phone"]["n"]][o["ram"], o["rom"]] = o
    many = sorted((v for v in phones.values() if len(v) > 1), key=lambda v: (-len(v), min(o["price"] for o in v.values())))
    if len(many) < 3:
        return "", ""
    title = "एक नाम, कई वेरिएंट, अलग दाम" if hi else "One name, several versions, different prices"
    text = (f"हमने {len(phones)} फ़ोनों के दाम RAM और स्टोरेज के साथ दर्ज किए हैं; {len(many)} में एक से ज़्यादा वेरिएंट मिले। सिर्फ़ नाम से दाम मिलाएँगे तो गलत तुलना होगी।" if hi else
            f"We recorded prices with RAM and storage for {len(phones)} phones, and {len(many)} of them came in more than one version. Compare on the name alone and you may be comparing different versions.")
    rows = [[_link(next(iter(v.values()))["phone"], root, hi), "<br>".join(f'{num(r)}/{num(s)} GB: {rupees(o["price"])} <small>({day(o["seen"], hi)})</small>' for (r, s), o in sorted(v.items()))] for v in many[:10]]
    return title, f"<p>{text}</p>" + _table(["फ़ोन", "RAM/स्टोरेज और देखा गया दाम"] if hi else ["Phone", "RAM/storage and price seen"], rows, title)


def topic(slug: str, phones: list[dict], offers: list[dict], root: Path, hi: bool) -> tuple[str, str]:
    """Heading and body for one guide, or blanks when there is not enough data."""
    count = len(phones)
    priced = sum(bool(p.get("p")) for p in phones)
    basis = (f"<p>गिनती उन {priced} फ़ोनों की है जिनका दाम हमने दर्ज किया है। “10 में से 4” का मतलब: 10 फ़ोनों की यह जानकारी मिली, उनमें से 4 में यह है। यह बाज़ार के सारे फ़ोनों का सर्वे नहीं है।</p>" if hi else
             f"<p>Counted across the {priced} phones on this site with a recorded price. “4 of 10” means the figure is known for 10 phones and 4 of them have it. It is not a survey of every phone on sale.</p>")
    at_least = lambda n: lambda v: float(v) >= n
    if slug == "128gb-vs-256gb-phone-storage":
        return _memory(offers, root, hi, "rom")
    if slug == "physical-ram-vs-virtual-ram":
        return _memory(offers, root, hi, "ram")
    if slug == "phone-price-stock-verification":
        return _stores(offers, root, hi)
    if slug == "compare-phones-exact-variants":
        return _variants(offers, root, hi)
    if slug == "phone-display-buying-guide":
        title = "किस दाम में कैसी स्क्रीन मिलती है" if hi else "Which screens you get at which price"
        return title, basis + _by_band(phones, (("120 Hz or more", "120 Hz या ज़्यादा", "hz", at_least(120)), ("AMOLED or OLED", "AMOLED या OLED", "panel", lambda v: "OLED" in str(v).upper()),
                                                ("6.7 inch or larger", "6.7 इंच या बड़ी", "inch", at_least(6.7))), hi, title)
    if slug == "phone-build-reliability-guide":
        title = "किस दाम में कौन सी IP रेटिंग मिलती है" if hi else "Which water ratings appear at which price"
        note = ("<p>जिन फ़ोनों की रेटिंग कंपनी के पेज पर नहीं मिली, वे गिनती में नहीं हैं। IP रेटिंग लैब की जाँच है, वारंटी नहीं।</p>" if hi else
                "<p>Phones whose maker page states no rating are left out of the count. A rating is a lab result, not a warranty.</p>")
        return title, basis + _by_band(phones, (("IP64 or higher", "IP64 या ऊपर", "ip", lambda v: bool(re.search(r"IP6[4-9]", str(v)))), ("IP67, IP68 or IP69", "IP67, IP68 या IP69", "ip", lambda v: bool(re.search(r"IP6[7-9]", str(v))))), hi, title) + note
    if slug == "camera-megapixels-vs-quality":
        title = "MP एक जैसे, बाकी कैमरा अलग" if hi else "Similar megapixels, different cameras"
        fifty = [p for p in phones if p["s"].get("main") == 50]
        steady = sum(p["s"].get("ois") == "YES" for p in fifty)
        text = (f"<p>हमारी लिस्ट के {len(fifty)} फ़ोनों में मुख्य कैमरा 50 MP का है, पर उनमें से {steady} में ही OIS दर्ज है। दाम ₹10,000 के आसपास का हो या ₹50,000 का, MP की गिनती वही रह सकती है।</p>" if hi else
                f"<p>{len(fifty)} phones on this site have a 50 MP main camera, and optical stabilisation is recorded for only {steady} of them. The megapixel count can stay the same whether the phone costs about ₹10,000 or ₹50,000.</p>")
        return title, text + basis + _by_band(phones, (("50 MP or more", "50 MP या ज़्यादा", "main", at_least(50)), ("Ultrawide of 12 MP or more", "12 MP या ज़्यादा का अल्ट्रावाइड", "uw", at_least(12)),
                                                       ("Selfie camera of 32 MP or more", "32 MP या ज़्यादा का सेल्फी कैमरा", "front", at_least(32))), hi, title)
    if slug == "phone-charging-watts-vs-time":
        title = "किस दाम में कितने वॉट की चार्जिंग मिलती है" if hi else "Charging power by price"
        rows = _top(phones, "w", 6, root, hi, lambda v: f"{num(v)} W")
        fastest = _table(["फ़ोन", "वायर्ड चार्जिंग", "देखा गया दाम"] if hi else ["Phone", "Wired charging", "Price seen"], rows, "सबसे ज़्यादा वॉट" if hi else "Highest wattage")
        return title, basis + _by_band(phones, (("33 W or more", "33 W या ज़्यादा", "w", at_least(33)), ("45 W or more", "45 W या ज़्यादा", "w", at_least(45)), ("80 W or more", "80 W या ज़्यादा", "w", at_least(80))), hi, title) + (
            "<h3>सबसे ज़्यादा वॉट वाले फ़ोन</h3>" if hi else "<h3>Phones with the highest wattage</h3>") + fastest
    if slug == "phone-software-support-guide":
        title = "सबसे लंबे सिक्योरिटी अपडेट किस फ़ोन में" if hi else "Phones with the longest security-update promise"
        known = sum(isinstance(p["s"].get("sec"), (int, float)) for p in phones)
        text = (f"<p>{count} में से {known} फ़ोनों के लिए कंपनी ने साल साफ़ बताए हैं। बाकी के लिए खरीदने से पहले पूछें। साल फ़ोन के लॉन्च से गिने जाते हैं। दाम बराबर वादे वाले फ़ोनों में कम से ज़्यादा है।</p>" if hi else
                f"<p>The maker states a number of years for {known} of the {count} phones we list. For the rest, ask before you buy. Years run from the phone’s launch. Phones with the same promise are listed from the lowest price up.</p>")
        return title, text + _table(["फ़ोन", "सिक्योरिटी अपडेट", "देखा गया दाम"] if hi else ["Phone", "Security updates", "Price seen"], _top(phones, "sec", 12, root, hi, lambda v: f"{num(v)} साल" if hi else f"{num(v)} years"), title)
    if slug == "5g-phone-india-checklist":
        title = "किस दाम से 5G आम हो जाता है" if hi else "At what price 5G becomes common"
        five = lambda v: "5G" in str(v) and not re.search(r"not 5G|no 5G|5G not", str(v), re.I)
        return title, basis + _by_band(phones, (("5G", "5G", "net", five),), hi, title)
    if slug == "phone-research-evidence-method":
        title = "हमारे पास कितने फ़ोनों की कौन सी जानकारी है" if hi else "How much of each figure we have found"
        fields = (("chip", "Processor", "प्रोसेसर"), ("mah", "Battery capacity", "बैटरी"), ("w", "Wired charging", "वायर्ड चार्जिंग"), ("hz", "Refresh rate", "रिफ्रेश रेट"), ("panel", "Screen type", "स्क्रीन का प्रकार"),
                  ("ip", "Water rating", "IP रेटिंग"), ("sec", "Security-update years", "सिक्योरिटी अपडेट के साल"))
        rows = [[hin if hi else en, str(sum(p["s"].get(k) not in (None, "") for p in phones)), str(sum(p["s"].get(k) in (None, "") for p in phones))] for k, en, hin in fields]
        text = (f"<p>{count} फ़ोनों में से कितनों की जानकारी स्रोत के साथ मिली और कितनों की अभी खाली है। खाली का मतलब “फ़ोन में नहीं है” नहीं; मतलब यह कि कंपनी के पेज पर अभी नहीं मिली।</p>" if hi else
                f"<p>Of {count} phones, how many have each figure with a source and how many are still blank. Blank does not mean the phone lacks it; it means we have not found it on the maker’s page. "
                '<a href="/phones/open-data/">Download the full data</a>.</p>')
        return title, text + _table(["जानकारी", "मिली", "खाली"] if hi else ["Figure", "Found", "Blank"], rows, title)
    return "", ""


TOPICS = ("128gb-vs-256gb-phone-storage", "physical-ram-vs-virtual-ram", "phone-price-stock-verification", "compare-phones-exact-variants", "phone-display-buying-guide",
          "phone-build-reliability-guide", "camera-megapixels-vs-quality", "phone-charging-watts-vs-time", "phone-software-support-guide", "5g-phone-india-checklist", "phone-research-evidence-method")
LANES = re.compile(r'<section class="budget-lanes" aria-labelledby="budget-lanes-title">(?:(?!<section\b).)*?</section>', re.S)


def topic_tables(root: Path, phones: list[dict]) -> int:
    offers, done = _offers(root, phones), 0
    for slug in TOPICS:
        for prefix in ("", "/hi"):
            path = root / f"{prefix}/seo/{slug}.html".lstrip("/")
            markup = path.read_text("utf-8")
            title, body = topic(slug, phones, offers, root, bool(prefix))
            old = LANES.search(markup)
            if not title or not old:
                raise RuntimeError(f"Topic table could not be placed on {prefix}/seo/{slug}.html")
            block = f'<section class="cw-topic" id="site-data"><h2>{esc(title)}</h2>{body}</section>'
            markup = markup[:old.start()] + block + markup[old.end():]
            if CSS not in markup:
                markup = markup.replace("</head>", CSS + "</head>", 1)
            path.write_text(markup, "utf-8")
            done += 1
    return done


# --- addresses --------------------------------------------------------------

def product_forwards(root: Path, phones: list[dict]) -> dict[str, str]:
    """A noindex shop-listing page of a phone that has its own page."""
    pages = {re.sub(r"\W+", " ", p["n"].casefold()).strip(): p["u"] for p in phones if "#" not in p["u"]}
    moved = {}
    for path in sorted((root / "products").glob("*/index.html")):
        markup = path.read_text("utf-8")
        if _forwarded(markup) or not re.search(r'name="robots"[^>]*noindex', markup):
            continue
        heading = re.search(r"<h1[^>]*>(.*?)</h1>", markup, re.S)
        # The model name ends where the colour or memory starts.
        name = html.unescape(re.sub(r"<[^>]+>", " ", heading.group(1))) if heading else ""
        name = re.sub(r"\((\d[a-z]?)\)", r"\1", name, flags=re.I)
        name = re.split(r"[(,|]|\s[-–]\s", name)[0]
        words = re.sub(r"\W+", " ", name.casefold()).split()
        plus = "+" in name  # "14 Pro+" is not the 14 Pro
        for size in range(len(words), 1, -1):
            target = pages.get(" ".join(words[:size]))
            if not target:
                continue
            rest = words[size:]
            other = {"pro", "plus", "max", "ultra", "lite", "fe", "neo", "power", "turbo", "edge", "5g", "4g", "mini", "air"}
            if not plus and not other & set(rest):
                moved["/products/" + path.parent.name + "/"] = target
            break
    return moved


# Hindi phone pages Google still knows (28 Dec 2026 export); the phone now has an English page only.
OLD_HINDI_PHONES = ("google-pixel-7a", "motorola-edge-50-pro", "realme-c83-5g")


def forward_old_hindi_phones(root: Path) -> int:
    """Run last: a forward written earlier would look like a Hindi phone page to the link builders."""
    from python.site_flow import _write_forward
    done = 0
    for name in OLD_HINDI_PHONES:
        old, new = f"/hi/phones/{name}/", f"/phones/{name}/"
        if _file(root, new).is_file() and not _file(root, old).is_file():
            _file(root, old).parent.mkdir(parents=True, exist_ok=True)
            _write_forward(root, old, new)
            done += 1
    return done


def move_addresses(root: Path, phones: list[dict]) -> int:
    from python.site_flow import _write_forward
    listings = product_forwards(root, phones)
    moved = {**listings, **{old: listings.get(new, new) for old, new in SUCCESSORS.items()}}
    for old, new in moved.items():
        target = _file(root, new)
        if not target.is_file() or _forwarded(target.read_text("utf-8")):
            raise RuntimeError(f"Forwarding target is not a page: {old} -> {new}")
        _file(root, old).parent.mkdir(parents=True, exist_ok=True)
        _write_forward(root, old, new)
    for path in root.rglob("*.html"):
        markup = path.read_text("utf-8")
        if "/products/" not in markup or _forwarded(markup):
            continue
        # Listings link to each other as ../../products/...; the same address counts either way.
        fresh = re.sub(r'(<a\b[^>]*?\bhref=")((?:https://coupon-world\.in|(?:\.\./)+)?/?(products/[^"#?]+))(")',
                       lambda m: m.group(1) + listings.get("/" + m.group(3), m.group(2)) + m.group(4), markup)
        if fresh != markup:
            path.write_text(fresh, "utf-8")
    return len(moved)


def accessory_links(root: Path) -> int:
    """The few accessory pages were linked from one place only; link them to each other."""
    pages = []
    for path in sorted((root / "accessories").glob("*/index.html")):
        markup = path.read_text("utf-8")
        if path.parent.name != "earbuds-20" and not _forwarded(markup) and "noindex" not in (re.search(r'<meta[^>]*name="robots"[^>]*>', markup) or [""])[0]:
            pages.append((path, re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", markup, re.S).group(1)).strip()))
    for path, _ in pages:
        links = "".join(f'<li><a href="/accessories/{p.parent.name}/">{n}</a></li>' for p, n in pages if p != path)
        markup = path.read_text("utf-8")
        block = f'<section class="cw-topic"><h2>Other accessories we have checked</h2><ul>{links}<li><a href="/accessories/earbuds-20/">Compare wireless earbuds</a></li><li><a href="/accessories/earbuds-20/eb12/">OnePlus Buds Pro 3</a></li></ul></section>'
        path.write_text(markup.replace("</main>", block + "</main>", 1), "utf-8")
    return len(pages)


def hindi_home_phones(root: Path, phones: list[dict]) -> int:
    """The Hindi home page named no phone at all: show those with the newest prices."""
    path = root / "hi/index.html"
    ready = [p for p in phones if p.get("p") and "#" not in p["u"] and _file(root, "/hi" + p["u"]).is_file()
             and p["s"].get("mah") and p["s"].get("main") and p["s"].get("chip")]
    newest = max(p["p"][2] for p in ready)
    ready = sorted((p for p in ready if p["p"][2] == newest), key=lambda p: p["p"][0])
    shown = [a for a, _ in _spread([(p, p) for p in ready], 10)]
    rows = [[_link(p, root, True), rupees(p["p"][0]), f'{int(p["s"]["mah"]):,} mAh', f'{num(p["s"]["main"])} MP'] for p in shown]
    block = (f'<section class="cw-topic"><h2>हाल में दाम देखे गए फ़ोन</h2><p>ये दाम <time datetime="{newest}">{day(newest, True)}</time> को दुकानों पर देखे गए। कम से ज़्यादा दाम के क्रम में हैं, यह रैंकिंग नहीं है।</p>'
             + _table(["फ़ोन", "देखा गया दाम", "बैटरी", "मुख्य कैमरा"], rows, "हाल में दाम देखे गए फ़ोन") + "</section>")
    markup = path.read_text("utf-8")
    markup = markup.replace("</main>", block + "</main>", 1)
    if CSS not in markup:
        markup = markup.replace("</head>", CSS + "</head>", 1)
    path.write_text(markup, "utf-8")
    return len(rows)


MIN_FACTS, MIN_WORDS, MIN_SOURCED = 10, 700, 6
HELD_FOLDERS = ("/phones/new-india-mobiles/", "/phones/india-sales-coverage-2026/", "/phones/india-market-demand-q3-2026/")


# Released earlier by their own modules, not by this one.
OWN_GATE = {"/phones/new-india-mobiles/motorola-signature-27/", "/phones/india-sales-coverage-2026/vivo-y31-5g/",
            "/phones/india-sales-coverage-2026/vivo-y11-5g/", "/phones/india-sales-coverage-2026/vivo-y21-5g/"}


def released(urls) -> set[str]:
    """Model pages of the held folders that a sitemap lists because of this step."""
    routes = {u.removeprefix(SITE) for u in urls}
    return {r for r in routes if r.startswith(HELD_FOLDERS) and r not in HELD_FOLDERS} - OWN_GATE


def releasable(row: dict, markup: str) -> bool:
    """The one page of its phone, with enough recorded facts, sources and advice to stand alone."""
    main = re.search(r"<h1\b.*?(?=<footer\b|</main>|</body>)", markup, re.S)
    words = len(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)\b.*?</\1>", " ", main.group(0), flags=re.S)).split()) if main else 0
    return (row["u"].startswith(HELD_FOLDERS) and len(row["s"]) >= MIN_FACTS and words >= MIN_WORDS
            and markup.count('class="spec-source-mark"') >= MIN_SOURCED and f'rel="canonical" href="{SITE}{row["u"]}"' in markup)


def release_phone_pages(root: Path, phones: list[dict]) -> list[str]:
    from python.phone_fact_pages import _summary, _titles
    held = re.compile(r'<meta name="robots" content="noindex,\s*follow">')
    sitemap = root / "sitemap.xml"
    xml, done = sitemap.read_text("utf-8"), []
    for row in phones:
        path = _file(root, row["u"].split("#")[0])
        markup = path.read_text("utf-8") if "#" not in row["u"] else ""
        if not held.search(markup) or _forwarded(markup) or not releasable(row, markup):
            continue
        markup = held.sub('<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large">', markup, count=1)
        if row["s"].get("main"):
            title = esc(_titles(row["n"], row["s"])[0])
            markup = re.sub(r"<title>.*?</title>", lambda _: f"<title>{title}</title>", markup, count=1, flags=re.S)
            markup = re.sub(r'(<meta (?:property|name)="(?:og|twitter):title" content=")[^"]*', lambda m: m.group(1) + title, markup)
            text = esc(_summary(row))
            if len(text) <= 158:
                markup = re.sub(r'(<meta (?:property|name)="(?:og:|twitter:)?description" content=")[^"]*', lambda m: m.group(1) + text, markup)
        path.write_text(markup, "utf-8")
        done.append(row["u"])
    prefix = "ns0:" if "<ns0:url>" in xml else ""
    added = "".join(f"<{prefix}url><{prefix}loc>{SITE}{u}</{prefix}loc></{prefix}url>" for u in done if f"{SITE}{u}<" not in xml)
    sitemap.write_text(xml.replace(f"</{prefix}urlset>", added + f"</{prefix}urlset>"), "utf-8")
    return done


# --- sitemap ----------------------------------------------------------------

def last_changed(route: str, markup: str, listed: str = "") -> str:
    """Newest of: the listed date, a price or check date shown on the page, our last rewording."""
    today = date.today().isoformat()
    found = [listed[:10]] + re.findall(r'<time[^>]*datetime="(\d{4}-\d\d-\d\d)', markup) + re.findall(r'"dateModified"\s*:\s*"(\d{4}-\d\d-\d\d)', markup)
    if 'class="pf ' in markup or 'class="pf-note' in markup or 'class="cw-topic"' in markup:
        found.append(REVISED)
    return max((d for d in found if d and d <= today), default="")


def date_sitemap(root: Path) -> int:
    path = root / "sitemap.xml"
    xml, dated = path.read_text("utf-8"), 0

    def entry(match: re.Match) -> str:
        nonlocal dated
        block, p = match.group(0), match.group(1) or ""
        route = re.search(r"loc>https://coupon-world\.in([^<]*)<", block).group(1)
        old = re.search(rf"<{p}lastmod>([^<]*)</{p}lastmod>", block)
        when = last_changed(route, _file(root, route).read_text("utf-8"), old.group(1) if old else "")
        if not when:
            return block
        dated += 1
        block = block.replace(old.group(0), "") if old else block
        return block.replace(f"</{p}loc>", f"</{p}loc><{p}lastmod>{when}</{p}lastmod>", 1)

    path.write_text(re.sub(r"<(\w+:)?url>.*?</(?:\w+:)?url>", entry, xml, flags=re.S), "utf-8")
    return dated


def publish(root: Path) -> dict:
    phones = [p for p in json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"] if p.get("s")]
    from python.focus_pages import publish as publish_focus_pages
    print("Answer-first pages:", publish_focus_pages(root))
    from python.charger_box_page import fill as fill_charger_page
    print("Charger in the box:", fill_charger_page(root))
    from python.budget_picks import publish as publish_budget_picks
    print("Budget pages with named picks:", publish_budget_picks(root))
    from python.price_moves_page import fill as fill_price_page
    print("Launch against current price, phones:", fill_price_page(root))
    from python.phone_link_targets import publish as fix_phone_links
    print("Phone links:", fix_phone_links(root))
    from python.answer_card_trim import publish as trim_answer_cards
    trim_answer_cards(root)
    from python.hindi_buyer_pages import publish as publish_hindi_buyer_pages
    print("Hindi buyer pages:", len(publish_hindi_buyer_pages(root)))
    return {"topic_tables": topic_tables(root, phones), "forwards": move_addresses(root, phones), "accessories": accessory_links(root),
            "hindi_home": hindi_home_phones(root, phones), "released": len(release_phone_pages(root, phones)), "dated": date_sitemap(root)}

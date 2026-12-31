"""Give every TV page the tap-to-open boxes of the phone pages, and join all TVs in one chain.

Words come from python/tv_facts_page.py and data/tv_facts.json. A page may have hand-written
English questions in data/tv_buyer_boxes/<page>.json, where {tv:CODE} is a link with the last
dated price, {n:CODE} only the link and {p:CODE} only the price. Parts written earlier for one
TV (a delivery check, a cricket test) move into the matching box; nothing is dropped.
Everything is in the HTML, so search engines read it without opening a box.
"""
from __future__ import annotations

import json
import math
import re
from html import escape
from xml.etree import ElementTree as ET
from pathlib import Path
from urllib.parse import quote

from python.a37_buyer_page import MainTree, markup
from python.compact_phone_pages import PATHS as PHONE_PATHS, RESOURCES as PHONE_RESOURCES, text
from python.phone_fact_pages import day, rupees
from python.tv_facts_page import GROUPS, Page, SEAT, attach, fast, group, kind, num, screen

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/tv_buyer_boxes"
VERSION = "20261231"
RESOURCES = (PHONE_RESOURCES + f'<link rel="stylesheet" href="/assets/tv-boxes.css?v={VERSION}">'
             f'<script defer src="/assets/tv-boxes.js?v={VERSION}"></script>')
PATHS = PHONE_PATHS | {
    "Screen": "M3 4h18v13H3Z M8 21h8 M12 17v4", "Distance": "M3 12h18 M6 8l-4 4 4 4 M18 8l4 4-4 4",
    "Sound": "M4 9v6h4l5 4V5L8 9Z M16 9a4 4 0 0 1 0 6 M18.5 6.500a8 8 0 0 1 0 11",
    "Gaming": "M7 7h10a5 5 0 0 1 5 5v2a3 3 0 0 1-5.500 2h-9A3 3 0 0 1 2 14v-2a5 5 0 0 1 5-5Z M8 10v4 M6 12h4 M16 11v.2 M18 13v.2",
    "Space": "M3 9V5h4 M21 9V5h-4 M3 15v4h4 M21 15v4h-4 M8 12h8", "Smart": "M4 4h6v6H4Z M14 4h6v6h-6Z M4 14h6v6H4Z M14 14h6v6h-6Z",
    "Ports": "M4 8h16v5l-3 3H7l-3-3Z M8 11h8", "Weight": "M6 9h12l2 11H4Z M12 9a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z",
    "room": "M3 12h18 M6 8l-4 4 4 4 M18 8l4 4-4 4",
}
# TVs whose page is not in the main catalogue.
EXTRA = {"TCL-C655": ("TCL C655 QLED 43", "/tvs/tcl-c655-43/", 43, "QLED")}
TOKEN = re.compile(r"\{(tv|n|p):([A-Z0-9-]+)\}")


def icon(name: str) -> str:
    return ('<svg aria-hidden="true" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="{PATHS[name]}"/></svg>')


def catalogue() -> list[dict]:
    """Every TV with a page: one entry for each address, smallest screen first."""
    from python.tv_50_live_page import load_50_rows
    from python.tv_dated_prices import tv_dated_prices
    from python.tv_picker import model_route, panel
    prices, seen = tv_dated_prices(), {}
    for row in load_50_rows():
        if model_route(row).startswith("/tvs/india-20/"):
            continue  # these addresses now forward to the TV hub
        name = re.sub(r"\s*\([^)]*\)$", "", f'{row["brand"]} {row["model"]}') if row.get("code") else f'{row["brand"]} {row["model"]}'
        size = int(row["size"])
        if not re.search(rf"\b{size}\b|{size}(?=[A-Z])", name):
            name += f" {size}"
        seen.setdefault(model_route(row), {"code": row.get("code"), "name": name, "url": model_route(row), "size": size,
                                           "panel": panel(row), "price": prices.get(row.get("code")), "row": row})
    for code, (name, url, size, kind) in EXTRA.items():
        seen.setdefault(url, {"code": code, "name": name, "url": url, "size": size, "panel": kind, "price": None, "row": {}})
    return sorted(seen.values(), key=lambda t: (t["size"], t["name"].casefold(), t["url"]))


MONTHS_HI = dict(zip("January February March April May June July August September October November December".split(),
                     "जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर".split()))
WORDS = {
    False: {"specs": "Full specifications", "prices": "Price & stores", "advice": "Should you buy it?", "room": "Distance & space", "choose": "Compare & other TVs", "questions": "{} questions answered",
            "close": "Close", "back": "↑ Back to the top of this TV", "stores": "See stores", "share": "Share on WhatsApp", "facts": "Key facts", "explore": "Explore this TV", "India": "India", "art": "Illustration"},
    True: {"specs": "पूरी स्पेसिफिकेशन", "prices": "दाम और दुकानें", "advice": "लें या नहीं?", "room": "दूरी और जगह", "choose": "तुलना और दूसरे TV", "questions": "{} सवालों के जवाब",
           "close": "बंद करें", "back": "↑ ऊपर जाएँ", "stores": "दुकानें देखें", "share": "WhatsApp पर भेजें", "facts": "मुख्य बातें", "explore": "इस TV के बारे में", "India": "भारत", "art": "समझाने वाली तस्वीर"},
}


def date_words(value: str, hi: bool = False, short: bool = False) -> str:
    d, month, year = day(value).split()
    month = MONTHS_HI[month] if hi else month[:3] if short else month
    return f"{d} {month}" if short else f"{d} {month} {year}"


def money(tv: dict, hi: bool = False) -> str:
    seen = tv.get("price")
    if not seen:
        return ""
    gone = (", तब स्टॉक में नहीं था" if hi else ", not available then") if seen.get("available_at_check") is False else ""
    if hi:
        return f'{rupees(seen["price"])} ({escape(seen["store"])}, {date_words(seen["date"], True)}{gone})'
    return f'{rupees(seen["price"])} at {escape(seen["store"])} on {day(seen["date"])}{gone}'


def address(tv: dict, hi: bool = False) -> str:
    return ("/hi" if hi else "") + tv["url"]


def link(tv: dict, hi: bool = False) -> str:
    return f'<a href="{escape(address(tv, hi), quote=True)}">{escape(tv["name"])}</a>'


def shown(tv: dict, hi: bool, only_price: bool = False) -> str:
    price = money(tv, hi)
    return price if only_price else link(tv, hi) + (f"{',' if not hi else ''} {price}" if price else "")


def fill(words: str, tvs: dict) -> str:
    """Replace the tokens of a hand-written page. An unknown model stops the build."""
    def one(match):
        kind_, tv = match[1], tvs[match[2]]
        return link(tv) if kind_ == "n" else (money(tv) or "no recent price on file") if kind_ == "p" else shown(tv, False)
    return TOKEN.sub(one, words)


def earlier(old: str) -> dict:
    """The parts of the finished page that were written for this one TV, by box."""
    kept = {k: [] for k in ("specs", "prices", "advice", "room", "questions", "loose")}
    root = MainTree(old).root
    nodes = []
    for node in root:
        nodes += list(node) if "cr-detail" in node.get("class", "").split() else [node]
    for node in nodes:
        node.tail = None
        ident, classes = node.get("id", ""), set(node.get("class", "").split())
        heads = [x for x in node.iter() if x.tag in {"h1", "h2"}]
        title = text(heads[0]) if heads else ""
        if node.tag in {"style", "script", "link"}:
            kept["loose"].append(node)
        elif ident == "tv-detail-retailers" or "cw-product-store-notes" in classes:
            kept["prices"].append(node)
        elif ident == "tv-buyer-answers":
            kept["questions"].append(node)
        elif ident in {"tv-car-pickup", "tv-delivery-slot", "tv-delivery-route"}:
            kept["room"].append(node)
        elif ident == "tv-related-models" or ident == "content" or "byline" in classes or node.tag in {"p", "figure", "div", "dl"}:
            for part in node.iter("p"):
                if "tv-standout" in part.get("class", "") or "cw-launch-price" in part.get("class", ""):
                    kept["prices" if "launch" in part.get("class", "") else "advice"].append(part)
        elif re.search(r"right for your room|आपके कमरे के लिए", title) or title in {"Before you buy", "Not yet verified", "Continue researching", "Specifications and evidence"}:
            continue
        elif node.tag in {"h1", "h2"}:
            continue
        elif title == "What these facts mean":
            kept["specs"] += [p for p in node.iter("p") if "exact-variant caution" not in text(p)]
        elif any("spec-table" in x.get("class", "") for x in node.iter("table")) and title in {"Specs", "स्पेसिफ़िकेशन"}:
            for note in (text(p) for p in node.iter("p")):
                found = re.match(r"(Note|नोट|स्रोत का नोट[^:]*):\s*(.*)", note)
                # Lines about how a store link opens say nothing about the TV.
                told = [x for x in re.split(r"(?<=[.।])\s+", found[2]) if not re.search(r"[Rr]etailer link|[Ss]tore link|Price and stock|दुकान|Sources rechecked|source labels|Specs checked|लाइव|स्रोत दोबारा|dated, not live|जानकारी कंपनी के|not been rechecked|still need|Only specs found|सिर्फ़ वही जानकारी|sales ranking|रैंकिंग|exact model code|सटीक मॉडल कोड|model suffix|exact listing|सटीक लिस्टिंग|support pages|सपोर्ट पेज|official support|source-backed", x)] if found else []
                if told and "English" not in found[1]:
                    p = ET.Element("p")
                    p.text = " ".join(told)
                    kept["specs"].append(p)
        elif "hero" in classes and any("tv-answer" in p.get("class", "") for p in node.iter("p")):
            kept["advice"] += [p for p in node.iter("p") if "tv-standout" in p.get("class", "")]
            kept["prices"] += [p for p in node.iter("p") if "cw-launch-price" in p.get("class", "")]
        else:
            for x in node.iter():
                if x.tag == "h1":
                    x.tag = "h2"
            kept["advice"].append(node)
    out = {}
    for key, found in kept.items():
        for node in found:
            node.tail = None
        out[key] = "".join(map(markup, found))
    # The footer carries the full Associate line; beside the store links one short sentence is enough.
    out["prices"] = re.sub(r"<p>(Affiliate link|एफ़िलिएट लिंक).*?</p>", lambda m: "<p><small>" + ("Affiliate links: we may earn a commission." if m[1].startswith("Aff") else "एफ़िलिएट लिंक: हमें कमीशन मिल सकता है।") + "</small></p>", out["prices"], flags=re.S)
    # The same dated price already opens the box.
    out["prices"] = re.sub(r'<p class="tv-retail-observation">.*?</p>', "", out["prices"], flags=re.S)
    return out


class Render:
    def __init__(self, tv: dict, tvs: list[dict], hi: bool, checked: str, own: dict | None = None):
        self.tv, self.tvs, self.hi, self.checked, self.own = tv, tvs, hi, checked, own
        self.page = Page(tv, tvs, hi, lambda t, only=False: shown(t, hi, only), checked)
        self.by_code = {t["code"]: t for t in tvs if t["code"]}
        self.w, self.T = WORDS[hi], self.page.T

    def box(self, key: str, title: str, body: str) -> str:
        close = self.w["close"]
        return (f'<section class="pc-panel" id="pc-{key}" aria-labelledby="pc-{key}-heading"><div class="pc-head"><h2 id="pc-{key}-heading" tabindex="-1">{escape(title)}</h2>'
                f'<a href="#pc-overview" class="pc-close" aria-label="{close}: {escape(title)}">{close} ×</a></div>{body}<a href="#pc-overview" class="pc-back">{self.w["back"]}</a></section>')

    def sources(self, items: list) -> str:
        if not items:
            return ""
        parts = [f'<a href="{escape(url, quote=True)}"{"" if url.startswith("/") else " target=_blank rel=" + chr(34) + "noopener noreferrer" + chr(34)}>{escape(name)}</a>' if url else escape(name) for name, url in items]
        return f'<p class="tb-src">{self.T("Sources", "स्रोत")}: {" · ".join(parts)}</p>'

    def specs(self, kept: dict) -> str:
        T, p = self.T, self.page
        src = p.f.get("src")
        mark = lambda name: f' <a class="spec-source-mark" href="{escape(src, quote=True)}" target="_blank" rel="noopener noreferrer" title="{T("Maker source", "कंपनी का स्रोत") if p.f["kind"] == "maker" else T("Listing", "लिस्टिंग")}" aria-label="{T("Maker source", "कंपनी का स्रोत") if p.f["kind"] == "maker" else T("Listing", "लिस्टिंग")}: {escape(name, quote=True)}">↗</a>' if src and name not in {"Model code", "मॉडल कोड"} else ""
        rows = self.own["specs"] if self.own and not self.hi else p.specs()
        out = "".join(f'<section class="spec-group"><h3 class="spec-group-title">{escape(title)}</h3><ul class="spec-rows">' + "".join(f'<li><span>{escape(a)}</span><strong>{escape(b)}{mark(a)}</strong></li>' for a, b in lines) + "</ul></section>" for title, lines in rows)
        if self.tv["key"] == "TCL-C655":  # checked earlier on the maker's family page, one source for each line
            from python.category_research_pages import load_checked_records
            record = next(r for r in load_checked_records()["records"] if r["slug"] == "tcl-c655-43")
            out += f'<section class="spec-group"><h3 class="spec-group-title">{T("From TCL’s C655 family page", "TCL के C655 सीरीज़ पेज से")}</h3><ul class="spec-rows">' + "".join(
                f'<li><span>{escape(x["label"])}</span><strong>{escape(x["value"])} <a class="spec-source-mark" href="{escape(x["source_url"], quote=True)}" target="_blank" rel="noopener noreferrer" title="Maker source" aria-label="Maker source: {escape(x["label"], quote=True)}">↗</a></strong></li>' for x in record["specifications"]) + "</ul></section>"
        if p.f["kind"] == "maker":
            lead = T("Read on the maker’s page on ", "कंपनी के पेज से पढ़ा: ") + date_words(self.checked, self.hi) + "."
            lead = lead[:-1] + "।" if self.hi else lead
            if p.f.get("src2"):
                lead += T(" Ports, sound, size and weight come from the store or spec listing.", " पोर्ट, आवाज़, माप और वज़न दुकान या स्पेक लिस्टिंग से हैं।")
        elif p.f["kind"] == "listing":
            lead = T("These come from a store or spec listing, because we could not read them on the maker’s page. Match the model code before you pay.", "यह जानकारी दुकान या स्पेक लिस्टिंग से है, क्योंकि कंपनी के पेज पर नहीं पढ़ पाए। पैसे देने से पहले मॉडल कोड मिलाएँ।")
        else:
            lead = T("Only a few facts are on file for this model. Ask the shop for its specification sheet.", "इस मॉडल की थोड़ी ही जानकारी हमारे पास है। दुकान से इसकी स्पेसिफिकेशन शीट माँगें।")
        missing = p.why_missing()
        return (f'<p>{lead}</p><div class="spec-sheet">{out}</div>{kept["specs"]}<h3>{T("What we could not find", "जो जानकारी नहीं मिली")}</h3><p>{escape(missing[0].upper() + missing[1:])}{T(".", "।")} {T("We leave these out instead of guessing.", "अंदाज़ा लगाने के बजाय इन्हें छोड़ दिया है।")}</p>{self.sources(p.source)}')

    def advice(self, kept: dict) -> str:
        T, p = self.T, self.page
        items = lambda rows: "<ul>" + "".join(f"<li>{x}</li>" for x in rows) + "</ul>"
        own = ""
        if self.own and not self.hi:
            answer = next(a for g in self.own["questions"] for q, a in g["items"] if "newer LG UA82" in q)
            own = f'<h3>UT80 or the newer LG UA82?</h3><p>{fill(answer, self.by_code)} <a href="https://www.lg.com/in/tv-soundbars/4k-uhd-tvs/43ua82006la/" target="_blank" rel="noopener noreferrer">LG India: 43UA82006LA</a></p>'
        checks = [T("Measure your seat and wall first; use the ", "पहले सीट और दीवार नापें; ") + f'<a href="{"/hi" if self.hi else ""}/tvs/tv-size-calculator/">{T("TV size calculator", "TV साइज़ कैलकुलेटर")}</a>' + T(".", " देखें।"),
                  T("Count the HDMI ports you need: set-top box, soundbar, console.", "ज़रूरी HDMI पोर्ट गिनें: सेट-टॉप बॉक्स, साउंडबार, कंसोल।"),
                  T("Match the full model code, warranty and fitting charge on the bill.", "बिल पर पूरा मॉडल कोड, वारंटी और फ़िटिंग का खर्च मिलाएँ।")]
        unsure = [T("Independent performance testing", "किसी लैब की अलग जाँच"), T("Retailer-specific warranty and delivery", "आपकी दुकान की वारंटी और डिलीवरी की शर्तें")]
        if not self.tv["price"]:
            unsure.insert(1, T("Current India price and verified in-stock offer", "भारत में आज का दाम और स्टॉक"))
        extra = f'<div class="tb-kept">{kept["advice"]}</div>' if kept["advice"] else ""
        return (f'<div class="tb-two"><div class="tb-yes"><h3>{T("Buy it if", "लें, अगर")}</h3>{items(p.good())}</div><div class="tb-no"><h3>{T("Do not buy it if", "न लें, अगर")}</h3>{items(p.bad())}</div></div>{own}{extra}'
                f'<h3>{T("Before you buy", "खरीदने से पहले")}</h3>{items(checks)}<h3>{T("Not yet verified", "अभी पक्का नहीं")}</h3>{items(unsure)}')

    def prices(self, kept: dict) -> str:
        T, tv = self.T, self.tv
        lead = (f'<strong>{T("Last price we saw:", "आख़िरी बार देखा दाम:")} {money(tv, self.hi)}.</strong> ' if tv["price"] else f'<strong>{T("We have no recent confirmed price for this TV.", "इस TV का हाल का पक्का दाम हमारे पास नहीं है।")}</strong> ').replace(".</strong>", "।</strong>" if self.hi and tv["price"] else ".</strong>")
        if self.own and not self.hi:
            lead += "Croma showed it out of stock on 17 November 2026. "
        lead += T("Check today’s price in the stores below.", "आज का दाम नीचे की दुकानों पर देखें।")
        here = GROUPS.index(group(tv["size"]))
        pool = lambda i: sorted((t for t in self.tvs if t["price"] and t is not tv and 0 <= i < len(GROUPS) and group(t["size"]) == GROUPS[i]), key=lambda t: t["price"]["price"])
        near = pool(here)
        if tv["price"]:
            near = sorted(sorted(near, key=lambda t: abs(t["price"]["price"] - tv["price"]["price"]))[:6], key=lambda t: t["price"]["price"])
        near = near[:6] + pool(here - 1)[:1] + pool(here + 1)[:2]
        rows = "".join(f'<tr><td>{link(t, self.hi)}<br><small>{t["size"]} {T("inch", "इंच")} · {kind(t["f"])}</small></td><td><strong>{rupees(t["price"]["price"])}</strong><br><small>{escape(t["price"]["store"])}, {date_words(t["price"]["date"], self.hi, True)}</small></td></tr>' for t in near)
        table = f'<h3>{T("Prices of similar TVs", "मिलते-जुलते TV के दाम")}</h3><table><thead><tr><th>TV</th><th>{T("Price we saw", "देखा हुआ दाम")}</th></tr></thead><tbody>{rows}</tbody></table>' if rows else ""
        code = self.page.code or tv["name"]
        tips = [T(f"Match {code} in the product title.", f"प्रोडक्ट के नाम में {code} मिलाएँ।"), T("Ask for the wall bracket and fitting charge.", "वॉल ब्रैकेट और फ़िटिंग का खर्च पूछें।"), T("Count a bank discount only when it shows in the order total.", "बैंक छूट तभी गिनें जब वह कुल रकम में दिखे।")]
        return f'<p>{lead}</p>{kept["prices"]}{table}<h3>{T("Before you pay", "पैसे देने से पहले")}</h3><ul>{"".join(f"<li>{x}</li>" for x in tips)}</ul>'

    def room(self, kept: dict) -> str:
        T, p, f, size = self.T, self.page, self.page.f, self.tv["size"]
        lo, up, cm, ft = p.lo, p.up, T("cm", "सेमी"), T("ft", "फ़ुट")
        rows = "".join(f'<tr{" class=" + chr(34) + "tb-best" + chr(34) if best else ""}><td>{feet} {ft} ({feet * 0.3048:.1f} {T("m", "मी")})</td><td class="tb-keep">{angle:.0f}°</td><td>{note}</td></tr>' for feet, angle, note, best in p.seat_notes())
        w, h = screen(size)
        far = lambda feet: 16 + feet / (up + 1) * 234
        drawing = (f'<figure class="tb-room"><svg viewBox="0 0 340 150" role="img" aria-label="{T(f"Sofa {lo} to {up} feet from a {size}-inch TV", f"{size} इंच TV से {lo} से {up} फ़ुट दूर सोफ़ा")}">'
                   '<rect x="8" y="34" width="8" height="70" rx="2" fill="#0c2a5b"/><rect x="16" y="98" width="26" height="22" rx="3" fill="#c7d2e4"/><path d="M16 38 L250 66 L16 100Z" fill="#dbe8ff"/>'
                   f'<rect x="{far(lo):.0f}" y="28" width="{far(up) - far(lo):.0f}" height="92" rx="8" fill="#12824c" opacity=".14"/>'
                   '<path d="M22 134H250" stroke="#175ed4" stroke-width="2"/><path d="M28 129l-6 5 6 5M244 129l6 5-6 5" fill="none" stroke="#175ed4" stroke-width="2"/>'
                   '<rect x="252" y="64" width="16" height="56" rx="6" fill="#51698f"/><rect x="216" y="94" width="50" height="26" rx="6" fill="#51698f"/><circle cx="236" cy="66" r="10" fill="#0c0d10"/><rect x="226" y="77" width="20" height="24" rx="7" fill="#0c0d10"/>'
                   f'<text x="8" y="22" font-size="13" fill="#0c0d10">{size}″ TV</text><text x="130" y="22" font-size="13" fill="#0c0d10">{T("Best seat", "सही सीट")}: {lo}–{up} {ft}</text><text x="270" y="138" font-size="12" fill="#0c0d10">{lo * 0.3048:.1f}–{up * 0.3048:.1f} {T("m", "मी")}</text></svg></figure>')
        facts = [(T("Picture", "तस्वीर"), f"{w:.0f} × {h:.0f} {cm}")]
        dim = lambda box: " × ".join(num(x) for x in box) + " " + cm
        if f.get("nos"):
            facts.append((T("Body on the wall", "दीवार पर TV"), dim(f["nos"])))
        if f.get("st"):
            facts.append((T("On a table, with stand", "टेबल पर, स्टैंड सहित"), dim(f["st"])))
        if f.get("body"):
            facts.append((T("Size in the listing", "लिस्टिंग में माप"), dim(f["body"])))
        if f.get("feet"):
            facts.append((T("Stand width", "स्टैंड की चौड़ाई"), f'{num(f["feet"])} {cm}'))
        if f.get("st"):
            facts.append((T("Cabinet opening, our advice", "कैबिनेट की जगह, हमारी सलाह"), f'{math.ceil(f["st"][0] + 10)} × {math.ceil(f["st"][1] + 5)} {cm} ' + T("or more", "या ज़्यादा")))
        facts.append((T("Centre of the screen", "स्क्रीन का बीच"), T("100 to 110 cm from the floor", "ज़मीन से 100 से 110 सेमी ऊपर")))
        listed = "".join(f"<li><span>{a}</span><strong>{b}</strong></li>" for a, b in facts)
        sizes = []
        for s in (32, 43, 50, 55, 65, 75):
            choice = self.tv if group(size) == s else min((t for t in self.tvs if t["size"] == s), key=lambda t: (t["price"] is None, t["price"]["price"] if t["price"] else 0, t["f"]["kind"] != "maker", t["name"]))
            a, b = screen(size if group(size) == s else s)
            sizes.append(f'<tr><td><strong>{size if group(size) == s else s}″</strong><br><small>{a:.0f} × {b:.0f} {cm}</small></td><td>{SEAT[s][0]} {T("to", "से")} {SEAT[s][1]} {ft}</td><td>{T("This TV", "यही TV") if choice is self.tv else link(choice, self.hi)}</td></tr>')
        base = "/hi" if self.hi else ""
        source = '<a href="https://www.whathifi.com/advice/how-to-calculate-the-right-viewing-distance-for-your-tv" rel="nofollow noopener">What Hi-Fi?</a>'
        return (f'<p><strong>{T(f"Sit about {lo} to {up} ft ({lo * 0.3048:.1f} to {up * 0.3048:.1f} m) away.", f"करीब {lo} से {up} फ़ुट ({lo * 0.3048:.1f} से {up * 0.3048:.1f} मीटर) दूर बैठें।")}</strong> {T(f"Keep about {math.ceil(p.width + 10)} cm of width free.", f"करीब {math.ceil(p.width + 10)} सेमी चौड़ी जगह खाली रखें।")}</p>{drawing}'
                f'<h3>{T("How it looks from your seat", "आपकी सीट से कैसा दिखेगा")}</h3><table><thead><tr><th>{T("Seat", "सीट")}</th><th>{T("View", "नज़र")}</th><th>{T("Good for", "किसके लिए")}</th></tr></thead><tbody>{rows}</tbody></table>'
                f'<p>{T(f"“View” is how much of your sight the screen fills, calculated from its width. About 30° suits mixed viewing and 40° suits films, says {source}.", f"“नज़र” यानी स्क्रीन आपकी नज़र का कितना हिस्सा भरती है; यह हिसाब चौड़ाई से है। {source} के मुताबिक रोज़ के लिए करीब 30° और फ़िल्मों के लिए 40° ठीक है।")}</p>'
                f'<h3>{T("Space this TV needs", "इस TV को कितनी जगह चाहिए")}</h3><ul class="tb-list">{listed}</ul>{kept["room"]}'
                f'<h3>{T("Smaller or bigger?", "छोटा या बड़ा?")}</h3><table><thead><tr><th>{T("Size", "साइज़")}</th><th>{T("Seat", "सीट")}</th><th>{T("Look at", "यह देखें")}</th></tr></thead><tbody>{"".join(sizes)}</tbody></table><p><a href="{base}/tvs/tv-size-calculator/">{T("Check your own room size", "अपने कमरे का साइज़ जाँचें")}</a></p>')

    def choose(self) -> str:
        T, p, hi, base = self.T, self.page, self.hi, "/hi" if self.hi else ""
        if self.own and not hi:
            needs = [[q, fill(a, self.by_code), fill(b, self.by_code)] for q, a, b in self.own["needs"]]
        else:
            needs = p.needs()
        stop = "।" if hi else "."
        cards = "".join(f"<li><h4>{escape(q)}</h4><p><strong>{a}{stop}</strong> {b}</p></li>" for q, a, b in needs)
        same = [t for t in sorted(self.tvs, key=lambda t: (t["size"] != self.tv["size"], t["price"] is None, abs((t["price"] or {"price": 0})["price"] - (self.tv["price"] or {"price": 0})["price"]), t["name"])) if t is not self.tv and group(t["size"]) == group(self.tv["size"])][:5]
        chosen = [self.tv] + same
        none = T("Not confirmed", "पक्का नहीं")
        line = lambda name, cells: f"<tr><th>{name}</th>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"
        value = lambda f, key: escape(str(f.get(key) or none))
        hz = lambda f: (T(f'Up to {f["hz"]} Hz', f'{f["hz"]} Hz तक') if f.get("hzn") == "upto" else f'{f["hz"]} Hz') if f.get("hz") else none
        table = ('<table class="tb-compare"><thead>' + line("", [T("This TV", "यह TV") if t is self.tv else link(t, hi) for t in chosen]) + "</thead><tbody>"
                 + line(T("Screen", "स्क्रीन"), [f'{t["size"]}″ {kind(t["f"])}' for t in chosen]) + line(T("Resolution", "रेज़ोल्यूशन"), [{"4K": "4K", "FHD": "Full HD", "HD": "HD Ready"}[t["f"]["res"]] for t in chosen])
                 + line(T("Refresh rate", "रिफ़्रेश रेट"), [hz(t["f"]) for t in chosen]) + line("HDR", [value(t["f"], "hdr") for t in chosen]) + line(T("System", "सिस्टम"), [value(t["f"], "os") for t in chosen])
                 + line("HDMI", [value(t["f"], "hdmi") for t in chosen]) + line(T("Sound", "आवाज़"), [f'{t["f"]["w"]} W' if t["f"].get("w") else none for t in chosen])
                 + line(T("Last price seen", "आख़िरी देखा दाम"), [money(t, hi) or T("No recent price", "हाल का दाम नहीं") for t in chosen]) + "</tbody></table>")
        groups = []
        for size in sorted({t["size"] for t in self.tvs}):
            mine = [t for t in self.tvs if t["size"] == size]
            rows = "".join("<li>" + (f'<strong>{escape(t["name"])}</strong> ({T("this TV", "यही TV")})' if t is self.tv else link(t, hi)) + f' <small>{escape(" · ".join(x for x in (kind(t["f"]), (rupees(t["price"]["price"]) + ", " + date_words(t["price"]["date"], hi, True)) if t["price"] else "") if x))}</small></li>' for t in mine)
            groups.append(f'<details{" open" if size == self.tv["size"] else ""}><summary>{T(f"{size}-inch TVs", f"{size} इंच TV")} ({len(mine)})</summary><ul>{rows}</ul></details>')
        guide = f'<a href="/tvs/how-to-choose/">{T("TV buying guide", "TV खरीदने की गाइड (English)")}</a> · '
        sized = f'<a href="{base}/tvs/{self.tv["size"]}-inch/">{T(f"Compare {self.tv["size"]}-inch TVs", f"{self.tv["size"]} इंच TV की तुलना")}</a> · ' if self.tv["size"] != 50 else ""
        return (f'<h3>{T("Tell us what you need", "अपनी ज़रूरत बताइए")}</h3><p>{T("Find your line, as you would tell a shopkeeper. Each answer opens another TV.", "जैसे दुकानदार को बताते हैं, वैसे अपनी लाइन चुनें। हर जवाब से दूसरा TV खुलता है।")}</p><ol class="tb-needs">{cards}</ol>'
                f'<h3>{T("This TV beside others of its size", "इसी साइज़ के दूसरे TV के साथ")}</h3>{table}<h3>{T(f"All {len(self.tvs)} TVs, by size", f"सभी {len(self.tvs)} TV, साइज़ के हिसाब से")}</h3>{"".join(groups)}'
                f'<p>{guide}{sized}<a href="{base}/tvs/">{T("All TVs", "सभी TV")}</a></p>')

    def groups(self) -> list:
        if self.own and not self.hi:
            return [{**g, "items": [[q, fill(a, self.by_code)] for q, a in g["items"]]} for g in self.own["questions"]]
        return self.page.questions()

    def questions(self, groups: list, kept: dict) -> str:
        T, total = self.T, sum(len(g["items"]) for g in groups)
        out = []
        for i, g in enumerate(groups):
            items = "".join(f'<div class="tb-q"><h4>{escape(q)}</h4><p>{a}</p></div>' for q, a in g["items"])
            out.append(f'<details{" open" if not i else ""}><summary>{escape(g["title"])} ({len(g["items"])})</summary>{items}{self.sources(g["source"])}</details>')
        return (f'<label class="pc-search tb-find" hidden>{T("Search these questions", "इन सवालों में खोजें")}<input type="search" autocomplete="off" placeholder="{T("Try: PS5, remote, 8 feet", "जैसे: PS5, रिमोट, 8 फ़ुट")}"></label><p class="tb-count" role="status"></p>'
                f'{kept["questions"]}{"".join(out)}')

    def ring(self) -> str:
        at = self.tvs.index(self.tv)
        before, after, T = self.tvs[at - 1], self.tvs[(at + 1) % len(self.tvs)], self.T
        return (f'<nav class="tb-ring" aria-label="{T("Next and previous TV", "अगला और पिछला TV")}"><a href="{address(before, self.hi)}"><small>← {T("Previous TV", "पिछला TV")}</small>{escape(before["name"])}</a>'
                f'<span>TV {at + 1} {T("of", "/")} {len(self.tvs)}</span><a href="{address(after, self.hi)}"><small>{T("Next TV", "अगला TV")} →</small>{escape(after["name"])}</a></nav>')

    def main(self, old: str) -> str:
        kept, p, T, w, tv = earlier(old), self.page, self.T, self.w, self.tv
        if "tv-detail-retailers" not in kept["prices"]:
            kept["prices"] = self.stores() + kept["prices"]
        own = self.own if not self.hi else None
        heading = own["name"] if own else tv["name"]
        tiles = p.tiles()
        rows = [tiles[i:i + 4] for i in range(0, len(tiles), 4)]
        cells = "".join(f'<dl class="pc-facts pc-n{len(row)}" aria-label="{w["facts"]}">' + "".join(f"<div><dt>{icon(i)}{escape(a)}</dt><dd>{escape(b)}<small>{escape(c)}</small></dd></div>" for i, a, b, c in row) + "</dl>" for row in rows)
        short = {k: fill(v, self.by_code) for k, v in own["short"].items()} if own else p.short()
        groups = self.groups()
        total = sum(len(g["items"]) for g in groups)
        names = {k: w[k].format(total) for k in ("specs", "prices", "advice", "room", "choose", "questions")}
        icons = {"specs": "specs", "prices": "bag", "advice": "advice", "room": "room", "choose": "choose", "questions": "questions"}
        controls = "".join(f'<a class="pc-tap" href="#pc-{k}" aria-controls="pc-{k}">{icon(icons[k])}<span>{escape(names[k])}</span></a>' for k in names)
        body = {"specs": self.specs(kept), "prices": self.prices(kept), "advice": self.advice(kept), "room": self.room(kept), "choose": self.choose(), "questions": self.questions(groups, kept)}
        quick = "".join(f'<li><a href="{address(t, self.hi)}"><small>{escape(label)}</small><b>{escape(t["name"])}</b><span>{(rupees(t["price"]["price"]) + " · " + date_words(t["price"]["date"], self.hi, True)) if t["price"] else T("See details", "जानकारी देखें")}</span></a></li>' for label, t in p.quick())
        share = quote(f'{tv["name"]}\nhttps://coupon-world.in{address(tv, self.hi)}?utm_source=whatsapp&utm_medium=share', safe="")
        nowrap = re.sub(r"(\d+-inch)", r'<span class="tb-keep">\1</span>', escape(heading))
        eyebrow = " · ".join(x for x in (w["India"], tv["brand"], p.code) if x)
        art = f'<figure class="tb-art"><img src="/assets/tv-illustrations/original-generic-tv.svg" alt="{T("Illustration, not a photo of the", "समझाने वाली तस्वीर, असली फ़ोटो नहीं:")} {escape(tv["name"], quote=True)}" width="68" height="68" decoding="async"><figcaption>{w["art"]}</figcaption></figure>'
        checked = T(f"Specifications read on {date_words(self.checked)}.", f"स्पेसिफिकेशन {date_words(self.checked, True)} को पढ़ी गईं।") if p.f["kind"] != "record" else ""
        return (f'<main class="cr-shell pc-page tb-page" id="content">{kept["loose"]}<div class="pc-top pc-plain" id="pc-overview"><div class="pc-name">{art}<p>{escape(eyebrow)}</p><h1>{nowrap}</h1><p>{escape(own["line"] if own else p.line())}</p><p class="tb-job">{escape(own["job"] if own else p.job())}</p>'
                f'<div class="pc-actions"><a class="pc-buy" href="#pc-prices" aria-controls="pc-prices">{icon("bag")}{w["stores"]}</a><a class="cwg-share" href="https://wa.me/?text={share}" aria-label="{w["share"]}" title="{w["share"]}" target="_blank" rel="noopener nofollow">{icon("share")}<span>WhatsApp</span></a></div></div></div>{cells}'
                f'<section class="tb-short" aria-labelledby="tb-short"><h2 id="tb-short">{T(f"Should you buy the {escape(tv["name"])}?", f"{escape(tv["name"])}: लें या नहीं?")}</h2><p class="tb-y">{short["yes"]}</p><p class="tb-n">{short["no"]}</p><p>{short["price"]}</p></section>'
                f'<nav class="pc-nav" aria-label="{w["explore"]}">{controls}</nav>' + "".join(self.box(k, names[k], body[k]) for k in names)
                + f'<section class="tb-quick"><h2>{T("Not this one? Try these", "यह नहीं जँचा? ये देखें")}</h2><ul>{quick}</ul></section>{self.ring()}<p class="tb-date">{checked}</p></main>')

    def stores(self) -> str:
        from python.tv_picker import shop_urls
        T, urls = self.T, shop_urls({"brand": self.tv["brand"], "model": self.tv["name"].removeprefix(self.tv["brand"]).strip(), "code": self.page.code, "size": self.tv["size"]})
        return (f'<section id="tv-detail-retailers"><p><a class="primary" href="{escape(urls["amazon"], quote=True)}" rel="nofollow noopener sponsored">{T("Amazon search", "Amazon पर खोजें")} ↗</a></p>'
                f'<p><a href="{escape(urls["flipkart"], quote=True)}" rel="sponsored nofollow">{T("Flipkart search", "Flipkart पर खोजें")}</a> · <a href="{escape(urls["croma"], quote=True)}" rel="sponsored nofollow">{T("Croma search", "Croma पर खोजें")}</a></p></section>')


def _head(html: str, tv: dict, page: Page, own: dict | None, hi: bool) -> str:
    if own and not hi:
        title, words = own["title"], own["description"]
    else:
        code = f" ({page.code})" if page.code and page.code not in tv["name"] and len(tv["name"]) + len(page.code) < 36 else ""
        title = page.T(f'{tv["name"]}{code}: buy it or not?', f'{tv["name"]}{code}: लें या नहीं?')
        words = page.T(f'{tv["name"]}: {page.line().split(" · ", 1)[1].replace(" · ", ", ")}. Best from {page.lo} to {page.up} ft. Specs, space needed, price, who should skip it and what to buy instead.',
                       f'{tv["name"]}: {page.line().split(" · ", 1)[1].replace(" · ", ", ")}. {page.lo} से {page.up} फ़ुट के लिए सही। स्पेसिफिकेशन, जगह, दाम, किसे नहीं लेना और बदले में क्या लें।')
    title, words = escape(title), escape(words, quote=True)
    html = re.sub(r"<title>.*?</title>", lambda _: f"<title>{title}</title>", html, count=1, flags=re.S)
    html = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + title, html, count=1)
    html = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + words, html)
    if RESOURCES not in html:
        html = html.replace("</head>", RESOURCES + "</head>", 1)
    return re.sub(r"<body\b(?! data-pc)", '<body data-pc="1"', html, count=1)


def _missing_hindi(root: Path, tvs: list[dict]) -> None:
    """One English page has no Hindi twin yet: lend it the shell of another 43-inch TV."""
    tv = next(t for t in tvs if t["key"] == "TCL-C655")
    lender = next(t for t in tvs if t["key"] == "43QNED70BLA")
    target = root / address(tv, True).strip("/") / "index.html"
    if target.is_file():
        return
    shell = (root / address(lender, True).strip("/") / "index.html").read_text("utf-8")
    shell = re.sub(r"<main\b.*?</main>", "<main></main>", shell, flags=re.S)
    shell = shell.replace(lender["url"], tv["url"]).replace("LG QNED70 43", tv["name"]).replace("Mini-LED", "QLED")
    # Like the other TV pages: open to visitors, kept out of Google (HIDDEN in retired_pages.py).
    shell = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex,follow">', shell, count=1)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(shell, "utf-8")


def all_tvs() -> list[dict]:
    return attach(catalogue())


def publish(root: Path) -> int:
    from python.tv_facts_page import FILE
    checked = json.loads(FILE.read_text("utf-8"))["checked"]
    owns = {d["route"]: d for d in (json.loads(p.read_text("utf-8")) for p in sorted(SOURCE.glob("*.json")))}
    tvs, done = all_tvs(), 0
    _missing_hindi(root, tvs)
    for tv in tvs:
        for hi in (False, True):
            path = root / address(tv, hi).strip("/") / "index.html"
            html = path.read_text("utf-8")
            old = re.search(r"<main\b.*?</main>", html, re.S)
            made = Render(tv, tvs, hi, checked, owns.get(tv["url"]))
            html = html[:old.start()] + made.main(old[0]) + html[old.end():]
            path.write_text(_head(html, tv, made.page, made.own, hi), "utf-8")
            done += 1
    return done

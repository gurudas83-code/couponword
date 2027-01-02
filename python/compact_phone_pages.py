"""Give every phone page the short, tap-to-open layout of the Galaxy A37 page.

Runs last, on finished pages. It moves what a page already says into a few panels
and adds an overview made from the recorded facts and dated prices. It never adds
a claim: a fact or price that is not recorded is simply not shown.
"""
from __future__ import annotations

import json
import re
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree as ET

from python.a37_buyer_page import PATHS as A37_PATHS, ROUTE as A37, MainTree, markup
from python.phone_fact_pages import day, rupees
from python.phone_offer_box import box as offer_box

VERSION = "20261225b"
RESOURCES = (f'<link rel="stylesheet" href="/assets/phone-compact.css?v={VERSION}">'
             f'<script defer src="/assets/phone-compact.js?v={VERSION}"></script>')
PATHS = A37_PATHS | {
    "Screen": "M6 2.5h12v19H6Z M10.5 18.5h3",
    "Selfie": "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8Z M4 21a8 8 0 0 1 16 0",
    "Water": "M12 3s7 7.5 7 12a7 7 0 0 1-14 0c0-4.500 7-12 7-12Z",
    "advice": "M4 12.500l5 5L20 6.500",
}
TEXT = {
    False: {"prices": "Prices & stores", "notes": "Price records and offers", "specs": "Full specifications", "advice": "Should you buy it?",
            "questions": "Questions & answers", "choose": "Compare & more", "buy": "View prices & buy",
            "share": "Share on WhatsApp", "close": "Close", "back": "↑ Back to phone overview", "explore": "Explore this phone",
            "launch": "India launch price", "checked": "Last checked price", "look": "Price today", "ask": "See stores", "gone": "Last listed price", "sold": "Sold out at {}",
            "facts": "Key specifications", "zoom": "Enlarge the photo", "above": "{} above launch", "below": "{} below launch", "same": "Same as launch",
            "Camera": "Camera", "Battery": "Battery", "RAM": "RAM", "Storage": "Storage", "Screen": "Screen", "Selfie": "Selfie", "Water": "Dust & water",
            "main": "Main", "wired": "{} W wired", "physical": "Physical", "variant": "This version", "rating": "Lab rating", "front": "Front", "india": "India"},
    True: {"prices": "दाम और दुकानें", "notes": "दामों का रिकॉर्ड, वेरिएंट और ऑफ़र", "specs": "सारे स्पेसिफिकेशन", "advice": "लें या नहीं?",
           "questions": "सवाल-जवाब", "choose": "तुलना और बाकी", "buy": "दाम देखें",
           "share": "WhatsApp पर भेजें", "close": "बंद करें", "back": "↑ ऊपर जाएँ", "explore": "इस फ़ोन के बारे में",
           "launch": "भारत में लॉन्च कीमत", "checked": "पिछली बार देखा दाम", "look": "आज का दाम", "ask": "दुकान पर देखें", "gone": "आख़िरी लिस्टेड दाम", "sold": "{} पर स्टॉक ख़त्म",
           "facts": "मुख्य स्पेसिफिकेशन", "zoom": "फ़ोटो बड़ी करें", "above": "लॉन्च से {} ज़्यादा", "below": "लॉन्च से {} कम", "same": "लॉन्च जितना ही",
           "Camera": "कैमरा", "Battery": "बैटरी", "RAM": "RAM", "Storage": "स्टोरेज", "Screen": "स्क्रीन", "Selfie": "सेल्फ़ी", "Water": "धूल-पानी",
           "main": "मुख्य", "wired": "{} W चार्जिंग", "physical": "असली RAM", "variant": "यह वेरिएंट", "rating": "लैब रेटिंग", "front": "सामने", "india": "भारत"},
}
# Where a block belongs, tried in order against its id and class, then its heading.
MARKS = (
    ("prices", r"buyer-retailers|^prices\b|india-price-availability|bank-offers|store-notes|front-prices|dated-phone-prices|launch-price|pf-price|indexed-price"),
    ("specs", r"specifications|\bspecs\b|spec-sheet|pf-all|pf-missing|pf-date|evidence-audit|spec-guide"),
    ("questions", r"cw-asked|buyer-faq|pf-ask|charger-in-box|box-and-protection|ownership"),
    ("advice", r"buyer-verdict|buyer-variants|decision-lens|pf-good|pf-two|pf-box|cw-standout|final-overview|before-you-pay"),
    ("choose", r"buyer-comparison|browse-more|pf-near|pf-family|cw-related|feedback"),
)
HEADS = (
    ("prices", r"\bprices? (?:and|in|today|&)|retailer listing|stock|store listing|दाम|कीमत|विक्रेता|दुकान"),
    ("questions", r"faq|box contents|बॉक्स|question(?!s that)|सवाल(?!ों के जवाब में)"),
    ("specs", r"specification|sources|how we checked|स्पेसिफिकेशन|स्रोत|प्रमाण|अपूर्ण"),
    ("advice", r"who should|should you|choose an? |storage size|किसके लिए|वेरिएंट|अच्छी बात"),
)
SPECS_TAIL = re.compile(r"specs checked|last checked|स्पेक जाँचे", re.I)


def icon(name: str) -> str:
    return (f'<svg aria-hidden="true" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="{PATHS[name]}"/></svg>')


def text(node) -> str:
    return re.sub(r"\s+", " ", "".join(node.itertext())).strip()


def place(node) -> str:
    marks = f'{node.get("id", "")} {node.get("class", "")}'
    for key, pattern in MARKS:
        if re.search(pattern, marks):
            return key
    head = node if node.tag in {"h2", "h3"} else next((x for x in node.iter() if x.tag in {"h2", "h3", "summary"}), None)
    words = text(head) if head is not None else ""
    for key, pattern in HEADS:
        if words and re.search(pattern, words, re.I):
            return key
    if node.tag == "p" and SPECS_TAIL.search(text(node)):
        return "specs"
    if any("cw-spec-sheet" in x.get("class", "") for x in node.iter()):
        return "specs"
    return "choose"


def blocks(main) -> list:
    """Top-level pieces in reading order; plain wrappers are opened, loose headings stay with what follows."""
    flat = []

    def walk(parent):
        if (parent.text or "").strip():
            p = ET.Element("p")
            p.text = parent.text
            flat.append(p)
        for child in list(parent):
            tail, child.tail = child.tail, None
            if child.tag in {"article", "div"} and not child.get("id") and not re.search(
                    r"spec-sheet|pf-|cw-|cta|grid|scroll", child.get("class", "")) and any(
                    x.tag in {"section", "h1"} for x in child):
                walk(child)
            else:
                flat.append(child)
            if (tail or "").strip():
                p = ET.Element("p")
                p.text = tail
                flat.append(p)
    walk(main)
    grouped = []
    for node in flat:
        if grouped and grouped[-1].tag == "h2" and node.tag not in {"h2", "section"}:
            wrap = ET.Element("section")
            wrap.append(grouped.pop())
            wrap.append(node)
            node = wrap
        grouped.append(node)
    return grouped


def memory(row: dict) -> tuple[str, str]:
    """RAM and storage of the version whose price is shown, else the first recorded India version."""
    price = row.get("p") or ["", "", "", ""]
    sources = [price[3] or ""] + [v for k, v in (row.get("x") or {}).items() if re.search(r"memory|storage|RAM|variant", k, re.I)
                                  and not re.search(r"expan|virtual|type|technology", k, re.I)]
    for words in sources:
        both = re.search(r"\b(\d{1,2})\s*(?:GB)?\s*(?:LPDDR\w*)?\s*(?:RAM)?\s*(?:/|\+|and)\s*(\d{2,4})\s*(GB|TB)\b", str(words))
        if both and int(both[1]) <= 24 and (int(both[2]) in {16, 32, 64, 128, 256, 512, 1024}):
            return f"{both[1]} GB", f"{both[2]} {both[3]}"
    only = re.fullmatch(r"\s*(\d{2,4}) ?(GB|TB)\b.*", str(sources[0]))
    return "", f"{only[1]} {only[2]}" if only and int(only[1]) in {64, 128, 256, 512} else ""


def tiles(row: dict, t: dict) -> str:
    s, found = row.get("s") or {}, []
    ram, storage = memory(row)
    if s.get("main"):
        found.append(("Camera", f'{s["main"]:g} MP', t["main"] + (" · OIS" if s.get("ois") == "YES" else "")))
    if s.get("mah"):
        found.append(("Battery", f'{s["mah"]:,} mAh', t["wired"].format(f'{s["w"]:g}') if s.get("w") else ""))
    if ram:
        found.append(("RAM", ram, t["physical"]))
    if storage:
        found.append(("Storage", storage, t["variant"]))
    if s.get("inch"):
        found.append(("Screen", f'{s["inch"]:g}″', f'{s["hz"]:g} Hz' if s.get("hz") else ""))
    if s.get("front"):
        found.append(("Selfie", f'{s["front"]:g} MP', t["front"]))
    if re.fullmatch(r"IP\d\d", str(s.get("ip", ""))):
        found.append(("Water", s["ip"], t["rating"]))
    found = found[:4]
    if len(found) < 2:
        return ""
    cells = "".join(f"<div><dt>{icon(k)}{t[k]}</dt><dd>{escape(v)}{f'<small>{escape(n)}</small>' if n else ''}</dd></div>" for k, v, n in found)
    return f'<dl class="pc-facts pc-n{len(found)}" aria-label="{t["facts"]}">{cells}</dl>'


def launch(nodes: list, variant: str) -> tuple[int, str, str] | None:
    """The page's own sourced launch price: the version priced beside it, else the first one listed."""
    for node in nodes:
        for p in node.iter():
            if "cw-launch-price" not in p.get("class", ""):
                continue
            listed = [(int(m[4].replace(",", "")), f"{m[1]} GB + {m[2]} {m[3]}" if m[1] else f"{m[2]} {m[3]}")
                      for m in re.finditer(r"(?:(\d+)(?: GB)?(?: ?RAM)? ?[/+] ?)?(\d+) (GB|TB)\b[^₹·]{0,12}₹([\d,]+)", text(p))]
            url = next((a.get("href") for a in p.iter("a")), "")
            if listed and url:
                amount, version = next((x for x in listed if same_version(x[1], variant)), listed[0])
                return amount, version, url
    return None


def same_version(version: str, variant: str) -> bool:
    """Exact RAM and storage on both sides. Storage alone, or RAM alone, is not a match."""
    pair = lambda v: re.findall(r"(\d+) ?(GB|TB)", v or "")
    return len(pair(version)) > 0 and pair(version) == pair(variant)


def short_day(value: str, hi: bool) -> str:
    return day(value, True) if hi else f"{date.fromisoformat(value):%-d %b %Y}"


def guide_detail_price(row: dict, extra: dict | None, today=None) -> dict:
    """Match the two dedicated ₹10k pick pages without changing the ranked catalogue."""
    if row["n"] not in ("Samsung Galaxy F05", "Redmi A3x") or not (extra or {}).get("listing"):
        return row
    from python.buyer_tools import guide_phone
    checked = guide_phone(row, today)
    record = checked.get("guide_listing")
    if not record or not extra["listing"][1].endswith("?pid=" + record["pid"]):
        return row
    return checked


def listing_terms(record: dict, hi: bool) -> str:
    terms = []
    if record["notify"]:
        terms.append("Notify Me · खरीद उपलब्ध नहीं थी" if hi else "Notify Me · unavailable to buy")
    fee = record["fee"]
    if fee is not None:
        subtotal = rupees(record["amount"] + fee)
        terms.append(f"{rupees(fee)} फ़ीस सहित {subtotal}" if hi else f"{subtotal} including the {rupees(fee)} fee")
    terms.append("PIN और डिलीवरी अलग जाँचें" if hi else "Check PIN and delivery separately")
    return " · ".join(terms)


def money(row: dict, first, hi: bool, t: dict, extra: dict | None = None) -> str:
    """Launch price beside the newest dated price. Amazon amounts are never shown here."""
    extra, when = extra or {}, ""
    if item := extra.get("launch"):
        # Match the version priced beside it, else the first version sold.
        beside = (row.get("p") or ["", "", "", ""])[3] or (f'{extra["sold"][1]} GB / {extra["sold"][2]} GB' if extra.get("sold") else "")
        if not first:
            chosen = next((x for x in item["variants"] if same_version(x["label"].replace("/", " GB / ") if re.match(r"\d+/\d", x["label"]) else x["label"], beside)), item["variants"][0])
            first = chosen["inr"], chosen["label"], item["source"]
        when = f'<small><time datetime="{item["announced"]}">{short_day(item["announced"], hi)}</time></small>'
    parts, price = [], row.get("p")
    if price and price[1] == "Amazon":
        price = None
    if first:
        amount, version, url = first
        parts.append(f'<div class="pc-initial"><span>{t["launch"]}</span><strong>{rupees(amount)}</strong>'
                     f'<small><a href="{escape(url, quote=True)}" rel="nofollow noopener noreferrer">{escape(version)}</a></small>{when}</div>')
    opened = '<a class="pc-tap pc-cost" href="#pc-prices" aria-controls="pc-prices">'
    if price:
        amount, store, seen, variant = price
        gap = ""
        if first and same_version(first[1], variant or ""):
            diff = amount - first[0]
            gap = f'<small class="pc-gap">{t["above" if diff > 0 else "below" if diff < 0 else "same"].format(rupees(abs(diff)))}</small>'
        shown = re.sub(r"\s+RAM\s*/\s*", " + ", variant or "")
        if entry := row.get("guide_listing"):
            shown = entry["variant"] + " · " + listing_terms(entry, hi)
        parts.append(f'{opened}<span data-check-day="{seen}">{t["checked"]}</span><strong>{rupees(amount)}</strong>{gap}'
                     f'<small>{escape(store)} · <time datetime="{seen}">{short_day(seen, hi)}</time></small>'
                     + (f"<small>{escape(shown)}</small>" if shown else "") + "</a>")
    elif extra.get("sold"):
        amount, ram, storage, _, _, seen = extra["sold"]
        version = f"{ram} GB + {storage} GB" if ram else f"{storage} GB"
        parts.append(f'{opened}<span>{t["gone"]}</span><strong>{rupees(amount)}</strong>'
                     f'<small>{t["sold"].format("Flipkart")} · <time datetime="{seen}">{short_day(seen, hi)}</time></small><small>{version}</small></a>')
    else:
        parts.append(f'{opened}<span>{t["look"]}</span><strong class="pc-ask">{t["ask"]}</strong></a>')
    return f'<div class="pc-money pc-m{len(parts)}">{"".join(parts)}</div>'


STORES = (("Flipkart", r"https?://(?:www\.|dl\.)?flipkart\.com/", r"/p/|pid="), ("Amazon", r"https?://(?:www\.)?amazon\.in/", r"/dp/|/gp/product/"),
          ("Croma", r"https?://(?:www\.)?croma\.com/", r"/p/\d"), ("Reliance Digital", r"https?://(?:www\.)?reliancedigital\.in/", r"/product/"))


def fits(url: str, variant: str) -> bool:
    """A store address that names another storage size is not the listing that was priced."""
    named = [n for n in re.findall(r"(\d{2,4})-?gb", url.lower()) if int(n) >= 32]
    wanted = re.findall(r"(\d{2,4}) GB", variant)
    return not named or not wanted or wanted[-1] in named


def buttons(row: dict, nodes: list, hi: bool, extra: dict | None = None) -> str:
    """One button a store, from links already on the page. Only the dated price shown above gets an amount."""
    links = [a.get("href", "") for node in nodes for a in node.iter("a")]
    price, find, items = row.get("p") or ["", "", "", ""], quote(row["n"]), []
    fallback = {"Flipkart": f"https://www.flipkart.com/search?q={find}", "Amazon": f"https://www.amazon.in/s?k={find}&tag=guru07cc-21"}
    for store, host, exact in STORES:
        own = [u for u in links if re.match(host, u)]
        exacts = [u for u in own if re.search(exact, u)]
        if store == price[1]:
            exacts = [u for u in exacts if fits(u, price[3] or "")]
        product = next(iter(exacts), "")
        # The very listing that was priced, when the page itself only links to a search.
        listing = (extra or {}).get("listing")
        if not product and store == "Flipkart" == price[1] and listing and listing[0] == price[0]:
            product = listing[1]
        url = product or next((u for u in own if not re.search(exact, u)), "") or fallback.get(store, "")
        if not url:
            continue
        label = (f"{store} पर देखें ↗" if hi else f"Buy at {store} ↗") if product else (f"{store} पर खोजें ↗" if hi else f"Search {store} ↗")
        if store == price[1] and store != "Amazon":
            version = re.sub(r"\s+RAM\s*/\s*", " + ", price[3] or "")
            seen = f'<time datetime="{price[2]}">{short_day(price[2], hi)}</time>'
            side = f"<strong>{rupees(price[0])}</strong>"
            note = (f"{seen} को देखा" if hi else f"Checked {seen}") + (f" · {escape(version)}" if version else "")
            if store == "Flipkart" and (entry := row.get("guide_listing")):
                url = entry["url"]
                label = "Flipkart पर देखें ↗" if hi else "Check Flipkart ↗"
                details = [entry["variant"], entry["seller"], listing_terms(entry, hi)]
                note = seen + " · " + escape(" · ".join(filter(None, details)))
        else:
            side = f'<span class="pc-see">{"दाम देखें" if hi else "See price"}</span>'
            note = ""
        items.append((store != price[1], f'<li><a href="{escape(url, quote=True)}" rel="sponsored nofollow noopener noreferrer">{label}</a>{side}' + (f"<small>{note}</small>" if note else "") + "</li>"))
    items = [x for _, x in sorted(items, key=lambda x: x[0])]
    exact = escape(row["n"] + (f' {re.sub(r"( RAM)? */ *", " + ", price[3], count=1)}' if re.match(r"\d+ GB RAM", price[3] or "") else ""))
    hint = (f"<strong>पैसे देने से पहले:</strong> {exact} ही चुनें, और बेचने वाला व वारंटी देखें।" if hi else
            f"<strong>Before you pay:</strong> select {exact}, then check the seller and warranty.")
    return f'<ul class="pc-prices">{"".join(items)}</ul><p class="pc-hint">{hint}</p>'


def photo_block(figure, name: str, t: dict) -> str:
    """The first photo large, any others as small links under it, with the original credit."""
    views = []
    for number, image in enumerate(figure.iter("img")):
        src = escape(image.get("src"), quote=True)
        size = f' width="{image.get("width")}" height="{image.get("height")}"' if image.get("width") and image.get("height") else ""
        alt = escape(image.get("alt") or name, quote=True)
        extra = ' fetchpriority="high"' if not number else ' loading="lazy"'
        views.append(f'<a class="pc-photo" href="{src}" aria-label="{t["zoom"]}: {alt}"><img src="{src}"{size} alt="{alt}"{extra} decoding="async">'
                     + (f"<span>{icon('zoom')}</span>" if not number else "") + "</a>")
    caption = next(figure.iter("figcaption"), None)
    credit = re.sub(r"^<figcaption[^>]*>", "<figcaption>", markup(caption)) if caption is not None else ""
    thumbs = f'<div class="pc-thumbs">{"".join(views[1:])}</div>' if len(views) > 1 else ""
    owner = ' class="cw-owner-photo"' if "cw-owner-photo" in figure.get("class", "") else ""
    return f'<figure{owner} id="phone-photos">{views[0]}{thumbs}{credit}</figure>'


def panel(key: str, title: str, body: str, t: dict) -> str:
    return (f'<section class="pc-panel" id="pc-{key}" aria-labelledby="pc-{key}-heading"><div class="pc-head">'
            f'<h2 id="pc-{key}-heading" tabindex="-1">{escape(title)}</h2><a href="#pc-overview" class="pc-close" aria-label="{t["close"]}: {escape(title)}">{t["close"]} ×</a></div>'
            f'{body}<a href="#pc-overview" class="pc-back">{t["back"]}</a></section>')


def render(old: str, row: dict, route: str, hi: bool, extra: dict | None = None) -> str:
    t, name = TEXT[hi], row["n"]
    row = guide_detail_price(row, extra)
    if row.get("guide_listing"):
        t = dict(t, buy="दाम और स्टॉक" if hi else "Price & stock")
    main = MainTree(old).root
    parents = {child: parent for parent in main.iter() for child in parent}
    heading = main.find(".//h1")
    if heading is None:
        raise ValueError("Phone page has no main heading: " + route)
    parents[heading].remove(heading)
    for share in [x for x in main.iter("a") if "cwg-share" in x.get("class", "").split()]:
        parents[share].remove(share)
    # The page's own photos and their credit move up; nothing stands in for a phone without one.
    figure = next((x for x in main.iter("figure") if any(i.get("src", "").startswith("/assets/phone-photos/") for i in x.iter("img"))), None)
    photo = ""
    if figure is not None:
        photo = photo_block(figure, name, t)
        parents[figure].remove(figure)
    pieces, loose = {k: [] for k in ("prices", "specs", "advice", "questions", "choose")}, []
    for node in blocks(main):
        if node.tag in {"style", "script", "link"}:
            loose.append(markup(node))
        elif text(node) or node.get("id") or next((x for x in node.iter() if x.tag in {"img", "input", "button"}), None) is not None:
            if "eyebrow" in node.get("class", ""):
                continue
            pieces[place(node)].append(node)
    # What people search most comes before the page's other questions.
    pieces["questions"].sort(key=lambda node: node.get("id") != "cw-asked")
    first = launch([x for group in pieces.values() for x in group], (row.get("p") or ["", "", "", ""])[3] or "")
    bodies = {k: "".join(map(markup, v)) for k, v in pieces.items()}
    kept = bodies["prices"]
    bodies["prices"] = buttons(row, pieces["prices"], hi, extra)
    if row.get("guide_listing"):
        link = ("/hi" if hi else "") + "/seo/phones-under-10000.html#top-picks"
        title = "चार्जर और डिलीवरी जोड़कर कुल खर्च देखें" if hi else "Check the total with adapter and delivery"
        bodies["prices"] += f'<p><a href="{link}">{title}</a></p>'
    bodies["prices"] += offer_box(row, hi)
    if kept:
        bodies["prices"] += f'<details class="pc-notes"><summary>{t["notes"]}</summary>{kept}</details>'
    order = ("advice", "specs", "questions", "choose") if hi else ("specs", "advice", "questions", "choose")
    shown = [k for k in order if bodies[k]]
    controls = "".join(f'<a class="pc-tap" href="#pc-{k}" aria-controls="pc-{k}">{icon(k)}<span>{escape(t[k])}</span></a>' for k in shown)
    s = row.get("s") or {}
    line = " · ".join(x for x in (f'{s["inch"]:g}″ {s.get("panel") or ""}'.strip() if s.get("inch") else "", f'{s["hz"]:g} Hz' if s.get("hz") else "", s.get("chip") or "") if x)
    url = "https://coupon-world.in/" + route
    share = quote(f"{name}\n{url}?utm_source=whatsapp&utm_medium=share", safe="")
    heading_id = f' id="{escape(heading.get("id"), quote=True)}"' if heading.get("id") else ""
    top = (f'<div class="pc-top{"" if photo else " pc-plain"}" id="pc-overview">{photo}<div class="pc-name"><p>{t["india"]} · {escape(row["b"])}</p>'
           f'<h1{heading_id}>{escape(name)}</h1>' + (f"<p>{escape(line)}</p>" if line else "") +
           f'<div class="pc-actions"><a class="pc-buy" href="#pc-prices" aria-controls="pc-prices">{icon("bag")}{t["buy"]}</a>'
           f'<a class="cwg-share" href="https://wa.me/?text={share}" aria-label="{t["share"]}" title="{t["share"]}" target="_blank" rel="noopener nofollow">{icon("share")}<span>WhatsApp</span></a></div></div>'
           f'{money(row, first, hi, t, extra)}</div>')
    attrs = dict(main.attrib)
    attrs["id"] = attrs.get("id") or "content"
    attrs["class"] = (attrs.get("class", "") + " pc-page").strip()
    opening = "<main " + " ".join(f'{k}="{escape(v, quote=True)}"' for k, v in attrs.items()) + ">"
    return (f'{opening}{top}{tiles(row, t)}<nav class="pc-nav pc-n{len(shown)}" aria-label="{t["explore"]}">{controls}</nav>'
            # Only one panel is open at a time, so this order is the reading order for search engines and no-CSS readers.
            + "".join(panel(k, t[k], bodies[k], t) for k in ("advice", "prices", "specs", "choose", "questions") if bodies[k]) + "".join(loose) + "</main>")


# A second page about a phone that is already on record under another address.
SAME_PHONE = {"/phones/under-15000/karbonn-rebel-4g/": ("Karbonn Rebel 4G", "/phones/new-india-mobiles/karbonn-rebel/")}


def publish(root: Path) -> int:
    rows = json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
    by_route = {row["u"]: row for row in rows}
    rows += [by_route[known] | {"n": name, "u": route} for route, (name, known) in SAME_PHONE.items() if known in by_route and route not in by_route]
    from python.phone_page_consistency import price_extras
    extras, done = price_extras(root), 0
    for row in rows:
        if "#" in row["u"]:
            continue
        for hi in (False, True):
            route = ("hi" if hi else "") + row["u"] if hi else row["u"].lstrip("/")
            path = root / route / "index.html"
            if route + "index.html" == A37 or not path.is_file():
                continue
            page = path.read_text("utf-8")
            found = re.search(r"<main\b[^>]*>.*?</main>", page, re.S)
            if not found or 'id="pc-overview"' in page or 'http-equiv="refresh"' in page:
                continue
            page = page[:found.start()] + render(found[0], row, route, hi, extras.get(row["u"])) + page[found.end():]
            page = page.replace("</head>", RESOURCES + "</head>", 1)
            page = re.sub(r"<body\b", '<body data-pc="1"', page, count=1)
            path.write_text(page, "utf-8")
            done += 1
    return done

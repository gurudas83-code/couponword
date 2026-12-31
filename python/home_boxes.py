"""Put the finished homepage into a few boxes, in the style of the Galaxy A37 page.

Runs last. The search box stays open at the top. Everything else moves, unchanged,
into one box per subject that opens on tap: phones, TVs, earbuds and chargers, prices
and offers, comparisons, questions, guides, Hindi. The disclaimer is the last thing on
the page. Without JavaScript every box is simply open. The Hindi homepage gets the same boxes.
"""
from __future__ import annotations

import json
import re
from datetime import date, datetime
from html import escape
from pathlib import Path

from python.a37_buyer_page import PATHS as A37_PATHS
from python.phone_offer_box import IST, _day, _expiry, offers
from python.product_launch_prices import inr

VERSION = "20261227b"
HEAD = (f'<link rel="stylesheet" href="/assets/cw-home-boxes.css?v={VERSION}">'
        f'<script defer src="/assets/cw-home-boxes.js?v={VERSION}"></script>'
        "<script>document.documentElement.classList.add('hb-js')</script>")
PATHS = A37_PATHS | {
    "phones": "M6 2.5h12v19H6Z M10.5 18.5h3",
    "tvs": "M3 4h18v13H3Z M8 21h8 M12 17v4",
    "audio": "M4 14v-2a8 8 0 0 1 16 0v2 M4 14h4v6H4Z M16 14h4v6h-4Z",
    "offers": "M3 11V3h8l10 10-8 8Z M7.500 7.500h.01",
    "compare": A37_PATHS["choose"],
    "guides": "M4 4h7a1 1 0 0 1 1 1v15a2 2 0 0 0-2-2H4Z M20 4h-7a1 1 0 0 0-1 1v15a2 2 0 0 1 2-2h6Z",
    "video": "M3 5h18v14H3Z M10 9l5 3-5 3Z",
    "hindi": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Z M3 12h18 M12 3c3 3 3 15 0 18 M12 3c-3 3-3 15 0 18",
}
BOXES = (("phones", "Phones", "Budget, brand, new"), ("tvs", "TVs", "Size and gaming"),
         ("audio", "Earbuds & chargers", "What works with your phone"), ("offers", "Prices & offers", "Bank offers, store prices"),
         ("compare", "Compare", "Two phones side by side"), ("questions", "Questions & answers", "Ask, or pick a phone"),
         ("guides", "Buying guides", "Phone checker, how-to"), ("hindi", "हिंदी में", "खोज, सवाल, वीडियो"))
HI = ' lang="hi"'
BOXES_HI = (("phones", "फ़ोन", "ब्रांड से चुनें"), ("tvs", "टीवी", "साइज़ से चुनें"),
            ("audio", "ईयरबड्स और चार्जर", "क्या लें, डिब्बे में क्या है"), ("offers", "दाम और ऑफ़र", "बैंक ऑफ़र, देखे गए दाम"),
            ("compare", "तुलना", "दो फ़ोन आमने-सामने"), ("questions", "सवाल-जवाब", "आम सवाल, हर फ़ोन के सवाल"),
            ("guides", "खरीद गाइड", "बजट, कैमरा, बैटरी"), ("video", "वीडियो", "1 मिनट में समझें"))
DISCLAIMER_HI = (
    '<p class="cw-disclaimer"><strong>ज़रूरी बात:</strong> हमने ये चीज़ें ख़ुद चलाकर नहीं परखी हैं। दाम लिखी हुई तारीख के हैं, आज के नहीं। '
    "ख़रीदने से पहले सही मॉडल, स्टॉक, वारंटी और आख़िरी दाम दुकान पर देख लें। कुछ लिंक से ख़रीदने पर हमें कमीशन मिलता है, आपका पैसा नहीं बढ़ता। "
    "As an Amazon Associate I earn from qualifying purchases.</p>")
DISCLAIMER = (
    '<p class="cw-disclaimer"><strong>Disclaimer:</strong> We have not hands-on tested these products. Prices are dated checks, not live prices. '
    "Confirm the exact variant, stock, warranty and final price at the store. Some links earn us a commission at no extra cost to you. "
    "As an Amazon Associate I earn from qualifying purchases.</p>")

VIDEO = r'<aside class="cw-discover-panel"[^>]*>'


def icon(name: str) -> str:
    return (f'<svg aria-hidden="true" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="{PATHS[name]}"/></svg>')


class Page:
    """Cut whole elements out of the markup; anything missing or repeated stops the build."""

    def __init__(self, markup: str):
        self.markup = markup

    def take(self, opening: str) -> str:
        found = re.findall(opening, self.markup)
        if len(found) != 1:
            raise RuntimeError(f"homepage block {opening!r} found {len(found)} times")
        start = re.search(opening, self.markup).start()
        tag = re.match(r"<(\w+)", self.markup[start:]).group(1)
        depth = 0
        for step in re.finditer(rf"<(/?){tag}\b[^>]*>", self.markup[start:]):
            depth += -1 if step.group(1) else 1
            if not depth:
                end = start + step.end()
                piece, self.markup = self.markup[start:end], self.markup[:start] + self.markup[end:]
                return piece
        raise RuntimeError(f"homepage block {opening!r} is not closed")


def replace(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise RuntimeError(f"homepage text moved: {old[:60]!r} ({text.count(old)})")
    return text.replace(old, new, 1)


def fold(title: str, body: str) -> str:
    return f'<details class="hb-set"><summary>{title}</summary><div class="hb-set-body">{body}</div></details>'


def links(rows, label: str) -> str:
    return f'<nav class="cw-brand-row" aria-label="{label}">' + "".join(f'<a href="{u}">{t}</a>' for u, t in rows) + "</nav>"


def bank_offers(phones: list[dict], today: date | None = None, hi: bool = False) -> str:
    """Bank discounts that are running today, one line per phone, straight from the recorded terms."""
    today = today or datetime.now(IST).date()
    items = []
    for phone in phones:
        rows = offers(phone["n"], today)
        if not rows:
            continue
        best = max(v["discount"] for r in rows for v in r["variants"])
        banks = escape((" या " if hi else " or ").join(dict.fromkeys(r["issuer"] for r in rows)))
        end = min(r["end"] for r in rows)
        till = f'<time datetime="{end}">{_day(end, hi)}</time>'
        terms = (f"<strong>{inr(best)}</strong> तक की छूट · {banks} कार्ड · {till} तक" if hi else
                 f"up to <strong>{inr(best)}</strong> off · {banks} card · till {till}")
        items.append((-best, phone["n"], f'<li data-cw-bank-expiry="{_expiry(end)}"><a href="{escape(phone["u"], quote=True)}">{escape(phone["n"])}</a><span>{terms}</span></li>'))
    code = "अभी हमारे पास कोई चालू कूपन कोड नहीं है।" if hi else "We have no working coupon codes right now."
    if not items:
        check = "पैसे देने से पहले दुकान के पेज पर “Bank offers” देखें।" if hi else "Check “Bank offers” on the store page before you pay."
        return f"<p>{code} {check}</p>"
    intro = "ये बैंक ऑफ़र बिना कोड के मिलते हैं:" if hi else "These bank offers need no code:"
    note = ("कम से कम ऑर्डर, EMI और दुकान की शर्तें लागू हैं। शर्तें देखने के लिए फ़ोन खोलें।" if hi else
            "Minimum order, EMI and store conditions apply. Open the phone to see the terms.")
    # The shared script drops each row after its last day, and this whole block once none is left.
    return (f'<p>{code}</p><div class="cw-conditional-bank"><p>{intro}</p><ul class="hb-offers">' + "".join(row for *_, row in sorted(items))
            + f'</ul><p class="hb-note">{note}</p></div>')


def layout(boxes, inside: dict[str, str], *, hi: bool = False) -> str:
    """The row of buttons and the box behind each one."""
    close, label = ("बंद करें", "Coupon World में देखें") if hi else ("Close", "Browse Coupon World")
    mark = lambda key: HI if key == "hindi" else ""
    tiles = "".join(f'<a class="hb-tap" href="#box-{key}" aria-controls="box-{key}"{mark(key)}>{icon(key)}'
                    f"<span>{escape(title)}<small>{escape(note)}</small></span></a>" for key, title, note in boxes)
    panels = "".join(
        f'<section class="hb-panel" id="box-{key}" aria-labelledby="box-{key}-title"{mark(key)}>'
        f'<div class="hb-head"><h2 id="box-{key}-title" tabindex="-1">{escape(title)}</h2><a class="hb-close" href="#home-boxes">{"बंद करें" if key == "hindi" else close}</a></div>'
        f"{inside[key]}</section>" for key, title, _ in boxes)
    return f'<nav class="hb-nav" id="home-boxes" aria-label="{label}">{tiles}</nav>{panels}'


def rebuild(markup: str, phones: list[dict], today: date | None = None) -> str:
    page = Page(markup)
    # Search box: the hero and its results become one block.
    video = page.take(VIDEO)
    hindi = page.take(r'<section class="cw-hindi-shortcuts"[^>]*>')
    video = replace(video, "New here? Watch a 1-minute guide", "1 मिनट में समझें")
    results = page.take(r'<section\b[^>]*\bid="mobileResearchSearch"[^>]*>')
    hero = page.take(r'<section class="hero" id="top">')
    hero = re.sub(r'(</h1>\s*)<p>.*?</p>', r"\1", hero, count=1, flags=re.S)
    results = re.sub(r'(<h2 id="mobileResearchSearchTitle"[^>]*>.*?</h2>)\s*<p>.*?</p>', r"\1", results, count=1, flags=re.S)

    categories = page.take(r'<section\b[^>]*\bid="researchCategories"[^>]*>')
    categories = re.sub(r'<div class="cw-research-category-grid">.*?</div>', "", categories, count=1, flags=re.S)
    categories = replace(categories, "What are you shopping for?", "Find a phone")
    picks = page.take(r'<section\b[^>]*\bid="startHere"[^>]*>')
    tvs = page.take(r'<section\b[^>]*\bid="homeTvs"[^>]*>')
    new = page.take(r'<section\b[^>]*\bid="mobileResearchNew"[^>]*>')
    watch = page.take(r'<section class="container cw-home-watch"[^>]*>')
    compare = page.take(r'<section\b[^>]*\bid="homeCompare"[^>]*>')
    ask = page.take(r'<section class="container cw-ask"[^>]*>')
    common = page.take(r'<section\b[^>]*\bid="home-questions"[^>]*>')
    asked = page.take(r'<section\b[^>]*\bid="cw-asked"[^>]*>')
    faq = page.take(r'<section class="container faq"[^>]*>')
    guides = page.take(r'<section\b[^>]*\bid="homeGuides"[^>]*>')
    how = page.take(r'<section\b[^>]*\bid="howToShop"[^>]*>')
    page.take(r'<section\b[^>]*\bid="why-us"[^>]*>')
    feedback = page.take(r'<section\b[^>]*\bdata-page-feedback\b[^>]*>')
    feedback = re.sub(r"(</h2>)\s*<p>.*?</p>", r"\1", feedback, count=1, flags=re.S)
    checks = ('<section id="why-us" aria-label="How we check"><p>Each specification links to the page it came from. Each price shows its date.</p>'
              + links((("/guides/about-coupon-world/", "About Coupon World"), ("/seo/phone-research-evidence-method.html", "How we check facts"),
                       ("/seo/compare-phones-exact-variants.html", "How comparisons work"), ("/guides/about-coupon-world/#updates", "Updates and commission")),
                      "How we check") + "</section>")

    inside = {
        "phones": categories + links((("/answers/25000-tak-8gb-ram-mobile-college-use/", "Phones for college"),), "Phones by use") + fold("Good phones at each budget", picks) + fold("New and coming soon", new),
        "tvs": tvs + links((("/tvs/how-to-choose/", "What size TV for my room?"),), "TV help"),
        "audio": links((("/accessories/earbuds-20/", "Compare 20 earbuds"), ("/guides/earbuds-buying-guide/", "How to choose earbuds"),
                        ("/accessories/", "Chargers and power banks"), ("/guides/charger-in-box/", "Phones with a charger in the box")), "Earbuds and chargers"),
        "offers": f'<section class="hb-saves" aria-label="Coupons and bank offers"><h3>Coupons and bank offers</h3>{bank_offers(phones, today)}</section>' + fold("Recent store prices", watch)
                  + links((("/guides/phone-price-now-or-wait/", "Buy now or wait?"),), "Price help"),
        "compare": compare,
        "questions": ask + fold("Common questions", common) + fold("Questions about one phone", asked) + fold("About this site", faq),
        "guides": guides + fold("How to use this site", how) + fold("How we check", checks),
        "hindi": hindi + video,
    }
    top = f'<div class="hb-search">{hero}{results}</div>' + layout(BOXES, inside)
    markup = page.markup
    # Sections the search opens by itself stay right under the boxes; feedback follows them.
    markup = re.sub(r'(<main\b[^>]*>)', lambda m: m.group(1) + top, markup, count=1)
    markup = replace(markup, "</main>", feedback + "</main>")
    footer = re.search(r"<footer\b.*?</footer>", markup, re.S).group(0)
    who = re.search(r'<p class="cw-disclaimer-who">.*?</p>', footer, re.S)
    if not who or 'class="cw-disclaimer"' not in footer:
        raise RuntimeError("homepage disclaimer moved")
    short = ('<footer class="footer"><nav class="hb-foot" aria-label="More pages"><a href="/phones/">Phone specifications</a><a href="/phones/all/">All phones</a>'
             '<a href="/compare/">Compare</a><a href="/tvs/">TVs</a><a href="/accessories/earbuds-20/">Earbuds</a><a href="/guides/phone-budget-guides/">Guides</a>'
             '<a href="/guides/about-coupon-world/#privacy">Privacy</a></nav>' + who.group(0) + DISCLAIMER + "</footer>")
    markup = replace(markup, footer, short)
    markup = re.sub(r'<body class="', '<body class="hb-home ', markup, count=1)
    return replace(markup, "</head>", HEAD + "</head>")


def rebuild_hindi(markup: str, phones: list[dict], root: Path, video: str, today: date | None = None) -> str:
    """The Hindi homepage: its own search, budgets, links, questions and prices, plus Hindi pages the site already has."""
    there = lambda route: (root / route.split("#")[0].strip("/") / "index.html").is_file() if route.split("#")[0].endswith("/") else (root / route.lstrip("/")).is_file()

    def row(rows, label: str) -> str:
        missing = [u for u, _ in rows if not there(u)]
        if missing:
            raise RuntimeError(f"Hindi homepage links to pages that do not exist: {missing}")
        return links(rows, label)

    page = Page(markup)
    main = page.take(r'<main id="content" class="cwh">')
    parts = Page(main)
    common = parts.take(r'<section class="cw-topic" id="home-questions">')
    recent = parts.take(r'<section class="cw-topic">')
    lists = dict(re.findall(r"<h2>([^<]+)</h2>(<ul class=\"cwh-grid\">.*?</ul>)", parts.markup, re.S))
    form = parts.take(r'<form class="cwh-find"[^>]*>')
    if list(lists) != ["बजट से फ़ोन", "ज़रूरत से फ़ोन", "टीवी", "गाइड और सवाल-जवाब"]:
        raise RuntimeError(f"Hindi homepage lists moved: {list(lists)}")
    # Four direct, crawlable buyer decisions, before the existing category boxes.
    decisions = (
        ("/hi/answers/camera-mast-hona-chahiye-20k-tak/", "बच्चों की फ़ोटो धुंधली? 1× पर कैमरा जाँचें"),
        ("/hi/seo/battery-mah-vs-real-runtime.html", "दिन भर बैटरी? mAh के बजाय इस्तेमाल के घंटे देखें"),
        ("/hi/guides/charger-in-box/", "पुराना चार्जर है? केबल और अडैप्टर अलग जाँचें"),
        ("/hi/tvs/tv-size-calculator/", "टीवी कमरे में आएगा? सीट से स्क्रीन व दीवार का नाप लें"),
    )
    missing = [u for u, _ in decisions if not there(u)]
    if missing:
        raise RuntimeError(f"Hindi buyer decision target not found: {missing}")
    decision_links = '<ul class="cwh-grid" id="hi-home-decisions">' + "".join(
        f'<li><a href="{escape(u, quote=True)}">{escape(label)}</a></li>' for u, label in decisions) + "</ul>"
    search = (f'<div class="hb-search"><h1>क्या खरीदना है?</h1>{form}<h2>बजट से फ़ोन</h2>{lists["बजट से फ़ोन"]}'
              f'<h2>ज़रूरत से फ़ोन</h2>{lists["ज़रूरत से फ़ोन"]}'
              f'<h2>ख़रीदने से पहले इन उलझनों को सुलझाएँ</h2>{decision_links}</div>')

    listing = (root / "hi/phones/all/index.html").read_text("utf-8")
    brands = re.findall(r'id="(brand-[a-z0-9-]+)".*?<h2>([^<]+?)\s*<small>(\d+)', listing, re.S)
    total = sum(int(n) for *_, n in brands)
    brands = sorted((b for b in brands if int(b[2]) >= 4), key=lambda b: (-int(b[2]), b[1].lower()))
    of_phone = [(f'/hi{p["u"]}#pc-questions', escape(p["n"])) for p in phones
                if "#" not in p["u"] and there("/hi" + p["u"]) and 'id="pc-questions"' in (root / "hi" / p["u"].strip("/") / "index.html").read_text("utf-8")]
    asked = json.loads((Path(__file__).resolve().parents[1] / "data/search_questions.json").read_text("utf-8"))["phones"]
    of_phone = [r for want in asked for r in of_phone if r[0] == f"/hi{want}#pc-questions"]
    hindi_phones = [{**p, "u": "/hi" + p["u"]} if "#" in p["u"] or there("/hi" + p["u"]) else p for p in phones]

    inside = {
        "phones": row([("/hi/phones/all/", f"सभी {total} फ़ोन"), ("/hi/seo/phones-under-10000.html", "₹10,000 से कम • चार्जर समेत खर्च"), ("/hi/phones/", "स्पेसिफिकेशन वाले फ़ोन"), ("/phones/upcoming-india/", "आने वाले फ़ोन (English)")], "फ़ोन की सूची")
                  + "<h3>ब्रांड से फ़ोन</h3>" + row([(f"/hi/phones/all/#{a}", f"{n} <small>{c}</small>") for a, n, c in brands], "ब्रांड से फ़ोन"),
        "tvs": lists["टीवी"] + row([("/hi/tvs/42-inch/", "42 इंच"), ("/hi/tvs/75-inch/", "75 इंच")], "और साइज़"),
        "audio": row([("/hi/guides/earbuds-buying-guide/", "ईयरबड्स कैसे चुनें"), ("/hi/guides/charger-in-box/", "किस फ़ोन के डिब्बे में चार्जर है?"),
                      ("/hi/seo/phone-charging-watts-vs-time.html", "ज़्यादा वॉट से कितना फ़र्क?"), ("/accessories/earbuds-20/", "20 ईयरबड्स की तुलना (English)")], "ईयरबड्स और चार्जर"),
        "offers": f'<section class="hb-saves" aria-label="कूपन और बैंक ऑफ़र"><h3>कूपन और बैंक ऑफ़र</h3>{bank_offers(hindi_phones, today, True)}</section>'
                  + fold("हाल में देखे गए दाम", recent) + row([("/hi/guides/phone-price-now-or-wait/", "फ़ोन अभी लें या रुकें?")], "दाम की मदद"),
        "compare": row([("/hi/compare/", "कोई भी दो फ़ोन मिलाएँ"), ("/hi/answers/galaxy-a36-vs-galaxy-a56/", "Samsung A36 या A56"),
                        ("/hi/compare/galaxy-f16-vs-galaxy-m17e/", "Samsung F16 या M17e"), ("/hi/compare/realme-p3-vs-vivo-t4x/", "realme P3 या vivo T4x"),
                        ("/hi/compare/nothing-phone-3a-vs-poco-x7-pro/", "Nothing Phone (3a) या POCO X7 Pro")], "फ़ोन की तुलना"),
        "questions": fold("आम सवाल", common) + (fold("किसी एक फ़ोन के सवाल", row(of_phone, "फ़ोन के सवाल")) if of_phone else "")
                     + row([("/hi/answers/", "खरीद के सभी सवाल")], "सवाल-जवाब"),
        "guides": lists["गाइड और सवाल-जवाब"] + row([("/hi/seo/camera-phone-buying-guide.html", "कैमरा फ़ोन"), ("/hi/seo/gaming-phone-buying-guide.html", "गेमिंग फ़ोन"),
                                                     ("/hi/seo/battery-phone-buying-guide.html", "बैटरी वाले फ़ोन"), ("/hi/seo/5g-phone-india-checklist.html", "5G की जाँच")], "ज़रूरत से गाइड"),
        "video": video,
    }
    markup = page.markup
    footer = re.search(r"<footer\b.*?</footer>", markup, re.S).group(0)
    who = re.search(r'<p class="cw-disclaimer-who">.*?</p>', footer, re.S)
    if not who:
        raise RuntimeError("Hindi homepage disclaimer moved")
    markup = replace(markup, footer, f'<main id="content" class="cwh">{search}{layout(BOXES_HI, inside, hi=True)}</main><footer class="footer">'
                     '<nav class="hb-foot" aria-label="और पेज"><a href="/hi/phones/all/">सभी फ़ोन</a><a href="/hi/compare/">तुलना</a><a href="/hi/tvs/">टीवी</a>'
                     '<a href="/hi/guides/phone-budget-guides/">सभी हिंदी गाइड</a><a href="/hi/answers/">सवाल-जवाब</a><a href="/guides/about-coupon-world/">एफ़िलिएट जानकारी</a></nav>'
                     + who.group(0) + DISCLAIMER_HI + "</footer>")
    markup = replace(markup, "<body data-cw-theme", '<body class="hb-home" data-cw-theme')
    return replace(markup, "</head>", HEAD + '<script defer src="/assets/expire-bank-offers.js"></script></head>')


def publish(root: Path) -> int:
    phones = json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
    path, hindi = root / "index.html", root / "hi/index.html"
    english = path.read_text("utf-8")
    video = Page(english).take(VIDEO)
    for old, new in (("<h2>New here? Watch a 1-minute guide</h2>", ""), ("In Hindi · illustrations and real site screens", "समझाने वाली तस्वीरें और साइट की असली स्क्रीन"),
                     ("Explore tech research", "वीडियो गाइड"), ("Phone video guides", "वीडियो चुनें")):
        video = replace(video, old, new)
    path.write_text(rebuild(english, phones), "utf-8")
    hindi.write_text(rebuild_hindi(hindi.read_text("utf-8"), phones, root, video), "utf-8")
    return len(BOXES) + len(BOXES_HI)

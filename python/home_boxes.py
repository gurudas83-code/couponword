"""Put the finished homepage into a few boxes, in the style of the Galaxy A37 page.

Runs last. The search box stays open at the top. Everything else moves, unchanged,
into one box per subject that opens on tap: phones, TVs, earbuds and chargers, prices
and offers, comparisons, questions, guides, Hindi. The disclaimer is the last thing on
the page. Without JavaScript every box is simply open.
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

VERSION = "20261227"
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
    "hindi": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Z M3 12h18 M12 3c3 3 3 15 0 18 M12 3c-3 3-3 15 0 18",
}
BOXES = (("phones", "Phones", "Budget, brand, new"), ("tvs", "TVs", "Size and gaming"),
         ("audio", "Earbuds & chargers", "What works with your phone"), ("offers", "Prices & offers", "Bank offers, store prices"),
         ("compare", "Compare", "Two phones side by side"), ("questions", "Questions & answers", "Ask, or pick a phone"),
         ("guides", "Buying guides", "Phone checker, how-to"), ("hindi", "हिंदी में", "खोज, सवाल, वीडियो"))
HI = ' lang="hi"'
DISCLAIMER = (
    '<p class="cw-disclaimer"><strong>Disclaimer:</strong> We have not hands-on tested these products. Prices are dated checks, not live prices. '
    "Confirm the exact variant, stock, warranty and final price at the store. Some links earn us a commission at no extra cost to you. "
    "As an Amazon Associate I earn from qualifying purchases.</p>")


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


def bank_offers(phones: list[dict], today: date | None = None) -> str:
    """Bank discounts that are running today, one line per phone, straight from the recorded terms."""
    today = today or datetime.now(IST).date()
    items = []
    for phone in phones:
        rows = offers(phone["n"], today)
        if not rows:
            continue
        best = max(v["discount"] for r in rows for v in r["variants"])
        banks = " or ".join(dict.fromkeys(r["issuer"] for r in rows))
        end = min(r["end"] for r in rows)
        items.append((-best, phone["n"], f'<li data-cw-bank-expiry="{_expiry(end)}"><a href="{escape(phone["u"], quote=True)}">{escape(phone["n"])}</a>'
                      f'<span>up to <strong>{inr(best)}</strong> off · {escape(banks)} card · till <time datetime="{end}">{_day(end, False)}</time></span></li>'))
    code = "<p>We have no working coupon codes right now."
    if not items:
        return code + " Check “Bank offers” on the store page before you pay.</p>"
    # The shared script drops each row after its last day, and this whole block once none is left.
    return (code + '</p><div class="cw-conditional-bank"><p>These bank offers need no code:</p><ul class="hb-offers">'
            + "".join(row for *_, row in sorted(items)) + "</ul>"
            '<p class="hb-note">Minimum order, EMI and store conditions apply. Open the phone to see the terms.</p></div>')


def rebuild(markup: str, phones: list[dict], today: date | None = None) -> str:
    page = Page(markup)
    # Search box: the hero and its results become one block.
    video = page.take(r'<aside class="cw-discover-panel"[^>]*>')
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
        "phones": categories + fold("Good phones at each budget", picks) + fold("New and coming soon", new),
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
    tiles = "".join(f'<a class="hb-tap" href="#box-{key}" aria-controls="box-{key}"{HI if key == "hindi" else ""}>{icon(key)}'
                    f"<span>{escape(title)}<small>{escape(note)}</small></span></a>" for key, title, note in BOXES)
    panels = "".join(
        f'<section class="hb-panel" id="box-{key}" aria-labelledby="box-{key}-title"{HI if key == "hindi" else ""}>'
        f'<div class="hb-head"><h2 id="box-{key}-title" tabindex="-1">{escape(title)}</h2><a class="hb-close" href="#home-boxes">{"बंद करें" if key == "hindi" else "Close"}</a></div>'
        f"{inside[key]}</section>" for key, title, _ in BOXES)
    top = (f'<div class="hb-search">{hero}{results}</div>'
           f'<nav class="hb-nav" id="home-boxes" aria-label="Browse Coupon World">{tiles}</nav>{panels}')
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


def publish(root: Path) -> int:
    path = root / "index.html"
    phones = json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
    path.write_text(rebuild(path.read_text("utf-8"), phones), "utf-8")
    return len(BOXES)

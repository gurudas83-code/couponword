"""One main action, readable type and comfortable tap targets on the twenty rewritten answers.

The words and figures stay with unread_answers; this only adds the buttons, the
launch-price gap and the page-scoped style sheet assets/answer-buyer.css.
"""
from __future__ import annotations

import re
from html import escape, unescape
from pathlib import Path
from urllib.parse import quote, quote_plus

from python.phone_public_price_checks import SOLD_OUT
from python.under_30k_picks import amount, pin_note

SITE = "https://coupon-world.in"
SHEET = "/assets/answer-buyer.css?v=20261224"
AMAZON_TAG = "guru07cc-21"  # the tag every other Amazon search on the site carries
# What a shopper has to type to reach the exact product, and the maker's India page name.
STORES = {
    "/accessories/apple-20w-usb-c-adapter/": ("Apple 20W USB-C Power Adapter", "Apple India"),
    "/accessories/samsung-ep-t2510-25w/": ("Samsung EP-T2510 25W adapter", "Samsung India"),
    "/accessories/xiaomi-power-bank-4i-20000-33w/": ("Xiaomi Power Bank 4i 20000mAh 33W", "Xiaomi India"),
    "/accessories/oneplus-buds-3/": ("OnePlus Buds 3", "OnePlus India"),
}


# Exact listings opened on the store itself: (what was listed, price INR, in stock, link, day).
SEEN = {
    "/accessories/samsung-ep-t2510-25w/": ("EP-T2510N, Black, no cable", 896, True, "https://www.flipkart.com/-/p/-?pid=ACCHYG6CVZEARUWZ", "2026-12-28"),
    "/accessories/oneplus-buds-3/": ("Metallic Gray", 4299, False, "https://www.flipkart.com/oneplus-buds-3-tws-ear-earbuds-sliding-volume-control-49db-anc-bluetooth-gaming/p/itm3f89e2c2d7b10", "2026-12-28"),
}


def seen_price(route: str) -> str:
    if route not in SEEN:
        return ""
    from python.phone_fact_pages import day
    what, price, stock, url, when = SEEN[route]
    link = f'<a href="{escape(url, quote=True)}" rel="sponsored nofollow noopener noreferrer">Flipkart</a>'
    said = f"<strong>₹{price:,}</strong>" if stock else f"sold out, last listed at ₹{price:,}"
    return f'<p class="cw-seen">{escape(what)}: {said} · {link} · <time datetime="{when}">{day(when, False)}</time>. Not a live price.</p>'


def _plain(name: str) -> str:
    return re.sub(r"[()]", "", name).removesuffix(" 5G").lower()


def launch_gaps() -> dict:
    """Launch rows by phone; the caller still has to match memory, price, day and store."""
    from python.price_moves_page import rows
    return {_plain(r["name"]): r for r in rows()}


def price_row(name: str, seen: tuple, gaps: dict, hi: bool, today=None, key: str = "") -> tuple[str, str]:
    """(dated price line, store button). An amount older than seven days is not repeated."""
    from python.phone_fact_pages import day
    price, ram, storage, _colour, when, store, url = seen
    text, memory, gap = amount(seen, today), f"{ram}/{storage} GB", ""
    if text and key in SOLD_OUT:
        words = f"स्टॉक ख़त्म · {store}, {day(when, hi)}" if hi else f"Sold out · {store}, {day(when, hi)}"
        last = f"आख़िरी दाम {text} · {memory}" if hi else f"Last listed at {text} · {memory}"
        label = f"{store} पर स्टॉक देखें" if hi else f"Check stock on {store}"
        return (f'<div class="cw-pick-price"><strong>{escape(words)}</strong><small>{escape(last)}</small></div>',
                f'<a class="cw-buy" href="{escape(url, quote=True)}" rel="sponsored nofollow noreferrer">{escape(label)}</a>')
    row = gaps.get(_plain(name))
    if text and row and (row["memory"], row["now"], row["date"], row["store"]) == (memory, price, when, store):
        change = price - row["launch"]
        if change:
            words = (f"लॉन्च से ₹{abs(change):,} {'महँगा' if change > 0 else 'सस्ता'}" if hi else
                     f"₹{abs(change):,} {'above' if change > 0 else 'below'} launch")
            gap = (f'<small class="cw-gap"><a href="{escape(row["launch_url"], quote=True)}" rel="nofollow noopener noreferrer">{words}</a></small>')
    line = ((f"<strong>{text}</strong><small>{memory} · {escape(store)}, {day(when, hi)}{pin_note(key, when, hi)}</small>" if text else f"<small>{memory}</small>") + gap)
    label = f"{store} पर आज का दाम देखें" if hi else f"Check today’s price on {store}"
    return (f'<div class="cw-pick-price">{line}</div>',
            f'<a class="cw-buy" href="{escape(url, quote=True)}" rel="sponsored nofollow noreferrer">{escape(label)}</a>')


def _actions(route: str, title: str, target: str, label: str, hi: bool) -> str:
    text = quote(f"{title}\n{SITE}{route}?utm_source=whatsapp&utm_medium=share", safe="")
    share = "WhatsApp पर भेजें" if hi else "Share on WhatsApp"
    return (f'<div class="cw-actions"><a class="cw-go" href="#{target}">{label}</a>'
            f'<a class="cwg-share" href="https://wa.me/?text={text}" aria-label="{share}" target="_blank" rel="noopener nofollow">WhatsApp</a></div>')


def _stores(route: str, maker_url: str) -> str:
    query, maker = STORES[route]
    q = quote_plus(query)
    return (f'<section id="stores"><h2>Where to check the price</h2>{seen_price(route)}<ul class="cw-stores">'
            f'<li><a href="{escape(maker_url, quote=True)}" rel="nofollow noopener noreferrer">{maker} page</a></li>'
            f'<li><a href="https://www.amazon.in/s?k={q}&amp;tag={AMAZON_TAG}" rel="sponsored nofollow noopener noreferrer">Search Amazon</a></li>'
            f'<li><a href="https://www.flipkart.com/search?q={q}" rel="sponsored nofollow noopener noreferrer">Search Flipkart</a></li></ul>'
            f'<p>The Search buttons open a search, not a checked listing. Match the name “{escape(query)}”, the seller and the warranty before you pay.</p></section>')


def _finish(path: Path, markup: str, actions: str) -> None:
    """The button follows the answer, so the reply to the question still comes first."""
    markup = markup.replace("<body ", "<body data-cw-answer ", 1).replace("</head>", f'<link rel="stylesheet" href="{SHEET}"></head>', 1)
    if "data-cw-answer" not in markup:
        raise RuntimeError(f"Body tag changed: {path}")
    if 'id="answer-quick"' in markup:
        at = markup.index("</section>", markup.index('id="answer-quick"')) + len("</section>")
    else:
        at = markup.index("</p>", markup.index('class="cr-answer"')) + len("</p>")
    path.write_text(markup[:at] + actions + markup[at:], "utf-8")


def publish(root: Path, answers, accessories) -> int:
    done, gaming = 0, "/answers/gaming-phone-under-30000/"
    for route in (*answers, gaming):
        for hi in (False, True):
            here = ("/hi" if hi else "") + route
            path = root / here.strip("/") / "index.html"
            markup = path.read_text("utf-8")
            title = unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", markup, re.S).group(1)))
            target = "answer-compare" if route == gaming else "top-picks"
            label = ("पसंद और दाम देखें" if hi else "See picks and prices") if route != gaming else ("फ़ोन और दाम मिलाएँ" if hi else "Compare phones and prices")
            _finish(path, markup, _actions(here, title, target, label, hi))
            done += 1
    for route in accessories:
        path = root / route.strip("/") / "index.html"
        markup = path.read_text("utf-8")
        title = unescape(re.search(r"<h1[^>]*>(.*?)</h1>", markup, re.S).group(1))
        maker = unescape(re.search(r'class="cr-primary" href="([^"]+)"', markup).group(1))
        markup = markup.replace("<section><h2>Continue researching</h2>", _stores(route, maker) + "<section><h2>Continue researching</h2>", 1)
        _finish(path, markup, _actions(route, title, "stores", "Check the price", False))
        done += 1
    return done


# Four newly indexed buyer pages, 31 December. Keep the existing answers and
# exact source links in the response HTML; the tiles are ordinary anchor links.
INDEXED_BOX_ROUTES = (
    "/accessories/apple-20w-usb-c-adapter/",
    "/accessories/xiaomi-power-bank-4i-20000-33w/",
    "/tvs/tv-size-calculator/",
    "/hi/",
)
INDEXED_BOX_SHEET = "/assets/indexed-buyer-boxes.css?v=20261231"


def _once(markup: str, old: str, new: str) -> str:
    if markup.count(old) != 1:
        raise ValueError(f"Indexed buyer layout: expected one {old[:100]!r}")
    return markup.replace(old, new, 1)


def _nav(items, hi=False) -> str:
    label = "सीधे इस जानकारी पर जाएँ" if hi else "Jump to the answer you need"
    return (f'<nav class="ib-jump" aria-label="{label}"><p>{label}</p><div>'
            + "".join(f'<a href="#{key}"><span>{escape(title)}</span><small>{escape(note)}</small></a>'
                      for key, title, note in items)
            + '</div></nav>')


def _panel(key, body):
    return f'<section class="ib-panel" id="{key}">{body}</section>'


def _accessory_boxes(markup: str, apple: bool) -> str:
    opening = '<section class="cw-ua" id="fit">'
    beginning = markup.index(opening) + len(opening)
    end = markup.index("</section>", beginning)
    parts = re.split(r"(?=<h2>)", markup[beginning:end])
    if len(parts) != 6 or parts[0].strip():
        raise ValueError("Accessory buyer headings changed; check group boundaries")
    items = (
        ("ib-fit", "Your iPhone", "Which models can charge fast"),
        ("ib-specs", "Electrical specifications", "Power, plug and cable"),
        ("ib-use", "Keep or upgrade?", "Charging speed and MagSafe"),
        ("ib-order", "Before you buy", "Warranty and original adapter"),
        ("stores", "Store links", "Check the exact product and price"),
    ) if apple else (
        ("ib-fit", "How many charges?", "Realistic estimated refills"),
        ("ib-specs", "Size and specifications", "Weight, ports and power"),
        ("ib-use", "Refill and travel", "Input, charging time and flight rules"),
        ("ib-order", "Phone compatibility", "Fast charging, ports and warranty"),
        ("stores", "Store links", "Check the exact product and price"),
    )
    content = "".join(_panel(items[n][0], body) for n, body in enumerate(
        (parts[1], parts[2], parts[3] + parts[4], parts[5])))
    markup = markup[:beginning] + content + markup[end:]
    # The quick answer, illustrations and existing price action stay first.
    markup = _once(markup, '<figure class="cr-product-art"', _nav(items) + '<figure class="cr-product-art"')
    markup = _once(markup, '<div class="cwq">', '<div class="cwq ib-panel" id="ib-questions">')
    # Existing maker specification table, reviewed date, store links and follow-on links.
    match = re.search(r'<h2>[^<]+: maker specifications</h2>', markup)
    if not match:
        raise ValueError("Maker specifications heading missing")
    start, end = match.start(), markup.index('<section id="stores">', match.end())
    markup = markup[:start] + _panel("ib-maker", markup[start:end]) + markup[end:]
    markup = _once(markup, '<section id="stores">', '<section id="stores" class="ib-panel">')
    return _once(markup, '<section><h2>Continue researching</h2>',
                 '<section class="ib-panel"><h2>Continue researching</h2>')


def _tv_boxes(markup: str) -> str:
    items = (
        ("ib-room", "Calculate my TV size", "Distance, wall and room preview"),
        ("ib-video", "Watch the guide", "One-minute explanation"),
        ("ib-distance", "Quick size chart", "Distance and dimensions"),
        ("ib-seats", "Compare two seats", "55, 65 or 75 inches"),
        ("ib-questions", "Before buying", "Fit, installation and common questions"),
    )
    markup = _once(markup, '<div class="tvcalc-grid">', _nav(items) + '<div class="tvcalc-grid" id="ib-room">')
    for heading, tag, new in (
        ("1-minute video: choosing the size (Hindi)", "<section>", '<section class="ib-panel" id="ib-video">'),
        ("Viewing distance to TV size: quick table", "<section>", '<section class="ib-panel" id="ib-distance">'),
        ("55, 65 or 75 inches: which works for both seats?", '<section class="tvcalc-card">', '<section class="tvcalc-card" id="ib-seats">'),
        ("How to use this result", "<section>", '<section class="ib-panel" id="ib-questions">'),
    ):
        markup = _once(markup, tag + f"<h2>{heading}</h2>", new + f"<h2>{heading}</h2>")
    return _once(markup, '<div class="cwq">', '<div class="cwq ib-panel">')


def _hindi_home_boxes(markup: str) -> str:
    items = (
        ("hi-home-decisions", "ख़रीदने से पहले", "कैमरा, बैटरी, चार्जर, TV"),
        ("budget-picks", "बजट से सही फ़ोन", "अलग-अलग बजट की पहली पसंद"),
        ("hub-questions", "लोगों के सवाल", "ख़रीदने से पहले जवाब"),
        ("top-answers", "सबसे काम के जवाब", "सीधे अपने सवाल की गाइड"),
        ("new-phones", "नए फ़ोन", "लें या छोड़ें?"),
    )
    heading = '<h2>ख़रीदने से पहले इन उलझनों को सुलझाएँ</h2>'
    markup = _once(markup, heading, '<section class="ib-panel ib-home-decision">' + heading)
    start = markup.index('id="hi-home-decisions"')
    end = markup.index("</ul>", start) + len("</ul>")
    markup = markup[:end] + "</section>" + markup[end:]
    # Keep the existing eight category tiles and their working interactions.
    markup = _once(markup, '<nav class="hb-nav" id="home-boxes"', _nav(items, True) + '<nav class="hb-nav" id="home-boxes"')
    markup = _once(markup, '<section id="budget-picks">', '<section id="budget-picks" class="ib-panel">')
    markup = _once(markup, '<section class="hubq" id="hub-questions"', '<section class="hubq ib-panel" id="hub-questions"')
    for key in ("top-answers", "new-phones"):
        pattern = rf'<section class="([^"]+)" id="{key}">'
        if len(re.findall(pattern, markup)) != 1:
            raise ValueError(f"Hindi homepage: {key} block moved")
        markup = re.sub(pattern, lambda m: f'<section class="{m[1]} ib-panel" id="{key}">', markup, count=1)
    return markup


def publish_indexed_boxes(root: Path) -> int:
    """Last layout step. No schema, copy, retailer, price or catalogue changes."""
    for route in INDEXED_BOX_ROUTES:
        path = root / route.strip("/") / "index.html"
        markup = path.read_text("utf-8")
        if route.startswith("/accessories/"):
            markup = _accessory_boxes(markup, route == INDEXED_BOX_ROUTES[0])
        elif route == "/tvs/tv-size-calculator/":
            markup = _tv_boxes(markup)
        else:
            markup = _hindi_home_boxes(markup)
        markup = _once(markup, "<body ", '<body data-cw-indexed-boxes ')
        markup = _once(markup, "</head>", f'<link rel="stylesheet" href="{INDEXED_BOX_SHEET}"></head>')
        path.write_text(markup, "utf-8")
    return len(INDEXED_BOX_ROUTES)

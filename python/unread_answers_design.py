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

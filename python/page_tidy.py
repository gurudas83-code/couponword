"""Last small format rules for every finished page: no English captions on Hindi pages, disclaimer last in the footer."""
from __future__ import annotations

import json
import re
from datetime import date
from html import escape
from pathlib import Path

from python.product_launch_prices import inr

CAPTIONS = (
    ("AI-generated illustration · not a photo of this model", "AI से बनी तस्वीर · इस मॉडल की असली फ़ोटो नहीं"),
    ("Illustration · not a photo of this model", "समझाने वाली तस्वीर · इस मॉडल की असली फ़ोटो नहीं"),
    ("In-store photo by Coupon World · shown colour may differ", "Coupon World की दुकान पर ली फ़ोटो · रंग अलग हो सकता है"),
    ("In-store photo by Coupon World", "Coupon World की दुकान पर ली फ़ोटो"),
)
NO_PRICE = "<p>Price: not shown yet. Check the store links for today’s price.</p>"
NOTE = re.compile(r'<p class="cw-disclaimer">.*?</p>', re.S)


def tidy(markup: str) -> str:
    if re.search(r'<html[^>]+lang="hi', markup):
        for english, hindi in CAPTIONS:
            # Visible text only: attributes and scripts keep their wording.
            markup = re.sub(rf"(?<=>)([^<>]*){re.escape(english)}(?=[^<>]*<(?!/(?:script|style)))", lambda m: m.group(1) + hindi, markup)
    end = markup.rfind("</footer>")
    start = markup.rfind("<footer", 0, end)
    if start >= 0:
        footer = markup[start:end]
        notes = NOTE.findall(footer)
        if len(notes) == 1 and not footer.rstrip().endswith(notes[0]):
            markup = markup[:start] + footer.replace(notes[0], "").rstrip() + notes[0] + markup[end:]
    return markup


def recorded_prices(root: Path) -> int:
    """The new-phones page said "not shown yet" beside phones whose price we already hold: show that dated price."""
    path = root / "phones/new-india-mobiles/index.html"
    rows = {p["u"]: p["p"] for p in json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"] if p.get("p")}
    done = 0

    def card(match: re.Match) -> str:
        nonlocal done
        block = match.group(0)
        route = re.search(r'href="(/phones/new-india-mobiles/[^"#]+/)"', block)
        price = rows.get(route.group(1)) if route else None
        if not price or price[1] == "Amazon" or block.count(NO_PRICE) != 1:
            return block
        done += 1
        amount, store, day, variant = price
        shown = " · ".join(escape(x) for x in (variant, store) if x)
        when = date.fromisoformat(day)
        return block.replace(NO_PRICE, f'<p>Last checked price: <strong>{inr(amount)}</strong> · {shown} · <time datetime="{day}">{when.day} {when:%b %Y}</time>. Check today’s price at the store.</p>')

    path.write_text(re.sub(r"<article\b.*?</article>", card, path.read_text("utf-8"), flags=re.S), "utf-8")
    return done


def publish(root: Path) -> int:
    changed = recorded_prices(root)
    for path in root.rglob("*.html"):
        markup = path.read_text("utf-8")
        better = tidy(markup)
        if better != markup:
            path.write_text(better, "utf-8")
            changed += 1
    return changed

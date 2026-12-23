"""Keep a phone's full specification on its own page, not on every answer too.

On 23 December 2026 the closest pair of answer pages shared 73% of their text,
because each printed the same full specification card for the same phones. An
answer now keeps the short facts, the store links and one link to that phone's
page. A phone without a page of its own keeps its full card.
"""
from __future__ import annotations

import re
from pathlib import Path

CARD = re.compile(r'<article class="answer-model">.*?</article>', re.S)
OWN = re.compile(r'<h3><a href="((?:/hi)?/phones/(?!all/)[^"#?]+/)"')
SHEET = re.compile(r'<div class="spec-sheet">.*?(?=<p><a href="[^"]+">(?:इस फोन की पूरी|See full spec)|<section class="answer-live-price")', re.S)
MORE = re.compile(r'<p><a href="[^"]+">(?:इस फोन की पूरी|See full spec)[^<]*</a></p>')
CHECKED = re.compile(r'<p>(?:बजट प्रमाण जाँच|Budget evidence checked): .*?</p>', re.S)
PRICE_NOTE = re.compile(r'(<section class="answer-live-price")[^>]*><h4[^>]*>.*?</h4><p>.*?</p>', re.S)

# The heading and note above the cards described the removed tables.
WORDS = (
    (re.compile(r"(<h2>[^<]*?फोन) की पूरी जानकारी(</h2><p>ऊपर वाले क्रम में। )हर लाइन निर्माता के पेज से जुड़ी है। "), r"\1 एक नज़र में\2पूरे स्पेक्स और स्रोत कार्ड में या फोन के अपने पेज पर हैं। "),
    (re.compile(r"<h2>Full sourced specs for (?:the first |all )?(\d+)(?: phones)?(</h2><p>In the order above\. )"), r"<h2>\1 phones at a glance\2"),
    (re.compile(r"(In the order above\. )Every row links to the maker page\. "), r"\1Full specs and sources are on the card or on the phone's own page. "),
)


def trim(card: str, root: Path) -> str:
    own = OWN.search(card)
    if not own or not (root / own.group(1).lstrip("/") / "index.html").exists() or not SHEET.search(card):
        return card
    hi = "\u0900" <= max(re.sub(r"<[^>]+>", "", card)) <= "\u097f" or "अभी कीमत जाँचें" in card
    card = MORE.sub("", card)
    label = "पूरी जानकारी और स्रोत" if hi else "Full details and sources"
    card = SHEET.sub(lambda _: f'</div><p><a href="{own.group(1)}">{label}</a></p>', card, count=1)
    card = CHECKED.sub("", card, count=1)
    name = "अभी कीमत जाँचें" if hi else "Check current price"
    return PRICE_NOTE.sub(rf'\1 aria-label="{name}">', card, count=1)


def publish(root: Path) -> int:
    changed = 0
    for page in sorted(root.glob("**/answers/*/index.html")):
        old = page.read_text("utf-8")
        new = CARD.sub(lambda m: trim(m.group(0), root), old)
        if new != old:
            for pattern, text in WORDS:
                new = pattern.sub(text, new)
            page.write_text(new, "utf-8")
            changed += 1
    return changed

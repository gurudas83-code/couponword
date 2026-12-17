"""Layout-only upgrade for the exact existing OPPO A6x 5G buyer page."""
from __future__ import annotations

import re
from pathlib import Path

PATH = "phones/under-15000/oppo-a6x-5g/index.html"
OLD_STYLE = '.u15 #prices .compare-button{display:inline-flex;align-items:center;min-height:44px;color:#fff}\n.u15 #prices td a+a{margin-top:.35rem}\n'
NEW_STYLE = '.u15 #prices h1{margin:0 0 .7rem}\n.u15 #prices .a6x-store-list{display:flex;flex-wrap:wrap;align-items:flex-start;gap:.5rem}\n.u15 #prices .a6x-store-list .compare-button{display:inline-flex;align-items:center;min-height:44px;line-height:1.3;color:#fff}\n.u15 #prices .a6x-variant-table th:first-child{width:34%}\n.u15 #prices .a6x-budget-note{padding:.65rem .75rem;border-left:3px solid #176861;background:#edf8f4}\n@media(max-width:520px){.u15 #prices .a6x-store-list{flex-direction:column;align-items:stretch}}\n'
OLD_OPENING = '<section class="review-box" aria-labelledby="oppo-a6x-title"><h1 id="oppo-a6x-title">OPPO A6x 5G price in India and variants</h1>\n</section>\n<section class="review-box" id="prices"><h2>OPPO A6x 5G price and India variants</h2>\n<div id="india-price-availability" class="a6x-table" tabindex="0" role="region" aria-label="OPPO A6x 5G India variants">\n<table><caption>Choose the RAM, storage and colour before ordering</caption>\n<thead><tr><th scope="col">RAM + storage</th><th scope="col">Store listings</th></tr></thead>\n'
NEW_OPENING = '<section class="review-box" id="prices" aria-labelledby="oppo-a6x-title">\n<h1 id="oppo-a6x-title">OPPO A6x 5G price in India and variants</h1>\n<h2>RAM, storage and store links</h2>\n<div id="india-price-availability" class="a6x-table a6x-variant-table" tabindex="0" role="region" aria-label="OPPO A6x 5G India variants">\n<table><caption>Match the RAM, storage and colour before you buy</caption>\n<thead><tr><th scope="col">RAM + storage</th><th scope="col">Store listings</th></tr></thead>\n'

def _replace_one(markup: str, old: str, new: str) -> str:
    if markup.count(old) != 1:
        raise ValueError("OPPO A6x layout source changed; recheck the exact phone page")
    return markup.replace(old, new, 1)


def apply(root: Path) -> None:
    target = root / PATH
    markup = target.read_text(encoding="utf-8")
    markup = _replace_one(markup, OLD_STYLE, NEW_STYLE)
    markup = _replace_one(markup, OLD_OPENING, NEW_OPENING)
    start = markup.index("<tbody>", markup.index('id="india-price-availability"'))
    end = markup.index("</tbody>", start)
    rows, count = re.subn(
        r'(<td>)(<a class="compare-button".*?</a>)(</td>)',
        lambda m: m[1] + '<div class="a6x-store-list">' + m[2].replace("<br>", "") + "</div>" + m[3],
        markup[start:end],
        flags=re.S,
    )
    if count != 3 or rows.count('class="compare-button"') != 5:
        raise ValueError("OPPO A6x variant links changed; recheck exact store destinations")
    markup = markup[:start] + rows + markup[end:]
    match = re.search(r"<p><strong>Recorded Amazon prices, not current checkout prices:.*?</p>", markup, re.S)
    if match is None:
        raise ValueError("OPPO A6x dated price paragraph moved; recheck the layout")
    note = match[0].replace("<p>", '<p class="a6x-budget-note">', 1)
    markup = _replace_one(markup, match[0], note)
    target.write_text(markup, encoding="utf-8")

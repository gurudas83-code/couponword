"""One phone, one story about price on a page.

Budget pages show a "research shortlist" card with a saved reference price
(often from early November) and, lower down, dated retailer cards from a later
check. When both name the same phone and memory variant, the shortlist card
now points to the newer check on the same page, so a reader is not left with
two unexplained prices. Nothing is recomputed and no price is invented: the
note repeats the newer card's own price, store and date.
"""
from __future__ import annotations

import html
import re
from datetime import date
from pathlib import Path

SUMMARY = re.compile(r'(<li data-rank="\d+" data-reference-price="(\d+)"[^>]*>)(.*?)(</li>)', re.S)
LANE = re.compile(r'<article class="budget-lane-card" data-budget-price="(\d+)">(.*?)</article>', re.S)
MARK = 'class="newer-check"'


def _text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def _variant(text: str):
    match = re.search(r"(\d+)\s*GB\s*RAM\s*/\s*(\d+)\s*GB", text)
    return (int(match.group(1)), int(match.group(2))) if match else None


def _name(fragment: str) -> str:
    match = re.search(r"<h[34][^>]*>(.*?)</h[34]>", fragment, re.S)
    return re.sub(r"^#\d+\s*", "", _text(match.group(1))).casefold() if match else ""


def lanes(page: str) -> dict:
    out = {}
    for price, body in LANE.findall(page):
        when = re.search(r'<time datetime="(\d{4}-\d{2}-\d{2})">([^<]+)</time>', body)
        store = re.search(r"</strong>\s*·\s*([^<]+)</p>", body)
        variant = _variant(_text(body))
        if not (when and variant):
            continue
        key = (_name(body), variant)
        seen = (date.fromisoformat(when.group(1)), int(price), when.group(2).strip(),
                store.group(1).strip() if store else "")
        if key not in out or seen[0] > out[key][0]:
            out[key] = seen
    return out


def annotate(page: str, hindi: bool) -> str:
    if MARK in page:
        return page
    found = lanes(page)
    if not found:
        return page

    def fix(match):
        head, ref_price, body, tail = match.groups()
        saved = re.search(r"(\d{4}-\d{2}-\d{2})", _text(body))
        variant = _variant(_text(body))
        newer = found.get((_name(body), variant))
        if not (saved and newer) or newer[0] <= date.fromisoformat(saved.group(1)) or newer[1] == int(ref_price):
            return match.group(0)
        _, price, day, store = newer
        note = (f'<p {MARK}>इसी पेज पर नई जाँच: ₹{price:,} · {html.escape(store)} · {html.escape(day)}</p>' if hindi else
                f'<p {MARK}>Newer check on this page: ₹{price:,} · {html.escape(store)} · {html.escape(day)}</p>')
        return head + body + note + tail

    return SUMMARY.sub(fix, page)


def apply(root: Path) -> int:
    changed = 0
    for path in Path(root).rglob("*.html"):
        page = path.read_text(encoding="utf-8", errors="ignore")
        if "budget-lane-card" not in page or "data-reference-price" not in page:
            continue
        hindi = path.relative_to(root).parts[0] == "hi"
        new = annotate(page, hindi)
        if new != page:
            path.write_text(new, encoding="utf-8")
            changed += 1
    return changed

"""Buyer-guide sections for individual phone pages (data/phone_page_guides.json).

Only phones with an entry get these sections; every fact links to its source and
every price shows the date it was read. Styles: /assets/cw-phone-guide.css
"""
from __future__ import annotations

import html
import json
from datetime import date
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "phone_page_guides.json"
CSS_HREF = "/assets/cw-phone-guide.css?v=20261208"


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


@lru_cache(maxsize=1)
def _guides() -> dict:
    if not DATA.is_file():
        return {}
    return json.loads(DATA.read_text(encoding="utf-8")).get("guides") or {}


def guide_for(slug: str) -> dict | None:
    return _guides().get(slug)


def rupees(amount: int) -> str:
    text = str(int(amount))
    if len(text) <= 3:
        return "₹" + text
    head, tail = text[:-3], text[-3:]
    groups = []
    while len(head) > 2:
        groups.insert(0, head[-2:])
        head = head[:-2]
    if head:
        groups.insert(0, head)
    return "₹" + ",".join(groups + [tail])


def nice_date(iso: str) -> str:
    try:
        return date.fromisoformat(iso).strftime("%-d %b %Y")
    except ValueError:
        return iso


def source_link(url: str, label: str | None = None) -> str:
    host = urlsplit(url).hostname or url
    host = host[4:] if host.startswith("www.") else host
    return (f'<a class="guide-source" href="{esc(url)}" target="_blank" rel="noopener noreferrer">'
            f'{esc(label or host)} ↗</a>')


def price_box(guide: dict, retail_links: str = "") -> str:
    price = guide.get("price")
    if not price:
        return ""
    rows = "".join(
        f'<tr><th scope="row">{esc(r["variant"])}</th><td class="guide-now">{rupees(r["current"])}</td>'
        f'<td>{rupees(r["launch"]) if r.get("launch") else "—"}</td></tr>' for r in price["rows"])
    lowest = min(r["current"] for r in price["rows"])
    extra = (" · " + source_link(price["launch_source_extra"], "512 GB launch price report")) if price.get("launch_source_extra") else ""
    return (
        f'<section class="guide-price" id="price"><h2>{esc(price["heading"])}</h2>'
        f'<p class="guide-price-from">From <strong>{rupees(lowest)}</strong> <span>{esc(price["current_label"])}, '
        f'checked {esc(nice_date(price["current_checked"]))}</span></p>'
        f'<div class="guide-table-wrap"><table class="guide-price-table"><thead><tr><th scope="col">Storage</th>'
        f'<th scope="col">{esc(price["current_label"])}<br><small>{esc(nice_date(price["current_checked"]))}</small></th>'
        f'<th scope="col">{esc(price["launch_label"])}</th></tr></thead><tbody>{rows}</tbody></table></div>'
        f'<p class="guide-note">{esc(price["current_note"])} {source_link(price["current_source"], "Apple India store")}</p>'
        f'<p class="guide-note">{esc(price["launch_note"])} {source_link(price["launch_source"], "Apple Newsroom")}{extra}</p>'
        + (f'<p class="guide-retail">{retail_links}</p>' if retail_links else "")
        + "</section>")


def fit_box(guide: dict) -> str:
    fit = guide.get("fit")
    if not fit:
        return ""
    good = "".join(f"<li>{esc(x)}</li>" for x in fit["good"])
    bad = "".join(f"<li>{esc(x)}</li>" for x in fit["think_twice"])
    return (f'<section class="guide-fit" id="who-is-it-for"><h2>Who is it for?</h2><div class="guide-fit-grid">'
            f'<div class="guide-fit-good"><h3>Good fit if</h3><ul>{good}</ul></div>'
            f'<div class="guide-fit-bad"><h3>Think twice if</h3><ul>{bad}</ul></div></div>'
            f'<p class="guide-note">Based on Apple\'s published specifications, not on hands-on testing. '
            f'{source_link(fit["source"], "Apple specifications")}</p></section>')


def summary_box(guide: dict) -> str:
    return f'<p class="guide-summary">{esc(guide["summary"])}</p>' if guide.get("summary") else ""


def new_box(guide: dict) -> str:
    new = guide.get("new")
    if not new:
        return ""
    items = "".join(f"<li>{esc(x)}</li>" for x in new["items"])
    return (f'<section class="guide-new" id="whats-new"><h2>{esc(new["heading"])}</h2><ul>{items}</ul>'
            f'<p class="guide-note">As stated by Apple at launch. {source_link(new["source"], "Apple Newsroom")}</p></section>')


def compare_box(guide: dict, destination: Path | None = None) -> str:
    items = [c for c in guide.get("compare") or []
             if destination is None or (destination / c["url"].strip("/") / "index.html").is_file()]
    if not items:
        return ""
    links = "".join(f'<a href="{esc(c["url"])}">{esc(c["label"])}</a>' for c in items)
    return f'<nav class="guide-compare" aria-label="Compare with"><h2>Compare with</h2><div>{links}</div></nav>'


def faq_box(guide: dict) -> str:
    faq = guide.get("faq") or []
    if not faq:
        return ""
    items = "".join(f'<details><summary>{esc(f["q"])}</summary><p>{esc(f["a"])} '
                    f'{source_link(f["source"])}</p></details>' for f in faq)
    return f'<section class="guide-faq" id="faq"><h2>Frequently asked questions</h2>{items}</section>'


def sources_box(guide: dict) -> str:
    items = "".join(f'<li>{source_link(s["url"], s["label"])}</li>' for s in guide.get("sources") or [])
    return f'<section class="guide-sources" id="sources"><h2>Sources for this page</h2><ul>{items}</ul></section>' if items else ""


def jump_nav(guide: dict) -> str:
    parts = [("price", "Price"), ("who-is-it-for", "Who is it for"), ("specifications", "Specifications"),
             ("whats-new", "What's new"), ("faq", "FAQ")]
    keep = {"price": guide.get("price"), "who-is-it-for": guide.get("fit"), "specifications": True,
            "whats-new": guide.get("new"), "faq": guide.get("faq")}
    return ('<nav class="guide-jump" aria-label="On this page">' +
            "".join(f'<a href="#{a}">{esc(t)}</a>' for a, t in parts if keep[a]) + "</nav>")


def faq_schema(guide: dict) -> dict | None:
    faq = guide.get("faq") or []
    if not faq:
        return None
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in faq]}


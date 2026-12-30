"""One place to add a new TV, earbuds, charger or power bank: data/new_gadgets.json.

Each entry becomes a product page, a line on its hub and a sitemap entry.
A poor or repeated entry stops the release, exactly as for new phones.
"""
from __future__ import annotations

import html
import json
import os
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote_plus, urlsplit
from xml.etree import ElementTree as ET

from python.new_phone_intake import NS, SITE, STORES, _day, slug

SOURCE = Path(__file__).resolve().parents[1] / "data/new_gadgets.json"
MIN_SPECS = 5
# type: (section, hubs that link to it, heading, specifications a buyer cannot do without)
TYPES = {
    "TV": ("tvs", ("tvs",), "Newly launched TVs",
           ("Screen size", "Panel", "Resolution", "Refresh rate", "HDMI ports")),
    "Earbuds": ("accessories", ("accessories", "accessories/earbuds-20"), "Newly launched earbuds",
                ("Noise cancelling", "Battery life", "Bluetooth")),
    "Charger": ("accessories", ("accessories",), "Newly launched chargers",
                ("Maximum output", "Ports", "Charging standards")),
    "Power bank": ("accessories", ("accessories",), "Newly launched power banks",
                   ("Capacity", "Maximum output", "Ports")),
}
FIGURES = {"TV": ("Screen size", r"\d+(\.\d+)?[- ]inch"), "Earbuds": ("Battery life", r"\d+(\.\d+)? ?h"),
           "Charger": ("Maximum output", r"\d+(\.\d+)? ?W"), "Power bank": ("Capacity", r"[\d,]+ ?mAh")}
CHECKS = {
    "TV": ("Match the full model code on the store page and on the box.",
           "Measure the stand width against your table, and ask what wall mounting costs.",
           "For a PS5 or Xbox at 4K 120 Hz, the TV needs a native 120 Hz screen and an HDMI 2.1 input."),
    "Earbuds": ("Compare the battery figure with noise cancelling on, not only the headline figure.",
                "Check that your phone supports the listed Bluetooth codec.",
                "Check the return rule, because many stores do not take back opened earbuds."),
    "Charger": ("Check that your phone supports the listed charging standard.", "Check whether a cable is in the box."),
    "Power bank": ("Check the watt-hour figure printed on the unit before a flight.",
                   "Check that the output matches your phone's charging standard."),
}


def route(entry: dict) -> str:
    return f'/{TYPES[entry["type"]][0]}/{slug(entry["name"])}/'


def _https(value: object) -> bool:
    link = urlsplit(str(value or ""))
    return link.scheme == "https" and bool(link.hostname)


def load(path: Path | None = None) -> list[dict]:
    path = path or Path(os.environ.get("CW_NEW_GADGETS") or SOURCE)
    entries = json.loads(path.read_text(encoding="utf-8"))["gadgets"]
    seen, codes = set(), set()
    for entry in entries:
        name = str(entry.get("name") or "").strip()
        kind = entry.get("type")
        if not name or not str(entry.get("brand") or "").strip():
            raise ValueError("A new gadget needs a name and a brand")
        if kind not in TYPES:
            raise ValueError(f"{name}: type must be one of {', '.join(TYPES)}")
        host = (urlsplit(str(entry.get("maker_url") or "")).hostname or "").removeprefix("www.")
        if not _https(entry.get("maker_url")) or any(host == s or host.endswith("." + s) for s in STORES):
            raise ValueError(f"{name}: maker_url must be the maker's own https page")
        if _day(entry.get("checked_on"), name, "checked_on") > date.today().isoformat():
            raise ValueError(f"{name}: checked_on is in the future")
        if entry.get("launch_date"):
            _day(entry["launch_date"], name, "launch_date")
        specs = entry.get("specs") or {}
        absent = [label for label in TYPES[kind][3] if not str(specs.get(label) or "").strip()]
        if absent:
            raise ValueError(f"{name}: missing {', '.join(absent)}")
        if len(specs) < MIN_SPECS or any(not str(value).strip() for value in specs.values()):
            raise ValueError(f"{name}: at least {MIN_SPECS} filled specifications are needed")
        label, figure = FIGURES[kind]
        if not re.search(figure, str(specs[label]), re.I):
            raise ValueError(f"{name}: write {label} as a figure with its unit")
        if re.search(r"₹|\bRs\.?\s*\d|\bINR\b", json.dumps(entry, ensure_ascii=False)):
            raise ValueError(f"{name}: prices do not belong here")
        sources = entry.get("sources") or {}
        if set(sources) - set(specs) or any(not _https(u) for u in [*sources.values(), *(f[2] for f in entry.get("faqs") or [])]):
            raise ValueError(f"{name}: give an https page for each extra source, against a listed specification")
        code = re.sub(r"[^a-z0-9]", "", str(entry.get("model_code") or "").casefold())
        if kind == "TV" and not code:
            raise ValueError(f"{name}: a TV needs its exact model code")
        if slug(name) in seen or (code and code in codes):
            raise ValueError(f"{name}: entered twice")
        seen.add(slug(name))
        codes.add(code)
    return entries


def _published_codes(output: Path) -> set[str]:
    """Model codes already on a TV page, from the addresses of those pages."""
    return {re.sub(r"[^a-z0-9]", "", p.name) for p in (output / "tvs").iterdir() if p.is_dir()} if (output / "tvs").is_dir() else set()


def _date(day: str) -> str:
    shown = date.fromisoformat(day)
    return f'<time datetime="{day}">{shown.day} {shown:%b %Y}</time>'


def _page(entry: dict) -> str:
    from python.category_research_pages import doc, esc, schema
    from python.product_artwork import EARBUD_ART, TV_ART, artwork_figure
    name, kind, specs = entry["name"], entry["type"], entry["specs"]
    section, _, _, required = TYPES[kind]
    art = artwork_figure({"TV": TV_ART, "Earbuds": EARBUD_ART,
                          "Charger": "/assets/accessory-artwork/original-generic-charger.svg",
                          "Power bank": "/assets/accessory-artwork/original-generic-power-bank.svg"}[kind], "cr-product-art")
    used = entry.get("sources") or {}
    rows = "".join(f'<div class="cr-fact"><dt>{esc(k)}</dt><dd>{esc(v)} <a target="_blank" rel="nofollow noopener" '
                   f'href="{esc(used.get(k, entry["maker_url"]))}">Source</a></dd></div>' for k, v in specs.items())
    summary = "; ".join(f"{label}: {specs[label]}" for label in required)
    launch = f' India launch: {_date(entry["launch_date"])}.' if entry.get("launch_date") else ""
    code = f' Model code: {esc(entry["model_code"])}.' if entry.get("model_code") else ""
    advice = ""
    if entry.get("buy") and entry.get("skip"):
        advice = "".join(f'<section><h2>{title}</h2><ul>{"".join(f"<li>{esc(x)}</li>" for x in entry[key])}</ul></section>'
                         for title, key in (("Buy it if", "buy"), ("Skip it if", "skip")))
    faqs = "".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)} <a href="{esc(u)}" target="_blank" rel="nofollow noopener">Source</a>.</p></details>'
                   for q, a, u in entry.get("faqs") or [])
    search = "https://www.amazon.in/s?k=" + quote_plus(f'{entry["brand"]} {entry.get("model_code") or name}')
    back = {"tvs": "Compare all TVs"}.get(section, "Compare all accessories")
    body = (f'<p class="cr-crumb"><a href="/">Home</a> / <a href="/{section}/">{"TVs" if section == "tvs" else "Accessories"}</a> / {esc(name)}</p>'
            f'<article class="cr-detail"><h1>{esc(name)} specifications in India</h1>'
            f'<p class="cr-answer"><strong>Short answer:</strong> {esc(entry["brand"])} lists these figures for the {esc(name)}. {esc(summary)}.{code}{launch}</p>{art}'
            f'<p>Read on <a href="{esc(entry["maker_url"])}" target="_blank" rel="nofollow noopener">the maker’s page</a> on '
            f'{_date(entry["checked_on"])}. We have not tested it, and we show no price until one is checked at a store.</p>'
            f'{advice}<h2>{esc(name)} full specifications</h2><dl class="cr-detail-facts">{rows}</dl>'
            f'<section><h2>Before you buy</h2><ul>{"".join(f"<li>{esc(x)}</li>" for x in CHECKS[kind])}</ul>'
            f'<p><a href="{esc(search)}" target="_blank" rel="nofollow sponsored noopener">Search this model on Amazon</a></p></section>'
            + (f'<section><h2>Questions buyers ask</h2>{faqs}</section>' if faqs else "")
            + f'<p><a href="/{section}/">{back}</a></p></article>')
    data = schema(name, route(entry), section)
    data["@graph"][0]["dateModified"] = entry["checked_on"]
    return doc(f"{name} Specs in India", f"{name} specifications for India from the maker: {summary}."[:155], route(entry), body, data)


def publish(output: Path) -> int:
    """Write the pages, link them from their hubs and list them in the sitemap."""
    entries = load()
    if not entries:
        return 0
    taken = _published_codes(output)
    ET.register_namespace("", NS)
    sitemap = output / "sitemap.xml"
    tree = ET.parse(sitemap)
    lists: dict[tuple[str, str], list[str]] = {}
    for entry in sorted(entries, key=lambda e: e.get("launch_date") or e["checked_on"], reverse=True):
        name, address = entry["name"], route(entry)
        target = output / address.strip("/") / "index.html"
        code = re.sub(r"[^a-z0-9]", "", str(entry.get("model_code") or "").casefold())
        if target.exists() or (entry["type"] == "TV" and any(known.endswith(code) for known in taken)):
            raise ValueError(f"{name} already has a page; edit that product instead")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(_page(entry), encoding="utf-8")
        node = ET.SubElement(tree.getroot(), f"{{{NS}}}url")
        ET.SubElement(node, f"{{{NS}}}loc").text = SITE + address
        ET.SubElement(node, f"{{{NS}}}lastmod").text = entry["checked_on"]
        _, hubs, heading, required = TYPES[entry["type"]]
        facts = " · ".join(html.escape(str(entry["specs"][label])) for label in required[:3])
        for hub in hubs:
            lists.setdefault((hub, heading), []).append(f'<li><a href="{address}">{html.escape(name)}</a>: {facts}</li>')
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    for (hub, heading), items in lists.items():
        page = output / hub / "index.html"
        block = f'<section class="cr-guidance" data-cw-new-gadgets><h2>{heading}</h2><ul>{"".join(items)}</ul></section>'
        text = page.read_text(encoding="utf-8")
        if "</main>" not in text:
            raise ValueError(f"/{hub}/ has no main section for new products")
        page.write_text(text.replace("</main>", block + "</main>", 1), encoding="utf-8")
    return len(entries)

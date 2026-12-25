"""One place to add a newly launched phone: data/new_phones.json.

Each entry becomes a phone page, a row in both all-phones lists, a search
result, and answers in the voice assistant. Nothing else needs editing.
A phone is refused, and the release stops, when it repeats a listed phone or
lacks the maker's page, a check date or enough specifications.
"""
from __future__ import annotations

import html
import json
import os
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from python.phone_list_facts import read

SITE = "https://coupon-world.in"
SOURCE = Path(__file__).resolve().parents[1] / "data/new_phones.json"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
# These four make a phone useful in the filters, the comparison and the assistant.
REQUIRED = ("Processor", "Display", "Battery", "Main camera")
STORES = {"amazon.in", "flipkart.com", "croma.com", "reliancedigital.in", "vijaysales.com"}


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.replace("+", " plus ").casefold()).strip("-")


def route(entry: dict) -> str:
    return f'/phones/{slug(entry["name"])}/'


def _day(value: object, name: str, field: str) -> str:
    try:
        return date.fromisoformat(str(value)).isoformat()
    except ValueError as error:
        raise ValueError(f"{name}: {field} must be YYYY-MM-DD") from error


def load(path: Path | None = None) -> list[dict]:
    path = path or Path(os.environ.get("CW_NEW_PHONES") or SOURCE)
    entries = json.loads(path.read_text(encoding="utf-8"))["phones"]
    seen = set()
    for entry in entries:
        name = str(entry.get("name") or "").strip()
        if not name or not str(entry.get("brand") or "").strip():
            raise ValueError("A new phone needs a name and a brand")
        link = urlsplit(str(entry.get("maker_url") or ""))
        host = (link.hostname or "").removeprefix("www.")
        if link.scheme != "https" or not host or any(host == s or host.endswith("." + s) for s in STORES):
            raise ValueError(f"{name}: maker_url must be the maker's own https page")
        if _day(entry.get("checked_on"), name, "checked_on") > date.today().isoformat():
            raise ValueError(f"{name}: checked_on is in the future")
        if entry.get("launch_date"):
            _day(entry["launch_date"], name, "launch_date")
        specs = entry.get("specs") or {}
        absent = [label for label in REQUIRED if not str(specs.get(label) or "").strip()]
        if absent:
            raise ValueError(f"{name}: missing {', '.join(absent)}")
        if not {"mah", "chip", "main"} <= set(read(list(specs.items()))):
            raise ValueError(f"{name}: write figures with units, such as 6000 mAh and 50 MP")
        pages = [*(entry.get("sources") or {}).values(), *(u for _, _, u in entry.get("faqs") or [])]
        pages += [entry["versions"]["source"]] if entry.get("versions") else []
        if any(urlsplit(u).scheme != "https" or not urlsplit(u).hostname for u in pages) or set(entry.get("sources") or {}) - set(specs):
            raise ValueError(f"{name}: give an https page for each extra source, against a listed specification")
        if slug(name) in seen:
            raise ValueError(f"{name}: entered twice")
        seen.add(slug(name))
    return entries


def rows() -> list[tuple[str, str, str, list[tuple[str, str]]]]:
    """(name, brand, page, headline facts) for the list of all phones."""
    return [(e["name"], e["brand"], route(e), [(k, str(e["specs"][k])) for k in REQUIRED]
             + ([("Network", e["specs"]["Network"])] if e["specs"].get("Network") else [])) for e in load()]


def _source_label(entry: dict, url: str) -> str:
    return "Maker's page" if url == entry["maker_url"] else (urlsplit(url).hostname or "").removeprefix("www.")


def _advice(entry: dict) -> str:
    """Optional buying advice, India versions and answers. Every answer names the page it came from."""
    esc, name, out = html.escape, html.escape(entry["name"]), []
    if entry.get("buy") and entry.get("skip"):
        lists = "".join(f'<article><h3>{title}</h3><ul>{"".join(f"<li>{esc(x)}</li>" for x in entry[key])}</ul></article>'
                        for title, key in (("Buy it if", "buy"), ("Skip it if", "skip")))
        out.append(f'<section id="buyer-verdict" class="cw-decision-lens"><h2>Who should buy the {name}, and who should skip it?</h2>'
                   f'<div class="cw-final-decisions">{lists}</div></section>')
    if versions := entry.get("versions"):
        items = "".join(f"<li>{esc(v)}</li>" for v in versions["list"])
        note = f'<p>{esc(versions["note"])}</p>' if versions.get("note") else ""
        out.append(f'<section id="buyer-variants"><h2>India versions</h2><ul>{items}</ul>{note}'
                   f'<p><a href="{esc(versions["source"])}" target="_blank" rel="nofollow noopener">{esc(_source_label(entry, versions["source"]))}</a></p></section>')
    if entry.get("faqs"):
        items = "".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)} <a href="{esc(u)}" target="_blank" rel="nofollow noopener">'
                        f'{esc(_source_label(entry, u))}</a>.</p></details>' for q, a, u in entry["faqs"])
        out.append(f'<section id="buyer-faq"><h2>Questions buyers ask</h2>{items}</section>')
    return "".join(out)


def launches() -> list[dict]:
    return [{"n": e["name"], "d": e["launch_date"], "u": route(e)} for e in load() if e.get("launch_date")]


def publish(output: Path) -> int:
    from python.spec_sheet import render
    from python.x500_iphone_comparison import page

    entries = load()
    if not entries:
        return 0
    sitemap = output / "sitemap.xml"
    ET.register_namespace("", NS)
    tree = ET.parse(sitemap)
    for entry in entries:
        name, address = entry["name"], route(entry)
        target = output / address.strip("/") / "index.html"
        if target.exists():
            raise ValueError(f"{name} already has a page; edit that phone instead")
        specs, esc = entry["specs"], html.escape
        used = entry.get("sources") or {}
        sheet = render([{"key": "", "label": k, "value": v, "source": used.get(k, entry["maker_url"]),
                         "source_label": _source_label(entry, used.get(k, entry["maker_url"]))} for k, v in specs.items()])
        launch = f'<p>India launch: <time datetime="{entry["launch_date"]}">{entry["launch_date"]}</time></p>' if entry.get("launch_date") else ""
        body = (f'<article class="hero"><h1>{esc(name)} specifications in India</h1>'
                f'<p>{esc(name)}: {esc(str(specs["Display"]))}, {esc(str(specs["Processor"]))}, {esc(str(specs["Battery"]))} and {esc(str(specs["Main camera"]))}.</p>{launch}'
                f'<p>Read on <a href="{esc(entry["maker_url"])}" target="_blank" rel="nofollow noopener">the maker’s page</a> on '
                f'<time datetime="{entry["checked_on"]}">{entry["checked_on"]}</time>. We have not tested this phone, and we show no price until one is checked at a store.</p></article>'
                f'{_advice(entry)}<section><h2>{esc(name)} full specifications</h2>{sheet}</section>'
                f'<section><h2>Before you buy</h2><p>Check the exact RAM and storage, the box contents, the seller and the final price for your PIN code on the store page.</p>'
                f'<p><a href="/phones/all/#{slug(name)}">Compare {esc(name)} with other phones</a></p></section>')
        description = f'{name} specifications for India from the maker: {specs["Processor"]}, {specs["Battery"]}, {specs["Main camera"]}.'[:155]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page(f"{name} Specifications in India | Coupon World", description, SITE + address, body,
                               {"@context": "https://schema.org", "@type": "WebPage", "name": f"{name} specifications in India",
                                "url": SITE + address, "dateModified": entry["checked_on"]}), encoding="utf-8")
        node = ET.SubElement(tree.getroot(), f"{{{NS}}}url")
        ET.SubElement(node, f"{{{NS}}}loc").text = SITE + address
        ET.SubElement(node, f"{{{NS}}}lastmod").text = entry["checked_on"]
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    return len(entries)

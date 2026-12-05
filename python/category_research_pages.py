#!/usr/bin/env python3
"""Publish evidence-only accessories/TV research using the existing Pages build.

No prices, stock, affiliate CTAs, performance rankings or new recommendation
engine. The catalogue is curated from official manufacturer pages.
"""
from __future__ import annotations

import html
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "category_research_verified.json"
SITE = "https://coupon-world.in"
CATEGORIES = ("accessories", "tvs")
SOURCE_HOSTS = {
    "OnePlus": "oneplus.in",
    "Samsung": "samsung.com",
    "Apple": "apple.com",
    "Xiaomi": "mi.com",
    "LG": "lg.com",
    "Sony": "sony.co.in",
    "TCL": "tcl.com",
}

def esc(value: object) -> str:
    return html.escape(str(value), quote=True)

def load_checked_records() -> dict:
    raw = json.loads(SOURCE.read_text(encoding="utf-8"))
    if raw.get("mode") != "CATEGORY_RESEARCH_ONLY":
        raise ValueError("Only research-only category data may be published")
    if set(raw.get("categories", {})) != set(CATEGORIES):
        raise ValueError("Both approved categories must be present")
    records = raw.get("records")
    if not isinstance(records, list) or len(records) < 8:
        raise ValueError("Curated accessories/TV records are incomplete")
    seen = set()
    counts = {category: 0 for category in CATEGORIES}
    for item in records:
        category = item.get("category")
        slug = item.get("slug", "")
        if category not in CATEGORIES or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError(f"Invalid research category or slug: {category}/{slug}")
        key = (category, slug)
        if key in seen:
            raise ValueError(f"Duplicate research route: {key}")
        seen.add(key)
        counts[category] += 1
        if item.get("review_status") != "MANUFACTURER_SOURCE_REVIEWED_MODEL":
            raise ValueError(f"Unreviewed product: {slug}")
        if not item.get("brand") or not item.get("model") or not item.get("product_type"):
            raise ValueError(f"Missing model identity: {slug}")
        source = str(item.get("source_url") or "")
        host = (urlsplit(source).hostname or "").lower()
        brand_host = SOURCE_HOSTS.get(item["brand"])
        if urlsplit(source).scheme != "https" or not brand_host or not (
            host == brand_host or host.endswith("." + brand_host)
        ):
            raise ValueError(f"Not a matching manufacturer HTTPS source: {slug}")
        checked = date.fromisoformat(item.get("reviewed_at", ""))
        if checked > date.today():
            raise ValueError(f"Future source review date: {slug}")
        fields = item.get("specifications")
        if not isinstance(fields, list) or len(fields) < 5:
            raise ValueError(f"Not enough documented fields: {slug}")
        labels = set()
        for field in fields:
            label = str(field.get("label") or "").strip()
            value = str(field.get("value") or "").strip()
            if not label or not value or label in labels or field.get("source_url") != source:
                raise ValueError(f"Unverified/duplicated field: {slug}/{label}")
            labels.add(label)
        if not item.get("decision_note") or not item.get("compatibility_caution") or len(item.get("unknowns") or []) < 2:
            raise ValueError(f"Missing limitations: {slug}")
        if any(item.get(k) not in (None, "", False) for k in (
            "price", "mrp", "stock", "availability", "rating",
            "performance_score", "purchase_cta_eligible", "affiliate_url"
        )):
            raise ValueError(f"Commerce/ranking data not permitted: {slug}")
    if any(counts[c] < 4 for c in CATEGORIES):
        raise ValueError(f"Both categories need at least four researched models: {counts}")
    return raw

def nav() -> str:
    return (
        '<header class="cr-header"><nav aria-label="Primary navigation">'
        '<a class="cr-logo" href="/">CW <strong>Coupon World</strong></a>'
        '<a href="/phones/">Phones</a>'
        '<a href="/phones/upcoming-india/">Upcoming</a>'
        '<a href="/accessories/">Mobile accessories</a>'
        '<a href="/tvs/">Televisions</a>'
        '<a href="/guides/">Buying guides</a>'
        '</nav></header>'
    )

def doc(title: str, description: str, route: str, body: str, schema: dict, data: str = "") -> str:
    canonical = SITE + route
    schema_txt = json.dumps(schema, ensure_ascii=False).replace("<", "\\u003c")
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="index,follow">
<title>{esc(title)} | Coupon World</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:url" content="{esc(canonical)}">
<link rel="stylesheet" href="/assets/category-research.css?v=model-art-20261118">
<script type="application/ld+json">{schema_txt}</script>
</head><body class="category-research">
<a class="cr-skip" href="#content">Skip to content</a>
{nav()}
<main class="cr-shell" id="content">{body}</main>
<footer class="cr-footer"><p><a href="/">Coupon World</a> · <a href="/phones/">Phones</a> · <a href="/accessories/">Accessories</a> · <a href="/tvs/">TVs</a> · <a href="/guides/about-coupon-world/">About &amp; affiliate disclosure</a></p>
<p>Manufacturer-source research for India. Confirm the exact model, availability, current price and warranty at the retailer. No commissioned testing or product ownership is claimed.</p>
<p>As an Amazon Associate I earn from qualifying purchases.</p></footer>
{data}
</body></html>'''

def section_name(slug: str) -> str:
    """Display name for a site section slug ("tvs" -> "TVs", not "Tvs")."""
    return {"tvs": "TVs"}.get(slug, slug.title())


def schema(title: str, route: str, parent: str | None = None, faq: list[tuple[str, str]] | None = None) -> dict:
    crumbs = [{"@type":"ListItem","position":1,"name":"Home","item":SITE + "/"}]
    if parent:
        crumbs.append({"@type":"ListItem","position":2,"name":section_name(parent),"item":SITE + "/" + parent + "/"})
    crumbs.append({"@type":"ListItem","position":len(crumbs)+1,"name":title,"item":SITE+route})
    graph = [
        {"@type":"WebPage","name":title,"url":SITE+route},
        {"@type":"BreadcrumbList","itemListElement":crumbs}
    ]
    if faq:
        graph.append({"@type":"FAQPage","mainEntity":[
            {"@type":"Question","name":question,"acceptedAnswer":{"@type":"Answer","text":answer}}
            for question, answer in faq
        ]})
    return {"@context":"https://schema.org","@graph":graph}

def facts_html(item: dict, limit: int | None = None) -> str:
    fields = item["specifications"][:limit] if limit else item["specifications"]
    return "".join(
        '<div class="cr-fact"><dt>' + esc(f["label"]) + '</dt><dd>' + esc(f["value"]) +
        (' <a target="_blank" rel="noopener noreferrer" href="' +
         esc(f["source_url"]) + '">Maker source</a></dd></div>')
        for f in fields
    )

def card_html(item: dict) -> str:
    route = "/" + item["category"] + "/" + item["slug"] + "/"
    searchable = " ".join([item["brand"], item["model"], item["product_type"]] +
                          [str(f["label"]) + " " + str(f["value"]) for f in item["specifications"]])
    return f'''<article class="cr-card" data-model="{esc(item["slug"])}"
data-brand="{esc(item["brand"])}" data-type="{esc(item["product_type"])}"
data-search="{esc(searchable.lower())}">
<div class="cr-card-head"><span class="cr-tag">{esc(item["product_type"])}</span>
<span class="cr-check">Manufacturer source</span></div>
<h3><a href="{esc(route)}">{esc(item["model"])}</a></h3>
<p class="cr-muted">{esc(item["brand"])} · Checked {esc(item["reviewed_at"])}{(" · Model " + esc(item["manufacturer_model_code"])) if item.get("manufacturer_model_code") else ""}</p>
<dl class="cr-facts">{facts_html(item, 3)}</dl>
<div class="cr-card-foot"><a href="{esc(route)}">View full details</a>
<label class="cr-compare-label"><input type="checkbox" data-compare="{esc(item["slug"])}"> Compare</label></div>
<a class="cr-source-button" href="{esc(item["source_url"])}" target="_blank" rel="noopener noreferrer">Open official source ↗</a>
</article>'''

def hub_html(category: str, meta: dict, items: list[dict]) -> str:
    title = meta["title"]
    route = "/" + category + "/"
    brands = sorted({r["brand"] for r in items})
    types = sorted({r["product_type"] for r in items})
    options = lambda values: "".join('<option value="' + esc(x) + '">' + esc(x) + "</option>" for x in values)
    checks = "".join("<li>" + esc(x) + "</li>" for x in meta["buyer_checks"])
    other = "tvs" if category == "accessories" else "accessories"
    data = json.dumps({"category":category,"records":items}, ensure_ascii=False).replace("<", "\\u003c").replace("&", "\\u0026")
    tv_guide = """
<section class="cr-guidance" aria-labelledby="tv-choose-title">
<h2 id="tv-choose-title">How to choose a TV in India</h2>
<p>Start with your room, viewing distance and budget. Screen size alone does not decide picture quality, and there is no single best size for every room.</p>
<h3>Compare size and budget without guessing</h3>
<p>Check the exact screen-size variant and model code before comparing prices. Our 52-TV list is a research catalogue, not a live price list. We do not currently have enough verified, current offers to publish a reliable “best TV under ₹30,000” or “best TV under ₹50,000” ranking. <a href="/tvs/">Browse the 52-TV list</a> and confirm today's checkout price and stock with the retailer.</p>
<h3>QLED, OLED and Mini-LED are different display approaches</h3>
<p>Check the exact model's panel or backlight source and look for comparable independent brightness, contrast, reflection and viewing-angle tests. A technology label by itself does not prove which TV will look best in your room. Product-specific test evidence is not available for all models in our catalogue.</p>
<h3>For PS5, Xbox and gaming PCs</h3>
<p>Verify native refresh rate, HDMI capabilities, VRR and ALLM for the exact regional model. ALLM alone does not establish 120Hz or VRR; a “120Hz” gaming mode may use a different signal or resolution. Our source-reviewed records do not yet support a “best gaming TV” ranking.</p>
<h3>What our TV pages call a review</h3>
<p>These pages currently provide manufacturer-sourced specifications and buying cautions, not hands-on or lab-tested reviews. We do not assign star ratings or “best” labels without comparable test evidence. Check each fact at its linked manufacturer source.</p>
</section>""" if category == "tvs" else ""
    accessory_guide = """
<section class="cr-accessory-guide" aria-labelledby="accessory-guide-title">
<div><p class="cr-eyebrow">START HERE · INDIA BUYING RESEARCH</p><h2 id="accessory-guide-title">Choose by the job, then verify the exact model.</h2><p>There is no universal “best accessory”. Your phone, laptop, listening habits and travel rules decide what matters. This page makes the important checks visible before you click to a retailer.</p><p class="cr-muted"><strong>Every fact card links to the original manufacturer page.</strong> We keep unknown price, stock and independent testing clearly labelled.</p></div>
<div class="cr-accessory-guide-grid">
<a href="#cr-type"><strong>Chargers</strong><span>USB-C, PD/PPS, wattage, cable-in-box and device protocol.</span><b>Check charging fit</b></a>
<a href="#cr-type"><strong>Earbuds</strong><span>Fit, codecs, ANC claims, mic use and earbud-versus-case battery.</span><b>Check daily use</b></a>
<a href="#cr-type"><strong>Power banks</strong><span>Output protocol, usable energy, ports, recharge input and airline limits.</span><b>Check travel fit</b></a>
</div>
</section>
<section class="cr-start-panel" aria-labelledby="cr-start-title">
<div><p class="cr-eyebrow">A SIMPLE DECISION FLOW</p><h2 id="cr-start-title">Four checks before checkout</h2></div>
<ol class="cr-step-list">
<li><strong>Identify the device</strong><span>Phone, tablet, laptop, earbuds or console—and the exact model.</span></li>
<li><strong>Match the standard</strong><span>USB PD/PPS, codec, connector, IP rating or output protocol.</span></li>
<li><strong>Check what is included</strong><span>Cable, case, charger, region, warranty and compatibility are not interchangeable.</span></li>
<li><strong>Verify today’s offer</strong><span>Open the maker source, then confirm retailer price, seller, stock and delivery.</span></li>
</ol>
</section>""" if category == "accessories" else ""
    body = f'''<p class="cr-crumb"><a href="/">Home</a> / {esc(title)}</p>
<section class="cr-hero"><p class="cr-eyebrow">India · evidence-first research</p>
<h1>{esc(title)}, with the sources visible.</h1>
<p>{esc(meta["description"])}</p>
<div class="cr-stat-row" aria-label="Research coverage">
<span><strong>{len(items)}</strong><small>models reviewed</small></span>
<span><strong>{sum(len(r["specifications"]) for r in items)}</strong><small>maker facts</small></span>
<span><strong>{len(brands)}</strong><small>manufacturers</small></span>
</div>
<div class="cr-actions"><a class="cr-primary" href="#cr-explore-title">{'Browse accessories' if category == 'accessories' else 'Browse televisions'}</a>
<a href="/{other}/">Explore {'televisions' if other == 'tvs' else 'mobile accessories'}</a>
<a href="/guides/about-coupon-world/">How our evidence works</a></div></section>
{accessory_guide}
<section aria-labelledby="cr-explore-title"><h2 id="cr-explore-title">Explore the source-reviewed catalogue</h2>
<p class="cr-section-intro">Use search and filters to narrow the list. Each card shows a small preview; open the full page for every documented fact, its maker link, compatibility caution and what remains unknown.</p>
<p>Filter by manufacturer or product type, then compare up to three <strong>same-type</strong> models side by side. Start with the facts relevant to your phone, laptop, console or listening habits and follow the linked source before buying.</p>
<form class="cr-filters" id="cr-filters" role="search">
<label>Search features or models <input type="search" id="cr-query" placeholder="Brand, model or documented feature" autocomplete="off"></label>
<label>Manufacturer <select id="cr-brand"><option value="">All brands</option>{options(brands)}</select></label>
<label>Type <select id="cr-type"><option value="">All types</option>{options(types)}</select></label>
<button type="reset" id="cr-reset">Clear</button></form>
<p id="cr-status" role="status">{len(items)} researched models shown.</p>
<div class="cr-grid" id="cr-grid">{''.join(card_html(item) for item in items)}</div>
<p id="cr-no-results" hidden>No matching researched models. Try another brand or feature; no product or price is invented to fill gaps.</p>
</section>
<section class="cr-comparison" id="cr-comparison" hidden aria-labelledby="cr-compare-title"><h2 id="cr-compare-title">Compare manufacturer-documented facts</h2><p id="cr-comparison-status" role="status"></p><div class="cr-scroll" id="cr-comparison-table"></div><button type="button" id="cr-clear-compare">Clear comparison</button></section>
<section class="cr-guidance"><h2>What to verify before buying</h2><ul>{checks}</ul>
<p>Evidence shown here comes from original maker pages. Missing independent testing, compatibility, price or stock stays <strong>unknown</strong>. These cards are for research only; a model is not added to our buying recommendations until its exact listing and evidence have been checked.</p></section>
{('<section class="cr-faq" aria-labelledby="cr-faq-title"><h2 id="cr-faq-title">Accessory buying questions</h2><details open><summary>Is a higher-watt charger always faster?</summary><p>No. The device negotiates power and may accept less than the charger’s maximum. Match the phone’s supported USB PD/PPS or maker protocol.</p></details><details><summary>Does a power bank’s mAh equal the charge my phone receives?</summary><p>No. mAh is measured at the internal cell voltage; conversion losses and output voltage mean delivered energy is lower.</p></details><details><summary>Does an IP rating on earbuds cover the case?</summary><p>Not automatically. Check the maker’s wording for the earbuds and charging case separately.</p></details><details><summary>Why are price and stock not shown here?</summary><p>This is a manufacturer-source research catalogue. Retail price, seller, stock and delivery change by variant and pincode, so verify them at checkout.</p></details></section>' if category == "accessories" else '')}{tv_guide}'''
    script = (f'<script type="application/json" id="cr-payload">{data}</script>'
              '<script defer src="/assets/category-research.js"></script>')
    faq = [
        ("Is a higher-watt charger always faster?", "No. The device negotiates power and may accept less than the charger's maximum. Match the phone's supported USB PD/PPS or maker protocol."),
        ("Does a power bank's mAh equal the charge a phone receives?", "No. mAh is measured at the internal cell voltage; conversion losses and output voltage mean delivered energy is lower."),
        ("Does an IP rating on earbuds cover the case?", "Not automatically. Check the maker's wording for the earbuds and charging case separately."),
        ("Why are price and stock not shown here?", "This is a manufacturer-source research catalogue. Retail price, seller, stock and delivery change by variant and pincode, so verify them at checkout.")
    ] if category == "accessories" else None
    return doc(title, meta["description"], route, body, schema(title, route, faq=faq), script)


TYPE_CHECKS = {
    "Earbuds": ("Check which codecs your phone supports (AAC, LDAC, LHDC); a codec the phone lacks falls back to SBC.",
                "Earbud water resistance (IP rating) usually does not cover the charging case.",
                "Noise-cancellation and battery figures are the maker's test conditions; real use with ANC on is shorter."),
    "Chargers": ("Match the charging standard to your phone (USB PD, PPS or the phone maker's own fast-charge protocol); on a different standard most phones charge slower.",
                 "Check whether a USB-C to USB-C cable is in the box; older phones may need a different cable.",
                 "Rated wattage is the maximum; phones step the power down as the battery fills."),
    "Power banks": ("Advertised mAh is measured at the cell voltage; the energy you get out at 5 V is noticeably lower.",
                    "Airlines limit power banks by their Wh rating and allow them only in cabin baggage; check your airline's current rule before flying.",
                    "Match the output protocol (USB PD, Quick Charge) to your phone to get the advertised fast charging."),
    "Televisions": ("Measure the viewing distance and wall width first; see the TV size calculator.",
                    "For PS5 or Xbox at 4K 120 Hz you need native 120 Hz and an HDMI 2.1 input; check both on the maker page.",
                    "Count HDMI ports for a set-top box, soundbar (eARC) and console."),
}


def answer_html(item: dict) -> str:
    def lower_label(label: str) -> str:
        # Keep acronyms such as "USB PD / PPS" or "HDR" as written.
        # Proper names such as "Bluetooth" keep their capital letter.
        if label[:2].isupper() or label.split(" ")[0] in {"Bluetooth", "Wi-Fi", "Dolby"}:
            return label
        return label[:1].lower() + label[1:]
    def inline_value(value: str) -> str:
        # Mid-sentence, common words such as "Up to" or "Sold separately"
        # should not keep a capital letter; numbers and names stay as written.
        first = value.split(" ", 1)[0]
        if first in {"Up", "Sold", "Wall", "Included", "Not"}:
            return value[:1].lower() + value[1:]
        return value
    facts = [f"{lower_label(spec['label'])}: {inline_value(spec['value'])}" for spec in item["specifications"][:4]]
    listed = "; ".join(facts)
    kind = item["product_type"].lower().rstrip("s")
    article = "an" if kind[:1] in "aeiou" else "a"
    what = "a pair of wireless earbuds" if kind == "earbud" else f"{article} {kind}"
    return (f'<p class="cr-answer"><strong>Short answer:</strong> the {esc(item["model"])} is '
            f'{esc(what)} from {esc(item["brand"])}. Its maker lists {esc(listed)}. '
            'Today\'s price and stock are not shown here; check them at the retailer.</p>')


def checks_html(item: dict) -> str:
    checks = TYPE_CHECKS.get(item["product_type"])
    if not checks:
        return ""
    return "<section><h2>Before you buy</h2><ul>" + "".join("<li>" + esc(c) + "</li>" for c in checks) + "</ul></section>"

def product_html(item: dict) -> str:
    route = "/" + item["category"] + "/" + item["slug"] + "/"
    title = item["model"]
    unknowns = "".join("<li>" + esc(x) + "</li>" for x in item["unknowns"])
    body = f'''<p class="cr-crumb"><a href="/">Home</a> / <a href="/{esc(item["category"])}/">{esc(section_name(item["category"]))}</a> / {esc(title)}</p>
<article class="cr-detail"><p class="cr-eyebrow">{esc(item["product_type"])} · India manufacturer research</p>
<h1>{esc(title)}</h1>
{answer_html(item)}
<p class="cr-lead">Documented specifications, source links, buying considerations and unknowns. This is not a lab-tested review or verified current retailer offer.</p>
<div class="cr-meta"><span>Manufacturer: {esc(item["brand"])}</span>
<span>Source checked: {esc(item["reviewed_at"])}</span>
<span>Evidence: manufacturer-linked model facts</span></div>
<h2>Specifications and evidence</h2>
<dl class="cr-detail-facts">{facts_html(item)}</dl>
<p><a class="cr-primary" href="{esc(item["source_url"])}" target="_blank" rel="noopener noreferrer">Open original manufacturer specifications</a></p>
<section><h2>What these facts mean</h2><p>{esc(item["decision_note"])}</p>
<p><strong>Compatibility / exact-variant caution:</strong> {esc(item["compatibility_caution"])}</p></section>
{checks_html(item)}
<section><h2>Not yet verified</h2><ul>{unknowns}</ul>
<p>Current price, retailer inventory, cashback, exact cable/console/device compatibility and third-party performance claims are not assumed here; check them with the retailer or maker.</p></section>
<section><h2>Continue researching</h2><p><a href="/{esc(item["category"])}/">Compare more {esc(item["category"])}</a>
 · <a href="/phones/">Explore the existing smartphone research</a>
 · <a href="/guides/about-coupon-world/">Read our disclosure</a></p></section>
</article>'''
    return doc(title + " specs India", title +
               ": maker-listed specifications, limits and open questions for India. No live price or untested claims.",
               route, body, schema(title, route, item["category"]))

def publish_category_research_pages(destination: Path) -> list[str]:
    payload = load_checked_records()
    names = []
    for category in CATEGORIES:
        items = sorted((r for r in payload["records"] if r["category"] == category),
                       key=lambda x: x["model"].casefold())
        meta = payload["categories"][category]
        hub_path = destination / category
        hub_path.mkdir(parents=True, exist_ok=True)
        (hub_path / "index.html").write_text(hub_html(category, meta, items), encoding="utf-8")
        names.append(SITE + "/" + category + "/")
        for item in items:
            page = hub_path / item["slug"]
            page.mkdir(parents=True, exist_ok=True)
            (page / "index.html").write_text(product_html(item), encoding="utf-8")
            names.append(SITE + "/" + category + "/" + item["slug"] + "/")

    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    sitemap = destination / "sitemap.xml"
    tree = ET.parse(sitemap)
    root = tree.getroot()
    existing = {str(e.text) for e in root.findall(f"{{{ns}}}url/{{{ns}}}loc")}
    for url in names:
        if url in existing:
            raise ValueError("Duplicate sitemap URL " + url)
        entry = ET.SubElement(root, f"{{{ns}}}url")
        ET.SubElement(entry, f"{{{ns}}}loc").text = url
        if url.rstrip("/").split("/")[-1] not in CATEGORIES:
            ET.SubElement(entry, f"{{{ns}}}lastmod").text = payload["reviewed_at"]
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    print(f"accessories and TVs: {len(payload['records'])} research pages, 2 hubs")
    return names

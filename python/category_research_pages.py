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

from python.product_artwork import EARBUD_ART, TV_ART, artwork_figure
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
    # Accessory pages get the same caution once, from the site-wide footer.
    caveat = "" if route.startswith("/accessories/") else (
        "<p>Manufacturer-source research for India. Confirm the exact model, availability, current price and warranty at the retailer. "
        "No commissioned testing or product ownership is claimed.</p>\n")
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
<link rel="stylesheet" href="/assets/category-research.css?v=accessory-desk-20261205">
<link rel="stylesheet" href="/assets/cw-spec-sheet.css?v=20261228">
<script type="application/ld+json">{schema_txt}</script>
</head><body class="category-research">
<a class="cr-skip" href="#content">Skip to content</a>
{nav()}
<main class="cr-shell" id="content">{body}</main>
<footer class="cr-footer"><p><a href="/">Coupon World</a> · <a href="/phones/">Phones</a> · <a href="/accessories/">Accessories</a> · <a href="/tvs/">TVs</a> · <a href="/guides/about-coupon-world/">About &amp; affiliate disclosure</a></p>
{caveat}<p>As an Amazon Associate I earn from qualifying purchases.</p></footer>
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


def catalogue_art(item: dict) -> str:
    if item["category"] == "tvs":
        return artwork_figure(TV_ART, "cr-product-art")
    path = {
        "earbuds": EARBUD_ART,
        "chargers": "/assets/accessory-artwork/original-generic-charger.svg",
        "power banks": "/assets/accessory-artwork/original-generic-power-bank.svg",
    }.get(item["product_type"].casefold())
    if path:
        return artwork_figure(path, "cr-product-art")
    return ""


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
{catalogue_art(item)}
<p class="cr-muted">{esc(item["brand"])} · Checked {esc(item["reviewed_at"])}{(" · Model " + esc(item["manufacturer_model_code"])) if item.get("manufacturer_model_code") else ""}</p>
<dl class="cr-facts">{facts_html(item, 3)}</dl>
<div class="cr-card-foot"><a href="{esc(route)}">View full details</a>
<label class="cr-compare-label"><input type="checkbox" data-compare="{esc(item["slug"])}"> Compare</label></div>
<a class="cr-source-button" href="{esc(item["source_url"])}" target="_blank" rel="noopener noreferrer">Open official source ↗</a>
</article>'''

def power_comparison():
    return """<section class="cr-guidance" aria-labelledby="accessory-quick-compare">
<h2 id="accessory-quick-compare">Quick comparison: chargers and a power bank</h2>
<p>Match the charging mode to your phone. A power bank is for travel; a wall adapter does not store energy.</p>
<div class="cr-scroll"><table><thead><tr><th scope="col">Model</th><th scope="col">Output and compatibility</th><th scope="col">Cable</th></tr></thead><tbody>
<tr><th scope="row"><a href="/accessories/apple-20w-usb-c-adapter/">Apple 20 W USB-C adapter</a></th><td>20 W USB-C wall adapter; Apple documents fast charging for iPhone 8 and later.</td><td>Sold separately</td></tr>
<tr><th scope="row"><a href="/accessories/samsung-ep-t2510-25w/">Samsung EP-T2510</a></th><td>25 W USB PD 3.0 PPS wall adapter</td><td>Not included for this model</td></tr>
<tr><th scope="row"><a href="/accessories/xiaomi-power-bank-4i-20000-33w/">Xiaomi 4i PB2030IN</a></th><td>Up to 33 W; 20,000 mAh / 74 Wh. Confirm the mode and port for your phone.</td><td>Check the retailer’s box list</td></tr>
</tbody></table></div></section>"""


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
<section class="ax-study" id="accessory-study" aria-labelledby="accessory-guide-title">
<p class="cr-eyebrow">THE ACCESSORY DESK · INDIA</p>
<h2 id="accessory-guide-title">Three purchases. Three different decisions.</h2>
<p>Start with the device you own, not the number printed largest on the box. Each card opens a buying brief with examples, trade-offs and original sources.</p>
<div class="ax-tiles">
<a href="#charger-guide"><span class="ax-glyph" aria-hidden="true">01 / POWER</span><strong>Chargers</strong><span>Match the phone, adapter and cable before chasing watts.</span><b>Check charging fit <span aria-hidden="true">↗</span></b></a>
<a href="#earbud-guide"><span class="ax-glyph" aria-hidden="true">02 / AUDIO</span><strong>Earbuds</strong><span>Compare battery with ANC on, and check what works on your phone.</span><b>Check daily use <span aria-hidden="true">↗</span></b></a>
<a href="#power-bank-guide"><span class="ax-glyph" aria-hidden="true">03 / TRAVEL</span><strong>Power banks</strong><span>Compare watt-hours, port limits and baggage rules.</span><b>Check travel fit <span aria-hidden="true">↗</span></b></a>
</div>
</section>
<div class="ax-briefs">
<section class="ax-brief" id="charger-guide" aria-labelledby="charger-title">
<p class="cr-eyebrow">01 / CHARGERS &amp; CABLES</p>
<h2 id="charger-title">When a 45 W charger is no upgrade</h2>
<p>A USB-C plug can fit without delivering the fastest charge. For that, the <strong>device, adapter and cable</strong> must support the same charging mode. If you keep the same phone, check its supported input before replacing a working adapter.</p>
<div class="ax-matrix">
<div><h3>iPhone</h3><p>Look up the exact generation and connector before buying. Apple’s 20 W adapter is one documented option, but not a promise of peak speed for every iPhone. The adapter does not include a cable.</p><a href="/accessories/apple-20w-usb-c-adapter/">Apple 20 W details</a> · <a href="https://support.apple.com/en-in/102574">Apple charging by model</a></div>
<div><h3>Galaxy</h3><p>Samsung’s EP-T2510 is a 25 W PD 3.0 PPS unit without a cable. Buy a 45 W setup only if your Galaxy supports it; Samsung specifies a suitable 5 A cable for its documented 45 W setup.</p><a href="/accessories/samsung-ep-t2510-25w/">Samsung 25 W details</a> · <a href="https://www.samsung.com/in/support/mobile-devices/enable-fast-charging-and-fast-wireless-charging-samsung-galaxy/">Samsung setup guide</a></div>
<div><h3>Pixel or shared desk</h3><p>Google lists PPS adapters rated 30 W or more and other USB PD adapters rated 15 W or more as charging options. That is not the peak rate of every Pixel. For a laptop and phone together, check the output available to each port when both are used.</p><a href="https://support.google.com/pixelphone/answer/7106961?hl=en-in">Google Pixel charging help</a></div>
</div>
<p class="ax-insight"><strong>Easy mistake:</strong> A cable’s charging rating does not tell you its data speed or video support. If you also need a monitor or fast file transfers, check those capabilities separately. For an India-market adapter, check the exact model and its BIS registration. <a href="https://www.usb.org/cable_connector">USB-IF cable guidance</a> · <a href="https://www.bis.gov.in/product-certification/products-under-compulsory-certification/scheme-ii-registration-scheme/?lang=en">BIS product scope</a></p>
</section>
<section class="ax-brief" id="earbud-guide" aria-labelledby="earbud-title">
<p class="cr-eyebrow">02 / EARBUDS</p>
<h2 id="earbud-title">Compare the commute, not the box</h2>
<div class="ax-matrix">
<div><h3>Commutes</h3><p>Compare continuous earbud playback <strong>with ANC on</strong>, not total runtime with the case. Compare battery claims only under similar codec, volume and ANC settings.</p></div>
<div><h3>Calls</h3><p>ANC mainly describes what you hear. If noisy calls matter, look for comparable mic recordings in traffic or wind. More mics or a higher ANC number do not establish clearer calls.</p></div>
<div><h3>Workout &amp; everyday</h3><p>Check tip sizes, exact device/app and codec support, and the separate water-resistance wording for the buds and case. Confirm the retailer’s return policy before buying for fit.</p></div>
</div>
<p class="ax-insight"><strong>Read the claim correctly:</strong> OnePlus documents up to 49 dB ANC for Buds 3. That is a manufacturer maximum, not an independent score or a promise of uniform noise reduction. <a href="/accessories/oneplus-buds-3/">Buds 3 details</a> · <a href="https://www.oneplus.in/oneplus-buds-3/specs">OnePlus India specifications</a></p>
<div class="ax-links"><a href="/accessories/earbuds-20/">Compare 20 India-market earbuds →</a></div>
</section>
<section class="ax-brief" id="power-bank-guide" aria-labelledby="power-bank-title">
<p class="cr-eyebrow">03 / POWER BANKS &amp; TRAVEL</p>
<h2 id="power-bank-title">Shop in watt-hours, not phone charges</h2>
<div class="ax-matrix">
<div><h3>Carry every day</h3><p>Compare weight and dimensions before adding capacity. Look for the recharge input rating too: a high output rating does not tell you how quickly the bank itself refills.</p></div>
<div><h3>Charge two devices</h3><p>Check the maker’s simultaneous-use output. The maximum on one port is not automatically available on both, and a compatible charging protocol still matters.</p></div>
<div><h3>Fly with it</h3><p>Read the printed Wh rating, protect the terminals, and check your airline’s current carriage and in-flight rules. Keep power banks in carry-on, not checked luggage. <a href="https://www.iata.org/batteries">IATA passenger guidance</a></p></div>
</div>
<div class="ax-calculator">
<div><h3>Convert a cell label to Wh</h3><p>Wh = mAh × nominal cell voltage ÷ 1,000. The estimate is stored energy, not energy delivered to your phone. Use the printed Wh label for travel.</p><p><a href="/accessories/xiaomi-power-bank-4i-20000-33w/">Xiaomi 4i details</a>: Xiaomi lists <strong>74 Wh</strong> for the 20,000 mAh model. <a href="https://www.mi.com/in/product/xiaomi-power-bank-4i-20000mah-33w-sonic-charge/specs/">Xiaomi specifications</a></p></div>
<form id="ax-wh-form" hidden aria-label="Power bank watt-hour calculator">
<label for="ax-mah">Cell capacity (mAh)</label><input id="ax-mah" type="number" min="1" max="1000000" step="1" value="20000" required>
<label for="ax-volts">Nominal cell voltage (V)</label><input id="ax-volts" type="number" min="0.1" max="100" step="0.01" value="3.7" required>
<button type="submit">Calculate Wh</button><output id="ax-wh-result" for="ax-mah ax-volts" aria-live="polite">74 Wh</output>
</form>
</div>
</section>
</div>
<section class="cr-start-panel" aria-labelledby="cr-start-title">
<div><p class="cr-eyebrow">BEFORE YOU PAY</p><h2 id="cr-start-title">Four checks before checkout</h2></div>
<ol class="cr-step-list">
<li><strong>Identify your device</strong><span>Use its full model name and exact connector.</span></li>
<li><strong>Match the standard</strong><span>Look at the protocol, supported profiles or feature conditions.</span></li>
<li><strong>Check the box</strong><span>Confirm the cable, tip sizes, warranty and India SKU.</span></li>
<li><strong>Open the exact listing</strong><span>Confirm seller, available variant, returns and delivered price for your PIN.</span></li>
</ol>
</section>
""" if category == "accessories" else ""
    hero_class = "cr-hero ax-hero" if category == "accessories" else "cr-hero"
    hero_heading = "Which charger, earbuds or power bank should you buy?" if category == "accessories" else esc(title) + ", with the sources visible."
    hero_art = """<div class="ax-art" aria-hidden="true"><svg viewBox="0 0 320 236" fill="none" focusable="false">
<rect x="22" y="21" width="276" height="194" rx="25" stroke="#456762"/><path d="M94 21v194M160 21v194M226 21v194M22 85h276M22 150h276" stroke="#3a5b56"/>
<rect x="47" y="89" width="64" height="68" rx="16" fill="#a1f4cb"/><path d="M68 89V72m23 17V72m-21 54h17" stroke="#a1f4cb" stroke-width="6" stroke-linecap="round"/><path d="M70 132h18" stroke="#193e38" stroke-width="5" stroke-linecap="round"/>
<path d="M139 124c-12-1-17-8-17-17 0-10 8-18 18-18 9 0 15 7 15 15v41a7 7 0 0 1-14 0v-21m38 0c12-1 17-8 17-17 0-10-8-18-18-18-9 0-15 7-15 15v41a7 7 0 0 0 14 0v-21" fill="#dae9ff"/>
<rect x="209" y="81" width="65" height="84" rx="15" fill="#ffdaa8"/><path d="M234 81v-5a4 4 0 0 1 4-4h9a4 4 0 0 1 4 4v5m-6 22-12 21h14l-8 18" stroke="#ffdaa8" stroke-width="5" stroke-linecap="round"/><path d="m245 103-12 21h14l-8 18" stroke="#563e2d" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
</svg></div>""" if category == "accessories" else ""
    hub_link = '<a href="#accessory-study">Start with the buying guide</a>' if category == "accessories" else f'<a href="/{other}/">Explore mobile accessories</a>'
    # Counts of our own records are no help to someone looking for a charger.
    counters = "" if category == "accessories" else f'''<div class="cr-stat-row" aria-label="Research coverage">
<span><strong>{len(items)}</strong><small>models reviewed</small></span>
<span><strong>{sum(len(r["specifications"]) for r in items)}</strong><small>maker facts</small></span>
<span><strong>{len(brands)}</strong><small>manufacturers</small></span>
</div>'''
    body = f'''<p class="cr-crumb"><a href="/">Home</a> / {esc(title)}</p>
<section class="{hero_class}"><div class="ax-hero-copy"><p class="cr-eyebrow">{"Chargers, earbuds and power banks · India" if category == "accessories" else "India · evidence-first research"}</p>
<h1>{hero_heading}</h1>
<p>{"Find your phone in the table below to see the charger and cable it needs. Then compare 20 earbuds, or check a power bank before you fly." if category == "accessories" else esc(meta["description"])}</p>
{counters}
<div class="cr-actions"><a class="cr-primary" href="#cr-explore-title">{'Browse accessories' if category == 'accessories' else 'Browse televisions'}</a>
{hub_link}
<a href="/guides/about-coupon-world/">How our evidence works</a></div></div>{hero_art}</section>
{accessory_guide}
{power_comparison() if category == "accessories" else ""}
<section aria-labelledby="cr-explore-title"><h2 id="cr-explore-title">{"Chargers, earbuds and power banks we have checked" if category == "accessories" else "TVs we have checked"}</h2>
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
              '<script defer src="/assets/category-research.js?v=accessory-desk-20261205"></script>')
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
{catalogue_art(item)}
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

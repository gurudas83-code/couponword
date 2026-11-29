#!/usr/bin/env python3
"""Publish the 20-TV / 20-earbuds workbook as dated, evidence-labelled research.

This is a projection into the existing static Pages artifact, NOT another
shopping engine. No live offer, availability, SKU identity or performance
ranking can be inferred from an editorial workbook or retailer search URL.
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from python.category_research_pages import esc, doc, schema, SITE

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "india_tv_earbuds_40_catalogue.json"
ROUTES = {
    "tvs": ("india-20", "20 TVs to research in India", "Televisions"),
    "accessories": ("earbuds-20", "20 wireless earbuds to research in India", "Earbuds"),
}
HOSTS = {"amazon": ("amazon.in", "amzn.in"),
         "flipkart": ("flipkart.com",), "croma": ("croma.com",)}

OBSERVATION_ASSETS = '<link rel="stylesheet" href="/assets/retailer-observations.css?v=shopper-ux-20261118">' \
    '<script defer src="/assets/retailer-observations.js?v=shopper-ux-20261118"></script>'

def observation_control(item):
    return '<div class="api-price-observations"><button type="button" data-price-observations="' + \
        esc(item["id"]) + '" aria-expanded="false">View saved price &amp; stock checks</button>' \
        '<div data-api-price-panel hidden aria-live="polite"></div></div>'

def clean_url(url):
    return str(url or "").strip()

def load_catalogue():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    if data.get("mode") != "DATED_RESEARCH_ONLY_NO_LIVE_OFFERS":
        raise ValueError("Untrusted workbook catalogue mode")
    items = data.get("records", [])
    if len(items) != 40 or len({x.get("id") for x in items}) != 40:
        raise ValueError("Exactly 40 unique records required")
    if sum(x.get("category") == "tvs" for x in items) != 20 or \
       sum(x.get("category") == "accessories" for x in items) != 20:
        raise ValueError("Exactly twenty per category required")
    for x in items:
        if x.get("product_status") != "RESEARCH_ONLY" or x.get("purchase_cta_eligible") is not False or \
           x.get("performance_ranking_eligible") is not False or x.get("price_ranking_weight") != 0:
            raise ValueError("Research product promoted into commerce or ranking")
        if not x.get("brand") or not x.get("model") or not x.get("evidence_caveat"):
            raise ValueError("Missing research identity or limitations")
        specs = x.get("specifications")
        if not isinstance(specs, list):
            raise ValueError("Invalid specifications")
        for spec in specs:
            if not spec.get("label") or not spec.get("value"):
                raise ValueError("Blank specification field")
        for store, info in x.get("retailers", {}).items():
            if store not in HOSTS or info.get("live_offer") is not False or info.get("checkout_eligible") is not False:
                raise ValueError("Unapproved merchant admission")
            url = clean_url(info.get("retailer_research_url"))
            parsed = urlsplit(url)
            if parsed.scheme != "https" or not any(
                parsed.hostname == host or (parsed.hostname or "").endswith("." + host)
                for host in HOSTS[store]
            ):
                raise ValueError("Invalid retailer research URL: " + store)
            price = info.get("price_inr")
            if price is not None:
                if isinstance(price, bool) or not isinstance(price, (int, float)) or price <= 0:
                    raise ValueError("Invalid dated retailer reference")
                if not info.get("checked_at") or not info.get("observation_source_url"):
                    raise ValueError("Unsubstantiated dated price reference")
    return data

def model_route(item):
    category = item["category"]
    folder = ROUTES[category][0]
    return "/" + category + "/" + folder + "/" + item["id"].lower() + "/"

def list_route(category):
    return "/" + category + "/" + ROUTES[category][0] + "/"

def research_specifications(item):
    # The quote is dated, not an official maker specification. Keep separate.
    return item["specifications"]

def retailer_link(info, retailer, category):
    exact = info.get("exact_model_link_verified") is True
    if category == "tvs" and not exact:
        return '<span class="cw-link-unverified" aria-label="Exact product link not verified">Exact product link unavailable</span>'
    label = ("Verified product on " if exact else "Search model on ") + retailer.title()
    return '<a href="' + esc(info["retailer_research_url"]) + \
        '" target="_blank" rel="noopener noreferrer nofollow" aria-label="' + esc(label) + '">' + esc(label) + '</a>'

def quote_text(info, store):
    if store == "amazon":
        # An Amazon affiliate account does not imply Creators API price rights.
        return ""
    value = info.get("price_inr")
    return "₹" + format(round(value), ",") + " · dated " + esc(info.get("checked_at")) \
        if value is not None else "Not verified"

EARBUD_LABELS = {
    "buds+case anc off (h)": ("Battery with case, ANC off", " h"),
    "buds+case anc on (h)": ("Battery with case, ANC on", " h"),
    "buds battery anc off (h)": ("Earbuds alone, ANC off", " h"),
    "claimed max anc db": ("Claimed max ANC", " dB"),
}

def display_spec(field):
    """Readable label and unit for an earbud spec; the recorded number is not changed."""
    label, value = str(field["label"]), str(field["value"])
    known = EARBUD_LABELS.get(label.casefold())
    if known and re.fullmatch(r"\d+(?:\.\d+)?", value.strip()):
        return {**field, "label": known[0], "value": value.strip() + known[1]}
    if label.casefold() == "drivers":
        value = re.sub(r"(\d)\s*\+\s*(\d)", r"\1 + \2", value)
        value = re.sub(r"(\d)mm\b", r"\1 mm", value)
    return {**field, "label": label, "value": value}

def display_name(item):
    model = str(item["model"])
    brand = str(item["brand"])
    return model if model.casefold().startswith(brand.casefold()) else brand + " " + model

def public_specs(item):
    hidden = {"unknown", "unverified", "not verified", "n/a", "none", ""}
    return [field for field in research_specifications(item)
            if str(field.get("value") or "").strip().casefold() not in hidden
            and not any(token in str(field.get("value") or "").casefold() for token in ("unknown", "unverified"))]

def dated_reference(item):
    for store in ("flipkart", "croma"):
        info = item["retailers"].get(store, {})
        if info.get("price_inr") is not None and info.get("checked_at"):
            return "₹" + format(round(info["price_inr"]), ",") + " on " + store.title() + " (" + short_date(info["checked_at"]) + ")"
    return ""

def short_date(value):
    try:
        return date.fromisoformat(str(value)[:10]).strftime("%-d %b %Y")
    except ValueError:
        return str(value)

def amazon_cta(info, model):
    url = clean_url(info.get("retailer_research_url"))
    return '<a class="cw-amazon-cta" href="' + esc(url) + '" target="_blank" rel="nofollow sponsored noopener noreferrer" aria-label="Check latest price on Amazon for ' + esc(model) + '">Check Latest Price on Amazon ↗</a>'

def accessory_retailer_choices(item):
    choices = ["<li>" + amazon_cta(item["retailers"]["amazon"], item["model"]) + "</li>"]
    for store in ("flipkart", "croma"):
        info = item["retailers"].get(store, {})
        url = clean_url(info.get("retailer_research_url"))
        if info.get("price_inr") is not None and info.get("checked_at"):
            label = "₹" + format(round(info["price_inr"]), ",") + " on " + store.title() + " · " + short_date(info["checked_at"])
        else:
            label = "Search on " + store.title()
        choices.append('<li><a class="cw-retailer-cta" href="' + esc(url) + '" target="_blank" rel="nofollow sponsored noopener noreferrer">' + esc(label) + ' ↗</a></li>')
    return "".join(choices)

def who_its_for(item):
    fields = {str(field["label"]).casefold(): str(field["value"]) for field in public_specs(item)}
    anc = fields.get("anc type / status", "").casefold()
    model = item["model"]
    if "no active anc" in anc:
        return "For everyday listeners who prefer long battery life and a simple fit without active noise cancellation."
    if "pro" in model.casefold() or "sony wf" in model.casefold() or "buds3 pro" in model.casefold():
        return "For premium listeners who want an ANC-focused feature set and are willing to verify fit, codec support and current warranty."
    if "adaptive" in anc or "dynamic" in anc or "active" in anc:
        return "For commuters and calls who want active noise control, with real-world ANC performance still needing independent testing."
    return "For buyers comparing everyday ANC earbuds by documented features, fit, battery claims and device compatibility."

def earbud_table(items):
    rows = []
    for item in items:
        fields = {str(field["label"]).casefold(): str(display_spec(field)["value"]) for field in public_specs(item)}
        def cell(*labels):
            for label in labels:
                if label.casefold() in fields:
                    return esc(fields[label.casefold()])
            return ""
        rows.append('<tr><th scope="row">' + esc(item["model"]) + '</th><td>' + esc(item["brand"]) + '</td><td>' + cell("ANC type / status", "Claimed max ANC dB") + '</td><td>' + cell("Drivers") + '</td><td>' + cell("IP rating") + '</td><td>' + esc(dated_reference(item)) + '</td></tr>')
    return '<div class="cw-table-wrap"><table class="cw-earbud-table"><caption>20-earbud specification summary; blank cells mean we don’t have that spec yet.</caption><thead><tr><th>Model</th><th>Brand</th><th>ANC / claim</th><th>Driver</th><th>IP rating</th><th>Non-Amazon dated reference</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>'

def earbud_groups(items):
    groups = [
        ("Budget wireless earbuds to research in India", items[:5], "Everyday models and lower-price candidates; no performance ranking is implied."),
        ("More ANC earbuds to research", items[5:10], "Use dated Flipkart/Croma references only where shown; Amazon prices are not shown here."),
        ("Mid-range ANC earbuds to compare", items[10:15], "Compare ANC type, codec, fit and battery claims before considering price."),
        ("Premium and flagship earbuds to research", items[15:], "Premium positioning is editorial grouping, not a verified best-buy or value ranking."),
    ]
    return '<div class="cw-earbud-groups" id="cr-grid">' + "".join('<section class="cw-earbud-group"><h2>' + esc(title) + '</h2><p class="cw-group-note">' + esc(note) + '</p><div class="cr-grid">' + "".join(card(item) for item in group) + '</div></section>' for title, group, note in groups) + '</div>'

def earbuds_schema(items, route):
    item_list = {
        "@type": "ItemList", "name": "20 wireless earbuds research shortlist in India",
        "itemListOrder": "https://schema.org/ItemListOrderAscending", "numberOfItems": len(items),
        "itemListElement": [{"@type": "ListItem", "position": position, "name": item["model"],
                              "url": SITE + model_route(item)} for position, item in enumerate(items, 1)]
    }
    questions = [
        ("What does ANC mean in wireless earbuds?", "ANC means active noise cancellation: microphones and signal processing reduce surrounding sound. Claimed decibel figures are not the same as independent test results."),
        ("Which earbuds should I choose for an Android phone in India?", "Start with fit, codec support, multipoint needs and warranty for your phone. Check the exact model page because Bluetooth and codec support can vary by device and region."),
        ("Are higher ANC decibel claims always better?", "No. ANC comfort and effectiveness depend on the ear tip seal, noise type, tuning and testing method. Treat brand dB claims as documented specifications, not a universal performance ranking."),
        ("How should I check wireless-earbud warranty in India?", "Confirm the exact model, seller, invoice, warranty period and service route on the manufacturer and retailer pages before paying. Dated references on this page do not guarantee current stock or warranty terms."),
    ]
    faq = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": answer}} for question, answer in questions]}
    return {"@context": "https://schema.org", "@graph": [item_list, faq]}

def research_visual(item):
    """Original CSS/SVG-style television illustration, never a model photograph."""
    if item.get("category") != "tvs":
        return ""
    import hashlib
    import re
    # Keep the TV object stable; vary only its surrounding background. 50 deterministic
    # palettes give every catalogue card a distinct visual without implying a real SKU photo.
    palette = []
    for i in range(50):
        hue = (i * 137.5) % 360
        palette.append((f"hsl({hue:.1f} 56% 92%)", f"hsl({(hue + 34) % 360:.1f} 66% 78%)"))
    ordinal = re.search(r"(\d+)$", str(item.get("id", "")))
    palette_index = (int(ordinal.group(1)) - 1) % len(palette) if ordinal else int(hashlib.sha256(item["id"].encode()).hexdigest()[:2], 16) % len(palette)
    bg_a, bg_b = palette[palette_index]
    return (
        '<div class="cw-tv-visual" role="img" aria-label="Illustrative television graphic, not an exact product photo" '
        'style="--cw-tv-bg-a:' + bg_a + ';--cw-tv-bg-b:' + bg_b + '">'
        '<div class="cw-tv-bezel"><div class="cw-tv-screen"><span class="cw-tv-glow"></span>'
        '<span class="cw-tv-landscape"></span></div></div>'
        '<div class="cw-tv-foot"></div><span class="cw-tv-visual-caption">AI-generated image · not an exact product photo</span></div>'
    )

TV_VISUAL_CSS = """<style>
.cw-tv-visual{width:100%;max-width:420px;box-sizing:border-box;display:flex;align-items:center;flex-direction:column;justify-content:center;padding:18px 18px 9px;border-radius:16px;background:linear-gradient(145deg,var(--cw-tv-bg-a),var(--cw-tv-bg-b));margin:12px auto 16px}
.cw-tv-bezel{width:90%;aspect-ratio:16/9;padding:5px;border-radius:9px;background:linear-gradient(135deg,#202937,#05080d);box-shadow:0 13px 23px #192c4836,0 2px 3px #15233d40}
.cw-tv-screen{width:100%;height:100%;position:relative;overflow:hidden;border-radius:4px;background:linear-gradient(130deg,#0d1b2d 0%,#1d365e 45%,#3a5874 100%)}
.cw-tv-glow{position:absolute;inset:-30% -10%;background:radial-gradient(ellipse at 78% 23%,#ffffffaa,transparent 34%),radial-gradient(ellipse at 22% 80%,#50e4f5aa,transparent 48%);transform:rotate(-9deg)}
.cw-tv-landscape{position:absolute;left:-10%;right:-10%;bottom:-25%;height:68%;border-radius:50% 45% 0 0;background:linear-gradient(155deg,#ffffff66,#121d5eaa);transform:rotate(-11deg)}
.cw-tv-foot{width:27%;height:13px;border-bottom:4px solid #424a58;background:linear-gradient(90deg,transparent 44%,#525e6e 44%,#525e6e 56%,transparent 56%);border-radius:0 0 45% 45%}
.cw-tv-visual-caption{font-size:10px;letter-spacing:.03em;color:#596778;margin-top:8px}
@media(prefers-color-scheme:dark){.cw-tv-visual{background:linear-gradient(145deg,#252c39,#1c2431)}.cw-tv-visual-caption{color:#bdc7d7}}
</style>"""

def card(item):
    route = model_route(item)
    if item["category"] == "accessories":
        fields = [display_spec(field) for field in public_specs(item)]
        first = "".join("<dt>" + esc(field["label"]) + "</dt><dd>" + esc(field["value"]) + "</dd>" for field in fields[:5])
        return f'''<article class="cr-card cw-earbud-card" data-model="{esc(item["id"].lower())}" data-brand="{esc(item["brand"])}" data-type="{esc(item["product_type"])}" data-search="{esc((item["brand"] + " " + item["model"] + " " + " ".join(str(field["value"]) for field in fields)).casefold())}">
<div class="cr-card-head"><span class="cr-tag">{esc(item["brand"])}</span><span class="cr-check">Source-reviewed</span></div>
<h3><a href="{esc(route)}">{esc(item["model"])}</a></h3><dl class="cr-facts">{first}</dl>
<p class="cw-who"><strong>Who it’s for:</strong> {esc(who_its_for(item))}</p>
<ul class="cw-retailer-prices">{accessory_retailer_choices(item)}</ul>{observation_control(item)}
<div class="cr-card-foot"><a href="{esc(route)}">Detailed research</a><label class="cr-compare-label"><input type="checkbox" data-compare="{esc(item["id"].lower())}"> Compare</label></div></article>'''
    fields = research_specifications(item)
    summary = "; ".join(str(f["label"]) + ": " + str(f["value"]) for f in fields)
    search = " ".join((item["brand"], item["model"], summary)).casefold()
    choices = "".join(
        "<li><b>" + esc(store.title()) + ":</b> " + quote_text(item["retailers"][store], store) +
        " · " + retailer_link(item["retailers"][store], store, item["category"]) + "</li>"
        for store in ("amazon", "flipkart", "croma")
    )
    visual = research_visual(item)
    if visual:
        visual = '<a class="cw-tv-visual-link" href="#cw-retailers-' + esc(item["id"].lower()) + '" aria-label="View Amazon, Flipkart and Croma options for ' + esc(item["model"]) + '">' + visual + '</a>'
    first = "".join("<dt>" + esc(f["label"]) + "</dt><dd>" + esc(f["value"]) + "</dd>"
                    for f in fields[:3])
    return f'''<article class="cr-card" data-model="{esc(item["id"].lower())}"
data-brand="{esc(item["brand"])}" data-type="{esc(item["product_type"])}"
data-search="{esc(search)}">
<div class="cr-card-head"><span class="cr-tag">{esc(item["brand"])}</span>
<span class="cr-check">{esc(item["source_grade"])}</span></div>
{visual}\n<h3><a href="{esc(route)}">{esc(item["model"])}</a></h3>
<dl class="cr-facts">{first}</dl>
<p class="cr-muted">Prices are dated research references, not current offers.</p>
<p class="cw-store-title"><strong>Check retailer options</strong> · exact links only where verified</p>\n<ul id="cw-retailers-{esc(item["id"].lower())}" class="cw-retailer-prices">{choices}</ul>{observation_control(item)}
<div class="cr-card-foot"><a href="{esc(route)}">Detailed research</a>
<label class="cr-compare-label"><input type="checkbox" data-compare="{esc(item["id"].lower())}"> Compare</label></div></article>'''

def item_payload(item):
    # Existing category-research.js supports source-linked spec comparisons.
    return {
        "slug": item["id"].lower(), "brand":item["brand"],
        "model":item["model"], "product_type":item["product_type"],
        "specifications": [display_spec(field) for field in public_specs(item)] if item["category"] == "accessories" else research_specifications(item),
        "source_grade":item["source_grade"],
    }

def hub(category, items):
    folder,title,_=ROUTES[category]
    route = list_route(category)
    brands = sorted({x["brand"] for x in items})
    option = "".join('<option value="' + esc(x) + '">' + esc(x) + '</option>' for x in brands)
    serialized = json.dumps({"category": category, "records":[item_payload(x) for x in items]},
                            ensure_ascii=False).replace("<", "\\u003c").replace("&","\\u0026")
    is_earbuds = category == "accessories"
    listing = earbud_groups(items) if is_earbuds else '<div class="cr-grid" id="cr-grid">' + ''.join(card(x) for x in items) + '</div>'
    direct_answer = '''<section class="cw-direct-answer" aria-labelledby="cw-answer-title"><p class="cr-eyebrow">QUICK ANSWER · INDIA BUYING GUIDE</p><h2 id="cw-answer-title">Which wireless earbuds should you research first?</h2><p>For a budget starting point, OnePlus Nord Buds 3r and realme Buds T310 have the most complete everyday and ANC specs in this list. For mid-range ANC research, OnePlus Nord Buds 4 Pro, OPPO Enco Air5 Pro and OnePlus Buds 4 expose stronger documented ANC, codec or battery details. Premium candidates include Apple AirPods 4 with ANC, Samsung Galaxy Buds3 Pro and Sony WF-1000XM6; verify fit, phone compatibility, warranty and today’s retailer price before buying.</p><p class="cw-group-note">This is an evidence-led shortlist, not a performance ranking. “Best” depends on fit, device ecosystem, noise environment and independent testing.</p></section>''' if is_earbuds else ""
    comparison_table = earbud_table(items) if is_earbuds else ""
    compliance_note = '''<section class="cr-guidance"><h2>Affiliate, price and evidence note</h2><p>Amazon prices are not displayed because no authorized live Amazon India API quote is connected. Use the <strong>Check Latest Price on Amazon</strong> button to see the current retailer page; availability, payable price and delivery can change.</p><p><strong>Dated price references:</strong> Flipkart and Croma amounts are shown only where recorded. Dated price references are not current offers. Missing fields are omitted rather than guessed.</p></section>''' if is_earbuds else '''<section class="cr-guidance"><h2>Price evidence and safety</h2><p>Amazon: no authorized live-price API connected; any attributed historical Amazon quotes stay out of public price promotion. Flipkart/Croma: amounts shown are dated public references, may vary by colour, seller, region or delivery address. Missing quote means unknown—not zero or unavailable.</p><p>The order is our editorial order, not a Top 20 ranking. Price plays no part in the order, and this page doesn’t tell you which one to buy.</p></section>'''
    body=f'''<p class="cr-crumb"><a href="/">Home</a> / <a href="/{esc(category)}/">{esc(category.title())}</a> / Research shortlist</p>
<section class="cr-hero">
<p class="cr-eyebrow">India · 5 November 2026 · Dated research snapshot</p>
<h1>{esc(title)}</h1>
<p>All 20 models in one place. Check the specs, then open a store link for Amazon, Flipkart or Croma. Links marked “Verified product” go to the exact model; the others are store searches.</p>\n<p class="cw-buying-steps"><strong>How to use:</strong> Choose a model → check its specification and exact size/variant → open a verified listing or a labelled retailer search. Confirm today's price and stock at the retailer.</p>
<p><strong>Important:</strong> The reference prices are not live API quotes. No stock, exact purchase eligibility, independent sound/picture quality ranking, or retailer checkout is certified here.</p>
<p><a href="/{esc(category)}/">Return to the source-reviewed category hub</a></p>
{('<figure class="cw-licensed-tv-photo"><img src="https://c.pxhere.com/photos/af/b7/photo-156633.jpg!d" alt="Generic television in a room, CC0 public-domain editorial photograph; not one of the listed TV models" loading="lazy" decoding="async" referrerpolicy="no-referrer" width="960" height="640"><figcaption>Illustrative television photograph, not a listed model. <a href="https://pxhere.com/en/photo/156633" rel="noopener noreferrer nofollow" target="_blank">Photo source and CC0 public-domain license: PxHere</a>.</figcaption></figure><style>.cw-licensed-tv-photo{max-width:780px;margin:20px auto 24px}.cw-licensed-tv-photo img{width:100%;height:auto;max-height:360px;object-fit:cover;border-radius:18px;box-shadow:0 10px 28px #0002}.cw-licensed-tv-photo figcaption{font-size:12px;color:inherit;opacity:.82;margin-top:8px;text-align:center}</style>' if category == "tvs" else "")}
</section>
{direct_answer}
<section aria-labelledby="research-list"><h2 id="research-list">Search and compare all 20</h2>
<form class="cr-filters" id="cr-filters" role="search">
<label>Search model or specifications <input type="search" id="cr-query" placeholder="Brand, model or technical feature"></label>
<label>Brand <select id="cr-brand"><option value="">All brands</option>{option}</select></label>
<label>Type <select id="cr-type"><option value="">All types</option><option value="{esc(items[0]["product_type"])}">{esc(items[0]["product_type"])}</option></select></label>
<button type="reset">Clear</button></form>
<p id="cr-status" role="status">20 researched models shown.</p>
{TV_VISUAL_CSS if category == "tvs" else ""}\n{listing}
<p id="cr-no-results" hidden>No model in this list of 20 matches your search.</p></section>
{comparison_table}
<section class="cr-comparison" id="cr-comparison" hidden>
<h2>Compare documented product specifications</h2><p id="cr-comparison-status" role="status"></p><div class="cr-scroll" id="cr-comparison-table"></div>
<button type="button" id="cr-clear-compare">Clear comparison</button></section>
{compliance_note}'''
    script=f'<script type="application/json" id="cr-payload">{serialized}</script>' \
           '<script defer src="/assets/category-research.js"></script>' + OBSERVATION_ASSETS
    meta_title = "20 Wireless Earbuds in India: ANC & Specs" if is_earbuds else title
    meta_description = "Compare 20 wireless earbuds in India by ANC, drivers, Bluetooth, IP rating and dated retailer references. Amazon prices are not shown." if is_earbuds else "Comparison of 20 India-market televisions with dated retailer research links and source-grade disclosure."
    return doc(meta_title, meta_description, route,body,earbuds_schema(items, route) if is_earbuds else schema(title,route,category),script)

def detail(item):
    route = model_route(item)
    cat=item["category"]
    fields = "".join(
        '<div class="cr-fact"><dt>'+esc(spec["label"])+
        '</dt><dd>'+esc(spec["value"])+'</dd></div>'
        for spec in (display_spec(field) if cat == "accessories" else field for field in item["specifications"]))
    original_source=clean_url(item.get("source_url"))
    sources='<a target="_blank" rel="noopener noreferrer nofollow" href="'+esc(original_source)+'">Review recorded source</a>' \
       if urlsplit(original_source).scheme == "https" else "No product-specific source certified"
    # Editorial coverage must never be represented as an exact retailer SKU listing.
    editorial = ""
    for reference in item.get("editorial_references") or []:
        ref_url = clean_url(reference.get("url"))
        if urlsplit(ref_url).scheme != "https":
            continue
        if reference.get("source_kind") != "SERIES_LEVEL_EDITORIAL_LAUNCH_REFERENCE":
            continue
        editorial += (
            '<p class="cr-editorial-reference"><b>Additional series coverage (not a product listing):</b> '
            '<a href="' + esc(ref_url) + '" rel="noopener noreferrer nofollow" target="_blank">'
            + esc(reference.get("publisher") or "Editorial source") + ' launch article</a>. '
            'This article is not evidence of this model code, current Croma stock or a verified price.</p>'
        )
    merchant=''.join(
        '<tr><th scope="row">'+esc(s.title())+'</th><td>'+quote_text(item["retailers"][s],s)+
        '</td><td>'+retailer_link(item["retailers"][s],s,item["category"])+'</td></tr>'
        for s in ("amazon","flipkart","croma")
    )
    visual = research_visual(item)
    if visual:
        visual = '<a class="cw-tv-visual-link" href="#cw-retailer-detail" aria-label="View retailer options for ' + esc(item["model"]) + '">' + visual + '</a>'
    body=f'''<p class="cr-crumb"><a href="/">Home</a> / <a href="/{esc(cat)}/">{esc(cat.title())}</a> / <a href="{esc(list_route(cat))}">20-model shortlist</a> / {esc(item["model"])}</p>
<article class="cr-detail">
<p class="cr-eyebrow">{esc(item["brand"])} · Research-only model</p>
<h1>{esc(display_name(item))}</h1>\n{TV_VISUAL_CSS if cat == "tvs" else ""}\n{visual}
<p class="cr-lead">Specs and dated store prices we collected. We haven’t tested this product, and prices here aren’t live.</p>
<p><b>Evidence grade:</b> {esc(item["source_grade"])} · <b>Model code:</b> {esc(item.get("model_code") or "Not established")}</p>
<h2>Documented / researched specifications</h2>
<dl class="cr-detail-facts">{fields}</dl>
<p>We collected these specs from the sources linked below; not every one has been confirmed for the exact version sold in India. {sources}</p>\n{editorial}
<section id="cw-retailer-detail"><h2>Amazon, Flipkart and Croma</h2>
<p>Only links marked <strong>Verified product</strong> have an independently matched product identity. Links marked <strong>Search model</strong> are retailer searches, not exact-product buy buttons. No current stock or shipping guarantee is made.</p>
<div class="cr-scroll"><table class="cr-compare-table"><thead><tr><th>Retailer</th><th>Dated quoted reference</th><th>Research link</th></tr></thead><tbody>{merchant}</tbody></table></div></section>
{observation_control(item)}
<section><h2>Why this product may be considered</h2><p>{esc(item["buyer_use_case"] or "Model-specific suitability remains under review.")}</p></section>
<section><h2>Important gaps and buyer checks</h2><p>{esc(item["evidence_caveat"])}</p>
<ul><li>{"Confirm the precise model suffix, screen size and features" if cat == "tvs" else "Confirm the precise model suffix, earbud colour and features"}</li>
<li>Check manufacturer model page and Indian warranty before purchase</li>
<li>Verify current payable price, availability and delivery at the retailer</li>
<li>Do not infer performance winners from manufacturer specs or dated price differences</li></ul></section>
<p><a href="{esc(list_route(cat))}">Back to 20-model comparison</a></p></article>'''
    # All 40 workbook model pages stay accessible but noindex pending exact-
    # model/field review. Prevent scaling thin, unverified SEO pages.
    page=doc(display_name(item)+" research India",display_name(item)+
             " manufacturer, editorial and dated retailer references for India.",
             route,body,schema(display_name(item),route,cat),OBSERVATION_ASSETS)
    return page.replace('name="robots" content="index,follow"',
                        'name="robots" content="noindex,follow"',1)

def publish_workbook_catalogue(destination):
    data=load_catalogue()
    urls=[]
    for cat in ("tvs","accessories"):
        subset=[x for x in data["records"] if x["category"]==cat]
        folder=ROUTES[cat][0]
        folderroot=destination / cat / folder
        folderroot.mkdir(parents=True,exist_ok=True)
        (folderroot/"index.html").write_text(hub(cat,subset),encoding="utf-8")
        url=SITE+list_route(cat)
        urls.append(url)
        for item in subset:
            dst=folderroot/item["id"].lower()
            dst.mkdir(parents=True,exist_ok=True)
            (dst/"index.html").write_text(detail(item),encoding="utf-8")
        # Link the list on the existing source-reviewed hub without altering
        # its curated manufacturer-only records or its static model pages.
        oldhub=destination / cat / "index.html"
        html=oldhub.read_text(encoding="utf-8")
        insertion='<section class="cr-guidance"><h2>Expanded India research list</h2>' \
            '<p>Explore <a href="'+list_route(cat)+'">the 20-model India '+ \
            ('TV' if cat=="tvs" else 'earbuds')+ \
            ' comparison</a> with dated Amazon, Flipkart and Croma listing references. ' \
            'Not current stock or verified purchase offers.</p></section>'
        if 'Expanded India research list' not in html:
            html=html.replace("</main>",insertion+"</main>",1)
            oldhub.write_text(html,encoding="utf-8")
    ns="http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns)
    sitemap=destination/"sitemap.xml"
    tree=ET.parse(sitemap);root=tree.getroot()
    existing={str(e.text) for e in root.findall(f"{{{ns}}}url/{{{ns}}}loc")}
    # Only substantive list pages are indexable; not the 40 noindex detail
    # pages. They remain linked from each list and are live for visitors.
    for url in urls:
        # Idempotent regeneration: the collection page may already be in the sitemap
        # after a prior publish. Do not add a duplicate entry on visual-only updates.
        if url in existing:
            continue
        node=ET.SubElement(root,f"{{{ns}}}url")
        ET.SubElement(node,f"{{{ns}}}loc").text=url
    tree.write(sitemap,encoding="utf-8",xml_declaration=True)
    print("Expanded research: 20 televisions + 20 earbuds, 40 model detail routes; no buyable offers")
    return urls

if __name__=="__main__":
    print(load_catalogue()["counts"])


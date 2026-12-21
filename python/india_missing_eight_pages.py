#!/usr/bin/env python3
"""Eight source-reviewed market-demand phones beside the frozen 232-model registry.

Q2 rows are Counterpoint's estimated model-level sales shares; Q3 rows
are Omdia manufacturer shipment drivers, never a ranked Q3 sales chart.
The output is research only. No API candidate is promoted to price, offer,
verified SKU, product photograph, or the quality ranking automatically.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import quote, urlsplit
from xml.etree import ElementTree as ET

from python.category_research_pages import SITE, doc, esc, schema
from python.product_artwork import GENERIC_CAPTION
from python.new_mobile_media import url as research_art_url, publish_art

ROOT = Path(__file__).resolve().parents[1]
SOURCE_Q2 = ROOT / "data" / "india_q2_2026_reported_top5_sales_models.json"
SOURCE_Q3 = ROOT / "data" / "india_q3_2026_sales_priority_models.json"
SOURCE_CORE = ROOT / "data" / "mobile_research_catalogue.json"
HUB = "/phones/india-sales-coverage-2026/"
# Source-reviewed against vivo India on 14 Dec 2026; Counterpoint Q3 2026 India top-5 sellers.
INDEXABLE_KEYS = frozenset({"vivo|y11 5g", "vivo|y21 5g", "vivo|y31 5g"})
MODE = "EIGHT_SOURCE_REVIEWED_MARKET_ADDITIONS_NO_LIVE_OFFERS"
Q2_KEYS = ("oppo|a6x 5g", "vivo|y31 5g")
Q3_KEYS = (
    "samsung|galaxy a07 5g", "samsung|galaxy a17 5g",
    "vivo|y11 5g", "vivo|y21 5g",
    "redmi|redmi 15a 5g", "redmi|redmi a7",
)
HOSTS = {"oppo": "oppo.com", "vivo": "vivo.com", "samsung": "samsung.com", "redmi": "mi.com"}
FIELD_KEYS = {
    "soc": "chipset", "processor": "chipset",
    "display": "display_type_description",
    "refresh rate": "display_refresh_description",
    "rear camera": "rear_camera_system",
    "rear cameras": "rear_camera_system",
    "rear main camera": "rear_camera_system",
    "front camera": "front_camera_system",
    "battery": "battery_capacity_description",
    "charging": "charging_description",
    "mobile network": "network_support",
    "india manufacturer-listed configurations": "india_variant_description",
    "maker ram/storage examples": "india_variant_description",
    "maker-listed example ram/storage": "india_variant_description",
    "example ram/storage variant": "india_variant_description",
    "ram/storage variants": "india_variant_description",
    "ram/storage variant": "india_variant_description",
}

SPEC_LABELS = {
    "gpu": "GPU",
    "display_type_description": "Display",
    "display_refresh_description": "Refresh rate",
    "battery_capacity_description": "Battery",
    "charging_description": "Charging",
    "india_variant_description": "India RAM and storage",
}


def _phone_name(card: dict) -> str:
    brand, model = card["brand"], card["model"]
    return model if model.casefold().startswith(brand.casefold() + " ") else f"{brand} {model}"


def _source_ok(url: str, brand: str) -> bool:
    parts = urlsplit(url)
    host = HOSTS[brand.lower()]
    return parts.scheme == "https" and (parts.hostname == host or
             (parts.hostname or "").endswith("." + host)) and not parts.username and not parts.password


def _route(key: str) -> str:
    return HUB + re.sub(r"[^a-z0-9]+", "-", key.lower()).strip("-") + "/"


def _retailer_links(brand: str, model: str) -> list[dict]:
    name = model if model.casefold().startswith(brand.casefold() + " ") else brand + " " + model
    search = quote(name, safe="")
    # Research searches only: neither a verified India SKU nor a current offer.
    return [
        {"retailer": "amazon", "url": "https://www.amazon.in/s?k=" + search + "&tag=guru07cc-21"},
        {"retailer": "flipkart", "url": "https://www.flipkart.com/search?q=" + search},
        {"retailer": "croma", "url": "https://www.croma.com/search/?text=" + search},
    ]


def import_eight() -> dict:
    q2 = json.loads(SOURCE_Q2.read_text(encoding="utf-8"))
    q3 = json.loads(SOURCE_Q3.read_text(encoding="utf-8"))
    core = json.loads(SOURCE_CORE.read_text(encoding="utf-8"))
    primary = core.get("model_cards") or []
    if len(primary) != 232:
        raise ValueError("Core catalogue no longer has its approved 232 models")
    existing_keys = {row["model_key"] for row in primary}
    q2_rows = {row["repository_model_key"]: row for row in q2["models"]
               if row["primary_catalogue_snapshot_status"] == "MISSING"}
    q3_rows = {row["repository_model_key"]: row for row in q3["models"]
               if row["repository_snapshot_status"] == "NEW_SOURCE_REVIEWED_INTAKE_ONLY"}
    if set(q2_rows) != set(Q2_KEYS) or set(q3_rows) != set(Q3_KEYS):
        raise ValueError("The eight market intake keys changed; manual review required")
    rows, cards = [], []
    for key in Q2_KEYS + Q3_KEYS:
        market = "Counterpoint · India sales Top 5, Q2 2026" if key in q2_rows else "Omdia · India shipment coverage, Q3 2026"
        item = (q2_rows.get(key) or q3_rows.get(key))
        if key in existing_keys:
            raise ValueError("Duplicate market addition in the 232 canonical catalogue: " + key)
        brand, model = item["brand"], item["model"]
        if key != brand.lower() + "|" + model.lower():
            raise ValueError("Market model identity mismatch: " + key)
        official = item["official_spec_url"]
        if not _source_ok(official, brand):
            raise ValueError("Manufacturer host mismatch: " + key)
        report = item["source_report_url"]
        if urlsplit(report).scheme != "https":
            raise ValueError("Missing market report source: " + key)
        source_fields = item.get("verified_manufacturer_facts") or item.get("specs")
        specs = {}
        for field in source_fields:
            label = str(field.get("field") or field.get("label") or "").strip()
            value = str(field.get("value") or "").strip()
            skey = FIELD_KEYS.get(label.lower())
            if not skey or not value or skey in specs or field.get("source_url") != official:
                raise ValueError("Missing, duplicate or unreviewed manufacturer field for " + key + ": " + label)
            specs[skey] = {"value": value, "source_url": official}
        if len(specs) < 5:
            raise ValueError("Insufficient manufacturer facts: " + key)
        if item.get("price_inr") is not None or item.get("stock") is not None or item.get("performance_score") is not None:
            raise ValueError("Cannot admit market prices, stock or quality scores")
        record_key = "sales-intake|" + key
        rows.append({
            "record_key": record_key, "status": "RESEARCH_ONLY",
            "ram_gb": None, "storage_gb": None,
            "variant_text": "Manufacturer model family; exact retail configuration unverified",
            "verified_fields": [], "source_urls": [official],
        })
        cards.append({
            "model_key": key, "brand": brand, "model": model,
            "status": "RESEARCH_ONLY",
            "status_reason": "Manufacturer-linked sales/shipments research only. Exact India retail variant, current offers, stock, photographic rights and independent performance are not established.",
            "discovery_record_keys": [record_key], "frozen_variant_ids": [],
            "verified_india_variants": [],
            "specifications": specs, "missing_specifications": [],
            "available_specification_fields": list(specs),
            "source_urls": [official, report], "image_status": "PLACEHOLDER", "photo": None,
            "research_art_url": research_art_url(key), "detail_url": _route(key), "photo_rights_status": "NOT_CLEARED",
            "verified_retailer_links": [], "retailer_search_links": _retailer_links(brand, model),
            "market_intake": True, "market_reference": market, "market_report_url": report,
        })
    if len(cards) != 8 or len({row["model_key"] for row in cards}) != 8:
        raise ValueError("Eight unique market research additions required")
    return {
        "schema_version": 1, "mode": MODE, "core_model_count_unchanged": 232,
        "market_report_q2": q2["source_url"], "market_report_q3": q3["sales_evidence_url"],
        "model_cards": cards, "records": rows,
        "disclosure": "Historical market-research intake, not live inventory or quality ranking. No API price, exact India SKU or product photo has been admitted.",
    }


def _research_page(card: dict) -> str:
    from python.phone_spec_completeness_reviews import render_extra_specs
    name = _phone_name(card)
    route = _route(card["model_key"])
    variant_fields = {
        "india_variant_description", "maker_ram_storage_examples",
        "ram_storage_variant", "ram_storage_variants",
    }
    variant = next((field["value"] for key, field in card["specifications"].items()
                    if key in variant_fields), "Manufacturer-listed variant; exact retailer SKU unverified")
    image_verified = card.get("image_status") == "VERIFIED_MATCH" and bool(card.get("photo"))
    image_text = "Verified model image" if image_verified else "No cleared model photo"
    image_html = ('<img src="' + esc(card["photo"]) + '" width="540" height="430" loading="lazy" alt="' +
                  esc(name) + ' verified product image">') if image_verified else (
                  '<img src="' + esc(card["research_art_url"]) + '" width="540" height="430" loading="lazy" alt="Generic smartphone illustration; not a photo of this model">')
    # The old A6x duplicate must not show a substitute phone illustration.
    if card["model_key"] == "oppo|a6x 5g" and not image_verified:
        photo_block = '<p><a href="https://www.oppo.com/in/smartphones/series-a/a6x-5g/">See photos of the A6x 5G on OPPO India</a>.</p>'
    else:
        photo_block = image_html if image_verified else f'<figure>{image_html}<figcaption>{GENERIC_CAPTION}</figcaption></figure>'
    retailer = next((row for row in card.get("retailer_search_links", []) if row.get("retailer") == "amazon"), None)
    affiliate_html = ('<a class="cr-button" href="' + esc(retailer["url"]) +
                      '" rel="sponsored nofollow noopener noreferrer" target="_blank">Search Amazon for this model</a>'
                      if retailer else 'Affiliate link not configured')
    commerce = f'''<section class="cr-commerce" aria-labelledby="commerce-title">
<h2 id="commerce-title">Customer buying details</h2>
<dl class="cr-commerce-grid">
<div><dt>Maker-listed RAM/storage</dt><dd>{esc(variant)}</dd></div>
<div><dt>Verified image</dt><dd>{esc(image_text)}</dd></div>
<div><dt>Current price</dt><dd><strong>Current price unavailable</strong><br><small>Live authorized retailer feed required.</small></dd></div>
<div><dt>Stock status</dt><dd><strong>Not verified</strong><br><small>Stock changes by retailer and pincode.</small></dd></div>
<div><dt>Retailer search</dt><dd>{affiliate_html}<br><small>Confirm the exact listing on the retailer’s site.</small></dd></div>
<div><dt>Last checked</dt><dd><strong>Retailer price/stock: not checked</strong><br><small>Manufacturer research source reviewed; this is not a live offer timestamp.</small></dd></div>
</dl>
<p class="cr-note"><strong>Before buying:</strong> confirm RAM/storage, seller, warranty, payable price and delivery at the retailer.</p>
</section>'''
    from python.phone_graphics_evidence import display_label, short_gpu
    facts = "".join(
        '<div class="cr-fact"><dt>' + esc(SPEC_LABELS.get(key, key.replace("_", " ").title())) +
        '</dt><dd>' + esc(short_gpu(field) if key == 'gpu' else field["value"]) +
        ' · <a href="' + esc(field["source_url"]) + '" rel="noopener noreferrer" target="_blank">' + esc(display_label(field) if key == 'gpu' else 'Maker source') + '</a></dd></div>'
        for key, field in card["specifications"].items()
    )
    from python.spec_sheet import render as render_spec_sheet
    from python.phone_spec_completeness_reviews import extra_spec_entries
    sheet = render_spec_sheet([{"key": key, "label": SPEC_LABELS.get(key, key.replace("_", " ").title()),
                                "value": short_gpu(field) if key == 'gpu' else field["value"],
                                "source": field["source_url"], "source_label": display_label(field) if key == 'gpu' else 'Maker source'}
                               for key, field in card["specifications"].items()] + extra_spec_entries(card))
    searches = "".join('<li><a rel="noopener noreferrer nofollow' +
       (' sponsored' if store["retailer"] == "amazon" else "") +
       '" target="_blank" href="' + esc(store["url"]) + '">Search ' +
       esc(store["retailer"].title()) + ' for this model</a> (search only; not a verified listing)</li>'
       for store in card["retailer_search_links"])
    buyer = ""
    if card["model_key"] == 'redmi|redmi 15a 5g':
        buyer = '<section id="buyer-verdict"><h2>Who should buy the Redmi 15A 5G?</h2>\n<p><strong>Consider it if you want 5G and a 6,300 mAh typical battery.</strong> The incoming limit is 15 W; pick faster charging if you frequently plug in for only a few minutes.</p>\n<h3 id="buyer-variants">Which India version?</h3><p>4 GB + 64 GB is the small-storage configuration; 4 GB + 128 GB doubles storage, while 6 GB + 128 GB adds physical RAM instead.</p>\n<h3 id="buyer-comparison">Redmi 15A 5G or Redmi A7?</h3><p>The <a href="/phones/india-sales-coverage-2026/redmi-redmi-a7/">Redmi A7</a> is 4G and has 3 GB + 64 GB. Choose the 15A if 5G or a 128 GB option matters; both have 15 W incoming charging, so don\'t use charging wattage to choose between them.</p>\n<details><summary>Is the 15 W charger included?</summary><p>Yes, Xiaomi India lists a 15 W in-box charger for this model. Confirm the seller’s pack if buying used or imported.</p></details>\n<p><a href="https://www.mi.com/in/product/redmi-15a-5g/specs/">Xiaomi India Redmi 15A specs</a> · <a href="https://www.mi.com/in/product/redmi-a7/specs/">Xiaomi India Redmi A7 specs</a>.</p></section>'
    if card["model_key"] == 'redmi|redmi a7':
        buyer = '<section id="buyer-verdict"><h2>Who should buy the Redmi A7?</h2>\n<p><strong>Consider this 4G model for calls and basic apps if you do not need much internal storage.</strong> The spec page lists 3 GB of physical RAM and a 120 Hz maximum refresh rate for an HD+ screen. A higher refresh rate is not a performance rating.</p>\n<h3 id="buyer-variants">Which India version?</h3><p>The maker\'s India entry is 3 GB + 64 GB. Expandable storage helps with photos and video; it does not add physical RAM. Check the retailer has not combined physical and virtual RAM.</p>\n<h3 id="buyer-comparison">Would the Redmi A5 suit you better?</h3><p>The <a href="/phones/new-india-mobiles/redmi-a5/">Redmi A5</a> also lists a 5,200 mAh typical battery in India and has a 4 GB + 128 GB option. If 5G is required, compare the <a href="/phones/india-sales-coverage-2026/redmi-redmi-15a-5g/">Redmi 15A 5G</a> instead.</p>\n<details><summary>What does 7.5 W refer to?</summary><p>Wired power sent to another compatible device. The A7 itself supports 15 W charging, and Xiaomi lists a 15 W in-box charger.</p></details>\n<p><a href="https://www.mi.com/in/product/redmi-a7/specs/">Xiaomi India Redmi A7</a> · <a href="https://www.mi.com/in/product/redmi-a5/specs/">Xiaomi India A5 variants</a> · <a href="https://www.mi.com/in/product/redmi-15a-5g/specs/">Xiaomi India Redmi 15A 5G</a>.</p></section>'
    if card["model_key"] == 'samsung|galaxy a07 5g':
        buyer = '<section id="buyer-verdict"><h2>Who should buy the Galaxy A07 5G?</h2>\n<p><strong>Consider it for everyday 5G with a 6,000 mAh typical battery and an up-to-120 Hz screen.</strong> It is an HD+ LCD: higher refresh does not make small text as sharp as a Full HD+ panel.</p>\n<h3 id="buyer-variants">Which India version?</h3><p>The Samsung India pages list 4 GB + 128 GB and 6 GB + 128 GB. Check the full model number and the physical RAM in the retailer listing.</p>\n<h3 id="buyer-comparison">Which would you choose for photos?</h3><p>Look at the <a href="/phones/india-sales-coverage-2026/samsung-galaxy-a17-5g/">A17 5G</a> if OIS on the main camera is important. Choose the A07 5G if the larger stated battery capacity matters more than the A17 display and camera features.</p>\n<details><summary>Is 6 GB a storage upgrade?</summary><p>No. It increases physical RAM over the 4 GB model; both reviewed variants have 128 GB of storage.</p></details>\n<p><a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a07-5g-black-128gb-sm-a076bzkcins/">Samsung India phone specifications</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a07-5g-black-128gb-sm-a076bzkbins/buy/">Exact India variant selector</a> · <a href="https://www.samsung.com/in/business/smartphones/galaxy-a/galaxy-a17-5g-blue-128gb-sm-a176bzbminu/">A17 India camera specifications</a>.</p></section>'
    if card["model_key"] == 'samsung|galaxy a17 5g':
        buyer = '<section id="buyer-verdict"><h2>Who should buy the Galaxy A17 5G?</h2>\n<p><strong>Choose it over a basic HD+ option if you want more display detail and optical stabilization on the main camera.</strong> The 90 Hz screen is not a 120 Hz panel.</p>\n<h3 id="buyer-variants">Which India version?</h3><p>The maker\'s India launch lists 6 GB + 128 GB, 8 GB + 128 GB and 8 GB + 256 GB. Read RAM and storage as two separate lines on a store page.</p>\n<h3 id="buyer-comparison">A17 5G or A07 5G?</h3><p>Consider the <a href="/phones/india-sales-coverage-2026/samsung-galaxy-a07-5g/">A07 5G</a> if 6,000 mAh typical weighs more in your decision than an AMOLED display or main camera OIS. Do not choose from the model name or megapixel count alone.</p>\n<details><summary>Does 8 GB always mean 256 GB?</summary><p>No. Both 128 GB and 256 GB storage were announced with 8 GB of physical memory in India.</p></details>\n<p><a href="https://www.samsung.com/in/business/smartphones/galaxy-a/galaxy-a17-5g-blue-128gb-sm-a176bzbminu/">Samsung India A17 technical specifications</a> · <a href="https://news.samsung.com/in/samsung-launches-stylish-galaxy-a17-5g-with-ai-innovations-enhanced-durability-and-ois-enabled-no-shake-camera">Samsung India launch configurations</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a07-5g-black-128gb-sm-a076bzkcins/">Samsung India A07</a>.</p></section>'
    if card["model_key"] == 'oppo|a6x 5g':
        buyer = '<section id="buyer-verdict"><h2>Who should buy the OPPO A6x 5G?</h2>\n<p>Pick the India CPH2823 if you want a 6,500 mAh typical battery and up to 45 W with compatible SUPERVOOC hardware. The 120 Hz LCD is HD+, so the smoother motion does not mean sharper text.</p>\n<h3 id="buyer-variants">Which India variant?</h3><p>OPPO India lists 4 GB + 64 GB, 4 GB + 128 GB and 6 GB + 128 GB. The 6 GB capacity is physical RAM; all three use LPDDR4X and UFS 2.2 per the maker.</p>\n<h3 id="buyer-comparison">What else should you compare?</h3><p>The <a href="/phones/india-sales-coverage-2026/vivo-y21-5g/">vivo Y21 5G</a> lists the same typical battery capacity and a different 44 W charging system. Compare the exact RAM/storage pack and compatible adapter rather than treating 45 W versus 44 W as a measured speed gap.</p>\n<details><summary>Why do two battery numbers appear?</summary><p>OPPO lists 6,500 mAh typical and 6,335 mAh rated. They describe different rating conventions for the same model, not separate battery variants. See the <a href="/phones/under-15000/oppo-a6x-5g/">main A6x 5G guide</a> for more context.</p></details>\n<p><a href="https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/">India manufacturer specifications</a> · <a href="https://www.vivo.com/in/products/param/y21-5g">Comparison source</a>.</p></section>'
    if card["model_key"] == "vivo|y21 5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the vivo Y21 5G?</h2>
<p><strong>Consider it if you want a big battery and quicker top-ups than the Y11 5G.</strong> Both India phones list a 6,500 mAh typical battery, but vivo lists 44 W charging for Y21 and 15 W for Y11. Those are supported charging powers, not measured recharge times.</p>
<h3>Which India variant?</h3><p>India options are 4 GB, 6 GB and 8 GB of physical RAM, each with 128 GB storage. Choose 6 GB if you regularly switch apps; the 8 GB variant adds memory but not storage. The 1600 × 720 LCD is HD+, not Full HD+.</p>
<h3 id="buyer-comparison">vivo Y21 5G vs Y31 5G</h3><p>Both list 44 W charging and a 6,500 mAh typical battery. The Y31 lists an 8 MP front camera versus 5 MP on the Y21; compare real photos if selfie quality is the deciding factor. vivo lists a 50 MP main and a 0.08 MP secondary rear camera, not a dedicated ultrawide.</p>
<details><summary>Can I expand the 128 GB storage?</summary><p>Yes. vivo India lists microSD support up to 2 TB. The slot is shared with the second nano-SIM, so use either that SIM or the memory card.</p></details>
<details><summary>Does the Y21 5G come with a charger?</summary><p>vivo India lists a charger in the box and 44 W as the phone’s supported charging power. Check the exact India box contents if buying imported or used stock.</p></details>
<p>Sources: <a href="https://www.vivo.com/in/products/param/y21-5g">vivo India Y21 specs</a> · <a href="https://shop.vivo.com/in/product/10340">India variants at vivo Store</a> · <a href="https://www.vivo.com/in/products/param/y11-5g">Y11 specs</a> · <a href="https://www.vivo.com/in/products/param/y31-5g">Y31 specs</a>.</p></section>"""
    elif card["model_key"] == "vivo|y31 5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the vivo Y31 5G?</h2>
<p><strong>Consider it if you want the higher ingress-protection rating within this vivo pair.</strong> vivo India lists IP68 and IP69 for the Y31 versus IP65 for the Y21. Ratings reflect controlled test conditions, not a reason to use the phone underwater. Both list a 6,500 mAh typical battery and 44 W charging.</p>
<h3>Which India variant?</h3><p>Choose between 4 GB + 128 GB and 6 GB + 128 GB. The 6 GB version gives you more physical memory for switching apps, not more internal space. The 1608 × 720 LCD remains HD+ even when it refreshes at up to 120 Hz.</p>
<h3 id="buyer-comparison">vivo Y31 5G vs Y21 5G</h3><p>The Y31 lists an 8 MP front camera and the higher IP ratings; the Y21 lists a 5 MP front camera and offers an 8 GB + 128 GB option not listed for the Y31. Pick the Y31 for the ratings. The Y21 offers more physical RAM and UFS 2.2 storage rather than the Y31’s eMMC 5.1; compare these if you often copy large files. Megapixels alone do not predict selfie quality.</p>
<details><summary>Can I use a second SIM and a microSD card together?</summary><p>No. vivo India lists a hybrid slot that takes either a second nano-SIM or a microSD card.</p></details>
<p>Sources: <a href="https://www.vivo.com/in/products/param/y31-5g">vivo India Y31 specifications</a> · <a href="https://www.vivo.com/in/products/param/y21-5g">vivo India Y21 specifications</a>.</p></section>"""
    elif card["model_key"] == "vivo|y11 5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the vivo Y11 5G?</h2>
<p><strong>Consider it for a basic 5G phone if you don't need fast top-ups.</strong> The India model lists a 6,500 mAh typical battery and up to 15 W wired charging. Its 6.74-inch LCD can refresh at up to 120 Hz, but its 1600 × 720 resolution is HD+, not Full HD+. The 209 g weight is worth checking if you prefer a lighter phone.</p>
<h3>Which India variant?</h3><p>vivo lists 4 GB + 64 GB and 4 GB + 128 GB. Choose 128 GB if you want more space for apps or offline media; the two versions have the same 4 GB of physical RAM.</p>
<h3 id="buyer-comparison">vivo Y11 5G vs Y21 5G</h3><p>Both India phones list a 6,500 mAh typical battery. The Y21 lists 44 W charging and offers 6 GB or 8 GB of physical RAM in addition to a 4 GB option. Pick the Y21 if top-ups or extra memory matter more. Compare the exact variant price before you buy.</p>
<details><summary>Is the extra RAM advertised by vivo physical memory?</summary><p>No. Both India variants include 4 GB of physical RAM. The extra 4 GB listed as Extended RAM is software-based.</p></details>
<p>Sources: <a href="https://www.vivo.com/in/products/param/y11-5g">vivo India Y11 specifications</a> · <a href="https://www.vivo.com/in/products/param/y21-5g">vivo India Y21 specifications</a>.</p></section>"""
    body = f'''<p class="cr-crumb"><a href="/">Home</a> /
<a href="{HUB}">Market additions</a> / {esc(name)}</p>
<article class="cr-detail"><h1>{esc(name)}</h1>{buyer}
<p class="cr-lead">Source-reviewed research model. {esc(card["market_reference"])}.
This is not a certified exact retailer SKU, a live stock check or an independently tested recommendation.</p>
{photo_block}
<h2>Manufacturer-linked specifications</h2>{sheet}
{commerce}
<h2>Check this model at retailers</h2><p>These three links open model-specific store searches.
Confirm exact RAM/storage, model number, warranty, seller, payable price and availability independently before buying.</p>
<ul>{searches}</ul>
<p>Market evidence: <a href="{esc(card["market_report_url"])}" rel="noopener noreferrer" target="_blank">Original report</a>.
No performance ranking, price or stock has been inferred from market sales or shipments.</p></article>'''
    document = doc(name + " — India research and retailer searches",
       "Manufacturer-linked information and dated India market research for " + name + "; retailer search only.",
       route, body, schema(name, route, "phones"))
    if card["model_key"] in INDEXABLE_KEYS:
        return document
    # Noindex until model/variant publication evidence is strengthened.
    return document.replace('name="robots" content="index,follow"',
                            'name="robots" content="noindex,follow"', 1)


def _hub(cards: list[dict]) -> str:
    items = []
    for item in cards:
        name = _phone_name(item)
        main_specs = list(item["specifications"].items())[:3]
        facts = "".join('<div class="cr-fact"><dt>' + esc(SPEC_LABELS.get(k, k.replace("_", " ").title())) +
             '</dt><dd>' + esc(v["value"]) + '</dd></div>' for k, v in main_specs)
        items.append('<article class="cr-card"><h3><a href="' + _route(item["model_key"]) + '">' +
          esc(name) + '</a></h3><p class="cr-muted">' + esc(item["market_reference"]) +
          '</p><dl class="cr-facts">' + facts + '</dl></article>')
    body = f'''<p class="cr-crumb"><a href="/">Home</a> / <a href="/phones/">Phones</a>
/ India market reports</p><section class="cr-hero cr-market-hero">
<p class="cr-eyebrow">India · market coverage · 2026 Q2/Q3</p>
<h1>8 phones from India market reports</h1>
<p>Two phones appeared in <a href="{esc(cards[0]["market_report_url"])}">Counterpoint’s India sales Top 5 for Q2 2026</a>.
The other six were selected from models or families mentioned in <a href="{esc(cards[2]["market_report_url"])}">Omdia’s Q3 2026 India shipment report</a>.
Omdia’s report describes shipment drivers by brand.</p>
<p>All eight phones are searchable in the Coupon World catalogue. Open a model below for its specifications and sources.
Check the exact variant, price and availability with the retailer.</p>
<p><a href="/#mobileResearchSearch">Search all phones</a></p></section>
<section><h2>Phones and specifications</h2><div class="cr-grid">{''.join(items)}</div></section>
<section><h2>What this list is, and what it is not</h2><p>These are phones named in two published India market reports, so they are models many buyers will meet in shops.
It is not a sales ranking, a performance ranking or a buying recommendation: the reports count sales or shipments, not quality.
Each model page links every specification to the manufacturer page it came from, and shows a price only with its retailer and date.</p></section>'''
    return doc("8 phones from India market reports",
      "Explore specifications for eight phones selected from Counterpoint India sales and Omdia India shipment coverage in 2026.",
      HUB, body, schema("India smartphone market coverage", HUB, "phones")).replace(
          "category-research.css?v=model-art-20261118", "category-research.css?v=market-coverage-v2")


def publish_eight(destination: Path) -> dict:
    payload = import_eight()
    from python.phone_graphics_evidence import enrich
    from python.phone_spec_completeness_reviews import enrich as enrich_audited_specs
    for card in payload["model_cards"]:
        enrich(card)
        enrich_audited_specs(card)
    if publish_art(destination, payload["model_cards"]) != 8:
        raise ValueError("Missing sales-research illustrations")
    target = destination / "data" / "india_sales_eight_research.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    root = destination / HUB.lstrip("/")
    root.mkdir(parents=True, exist_ok=True)
    (root / "index.html").write_text(_hub(payload["model_cards"]), encoding="utf-8")
    for card in payload["model_cards"]:
        path = destination / _route(card["model_key"]).lstrip("/")
        path.mkdir(parents=True, exist_ok=True)
        (path / "index.html").write_text(_research_page(card), encoding="utf-8")
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    sitemap = destination / "sitemap.xml"
    tree = ET.parse(sitemap)
    outer = tree.getroot()
    url = SITE + HUB
    if url in {loc.text for loc in outer.findall(f"{{{ns}}}url/{{{ns}}}loc")}:
        raise ValueError("Market additions duplicated in sitemap")
    for page_url in [url] + [SITE + _route(k) for k in sorted(INDEXABLE_KEYS)]:
        child = ET.SubElement(outer, f"{{{ns}}}url")
        ET.SubElement(child, f"{{{ns}}}loc").text = page_url
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    print("8 market research models added; frozen original 232, scoring and offers unchanged")
    return payload


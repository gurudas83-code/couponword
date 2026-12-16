"""Safely add eight recently source-linked Indian phones to research discovery.

This is model-family discovery, not API-confirmed retail stock, exact SKUs,
current prices, scores or image licences. The original 232 cards remain frozen.
"""
from __future__ import annotations

import json
import re
from datetime import date
from shutil import copyfile
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

from python.product_artwork import AI_CAPTION, GENERIC_CAPTION
from python.category_research_pages import SITE, doc, schema
from python.new_mobile_media import url as research_art_url, publish_art, RIGHTS_NOTE
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "india_recent_phone_sources.json"
CORE = ROOT / "data" / "mobile_research_catalogue.json"
MODE = "RECENT_INDIA_MANUFACTURER_MODELS_RESEARCH_ONLY"
PUBLIC_DATA_NAME = "india_recent_manufacturer_research.json"
HUB = "/phones/new-india-mobiles/"



_FIELD_NAMES = {"chipset": "Chipset", "display_type_description": "Display", "display_refresh_description": "Refresh rate",
                "battery_capacity_description": "Battery", "india_variant_description": "India versions",
                "rear_camera_system": "Rear camera", "front_camera_system": "Front camera", "operating_system": "Software",
                "charging_description": "Charging", "memory_storage_description": "Memory and storage",
                "display_size_description": "Display size", "display_resolution_description": "Resolution",
                "battery_and_charging": "Battery and charging", "network_support": "Network",
                "sim": "SIM", "5g_bands": "5G bands", "nfc": "NFC", "usb": "USB",
                "display_refresh_rate": "Refresh rate", "ingress_protection": "Durability"}



# Explicitly approved, source-backed detail pages. Other recent phones stay noindex.
INDEXABLE_MODELS = frozenset({"motorola|signature 27"})


LEGACY_ROUTES = {
    "/phones/new-india-mobiles/redmi-redmi-17c-5g/": "/phones/new-india-mobiles/redmi-redmi-17c-5g/",
    "/phones/motorola-signature-27/": "/phones/new-india-mobiles/motorola-signature-27/",
}



def _human_date(value):
    day = date.fromisoformat(value)
    return f"{day.day} {day:%B %Y}"

def _redirect_page(new_route: str) -> str:
    url = "https://coupon-world.in" + new_route
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Page moved | Coupon World</title>'
            '<meta name="robots" content="noindex,follow">'
            f'<link rel="canonical" href="{url}">'
            f'<meta http-equiv="refresh" content="0; url={new_route}">'
            f'<script>location.replace({json.dumps(new_route)})</script></head>'
            f'<body><p>This page has moved to <a href="{new_route}">{url}</a>.</p></body></html>')

def _unit_style(text: str) -> str:
    """Same unit style on every phone: '6000 mAh', '120 Hz' (format only, never the number)."""
    return re.sub(r"(\d)(mAh|Hz)\b", r"\1 \2", str(text))


def _field_name(key: str) -> str:
    if key == "gpu":
        return "GPU"
    return _FIELD_NAMES.get(key, key.replace("_", " ").capitalize())


def detail_route(model_key: str) -> str:
    from python.new_mobile_media import slug
    return HUB + slug(model_key) + "/"


def _name(card: dict) -> str:
    return next(name for name, meta in APPROVED.items()
                if card["model_key"] == meta[0] + "|" + meta[1])
REVIEWED_SPECS = {
    "chipset", "display_type_description", "display_refresh_description",
    "battery_capacity_description", "charging_description", "rear_camera_system", "india_variant_description",
    "front_camera_system", "memory_storage_description", "operating_system", "durability", "audio", "colour_options",
    "main_display_resolution", "cover_display_resolution", "display_refresh_rate", "front_cameras",
    "folded_dimensions", "unfolded_dimensions", "weight", "ingress_protection",
    "5g_bands", "sim", "nfc", "usb", "in_box", "india_manufacturer",
    "dimensions", "network_bands", "wireless_connectivity", "navigation", "security", "video_recording", "sensors", "launch_year",
}
APPROVED = {
    "Motorola Signature 27": ("motorola", "signature 27", "motorola.in"),
    "Karbonn Rebel": ("karbonn", "rebel", "karbonnr-bel.com"),
    "Karbonn Rebel Pro": ("karbonn", "rebel pro", "karbonnr-bel.com"),
    "OPPO Find X10": ("oppo", "find x10", "oppo.com"),
    "OPPO Find X10 Pro Max": ("oppo", "find x10 pro max", "oppo.com"),
    "OPPO F35 5G": ("oppo", "f35 5g", "oppo.com"),
    "OPPO F35 Pro 5G": ("oppo", "f35 pro 5g", "oppo.com"),
    "vivo V80": ("vivo", "v80", "vivo.com"),
    "vivo X500 Pro Max": ("vivo", "x500 pro max", "vivo.com"),
    "vivo X Fold6": ("vivo", "x fold6", "vivo.com"),
    "vivo S2 FE": ("vivo", "s2 fe", "vivo.com"),
    "Samsung Galaxy F70 5G": ("samsung", "galaxy f70 5g", "samsung.com"),
    "REDMI 17C 5G": ("redmi", "17c 5g", "mi.com"),
    "Redmi A5": ("redmi", "a5", "mi.com"),
    "realme P4s Lite": ("realme", "p4s lite", "realme.com"),
}

# Brand spelling used by the primary research catalogue.
BRAND_DISPLAY = {"motorola": "Motorola", "karbonn": "Karbonn", "oppo": "OPPO", "vivo": "vivo",
                 "samsung": "Samsung", "redmi": "Redmi", "realme": "realme"}


def _official(url: str, host: str) -> bool:
    parsed = urlsplit(url)
    return (parsed.scheme == "https"
            and parsed.hostname in (host, "www." + host)
            and parsed.username is None and parsed.password is None
            and parsed.port in (None, 443))


def _attach_reviewed_budget(card: dict, item: dict) -> None:
    """Reviewed exact India variant and dated quote; never a live checkout offer."""
    variants = item.get("reviewed_india_variants") or []
    ref = item.get("dated_price_reference")
    if not variants and not ref:
        return
    from python.mobile_p0_identity import _pair
    pairs = set()
    for row in variants:
        pair = _pair(row)
        if pair in pairs or row.get("source_url") != card["manufacturer_page"]:
            raise ValueError("Unreviewed or duplicate intake India variant")
        pairs.add(pair)
    if not ref or _pair(ref) not in pairs:
        raise ValueError("Dated intake quote requires matching manufacturer India variant")
    parsed = urlsplit(ref.get("source_url", ""))
    checked = date.fromisoformat(ref.get("checked_at", ""))
    if (type(ref.get("reference_price_inr")) is not int or
            not 5000 <= ref["reference_price_inr"] < 10000 or
            ref.get("retailer") != "BigBasket" or parsed.scheme != "https" or
            parsed.hostname != "www.bigbasket.com" or parsed.username or parsed.password or
            not parsed.path.startswith("/pd/") or checked > date.today() or
            ref.get("stock_indication") != "ADD_TO_BASKET_SHOWN_PINCODE_UNVERIFIED"):
        raise ValueError("Unreviewed intake budget observation")
    card["status_reason"] = "Manufacturer India physical RAM/storage documented; dated retailer reference only. Current checkout price, stock, delivery and photo rights unverified."
    card["india_identity_evidence"] = {
        "status": "INDIA_EXACT_VARIANT_DOCUMENTED", "verified_variants": variants,
        "current_stock_verified": False, "current_price_verified": False, "purchase_eligible": False,
    }
    card["research_budget_reference"] = dict(ref, ranking_weight=0, live_offer=False,
        evidence_basis="DIRECT_RETAILER_PAGE_SNAPSHOT", delivery_status="NOT_VERIFIED")


def build_recent() -> dict:
    recent = json.loads(SOURCE.read_text(encoding="utf-8"))
    original = json.loads(CORE.read_text(encoding="utf-8"))
    if recent.get("market") != "India" or len(original["model_cards"]) != 232:
        raise ValueError("Source/primary catalogue preconditions changed")
    source = {m["name"]: m for m in recent["models"]}
    if len(source) != len(recent["models"]) or not set(APPROVED).issubset(source):
        raise ValueError("Reviewed manufacturer model list changed")
    existing = {m["model_key"] for m in original["model_cards"]}
    # Existing separate historical-sales intake must not overlap.
    from python.india_missing_eight_pages import import_eight
    existing.update(m["model_key"] for m in import_eight()["model_cards"])
    cards, records = [], []
    for name, (brand, model, host) in APPROVED.items():
        item = source[name]
        key = brand + "|" + model
        if key in existing:
            raise ValueError("Duplicate phone already integrated: " + key)
        if not _official(item["source"], host):
            raise ValueError("Unapproved manufacturer source: " + name)
        if "store" in item and not _official(item["store"], host):
            approved_store = ((host == "vivo.com" and _official(item["store"], "shop.vivo.com"))
                              or (host == "realme.com" and _official(item["store"], "buy.realme.com")))
            if not approved_store:
                raise ValueError("Unapproved official store: " + name)
        facts = item.get("reviewed_specs") or {}
        if not isinstance(facts, dict) or not set(facts).issubset(REVIEWED_SPECS):
            raise ValueError("Unreviewed specification field: " + name)
        if any(not isinstance(value, str) or not value.strip() for value in facts.values()):
            raise ValueError("Empty manufacturer specification: " + name)
        spec_sources = item.get("spec_sources", {})
        if any(key not in facts or url not in (item["source"], item.get("store"))
               for key, url in spec_sources.items()):
            raise ValueError("Unapproved field-level manufacturer source: " + name)
        specs = {key: {"value": value, "source_url": spec_sources.get(key, item["source"]),
                       "checked_at": item.get("reviewed_on") or "2026-11-07"}
                 for key, value in facts.items()}
        refkey = "recent-source|" + key
        query = quote(name, safe="")
        links = [
            {"retailer": "amazon", "url": "https://www.amazon.in/s?k=" + query + "&tag=guru07cc-21"},
            {"retailer": "flipkart", "url": "https://www.flipkart.com/search?q=" + query},
            {"retailer": "croma", "url": "https://www.croma.com/search/?text=" + query},
        ]
        # Source descriptions are not independently benchmarked technical
        # specifications, so no unsupported spec values are promoted.
        # Card brand/model are shown to readers (homepage "new mobiles" cards,
        # search results), so use the catalogue's brand spelling and the
        # approved display name's model casing; model_key stays lowercase.
        shown_brand = BRAND_DISPLAY[brand]
        shown_model = name[len(brand) + 1:]
        if name[:len(brand)].casefold() != brand or shown_model.casefold() != model:
            raise ValueError("Display name does not match model identity: " + name)
        cards.append({
            "model_key": key, "brand": shown_brand, "model": shown_model,
            "status": "RESEARCH_ONLY", "market_intake": True,
            "status_reason": "India manufacturer-linked model only; exact retail variants, current prices, stock, photo rights and independent performance not verified.",
            "discovery_record_keys": [refkey], "frozen_variant_ids": [],
            "verified_india_variants": [],
            "specifications": specs, "missing_specifications": [],
            "available_specification_fields": list(specs),
            "recent_source_intake": True,
            "detail_review": item.get("detail_review"),
            "research_checked_at": item.get("reviewed_on") or "2026-11-07",
            "api_probe_eligible": item.get("api_probe_eligible", True),
            "api_probe_note": item.get("api_probe_note"),
            "source_urls": [item["source"]] + ([item["store"]] if item.get("store") else []),
            "image_status": "PLACEHOLDER", "photo": None,
            "research_art_url": research_art_url(key), "detail_url": detail_route(key),
            "photo_rights_status": "NOT_CLEARED",
            "verified_retailer_links": [], "retailer_search_links": links,
            "market_reference": "Recent India manufacturer model source",
            "manufacturer_page": item["source"],
        })
        _attach_reviewed_budget(cards[-1], item)
        records.append({
            "record_key": refkey, "status": "RESEARCH_ONLY",
            "ram_gb": None, "storage_gb": None,
            "variant_text": "Model-family research; exact India retail SKU not verified",
            "verified_fields": [], "source_urls": [item["source"]],
        })
    if len(cards) != len(APPROVED) or len({c["model_key"] for c in cards}) != len(APPROVED):
        raise ValueError("Source-linked model identities changed")
    return {
        "schema_version": 2, "mode": MODE, "core_model_count_unchanged": 232,
        "research_addition_count": len(APPROVED), "reviewed_on": recent["checked_on"],
        "model_cards": cards, "records": records,
        "notice": "Manufacturer-source research only; no exact retailer SKU, price, stock, rating or image permission is certified.",
    }




def _review_views(card: dict, name: str, *, linked: bool = True) -> str:
    route = detail_route(card["model_key"])
    slug = route.rstrip("/").rsplit("/", 1)[-1]
    pair = ROOT / f"assets/phone-illustrations/recent-india-pairs/{slug}.webp"
    if not pair.is_file():
        return ('<figure><img src="' + card["research_art_url"] +
                '" alt="Generic smartphone research illustration" loading="lazy">'
                '<figcaption>' + GENERIC_CAPTION + '</figcaption></figure>')
    src = f"/assets/phone-illustrations/recent-india-pairs/{slug}.webp"
    image = (
        f'<img src="{src}" loading="lazy" decoding="async" style="width:100%;height:auto;display:block" '
        f'alt="Two illustrated views of {escape(name, quote=True)}">'
    )
    if linked:
        image = f'<a href="{route}" aria-label="View {escape(name, quote=True)} specifications">{image}</a>'
    return (
        '<figure style="margin:0 0 1rem">' + image +
        '<figcaption>' + AI_CAPTION + '</figcaption></figure>'
    )


def _hub(cards: list[dict]) -> str:
    """One source-linked indexable hub; no autogenerated thin model pages."""
    ordered = sorted(cards, key=lambda card: card["model_key"])
    ordered.sort(key=lambda card: card.get("research_checked_at", ""), reverse=True)
    items = []
    for card in ordered:
        display = _name(card)
        sources = card["source_urls"][0]
        facts = "".join(
            '<li>' + escape(_field_name(key)) + ': ' +
            escape(_unit_style(field["value"])) + "</li>"
            for key, field in list(card["specifications"].items())[:4]
        )
        q = quote(display, safe="")
        reviewed = card.get("research_checked_at")
        reviewed_text = _human_date(reviewed) if reviewed else ""
        items.append(
            '<article class="cr-card">' + _review_views(card, display) +
            '<h2><a href="' + detail_route(card["model_key"]) + '">' + escape(display) + '</a></h2>' +
            (f'<p><strong>Specifications reviewed {reviewed_text}</strong></p>' if reviewed_text
             else '<p>Official India manufacturer model identified; full field verification pending</p>') +
            ('<ul>' + facts + '</ul>' if facts else '') +
            '<p><a href="' + escape(sources, quote=True) +
            '" rel="noopener noreferrer" target="_blank">Manufacturer source</a></p>' +
            '<p><a href="/?q=' + q + '#mobileResearchSearch">Compare in Coupon World research</a></p>' +
            '<p>Price: not shown yet. Check the store links for today’s price.</p></article>'
        )
    body = (
        '<p class="cr-crumb"><a href="/">Home</a> / <a href="/phones/">Phones</a> / New India research</p>'
        '<section class="cr-hero"><p class="cr-eyebrow">INDIA SMARTPHONE RESEARCH · NOVEMBER 2026</p>'
        f'<h1>{len(cards)} additional India smartphones — official manufacturer sources</h1>'
        '<p>These are additional model-family research records beyond the original 232 phones, '
        'with model-by-model specifications, buying notes, comparisons and retailer links.</p>'
        '<p>Manufacturer-stated specifications are linked to their evidence pages. '
        'Coverage varies by model; missing details must not be inferred. No independent '
        'hands-on test, checkout price, availability or manufacturer-image reuse right is implied.</p>'
        '<p><a href="/phones/india-sales-coverage-2026/">Also explore eight '
        'earlier sales-report research additions</a></p></section>'
        '<section><div class="cr-grid">' + "".join(items) + '</div></section>'
    )
    return doc(
        "New India Smartphones 2026 — Specs from Official Sources",
        "Additional manufacturer-linked India smartphones with source references, documented facts and research-only retailer checks.",
        HUB, body, schema("Recent India smartphone manufacturer research", HUB, "phones")
    )


def _fold6_editorial(card):
    checked = _human_date(card["research_checked_at"])
    status = f"""
<section aria-labelledby="fold6-status"><h2 id="fold6-status">vivo X Fold6 — India Research Status</h2>
<dl class="cr-detail-facts">
<div><dt>India variant</dt><dd>12 GB RAM + 512 GB storage</dd></div>
<div><dt>Manufacturer specifications</dt><dd>Verified against vivo India</dd></div>
<div><dt>Retailer prices</dt><dd>vivo Store and Flipkart checked 29 November 2026</dd></div>
<div><dt>Stock and availability</dt><dd>Not independently verified</dd></div>
<div><dt>Hands-on testing</dt><dd>Not performed</dd></div>
<div><dt>Last specification check</dt><dd>{checked}</dd></div></dl></section>
<section><h2>Key specifications</h2><dl class="cr-detail-facts">
<div><dt>Main display</dt><dd>8.02-inch AMOLED</dd></div>
<div><dt>Cover display</dt><dd>6.51-inch AMOLED</dd></div>
<div><dt>Processor</dt><dd>Dimensity 9500 Super Edition</dd></div>
<div><dt>Battery and charging</dt><dd>6,900 mAh typical · up to 80 W FlashCharge</dd></div></dl></section>
"""
    notes = f"""
<section><h2>What is confirmed</h2><p>vivo India lists one 12 GB / 512 GB configuration. The India spec sheet documents both displays, cameras, radio bands, IP ratings and box contents.</p></section>
<section><h2>What is not confirmed</h2><p>Amazon pricing, local stock, delivery, seller warranty and hands-on performance have not been independently checked.</p></section>
<section><h2>Pros based on specifications</h2><ul><li>The large inner screen gives documents and split-screen apps more space, while the cover display is available for quick tasks.</li><li>The box includes a power adapter and case. The main and telephoto cameras list optical stabilisation.</li></ul></section>
<section><h2>Limitations</h2><p>The phone is 9.40 mm thick when folded and weighs 228 g before the main-screen protective films. Up to 80 W requires the original charging equipment, and IP ratings describe controlled tests. Actual runtime, camera results and hinge durability need separate testing.</p></section>
<section><h2>vivo X Fold6 vs Samsung Galaxy Z Fold7</h2><p>Compare the India specifications for these two exact models. The X Fold6 lists an 8.02-inch inner display, 6,900 mAh typical battery and a 9.40 mm folded thickness. The Galaxy Z Fold7 lists an 8.0-inch inner display, 4,400 mAh typical battery and an 8.9 mm folded thickness. Consider the vivo if listed battery capacity matters more, or the Samsung if folded thickness matters more. Battery capacity alone does not establish runtime.</p><p><a href="https://www.samsung.com/in/smartphones/galaxy-z-fold7/">Samsung India Galaxy Z Fold7 source</a></p></section>
<section><h2>FAQ</h2>
<details><summary>Does the India version include a charger and case?</summary><p>Yes. vivo India lists a USB power adapter, Type-C cable and phone case.</p></details>
<details><summary>What is the configuration in India?</summary><p>vivo India lists 12 GB physical RAM and 512 GB storage.</p></details>
<details><summary>Does it support dual 5G SIMs?</summary><p>vivo lists two nano-SIM slots and 5G + 5G Dual SIM Dual Active. Network functionality depends on your carrier and software.</p></details>
<details><summary>Has the current price been checked?</summary><p>Yes, for vivo Store and Flipkart. Confirm the checkout price and stock with the seller.</p></details></section>
<section><h2>Official source and last checked date</h2><p>Specifications checked {checked}. <a href="{escape(card["manufacturer_page"], quote=True)}">vivo India official specifications</a></p></section>
"""
    return status, notes


def _redmi_a5_editorial(card):
    checked = _human_date(card["research_checked_at"])
    source = escape(card["manufacturer_page"], quote=True)
    status = f"""
<section id="buyer-verdict"><h2>Who should buy the Redmi A5?</h2><p>Consider it for calls, messages and video if you do not need 5G. The 3 GB + 64 GB variant is for basic use; choose 4 GB + 128 GB if you need more space for apps and downloads.</p></section>
<section aria-labelledby="a5-status"><h2 id="a5-status">Redmi A5 — India Research Status</h2>
<dl class="cr-detail-facts">
<div><dt>India variants</dt><dd>3 GB RAM + 64 GB or 4 GB RAM + 128 GB</dd></div>
<div><dt>Manufacturer specifications</dt><dd>Verified against Xiaomi India</dd></div>
<div><dt>Retailer prices</dt><dd>Check the retailer for the current price</dd></div>
<div><dt>Stock and availability</dt><dd>Delivery PIN and variant dependent</dd></div>
<div><dt>Hands-on testing</dt><dd>Not performed</dd></div>
<div><dt>Last specification check</dt><dd>{checked}</dd></div></dl></section>
<section><h2>Key specifications</h2><dl class="cr-detail-facts">
<div><dt>Display</dt><dd>6.88-inch HD+ with up to 120 Hz in supported apps</dd></div>
<div><dt>Processor and network</dt><dd>Octa-core up to 1.8 GHz · Dual 4G</dd></div>
<div><dt>Cameras</dt><dd>32 MP rear main · 8 MP front</dd></div>
<div><dt>Battery and charging</dt><dd>5,200 mAh typical · 15 W USB-C</dd></div></dl></section>
"""
    notes = f"""
<section><h2>What is confirmed</h2><p>Xiaomi India lists both RAM and storage combinations, dual 4G, microSD expansion and a 15 W adapter.</p></section>
<section><h2>What is not confirmed</h2><p>Checkout price, delivery stock, seller warranty and hands-on performance remain unverified. Xiaomi India describes the CPU speed and core count without naming the chipset on its specification sheet.</p></section>
<section><h2>Pros based on specifications</h2><ul><li>The 6.88-inch screen gives messages and videos more room. Supported apps can use up to 120 Hz.</li><li>microSD support can add room for media. The 3.5 mm jack supports wired headphones without an adapter.</li></ul></section>
<section><h2>Limitations</h2><p>The phone supports up to 4G, and the 1650 × 720 display has HD+ resolution. The base model has 3 GB of physical RAM. IP52 covers limited dust and drip protection. Actual battery life and camera quality require testing.</p></section>
<section id="buyer-comparison"><h2>Redmi A5 vs Redmi A4 5G</h2><p>Both have 6.88-inch HD+ screens with up to 120 Hz. The A5 has a 5,200 mAh typical battery, 15 W charging and dual 4G. The A4 5G has a 5,160 mAh typical battery, supports 18 W charging and adds standalone 5G on listed bands. Choose based on your carrier's 5G support and the price of the exact variant.</p><p><a href="https://www.mi.com/in/product/redmi-a4-5g/specs/">Xiaomi India Redmi A4 5G specifications</a></p><p>For a 4G alternative, the Infinix Smart 20 also lists a 5,200 mAh typical battery and 15 W charging support. Redmi lists a 15 W adapter in the box; Infinix lists a 10 W adapter in the box. The Smart 20 starts on Android 16. The A5 started on Android 15, and Xiaomi states two major upgrades and four years of security patches. <a href="https://infinixmobiles.in/products/smart-20">Infinix India Smart 20 specs and box contents</a></p></section>
<section><h2>FAQ</h2>
<details><summary>Does the Redmi A5 support 5G?</summary><p>It supports 4G, 3G and 2G.</p></details>
<details><summary>Does the Redmi A5 come with a charger?</summary><p>Xiaomi India lists a 15 W adapter and a USB Type-C cable in the box.</p></details>
<details><summary>Which India variant should I choose?</summary><p>The 4 GB / 128 GB version gives you more physical RAM and internal storage. Both versions support microSD expansion up to 2 TB.</p></details>
<details><summary>Does every app run at 120 Hz?</summary><p>Xiaomi specifies up to 120 Hz for supported apps. The refresh rate can change with use.</p></details></section>
<section><h2>Official source and last checked date</h2><p>Specifications checked {checked}. <a href="{source}">Xiaomi India official specifications</a></p></section>
"""
    return status, notes


def _manufacturer_editorial(card, name):
    review = card["detail_review"]
    facts = card["specifications"]
    source = escape(card["manufacturer_page"], quote=True)
    checked = _human_date(card["research_checked_at"])
    variant = facts.get(review["variant_field"])
    variant_text = (escape(variant["value"]) if variant
                    else "Exact RAM and storage pairings require confirmation with the manufacturer.")
    evidence = ("Earlier India review. Current manufacturer listing has limited readable detail."
                if review["historical_specs"] else "Reviewed against the linked India manufacturer source.")
    confirmed_note = " " + evidence if review["historical_specs"] else ""
    highlights = "".join(
        f'<div><dt>{escape(_field_name(key))}</dt>'
        f'<dd>{escape(_unit_style(facts[key]["value"]))}</dd></div>' for key in review["highlights"]
    )
    rival = review["comparison_model"]
    rival_brand, rival_model, _ = APPROVED[rival]
    rival_url = detail_route(rival_brand + "|" + rival_model)
    status = f"""
<section aria-labelledby="maker-status"><h2 id="maker-status">{escape(name)} &mdash; India Research Status</h2>
<dl class="cr-detail-facts">
<div><dt>India variants</dt><dd>{variant_text}</dd></div>
<div><dt>Manufacturer specifications</dt><dd>{evidence}</dd></div>
<div><dt>Retailer prices</dt><dd>Check the exact variant on the retailer listing.</dd></div>
<div><dt>Stock and availability</dt><dd>Confirm with your delivery PIN.</dd></div>
<div><dt>Hands-on testing</dt><dd>Not performed</dd></div>
<div><dt>Last specification check</dt><dd>{checked}</dd></div></dl></section>
<section><h2>Key specifications</h2><dl class="cr-detail-facts">{highlights}</dl></section>
"""
    notes = f"""
<section><h2>What is confirmed</h2><p>The specification table links each listed value to its India manufacturer source.{confirmed_note}</p></section>
<section><h2>What is not confirmed</h2><p>Checkout price, local stock, seller warranty and hands-on performance require separate checks.</p></section>
<section><h2>Pros based on specifications</h2><p>{escape(review["pros"])}</p></section>
<section><h2>Limitations</h2><p>{escape(review["limitations"])}</p></section>
<section><h2>{escape(name)} vs {escape(rival)}</h2><p>{escape(review["comparison"])}</p>
<p><a href="{rival_url}">See {escape(rival)} specifications and sources</a></p></section>
<section><h2>FAQ</h2>
<details><summary>{escape(review["question"])}</summary><p>{escape(review["answer"])}</p></details>
<details><summary>Which India variant can I buy?</summary><p>{variant_text.rstrip(".")}. Check the seller's listing for the exact configuration.</p></details>
<details><summary>Where can I check the price and stock?</summary><p>Use the retailer links above and enter your PIN code to check delivery and checkout price.</p></details></section>
<section><h2>Official source and last checked date</h2><p>Specifications last checked {checked}. <a href="{source}">India manufacturer source</a></p></section>
"""
    return status, notes


_REBEL_REVIEW = "https://www.91mobiles.com/reviews/karbonn-rebel-4g-review/"
_REBEL_LAUNCH = "https://www.91mobiles.com/hub/karbonn-rebel-pro-launched-india-price-specifications/"


_REBEL_AMAZON = "https://www.amazon.in/dp/B0HMRVGQLQ"
_REBEL_PRO_AMAZON = "https://www.amazon.in/dp/B0HMRW4MT9"
_REBEL_VARIANT = (
    "Amazon India lists Champagne with 4 GB physical RAM and 128 GB storage. "
    "The independent India review tested that memory configuration. "
    "Karbonn’s campaign mentions up to 6 GB; a 6 GB retail listing is not confirmed."
)


def _rebel_comparison():
    rows = (
        ("Mobile network", "4G LTE, no 5G", "4G LTE, no 5G"),
        ("Display", "6.75-inch HD+, up to 90 Hz", "6.7-inch HD+, up to 120 Hz"),
        ("Listed battery", "7,000 mAh", "6,000 mAh"),
        ("Wired charging", "Up to 18 W; charger included", "Up to 20 W; charger included"),
        ("Main / front camera", "50 MP / 5 MP", "64 MP / 16 MP"),
        ("India variant checked", "Champagne: 4 GB / 128 GB", "Ice Blue: 4 GB / 128 GB"),
        ("Reported India launch price", "₹11,999", "₹12,499"),
    )
    rendered_rows = "".join(
        f'<tr><th scope="row">{escape(label)}</th><td>{escape(base)}</td><td>{escape(pro)}</td></tr>'
        for label, base, pro in rows
    )
    return (
        '<section aria-labelledby="buyer-comparison"><h2 id="buyer-comparison">Karbonn Rebel 4G vs Rebel Pro 4G</h2>'
        '<div class="cr-scroll" role="region" aria-labelledby="buyer-comparison" tabindex="0">'
        '<table class="cr-compare-table"><thead><tr><th scope="col">Feature</th>'
        '<th scope="col">Rebel 4G</th><th scope="col">Rebel Pro 4G</th></tr></thead>'
        f'<tbody>{rendered_rows}</tbody></table></div>'
        '<p>Pick the Rebel for the larger listed battery, or the Pro for its 120 Hz screen and higher wired charging rating. '
        'Neither supports 5G. Battery capacity and charger ratings do not establish runtime or charging time.</p>'
        f'<p>Sources: <a href="{_REBEL_REVIEW}">Rebel handset review</a> · '
        f'<a href="{_REBEL_AMAZON}">Rebel India listing</a> · '
        f'<a href="{_REBEL_PRO_AMAZON}">Rebel Pro India listing</a> · '
        f'<a href="{_REBEL_LAUNCH}">India launch report</a>. Launch prices are not checkout prices.</p>'
        '<p><a href="/phones/new-india-mobiles/karbonn-rebel-pro/">See the full Rebel Pro page</a></p></section>'
    )


def _rebel_detail_rows(base_rows, extra_rows):
    """Select one public row per fact without deleting catalogue evidence."""
    extras = {
        "Ingress protection": "ip_rating", "Bluetooth": "bluetooth",
        "Biometrics": "biometrics", "Wired audio": "wired_audio",
        "Wired charging": "charging_description",
        "Software / security support": "operating_system",
        "Display refresh rate": "display_refresh_rate",
    }
    replaces = {"durability", "audio", "wireless_connectivity", "security",
                "in_box", "charging_description", "operating_system"}
    rows = []
    for row in base_rows:
        key = row["key"]
        if key in replaces:
            continue
        if key == "chipset":
            row = dict(row, value="MediaTek Helio G81 (octa-core, 4G; reviewed India unit)",
                       source=_REBEL_REVIEW, source_label="Independent hands-on review")
        elif key == "display_type_description":
            row = dict(row, value="6.75-inch display")
        elif key == "memory_storage_description":
            row = dict(row, value="4 GB physical RAM / 128 GB storage (Champagne listing)",
                       source=_REBEL_AMAZON, source_label="Exact Amazon India variant")
        rows.append(row)
    for row in extra_rows:
        label = row["label"]
        if label == "Display refresh rate":
            row = dict(row, value="Up to 90 Hz (reviewed India unit)",
                       source=_REBEL_REVIEW, source_label="Independent hands-on review")
        rows.append(dict(row, key=extras.get(label, row["key"])))
    rows.append({"key": "front_camera_system", "label": "Front camera",
                 "value": "5 MP (reviewed India unit)", "source": _REBEL_REVIEW,
                 "source_label": "Independent hands-on review"})
    for key, label, value, source in (
        ("cellular_network", "Mobile network", "4G LTE only; no 5G. Dual SIM.", _REBEL_AMAZON),
        ("display_glass", "Display protection", "Panda Glass (Champagne India listing)", _REBEL_AMAZON),
        ("memory_storage_type", "RAM / storage type",
         "LPDDR4X / eMMC 5.1 (reviewed 4 GB / 128 GB India unit)", _REBEL_REVIEW),
        ("included_case", "Case", "Case listed in the box with the Champagne variant", _REBEL_AMAZON),
    ):
        rows.append({"key": key, "label": label, "value": value, "source": source,
                     "source_label": "Independent hands-on review" if source == _REBEL_REVIEW else "Exact Amazon India variant"})
    return rows


def _detail_page(card: dict) -> str:
    """Render documented model facts without implying a verified offer."""
    name = _name(card)
    fold6 = card["model_key"] == "vivo|x fold6"
    route = detail_route(card["model_key"])
    from python.phone_graphics_evidence import display_label, short_gpu
    from python.phone_spec_completeness_reviews import render_extra_specs
    specs = "".join(
        '<div class="cr-fact"><dt>' + escape(_field_name(key)) +
        '</dt><dd>' + escape(_unit_style(short_gpu(field) if key == 'gpu' else field["value"])) + ' · <a href="' +
        escape(field["source_url"], quote=True) +
        '" rel="noopener noreferrer" target="_blank">' + escape(display_label(field) if key == 'gpu' else 'Maker source') + '</a></dd></div>'
        for key, field in card["specifications"].items()
    )
    from python.spec_sheet import render as render_spec_sheet
    from python.phone_spec_completeness_reviews import extra_spec_entries
    base_rows = [{"key": key, "label": _field_name(key),
                  "value": _unit_style(short_gpu(field) if key == 'gpu' else field["value"]),
                  "source": field["source_url"],
                  "source_label": display_label(field) if key == 'gpu' else 'Maker source'}
                 for key, field in card["specifications"].items()]
    added_rows = extra_spec_entries(card)
    rebel = card["model_key"] == "karbonn|rebel"
    sheet = render_spec_sheet(_rebel_detail_rows(base_rows, added_rows) if rebel
                              else base_rows + added_rows)
    links = "".join(
        '<li><a href="' + escape(x["url"], quote=True) +
        '" target="_blank" rel="noopener noreferrer nofollow' +
        (' sponsored' if x["retailer"] == "amazon" else '') +
        '">Search ' + escape(x["retailer"].title()) + ' for this model</a></li>'
        for x in card["retailer_search_links"]
    )
    ref = card.get("research_budget_reference")
    dated_note = ('<p>Dated budget reference: ₹' + str(ref["reference_price_inr"]) +
        ' · ' + str(ref["ram_gb"]) + ' GB physical RAM / ' + str(ref["storage_gb"]) +
        ' GB storage · observed ' + escape(ref["checked_at"]) + ' on <a href="' +
        escape(ref["source_url"], quote=True) + '" rel="noopener noreferrer nofollow" target="_blank">' +
        escape(ref["retailer"]) + '</a>. Current price and local availability unverified.</p>') if ref else ""
    # This model's local illustration is AI-generated, not a Motorola product photo.
    # Omit it from this detail page until a suitable licensed product image is available.
    hide_model_illustration = card["model_key"] == "motorola|signature 27"
    visual = "" if hide_model_illustration else _review_views(card, name, linked=False)
    if fold6:
        status, editorial = _fold6_editorial(card)
        visual = visual.replace('alt="Two illustrated views of vivo X Fold6"',
                                'alt="vivo X Fold6 foldable smartphone research illustration"').replace(
            '<figcaption>' + AI_CAPTION + '</figcaption>',
            '<figcaption><strong>' + AI_CAPTION + '</strong></figcaption>')
        intro = '<p>Specifications verified for the India variant.</p>' + status
        amazon_search = next(x["url"] for x in card["retailer_search_links"] if x["retailer"] == "amazon")
        links = links.replace(
            escape(amazon_search, quote=True),
            "https://www.amazon.in/dp/B0HK47QMVT?tag=guru07cc-21",
        ).replace('Search Amazon for this model', 'Check Latest Price on Amazon (Nebula Teal)')
        price_note = (
            '<p>Listed prices for Prism Black, 12 GB RAM + 512 GB storage, checked '
            '<time datetime="2026-11-29">29 November 2026</time>.</p>'
            '<ul><li><a href="https://shop.vivo.com/in/product/10372?from=X+Fold6">vivo India Store</a>'
            ' &middot; <strong>&#8377;2,19,999</strong></li>'
            '<li><a href="https://www.flipkart.com/vivo-x-fold-6-prism-black-512-gb/p/'
            'itm4dc035f6d765a?pid=MOBHRAZJ7PQSDATE">Flipkart</a>'
            ' &middot; <strong>&#8377;2,19,999</strong></li></ul>'
            '<p><strong>Current price unavailable here for Amazon.</strong> '
            'See the Amazon listing for its current price. Confirm availability for your PIN code.</p>'
        )
    else:
        intro = '<p>Manufacturer-linked smartphone research · exact India retail variants and availability not certified.</p>'
        price_note = ('<p class="cr-muted"><strong>Current price unavailable.</strong> '
                      'We don’t have a recent price for this exact version yet. '
                      'Check the price, stock, delivery to your PIN code and warranty on the store’s website.</p>')
        editorial = ""
    if card.get("detail_review"):
        intro, editorial = _manufacturer_editorial(card, name)
    if card["model_key"] == "redmi|a5":
        status, editorial = _redmi_a5_editorial(card)
        intro = '<p>Specifications verified for both India variants.</p>' + status
        dated_note = ""
        links = links.replace("Search Amazon for this model", "Check Latest Price on Amazon")
        price_note = (
            '<p><strong>Current price unavailable on this page.</strong> '
            'Check Amazon for the current price of the 3 GB RAM / 64 GB variant.</p>'
            '<p>Flipkart availability was not confirmed on '
            '<time datetime="2026-11-29">29 November 2026</time>. '
            'Check the variant and delivery PIN on Flipkart.</p>'
        )
    if rebel:
        intro = intro.replace("Reviewed against the linked India manufacturer source.",
                              "Karbonn campaign plus independent India handset evidence where labelled.")
        editorial = editorial.replace("The specification table links each listed value to its India manufacturer source.",
                                      "Each specification links to its source, including independent handset testing where the campaign does not give a number.")
        missing_variant = "Exact RAM and storage pairings require confirmation with the manufacturer."
        intro = intro.replace(missing_variant, "Champagne: 4 GB physical RAM / 128 GB, checked on Amazon India.")
        editorial = editorial.replace(
            "Exact RAM and storage pairings require confirmation with the manufacturer",
            "The checked Champagne listing has 4 GB physical RAM and 128 GB storage"
        ).replace(
            "Exact network bands and the full retail variant list are not confirmed.",
            "Exact India LTE bands, the full retail variant list, full pixel dimensions and optical stabilization are not confirmed."
        )
        comparison_start = editorial.index("<section><h2>Karbonn Rebel vs Karbonn Rebel Pro</h2>")
        comparison_end = editorial.index("</section>", comparison_start) + len("</section>")
        editorial = editorial[:comparison_start] + _rebel_comparison() + editorial[comparison_end:]
        intro = f"""<section id="buyer-verdict"><p><strong>4G only · No 5G</strong></p>
<h2>Who should buy the Karbonn Rebel?</h2>
<p>Consider it as a second phone or for calls, messaging and video if the listed 7,000 mAh battery matters most. Skip it if you need 5G or play demanding games.</p>
<h3 id="buyer-variants">Which India version?</h3><p>{_REBEL_VARIANT} <a href="{_REBEL_AMAZON}">Check the exact listing</a>.</p>
<p><a href="#buyer-comparison">Compare Rebel and Rebel Pro on this page</a></p></section>""" + intro
        amazon_search = next(x["url"] for x in card["retailer_search_links"] if x["retailer"] == "amazon")
        links = links.replace(escape(amazon_search, quote=True), _REBEL_AMAZON + "?tag=guru07cc-21").replace(
            "Search Amazon for this model", "Check Amazon price for Champagne (4 GB / 128 GB)"
        )
        price_note = (
            '<p><strong>Reported India launch price: ₹11,999</strong> on '
            '<time datetime="2026-11-02">2 November 2026</time>, before bank discounts. '
            f'<a href="{_REBEL_LAUNCH}" rel="noopener noreferrer">India launch report</a>.</p>'
            '<p><strong>Current price unavailable:</strong> the exact Amazon listing was checked on '
            '<time datetime="2026-12-10">10 December 2026</time>, but its buy box did not show a standalone price. '
            'A bundle-page price is not a checkout quote. Current bank offers and delivery to your PIN are not confirmed.</p>'
        )
    if card["model_key"] == 'karbonn|rebel pro':
        intro = '<section id="buyer-verdict"><h2>Who should buy the Karbonn Rebel Pro?</h2><p><strong>Choose the Rebel Pro over the standard Rebel if you prefer the 120 Hz screen and the 20 W charging support.</strong> The display is still HD+, and the Pro’s listed battery capacity is smaller.</p><h3 id="buyer-variants">Which India version?</h3><p>The campaign lists expandable storage up to 1 TB, but does not reconcile the RAM pairings in launch coverage. Confirm the seller’s physical RAM and internal capacity; a microSD card does not add RAM.</p><h3 id="buyer-comparison">What else should you compare?</h3><p>The <a href="/phones/new-india-mobiles/karbonn-rebel/">standard Rebel</a> lists 7,000 mAh versus the Pro’s 6,000 mAh. Choose the standard model if the larger listed battery matters more than the Pro’s screen refresh rate.</p><details><summary>Is the Pro handset weight confirmed?</summary><p>Not in the exact India sources checked. Use a confirmed handset-only figure, not a seller’s packed shipping weight.</p></details><p><a href="https://karbonnr-bel.com/rebel-pro">Karbonn India Rebel Pro campaign</a> · <a href="https://karbonnr-bel.com/">Karbonn India Rebel campaign</a>.</p></section>' + intro
    if card["model_key"] == 'motorola|signature 27':
        intro = '<section id="buyer-verdict"><h2>Who should buy the Motorola Signature 27?</h2><p><strong>Choose it for moving subjects and a separate stabilized telephoto, not just its benchmark score.</strong> Motorola’s release quotes 7,000 mAh typical and 6,790 mAh rated. The two figures measure different things, not different versions.</p><h3 id="buyer-variants">Which India version?</h3><p>The India listing names 12 GB + 256 GB and 16 GB + 512 GB. Choose 512 GB if you keep large recordings on the phone; RAM Boost is not additional physical RAM.</p><h3 id="buyer-comparison">What else should you compare?</h3><p>Choose the <a href="/phones/new-india-mobiles/vivo-x-fold6/">vivo X Fold6</a> if the larger fold-open screen matters more for documents or two apps. The Signature 27 is the fixed-screen option.</p><details><summary>Is the 90 W adapter always included?</summary><p>Check the exact India pack. Motorola’s India listing has shown a 90 W charger under box contents, while the release footnote describes the required charger as sold separately. Neither is a reason to assume every seller bundle includes it.</p></details><p><a href="https://www.motorola.in/smartphones-motorola-signature-27/p?skuId=780">Motorola India exact product listing</a> · <a href="https://www.motorola.com/in/blogs/articles/motorola-signature-27">Motorola India release and capacity footnotes</a> · <a href="https://www.vivo.com/in/products/param/x-fold6">vivo India Fold6 parameters</a>.</p></section>' + intro
        intro = """<section aria-labelledby="signature27-quick"><h2 id="signature27-quick">Motorola Signature 27 at a glance</h2>
<p><strong>Pick it for action photos, not just the benchmark score.</strong> The EVS Action Sensor helps with moving subjects, and the separate telephoto lets you frame from farther away. It is quick in short tests, but the stress results are mixed if you mainly play demanding games for long sessions.</p>
<nav aria-label="On this page"><p><a href="#signature27-standout">How the camera works</a> · <a href="#signature27-performance">Performance tests</a> · <a href="#buyer-variants">India variants</a> · <a href="#signature27-price">Price and availability</a></p></nav></section>
<section aria-labelledby="signature27-standout"><h2 id="signature27-standout">What makes the Motorola Signature 27 different?</h2>
<dl class="cr-detail-facts">
<div><dt>EVS Action Sensor: the subject moves</dt><dd>In Action Shot, a separate sensor tracks rapid changes in light to help reduce motion blur. Try it on a running child or a dog shaking off water. It does not take the photo by itself or guarantee a sharp shot.</dd></div>
<div><dt>OIS: your hand moves</dt><dd>Optical stabilization helps steady the camera. It is useful when holding the phone in low light, but it cannot stop a moving subject.</dd></div>
</dl>
<p><a href="https://www.motorola.com/in/blogs/articles/motorola-signature-27">Motorola’s EVS explanation</a> · <a href="https://www.91mobiles.com/reviews/motorola-signature-27-review/">See 91mobiles’ side-by-side EVS samples</a>.</p>
<p>For distant subjects, the separate 200 MP periscope is a different tool: Motorola’s launch material describes a 3× periscope; 91mobiles saw 3× in standard Photo mode and 3.5× in Portrait. The 6.8-inch tandem LTPO AMOLED is another highlight for framing outdoors, but the claimed 12,000 nits is a peak measured at 1% average pixel level, not normal full-screen brightness. <a href="https://www.motorola.in/smartphones-motorola-signature-27/p">Motorola India specifications</a>.</p>
</section>
<section aria-labelledby="signature27-performance"><h2 id="signature27-performance">Performance: fast in bursts, less predictable under prolonged load</h2>
<p><strong>Quick take:</strong> Fast for editing and everyday switching. If you play long sessions, compare results in your exact game and graphics settings.</p>
<details><summary>See benchmark, gaming and battery test results</summary>
<p>The 2 nm Snapdragon 8 Elite Extreme Gen 6 with LPDDR5X RAM and UFS 4.1 storage is well suited to multitasking and editing large photos. Short tests show its speed: Digit recorded 4,862,503 in AnTuTu and 3,178 single-core / 11,195 multi-core in Geekbench 7. In Digit’s heavier CPU stress run, performance fell to 40% of peak. In a separate five-minute CPU run, 91mobiles measured a 7% drop. Those runs used different setups and should not be compared as one result.</p>
<ul>
<li><strong>Gaming:</strong> Digit observed around 117–118 fps in Call of Duty: Mobile and 60 fps in Genshin Impact in its sessions. 91mobiles reported 48.1 fps on average in its separate 30-minute gaming test. Treat these as results from specific games and settings, not a promise of the same frame rate on your phone.</li>
<li><strong>Battery and charging:</strong> 91mobiles recorded about 15 hours in PCMark from 100% to 20%. Its bundled compatible 90 W adapter took around 50 minutes from 20% to full with Charge Boost off. Check the exact retail box separately.</li>
</ul>
<p><a href="https://www.digit.in/reviews/mobile-phones/motorola-signature-27-review-a-flagship-with-an-exceptional-display-and-versatile-cameras.html">Digit’s full test</a> · <a href="https://www.91mobiles.com/reviews/motorola-signature-27-review/">91mobiles’ full test</a>. Coupon World did not perform these tests.</p>
</details>
</section>""" + intro
        intro = intro.replace("3.5× optical zoom", "3× periscope zoom in standard Photo mode")
        sheet = sheet.replace("3.5× optical zoom", "3× periscope zoom in standard Photo mode")
        editorial = editorial.replace(
            escape(card["detail_review"]["limitations"]),
            "The 12,000-nit display claim covers a small test area, not the whole screen. Heavy gaming and charging can also behave differently from the headline specifications.",
        ).replace(
            "Checkout price, local stock, seller warranty and hands-on performance require separate checks.",
            "Checkout price, local stock and seller warranty require separate checks.",
        ).replace(
            escape(card["detail_review"]["answer"]),
            "We do not have a verified checkout price. Open Motorola India or a retailer link and confirm the exact memory variant and delivery PIN.",
        )
    if card["model_key"] == 'realme|p4s lite':
        intro = '<section id="buyer-verdict"><h2>Is the realme P4s Lite a good fit?</h2>\n<p>Consider it if battery capacity matters more than 5G or fast top-ups. realme India lists 7,000 mAh typical, 6,820 mAh rated and 15 W maximum input. This is a 4G model, not the P4s 5G.</p>\n<h3 id="buyer-variants">Which India variant?</h3><p>Both India capacities come with 4 GB physical RAM: choose 64 GB for basic use or 128 GB if you save videos and downloads. Both use UFS 2.2, so 128 GB is a capacity upgrade, not a different storage technology.</p>\n<h3 id="buyer-comparison">What else should you compare?</h3><p>The <a href="/phones/under-15000/infinix-smart-20-4g/">Infinix Smart 20 4G</a> lists 5,200 mAh and up to 15 W input but a 10 W adapter in the box. Those specifications do not establish runtime on either phone. The Redmi A5 comparison below covers another 4G option.</p>\n<details><summary>Does the P4s Lite support 5G?</summary><p>No. Check the exact model name on the listing: realme sells the P4s 5G and P4 Lite 5G under different names.</p></details>\n<p><a href="https://www.realme.com/in/realme-p4s-lite/specs">India manufacturer specifications</a> · <a href="https://infinixmobiles.in/products/smart-20">Comparison source</a>.</p></section>' + intro
    if card["model_key"] == "vivo|x500 pro max":
        price_note += (
            '<p>India launch prices announced by vivo on 3 December 2026: '
            '₹1,64,999 for 12 GB + 256 GB and ₹1,79,999 for 12 GB + 512 GB. '
            '<a href="https://vivonewsroom.in/press-release/vivo-x500-series-with-advanced-motion-imaging-capabilities-and-originos-7-now-on-sale-with-no-cost-emi-and-exchange-offers/">vivo India sale announcement</a>. '
            '<a href="https://shop.vivo.com/in/product/10384?from=X500+Pro+Max">Check vivo Store</a>.</p>'
        )
    if card["model_key"] == "samsung|galaxy f70 5g":
        intro = """<section id="buyer-verdict"><h2>Who should buy the Galaxy F70 5G?</h2>
<p><strong>Consider the base F70 5G if you specifically want a 50 MP main camera with optical image stabilization.</strong> Samsung calls that feature No Shake Cam. It is not a promise of blur-free results. The reviewed SM-E176E lists 5,000 mAh and up to 25 W charging.</p>
<h3>Which India variant?</h3><p>The two reviewed Samsung India options are 4 GB + 128 GB and 6 GB + 128 GB. Choose 6 GB to get more physical RAM without changing storage. Check the exact model code and box contents before paying; a listing does not establish stock.</p>
<h3 id="buyer-comparison">Galaxy F70 5G vs Galaxy F70 Pro 5G</h3><p>The <a href="/phones/samsung-galaxy-f70-pro-5g/">F70 Pro</a> lists 6,000 mAh and 45 W, and has a reviewed 8 GB + 256 GB model. Compare for battery capacity or storage, not because the base F70 shares its name.</p>
<details><summary>Does the base F70 include a 25 W charger?</summary><p>Samsung describes the compatible 25 W charger as sold separately. Compare the exact package, not just the maximum rate.</p></details>
<p><a href="https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70-5g-bold-black-128gb-sm-e176ezkains/">Samsung India 4/128 source</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70-5g-bold-black-128gb-sm-e176ezkbins/">Samsung India 6/128 source</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70-pro-5g-alpha-black-256gb-sm-e476bzkgins/">Samsung India Pro comparison source</a></p></section>""" + intro
    if card["model_key"] == "vivo|x500 pro max":
        intro = """<section id="buyer-verdict"><h2>Who should buy the vivo X500 Pro Max?</h2>
<p><strong>Consider it if you want a larger 6.85-inch display and a built-in stabilized 200 MP telephoto without buying a foldable.</strong> vivo lists 7,800 mAh typical and 7,605 mAh rated. That does not tell you how many hours it will last.</p>
<h3>Which India variant?</h3><p>Both 256 GB and 512 GB configurations have 12 GB of physical RAM. Choose 512 GB if you routinely keep large video files on the phone.</p>
<h3 id="buyer-comparison">Should you choose the smaller X500 Pro?</h3><p>The India X500 Pro has a 6.36-inch display and a dedicated 64 MP stabilized telephoto; its listed configuration is 12 GB + 256 GB. The Pro Max adds the larger screen, 512 GB option and a different telephoto. Compare practical framing and screen size rather than megapixels alone.</p>
<details><summary>Is the 200 MP telephoto an accessory?</summary><p>No. It is part of the phone. The compatible telephoto extender is separate from the built-in lens and is not in the standard phone box.</p></details>
<p><a href="https://www.vivo.com/in/products/param/x500-pro-max">vivo India Pro Max specifications</a> · <a href="https://www.vivo.com/in/products/param/x500-pro">vivo India X500 Pro specifications</a></p></section>""" + intro
    if card["model_key"] == "vivo|x fold6":
        intro = """<section id="buyer-verdict"><h2>Who should buy the vivo X Fold6?</h2>
<p><strong>Consider it if you regularly need the 8.02-inch inner screen for documents or two apps side by side.</strong> The 6.51-inch cover screen handles quicker tasks without unfolding. The India phone has 6,900 mAh typical and 6,670 mAh rated capacity.</p>
<h3>Which India variant?</h3><p>vivo India lists 12 GB + 512 GB in Prism Black and Nebula Teal. Both colour choices have the same storage and RAM in the reviewed India configuration.</p>
<h3 id="buyer-comparison">Do you need the fold-out screen?</h3><p>If not, the <a href="/phones/new-india-mobiles/vivo-x500-pro-max/">X500 Pro Max</a> has a single 6.85-inch screen, a larger 7,800 mAh typical battery and a dedicated 200 MP telephoto. On X Fold6, 200 MP refers to the main camera; the separate stabilized telephoto is 50 MP. Compare how you shoot rather than treating resolution as an image-quality score.</p>
<p><a href="https://www.vivo.com/in/products/param/x-fold6">vivo India X Fold6 specifications</a> · <a href="https://shop.vivo.com/in/product/10372">vivo India variants</a> · <a href="https://www.vivo.com/in/products/param/x500-pro-max">vivo India X500 Pro Max specifications</a></p></section>""" + intro
    if card["model_key"] == "oppo|find x10 pro max":
        intro = """<section id="buyer-verdict"><h2>Who should buy the OPPO Find X10 Pro Max?</h2>
<p><strong>Consider the India Pro Max if you often use the ultrawide or prefer the larger 6.78-inch screen.</strong> Its stated 200 MP ultrawide differs from the standard X10's 50 MP ultrawide. Both have a 200 MP main and dedicated 200 MP telephoto, so do not choose by the headline megapixel count alone.</p>
<h3>Which India variant?</h3><p>OPPO lists CPH2913 in 12 GB + 512 GB. If you only need 256 GB, the <a href="/phones/new-india-mobiles/oppo-find-x10/">standard India Find X10</a> gives you that option at the same physical RAM.</p>
<h3 id="buyer-comparison">Does Pro Max have a larger typical battery?</h3><p>No. They both list 8,000 mAh typical and up to 80 W wired and 50 W wireless charging. The Pro Max's other optical difference is the stated 3× versus 2.8× telephoto zoom. Those specifications do not guarantee better photos or longer runtime.</p>
<p><a href="https://www.oppo.com/in/articles/find-x10-series/find-x10-pro-max-details/">OPPO India Pro Max variant and comparison evidence</a></p></section>""" + intro
    if card["model_key"] == "oppo|find x10":
        intro = """<section id="buyer-verdict"><h2>Who should buy the OPPO Find X10?</h2>
<p><strong>Choose the India Find X10 if you want the 200 MP main and dedicated 200 MP telephoto without the larger Pro Max display.</strong> The India model code is CPH2911. Its 50 MP ultrawide is the main camera-system trade-off versus the Pro Max's 200 MP ultrawide.</p>
<h3>Which India variant?</h3><p>Both variants have 12 GB of physical RAM. Pick 256 GB if you primarily stream and back up photos; pick 512 GB if you save large videos locally.</p>
<h3 id="buyer-comparison">Find X10 or Find X10 Pro Max?</h3><p>Both India models list 8,000 mAh typical, up to 80 W wired charging and up to 50 W wireless charging. Compare the <a href="/phones/new-india-mobiles/oppo-find-x10-pro-max/">Pro Max</a> if you specifically want a bigger screen, the higher-resolution ultrawide or the stated 3× instead of 2.8× optical zoom. Those figures do not measure photo quality or battery runtime.</p>
<p><a href="https://www.oppo.com/in/articles/find-x10-series/find-x10-details/">OPPO India Find X10 and Pro Max evidence</a></p></section>""" + intro
    if card["model_key"] == "redmi|17c 5g":
        intro += """<section id="buyer-verdict"><h2>Who should buy the Redmi 17C 5G?</h2>
<p><strong>Consider it for everyday 5G use if you want a newer starting software version.</strong> Xiaomi India lists HyperOS 3 based on Android 16, a 6,000 mAh typical battery, a 33 W charger in the box and up to 10 W reverse charging. Its 6.9-inch display is HD+ (1600 × 720), not Full HD+; choose a sharper screen if you read a lot of small text.</p>
<h3>Which India variant?</h3><p>Both options have 128 GB storage. Choose 6 GB of physical RAM over 4 GB if you often switch between several apps. Xiaomi's advertised extended memory uses storage and is not extra physical RAM. A microSD card can add up to 1 TB of storage.</p>
<h3 id="buyer-comparison">Redmi 17C 5G vs Redmi 15C 5G</h3><p>Both India models list a Dimensity 6300, 6,000 mAh typical battery, and a 33 W charger in the box. The 17C starts on Android 16, versus Android 15 on the 15C. If your priority is more physical memory, the 15C is also listed in an 8 GB + 128 GB configuration, compared with up to 6 GB physical RAM on the 17C. Xiaomi advertises two years of OS updates and four years of security updates for each; this is the stated policy, not an independent check of either phone's current software.</p>
<p>Sources: <a href="https://www.mi.com/in/product/redmi-17c-5g/specs/">Xiaomi India 17C specs</a> · <a href="https://www.mi.com/in/product/redmi-17c-5g/">17C software policy</a> · <a href="https://www.mi.com/in/product/redmi-15c-5g/specs/">15C specs</a> · <a href="https://www.mi.com/in/product/redmi-15c-5g/">15C software policy</a>.</p></section>"""
    if card["model_key"] == "vivo|v80":
        intro += """<section id="buyer-verdict"><h2>Who should buy the vivo V80?</h2>
<p><strong>Consider it for portraits and travel video.</strong> The India model has a dedicated 50 MP stabilized telephoto alongside its 50 MP main camera. The telephoto gives you a tighter frame without moving closer. The 8 MP ultrawide has fixed focus, so don't choose this phone for close-up work with that lens.</p>
<h3>Which India variant?</h3><p>All three India configurations have 8 GB of RAM: 128 GB is the starting option, 256 GB is useful for regular video, and 512 GB is the largest option if you keep footage on the phone. There is no microSD expansion.</p>
<h3 id="buyer-comparison">vivo V80 vs vivo V60</h3><p>Both list a 50 MP OIS telephoto and 90 W wired charging. The V80 has a 7,200 mAh typical battery (7,015 mAh rated minimum) and weighs 203 g without its display film; the V60 lists 6,500 mAh typical and weighs 192–201 g depending on colour. Choose the V80 for the larger listed battery and UFS 3.1 storage; the V60 is the lighter option and retains a dedicated stabilized telephoto. Battery capacities are not measured runtimes.</p>
<p>Sources: <a href="https://www.vivo.com/in/products/param/v80">vivo India V80 specifications</a> · <a href="https://vivonewsroom.in/press-release/vivo-v80-with-4k-cinematic-video1-zeiss-co-engineered-imaging5-and-ai-creativity15-now-on-sale/">vivo India variant announcement</a> · <a href="https://www.vivo.com/in/products/param/v60">vivo India V60 specifications</a>.</p></section>"""
    if card["model_key"] == "vivo|s2 fe":
        vivo_s2_specs = "https://www.vivo.com/in/products/param/s2-fe"
        vivo_t5_specs = "https://www.vivo.com/in/products/param/t5-pro-5g?id=829"
        intro += f"""<section id="buyer-verdict"><h2>Who should choose the vivo S2 FE?</h2>
<p>Choose it if your first priority is battery capacity and you want an AMOLED screen. Vivo India lists 10,000 mAh typical and 9,800 mAh rated. It supports up to 44 W charging, not the faster charging of some smaller-battery alternatives. Battery capacity alone does not establish runtime. <a href="{vivo_s2_specs}" rel="noopener nofollow">vivo India specifications</a>.</p></section>
<section id="buyer-comparison"><h2>S2 FE or T5 Pro 5G?</h2>
<p>Consider the <a href="/phones/vivo-t5-pro-5g/">vivo T5 Pro 5G</a> if charging speed is the priority. Its India specification lists 9,020 mAh and up to 90 W, versus the S2 FE's 10,000 mAh typical and up to 44 W. These are manufacturer specifications, not measured charging times. <a href="{vivo_t5_specs}" rel="noopener nofollow">T5 Pro India specifications</a>.</p></section>
<section id="buyer-variants"><h2>Choose an India variant</h2><ul><li><strong>6 GB + 128 GB</strong>: Consider it if you do not need simultaneous video from the front and back cameras.</li><li><strong>8 GB + 128 GB</strong>: Same storage and more physical RAM; the maker lists Dual View video for this variant only.</li></ul><p><a href="{vivo_s2_specs}" rel="noopener nofollow">India variant and mode footnotes</a>.</p></section>
<section id="buyer-faq"><h2>Buyer FAQ</h2><details><summary>Why are there two battery figures?</summary><p>10,000 mAh is typical and 9,800 mAh is rated for the S2 FE. They describe the same India phone under different capacity definitions. <a href="{vivo_s2_specs}" rel="noopener nofollow">Manufacturer battery source</a>.</p></details></section>"""
    body = (
        '<p class="cr-crumb"><a href="/">Home</a> / <a href="' + HUB +
        '">New India mobiles</a> / ' + escape(name) + '</p>'
        '<article class="cr-detail"><h1>' + escape(name) + '</h1>'
        + intro
        + visual
        + '<span hidden data-research-art="' + escape(card["research_art_url"], quote=True) + '"></span>'
        + '<h2>Specifications</h2>' +
        (sheet if sheet else
         '<p>Manufacturer model source is recorded; technical fields are pending '
         'source-by-source verification. Do not assume missing specifications.</p>') +
        '<h2>Price and availability</h2>'
        + price_note + ("" if fold6 else dated_note) + '<h2>Check retailer listings</h2><ul>' + links + '</ul>'
        '<p><a href="' + escape(card["manufacturer_page"], quote=True) +
        '" rel="noopener noreferrer" target="_blank">Official manufacturer page '
        '(specifications and the maker\'s own product photos)</a></p>'
        '<p>Search results are not verified SKU listings and do not constitute '
        'a price comparison. As an Amazon Associate I earn from qualifying purchases.</p>'
        + editorial + '</article>'
    )
    key = card["model_key"]
    if key == "motorola|signature 27":
        body = body.replace("<h2>Price and availability</h2>",
                            '<h2 id="signature27-price">Price and availability</h2>', 1)
    if key in {"oppo|f35 5g", "oppo|f35 pro 5g"}:
        from python.phone_buyer_rollout import REGIONAL_BUYER_NOTES, render as render_buyer
        note = REGIONAL_BUYER_NOTES[key]
        retail = [part.removeprefix("<li>") for part in links.split("</li>") if part]
        guide = render_buyer(note, name, retail, sheet, "", model_key=key)
        checked = _human_date(card["research_checked_at"])
        body = (
            '<p class="cr-crumb"><a href="/">Home</a> / <a href="' + HUB
            + '">New India mobiles</a> / ' + escape(name) + '</p>'
            + '<article class="cr-detail"><h1>' + escape(name) + '</h1>'
            + '<p class="cr-eyebrow">India buying guide</p>'
            + '<span hidden data-research-art="' + escape(card["research_art_url"], quote=True) + '"></span>'
            + guide
            + '<section><h2>How we checked this model</h2><p>Specifications last checked '
            + checked + '. <a href="' + escape(card["manufacturer_page"], quote=True)
            + '">India manufacturer source</a>. Coupon World did not lab-test this phone. '
            + 'Retailer links open searches, not verified offers. As an Amazon Associate I earn from qualifying purchases.</p></section></article>'
        )
    description = (
        "Karbonn Rebel 4G India specifications, manufacturer and hands-on sources, "
        "reported launch price and how it differs from the Rebel Pro."
        if rebel else name + " specifications for India, each linked to the maker's own India page, "
        "with retailer search links" + ("; dated vivo Store and Flipkart prices." if fold6
                                        else ". No price is shown until one is verified.")
    )
    html = doc(name + (" India: Buying Advice, Variants & Specs" if key in {"oppo|f35 5g", "oppo|f35 pro 5g"} else " — manufacturer-source India specifications"),
               description, route, body, schema(name, route, "phones"))
    if key in INDEXABLE_MODELS:
        return html
    return html.replace('name="robots" content="index,follow"',
                        'name="robots" content="noindex,follow"', 1)


def publish_recent(destination: Path) -> dict:
    payload = build_recent()
    from python.mobile_research_catalogue import apply_representative_illustrations
    from python.phone_graphics_evidence import enrich
    from python.phone_spec_completeness_reviews import enrich as audit_specs
    for card in payload["model_cards"]:
        enrich(card)
        audit_specs(card)
    apply_representative_illustrations(ROOT, payload["model_cards"], intake=True)
    count = publish_art(destination, payload["model_cards"])
    if count != len(APPROVED):
        raise ValueError("Missing model illustrations")
    for card in payload["model_cards"]:
        path = destination / detail_route(card["model_key"]).lstrip("/") / "index.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_detail_page(card), encoding="utf-8")
    # Old URLs that were renamed: keep them working for visitors and search
    # engines with a noindex page that points to the new address.
    for old, new in LEGACY_ROUTES.items():
        stub = destination / old.lstrip("/") / "index.html"
        stub.parent.mkdir(parents=True, exist_ok=True)
        stub.write_text(_redirect_page(new), encoding="utf-8")
    target = destination / "data" / PUBLIC_DATA_NAME
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    page = destination / HUB.lstrip("/") / "index.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    for card in payload["model_cards"]:
        slug = detail_route(card["model_key"]).rstrip("/").rsplit("/", 1)[-1]
        relative = Path("assets/phone-illustrations/recent-india-pairs") / f"{slug}.webp"
        target_image = destination / relative
        if not target_image.is_file():
            target_image.parent.mkdir(parents=True, exist_ok=True)
            if (ROOT / relative).is_file():
                copyfile(ROOT / relative, target_image)
    page.write_text(_hub(payload["model_cards"]), encoding="utf-8")
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    sitemap = destination / "sitemap.xml"
    tree = ET.parse(sitemap)
    root = tree.getroot()
    existing = {loc.text for loc in root.findall(f"{{{ns}}}url/{{{ns}}}loc")}
    approved_routes = [HUB] + [
        detail_route(card["model_key"]) for card in payload["model_cards"]
        if card["model_key"] in INDEXABLE_MODELS
    ]
    for route in approved_routes:
        url = SITE + route
        if url in existing:
            raise ValueError("Recent manufacturer URL duplicated in sitemap: " + route)
        item = ET.SubElement(root, f"{{{ns}}}url")
        ET.SubElement(item, f"{{{ns}}}loc").text = url
        existing.add(url)
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    print(len(payload["model_cards"]), "recent manufacturer-sourced India phone models available in research")
    return payload

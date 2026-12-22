#!/usr/bin/env python3
"""
Coupon World AI OS
Static Product Page Generator v0.1

Creates:
    products/<slug>-<asin>/index.html

Rules:
- Uses only existing coupons.json fields
- Does not invent price, discount, rating, reviews, stock, or urgency
- Unavailable products receive noindex,follow
- Dry-run by default; use --write to generate
"""

import argparse
import html
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "coupons.json"
OUT = ROOT / "products"

# Preserve already-published product URLs when titles change.
LEGACY_PRODUCT_PATHS = {
    "17": "amazon-in-fashion-fest-17",
}
SITE = "https://coupon-world.in"

from mobile_page_evidence import render_mobile_evidence

from multi_retailer_page_renderer import (
    MULTI_RETAILER_CSS,
    couponworld_product_id,
    load_multi_retailer_products,
    render_multi_retailer_section,
)
from cta_eligibility import evaluate_offer
from retailer_product_registry import get_retailer_product

MULTI_RETAILER_PRODUCTS = load_multi_retailer_products()


def clean(value):
    return "" if value is None else " ".join(str(value).strip().split())


def slugify(value, max_length=70):
    value = clean(value).lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = value.strip("-") or "product"

    if len(value) > max_length:
        value = value[:max_length].rstrip("-")

    return value


def load_products():
    data = json.loads(DB.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("coupons.json must contain a list")
    return [p for p in data if isinstance(p, dict)]


def page_dir(product):
    identity = str(
        product.get("id")
        or product.get("sl_no")
        or product.get("asin")
        or ""
    )

    legacy_path = LEGACY_PRODUCT_PATHS.get(identity)

    if legacy_path:
        return OUT / legacy_path

    asin = clean(product.get("asin")).lower()
    suffix = asin or str(product.get("id") or product.get("sl_no") or "item")
    return OUT / f"{slugify(product.get('title'))}-{suffix}"


def page_url(product):
    rel = page_dir(product).relative_to(ROOT).as_posix()
    return f"{SITE}/{rel}/"


def excerpt(text, limit=160):
    text = clean(text)
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"




PRODUCT_FAMILIES = {
    "earbuds": (
        "earbud",
        "earbuds",
        "tws",
        "buds air",
        "airpods",
    ),
    "headphones": (
        "headphone",
        "headphones",
        "headset",
        "rockerz",
    ),
    "smartphones": (
        "iphone",
        "smartphone",
        "galaxy m",
        "redmi note",
        "redmi 13",
        "nord ce",
        "5g phone",
        "mobile phone",
    ),
    "phone-accessories": (
        "phone case",
        "mobile case",
        "screen protector",
        "charger",
        "charging cable",
        "power bank",
    ),
    "tablet-accessories": (
        "keyboard case",
        "folio cover",
        "tablet case",
        "tab a",
    ),
    "smartwatches": (
        "smartwatch",
        "smart watch",
    ),
    "telescope-accessories": (
        "telescope cover",
        "telescope case",
        "telescope bag",
    ),
    "telescopes": (
        "newtonian reflector",
        "reflector telescope",
        "telescope 235x",
        "76700 telescope",
    ),
    "projectors": (
        "projector",
        "planetarium",
        "nebula lamp",
    ),
    "storage-media": (
        "micro sd",
        "microsd",
        "memory card",
        "sd card",
    ),
    "musical-keyboards": (
        "musical keyboard",
        "mini keyboard",
        "37 keys",
        "61 keys",
        "electronic keyboard",
    ),
    "computer-keyboards": (
        "wireless usb keyboard",
        "keyboard and mouse combo",
        "computer keyboard",
        "gaming keyboard",
    ),
    "stationery": (
        "stationery",
        "notebook",
        "gel pen",
        "pens",
    ),
    "tshirts": (
        "t-shirt",
        "t shirt",
        "tee",
    ),
    "shoes": (
        "sneaker",
        "sneakers",
        "running shoe",
        "shoes",
        "footwear",
    ),
    "bottles": (
        "bottle",
        "thermosteel",
        "water bottle",
    ),
    "storage-organizers": (
        "storage organizer",
        "storage organisers",
        "storage basket",
        "storage baskets",
        "organizer",
        "organiser",
    ),
    "appliance-stands": (
        "appliance roller",
        "washing machine stand",
        "refrigerator stand",
        "moving base",
        "mobile dolly",
    ),
    "tools": (
        "electric drill",
        "angle grinder",
        "grinding wheel",
        "cutting blade",
        "tool kit",
    ),
    "supplements": (
        "tablets",
        "supplement",
        "cal mag",
        "nutrilite",
        "vitamin",
    ),
    "contact-lens-care": (
        "contact lens solution",
        "lens solution",
    ),
    "dumbbells": (
        "dumbbell",
        "dumbbells",
        "weights",
    ),
    "fitness-equipment": (
        "pull up bar",
        "resistance band",
        "fitness equipment",
        "exercise equipment",
    ),
    "backpacks": (
        "backpack",
        "rucksack",
    ),
    "trolley-bags": (
        "trolley bag",
        "luggage",
        "suitcase",
    ),
    "watches": (
        "analog watch",
        "wrist watch",
    ),
    "skincare": (
        "skincare",
        "skin care",
        "face wash",
        "moisturizer",
        "serum",
    ),
    "makeup": (
        "makeup",
        "lipstick",
        "foundation",
        "mascara",
    ),
    "microwave-ovens": (
        "microwave oven",
        "microwave",
    ),
    "induction-cooktops": (
        "induction cooktop",
        "induction stove",
    ),
    "ceiling-fans": (
        "ceiling fan",
    ),
    "trimmers": (
        "trimmer",
        "grooming kit",
    ),
    "computer-mice": (
        "wireless mouse",
        "computer mouse",
    ),
    "speakers": (
        "bluetooth speaker",
        "speaker",
        "echo dot",
    ),
    "cameras": (
        "camera",
        "cctv",
        "security camera",
        "baby monitor",
    ),
}


def searchable_text(product):
    return " ".join(
        [
            clean(product.get("title")),
            clean(product.get("category")),
        ]
    ).lower()


def detect_family(product):
    text = searchable_text(product)

    best_family = ""
    best_score = 0

    for family, phrases in PRODUCT_FAMILIES.items():
        score = 0

        for phrase in phrases:
            phrase = phrase.lower()

            if phrase in text:
                score += len(phrase.split()) * 10
                score += len(phrase)

        if score > best_score:
            best_family = family
            best_score = score

    return best_family


def related(product, products, limit=4):
    current_id = str(
        product.get("id")
        or product.get("sl_no")
        or product.get("asin")
        or ""
    )

    family = detect_family(product)

    if not family:
        return []

    candidates = []

    for candidate in products:
        candidate_id = str(
            candidate.get("id")
            or candidate.get("sl_no")
            or candidate.get("asin")
            or ""
        )

        if candidate_id == current_id:
            continue

        if candidate.get("active") is False:
            continue

        if detect_family(candidate) != family:
            continue

        candidates.append(candidate)

    return candidates[:limit]



OFFICIAL_SPECS_FILE = ROOT / "data" / "official_specs.json"
PRODUCT_KNOWLEDGE_FILE = ROOT / "data" / "product_knowledge.json"

def load_published_product_ids() -> set[str]:
    if not PRODUCT_KNOWLEDGE_FILE.exists():
        return set()

    try:
        payload = json.loads(
            PRODUCT_KNOWLEDGE_FILE.read_text(encoding="utf-8")
        )
    except Exception:
        return set()

    products = payload.get("products", [])
    if not isinstance(products, list):
        return set()

    return {
        str(item.get("product_id") or "").strip()
        for item in products
        if isinstance(item, dict)
        and str(item.get("product_id") or "").strip()
    }

def load_verified_intelligence_index() -> dict[str, dict]:
    if not OFFICIAL_SPECS_FILE.exists():
        return {}

    published_ids = load_published_product_ids()
    if not published_ids:
        return {}
    try:
        payload = json.loads(OFFICIAL_SPECS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}
    products = payload.get("products", [])
    if not isinstance(products, list):
        return {}
    index = {}
    for item in products:
        if not isinstance(item, dict):
            continue
        product_id = str(item.get("product_id") or "").strip()
        semantic = item.get("semantic_consolidation", {})
        if not product_id or not isinstance(semantic, dict):
            continue
        if product_id not in published_ids:
            continue
        if semantic.get("status") != "ready_for_review":
            continue
        validation = semantic.get("validation", {})
        if not isinstance(validation, dict) or validation.get("status") != "passed":
            continue
        result = semantic.get("result", {})
        facts = result.get("facts", []) if isinstance(result, dict) else []
        safe_facts = [
            f for f in facts
            if isinstance(f, dict)
            and f.get("requires_review") is False
            and str(f.get("conflict_status") or "none") == "none"
        ]
        if safe_facts:
            index[product_id] = {"facts": safe_facts}
    return index

VERIFIED_INTELLIGENCE = load_verified_intelligence_index()

def render_verified_intelligence(product: dict) -> str:
    product_id = str(
        product.get("id") or product.get("sl_no") or product.get("asin") or ""
    ).strip()
    data = VERIFIED_INTELLIGENCE.get(product_id)
    if not data:
        return ""

    preferred = [
        "noise_cancellation_depth",
        "driver_dimension",
        "battery_playback_duration",
        "microphone_count",
        "bluetooth_version",
        "ingress_protection_rating",
        "audio_codecs",
        "charging_interface",
        "battery_capacity",
        "charging_duration",
        "supported_translation_languages_count",
        "audio_certification",
    ]
    facts = data.get("facts", [])
    by_key = {
        str(f.get("canonical_key") or ""): f
        for f in facts if isinstance(f, dict)
    }
    ordered = [by_key[k] for k in preferred if k in by_key]
    if not ordered:
        return ""

    highlights = ordered[:6]
    lis = "".join(
        "<li>" + html.escape(str(f.get("normalized_summary") or "")) + "</li>"
        for f in highlights
        if str(f.get("normalized_summary") or "").strip()
    )
    rows = "".join(
        "<tr><th>"
        + html.escape(str(f.get("canonical_key") or "").replace("_", " ").title())
        + "</th><td>"
        + html.escape(str(f.get("normalized_summary") or ""))
        + "</td></tr>"
        for f in ordered
        if str(f.get("normalized_summary") or "").strip()
    )
    return (
        '<section class="verified-intelligence">'
        '<span class="verified-badge">Verified intelligence</span>'
        '<h2>Key product facts</h2>'
        '<p class="intel-note">Built from validated official-source evidence.</p>'
        + ('<ul class="intel-highlights">' + lis + '</ul>' if lis else '')
        + ('<div class="spec-table-wrap"><table class="spec-table"><tbody>'
           + rows + '</tbody></table></div>' if rows else '')
        + '</section>'
    )


PHONE_SPECS_FILE = ROOT / "data" / "product_page_phone_specs.json"


def load_phone_specs() -> dict[str, dict]:
    try:
        payload = json.loads(PHONE_SPECS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}
    products = payload.get("products")
    return products if isinstance(products, dict) else {}


PHONE_SPECS = load_phone_specs()


def render_phone_specs(product: dict) -> str:
    entry = PHONE_SPECS.get(str(product.get("id") or "").strip())
    if not isinstance(entry, dict):
        return ""
    source = str(entry.get("source_url") or "")
    if not source.startswith("https://"):
        return ""
    rows = "".join(
        "<tr><th>" + html.escape(str(label)) + "</th><td>" + html.escape(str(value)) + "</td></tr>"
        for label, value in entry.get("specs") or []
        if str(label).strip() and str(value).strip()
    )
    if not rows:
        return ""
    host = urlsplit(source).hostname or source
    note = entry.get("note")
    research = str(entry.get("research_page") or "")
    return (
        '<section class="phone-specs" data-spec-source="manufacturer">'
        "<h2>Technical specifications</h2>"
        + (f'<p class="intel-note">{html.escape(str(note))}</p>' if note else "")
        + '<div class="spec-table-wrap"><table class="spec-table"><tbody>'
        + rows
        + "</tbody></table></div>"
        + '<p class="intel-note">Source: <a href="' + html.escape(source) + '" rel="nofollow noopener">'
        + html.escape(host) + "</a> (manufacturer), checked "
        + html.escape(str(entry.get("checked_on") or "")) + ". Confirm the exact variant on the retailer page before buying.</p>"
        + (f'<p><a href="{html.escape(research)}">Open the full Coupon World research page →</a></p>' if research.startswith("/") else "")
        + "</section>"
    )


def render(product, products):
    multi_retailer_html = render_multi_retailer_section(
        product,
        MULTI_RETAILER_PRODUCTS,
    )
    title = clean(product.get("title")) or "Product"
    brand = clean(product.get("brand"))
    category = clean(product.get("category")) or "Deals"
    description = clean(product.get("description")) or (
        f"{title} is listed on Coupon World. Check the retailer site for current details."
    )
    # Product pages use neutral wording; retailer names remain available in
    # verified recommendation cards and are never copied into public SEO text.
    for term in ("Amazon India", "Amazon IN", "View on Amazon",
                 "Check latest price on Amazon", "Check price on Amazon",
                 "latest Amazon deals"):
        description = description.replace("the " + term, "the retailer").replace(term, "the retailer")
    asin = clean(product.get("asin")).upper()
    image = clean(product.get("image"))
    link = clean(product.get("link"))

    def valid_number(value):
        try:
            number = float(value)
            return number if number > 0 else None
        except (TypeError, ValueError):
            return None

    # Historical catalogue prices must never be presented as current offers.
    # Only the existing verified exact-variant retailer decision below may
    # supply a public selling price or Google Offer structured data.
    price = None
    mrp = None

    discount_percent = None
    if price is not None and mrp is not None and mrp > price:
        discount_percent = round(((mrp - price) / mrp) * 100)

    if price is not None:
        price_parts = [
            f'<span class="current-price">{price:,.0f}</span>'
        ]

        if mrp is not None and mrp > price:
            price_parts.append(
                f'<span class="mrp">MRP {mrp:,.0f}</span>'
            )

        if discount_percent is not None:
            price_parts.append(
                f'<span class="discount">{discount_percent}% off</span>'
            )

        price_html = (
            '<div class="price-box">'
            + "".join(price_parts)
            + '</div>'
        )
    else:
        price_html = (
            '<div class="price-unavailable">'
            'Price currently unavailable'
            '</div>'
        )

    category_key = category.lower().strip()
    category_placeholders = {
        "mobiles": "mobiles.svg",
        "mobile": "mobiles.svg",
        "smartphones": "mobiles.svg",
        "electronics": "electronics.svg",
        "laptops": "laptops.svg",
        "computers": "laptops.svg",
        "audio": "audio.svg",
        "headphones": "audio.svg",
        "speakers": "audio.svg",
        "fashion": "fashion.svg",
        "home & kitchen": "home-kitchen.svg",
        "home and kitchen": "home-kitchen.svg",
        "beauty": "beauty.svg",
        "grocery": "grocery.svg",
        "appliances": "appliances.svg",
    }
    placeholder_file = category_placeholders.get(
        category_key,
        "default.svg",
    )
    placeholder_image = (
        f"../../assets/images/categories/{placeholder_file}"
    )
    active = product.get("active") is not False
    # Legacy stock labels are not proof of current retailer availability.
    availability = "Current price and stock not verified"

    canonical = page_url(product)
    # Legacy pages remain available via direct URLs and internal links, but
    # should not compete with reviewed phone pages for Google indexing.
    robots = "noindex,follow"
    meta = excerpt(description)

    schema = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": title,
        "description": description,
        "category": category,
        "sku": asin,
        "url": canonical,
    }
    if brand:
        schema["brand"] = {"@type": "Brand", "name": brand}
    if image:
        schema["image"] = image

    display_image = image or placeholder_image

    media = (
        f'<img src="{html.escape(display_image)}" '
        f'alt="{html.escape(title)}" '
        'loading="eager" fetchpriority="high" decoding="async">'
    )

    # A catalogue link is not a current offer. Keep the page fail-closed
    # until the existing exact-variant/retailer/freshness/stock validator
    # below returns VERIFIED_BUYABLE.
    cta = '<span class="cta disabled">Current price and stock not verified.</span>'


    multi_product_id = couponworld_product_id(product)

    multi_data = (
        MULTI_RETAILER_PRODUCTS.get(multi_product_id)
        if multi_product_id else None
    )

    best_multi_offer = (
        multi_data.get("best_offer")
        if isinstance(multi_data, dict) else None
    )

    best_retailer = str((best_multi_offer or {}).get("retailer") or "").strip().lower()
    registry_record = get_retailer_product(multi_product_id, best_retailer) or {}
    best_decision = evaluate_offer(
        best_multi_offer,
        product_id=multi_product_id,
        variant=str((multi_data or {}).get("variant") or ""),
        now=datetime.now(timezone.utc),
        expected_retailer_product_id=registry_record.get("retailer_product_id"),
    ) if isinstance(best_multi_offer, dict) else {"eligible": False}

    verified_offer = active and isinstance(best_multi_offer, dict) and best_decision.get("eligible") is True

    if verified_offer and active:
        # The existing eligibility gate checks identity, retailer, stock,
        # evidence freshness and exact variant. No new scoring or offer
        # policy is introduced here.
        robots = "index,follow"
        best_price = best_multi_offer.get("price")
        best_retailer = str(
            best_multi_offer.get("retailer") or ""
        ).strip().title()

        best_url = (
            best_multi_offer.get("affiliate_url")
            or best_multi_offer.get("product_url")
            or ""
        )

        if best_url and valid_number(best_price) is not None:
            schema["offers"] = {
                "@type": "Offer",
                "priceCurrency": "INR",
                "price": f"{float(best_price):.2f}",
                "availability": "https://schema.org/InStock",
                "url": best_url,
            }

        if best_price is not None:
            price_html = (
                '<div class="price-box">'
                f'<span class="current-price">₹{float(best_price):,.0f}</span>'
                '</div>'
            )

        availability = (
            f"Best verified offer on {best_retailer}"
            if best_retailer else
            "Best verified offer"
        )

        if best_url:
            cta = (
                f'<a class="cta" href="{html.escape(best_url)}" target="_blank" '
                'rel="nofollow sponsored noopener">'
                'View Best Verified Offer →</a>'
            )

    cards = []
    for item in related(product, products):
        href = "../../" + page_dir(item).relative_to(ROOT).as_posix() + "/"
        cards.append(
            f'<a class="related" href="{href}">'
            f'<strong>{html.escape(clean(item.get("title")))}</strong>'
            f'<span>{html.escape(clean(item.get("brand")) or clean(item.get("category")))}</span>'
            '</a>'
        )


    guide_html = ""

    family = detect_family(product)

    if family in {
        "earbuds",
        "headphones",
        "speakers",
    }:
        guide_html = (
            '<section>'
            '<h2>Wireless audio buying guide</h2>'
            '<p>Compare earbuds, headphones and Bluetooth speakers '
            'before choosing the format that fits your needs.</p>'
            '<p><a href="../../guides/wireless-audio-buying-guide/">'
            'Read the wireless audio buying guide'
            '</a></p>'
            '</section>'
        )

    elif family == "smartphones":
        guide_html = (
            '<section>'
            '<h2>Smartphone buying guide</h2>'
            '<p>Review storage, memory, display, battery, camera and '
            'connectivity information before choosing a phone.</p>'
            '<p><a href="../../guides/smartphone-buying-guide/">'
            'Read the smartphone buying guide'
            '</a></p>'
            '</section>'
        )

        if "iphone 17e" in title.casefold():
            guide_html += (
                '<section>'
                '<h2>Explore the complete iPhone 17e guide</h2>'
                '<p>See the full India specifications, official price reference, '
                'variant comparison and buying checklist for the iPhone 17e 512GB.</p>'
                '<p><a href="../../seo/apple-iphone-17e-512gb-india.html">'
                'Open the complete iPhone 17e 512GB guide →'
                '</a> · <a href="/phones/apple-iphone-17/">'
                'Compare with iPhone 17 specifications →'
                '</a></p>'
                '</section>'
            )

    elif family == "smartwatches":
        guide_html = (
            '<section>'
            '<h2>Smartwatch buying guide</h2>'
            '<p>Check phone compatibility, calling features, display, '
            'battery information and water resistance before choosing.</p>'
            '<p><a href="../../guides/smartwatch-buying-guide/">'
            'Read the smartwatch buying guide'
            '</a></p>'
            '</section>'
        )

    intelligence_html = render_phone_specs(product) + render_verified_intelligence(product) + render_mobile_evidence(product)

    related_html = ""
    if cards:
        related_html = (
            '<section><h2>Related products</h2>'
            '<div class="grid">' + "".join(cards) + '</div></section>'
        )

    return f"""<!doctype html>
<html lang="en">
<head>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-921WL91ZGW"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){{dataLayer.push(arguments);}}
gtag('js', new Date());
gtag('config', 'G-921WL91ZGW');
</script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} | Coupon World</title>
<meta name="description" content="{html.escape(meta)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{html.escape(canonical)}">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
<style>
body{{margin:0;font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:linear-gradient(180deg,#f5f8ff 0,#fff 46%,#f8fafc 100%);color:#172033}}
.wrap{{width:min(1120px,calc(100% - 36px));margin:auto}}
header{{background:linear-gradient(120deg,#101828 0%,#1d3557 62%,#f97316 145%);color:#fff;padding:20px 0;box-shadow:0 8px 24px rgba(16,24,40,.16)}}
header a{{color:#fff;text-decoration:none;font-weight:900;letter-spacing:.02em}}
.crumbs{{padding:26px 0 14px;color:#667085;font-size:14px}}
.crumbs a{{color:#475467;text-decoration:none;font-weight:700}}
.hero{{display:grid;grid-template-columns:minmax(280px,440px) 1fr;gap:34px;background:rgba(255,255,255,.96);border:1px solid #dbe3ef;border-radius:24px;padding:30px;box-shadow:0 18px 45px rgba(16,24,40,.10);overflow:hidden}}
.media{{min-height:360px;display:grid;place-items:center;background:radial-gradient(circle at 50% 18%,#fff 0,#edf4ff 48%,#dfe9f7 100%);border:1px solid #d8e3f2;border-radius:20px;overflow:hidden;padding:18px;box-shadow:inset 0 1px 0 rgba(255,255,255,.8)}}
.media img{{width:100%;height:100%;max-height:430px;object-fit:contain;filter:drop-shadow(0 16px 18px rgba(30,64,104,.15))}}
.placeholder{{display:flex;flex-direction:column;align-items:center;gap:10px;font-size:72px}}
.placeholder small{{font-size:14px;color:#68707d}}
.badge{{display:inline-block;padding:7px 12px;background:#fff1e8;color:#c2410c;border:1px solid #fed7aa;border-radius:999px;font-weight:800;font-size:13px}}
h1{{font-size:clamp(30px,4.4vw,52px);line-height:1.04;letter-spacing:-.035em;margin:16px 0;color:#101828}}
.meta{{display:flex;flex-wrap:wrap;gap:8px;color:#667085}}
.meta span{{background:#f2f4f7;border:1px solid #e4e7ec;border-radius:999px;padding:6px 10px;font-size:13px;font-weight:700}}
.status{{font-size:21px;font-weight:900;margin:18px 0;color:#1d3557}}
.price-box{{display:flex;align-items:center;flex-wrap:wrap;gap:12px;margin:24px 0 10px;padding:15px 16px;border:1px solid #cfe0f5;border-radius:16px;background:linear-gradient(135deg,#f3f8ff,#fff)}}
.current-price{{font-size:36px;font-weight:950;color:#0f2747}}
.mrp{{font-size:17px;color:#68707d;text-decoration:line-through}}
.discount{{font-size:15px;font-weight:800;color:#067647;background:#ecfdf3;padding:6px 10px;border-radius:999px}}
.price-unavailable{{font-size:18px;font-weight:800;color:#667085;margin:22px 0 8px}}
.cta{{display:inline-flex;padding:14px 22px;border-radius:13px;background:linear-gradient(135deg,#f97316,#ea580c);box-shadow:0 10px 18px rgba(234,88,12,.22);color:#fff;text-decoration:none;font-weight:900;transition:transform .18s ease,box-shadow .18s ease}}
.cta:hover{{transform:translateY(-2px);box-shadow:0 14px 24px rgba(234,88,12,.28)}}
.cta.disabled{{background:#cfd4dc;color:#667085}}
section{{margin:30px 0;background:rgba(255,255,255,.96);border:1px solid #e1e8f0;border-radius:20px;padding:26px;box-shadow:0 10px 28px rgba(16,24,40,.06)}}
section h2{{margin:0 0 10px;color:#13233b;letter-spacing:-.02em}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}}
.related{{border:1px solid #e1e8f0;border-radius:16px;padding:16px;color:#172033;text-decoration:none;display:grid;gap:8px;background:linear-gradient(180deg,#fff,#f8fbff);transition:transform .18s ease,border-color .18s ease,box-shadow .18s ease}}
.related:hover{{transform:translateY(-3px);border-color:#9bbce5;box-shadow:0 10px 22px rgba(30,64,104,.12)}}
.related span{{color:#667085;font-size:14px;font-weight:700}}
.note{{color:#68707d;font-size:13px;margin-top:14px}}
.verified-intelligence{{content-visibility:auto;contain-intrinsic-size:420px}}
.verified-badge{{display:inline-block;font-size:12px;font-weight:800;padding:5px 9px;border-radius:999px;background:#ecfdf3;color:#067647}}
.intel-note{{color:#68707d;font-size:14px}}
.intel-highlights{{display:grid;grid-template-columns:1fr 1fr;gap:10px 28px;padding-left:20px}}
.spec-table-wrap{{overflow-x:auto}}
.spec-table{{width:100%;border-collapse:collapse;margin-top:18px}}
.spec-table th,.spec-table td{{text-align:left;vertical-align:top;padding:11px 10px;border-top:1px solid #e5e7eb}}
.spec-table th{{width:34%;font-size:14px;color:#475467}}
.spec-table td{{font-size:15px}}
{MULTI_RETAILER_CSS}
footer{{padding:32px 0 44px;color:#667085;font-size:14px}}
@media(max-width:760px){{.wrap{{width:min(100% - 24px,1120px)}}.hero{{grid-template-columns:1fr;padding:18px;border-radius:18px}}.media{{min-height:260px}}.grid{{grid-template-columns:1fr 1fr}}.intel-highlights{{grid-template-columns:1fr}}h1{{font-size:clamp(30px,9vw,44px)}}}}
</style>
</head>
<body>
<header><div class="wrap"><a href="../../">Coupon World</a></div></header>
<main class="wrap">
<div class="crumbs"><a href="../../">Home</a> &rsaquo; {html.escape(category)} &rsaquo; {html.escape(title)}</div>
<article class="hero">
<div class="media">{media}</div>
<div>
<span class="badge">{html.escape(category)}</span>
<h1>{html.escape(title)}</h1>
<div class="meta">
{f'<span>Brand: {html.escape(brand)}</span>' if brand else ''}
{f'<span>ASIN: {html.escape(asin)}</span>' if asin else ''}
<span>Status: {html.escape(availability if verified_offer else ('Currently unavailable' if not active else 'Current price and stock not verified.'))}</span>
</div>
{price_html}
<div class="status">{html.escape(availability) if verified_offer else ('Currently unavailable' if not active else 'Current price and stock not verified.')}</div>
{cta}
<div class="note">Displayed price is based on the latest verified data available to Coupon World. Final price and availability are confirmed on the retailer site.</div>
</div>
</article>
{multi_retailer_html}
<section><h2>About this product</h2><p>{html.escape(description)}</p></section>
{intelligence_html}
{guide_html}
{related_html}
</main>
<footer><div class="wrap">Coupon World may earn a commission from qualifying purchases.</div><p class="affiliate-disclosure">As an Amazon Associate I earn from qualifying purchases.</p>
</footer>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--clean", action="store_true")
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    products = load_products()
    selected = products[:args.limit] if args.limit else products

    print("=" * 64)
    print("COUPON WORLD PRODUCT PAGE GENERATOR")
    print("=" * 64)
    print("Products found :", len(products))
    print("Pages planned  :", len(selected))
    print("Write mode     :", "YES" if args.write else "NO")

    for product in selected[:10]:
        print("PAGE |", product.get("id") or product.get("sl_no"), "|", page_dir(product).relative_to(ROOT))

    if len(selected) > 10:
        print("...and", len(selected) - 10, "more")

    if not args.write:
        print("\nDRY RUN: no pages generated.")
        return 0

    if args.clean and OUT.exists():
        shutil.rmtree(OUT)

    for product in selected:
        folder = page_dir(product)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(render(product, products), encoding="utf-8")

    print("\nGENERATION COMPLETE")
    print("Pages generated:", len(selected))
    print("Output folder  :", OUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())




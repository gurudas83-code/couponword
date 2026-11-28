"""Publish a small editorial set of source-linked phone fact pages.

This is a static publishing adapter on top of the existing public research
catalogue, NOT a new search, scoring, offer or recommendation engine.

Do not automatically publish all models: the editorial key set is deliberately
curated. New keys require a documented review of the existing source record.
"""
from __future__ import annotations

import html
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlencode, urlsplit
from xml.etree import ElementTree as ET

from python.page_feedback import markup as feedback_markup

SITE = "https://coupon-world.in"
HUB = "/phones/"
# Editorial selection from the existing official-evidence registry. Curated
# for actual smartphone-search intent, not generated from keyword permutations.
# A key can still be withheld by the strict source/field gate below.
CORE_EDITORIAL_KEYS = (
    "iqoo|neo 10",
    "motorola|signature",
    "nothing|phone 3a",
    "oneplus|13",
    "oneplus|13r",
    "redmi|note 14 5g",
    "samsung|galaxy a36 5g",
    "samsung|galaxy a37 5g",
    "samsung|galaxy a56 5g",
    "samsung|galaxy f36 5g",
    "samsung|galaxy f70e 5g",
    "samsung|galaxy m17 5g",
    "samsung|galaxy m17e 5g",
    "samsung|galaxy s24",
    "samsung|galaxy s25 fe",
    "samsung|galaxy s26 ultra",
    "vivo|t4x 5g",
    "vivo|t5 pro 5g",
    "vivo|t5x 5g",
    "vivo|v60",
)

# The reviewed additions are a *source allow-list*, not an SEO keyword
# multiplier or a change to the existing shopping identity/ranking engines.
# Each addition has a specific official manufacturer URL, explicit research
# limitations and a minimum substantial technical-data threshold. A partially
# verified research record is not promoted to exact-variant certification.
ROOT = Path(__file__).resolve().parents[1]
_REVIEW_FILE = ROOT / "data" / "phone_seo_editorial_reviews.json"
_REVIEW_PAYLOAD = json.loads(_REVIEW_FILE.read_text(encoding="utf-8"))
if _REVIEW_PAYLOAD.get("schema_version") != 1:
    raise RuntimeError("Unrecognized curated phone SEO source-review schema")
_REVIEW_ITEMS = _REVIEW_PAYLOAD.get("additions") or []
REVIEWED_ADDITIONS = {item["model_key"]: item for item in _REVIEW_ITEMS}
if len(REVIEWED_ADDITIONS) != 30 or len(_REVIEW_ITEMS) != 30:
    raise RuntimeError("Exactly 30 distinct additional manufacturer-source review records are required")
EDITORIAL_MODEL_KEYS = CORE_EDITORIAL_KEYS + tuple(REVIEWED_ADDITIONS)
if len(set(EDITORIAL_MODEL_KEYS)) != 50:
    raise RuntimeError("Phone SEO publication list must have 50 distinct model keys")

# Not all official-source research is an independently tested India-market
# device. Display only source-linked factual fields, never price/rank claims.
MIN_DOCUMENTED_FIELDS = 8
REQUIRED_SOURCE_SCHEME = "https"
FALLBACK_IMAGE = SITE + "/assets/coupon-world-og.svg"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def slug_for(card: dict) -> str:
    label = str(card["brand"]) + " " + str(card["model"])
    label = label.replace("+", " plus ")
    return re.sub(r"[^a-z0-9]+", "-", label.casefold()).strip("-")


def model_title(card: dict) -> str:
    return f'{card["brand"]} {card["model"]}'.strip()


def value_text(value: object) -> str:
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, list):
        return ", ".join(str(x) for x in value)
    if isinstance(value, (dict, tuple, set)):
        return ""
    return str(value if value is not None else "").strip()


def specification_label(key: str, item: dict, hindi: bool = False) -> str:
    value = value_text(item.get("value"))
    if key == "chipset" and re.search(r"ghz", value, re.I) and not re.search(r"snapdragon|exynos|dimensity|bionic|tensor|mediatek|unisoc", value, re.I):
        return "CPU क्लॉक (चिपसेट नाम अपुष्ट)" if hindi else "CPU clock (chipset name unconfirmed)"
    if "display_type" in key and re.search(r"colou?r depth|16m", value, re.I):
        return "स्क्रीन रंग गहराई" if hindi else "Display colour depth"
    return str(item.get("label") or key.replace("_", " ").title())


def specification_value(key: str, item: dict) -> str:
    value = value_text(item.get("value"))
    units = {"display_inches": "in", "display_refresh_max_hz": "Hz", "rear_main_mp": "MP",
             "rear_ultrawide_mp": "MP", "rear_telephoto_mp": "MP", "front_mp": "MP",
             "battery_mah_typical": "mAh", "wired_charging_max_w": "W",
             "security_support_years": "years", "os_upgrade_generations": "Android generations"}
    return value + " " + units[key] if key in units and re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value) else value


def dated(value: object) -> str | None:
    try:
        return date.fromisoformat(str(value or "")[:10]).isoformat()
    except ValueError:
        return None


def accepted_specs(card: dict) -> list[tuple[str, dict]]:
    result = []
    for key, item in (card.get("specifications") or {}).items():
        if not isinstance(item, dict):
            continue
        source = urlsplit(str(item.get("source_url") or ""))
        value = value_text(item.get("value"))
        if source.scheme != REQUIRED_SOURCE_SCHEME or not source.hostname or not value:
            continue
        result.append((str(key), item))
    return sorted(result, key=lambda row: str(row[1].get("label") or row[0]).casefold())


def eligible(card: dict) -> bool:
    # Existing 20 publisher-approved records preserve the original evidence
    # status contract. Additional models require a separately reviewed
    # manufacturer page and a stronger technical coverage gate, while retaining
    # their original public PARTIALLY_VERIFIED status and full limitations.
    key = card.get("model_key")
    specs = accepted_specs(card)
    if key in CORE_EDITORIAL_KEYS:
        return card.get("status") == "OFFICIAL_VERIFIED" and len(specs) >= MIN_DOCUMENTED_FIELDS
    review = REVIEWED_ADDITIONS.get(key)
    if not review or card.get("status") not in {"PARTIALLY_VERIFIED", "OFFICIAL_VERIFIED"}:
        return False
    if review.get("manufacturer_page_verified") is not True:
        return False
    if review.get("model_label") != model_title(card):
        return False
    source = str(review.get("manufacturer_source_url") or "")
    parsed = urlsplit(source)
    if parsed.scheme != REQUIRED_SOURCE_SCHEME or not parsed.hostname:
        return False
    if len(specs) < int(review.get("minimum_source_fields") or 10):
        return False
    return source in {str(item.get("source_url") or "") for _, item in specs}


def link(href: str, label: object, rel: str = "") -> str:
    rel_text = f' rel="{esc(rel)}"' if rel else ""
    return f'<a href="{esc(href)}"{rel_text}>{esc(label)}</a>'


def breadcrumb_schema(title: str, canonical: str) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Phone specifications", "item": SITE + HUB},
            {"@type": "ListItem", "position": 3, "name": title, "item": canonical},
        ],
    }


def html_doc(title: str, description: str, path: str, body: str, structured: dict) -> str:
    canonical = SITE + path
    js = json.dumps(structured, ensure_ascii=False).replace("<", "\\u003c")
    return f'''<!doctype html><html lang="en-IN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | Coupon World</title>
<meta name="description" content="{esc(description)}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{esc(canonical)}">
<link rel="alternate" hreflang="en-IN" href="{esc(canonical)}">
<link rel="alternate" hreflang="hi-IN" href="{esc(SITE + "/hi" + path)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Coupon World"><meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(FALLBACK_IMAGE)}">
<meta property="og:image:alt" content="Coupon World smartphone research and comparison">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}"><meta name="twitter:image" content="{esc(FALLBACK_IMAGE)}">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-921WL91ZGW"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-921WL91ZGW");</script>
<script defer src="/assets/discovery-analytics.js?v=20261104"></script>
<link rel="stylesheet" href="/assets/phone-guides.css?v=20261104">
<link rel="stylesheet" href="/assets/page-feedback.css?v=20261112">
<style>
.page-shell{{max-width:1050px;margin:0 auto;padding:1rem}}
.mobile-fact-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1rem}}
.mobile-fact-card{{border:1px solid #c8d4df;border-radius:12px;padding:1rem}}
.mobile-fact-card h3{{margin:0 0 .5rem}}
.mobile-fact-media{{margin:0 0 .85rem}}
.mobile-fact-media a{{display:block;border-radius:10px}}
.mobile-fact-media img{{display:block;width:100%;height:clamp(140px,36vw,180px);object-fit:contain;border-radius:10px;background:#eff4ef}}
.mobile-fact-media figcaption{{margin-top:.35rem;font-size:.75rem;line-height:1.4;overflow-wrap:anywhere}}
.mobile-fact-brand-nav{{position:sticky;top:0;z-index:2;display:flex;flex-wrap:wrap;gap:.45rem;margin:1rem 0;padding:.6rem 0;background:#fff}}
.mobile-fact-brand-nav a{{display:inline-flex;align-items:center;min-height:44px;padding:0 .8rem;border:1px solid #c8d4df;border-radius:8px}}
.mobile-fact-table-wrap{{overflow-x:auto}}
.mobile-fact-table{{border-collapse:collapse;width:100%;font-size:.95rem}}
.mobile-fact-table th,.mobile-fact-table td{{padding:.75rem;text-align:left;border-bottom:1px solid #dbe3ea;vertical-align:top}}
.mobile-fact-table th{{width:34%}}
.mobile-fact-note{{padding:1rem;border-inline-start:4px solid #3a7395;background:#eef5f8;margin:1rem 0}}
.mobile-fact-links a{{display:inline-block;margin:.25rem .75rem .25rem 0}}
.mobile-fact-small{{font-size:.92rem;opacity:.85}}
</style>
<script type="application/ld+json">{js}</script>
</head><body><a class="skip" href="#content">Skip to content</a>
<header><nav aria-label="Main navigation"><a class="brand" href="/">CW <span>Coupon World</span></a>
<a href="/phones/">Phone specifications</a><a href="/hi{path}" lang="hi">हिंदी</a><a href="/guides/phone-budget-guides/">Buying guides</a><a href="/seo/top-30-phone-research-india.html">Top 30 research</a>
<a href="/#mobileResearchSearch">Find a phone</a></nav></header>
<main id="content" class="page-shell">{body}{feedback_markup("phone_specification")}</main>
<script defer src="/assets/page-feedback.js?v=20261112"></script>
<footer class="page-shell"><p>{link("/", "Home")} · {link(HUB, "Phone specification hub")} · {link("/seo/phone-research-evidence-method.html", "Evidence methodology")}</p>
<p class="mobile-fact-small">Editorial research only. No physical hands-on testing, current retailer price, stock or purchase eligibility is asserted. As an Amazon Associate I earn from qualifying purchases. Retailer searches may contain affiliate links; verify exact variants and prices on the retailer.</p></footer></body></html>'''


def summary_fields(card: dict, maximum: int = 3) -> list[tuple[str, str]]:
    wanted = (
        "chipset", "display_type", "display_inches", "display_refresh_max_hz",
        "battery_mah_typical", "rear_main_mp", "security_update_policy",
    )
    specs = card.get("specifications") or {}
    result = []
    for key in wanted:
        value = specs.get(key)
        if isinstance(value, dict) and value_text(value.get("value")):
            result.append((specification_label(key, value), specification_value(key, value)))
        if len(result) == maximum:
            break
    return result


APPLE_ILLUSTRATIONS = {
    "apple-iphone-16": "/assets/phone-illustrations/apple-iphone-16-ai.png",
    "apple-iphone-16-pro": "/assets/phone-illustrations/apple-iphone-16-pro-ai.png",
    "apple-iphone-17": "/assets/phone-illustrations/apple-iphone-17-ai.png",
    "apple-iphone-17-pro": "/assets/phone-illustrations/apple-iphone-17-pro-ai.png",
    "apple-iphone-17-pro-max": "/assets/phone-illustrations/apple-iphone-17-pro-max-ai.png",
}


def render_card(card: dict, *, image_root: Path | None = None) -> str:
    title = model_title(card)
    keyfacts = summary_fields(card, maximum=2)
    facts = " · ".join(f"{esc(k)}: {esc(v)}" for k, v in keyfacts)
    path = HUB + slug_for(card) + "/"
    image = ""
    if image_root is not None:
        photo = card.get("photo") or {}
        photo_url = photo.get("url", "")
        if apple_url := APPLE_ILLUSTRATIONS.get(slug_for(card)):
            url = apple_url
            alt = f"AI illustration of {title}"
            credit = "AI-generated image"
        elif photo_url.startswith("/assets/") and (image_root / photo_url.lstrip("/")).is_file():
            url = photo_url
            alt = title
            credit = f'{link(photo["source"], photo["author"])} · {link(photo["license_url"], photo["license"])} · resized'
        else:
            url = "/assets/phone-illustrations/generic-3d-0.webp"
            alt = ""
            credit = "AI-generated 3D image · Not an actual product photo"
        image_style = 'style="filter:hue-rotate(-10deg)" ' if url.endswith("/generic-3d-0.webp") else ""
        image = (
            f'<figure class="mobile-fact-media"><a href="{esc(path)}" aria-label="View {esc(title)} specifications">'
            f'<img src="{esc(url)}" {image_style}alt="{esc(alt)}" loading="lazy" decoding="async"></a>'
            f'<figcaption>{credit}</figcaption></figure>'
        )
    return f'<article class="mobile-fact-card">{image}<h3>{link(path, title)}</h3><p>{facts or "Documented specification sources available"}</p><p><a href="{esc(path)}">View full specifications →</a></p></article>'


def quick_compare_table(cards: list[dict]) -> str:
    """Render a factual, crawlable comparison table without ranking claims."""
    preferred = (
        "apple|iphone 17", "apple|iphone 16", "google|pixel 10", "oneplus|13",
        "oneplus|13r", "iqoo|13", "redmi|note 14 5g", "samsung|galaxy a36 5g",
        "samsung|galaxy a56 5g", "samsung|galaxy s26 ultra", "vivo|x200 pro",
        "xiaomi|14 ultra",
    )
    by_key = {str(card.get("model_key")): card for card in cards}
    selected = [by_key[key] for key in preferred if key in by_key]
    if not selected:
        selected = sorted(cards, key=lambda card: model_title(card).casefold())[:12]
    rows = []
    for card in selected:
        facts = summary_fields(card, maximum=3)
        cells = "<br>".join(f"<strong>{esc(label)}:</strong> {esc(value)}" for label, value in facts)
        path = HUB + slug_for(card) + "/"
        rows.append(f"<tr><th scope=\"row\"><a href=\"{esc(path)}\">{esc(model_title(card))}</a></th><td>{cells or 'Documented specifications available'}</td><td><a href=\"{esc(path)}\">View full specs →</a></td></tr>")
    return '<section class="phone-quick-compare"><h2>Quick comparison: selected phones</h2><p>These are documented starting points, not an overall ranking. Open each model page for original manufacturer sources, exact-variant cautions and missing fields.</p><div class="mobile-fact-table-wrap"><table class="mobile-fact-table"><caption>Selected phone specifications</caption><thead><tr><th scope="col">Model</th><th scope="col">Documented highlights</th><th scope="col">Research page</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div></section>'


def model_decision_lens(card: dict, hindi: bool = False, compact: bool = False) -> str:
    """Explain one *documented* comparison question without inventing winners.

    A model gets a lens only when two related manufacturer fields have original
    evidence URLs. This is not a performance measurement or a buying verdict.
    Vary the lens among documented topics to avoid duplicating the same boilerplate
    under every model.
    """
    facts = dict(accepted_specs(card))
    topics = (
        (("rear_main_mp", "ois"), "Camera evidence", "कैमरा प्रमाण",
         "A sensor resolution and an OIS claim do not establish better photographs. Compare similar original low-light and video samples before deciding.",
         "मेगापिक्सल और OIS की जानकारी से बेहतर फोटो प्रमाणित नहीं होती। समान प्रकाश में फोटो और वीडियो के स्वतंत्र नमूने जाँचें।"),
        (("chipset", "display_refresh_max_hz"), "Gaming and display", "गेमिंग और स्क्रीन",
         "Chipset identification and display refresh rate are starting points; sustained FPS and heat require comparable independent tests.",
         "चिपसेट और स्क्रीन रिफ्रेश रेट केवल शुरुआत हैं; लगातार FPS और तापमान के लिए तुलनीय स्वतंत्र परीक्षण चाहिए।"),
        (("battery_mah_typical", "wired_charging_max_w"), "Endurance versus charging", "बैटरी और चार्जिंग",
         "Battery capacity is not measured screen-on time; the listed peak charging power is not a full-charge timing result.",
         "बैटरी क्षमता वास्तविक स्क्रीन-ऑन समय नहीं है और घोषित अधिकतम चार्जिंग पावर पूरा चार्ज होने का समय नहीं बताती।"),
        (("network_support", "security_update_policy"), "Connectivity and ownership", "नेटवर्क और दीर्घकालीन उपयोग",
         "Check the exact Indian network variant and the remaining support commitment before deciding how long to keep the handset.",
         "भारतीय नेटवर्क वेरिएंट और बाकी बचे सॉफ्टवेयर सपोर्ट की पुष्टि करके ही लंबे उपयोग का निर्णय लें।"),
        (("ip_rating", "os_upgrade_generations"), "Durability and software", "मजबूती और अपडेट",
         "An ingress-protection claim and an upgrade commitment address different risks; neither proves general reliability.",
         "IP सुरक्षा और OS अपडेट अलग जोखिमों से जुड़े हैं; दोनों से कुल भरोसेमंद प्रदर्शन प्रमाणित नहीं होता।"),
    )
    matched = [topic for topic in topics if all(k in facts for k in topic[0])]
    if not matched:
        return ""
    # All choices require two admissible source-backed fields. Rotation only
    # selects which equally valid evidence question to explain on each page.
    topic = matched[sum(ord(char) for char in str(card.get("model_key") or "")) % len(matched)]
    keys, en_title, hi_title, en_question, hi_question = topic
    evidence = []
    for key in keys:
        item = facts[key]
        evidence.append(
            '<li><strong>' + esc(specification_label(key, item, hindi=hindi)) + ': ' +
            esc(specification_value(key, item)[:140]) + '</strong> · ' +
            link(str(item["source_url"]), "मूल स्रोत" if hindi else "Original source",
                 "noopener noreferrer") + '</li>'
        )
    heading = hi_title if hindi else en_title
    question = hi_question if hindi else en_question
    if compact:
        return '<div class="cw-decision-lens"><strong>' + esc(heading) + ':</strong><ul>' + "".join(evidence) + '</ul><p>' + esc(question) + '</p></div>'
    return ('<section class="cw-decision-lens"><h2>' +
            ("खरीद से पहले इस मॉडल में क्या जाँचें?" if hindi else "A useful comparison question for this model") +
            '</h2><h3>' + esc(heading) + '</h3><ul>' +
            "".join(evidence) + '</ul><p>' + esc(question) + '</p></section>')


def render_model(card: dict, related: list[dict]) -> str:
    title = model_title(card)
    path = HUB + slug_for(card) + "/"
    canonical = SITE + path
    specs = accepted_specs(card)
    published_check = dated(card.get("research_checked_at"))
    date_label = f'<p class="mobile-fact-small">Sources reviewed in research on <time datetime="{esc(published_check)}">{esc(published_check)}</time>. A check date is not a new market price or lab-test date.</p>' if published_check else '<p class="mobile-fact-small">Research check date not available.</p>'
    review = REVIEWED_ADDITIONS.get(card["model_key"])
    checked_sources = ""
    if review:
        checked_sources = (
            '<p class="mobile-fact-small">Additional manufacturer source checked '
            + esc(review["review_date"])
            + ' for model identity. The individual field values remain saved manufacturer-source '
              'research and are not a new hands-on verification. '
            + esc(review["known_limitations"]) + '</p>'
        )
    headline = f"{title} specifications in India"
    description = f"Explore documented {title} specifications, original manufacturer source links, missing evidence and exact-variant cautions. No live price or stock claims."
    rows = []
    for key, item in specs:
        label = specification_label(key, item)
        value = specification_value(key, item)
        source = str(item["source_url"])
        checked = dated(item.get("checked_at") or item.get("checked_date"))
        source_note = f'<span class="mobile-fact-small">Checked {esc(checked)}</span>' if checked else ""
        rows.append(f'<tr><th scope="row">{esc(label)}</th><td>{esc(value)}</td>'
                    f'<td>{link(source, "Manufacturer source", "noopener noreferrer")} {source_note}</td></tr>')
    missing = card.get("missing_specifications") or []
    incomplete = ", ".join(str(key).replace("_", " ").title() for key in missing[:8])
    missing_para = (f"<p>Not yet documented in this research: {esc(incomplete)}."
                    f'{" Further fields remain unverified." if len(missing)>8 else ""}</p>') if missing else "<p>No additional fields are listed as missing in the current research export; that does not certify completeness.</p>"
    c = card.get("research_budget_reference")
    budget_text = ('A dated retailer observation exists in the research dataset; it is used only as a budget-screening reference, '
                   'not a current price, stock signal or performance-ranking input.' if c else
                   'No dated price reference is available in this record; it is not eligible for reference-price budget filtering.')
    retail = []
    direct_by_retailer = {
        str(item.get("retailer") or "").casefold(): item
        for item in card.get("verified_retailer_links") or []
        if isinstance(item, dict) and item.get("url")
    }
    seen_retailers = set()
    for item in [*(card.get("verified_retailer_links") or []), *(card.get("retailer_search_links") or [])]:
        retailer = str(item.get("retailer") or "").strip()
        retailer_key = retailer.casefold()
        if retailer_key in seen_retailers:
            continue
        chosen = direct_by_retailer.get(retailer_key) or item
        host = urlsplit(str(chosen.get("url") or "")).hostname
        if host not in {"www.amazon.in", "www.flipkart.com", "www.croma.com", "amazon.in", "flipkart.com", "croma.com"}:
            continue
        seen_retailers.add(retailer_key)
        is_direct = retailer_key in direct_by_retailer
        retailer_label = retailer.title()
        label = (f"Go to {retailer_label} product" if is_direct else
                 "Browse Croma category" if retailer_key == "croma" else f"Search {retailer_label}")
        retail.append(link(str(chosen["url"]), label, "nofollow sponsored noopener noreferrer"))
    query = urlencode({"q": title})
    search = f"/?{query}#mobileResearchSearch"
    facts = "".join(f"<li>{esc(k)}: <strong>{esc(v)}</strong></li>" for k,v in summary_fields(card, maximum=3))
    photo = card.get("photo")
    photo_html = ""
    if apple_url := APPLE_ILLUSTRATIONS.get(slug_for(card)):
        photo_html = (
            f'<figure class="mobile-fact-media"><img src="{esc(apple_url)}" width="1254" height="1254" '
            f'alt="AI illustration of {esc(title)}" decoding="async">'
            '<figcaption>AI-generated image</figcaption></figure>'
        )
    elif photo:
        credit = f'{photo["title"]} by {photo["author"]}' if photo.get("title") else photo["author"]
        photo_html = (
            f'<figure><img src="{esc(photo["url"])}" width="{photo["width"]}" height="{photo["height"]}" '
            f'alt="{esc(title)}" loading="lazy" decoding="async" style="max-width:100%;height:auto">'
            f'<figcaption>Model photo: {link(photo["source"], credit)} · '
            f'{link(photo["license_url"], photo["license"])} · resized</figcaption></figure>'
        )
    else:
        photo_html = (
            '<figure class="mobile-fact-media">'
            '<img src="/assets/phone-illustrations/generic-3d-0.webp" style="filter:hue-rotate(-10deg)" width="440" height="440" '
            'alt="" loading="lazy" decoding="async">'
            '<figcaption>AI-generated 3D image · Not an actual product photo</figcaption></figure>'
        )
    variants = card.get("verified_india_variants") or []
    variant_html = ""
    if variants:
        entries = []
        for item in variants:
            ram, storage = item["ram_gb"], item["storage_gb"]
            variant_query = urlencode({"q": f"{title} {ram}GB RAM {storage}GB storage"})
            entries.append(
                f'<li id="variant-{ram}-{storage}"><strong>{ram} GB RAM / {storage} GB storage</strong> · '
                f'{link(item["source_url"], "Manufacturer India source")} · '
                f'{link("/?" + variant_query + "#mobileResearchSearch", "Open in comparison tool")}</li>'
            )
        variant_html = (
            '<section><h2>Manufacturer-listed India configurations</h2><p>Memory options listed '
            'for India. The model photo shows the handset design. Confirm current price, stock and '
            'the exact listing with the retailer.</p><ul>' + "".join(entries) + '</ul></section>'
        )
    similar = "".join(render_card(item) for item in related)
    body = f'''<nav class="crumbs" aria-label="Breadcrumb">{link("/", "Home")} / {link(HUB, "Phone specifications")} / {esc(title)}</nav>
<article><div class="eyebrow">INDIA SMARTPHONE RESEARCH / MANUFACTURER SOURCES</div>
<h1>{esc(headline)}</h1>
<p class="lead">{esc(description)}</p>
<div class="mobile-fact-note"><strong>Research, not a purchase recommendation.</strong>
<p>Manufacturer-linked model facts appear below. A source-linked model specification does not certify every India RAM/storage configuration, hands-on performance, current availability or an exact retail listing. These pages never rank phones by dated prices.</p></div>
{date_label}
{checked_sources}
{photo_html}
{variant_html}
{model_decision_lens(card)}
<section><h2>Key documented facts</h2><ul>{facts}</ul>
<p>Use the exact source links in the table; a headline battery capacity or megapixel count does not establish real-world battery or camera quality.</p></section>
<section><h2>Specifications and original sources</h2>
<p>{len(specs)} fields have source links in the saved research record. If a model has multiple memory variants, verify the exact one on the manufacturer's India page before choosing.</p>
<div class="mobile-fact-table-wrap"><table class="mobile-fact-table"><caption>Documented model-level specifications, not a tested review</caption>
<thead><tr><th scope="col">Field</th><th scope="col">Documented value</th><th scope="col">Original evidence</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></div></section>
<section><h2>Unknowns and purchasing limitations</h2>{missing_para}
<p>{esc(budget_text)}</p><p>{esc(str(card.get("physical_variant_note") or "Exact physical RAM/storage variants must be confirmed independently."))}</p></section>
<section><h2>Compare this phone with others</h2><p>Use Coupon World's existing research filter and compare up to three documented phones side by side. Compare specification sources and test conditions, not raw camera megapixels or battery capacity alone.</p>
<p>{link("/compare/", "Open the phone comparison workspace")} · {link("/phones/under-25000/", "Browse the under-₹25k guide")} · {link(search, "Open this model in the phone research tool")}</p></section>
<section><h2>Check retailer listings independently</h2><p>These are retailer searches, not verified exact-product offers. A Croma link may lead only to the general phone category; confirm model, memory configuration, price, seller, stock, warranty and delivery there.</p><p class="mobile-fact-links">{" · ".join(retail)}</p></section>
<section><h2>How this record was prepared</h2><p>Coupon World organizes source-linked manufacturer research. This is not a claim of first-hand phone ownership, testing, or an independent lab benchmark. Further evidence and corrections may change the record. {link("/seo/phone-research-evidence-method.html", "Review our evidence limitations")}.</p></section>
</article><section><h2>Related documented phone research</h2><div class="mobile-fact-grid">{similar}</div></section>'''
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": headline, "url": canonical,
         "description": description, "about": {"@type": "Thing", "name": title},
         "isPartOf": {"@type": "WebSite", "name": "Coupon World", "url": SITE + "/"},
         **({"dateModified": published_check} if published_check else {})},
        breadcrumb_schema(title, canonical),
    ]}
    return html_doc(headline, description, path, body, schema)


def render_hub(cards: list[dict], *, image_root: Path | None = None) -> str:
    title = f"{len(cards)} Best Smartphones in India (2026): Specs & Comparison"
    description = (f"Compare manufacturer-linked specifications for {len(cards)} curated smartphones in India, "
                   "from value 5G phones to flagship models, with exact-variant cautions and missing evidence visible.")
    by_brand: dict[str, list[dict]] = {}
    for card in cards:
        by_brand.setdefault(str(card["brand"]).title(), []).append(card)
    groups = sorted(by_brand.items())
    brand_links = "".join(link(f"#brand-{index}", brand) for index, (brand, _) in enumerate(groups, 1))
    sections = "".join(f'<section id="brand-{index}"><h2>{esc(brand)} phones</h2><div class="mobile-fact-grid">'
                       + "".join(render_card(c, image_root=image_root) for c in sorted(rows, key=lambda r: model_title(r).casefold()))
                       + "</div></section>" for index, (brand, rows) in enumerate(groups, 1))
    body = f'''<nav class="crumbs" aria-label="Breadcrumb">{link("/", "Home")} / Phone specifications</nav>
<div class="eyebrow">SMARTPHONE RESEARCH / INDIA</div><h1>Smartphone specifications with original sources</h1>
<p class="lead">{esc(description)}</p>
<aside class="mobile-fact-note"><strong>Editorially selected, source-linked records.</strong>
<p>These pages reflect the existing research database, not all phones sold today. No phone on this hub has a certified live offer or an independent overall winner from this page. More models will be published only after sufficient source-backed fields pass the existing evidence checks.</p></aside>
<p>{link("/guides/phone-budget-guides/", "Browse budget and priority guides")} · {link("/#mobileResearchSearch", "Search all 232 research models")}</p>
<nav class="mobile-fact-brand-nav" aria-label="Browse phones by brand">{brand_links}</nav>
{quick_compare_table(cards)}
{sections}
<section><h2>What to compare before buying</h2><p>Use the linked manufacturer specifications to verify processor, display, connectivity and physical memory. Then inspect comparable independent tests for camera, battery and gaming. A missing lab result is not a poor result; it is unknown evidence. Compare the exact India RAM and storage configuration at the retailer.</p></section>'''
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": title, "url": SITE + HUB,
         "description": description, "mainEntity": {"@type": "ItemList",
         "numberOfItems": len(cards), "itemListElement": [
             {"@type": "ListItem", "position": i+1, "name": model_title(card),
              "url": SITE + HUB + slug_for(card) + "/"}
             for i, card in enumerate(cards)]}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Phone specifications", "item": SITE + HUB}]},
    ]}
    return html_doc(title, description, HUB, body, schema)


def render_phone_research_pages(destination: Path) -> list[str]:
    """Produce the editorial pages and amend the *artifact*, never root repo."""
    payload = json.loads((destination / "data" / "mobile_research_catalogue.json").read_text(encoding="utf-8"))
    all_cards = {card["model_key"]: card for card in payload.get("model_cards") or []}
    if len(all_cards) != 232:
        raise RuntimeError("Phone-page publication requires the existing 232-model registry")

    selected = []
    for key in EDITORIAL_MODEL_KEYS:
        card = all_cards.get(key)
        if card and eligible(card):
            selected.append(card)
    if len(selected) != 50:
        missing = sorted(set(EDITORIAL_MODEL_KEYS) - {card["model_key"] for card in selected})
        raise RuntimeError(f"50 curated phone pages required; rejected {len(missing)} sources: {missing}")
    if len({slug_for(c) for c in selected}) != len(selected):
        raise RuntimeError("Canonical phone research slugs conflict; publication blocked")

    selected.sort(key=lambda c: model_title(c).casefold())
    output = destination / HUB.lstrip("/")
    output.mkdir(parents=True, exist_ok=True)
    (output / "index.html").write_text(render_hub(selected, image_root=destination), encoding="utf-8")
    urls = [SITE + HUB]
    for card in selected:
        name = slug_for(card)
        others = [c for c in selected if c["model_key"] != card["model_key"]]
        related = sorted(others, key=lambda c: (c["brand"].casefold() != card["brand"].casefold(),
                                                model_title(c).casefold()))[:3]
        target = output / name
        target.mkdir(parents=True, exist_ok=True)
        (target / "index.html").write_text(render_model(card, related), encoding="utf-8")
        urls.append(SITE + HUB + name + "/")

    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    sitemap = destination / "sitemap.xml"
    tree = ET.parse(sitemap)
    root = tree.getroot()
    # The old generic under-15k keyword page now redirects immediately to
    # the current substantive guide. Omit the obsolete source URL from the
    # published sitemap while retaining the redirect for old bookmarks.
    legacy_url = SITE + "/seo/best-mobile-under-15000.html"
    for item in list(root.findall(f"{{{ns}}}url")):
        loc = item.find(f"{{{ns}}}loc")
        if loc is not None and loc.text == legacy_url:
            root.remove(item)
    existing = {str(node.text) for node in root.findall(f"{{{ns}}}url/{{{ns}}}loc")}
    for url in urls:
        if url in existing:
            raise RuntimeError(f"Duplicate canonical research URL in public sitemap: {url}")
        element = ET.SubElement(root, f"{{{ns}}}url")
        ET.SubElement(element, f"{{{ns}}}loc").text = url
        if url != SITE + HUB:
            matched = next(c for c in selected if url.endswith("/" + slug_for(c) + "/"))
            checked = dated(matched.get("research_checked_at"))
            if checked:
                ET.SubElement(element, f"{{{ns}}}lastmod").text = checked
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    print(f"curated source-linked phone pages: {len(selected)}, hub: {HUB}")
    return urls


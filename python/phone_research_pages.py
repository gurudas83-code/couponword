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

from python.product_artwork import AI_CAPTION, GENERIC_CAPTION, PHONE_ART
from python.page_feedback import markup as feedback_markup


def _tidy_memory_note(note: str) -> str:
    """Give free-text RAM/storage notes the site's unit style ("8 GB + 256 GB").

    Formatting only: the numbers in the note are never changed.
    """
    note = re.sub(r"\b(\d+)\+(\d+)\s*(GB|TB)\b", r"\1 GB + \2 \3", note)
    note = re.sub(r"\b(\d+)\s*(GB|TB)\s*\+\s*(\d+)\s*(GB|TB)\b", r"\1 \2 + \3 \4", note)
    note = re.sub(r"\b(\d+)(GB|TB)\b", r"\1 \2", note)
    note = re.sub(r"\s*\|\s*", " / ", note)
    note = re.sub(r"(GB|TB)/(?=\d)", r"\1 / ", note)
    return note


from python.footer_disclaimer import EN as DISCLAIMER_EN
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


# A few imported records carry a lowercase brand ("lava", "samsung"); show the
# manufacturer's own spelling. Brands styled lowercase by the maker stay as-is.
BRAND_DISPLAY = {"lava": "Lava", "samsung": "Samsung"}


# Retail discovery rows sometimes carry the colour in the model name
# ("Galaxy F06 5G Bahama"). Shoppers search the model, not the colour, so the
# shopper-facing name drops it (clean_title). Keys are casefolded full titles.
COLOUR_SUFFIX_TITLES = {
    "samsung galaxy a06 5g light": "Samsung Galaxy A06 5G",
    "samsung galaxy f06 5g bahama": "Samsung Galaxy F06 5G",
    "samsung galaxy m17 5g mobile moonlight": "Samsung Galaxy M17 5G",
    "realme narzo 100x 5g midnight": "realme NARZO 100x 5G",
    "realme narzo 100 lite 5g frost": "realme narzo 100 Lite 5G",
    "realme narzo 100 lite 5g thunder": "realme narzo 100 Lite 5G",
    "realme p4r 5g smartphone": "realme P4R 5G",
}


def clean_title(title: str) -> str:
    return COLOUR_SUFFIX_TITLES.get(str(title).strip().casefold(), str(title).strip())


def model_title(card: dict) -> str:
    # Raw title: many lookups and page anchors are keyed by it. Use
    # clean_title() where a name is only shown to shoppers.
    brand = str(card.get("brand") or "").strip()
    brand = BRAND_DISPLAY.get(brand, brand)
    model = str(card["model"]).strip()
    # "Xiaomi/Redmi" + "Redmi 17 5G" -> "Redmi 17 5G", not "Xiaomi/Redmi Redmi 17 5G".
    if any(model.casefold().startswith(part.strip().casefold() + " ") for part in brand.split("/") if part.strip()):
        return model
    return f'{brand} {model}'.strip()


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
        return "प्रोसेसर (CPU क्लॉक; चिपसेट का नाम पक्का नहीं)" if hindi else "Processor (CPU clock; chip name not confirmed)"
    if "display_type" in key and re.search(r"colou?r depth|16m", value, re.I) and not re.search(r"\d{3,4}\s*[x×*]\s*\d{3,4}|\binch\b|\d\"", value):
        # Only a pure colour-depth row; a full display description that merely
        # mentions colour depth (Redmi A3x) stays "Display details".
        return "स्क्रीन के रंग" if hindi else "Display colours"
    label = str(item.get("label") or key.replace("_", " ").title())
    if key == "display_type" and label == "Display":
        # Some imports label the short display_type row just "Display"; use the
        # same label as every other phone.
        label = "Display technology"
    if key == "display_size_description" and re.search(r"(?:\b|\d)cm\b", value) and re.search(r"\bdisplay\b", value, re.I):
        # Lava records the whole display line here ("17.13cm (6.75") Notch HD+
        # Display with 2.5D Glass, 90 Hz ..."), which is more than a size.
        return "डिस्प्ले की जानकारी" if hindi else "Display details"
    if key == "display_size_description" and re.search(r"(?:\b|\d)cm\b", value):  # "16.74 cm" and "17.13cm"
        # Samsung lists the diagonal in cm; the inch row is also called
        # "Display size", so name the unit to avoid two identical labels.
        return "स्क्रीन का आकार (सेमी)" if hindi else "Display size (cm)"
    # Same label style as every other phone (Apple records say "... detail").
    label = {("durability", "Durability detail"): "Durability",
             ("display_type_description", "Display type detail"): "Display technology"}.get((key, label), label)
    if key == "display_type_description" and label == "Display technology":
        # The short display_type row already uses "Display technology".
        return "डिस्प्ले की जानकारी" if hindi else "Display details"
    if hindi:
        from python.phone_hindi_pages import SPEC_LABELS
        return SPEC_LABELS.get(key, label)
    return label


def specification_value(key: str, item: dict) -> str:
    value = value_text(item.get("value"))
    value = re.sub(r"^Colou?r Depth \(Main Display\)\s*", "", value, flags=re.I)
    # Trademark marks copied from maker pages ("Snapdragon® 7s Gen 2") -> same
    # plain style as every other phone; the words stay as recorded.
    value = re.sub(r"\s*[®™]", "", value)
    if key == "display_type_description" and re.fullmatch(r"16M", value):
        value = "16 million colours"
    if key == "ois" and value.upper() in ("YES", "NO"):
        value = value.capitalize()
    if key == "display_type":
        value = re.sub(r"^\d+(?:\.\d+)?\s*(?:inch|in|\")\s+", "", value)
    if key == "ip_rating" and re.fullmatch(r"IP[X\d]\d(?:\s*(?:/|,|&|and)\s*IP[X\d]\d)+", value.strip()):
        # "IP69 and IP68", "IP68/IP69" -> "IP68 / IP69": one style, same ratings.
        value = " / ".join(sorted(re.findall(r"IP[X\d]\d", value)))
    if key == "gpu":
        if item.get("precision") == "family_only":
            value += " (model number not listed)"
        value = re.sub(r"\s+GPU$", "", value)  # label already says GPU
        value = re.sub(r"\s+NPU\s+\d+$", "", value)  # NPU is a separate unit, not the GPU
    if key == "chipset":
        value = re.sub(r"\s+(?:Chipset|chip)\.?$", "", value)  # label already says Chipset ("A18 chip" -> "A18")
    # Stray space before commas copied from maker pages ("MIUI 14 , Android 13").
    value = re.sub(r"\s+,(?=\s|[A-Za-z])", ",", value)
    value = re.sub(r",(?=[A-Za-z])", ", ", value)
    if key in ("battery_capacity_description",) and re.fullmatch(r"[0-9]+", value):
        return value + " mAh"
    if value.endswith(".") and value.count(". ") == 0 and len(value) < 90:
        value = value[:-1].rstrip()
    if key == "rear_camera_system":
        # "50.0 MP + 5.0 MP" -> "50 MP + 5 MP"; the numbers stay as recorded.
        value = re.sub(r"\b(\d+)\.0(?=\s?MP\b)", r"\1", value)
    if key in ("display_resolution", "display_resolution_description"):
        # One style for every phone; the pixel numbers and their order stay as recorded.
        value = re.sub(r"^(\d{3,4})\s*[x×*]\s*(\d{3,4})$", r"\1 x \2", value.strip())
        # "HD+ 1570×720 pixels" (OnePlus N6 Lite) -> "HD+ 1570 x 720"; label and numbers stay.
        value = re.sub(r"^((?:[QF]?HD\+|1\.5K)\s+)(\d{3,4})\s*[x×*]\s*(\d{3,4})(?:\s+pixels)?$", r"\1\2 x \3", value)
    # Same unit style on every phone ("5000mAh" -> "5000 mAh", "10W" -> "10 W");
    # formatting only, the numbers stay as recorded.
    value = re.sub(r"(?<=\d)(mAh|GHz|Hz|MP|GB|TB|W|mm)\b", r" \1", value)
    value = re.sub(r"\b(\d{3,4})\*(\d{3,4})\b", r"\1 x \2", value)
    value = re.sub(r"\b(Android \d+)Go\b", r"\1 Go", value)  # "Android 15Go" -> "Android 15 Go"
    units = {"display_inches": "inch", "display_refresh_max_hz": "Hz", "rear_main_mp": "MP",
             "rear_ultrawide_mp": "MP", "rear_telephoto_mp": "MP", "front_mp": "MP",
             "battery_mah_typical": "mAh", "wired_charging_max_w": "W",
             "security_support_years": "years", "os_upgrade_generations": "Android generations"}
    return value + " " + units[key] if key in units and re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value) else value


def hindi_specification_value(value: str) -> str:
    """Hindi pages: translate the unit words added above; the numbers stay as recorded."""
    value = {"Yes": "हाँ", "No": "नहीं"}.get(value, value)
    value = re.sub(r"^(\d+(?:\.\d+)?) years$", r"\1 साल", value)
    return re.sub(r"^(\d+) Android generations$", r"\1 Android अपग्रेड", value)


_CONCEPTS = [
    ("chipset", ("chipset",), None, "Chipset", "चिपसेट"),
    ("gpu", ("gpu",), r"\b(?:GPU|Adreno|Mali|Immortalis|PowerVR)\b", "GPU", "GPU"),
    ("display_type", ("display_type", "display_type_description"), r"AMOLED|OLED|LCD|LTPO|IPS", "Display type", "स्क्रीन का प्रकार"),
    ("display_size", ("display_inches", "display_size_description"), None, "Display size", "स्क्रीन का आकार"),
    ("display_resolution", ("display_resolution", "display_resolution_description"), r"\d{3,4}\s?[x×*]\s?\d{3,4}|\bQ?HD\+?|FHD|1\.5K", "Display resolution", "स्क्रीन रेज़ोल्यूशन"),
    ("refresh", ("display_refresh_max_hz", "display_refresh_description"), r"\d+\s?Hz", "Refresh rate", "रिफ्रेश रेट"),
    ("main_camera", ("rear_main_mp",), r"\d+\s?MP", "Main camera", "मुख्य कैमरा"),
    ("ultrawide", ("rear_ultrawide_mp",), r"ultra-?wide", "Ultra-wide camera", "अल्ट्रा-वाइड कैमरा"),
    ("telephoto", ("rear_telephoto_mp",), r"telephoto|periscope", "Telephoto camera", "टेलीफोटो कैमरा"),
    ("ois", ("ois",), r"\bOIS\b", "OIS", "OIS"),
    ("front_camera", ("front_mp", "front_camera_system"), None, "Front camera", "फ्रंट कैमरा"),
    ("battery", ("battery_mah_typical", "battery_capacity_description"), r"\d[\d,]*\s?mAh", "Battery capacity", "बैटरी क्षमता"),
    ("charging", ("wired_charging_max_w", "charging_description"), r"\d+\s?W\b", "Charging speed", "चार्जिंग स्पीड"),
    ("os", ("operating_system", "launch_android"), r"Android|iOS|One UI|HyperOS|ColorOS|OxygenOS|Funtouch|realme UI|Hello UI|Nothing OS", "Operating system", "ऑपरेटिंग सिस्टम"),
    ("os_updates", ("os_upgrade_generations",), r"\b(?:OS|Android) (?:upgrade|update)s?\b", "OS upgrade promise", "OS अपग्रेड का वादा"),
    ("security", ("security_support_years", "security_update_policy"), r"\bsecurity (?:update|patch|maintenance)", "Security update period", "सिक्योरिटी अपडेट अवधि"),
    ("ip", ("ip_rating", "durability"), r"\bIP[X\d]\d", "Water/dust rating (IP)", "पानी/धूल रेटिंग (IP)"),
    ("network", ("network_support",), r"\b5G\b", "Network support", "नेटवर्क सपोर्ट"),
]


def display_specs(specs: list[tuple[str, dict]]) -> list[tuple[str, dict]]:
    """Drop rows that repeat another row's fact in a different format."""
    values = {key: specification_value(key, item) for key, item in specs}
    def num(text):
        found = re.findall(r"[0-9]+(?:\.[0-9]+)?", text.replace(",", ""))
        return [float(x) for x in found]
    drop = set()
    # Equal numbers do not imply equal specs: "12 MP autofocus" and
    # "12 MP" or "ProMotion 120 Hz adaptive" and "120 Hz" are not duplicates.
    pairs = [
        ("battery_capacity_description", "battery_mah_typical", r"m\s?ah|typ(?:ical)?|battery|capacity"),
        ("display_refresh_description", "display_refresh_max_hz", r"hz|refresh|rate|up|to|max(?:imum)?"),
        ("front_camera_system", "front_mp", r"mp|mega\s?pixels?|front|selfie|camera"),
        ("display_resolution", "display_resolution_description", r"pixels?|x|resolution"),
    ]
    for extra, base, permitted in pairs:
        if extra not in values or base not in values:
            continue
        extra_nums, base_nums = num(values[extra]), num(values[base])
        if not extra_nums or extra_nums != base_nums:
            continue
        words = re.sub(r"[0-9.,]+", "", values[extra].casefold())
        words = re.sub(r"\b(?:" + permitted + r")\b", "", words)
        if not re.sub(r"[\s();:,.×*+×-]", "", words):
            drop.add(extra)
    # Samsung records give the short display row twice ("Dynamic AMOLED 2X" as
    # both "Display technology" and "Display details"); show it once.
    if "display_type" in values and values.get("display_type_description", "").casefold() == values["display_type"].casefold():
        drop.add("display_type_description")
    # "Battery and charging" often just restates the two rows above it
    # ("6500 mAh battery with 44 W fast charging"). Drop it only when every
    # number is already shown and no other words (wireless, brand charging
    # names, USB-C ...) would be lost.
    combo = values.get("battery_and_charging")
    if combo and "battery_mah_typical" in values and "wired_charging_max_w" in values:
        shown = set(num(values["battery_mah_typical"])) | set(num(values["wired_charging_max_w"]))
        left = re.sub(r"\b(typical|rated|battery|with|wired|fast|charging|charge|support|supported|mah|w|and|up to|upto)\b", "", re.sub(r"[0-9.,]+", "", combo.casefold()))
        if set(num(combo)) <= shown and not re.sub(r"[\s;,.()+\-]+", "", left):
            drop.add("battery_and_charging")
    # Same for "Durability" when it is just the IP rating again
    # ("IP68 dust and water resistance" under "IP rating: IP68").
    dur, ip = values.get("durability"), values.get("ip_rating")
    if dur and ip and ip.casefold() in dur.casefold():
        rest = re.sub(r"\b(dust|water|splash|and|resistance|resistant|rated|rating|protection)\b", "", dur.casefold().replace(ip.casefold(), ""))
        if not re.sub(r"[\s,;.\-]+", "", rest):
            drop.add("durability")
    seen = set()
    result = []
    for key, item in specs:
        marker = (specification_label(key, item).casefold(), values[key].casefold())
        if key in drop or marker in seen:
            continue
        seen.add(marker)
        result.append((key, item))
    return result


_UNSTATED_EXTRA = re.compile(r"\bnot (?:stated|specified|confirmed|equipped|supported|listed)|\bdoes not\b|\bnot the phone", re.I)


def missing_labels(card: dict, specs: list[tuple[str, dict]], hindi: bool = False) -> list[str]:
    """Human labels for facts not yet documented, skipping facts already stated elsewhere on the page."""
    present = {key for key, _ in specs}
    text = " ".join(specification_value(key, item) for key, item in specs) + " " + model_title(card)
    # Facts shown in the "More specifications verified" block are not unknowns either.
    # Skip facts that themselves say the detail is not stated, and wireless
    # charging (the "Charging speed" gap is about the wired maximum).
    for key, fact in (card.get("audit_extra_specifications") or {}).items():
        if not isinstance(fact, dict) or fact.get("status") in ("not_disclosed", "conflicting"):
            continue
        value = str(fact.get("value", ""))
        if key == "wireless_charging" or not value.strip() or _UNSTATED_EXTRA.search(value):
            continue
        present.add(key)
        text += " " + value
    apple = str(card.get("brand", "")).casefold() == "apple"
    out = []
    for name, keys, pattern, en, hi in _CONCEPTS:
        if present.intersection(keys):
            continue
        if pattern and re.search(pattern, text, re.I):
            continue
        if name == "os" and apple:
            continue
        if not set(card.get("missing_specifications") or []).intersection(keys):
            continue
        out.append(hi if hindi else en)
    return out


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



def phone_detail_specs(card: dict) -> list[tuple[str, dict]]:
    """Reconcile an exact-model manufacturer report with the prior India clock row."""
    specs = accepted_specs(card)
    if card.get("model_key") != "samsung|galaxy a37 5g":
        return specs
    result = []
    for key, item in specs:
        if key != "chipset" or "chip name not confirmed" not in specification_label(key, item):
            result.append((key, item))
            continue
        result.append(("chipset", {"label": "Chipset", "value": "Samsung Exynos 1480",
                                   "source_url": "https://images.samsung.com/is/content/samsung/assets/global/ir/docs/2026_3Q_Interim_Report.pdf#page=174",
                                   "checked_at": "2026-12-09"}))
        result.append(("cpu_clock", {**item, "label": "CPU clock"}))
    return result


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


def search_title(title: str, specs: dict) -> str:
    """Search-result title: model + the specs people search for, kept under ~65 chars."""
    picks = []
    for key in ("chipset", "battery_mah_typical", "rear_main_mp", "display_refresh_max_hz"):
        item = specs.get(key)
        if not isinstance(item, dict) or not value_text(item.get("value")):
            continue
        value = specification_value(key, item)
        value = re.sub(r"\s*(Mobile Platform|Processor|5G|Octa[- ]core.*)$", "", value, flags=re.I).strip()
        if key == "battery_mah_typical" and "mah" not in value.lower():
            value += " mAh"
        if key == "rear_main_mp" and "mp" not in value.lower():
            value += " MP camera"
        if key == "display_refresh_max_hz" and "hz" not in value.lower():
            value += " Hz"
        if re.search(r"[0-9A-Za-z]", value):
            picks.append(value)
    base = f"{title} specs in India"
    chosen = []
    for value in picks:
        candidate = f"{base}: " + ", ".join([*chosen, value])
        if len(candidate) + len(" | Coupon World") <= 65:
            chosen.append(value)
    return f"{base}: " + ", ".join(chosen) if chosen else base


def html_doc(title: str, description: str, path: str, body: str, structured: dict) -> str:
    canonical = SITE + path
    js = json.dumps(structured, ensure_ascii=False).replace("<", "\\u003c")
    hub_assets = ('<link rel="stylesheet" href="/assets/phone-catalogue-hub.css?v=20261206-r2">'
                  '<script defer src="/assets/phone-catalogue-filter.js?v=20261206-r2"></script>') if path == HUB else ""
    footer_note = (
        ""
    )
    return f'''<!doctype html><html lang="en-IN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | Coupon World</title>
<meta name="description" content="{esc(description)}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{esc(canonical)}">
<link rel="alternate" hreflang="en-IN" href="{esc(canonical)}">
<link rel="alternate" hreflang="hi-IN" href="{esc(SITE + "/hi" + path)}">
<link rel="alternate" hreflang="x-default" href="{esc(canonical)}">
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
<link rel="stylesheet" href="/assets/phone-guides.css?v=compact-catalogue-20261205">
<link rel="stylesheet" href="/assets/page-feedback.css?v=20261112">
<link rel="stylesheet" href="/assets/cw-spec-sheet.css?v=20261207">
<link rel="stylesheet" href="/assets/cw-phone-guide.css?v=20261208">
{hub_assets}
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
.phone-hub .mobile-fact-brand-nav{{display:block;position:static;background:transparent;margin:0;padding:0}}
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
<a href="/#mobileResearchSearch">{"Search all phones" if path == HUB else "Search the full catalogue on Home"}</a></nav></header>
<main id="content" class="page-shell">{body}{feedback_markup("phone_specification")}</main>
<script defer src="/assets/page-feedback.js?v=20261112"></script>
<footer class="page-shell"><p>{link("/", "Home")} · {link(HUB, "Phone specification hub")} · {link("/seo/phone-research-evidence-method.html", "Evidence methodology")}</p>
{f'<p class="mobile-fact-small">{footer_note}</p>' if footer_note else DISCLAIMER_EN}</footer></body></html>'''


def summary_fields(card: dict, maximum: int = 3, hindi: bool = False) -> list[tuple[str, str]]:
    wanted = (
        "chipset", "display_type", "display_inches", "display_refresh_max_hz",
        "battery_mah_typical", "rear_main_mp", "security_update_policy",
    )
    specs = card.get("specifications") or {}
    result = []
    for key in wanted:
        value = specs.get(key)
        if isinstance(value, dict) and value_text(value.get("value")):
            result.append((specification_label(key, value, hindi=hindi), specification_value(key, value)))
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
        if photo_url.startswith("/assets/") and (image_root / photo_url.lstrip("/")).is_file():
            url = photo_url
            alt = title
            credit = f'{link(photo["source"], photo["author"])} · {link(photo["license_url"], photo["license"])} · resized'
        elif apple_url := APPLE_ILLUSTRATIONS.get(slug_for(card)):
            url = apple_url
            alt = ""
            credit = AI_CAPTION
        else:
            url = PHONE_ART
            alt = ""
            credit = GENERIC_CAPTION
        image = (
            f'<figure class="mobile-fact-media"><a href="{esc(path)}" aria-label="View {esc(title)} specifications">'
            f'<img src="{esc(url)}" alt="{esc(alt)}" loading="lazy" decoding="async"></a>'
            f'<figcaption>{credit}</figcaption></figure>'
        )
    checked = dated(card.get("research_checked_at"))
    from python.phone_guides import readable_check_date
    check_note = f'<p class="mobile-fact-small">Specs checked: <time datetime="{checked}">{esc(readable_check_date(checked))}</time></p>' if checked else ""
    return f'<article class="mobile-fact-card">{image}<h3>{link(path, title)}</h3><p>{facts or "Documented specification sources available"}</p>{check_note}<p><a href="{esc(path)}">View full specifications →</a></p></article>'


def render_catalogue_card(card: dict, *, image_root: Path | None = None, hindi: bool = False) -> str:
    title = model_title(card)
    raw_brand = str(card.get("brand") or "")
    brand = {"iqoo":"iQOO","oneplus":"OnePlus","realme":"realme","poco":"POCO","oppo":"OPPO","vivo":"vivo"}.get(raw_brand.casefold(), raw_brand)
    path = ("/hi" if hindi else "") + HUB + slug_for(card) + "/"
    specs = dict(accepted_specs(card))
    groups = ((("chipset",),),
              (("display_type","display_inches","display_refresh_max_hz"), ("display_type_description",), ("display_size_description",), ("display_resolution_description",)),
              (("battery_mah_typical",), ("battery_capacity_description",), ("battery_and_charging",)),
              (("rear_main_mp",), ("rear_camera_system",), ("security_update_policy",), ("operating_system",)))
    facts = []
    for group in groups:
        available = next(([(k, specs[k]) for k in keys if k in specs] for keys in group if any(k in specs for k in keys)), [])
        if not available:
            continue
        key, item = available[0]
        label = ("डिस्प्ले" if hindi else "Display") if key.startswith("display_") else specification_label(key, item, hindi=hindi)
        value = " · ".join(specification_value(k, v) for k, v in available)
        if hindi:
            value = hindi_specification_value(value)
        else:
            if key == "chipset":
                label = "CPU speeds (chipset not confirmed)" if "not confirmed" in label.lower() else "Processor"
            if key.startswith("display_"):
                value = " · ".join(
                    ("Up to " + specification_value(k, v)) if k == "display_refresh_max_hz"
                    else specification_value(k, v)
                    for k, v in available
                )
            if key == "rear_camera_system" and (len(value) > 92 or "photography features" in value.lower()):
                continue
        facts.append(f'<div><dt>{esc(label)}</dt><dd>{esc(value)}</dd></div>')
    facts_html = '<dl class="phone-catalogue-facts">' + "".join(facts) + '</dl>' if facts else ""
    pairs = sorted({(item["ram_gb"], item["storage_gb"]) for item in card.get("verified_india_variants") or []
                    if isinstance(item, dict) and type(item.get("ram_gb")) is int and type(item.get("storage_gb")) is int
                    and item["ram_gb"] > 0 and item["storage_gb"] > 0})
    variant = ""
    if pairs:
        ram_storage = " / ".join(f"{ram} GB + " + ("1 TB" if storage == 1024 else f"{storage} GB") for ram, storage in pairs[:2])
        if len(pairs) > 2:
            ram_storage += f" · +{len(pairs)-2} " + ("और" if hindi else "more")
        variant_label = "भारत में RAM + स्टोरेज" if hindi else "India variants (RAM + storage)"
        variant = f'<p class="phone-catalogue-variants"><strong>{esc(variant_label)}</strong> {esc(ram_storage)}</p>'
    photo = card.get("photo") or {}
    photo_url, source_url, license_url = (str(photo.get(key) or "") for key in ("url","source","license_url"))
    media = credit = ""
    if (image_root is not None and photo_url.startswith("/assets/phone-photos/") and ".." not in Path(photo_url).parts
        and photo.get("author") and photo.get("license") and source_url.startswith("https://") and license_url.startswith("https://")
        and (image_root / photo_url.lstrip("/")).is_file()):
        media = f'<img class="phone-catalogue-image" src="{esc(photo_url)}" alt="" width="60" height="68" loading="lazy" decoding="async">'
        credit_text, resized = ("फ़ोटो का श्रेय","आकार बदला गया") if hindi else ("Photo credit","resized")
        credit = (f'<details class="phone-catalogue-credit"><summary>{credit_text}</summary>' +
                  link(source_url, photo["author"]) + " · " + link(license_url, photo["license"]) + f' · {resized}</details>')
    elif image_root is not None:
        media = f'<img class="phone-catalogue-image" src="{PHONE_ART}" alt="" width="60" height="60" loading="lazy" decoding="async">'
        credit = f'<small class="phone-catalogue-credit">{GENERIC_CAPTION}</small>'
    cta = "पूरे स्पेसिफिकेशन देखें" if hindi else "View specs"
    heading = "h3" if hindi else "h4"
    alias = " Moto" if brand.casefold() == "motorola" else ""
    search_attr = "" if hindi else f' data-phone-search="{esc(brand + " " + title + alias)}"'
    return (f'<article class="phone-catalogue-card"{search_attr}><div class="phone-catalogue-card-head"><div class="phone-catalogue-identity">'
            f'<p>{esc(brand)}</p><{heading}>{link(path,title)}</{heading}></div>{media}</div>{facts_html}{variant}'
            f'<a class="phone-catalogue-cta" href="{esc(path)}" aria-label="{esc(cta + ": " + title)}">{cta} <span aria-hidden="true">→</span></a>{credit}</article>')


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
        rows.append(f'<tr><th scope="row"><a href="{esc(path)}">{esc(model_title(card))}</a></th><td>{cells or "See model for documented specifications"}</td></tr>')
    return ('<div class="phone-quick-compare"><p>A sample, not a ranking. Choose a phone to see its full specifications.</p>'
            '<div class="mobile-fact-table-wrap" role="region" tabindex="0" aria-label="Selected phone specifications">'
            '<table class="mobile-fact-table"><caption>Specifications for selected phones</caption><thead><tr>'
            '<th scope="col">Model</th><th scope="col">Key specs</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div></div>')


_SCOPED_BUYER_NOTES = {
    "oneplus|12": ("", '<section class="cw-decision-lens" id="buyer-verdict"><h2>OnePlus 12 किसके लिए है?</h2><p><strong>अगर अलग 3× ऑप्टिकल पेरिस्कोप, OIS और 50 W AIRVOOC वायरलेस चार्जिंग चाहिए, तो यह देखें।</strong> OnePlus India इस फ़ोन का वजन 220 g बताता है। वायरलेस स्पीड के लिए उपयुक्त चार्जर चाहिए।</p><h3>कौन-सा भारतीय वेरिएंट लें?</h3><p>12 GB + 256 GB और 16 GB + 512 GB दोनों में UFS 4.0 है। बहुत से बड़े गेम या वीडियो रखते हैं तो 512 GB देखें।</p><h3 id="buyer-comparison">OnePlus 12, 13R या 13?</h3><p><a href="/hi/phones/oneplus-13r/">OnePlus 13R</a> 206 g का है और उसमें 6,000 mAh की घोषित बैटरी और 2× ऑप्टिकल कैमरा है। <a href="/hi/phones/oneplus-13/">OnePlus 13</a> में 3× ऑप्टिकल कैमरा, 50 W AIRVOOC और 1 TB का विकल्प भी है। सिर्फ क्षमता से बैटरी का वास्तविक समय तय नहीं होता।</p><details><summary>क्या 6× के लिए अलग लेंस है?</summary><p>नहीं। OnePlus 64 MP वाले 3× पेरिस्कोप से 6× इन-सेंसर ज़ूम बताता है।</p></details><p><a href="https://www.oneplus.in/12/specs">OnePlus 12 का मूल स्रोत</a> · <a href="https://www.oneplus.in/13r/specs">13R का मूल स्रोत</a> · <a href="https://www.oneplus.in/13/specs">13 का मूल स्रोत</a></p></section>'),
    'xiaomi|14 ultra': (
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Who should buy the Xiaomi 14 Ultra?</h2><p><strong>Consider it if you want two separately stabilized telephoto lenses for different framing: 75 mm equivalent for closer portraits and 120 mm equivalent for a tighter view of distant subjects. Camera specs alone do not prove better photos.</strong></p><h3>Which India variant?</h3><p>Xiaomi India lists 16 GB + 512 GB with LPDDR5X and UFS 4.0. Its India battery is 5,000 mAh typical, with 90 W wired and 80 W wireless charging; maximum modes may require compatible accessories.</p><h3 id="buyer-comparison">Xiaomi 14 Ultra vs Galaxy S26 Ultra</h3><p>Compare Galaxy S26 Ultra if the built-in S Pen and Privacy Display matter more to you than the Xiaomi camera setup. Match phone condition and warranty when comparing an older flagship. <a href="/phones/samsung-galaxy-s26-ultra/">Galaxy S26 Ultra</a></p><details><summary>Is the stated 120× zoom an optical lens?</summary><p>No. Xiaomi lists 120× as digital zoom. Its longer periscope lens is 120 mm equivalent and is specified as 5× telephoto.</p></details><p><a href="https://www.mi.com/in/product/xiaomi-14-ultra/specs/">India manufacturer specifications</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-s26-ultra/">Rival manufacturer specifications</a></p></section>""",
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Xiaomi 14 Ultra किसके लिए है?</h2><p><strong>अगर अलग-अलग फ्रेमिंग के लिए दो स्टेबलाइज़्ड टेलीफोटो चाहिए तो देखें: पोर्ट्रेट के लिए 75 mm के बराबर और दूर के विषय के लिए 120 mm के बराबर। केवल स्पेक से फोटो की गुणवत्ता तय नहीं होती।</strong></p><h3>कौन-सा वेरिएंट लें?</h3><p>Xiaomi India 16 GB + 512 GB, LPDDR5X और UFS 4.0 बताता है। भारत की 5,000 mAh टिपिकल बैटरी में 90 W वायर्ड और 80 W वायरलेस चार्जिंग दर्ज है। उपयुक्त चार्जर ज़रूरी हो सकता है।</p><h3 id="buyer-comparison">Xiaomi 14 Ultra या Galaxy S26 Ultra?</h3><p>S Pen और Privacy Display ज़्यादा काम आते हैं तो Galaxy S26 Ultra से तुलना करें। पुराने फ़्लैगशिप में फ़ोन की हालत और वारंटी का फ़र्क भी देखें। <a href="/hi/phones/samsung-galaxy-s26-ultra/">Galaxy S26 Ultra</a></p><details><summary>क्या 120× ज़ूम ऑप्टिकल है?</summary><p>नहीं। Xiaomi 120× को डिजिटल ज़ूम बताता है। अलग पेरिस्कोप 120 mm के बराबर है और 5× टेलीफोटो के तौर पर दर्ज है।</p></details><p><a href="https://www.mi.com/in/product/xiaomi-14-ultra/specs/">भारत का मूल स्रोत</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-s26-ultra/">दूसरे फ़ोन का मूल स्रोत</a></p></section>""",
    ),
    'samsung|galaxy s26 ultra': (
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Who should buy the Galaxy S26 Ultra?</h2><p><strong>Consider it if you will use the built-in S Pen or its Privacy Display setting. Samsung describes Privacy Display as limiting side viewing angles when enabled. The reviewed India phone weighs 214 g.</strong></p><h3>Which India variant?</h3><p>Samsung lists 12 GB + 256 GB, 12 GB + 512 GB and 16 GB + 1 TB. Pick 512 GB for extra offline storage or 1 TB only if local files or the extra physical RAM justify it.</p><h3 id="buyer-comparison">Galaxy S26 Ultra vs Galaxy S24</h3><p>Compare S24 if compact handling matters more than S Pen or the larger display. Samsung lists 167 g on the reviewed S24 India model, while the S26 Ultra is 214 g. <a href="/phones/samsung-galaxy-s24/">Galaxy S24</a></p><details><summary>Does Privacy Display block every view?</summary><p>No. It reduces side visibility in supported situations when enabled. It is not a substitute for covering sensitive information. The reviewed India pack does not include a travel adapter.</p></details><p><a href="https://www.samsung.com/in/smartphones/galaxy-s26-ultra/">India manufacturer specifications</a> · <a href="https://www.samsung.com/in/business/smartphones/galaxy-s/galaxy-s24-sm-s921bzkqins/">Rival manufacturer specifications</a> · <a href="https://www.samsung.com/in/business/smartphones/galaxy-s/galaxy-s26-ultra-silver-shadow-1tb-sm-s948bzsqins/">India 1 TB weight and box source</a></p></section>""",
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Galaxy S26 Ultra किसके लिए है?</h2><p><strong>अगर S Pen इस्तेमाल करेंगे या Privacy Display चाहिए, तो इसे देखें। Samsung के मुताबिक यह सेटिंग चालू होने पर किनारे से स्क्रीन का दिखना कम करती है। जाँचे गए भारतीय फ़ोन का वजन 214 g है।</strong></p><h3>कौन-सा वेरिएंट लें?</h3><p>Samsung 12 GB + 256 GB, 12 GB + 512 GB और 16 GB + 1 TB देता है। बहुत सारी फ़ाइलें ऑफलाइन रखते हैं तो 512 GB या 1 TB देखें।</p><h3 id="buyer-comparison">Galaxy S26 Ultra या Galaxy S24?</h3><p>कॉम्पैक्ट फ़ोन चाहिए तो S24 देखें। जाँचे गए भारत वाले S24 का वजन 167 g है, जबकि S26 Ultra का 214 g है। <a href="/hi/phones/samsung-galaxy-s24/">Galaxy S24</a></p><details><summary>क्या Privacy Display हर कोण से स्क्रीन छिपाता है?</summary><p>नहीं। चालू करने पर कुछ स्थितियों में किनारे से दिखना घटता है। जाँचे गए भारत वाले पैक में ट्रैवल चार्जर नहीं है।</p></details><p><a href="https://www.samsung.com/in/smartphones/galaxy-s26-ultra/">भारत का मूल स्रोत</a> · <a href="https://www.samsung.com/in/business/smartphones/galaxy-s/galaxy-s24-sm-s921bzkqins/">दूसरे फ़ोन का मूल स्रोत</a> · <a href="https://www.samsung.com/in/business/smartphones/galaxy-s/galaxy-s26-ultra-silver-shadow-1tb-sm-s948bzsqins/">India 1 TB पैक का स्रोत</a></p></section>""",
    ),
    'samsung|galaxy s24': (
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Who should buy the Galaxy S24?</h2><p><strong>Consider the reviewed 167 g India Galaxy S24 if you want a 6.2-inch Samsung with a separate 3× telephoto. The listed 4,000 mAh typical battery is not a runtime measurement.</strong></p><h3>Which India variant?</h3><p>Look at the model code as well as RAM and storage. The Samsung listing here is SM-S921B; the reviewed Flipkart 8 GB + 128 GB Snapdragon 8 Gen 3 listing is SM-S921EZKIINS. Do not treat the chipset as identical.</p><h3 id="buyer-comparison">Galaxy S24 vs Galaxy S26 Ultra</h3><p>Compare S26 Ultra if you prefer a bigger screen or S Pen and do not mind the additional weight. Otherwise the smaller S24 is easier to compare on size and exact model condition. <a href="/phones/samsung-galaxy-s26-ultra/">Galaxy S26 Ultra</a></p><details><summary>Is the travel adapter included?</summary><p>Samsung India says the reviewed SM-S921B pack does not include a travel adapter. Check the box contents for the exact seller SKU.</p></details><p><a href="https://www.samsung.com/in/business/smartphones/galaxy-s/galaxy-s24-sm-s921bzkqins/">India manufacturer specifications</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-s26-ultra/">Rival manufacturer specifications</a> · <a href="https://www.flipkart.com/samsung-galaxy-s24-5g-snapdragon-onyx-black-128-gb/p/itm3469a7107606f">Reviewed India 8/128 Snapdragon listing</a></p></section>""",
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Galaxy S24 किसके लिए है?</h2><p><strong>अगर 6.2 इंच की स्क्रीन और अलग 3× टेलीफोटो कम वजन में चाहिए, तो यहाँ जाँचा गया 167 g का Galaxy S24 देखें। 4,000 mAh टिपिकल क्षमता से चलने का समय तय नहीं होता।</strong></p><h3>कौन-सा वेरिएंट लें?</h3><p>RAM और स्टोरेज के साथ मॉडल कोड मिलाएँ। Samsung की यहाँ दी गई लिस्टिंग SM-S921B है; Flipkart पर जाँचा गया 8 GB + 128 GB Snapdragon 8 Gen 3 वेरिएंट SM-S921EZKIINS है। दोनों को एक ही चिप वाला न मानें।</p><h3 id="buyer-comparison">Galaxy S24 या Galaxy S26 Ultra?</h3><p>बड़ा डिस्प्ले या S Pen चाहिए और वजन से दिक्कत नहीं है तो S26 Ultra देखें। छोटा फ़ोन चाहिए तो S24 का आकार और यूनिट की हालत देखें। <a href="/hi/phones/samsung-galaxy-s26-ultra/">Galaxy S26 Ultra</a></p><details><summary>क्या ट्रैवल चार्जर बॉक्स में है?</summary><p>Samsung India के जाँचे गए SM-S921B पैक में ट्रैवल चार्जर नहीं है। सटीक लिस्टिंग में बॉक्स का सामान मिलाएँ।</p></details><p><a href="https://www.samsung.com/in/business/smartphones/galaxy-s/galaxy-s24-sm-s921bzkqins/">भारत का मूल स्रोत</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-s26-ultra/">दूसरे फ़ोन का मूल स्रोत</a> · <a href="https://www.flipkart.com/samsung-galaxy-s24-5g-snapdragon-onyx-black-128-gb/p/itm3469a7107606f">जाँची गई India Snapdragon लिस्टिंग</a></p></section>""",
    ),
    'redmi|note 13 pro 5g': (
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Who should buy the Redmi Note 13 Pro 5G?</h2><p><strong>Consider it if you want the 200 MP main camera with optical stabilization and the included 67 W adapter. OIS is a useful hardware difference, but high megapixels alone do not prove better photos.</strong></p><h3>Which India variant?</h3><p>India choices are 8 GB + 128 GB, 8 GB + 256 GB or 12 GB + 256 GB. Choose 256 GB for offline video; select 12 GB only if you also need more physical RAM.</p><h3 id="buyer-comparison">Redmi Note 13 Pro 5G vs Redmi Note 13 5G</h3><p>The standard Note 13 5G has a 120 Hz AMOLED screen and an ultrawide camera. Compare it if you do not need the Pro model’s main-camera OIS or 67 W charging. <a href="/phones/redmi-note-13-5g/">Redmi Note 13 5G</a></p><details><summary>Does the ultrawide get OIS too?</summary><p>Xiaomi lists OIS with the main sensor, not the 8 MP ultrawide.</p></details><p><a href="https://www.mi.com/in/product/redmi-note-13-pro-5g/specs/">India manufacturer specifications</a> · <a href="https://www.mi.com/in/product/redmi-note-13-5g/specs/">Rival manufacturer specifications</a></p></section>""",
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Redmi Note 13 Pro 5G किसके लिए है?</h2><p><strong>200 MP मुख्य कैमरे में ऑप्टिकल स्टेबलाइज़ेशन और बॉक्स में 67 W चार्जर चाहिए, तो इसे देखें। ज़्यादा MP से बेहतर फोटो की गारंटी नहीं है।</strong></p><h3>कौन-सा वेरिएंट लें?</h3><p>भारत में 8 GB + 128 GB, 8 GB + 256 GB और 12 GB + 256 GB हैं। ज़्यादा वीडियो सेव करते हैं तो 256 GB लें; 12 GB तभी लें जब ज़्यादा असली RAM भी चाहिए।</p><h3 id="buyer-comparison">Redmi Note 13 Pro 5G या Redmi Note 13 5G?</h3><p>बेस Note 13 5G में 120 Hz AMOLED और अल्ट्रावाइड है। अगर मुख्य कैमरे का OIS या 67 W चार्जिंग ज़रूरी नहीं है तो बेस मॉडल भी देखें। <a href="/hi/phones/redmi-note-13-5g/">Redmi Note 13 5G</a></p><details><summary>क्या अल्ट्रावाइड में भी OIS है?</summary><p>Xiaomi ने OIS मुख्य सेंसर के साथ दर्ज किया है, 8 MP अल्ट्रावाइड के साथ नहीं।</p></details><p><a href="https://www.mi.com/in/product/redmi-note-13-pro-5g/specs/">भारत का मूल स्रोत</a> · <a href="https://www.mi.com/in/product/redmi-note-13-5g/specs/">दूसरे फ़ोन का मूल स्रोत</a></p></section>""",
    ),
    'redmi|note 13 5g': (
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Who should buy the Redmi Note 13 5G?</h2><p><strong>Consider it for a 120 Hz AMOLED panel and an 8 MP ultrawide camera. The display rate does not say how fast a game will run.</strong></p><h3>Which India variant?</h3><p>The India specs distinguish 6 GB, 8 GB and 12 GB physical RAM, with up to 256 GB UFS 2.2 storage. Match the storage paired with the RAM in the listing rather than adding virtual RAM to the physical figure.</p><h3 id="buyer-comparison">Redmi Note 13 5G vs Redmi Note 13 Pro 5G</h3><p>Compare the Pro 5G if optical stabilization on the main camera matters. The smaller model’s advertised 3× in-sensor zoom is not a separate 3× optical lens. <a href="/phones/redmi-note-13-pro-5g/">Redmi Note 13 Pro 5G</a></p><details><summary>Is 3× in-sensor zoom a telephoto lens?</summary><p>No. Xiaomi describes a crop from the main sensor, not a separately documented telephoto camera.</p></details><p><a href="https://www.mi.com/in/product/redmi-note-13-5g/specs/">India manufacturer specifications</a> · <a href="https://www.mi.com/in/product/redmi-note-13-pro-5g/specs/">Rival manufacturer specifications</a></p></section>""",
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Redmi Note 13 5G किसके लिए है?</h2><p><strong>120 Hz AMOLED स्क्रीन और 8 MP अल्ट्रावाइड कैमरा चाहिए, तो इसे देखें। स्क्रीन रिफ्रेश रेट से गेम के FPS तय नहीं होते।</strong></p><h3>कौन-सा वेरिएंट लें?</h3><p>भारत की स्पेक शीट में 6 GB, 8 GB और 12 GB असली RAM और 256 GB तक UFS 2.2 स्टोरेज दर्ज है। ऑर्डर से पहले RAM और स्टोरेज की जोड़ी मिलाएँ; वर्चुअल RAM अलग है।</p><h3 id="buyer-comparison">Redmi Note 13 5G या Redmi Note 13 Pro 5G?</h3><p>मुख्य कैमरे में ऑप्टिकल स्टेबलाइज़ेशन चाहिए तो Pro 5G देखें। बेस मॉडल का 3× इन-सेंसर ज़ूम अलग 3× ऑप्टिकल लेंस नहीं है। <a href="/hi/phones/redmi-note-13-pro-5g/">Redmi Note 13 Pro 5G</a></p><details><summary>क्या 3× इन-सेंसर ज़ूम एक टेलीफोटो लेंस है?</summary><p>नहीं। यह मुख्य सेंसर से क्रॉप लेता है; अलग टेलीफोटो कैमरा दर्ज नहीं है।</p></details><p><a href="https://www.mi.com/in/product/redmi-note-13-5g/specs/">भारत का मूल स्रोत</a> · <a href="https://www.mi.com/in/product/redmi-note-13-pro-5g/specs/">दूसरे फ़ोन का मूल स्रोत</a></p></section>""",
    ),
    'samsung|galaxy f05': (
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Who should buy the Galaxy F05?</h2><p><strong>Consider it for calls and everyday 4G use if you want a 50 MP main camera and a 6.7-inch HD+ display.</strong></p><h3>Which India variant?</h3><p>Samsung documents 4 GB + 64 GB in India. The additional 4 GB advertised as RAM Plus is virtual memory, not extra physical RAM. Samsung lists microSD expansion up to 1 TB.</p><h3 id="buyer-comparison">Galaxy F05 vs Galaxy A06 5G</h3><p>Compare the A06 5G if you need 5G. The F05 is 4G, even if a store groups it with newer Galaxy phones. <a href="/phones/samsung-galaxy-a06-5g/">Galaxy A06 5G</a></p><details><summary>Is the 25 W charger in the box?</summary><p>No. Samsung says the compatible 25 W charger is sold separately. Confirm the exact pack and total cost.</p></details><p><a href="https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f05-blue-64gb-sm-e055fdbdins/">India manufacturer specifications</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-green-64gb-sm-a066blgdins/">Rival manufacturer specifications</a></p></section>""",
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Galaxy F05 किसके लिए है?</h2><p><strong>कॉल और सामान्य 4G उपयोग के लिए देखें, अगर 50 MP का मुख्य कैमरा और 6.7 इंच की HD+ स्क्रीन चाहिए।</strong></p><h3>कौन-सा वेरिएंट लें?</h3><p>भारत में 4 GB + 64 GB दर्ज है। RAM Plus की अतिरिक्त 4 GB वर्चुअल मेमोरी है, असली RAM नहीं। Samsung 1 TB तक microSD सपोर्ट बताता है।</p><h3 id="buyer-comparison">Galaxy F05 या Galaxy A06 5G?</h3><p>5G चाहिए तो A06 5G देखें। किसी स्टोर पर साथ दिखने से F05 का नेटवर्क नहीं बदलता, यह 4G है। <a href="/hi/phones/samsung-galaxy-a06-5g/">Galaxy A06 5G</a></p><details><summary>क्या 25 W चार्जर बॉक्स में है?</summary><p>नहीं। Samsung के मुताबिक 25 W का उपयुक्त चार्जर अलग मिलता है। कुल कीमत और बॉक्स का सामान जाँचें।</p></details><p><a href="https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f05-blue-64gb-sm-e055fdbdins/">भारत का मूल स्रोत</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-green-64gb-sm-a066blgdins/">दूसरे फ़ोन का मूल स्रोत</a></p></section>""",
    ),
    'redmi|a3x': (
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Who should buy the Redmi A3x?</h2><p><strong>Consider it for basic 4G use if a 6.71-inch screen and 5,000 mAh typical capacity matter more than charging speed. Xiaomi India lists 10 W charging.</strong></p><h3>Which India variant?</h3><p>3 GB + 64 GB is the smaller configuration; 4 GB + 128 GB gives you twice as much storage and additional physical RAM.</p><h3 id="buyer-comparison">Redmi A3x vs Galaxy F05</h3><p>The F05 is also 4G but Samsung lists up to 25 W charging with the compatible adapter sold separately. Compare the exact payable total with the adapter if you need one. <a href="/phones/samsung-galaxy-f05/">Galaxy F05</a></p><details><summary>Does 90 Hz apply to every app?</summary><p>No. Xiaomi describes up to 90 Hz in supported apps; the panel resolution is 1650 × 720.</p></details><p><a href="https://www.mi.com/in/product/redmi-a3x/specs/">India manufacturer specifications</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f05-blue-64gb-sm-e055fdbdins/">Rival manufacturer specifications</a></p></section>""",
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Redmi A3x किसके लिए है?</h2><p><strong>कॉल, मैसेज और सामान्य 4G के लिए देखें। 6.71 इंच स्क्रीन और 5,000 mAh टिपिकल बैटरी है, लेकिन चार्जिंग 10 W तक है।</strong></p><h3>कौन-सा वेरिएंट लें?</h3><p>3 GB + 64 GB छोटा वेरिएंट है। 4 GB + 128 GB में दोगुना स्टोरेज और ज़्यादा असली RAM मिलती है।</p><h3 id="buyer-comparison">Redmi A3x या Galaxy F05?</h3><p>F05 भी 4G है, लेकिन Samsung 25 W तक चार्जिंग बताता है। उसका चार्जर अलग मिलता है, तो कुल कीमत की तुलना करें। <a href="/hi/phones/samsung-galaxy-f05/">Galaxy F05</a></p><details><summary>क्या हर ऐप 90 Hz पर चलता है?</summary><p>नहीं। Xiaomi समर्थित ऐप में 90 Hz तक बताता है। स्क्रीन का रिज़ॉल्यूशन 1650 × 720 है।</p></details><p><a href="https://www.mi.com/in/product/redmi-a3x/specs/">भारत का मूल स्रोत</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f05-blue-64gb-sm-e055fdbdins/">दूसरे फ़ोन का मूल स्रोत</a></p></section>""",
    ),
    'redmi|13 5g': (
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Who should buy the Redmi 13 5G?</h2><p><strong>Consider it if you want 128 GB of UFS 2.2 storage and an included 33 W charger.</strong> Xiaomi India lists a 5,030 mAh typical battery and a 108 MP main camera. Megapixels alone do not predict better night shots or video.</p>
<h3>Which India variant?</h3><p>Choose 6 GB + 128 GB or 8 GB + 128 GB; both have the same local storage. A microSD card shares the second SIM position in the hybrid slot.</p>
<h3 id="buyer-comparison">Redmi 13 5G vs Redmi Note 14 5G</h3><p>Compare the <a href="/phones/redmi-note-14-5g/">Note 14 5G</a> if you want a main camera with documented optical stabilization. The 108 MP label on the Redmi 13 is not a reason to judge low-light quality without comparable samples.</p>
<details><summary>What rear-video mode does Xiaomi list?</summary><p>Xiaomi India lists 1080p at 30 fps, not 4K.</p></details>
<p><a href="https://www.mi.com/in/product/redmi-13-5g/specs/">Xiaomi India Redmi 13 specifications and box</a> · <a href="https://www.mi.com/in/product/redmi-note-14-5g/specs/">Xiaomi India Redmi Note 14 camera specifications</a></p></section>""",
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Redmi 13 5G किसके लिए है?</h2><p><strong>128 GB UFS 2.2 स्टोरेज और बॉक्स में 33 W चार्जर चाहिए, तो इसे देखें।</strong> Xiaomi India की सूची में 5,030 mAh टिपिकल बैटरी और 108 MP मुख्य कैमरा है। ज़्यादा मेगापिक्सल से रात की फोटो या वीडियो बेहतर होना तय नहीं है।</p>
<h3>कौन-सा वेरिएंट लें?</h3><p>6 GB + 128 GB और 8 GB + 128 GB में स्टोरेज एक जैसा है। हाइब्रिड स्लॉट में microSD लगाने पर दूसरी SIM की जगह इस्तेमाल होती है।</p>
<h3 id="buyer-comparison">Redmi 13 5G या Redmi Note 14 5G?</h3><p>अगर मुख्य कैमरे में ऑप्टिकल स्टेबलाइज़ेशन चाहिए, तो <a href="/hi/phones/redmi-note-14-5g/">Note 14 5G</a> देखें। कम रोशनी में फैसला करने के लिए समान परिस्थितियों के नमूने देखें।</p>
<details><summary>पीछे के कैमरे की वीडियो सीमा क्या है?</summary><p>Xiaomi India 30 fps पर 1080p बताता है, 4K नहीं।</p></details>
<p><a href="https://www.mi.com/in/product/redmi-13-5g/specs/">Xiaomi India: Redmi 13 स्पेसिफिकेशन और बॉक्स</a> · <a href="https://www.mi.com/in/product/redmi-note-14-5g/specs/">Redmi Note 14 कैमरा स्पेसिफिकेशन</a></p></section>""",
    ),
    'samsung|galaxy a06 5g': (
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Who should buy the Galaxy A06 5G?</h2><p><strong>Consider it if you want 5G and a defined software-support policy and are comfortable with an LCD.</strong> The reviewed India model has a 90 Hz HD+ LCD. Samsung promised four generations of Android upgrades and four years of security updates at launch (India announcement: <time datetime="2025-02-19">19 Feb 2025</time>), not four years from your purchase.</p>
<h3>Which India variant?</h3><p>Samsung launched three RAM + storage options: 4 GB + 64 GB, 4 GB + 128 GB and 6 GB + 128 GB.</p><p class="mobile-fact-note"><strong>Coupon World’s pick: 4 GB RAM + 128 GB storage.</strong> It gives you more space for apps and photos than 4 GB + 64 GB. Choose 6 GB + 128 GB if you often switch between apps and the extra cost makes sense. It adds physical RAM, not storage.</p>
<h3 id="buyer-comparison">Galaxy A06 5G vs Galaxy A16 5G</h3><p>Consider the <a href="/phones/under-15000/samsung-galaxy-a16-5g/">A16 5G</a> if the Full HD+ Super AMOLED screen and longer stated support justify the price difference.</p>
<p><strong>Also note:</strong> Galaxy A06 LTE (4G) is a different model. Look for Galaxy A06 5G in the seller’s title.</p>
<p><a href="https://news.samsung.com/in/samsung-india-launches-galaxy-a06-5g-kaam-ka-5g-with-superfast-connectivity-powerful-performance-at-an-affordable-price">Samsung India launch and variants</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-green-64gb-sm-a066blgdins/">Original source: India A06 5G specifications</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a16-5g-blue-black-128gb-sm-a166pzkhins/">India A16 5G specifications</a></p></section>""",
        """<section class="cw-decision-lens" id="buyer-verdict"><h2>Galaxy A06 5G किसके लिए है?</h2><p><strong>कम बजट में 5G और तय सॉफ्टवेयर सपोर्ट चाहिए, तो इसे देखें।</strong> भारत के मॉडल में 90 Hz वाला HD+ LCD है। Samsung ने लॉन्च की भारतीय घोषणा (<time datetime="2025-02-19">19 फ़रवरी 2025</time>) में चार Android अपग्रेड और चार साल के सुरक्षा अपडेट का वादा किया था। खरीद की तारीख़ से चार नए साल नहीं मिलते।</p>
<h3>कौन-सा वेरिएंट लें?</h3><p>भारत में RAM + स्टोरेज के तीन विकल्प आए थे: 4 GB + 64 GB, 4 GB + 128 GB और 6 GB + 128 GB।</p><p class="mobile-fact-note"><strong>Coupon World की पसंद: 4 GB RAM + 128 GB स्टोरेज।</strong> 64 GB के मुकाबले ऐप, फ़ोटो और डाउनलोड के लिए ज़्यादा जगह मिलेगी। कई ऐप के बीच बार-बार जाते हैं और दाम का फ़र्क़ ठीक लगता है, तो 6 GB + 128 GB देखें। उसमें RAM ज़्यादा है, स्टोरेज उतना ही है।</p>
<h3 id="buyer-comparison">Galaxy A06 5G या Galaxy A16 5G?</h3><p><a href="/phones/under-15000/samsung-galaxy-a16-5g/">A16 5G (अंग्रेज़ी गाइड)</a> का Full HD+ Super AMOLED पैनल और लंबा घोषित सपोर्ट देखें।</p>
<p><strong>यह भी ध्यान रखें:</strong> Galaxy A06 LTE (4G) अलग फ़ोन है। दुकान की लिस्टिंग में पूरा नाम Galaxy A06 5G देखें।</p>
<p><a href="https://news.samsung.com/in/samsung-india-launches-galaxy-a06-5g-kaam-ka-5g-with-superfast-connectivity-powerful-performance-at-an-affordable-price">Samsung India: लॉन्च और वेरिएंट</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-green-64gb-sm-a066blgdins/">मूल स्रोत: A06 5G स्पेसिफिकेशन</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a16-5g-blue-black-128gb-sm-a166pzkhins/">A16 5G स्पेसिफिकेशन</a></p></section>""",
    ),
}


def model_decision_lens(card: dict, hindi: bool = False, compact: bool = False) -> str:
    """Explain one *documented* comparison question without inventing winners.

    A model gets a lens only when two related manufacturer fields have original
    evidence URLs. This is not a performance measurement or a buying verdict.
    Vary the lens among documented topics to avoid duplicating the same boilerplate
    under every model.
    """
    narrow = _SCOPED_BUYER_NOTES.get(card.get("model_key")) if not compact else None
    buyer = narrow[int(hindi)] if narrow else ""
    if narrow and card.get("model_key") == "samsung|galaxy a06 5g":
        return buyer
    facts = dict(accepted_specs(card) if compact else phone_detail_specs(card))
    topics = (
        (("rear_main_mp", "ois"), "Camera evidence", "कैमरा प्रमाण",
         "A sensor resolution and an OIS claim do not establish better photographs. Compare similar original low-light and video samples before deciding.",
         "मेगापिक्सल और OIS की जानकारी से बेहतर फोटो प्रमाणित नहीं होती। समान प्रकाश में फोटो और वीडियो के स्वतंत्र नमूने जाँचें।"),
        (("chipset", "display_refresh_max_hz"), "Gaming and display", "गेमिंग और स्क्रीन",
         "The chipset and refresh rate are only a starting point; how steady games run and how warm the phone gets need side-by-side independent tests.",
         "चिपसेट और रिफ्रेश रेट बस शुरुआत हैं; गेम कितनी स्थिरता से चलते हैं और फ़ोन कितना गर्म होता है, यह आमने-सामने के स्वतंत्र टेस्ट से ही पता चलता है।"),
        (("battery_mah_typical", "wired_charging_max_w"), "Endurance versus charging", "बैटरी और चार्जिंग",
         "Battery capacity is not measured screen-on time; the listed peak charging power is not a full-charge timing result.",
         "बैटरी क्षमता वास्तविक स्क्रीन-ऑन समय नहीं है और घोषित अधिकतम चार्जिंग पावर पूरा चार्ज होने का समय नहीं बताती।"),
        (("network_support", "security_update_policy"), "Connectivity and ownership", "नेटवर्क और दीर्घकालीन उपयोग",
         "Check the exact Indian network variant and the remaining support commitment before deciding how long to keep the handset.",
         "भारतीय नेटवर्क वेरिएंट और बाकी बचे सॉफ्टवेयर सपोर्ट की पुष्टि करके ही लंबे उपयोग का निर्णय लें।"),
        (("ip_rating", "os_upgrade_generations"), "Durability and software", "मजबूती और अपडेट",
         "An IP rating and an update promise cover different risks; neither proves the phone will be reliable overall.",
         "IP सुरक्षा और OS अपडेट अलग जोखिमों से जुड़े हैं; दोनों से कुल भरोसेमंद प्रदर्शन प्रमाणित नहीं होता।"),
    )
    matched = [topic for topic in topics if all(k in facts for k in topic[0])]
    if not matched:
        return buyer
    # All choices require two admissible source-backed fields. Rotation only
    # selects which equally valid evidence question to explain on each page.
    topic = matched[sum(ord(char) for char in str(card.get("model_key") or "")) % len(matched)]
    keys, en_title, hi_title, en_question, hi_question = topic
    evidence = []
    for key in keys:
        item = facts[key]
        evidence.append(
            '<li><strong>' + esc(specification_label(key, item, hindi=hindi)) + ': ' +
            esc((hindi_specification_value(specification_value(key, item)) if hindi
                 else specification_value(key, item))[:140]) + '</strong> · ' +
            link(str(item["source_url"]), "मूल स्रोत" if hindi else "Original source",
                 "noopener noreferrer") + '</li>'
        )
    heading = hi_title if hindi else en_title
    question = hi_question if hindi else en_question
    if compact:
        return '<div class="cw-decision-lens"><strong>' + esc(heading) + ':</strong><ul>' + "".join(evidence) + '</ul><p>' + esc(question) + '</p></div>'
    return (buyer + '<section class="cw-decision-lens"><h2>' +
            ("खरीद से पहले इस मॉडल में क्या जाँचें?" if hindi else "What to check on this model") +
            '</h2><h3>' + esc(heading) + '</h3><ul>' +
            "".join(evidence) + '</ul><p>' + esc(question) + '</p></section>')


def documented_topics(specs: list[tuple[str, dict]]) -> str:
    """Name only the spec areas this page actually documents (for the meta description)."""
    present = {key for key, _ in specs}
    text = " ".join(specification_value(key, item) for key, item in specs)
    topics = []
    if any(key.startswith("display_") for key in present):
        topics.append("display")
    chip = dict(specs).get("chipset")
    if chip and "chip name not confirmed" not in specification_label("chipset", chip):
        topics.append("chipset")
    if any(key.startswith(("rear_", "front_")) for key in present):
        topics.append("camera")
    if present.intersection({"battery_mah_typical", "battery_capacity_description", "battery_and_charging"}):
        topics.append("battery")
    if present.intersection({"wired_charging_max_w", "charging_description"}) or re.search(r"\d+\s?W\b", text):
        topics.append("charging")
    if not topics:
        return "documented specs"
    if len(topics) == 1:
        return topics[0]
    if topics[-2:] == ["battery", "charging"]:
        topics[-2:] = ["battery and charging"]
        return ", ".join(topics)
    return ", ".join(topics[:-1]) + " and " + topics[-1]


def readable_date_html(value) -> str:
    """'2026-11-04' -> <time datetime="2026-11-04">4 Nov 2026</time>; other text stays as is."""
    from python.phone_guides import readable_check_date
    iso = re.search(r"\d{4}-\d{2}-\d{2}", str(value))
    text = esc(readable_check_date(value))
    return f'<time datetime="{iso.group(0)}">{text}</time>' if iso else text


from python.phone_spec_completeness_reviews import render_extra_specs



def iphone_compare_box(current: dict, iphones: list[dict]) -> str:
    """Render an on-page, source-linked iPhone comparison chooser."""
    rows = []
    for item in sorted(iphones, key=lambda x: model_title(x).casefold()):
        specs = dict(accepted_specs(item))
        def value(*keys):
            for key in keys:
                if key in specs:
                    return specification_value(key, specs[key])
            return "See full specs"
        title = model_title(item)
        url = HUB + slug_for(item) + "/"
        compare_specs = [
            {"key": key, "label": specification_label(key, spec), "value": specification_value(key, spec)}
            for key, spec in display_specs(accepted_specs(item))
        ]
        compare_payload = esc(json.dumps(compare_specs, ensure_ascii=False, separators=(",", ":")))
        rows.append(
            f'<tr data-iphone-row="{esc(title)}" data-iphone-specs="{compare_payload}"><th scope="row"><a href="{esc(url)}">{esc(title)}</a></th>'
            f'<td>{esc(value("display_size", "display_description", "display"))}</td>'
            f'<td>{esc(value("chipset", "processor"))}</td>'
            f'<td>{esc(value("rear_camera", "rear_camera_description", "camera"))}</td>'
            f'<td>{esc(value("battery_mah_typical", "battery_capacity_description", "battery_and_charging"))}</td>'
            f'<td><button type="button" class="iphone-compare-toggle" data-iphone-compare="{esc(title)}" aria-pressed="false">Add to compare</button></td></tr>'
        )
    if len(rows) < 2:
        return ""
    table = "".join(rows)
    current_title = model_title(current)
    return f'''<section class="iphone-compare" id="iphone-compare">
<style>
.iphone-compare{{border:1px solid #dbe4ef;border-radius:16px;padding:20px;margin:22px 0;background:#f8fbff}}
.iphone-compare h2{{margin-top:0;color:#102a43}}
.iphone-compare-wrap{{overflow-x:auto}}
.iphone-compare table{{border-collapse:collapse;min-width:980px;width:100%;background:#fff}}
.iphone-compare th,.iphone-compare td{{padding:10px;border-bottom:1px solid #e5eaf1;text-align:left;vertical-align:top}}
.iphone-compare thead th{{background:#eaf3fb}}
.iphone-compare-toggle{{border:1px solid #0f5b8d;border-radius:999px;background:#fff;color:#0f5b8d;padding:7px 10px;font-weight:700;cursor:pointer}}
.iphone-compare-toggle[aria-pressed=true]{{background:#0f5b8d;color:#fff}}
.iphone-compare-result{{margin-top:14px;padding:12px;background:#fff;border-left:4px solid #f26722}}
.iphone-compare-side-by-side{{margin-top:14px;padding:14px;background:#fff;border:1px solid #dbe4ef;border-radius:12px}}
.iphone-compare-side-by-side[hidden]{{display:none}}
.iphone-compare-side-by-side h3{{margin:0 0 6px;color:#102a43}}
.iphone-compare-side-note{{margin:0 0 10px;color:#486581}}
.iphone-compare-side-wrap{{overflow-x:auto}}
.iphone-compare-side-table{{border-collapse:collapse;min-width:680px;width:100%}}
.iphone-compare-side-table th,.iphone-compare-side-table td{{padding:10px;border:1px solid #e5eaf1;text-align:left;vertical-align:top}}
.iphone-compare-side-table thead th{{background:#eaf3fb}}
@media(max-width:700px){{
.iphone-compare{{padding:12px}}
.iphone-compare .iphone-compare-wrap table{{min-width:0}}
.iphone-compare-wrap tr > :nth-child(n+2):nth-child(-n+5){{display:none}}
.iphone-compare .iphone-compare-side-table{{min-width:0;table-layout:fixed;overflow-wrap:anywhere}}
.iphone-compare-side-table th,.iphone-compare-side-table td{{padding:6px;font-size:.83rem}}
}}
</style>
<h2>Compare iPhone models on this page</h2>
<p>Choose two or three models to compare their documented India specifications. Include {esc(current_title)} to see how it compares.</p>
<div class="iphone-compare-wrap"><table>
<thead><tr><th>Model</th><th>Display</th><th>Processor</th><th>Rear camera</th><th>Battery / charging</th><th>Choose</th></tr></thead>
<tbody>{table}</tbody></table></div>
<p class="iphone-compare-result" id="iphone-compare-result" role="status">Selected: none. Choose 2–3 models to compare.</p>
<div class="iphone-compare-side-by-side" id="iphone-compare-side-by-side" hidden aria-live="polite">
<h3>Side-by-side comparison</h3>
<p class="iphone-compare-side-note">Compare the selected models below. Values come from each phone's documented specification page.</p>
<div class="iphone-compare-side-wrap" id="iphone-compare-side-wrap"></div>
</div>
<script>
(()=>{{
const root=document.getElementById('iphone-compare');
if(!root)return;
const buttons=[...root.querySelectorAll('[data-iphone-compare]')];
const rowsByName=new Map([...root.querySelectorAll('[data-iphone-row]')].map(row=>[row.dataset.iphoneRow,row]));
const result=root.querySelector('#iphone-compare-result');
const sideBySide=root.querySelector('#iphone-compare-side-by-side');
const sideWrap=root.querySelector('#iphone-compare-side-wrap');
const selected=new Set();
const fallbackFields=['Display','Processor','Rear camera','Battery / charging'];
function cell(tag,text,scope){{
 const el=document.createElement(tag);
 el.textContent=text;
 if(scope) el.scope=scope;
 return el;
}}
function renderSideBySide(){{
 sideWrap.textContent='';
 if(selected.size<2){{
   sideBySide.hidden=true;
   return;
 }}
 const records=[...selected].map(name=>{{
   const row=rowsByName.get(name);
   let specs=[];
   try{{ specs=JSON.parse(row?.dataset.iphoneSpecs||'[]'); }}catch(error){{ specs=[]; }}
   return {{name,row,specs}};
 }});
 const labels=[];
 records.forEach(record=>record.specs.forEach(spec=>{{
   if(spec.label && !labels.includes(spec.label)) labels.push(spec.label);
 }}));
 const fields=labels.length?labels:fallbackFields;
 const table=document.createElement('table');
 table.className='iphone-compare-side-table';
 const head=document.createElement('thead');
 const headRow=document.createElement('tr');
 headRow.appendChild(cell('th','Specification','col'));
 records.forEach(record=>{{
   const th=cell('th',record.name,'col');
   const link=record.row?.querySelector('th a');
   if(link){{
     th.textContent='';
     const a=document.createElement('a');
     a.href=link.href;
     a.textContent=record.name;
     th.appendChild(a);
   }}
   headRow.appendChild(th);
 }});
 head.appendChild(headRow);
 table.appendChild(head);
 const body=document.createElement('tbody');
 fields.forEach(label=>{{
   const row=document.createElement('tr');
   row.appendChild(cell('th',label,'row'));
   records.forEach(record=>{{
     const spec=record.specs.find(item=>item.label===label);
     row.appendChild(cell('td',spec?.value||'Not documented on this page'));
   }});
   body.appendChild(row);
 }});
 table.appendChild(body);
 sideWrap.appendChild(table);
 sideBySide.hidden=false;
}}
function update(){{
 const names=[...selected];
 if(names.length===0) result.textContent='Selected: none. Choose 2–3 models to compare.';
 else if(names.length===1) result.textContent='Selected: '+names[0]+'. Select one more model to see the side-by-side comparison.';
 else result.textContent='Comparing: '+names.join(' · ')+'.';
 buttons.forEach(b=>{{
   const active=selected.has(b.dataset.iphoneCompare);
   b.setAttribute('aria-pressed',String(active));
   b.textContent=active?'Remove from comparison':'Add to compare';
 }});
 renderSideBySide();
}}
buttons.forEach(b=>b.addEventListener('click',()=>{{
 const name=b.dataset.iphoneCompare;
 if(selected.has(name)) selected.delete(name);
 else if(selected.size<3) selected.add(name);
 else {{
   result.textContent='You can compare up to three models at once.';
   return;
 }}
 update();
 if(selected.size>=2) sideBySide.scrollIntoView({{behavior:'smooth',block:'start'}});
}}));
}})();
</script>
</section>'''

def render_model(card: dict, related: list[dict], iphone_models: list[dict] | None = None) -> str:
    title = model_title(card)
    path = HUB + slug_for(card) + "/"
    canonical = SITE + path
    specs = phone_detail_specs(card)
    nord4 = card["model_key"] == "oneplus|nord 4"
    from python import phone_buyer_rollout
    buyer_note = phone_buyer_rollout.BUYER_NOTES.get(card["model_key"])
    published_check = dated(card.get("research_checked_at"))
    if review_check := dated(REVIEWED_ADDITIONS.get(card["model_key"], {}).get("review_date")):
        published_check = review_check
    from python.phone_guides import readable_check_date
    date_label = f'<p class="mobile-fact-small">Specs last checked against the maker’s pages on <time datetime="{esc(published_check)}">{esc(readable_check_date(published_check))}</time>. This is a research date, not a price or lab-test date.</p>' if published_check else '<p class="mobile-fact-small">Research check date not available.</p>'
    review = REVIEWED_ADDITIONS.get(card["model_key"])
    checked_sources = ""
    if review:
        checked_sources = (
            '<p class="mobile-fact-small">We re-checked the maker’s page on '
            + readable_date_html(review["review_date"])
            + ' to confirm this is the right model. '
            + esc(review["known_limitations"]) + '</p>'
        )
    headline = f"{title} specifications in India"
    seo_title = search_title(title, dict(specs))
    description = f"{title} specs for India: {documented_topics(specs)}, each linked to its source, plus what to check before buying."
    from python import phone_page_guides as guides
    guide = guides.guide_for(slug_for(card))
    if guide:
        seo_title = guide.get("title") or seo_title
        description = guide.get("description") or description
        headline = guide.get("h1") or headline
    rows = []
    sheet_entries = []
    for key, item in display_specs(specs):
        label = specification_label(key, item)
        value = specification_value(key, item)
        source = str(item["source_url"])
        checked = dated(item.get("checked_at") or item.get("checked_date"))
        source_note = f'<span class="mobile-fact-small">Checked {esc(checked)}</span>' if checked else ""
        from python.phone_graphics_evidence import display_label
        source_label = display_label(item) if key == "gpu" else "Manufacturer source"
        device_source = item.get("chipset_source_url") if key == "gpu" else None
        source_chain = " · " + link(device_source, "Phone chipset source", "noopener noreferrer") if device_source else ""
        rows.append(f'<tr><th scope="row">{esc(label)}</th><td>{esc(value)}</td>'
                    f'<td>{link(source, source_label, "noopener noreferrer")}{source_chain} {source_note}</td></tr>')
        sheet_entries.append({"key": key, "label": label, "value": value, "source": source, "source_label": source_label})
    if nord4:
        for key, label, value, url in (
            ("body_material", "Build", "Aluminum unibody.", "https://www.oneplus.in/nord-4"),
            ("android_updates", "Android upgrades", "At least four Android OS generations from launch.", "https://www.oneplus.in/nord-4/specs"),
        ):
            if not any(entry["key"] == key for entry in sheet_entries):
                sheet_entries.append({"key": key, "label": label, "value": value, "source": url,
                                      "source_label": "OnePlus India"})
    from python.phone_spec_completeness_reviews import extra_spec_entries
    from python.spec_sheet import render as render_spec_sheet
    extra_entries = extra_spec_entries(card)
    if buyer_note:
        keys = {entry["key"] for entry in sheet_entries + extra_entries}
        for key, label, value, url in buyer_note["facts"]:
            if key not in keys:
                sheet_entries.append({"key": key, "label": label, "value": value,
                                      "source": url, "source_label": "Manufacturer India source"})
    from python.phone_page_polish import clean_sheet, covered_unknowns, launch_note
    model_key = card["model_key"]
    historical_price = launch_note(model_key)
    from python.samsung_a_series_buyer import MODELS as SAMSUNG_REVIEW_MODELS, checked_line
    a06 = model_key == "samsung|galaxy a06 5g"
    samsung_review = model_key in SAMSUNG_REVIEW_MODELS
    glossary_intro = glossary_hint_ui = ""
    if a06 or samsung_review:
        from python.phone_spec_glossary import hint_ui, prompt_link
        glossary_intro, glossary_hint_ui = prompt_link(), hint_ui()
        if a06 and published_check:
            date_label = (f'<p class="mobile-fact-small">Samsung India specs checked: '
                          f'<time datetime="{esc(published_check)}">{esc(readable_check_date(published_check))}</time>.</p>')
        checked_sources = ""
    spec_sheet_html = render_spec_sheet(clean_sheet(model_key, sheet_entries + extra_entries),
                                        sources_note="", explain_terms=a06 or samsung_review)
    missing = missing_labels(card, specs)
    if guide:
        # Topics the buyer guide answers from the maker's page are no longer "unknown".
        resolved = {str(x).casefold() for x in guide.get("resolved_unknowns") or []}
        missing = [label for label in missing if label.casefold() not in resolved]
    missing = [label for label in missing if label.casefold() not in covered_unknowns(model_key)]
    # Mid-sentence list: lowercase plain words, keep acronyms (GPU, OIS, OS).
    incomplete = ", ".join(label if label[:2].isupper() else label[:1].lower() + label[1:] for label in missing)
    missing_para = (f"<p>We haven’t confirmed these from the maker yet: {esc(incomplete)}.</p>"
                    if missing else "<p>We have the main specs for this phone, but always check the exact version you buy.</p>")
    c = card.get("research_budget_reference")
    budget_text = ("No price is shown on this page." if card.get("model_key") == "oppo|find x9 5g" else
                   'We have an older, dated store price for this phone. We use it only to place the phone in a budget range; '
                   'it is not today\'s price, a stock signal or a ranking input.' if c else
                   'We don\'t have a dated store price for this phone, so it is not placed in a budget range.')
    if guide and guide.get("price"):
        budget_text = (f'The prices above are Apple India store MRPs checked on {guides.nice_date(guide["price"]["current_checked"])}; '
                       'store prices and offers change, so confirm the amount on the retailer page before buying.')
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
                 "Browse Croma category" if retailer_key == "croma" and "/search" not in str(chosen.get("url") or "")
                 else f"Search {retailer_label}")
        retail.append(link(str(chosen["url"]), label, "nofollow sponsored noopener noreferrer"))
    query = urlencode({"q": title})
    search = f"/?{query}#mobileResearchSearch"
    facts = "".join(f"<li>{esc(k)}: <strong>{esc(v)}</strong></li>" for k,v in summary_fields(card, maximum=3))
    photo = card.get("photo")
    photo_html = ""
    if photo:
        credit = f'{photo["title"]} by {photo["author"]}' if photo.get("title") else photo["author"]
        photo_html = (
            f'<figure><img src="{esc(photo["url"])}" width="{photo["width"]}" height="{photo["height"]}" '
            f'alt="{esc(title)}" loading="lazy" decoding="async" style="max-width:100%;height:auto">'
            f'<figcaption>Model photo: {link(photo["source"], credit)} · '
            f'{link(photo["license_url"], photo["license"])} · resized</figcaption></figure>'
        )
    elif apple_url := APPLE_ILLUSTRATIONS.get(slug_for(card)):
        photo_html = (
            f'<figure class="mobile-fact-media"><img src="{esc(apple_url)}" width="1254" height="1254" '
            f'alt="AI illustration of {esc(title)}" decoding="async">'
            f'<figcaption>{AI_CAPTION}</figcaption></figure>'
        )
    elif card.get("model_key") == "oppo|find x9 5g":
        photo_html = ""
    else:
        photo_html = (
            '<figure class="mobile-fact-media">'
            f'<img src="{PHONE_ART}" width="240" height="240" '
            'alt="" loading="lazy" decoding="async">'
            f'<figcaption>{GENERIC_CAPTION}</figcaption></figure>'
        )
    variants = card.get("verified_india_variants") or []
    variant_html = ""
    variant_entries = []

    def storage_label(gb: int, sep: str = " ") -> str:
        return f"1{sep}TB" if gb == 1024 else f"{gb}{sep}GB"

    # The note in "Unknowns" must not contradict the manufacturer-listed
    # configurations shown above it, so it is built from the same list.
    variant_note = (
        " / ".join(f'{item["ram_gb"]} GB + {storage_label(item["storage_gb"])}' for item in variants)
        if variants else _tidy_memory_note(str(card.get("physical_variant_note") or ""))
    )
    if variants:
        for item in variants:
            ram, storage = item["ram_gb"], item["storage_gb"]
            variant_query = urlencode({"q": f"{title} {ram}GB RAM {storage}GB storage"})
            variant_label = (f"{ram} GB + {storage_label(storage)}" if samsung_review else
                             f"{ram} GB RAM / {storage_label(storage)} storage")
            variant_entries.append(
                f'<li id="variant-{ram}-{storage}"><strong>{variant_label}</strong> · '
                f'{link(item["source_url"], "Manufacturer India source")} · '
                f'{link("/?" + variant_query + "#mobileResearchSearch", "Open in comparison tool")}</li>'
            )
        variant_html = (
            '<section><h2>Manufacturer-listed India configurations</h2><p>Memory options listed '
            'for India. The model photo shows the handset design. Confirm current price, stock and '
            'the exact listing with the retailer.</p><ul>' + "".join(variant_entries) + '</ul></section>'
        )
    similar = "".join(render_card(item) for item in related)
    iphone_compare = iphone_compare_box(card, iphone_models or []) if str(card.get("brand", "")).casefold() == "apple" else ""
    if guide:
        guide_retail = " · ".join(retail)
        guide_top = (guides.summary_box(guide) + guides.jump_nav(guide) + guides.price_box(guide, guide_retail)
                     + guides.fit_box(guide))
        guide_mid = guides.new_box(guide) + guides.compare_box(guide)
        guide_end = guides.faq_box(guide) + guides.sources_box(guide)
    else:
        guide_top = f'<p class="lead">{esc(description)}</p>\n'
        guide_mid = guide_end = ""
    budget_guide = (link("/seo/phones-under-10000.html", "Browse the under-₹10k buying guide")
                    if model_key == "redmi|a3x" else link("/phones/under-25000/", "Browse the under-₹25k guide"))
    body = f'''<nav class="crumbs" aria-label="Breadcrumb">{link("/", "Home")} / {link(HUB, "Phone specifications")} / {esc(title)}</nav>
<article><div class="eyebrow">INDIA SMARTPHONE RESEARCH / MANUFACTURER SOURCES</div>
<h1>{esc(headline)}</h1>
{guide_top}{historical_price}{date_label}
{checked_sources}
{photo_html}
{variant_html}
{model_decision_lens(card)}
{f'<section><h2>Key documented facts</h2><ul>{facts}</ul></section>' if not a06 else ""}
<section id="specifications"><h2>Specifications and original sources</h2>
<p>{len(display_specs(specs))} specs, each with a link to where we found it. If the phone comes in more than one RAM/storage version, check the one you want on the maker’s India page.</p>
{glossary_intro}{spec_sheet_html}</section>{glossary_hint_ui}
{guide_mid}{iphone_compare}<section><h2>Unknowns</h2>{missing_para}
<p>{esc(budget_text)}</p><p>{esc(variant_note if variant_note.startswith("Check ") else "RAM/storage versions listed: " + variant_note if variant_note else "Confirm the exact RAM/storage version at the store before buying.")}</p></section>
<section><h2>Compare this phone with others</h2><p>Use Coupon World's existing research filter and compare up to three documented phones side by side.</p>
<p>{link("/compare/", "Open the phone comparison workspace")} · {budget_guide} · {link(search, "Open this model in the phone research tool")}</p></section>
<section><h2>Check retailer listings</h2><p class="mobile-fact-links">{" · ".join(retail)}</p></section>
{guide_end}
</article><section><h2>Related documented phone research</h2><div class="mobile-fact-grid">{similar}</div></section>'''
    if buyer_note:
        description = f"{title} India buying guide: who it suits, which storage to pick, trade-offs and source-linked specifications."
        seo_title = f"{title} India: Buying Advice, Variants & Specs"
        # Keep a credited model photo. Only the explicitly reviewed F70 Pro
        # uses a labelled, compact generic illustration below the comparison.
        exact_variants = (
            (('<h3>Exact RAM + storage options and sources</h3><ul>' if samsung_review else
              '<h3>Exact configurations and sources</h3><ul>') + "".join(variant_entries) + '</ul>')
            if variant_entries else ""
        )
        model_key = card["model_key"]
        buyer_photo = photo_html if photo else ""
        if not buyer_photo and model_key == "samsung|galaxy f70 pro 5g":
            from python.product_artwork import artwork_figure
            buyer_photo = artwork_figure(PHONE_ART, "mobile-fact-media", size=144)
        buyer_content = phone_buyer_rollout.render(
            buyer_note, title, retail, spec_sheet_html, buyer_photo, exact_variants, model_key,
            check_date=(checked_line(published_check, readable_check_date(published_check))
                        if samsung_review and published_check else ""),
            guide_intro=glossary_intro if samsung_review else "", align_samsung=samsung_review,
        )
        body = f'''<nav class="crumbs" aria-label="Breadcrumb">{link("/", "Home")} / {link(HUB, "Phone specifications")} / {esc(title)}</nav>
<article><div class="eyebrow">INDIA BUYING GUIDE</div><h1>{esc(headline)}</h1>
{historical_price}{buyer_content}{glossary_hint_ui if samsung_review else ""}
{iphone_compare}<section><h2>{"Comparison tools" if samsung_review else "Compare before buying"}</h2><p>{link("/compare/", "Open the phone comparison workspace")} · {link(search, "Find this phone in the catalogue")}</p></section>
</article><section><h2>Related documented phone research</h2><div class="mobile-fact-grid">{similar}</div></section>'''
    if nord4:
        # Editorial layout for this exact page only. Keep the shared source-backed
        # sheet, retailer-search links, comparison tools and canonical route.
        description = ("OnePlus Nord 4 India buying guide: who should buy it, 128 GB vs 256 GB storage, "
                       "metal build, update promise and source-linked specs.")
        seo_title = "OnePlus Nord 4 India: Buying Advice, Variants & Specs"
        headline = "OnePlus Nord 4 India: Specs, Variants & Buying Guide"
        evidence = link("https://www.oneplus.in/nord-4/specs", "OnePlus India specifications")
        build_source = link("https://www.oneplus.in/nord-4", "OnePlus India build and IP65 details")
        body = f'''<nav class="crumbs" aria-label="Breadcrumb">{link("/", "Home")} / {link(HUB, "Phone specifications")} / {esc(title)}</nav>
<article><div class="eyebrow">INDIA BUYING GUIDE</div>
<h1>{esc(headline)}</h1>
<section class="cw-decision-lens" aria-labelledby="nord4-verdict"><div class="mobile-fact-note">
<h2 id="nord4-verdict">Who should buy the OnePlus Nord 4?</h2>
<p><strong>Consider it for the aluminum body, 100 W charging and long software support.</strong>
Look elsewhere if you want a dedicated telephoto camera: the rear setup is a 50 MP main camera with OIS and an 8 MP ultrawide. {link("https://www.oneplus.in/nord-4/specs", "Original source")}.</p>
<p><a href="#nord4-variants">Choose a variant</a> · <a href="#nord4-price">Check retailer listings</a> · <a href="#nord4-rivals">Compare rivals</a> · <a href="#specifications">See full specs</a></p>
</div></section>
<section id="nord4-variants"><h2>128 GB or 256 GB?</h2>
<div class="mobile-fact-grid">
<div class="mobile-fact-card"><h3>8 GB + 128 GB</h3><p>Uses UFS 3.1. Pick this if the price saving matters more than extra space.</p></div>
<div class="mobile-fact-card"><h3>8 GB or 12 GB + 256 GB</h3><p>Uses faster UFS 4.0. Pick this if you keep large games or shoot a lot of video.</p></div>
</div><p class="mobile-fact-small">India configurations: {evidence}.</p></section>
<section id="nord4-price"><h2>Check today’s price and stock</h2>
<p>No verified current price is shown. These links open store searches; match the RAM and storage before buying.</p>
<p class="mobile-fact-links">{" · ".join(retail)}</p></section>
<section id="nord4-rivals" aria-labelledby="nord4-rivals-heading">
<h2 id="nord4-rivals-heading">OnePlus Nord 4 vs realme GT 6T vs POCO F6</h2>
<div class="mobile-fact-table-wrap" role="region" aria-label="Scrollable phone comparison" tabindex="0">
<table class="mobile-fact-table" style="min-width:34rem">
<caption>Manufacturer specifications for three alternatives. Swipe or scroll on a small screen.</caption>
<thead><tr><th scope="col">Feature</th><th scope="col">OnePlus Nord 4</th><th scope="col">realme GT 6T</th><th scope="col">POCO F6</th></tr></thead>
<tbody>
<tr><th scope="row">Chipset</th><td>Snapdragon 7+ Gen 3</td><td>Snapdragon 7+ Gen 3</td><td>Snapdragon 8s Gen 3</td></tr>
<tr><th scope="row">Battery (typical)</th><td>5,500 mAh</td><td>5,500 mAh</td><td>5,000 mAh</td></tr>
<tr><th scope="row">Wired charging (up to)</th><td>100 W</td><td>120 W</td><td>90 W</td></tr>
<tr><th scope="row">Original specifications</th><td>{evidence}</td><td>{link("https://www.realme.com/in/realme-gt-6t/specs", "realme India specs")}</td><td>{link("https://www.mi.com/global/product/poco-f6/specs/", "POCO specs")} · {link("https://www.flipkart.com/poco-f6-5g-titanium-256-gb/p/itme731d9a334947", "India configuration")}</td></tr>
</tbody></table></div>
<h3>Which one is right for you?</h3>
<ul><li><strong>Nord 4:</strong> Pick it for the aluminum unibody and the stated six years of security updates. If buying for storage speed, choose 256 GB: the 128 GB variant uses UFS 3.1, not UFS 4.0. {evidence}.</li>
<li><strong>realme GT 6T:</strong> Compare it if the higher supported 120 W wired charging power matters. It uses the same Snapdragon 7+ Gen 3 as the Nord 4, and the India 128 GB variant also uses UFS 3.1. {link("https://www.realme.com/in/realme-gt-6t/specs", "realme India specs")}.</li>
<li><strong>POCO F6:</strong> Compare it if you specifically want Snapdragon 8s Gen 3 and UFS 4.0. The manufacturer specification is global; use the linked India listing to check the exact configuration. {link("https://www.mi.com/global/product/poco-f6/specs/", "POCO global specs")}.</li></ul>
<p>Charging wattage is not measured charge time. This is not a price or stock comparison.</p>
<p>{link("/compare/", "Open the full comparison workspace")} · {link(search, "Find Nord 4 in the catalogue")}</p></section>
<section id="specifications"><h2>Specifications and original sources</h2>{spec_sheet_html}</section>
<section><h2>Buyer FAQs</h2>
<details><summary>How long will it get updates?</summary><p>OnePlus promises at least four Android OS upgrades and six years of security updates, counted from launch, not from your purchase date. {evidence}.</p></details>
<details><summary>Is a charger included in India?</summary><p>Yes. OnePlus lists a 100 W SUPERVOOC adapter in the India box. {evidence}.</p></details>
<details><summary>Is it waterproof?</summary><p>It is rated IP65 for dust and water resistance. Do not treat it as safe to submerge. {build_source}.</p></details>
</section>

<details><summary>Unknowns and purchasing limitations</summary><p>This buying advice uses manufacturer specifications, not testing by Coupon World. {link("/seo/phone-research-evidence-method.html", "Read our evidence methodology")}.</p></details>
</article><section><h2>Related documented phone research</h2><div class="mobile-fact-grid">{similar}</div></section>'''
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": headline, "url": canonical,
         "description": description, "about": {"@type": "Thing", "name": title},
         "isPartOf": {"@type": "WebSite", "name": "Coupon World", "url": SITE + "/"},
         **({"dateModified": published_check} if published_check else {})},
        breadcrumb_schema(title, canonical),
    ]}
    if guide and guides.faq_schema(guide):
        schema["@graph"].append(guides.faq_schema(guide))
    return html_doc(seo_title, description, path, body, schema)


def render_hub(cards: list[dict], *, image_root: Path | None = None) -> str:
    title = f"{len(cards)} Smartphones in India: Specs & Comparison"
    description = (f"Browse {len(cards)} phones by brand. Compare processors, displays, batteries and cameras, and open each model for sources and confirmed India variants.")
    checked_dates = [checked for card in cards if (checked := dated(card.get("research_checked_at")))]
    latest = max(checked_dates, default=None)
    update_note = ""
    if latest:
        readable = date.fromisoformat(latest).strftime("%d %B %Y").lstrip("0")
        update_note = f'<p class="phone-hub-check">Most recent specification check: <time datetime="{latest}">{readable}</time></p>'
    by_brand: dict[str, list[dict]] = {}
    for card in cards:
        brand = str(card["brand"])
        brand = {"iqoo": "iQOO", "oneplus": "OnePlus", "realme": "realme", "poco": "POCO"}.get(brand.casefold(), brand)
        by_brand.setdefault(brand, []).append(card)
    groups = sorted(by_brand.items(), key=lambda group: group[0].casefold())
    brand_links = "".join(f'<a href="#brand-{index}">{esc(brand)} <span aria-hidden="true">{len(rows)}</span></a>'
                          for index, (brand, rows) in enumerate(groups, 1))
    sections = "".join(f'<section class="phone-hub-brand" data-phone-brand id="brand-{index}"><h3>{esc(brand)}</h3><div class="phone-catalogue-grid">'
                       + "".join(render_catalogue_card(c, image_root=image_root) for c in sorted(rows, key=lambda r: model_title(r).casefold()))
                       + "</div></section>" for index, (brand, rows) in enumerate(groups, 1))
    body = f'''<div class="phone-hub">
<nav class="crumbs" aria-label="Breadcrumb">{link("/", "Home")} / Phones</nav>
<section class="phone-hub-hero" aria-labelledby="phone-hub-title">
<p class="phone-hub-kicker">PHONE SPECIFICATIONS · INDIA</p>
<h1 id="phone-hub-title">Smartphone specs at a glance</h1>
<p class="phone-hub-lead">Compare the key specs. Open a model for its manufacturer sources and confirmed India variants, where available.</p>
<ul class="phone-hub-metrics"><li><strong>{len(cards)}</strong> phones</li><li><strong>{len(groups)}</strong> brands</li></ul>
{update_note}
<div class="phone-hub-actions">{link("#browse-phones", "Browse by brand")} {link("/guides/phone-budget-guides/", "Buying guides")}</div>
</section>
<section id="browse-phones" aria-labelledby="phone-browse-title">
<h2 id="phone-browse-title">Find a phone by model or brand</h2>
<div class="phone-hub-filter" role="search" aria-label="Search this catalogue" hidden>
<label for="phone-hub-query">Model or brand</label>
<div><input id="phone-hub-query" type="search" autocomplete="off" maxlength="80" placeholder="e.g. Galaxy A36 or Motorola">
<button id="phone-hub-clear" type="button">Clear</button></div>
<p id="phone-hub-status" role="status" aria-live="polite"></p>
</div>
<nav class="mobile-fact-brand-nav" aria-label="Browse by brand"><div class="phone-hub-brand-nav">{brand_links}</div></nav>
<details class="phone-catalogue-table"><summary>Quick comparison: selected phones</summary>{quick_compare_table(cards)}</details>
<p class="phone-hub-empty" hidden>No matches in this catalogue. Try a shorter search or {link("/#mobileResearchSearch", "search all phones")}.</p>
{sections}
</section>
<section class="phone-hub-checklist"><h2>What matters when you compare</h2><ul>
<li><strong>Display:</strong> Compare panel type, size and refresh rate. A higher refresh rate is not a brightness measurement.</li>
<li><strong>Battery and camera:</strong> Capacity and megapixels are useful starting points. For real battery life and photo quality, look for independent tests.</li>
<li><strong>Memory:</strong> Match the physical RAM and storage of the India variant before checking a retailer.</li>
</ul></section></div>'''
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
        iphone_models = [c for c in selected if str(c.get("brand", "")).casefold() == "apple"]
        (target / "index.html").write_text(render_model(card, related, iphone_models), encoding="utf-8")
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


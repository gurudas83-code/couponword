"""Fill missing, exact-model technical details without touching shopping/ranking inputs."""
from datetime import date
from functools import lru_cache
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from python.phone_graphics_evidence import _device_source

DATA = Path(__file__).resolve().parents[1] / "data" / "phone_spec_completeness_reviews.json"
ALLOWED = frozenset("""
storage_options storage_gb cpu_layout neural_engine display_brightness dimensions weight rear_video
battery_endurance wireless_charging wifi bluetooth positioning sim_type nfc charging_port
speaker_system phone_sensors wired_charge_reference
ois comparison_software rear_ultrawide_note ip_rating security_cadence comparison_refresh_note display_resolution
""".split())

# Exact handset display reporting, not flicker/PWM, game frame rate or a sibling panel.
INDEPENDENT_REFRESH = {
    'apple|iphone 11':
        'https://www.phonearena.com/reviews/iphone-16e-vs-iphone-11_id7016',
    'apple|iphone 13':
        'https://www.notebookcheck.net/Apple-iPhone-13-Smartphone-Review-High-quality-Apple-phone-with-an-even-brighter-display.572153.0.html',
    'apple|iphone 15':
        'https://www.notebookcheck.net/Apple-iPhone-15-smartphone-in-review-The-Apple-phone-finally-zooms-in-closer.762555.0.html',
    'apple|iphone 15 256gb':
        'https://www.notebookcheck.net/Apple-iPhone-15-smartphone-in-review-The-Apple-phone-finally-zooms-in-closer.762555.0.html',
    'apple|iphone 15 512gb':
        'https://www.notebookcheck.net/Apple-iPhone-15-smartphone-in-review-The-Apple-phone-finally-zooms-in-closer.762555.0.html',
    'apple|iphone 15 plus':
        'https://www.indiatoday.in/technology/reviews/story/iphone-15-plus-review-vs-iphone-15-a-pro-in-all-but-name-2441914-2023-09-28',
    'apple|iphone 15 plus 256gb':
        'https://www.indiatoday.in/technology/reviews/story/iphone-15-plus-review-vs-iphone-15-a-pro-in-all-but-name-2441914-2023-09-28',
    'apple|iphone 16':
        'https://www.notebookcheck.net/Apple-iPhone-16-smartphone-review-More-innovations-than-one-would-think.908118.0.html',
    'apple|iphone 16 plus':
        'https://www.notebookcheck.net/Apple-iPhone-16-Plus-smartphone-review-The-big-one-with-a-new-design-and-lots-of-buttons.895629.0.html',
    'apple|iphone 16e 256gb':
        'https://www.notebookcheck.net/Apple-s-new-budget-wonder-weapon-against-the-competition-Apple-iPhone-16e-review.1009234.0.html',
    'apple|iphone 16e iphone se 4':
        'https://www.notebookcheck.net/Apple-s-new-budget-wonder-weapon-against-the-competition-Apple-iPhone-16e-review.1009234.0.html',
    'apple|iphone 17e':
        'https://www.notebookcheck.net/A-big-seller-despite-many-cut-corners-Apple-iPhone-17e-smartphone-review.1260530.0.html',
    'apple|iphone 17e 512gb':
        'https://www.notebookcheck.net/A-big-seller-despite-many-cut-corners-Apple-iPhone-17e-smartphone-review.1260530.0.html',
    'apple|iphone se 2022 iphone se 3':
        'https://www.dxomark.com/apple-iphone-se-2022-display-test/',
}

APPLE_INDIA_PRODUCT_SPECS = {
    "apple|iphone 18 pro": "https://www.apple.com/in/iphone-18-pro/specs/",
    "apple|iphone 18 pro max": "https://www.apple.com/in/iphone-18-pro/specs/",
    "apple|iphone air": "https://www.apple.com/in/iphone-air/specs/",
}

def _field_source(key, field, fact, default):
    url = fact.get("source_url", default)
    if fact.get("source_kind") == "independent_refresh_review":
        return field == "comparison_refresh_note" and url == INDEPENDENT_REFRESH.get(key)
    return fact.get("source_kind") is None and _device_source(url)


@lru_cache(maxsize=1)
def source_manifest():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    date.fromisoformat(data["checked_on"])
    for key, row in data["models"].items():
        url = row["source_url"]
        if (not re.fullmatch(r"[a-z0-9 /+.-]+\|[a-z0-9 +./-]+", key) or
                row.get("source_kind") != "phone_manufacturer" or not _device_source(url)):
            raise ValueError("Invalid specification review data: " + key)
        if key.startswith("apple|") and url != APPLE_INDIA_PRODUCT_SPECS.get(key) and (
                urlsplit(url).hostname != "support.apple.com" or not re.fullmatch(r"/en-in/\d{6}", urlsplit(url).path)):
            raise ValueError("Apple audit requires the reviewed India model technical specification")
        for field, fact in row["fields"].items():
            if (field not in ALLOWED or not isinstance(fact.get("label"), str) or
                    not _field_source(key, field, fact, url) or
                    (fact.get("status") not in (None, "not_disclosed")) or
                    not isinstance(fact.get("value"), str) or not 0 < len(fact["label"]) < 75 or
                    not 0 < len(fact["value"]) < 320):
                raise ValueError("Invalid specification review field: " + field)
    return data


def enrich(card):
    """Add detail-only data, and leave sourced or unsourced existing values intact."""
    data = source_manifest()
    review = data["models"].get(card.get("model_key"))
    if not review:
        return card
    original = card.get("specifications") or {}
    accepted = {}
    for key, fact in review["fields"].items():
        existing = original.get(key)
        value = existing.get("value") if isinstance(existing, dict) else existing
        if value not in (None, "", [], {}):
            continue
        accepted[key] = dict(fact, source_url=fact.get("source_url", review["source_url"]), checked_on=data["checked_on"])
    if accepted:
        card["audit_extra_specifications"] = accepted
    return card


def render_extra_specs(card, *, hindi=False):
    fields = card.get("audit_extra_specifications") or {}
    if not fields:
        return ""
    title = "निर्माता से सत्यापित अतिरिक्त स्पेसिफिकेशन" if hindi else "More specifications verified from the manufacturer"
    independent = any(fact.get("source_kind") == "independent_refresh_review" for fact in fields.values())
    if independent:
        title = "स्रोतों से सत्यापित अतिरिक्त स्पेसिफिकेशन" if hindi else "More source-verified specifications"
    def source_label(fact):
        if fact.get("source_kind") == "independent_refresh_review":
            return "स्वतंत्र समीक्षा" if hindi else "Independent hands-on review"
        return "कंपनी का स्रोत" if hindi else "Manufacturer source"
    rows = "".join(
        f'<div><dt>{escape(fact["label"])}</dt><dd>{escape(fact["value"])} · '
        f'<a href="{escape(fact["source_url"], quote=True)}">{source_label(fact)}</a></dd></div>'
        for fact in fields.values()
    )
    return f'<section class="phone-audit-extra"><h2>{title}</h2><dl>{rows}</dl></section>'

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
ois comparison_software rear_ultrawide_note ip_rating security_cadence comparison_refresh_note
""".split())


@lru_cache(maxsize=1)
def source_manifest():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    date.fromisoformat(data["checked_on"])
    for key, row in data["models"].items():
        url = row["source_url"]
        if (not re.fullmatch(r"[a-z0-9 /+.-]+\|[a-z0-9 +./-]+", key) or
                row.get("source_kind") != "phone_manufacturer" or not _device_source(url)):
            raise ValueError("Invalid specification review data: " + key)
        if key.startswith("apple|") and (urlsplit(url).hostname != "support.apple.com" or
                not re.fullmatch(r"/en-in/\d{6}", urlsplit(url).path)):
            raise ValueError("Apple audit requires the reviewed India model technical specification")
        for field, fact in row["fields"].items():
            if (field not in ALLOWED or not isinstance(fact.get("label"), str) or
                    not _device_source(fact.get("source_url", url)) or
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
    source = "कंपनी का स्रोत" if hindi else "Manufacturer source"
    rows = "".join(
        f'<div><dt>{escape(fact["label"])}</dt><dd>{escape(fact["value"])} · '
        f'<a href="{escape(fact["source_url"], quote=True)}">{source}</a></dd></div>'
        for fact in fields.values()
    )
    return f'<section class="phone-audit-extra"><h2>{title}</h2><dl>{rows}</dl></section>'

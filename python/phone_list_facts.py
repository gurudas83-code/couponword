"""Give the all-phones filters and comparison the facts the pages already print.

The feeds hold some facts as a number ("battery_mah_typical": 6000) and others
only as a sentence ("6,000 mAh typical"). The list filters read numbers, so a
phone whose card said "6,000 mAh" was missing from the 6000 mAh filter and
showed "Not recorded" in a comparison. This module reads those published
sentences. It never overrides a recorded number and it leaves a fact blank
when the sentence is hedged, negative or about something else (reverse or
wireless charging, touch sampling, adapter ratings).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

FEEDS = ("mobile_research_catalogue", "india_18_budget_phone_research",
         "india_recent_manufacturer_research", "india_sales_eight_research")
# Feed field -> the label the same fact carries on a phone page.
FIELD_LABELS = {
    "battery_capacity_description": "Battery capacity", "battery_and_charging": "Battery and charging",
    "charging_description": "Charging", "display_refresh_description": "Refresh rate",
    "display_refresh_rate": "Refresh rate", "display_type_description": "Display type",
    "display_size_description": "Display size", "display": "Display", "ingress_protection": "Ingress protection",
    "durability": "Durability", "build_and_sensors": "Durability", "ip_rating": "Ingress protection",
    "rear_camera_system": "Rear camera system", "rear_camera_description": "Rear cameras",
    "front_camera_system": "Front camera", "os_and_updates": "Software / updates",
}
HEDGED = re.compile(r"\b(?:unconfirmed|unverified|not (?:stated|confirmed|listed|published|verified|given|specified)|conflict\w*|disputed|disagree\w*|neither|omits?|does not (?:state|list|give|publish)|no (?:official )?(?:ip|ingress))\b", re.I)
MEGAPIXELS = r"(?<![\d.])(\d{1,3}(?:\.\d+)?)\s*MP\b"
YEARS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8}


# A 4G and a 5G phone sold under one name: never share facts between them.
SEPARATE_5G = {"lava-bold-n2-5g", "lava-virat-v1-5g"}


def _key(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower().replace("+", " plus ")).strip("-")
    slug = re.sub(r"^(\w+)-\1-", r"\1-", slug)
    if slug in SEPARATE_5G:
        return slug
    return re.sub(r"-5g$", "", re.sub(r"-(?:midnight|frost|bahama)$", "", slug))


def _rows(rows: list[tuple[str, str]], label: str) -> list[str]:
    return [value for name, value in rows if re.fullmatch(label, name.replace("ⓘ", "").strip(), re.I)]


def _clauses(value: str) -> list[str]:
    return re.split(r"[;+]|,(?!\d)|\.\s|\s(?:and|or|with|via)\s", value)


def _battery(rows):
    found = []
    for value in _rows(rows, r"battery|(?:typical |rated |minimum rated )?battery capacity(?: \(rated\))?|battery (?:and|/) charging"):
        for match in re.finditer(r"(\d{1,2},?\d{3})\s*mAh(?=([^;,.(]*))", value, re.I):
            size = int(match.group(1).replace(",", ""))
            if 2000 <= size <= 12000:
                found.append((("typical" not in match.group(2).lower()), ("rated" in match.group(2).lower() or "minimum" in match.group(2).lower()), size))
    return min(found, key=lambda x: x[:2])[2] if found else None


def _refresh(rows):
    for value in _rows(rows, r"(?:display )?refresh rate") + _rows(rows, r"display(?: type| panel)?"):
        rates = [int(m.group(1)) for m in re.finditer(r"(\d{2,3})\s*Hz(?!\s*(?:instant\s+)?(?:touch|sampling|PWM))", value, re.I)]
        rates = [r for r in rates if r in (60, 90, 120, 144, 165, 185)]
        if rates:
            return max(rates)
    return None


def _charging(rows):
    for value in _rows(rows, r"wired charging|charging|battery (?:and|/) charging"):
        # "50% in 30 min with a 60 W or higher adapter" is about the adapter.
        if HEDGED.search(value) or re.search(r"\bor higher\b|\brated \d+\s*W", value, re.I):
            continue
        for clause in _clauses(value):
            if re.search(r"wireless|magsafe|\bqi2?\b|airvooc|reverse|adapt[eo]r|charger|\bmin\b|standard", clause, re.I):
                continue
            match = re.search(r"\b(\d{2,3})\s*W\b", clause)
            if match and 10 <= int(match.group(1)) <= 150:
                return int(match.group(1))
    return None


def _ois(rows):
    values = _rows(rows, r"optical (?:image )?stabili[sz]ation|ois")
    for value in values:
        if re.match(r"\s*(?:no\b|not (?:equipped|supported|available|present))", value, re.I):
            return "NO"
        if re.search(r"\b(?:no|not|without|but|however|reports|EIS|electronic)\b", value, re.I) or HEDGED.search(value):
            continue
        if re.search(r"\bOIS\b|optical (?:image )?stabili", value, re.I) or re.match(r"\s*(?:yes|supported)\b", value, re.I):
            return "YES"
    return None


def _ingress(rows):
    for value in _rows(rows, r"ingress protection|protection|(?:dust|water)\b.*(?:resistance|dust)|durability"):
        if HEDGED.search(value):
            continue
        codes = list(dict.fromkeys(c.upper() for c in re.findall(r"\bIP[X\d]\dK?\b", value, re.I)))
        if codes:
            return " / ".join(codes)
    return None


def _security(rows):
    for value in _rows(rows, r"software / (?:security support|updates)|os and security updates|update promise|support"):
        if re.search(r"unverified|unconfirmed|conflict", value, re.I):
            continue
        match = re.search(r"\b(\d|one|two|three|four|five|six|seven|eight)[ -]years?(?:['’])?(?: of)? security", value, re.I)
        if match:
            word = match.group(1).lower()
            return YEARS.get(word) or int(word)
    return None


def _inches(rows):
    for value in _rows(rows, r"display(?: type| size| details)?"):
        match = re.search(r"\b(\d\.\d{1,2})\s*(?:″|\"|-?\s*inch)", value)
        if match and 4 <= float(match.group(1)) <= 8.5 and "cover" not in value.lower():
            return float(match.group(1))
        # India pages often give the screen only in centimetres.
        match = re.search(r"\b(\d{2}\.\d{1,2})\s*cm\b", value)
        if match and 12 <= float(match.group(1)) <= 21 and "cover" not in value.lower():
            return round(float(match.group(1)) / 2.54, 2)
    return None


def _main_camera(rows):
    for value in _rows(rows, r"main camera|rear cameras?(?: system)?|cameras"):
        match = re.search(MEGAPIXELS + r"(?!\s*(?:mode|front|selfie))", value, re.I)
        if match and 8 <= float(match.group(1)) <= 200 and not re.match(r"\s*(?:front|selfie)", value, re.I):
            return float(match.group(1))
    return None


def _front_camera(rows):
    for value in _rows(rows, r"front cameras?(?: system| detail)?"):
        match = re.search(MEGAPIXELS, value, re.I)
        if match and 1 <= float(match.group(1)) <= 60 and not HEDGED.search(value[:match.end()]):
            return float(match.group(1))
    for value in _rows(rows, r"cameras|rear cameras"):
        match = re.search(r"\b(\d{1,2})\s*MP\s*(?:front|selfie)", value, re.I)
        if match:
            return int(match.group(1))
    return None


def _ultrawide(rows):
    for value in _rows(rows, r"rear ultrawide|ultra-?wide camera"):
        match = re.match(r"\s*(?:Up to )?(\d{1,2})\s*MP\b", value, re.I)
        if match and not re.search(r"\bno\b|\bnot\b", value.split(";")[0], re.I):
            return int(match.group(1))
    return None


def _chip(rows):
    for value in _rows(rows, r"processor|chipset"):
        name = re.split(r"[,;(]", value)[0].strip().rstrip(".")
        name = re.sub(r"\s+(?:Octa-core )?Processor$", "", name)
        if re.search(r"[A-Za-z]{3}", name) and not HEDGED.search(name) and len(name) <= 48:
            return name
    return None


READERS = {"mah": _battery, "hz": _refresh, "w": _charging, "ois": _ois, "ip": _ingress, "sec": _security,
           "inch": _inches, "main": _main_camera, "front": _front_camera, "uw": _ultrawide, "chip": _chip}


def read(rows: list[tuple[str, str]]) -> dict:
    """Facts stated plainly in published (label, sentence) rows."""
    found = {key: reader(rows) for key, reader in READERS.items()}
    return {key: value for key, value in found.items() if value is not None}


AUDITED = Path(__file__).resolve().parents[1] / "data/phone_spec_completeness_reviews.json"
BATTERY_FIELDS = (("battery_capacity_description", "Battery capacity"), ("battery_rated_mah", "Battery capacity (rated)"), ("battery_mah", "Battery capacity"))


def audited_batteries() -> dict[str, tuple[str, str]]:
    """Battery sizes from the specification audit, keyed by model key.

    Apple prints no mAh on its specification pages, so for iPhones the figure
    exists only here, read from Apple's own product information sheets.
    """
    models = next(v for v in json.loads(AUDITED.read_text("utf-8")).values() if isinstance(v, dict))
    result = {}
    for key, model in models.items():
        for field, label in BATTERY_FIELDS:
            value = str(((model.get("fields") or {}).get(field) or {}).get("value") or "")
            # "9000 mAh in India; global model is 8340 mAh" states another phone's size too.
            value = "; ".join(part for part in value.split(";") if "global" not in part.lower()).strip()
            if _battery([(label, value)]):
                result[key] = (label, value)
                break
    return result


def feed_rows(root: Path, key_of) -> dict[str, list[tuple[str, str]]]:
    """Sentences each phone's feed record carries, keyed like the list anchors."""
    from python.phone_repository import SAME_PHONE, phone_name

    result: dict[str, list[tuple[str, str]]] = {}
    audited, sizes = audited_batteries(), {}
    for feed in FEEDS:
        path = root / "data" / f"{feed}.json"
        if not path.is_file():
            continue
        payload = json.loads(path.read_text("utf-8"))
        for card in (payload.get("model_cards") or []) + (payload.get("current_review_cards") or []):
            name = phone_name(card)
            key = key_of(SAME_PHONE.get(name, name))
            rows = result.setdefault(key, [])
            if card.get("model_key") in audited:
                sizes.setdefault(key, audited[card["model_key"]])
            for field, label in FIELD_LABELS.items():
                item = (card.get("specifications") or {}).get(field)
                value = item.get("value") if isinstance(item, dict) else item
                if value not in (None, "", []):
                    rows.append((label, str(value)))
    for key, row in sizes.items():
        if _battery(result[key]) is None:
            result[key].append(row)
    return result


FILLS = Path(__file__).resolve().parents[1] / "data/phone_fact_fills.json"
STORES = ("amazon.in", "flipkart.com", "croma.com")
# Named outlets, used only where the maker and the stores are silent.
OUTLETS = ("deccanherald.com", "notebookcheck.net", "fonearena.com", "gsmarena.com", "91mobiles.com", "androidauthority.com", "9to5mac.com")
MAKERS = ("samsung.com", "apple.com", "mi.com", "po.co", "poco.in", "oneplus.in", "oneplus.com", "oppo.com", "vivo.com", "iqoo.com", "realme.com",
          "motorola.in", "motorola.com", "motorolanews.com", "nothing.tech", "google.com", "lavamobiles.com", "infinixmobiles.in", "infinixmobility.com",
          "tecno-mobile.com", "tecno-mobile.in", "hmd.com", "honor.com", "karbonnr-bel.com", "boltt.com", "mivi.in", "aiplusphones.com")


def hand_checked() -> dict[str, dict]:
    """Blanks filled by hand from a maker or exact store page, keyed by phone."""
    from urllib.parse import urlsplit

    result = {}
    for name, items in json.loads(FILLS.read_text("utf-8"))["phones"].items():
        for field, item in items.items():
            host = urlsplit(item["source"]).hostname or ""
            if not item["source"].startswith("https://") or not any(host == h or host.endswith("." + h) for h in STORES + MAKERS + OUTLETS):
                raise ValueError(f"{name}: {field} needs a maker, store or named outlet source")
            if not re.fullmatch(r"\d{4}-\d\d-\d\d", item["checked"]):
                raise ValueError(f"{name}: {field} needs a check date")
        result[_key(name)] = {field: item["value"] for field, item in items.items()}
    return result


def fill_sources() -> dict[str, str]:
    """The page each hand-filled phone was read from."""
    phones = json.loads(FILLS.read_text("utf-8"))["phones"]
    return {_key(name): next(iter(items.values()))["source"] for name, items in phones.items() if items}


def complete(row: dict | None, card_rows: list[tuple[str, str]], feed: list[tuple[str, str]]) -> dict:
    """The recorded facts, plus those only written as text on the site."""
    row = row or {}
    facts = {k: v for k, v in (row.get("s") or {}).items() if v not in (None, "")}
    rows = list((row.get("x") or {}).items())
    rows += [tuple(line.split(": ", 1)) for line in row.get("le") or [] if ": " in line]
    for source in (rows, card_rows, feed):
        for key, value in read(source).items():
            facts.setdefault(key, value)
    return facts

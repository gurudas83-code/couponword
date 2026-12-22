"""Data for the 'choose your phone' checker on the buying guide and homepage.

Reads the phone feeds already written to the build and turns each phone's
recorded specifications into a few plain facts the checker can test
(5G, AMOLED, refresh rate, battery, charging, OIS, IP rating, security
update years). A fact the feeds do not record stays null and is shown as
"not recorded" -- it is never guessed. Writes data/phone_chooser.json.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import quote, quote_plus, urlsplit

from python.phone_list_facts import FIELD_LABELS, _key, hand_checked, read

FEEDS = (
    "mobile_research_catalogue.json",
    "india_18_budget_phone_research.json",
    "india_recent_manufacturer_research.json",
    "india_sales_eight_research.json",
)
BRAND_DISPLAY = {"samsung": "Samsung", "iqoo": "iQOO", "poco": "POCO", "oppo": "OPPO", "realme": "realme",
                 "vivo": "vivo", "tecno": "Tecno", "xiaomi/redmi": "Redmi", "xiaomi redmi": "Redmi", "lava": "Lava",
                 "cmf": "CMF", "hmd": "HMD", "infinix": "Infinix", "karbonn": "Karbonn"}


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).replace("+", " plus ").casefold()).strip("-")


def _value(card: dict, *keys) -> str:
    specs = card.get("specifications") or {}
    out = []
    for key in keys:
        item = specs.get(key)
        value = item.get("value") if isinstance(item, dict) else item
        if value not in (None, "", [], {}):
            out.append(str(value))
    return " | ".join(out)


def _int(pattern: str, text: str) -> int | None:
    match = re.search(pattern, text, re.I)
    return int(match.group(1).replace(",", "")) if match else None


def facts(card: dict) -> dict:
    network = _value(card, "network_support", "connectivity")
    display = _value(card, "display_type", "display_type_description", "display")
    refresh = _value(card, "display_refresh_max_hz", "display_refresh_description", "display")
    battery = _value(card, "battery_mah_typical", "battery_capacity_description", "battery_and_charging")
    charging = _value(card, "wired_charging_max_w", "charging_description", "battery_and_charging")
    ois = _value(card, "ois")
    ip = _value(card, "ip_rating", "durability")
    security = _value(card, "security_support_years")
    chip = _value(card, "chipset")

    five_g = None
    if network:
        five_g = bool(re.search(r"\b5G\b", network)) and not re.search(r"5G not supported|not 5G|no 5G", network, re.I)
    amoled = None
    if display:
        first = display.split("|")[0]
        if re.search(r"amoled|oled", first, re.I):
            amoled = True
        elif re.search(r"\b(?:lcd|ips|tft)\b", first, re.I):
            amoled = False
        elif re.search(r"amoled|oled", display, re.I):
            amoled = True
        elif re.search(r"\b(?:lcd|ips|tft)\b", display, re.I):
            amoled = False
    # Sentences are read by the same careful reader the all-phones list uses, so
    # "15 W wireless" or an adapter rating is never taken as the wired speed.
    stated = read([(label, _value(card, field)) for field, label in FIELD_LABELS.items() if _value(card, field)])
    hz = _int(r"^\s*(\d{2,3})(?:\s*Hz)?\s*$", refresh.split("|")[0]) or stated.get("hz")
    if hz is not None and not 30 <= hz <= 240:
        hz = None
    mah = _int(r"(\d[\d,]{3,5})(?:\s*mAh)?", battery) if battery else None
    if mah is not None and not 1500 <= mah <= 12000:
        mah = None
    watts = _int(r"^(\d{1,3})$", charging.split("|")[0].strip()) or stated.get("w")
    ois_value = None
    if ois:
        ois_value = bool(re.match(r"\s*yes", ois, re.I)) if re.match(r"\s*(yes|no)", ois, re.I) else None
    mah = mah or stated.get("mah")
    ip_match = re.search(r"\bIP(?:X)?\d{2}\b", ip) if ip else None
    years = _int(r"^\s*(\d{1,2})\s*$", security) if security else stated.get("sec")
    return {"five_g": five_g, "amoled": amoled, "refresh_hz": hz, "battery_mah": mah, "charging_w": watts,
            "ois": ois_value, "ip": ip_match.group(0) if ip_match else None, "security_years": years,
            "chipset": _chip(chip)}


def _chip(text: str) -> str | None:
    if not text:
        return None
    name = re.split(r"[,;|(]", text)[0]
    name = re.sub(r"\s+(?:Mobile Platform|5G Chipset|Chipset|Processor|chip)\b.*$", "", name, flags=re.I).strip()
    return name[:40] or None


RETAILERS = (("amazon", "Amazon", {"www.amazon.in", "amazon.in"}),
             ("flipkart", "Flipkart", {"www.flipkart.com", "flipkart.com"}),
             ("croma", "Croma", {"www.croma.com", "croma.com"}))
AMAZON_TAG = "guru07cc-21"  # the site-wide tag already used in every feed search link


def retail_links(card: dict, name: str) -> list[dict]:
    """Amazon, Flipkart and Croma for every phone: a verified product link where the feed
    has one, otherwise the feed's model search, otherwise a model search we build."""
    direct, search = {}, {}
    for bucket, items in ((direct, card.get("verified_retailer_links")), (search, card.get("retailer_search_links"))):
        for item in items or []:
            url = str(item.get("url") or "")
            host = urlsplit(url).hostname or ""
            for key, _, hosts in RETAILERS:
                if host in hosts and key not in bucket and url.startswith("https://"):
                    if bucket is direct and not item.get("exact_identity_verified"):
                        continue
                    bucket[key] = url
    query = quote_plus(f"{name} mobile")
    built = {"amazon": f"https://www.amazon.in/s?k={query}&tag={AMAZON_TAG}",
             "flipkart": f"https://www.flipkart.com/search?q={query}",
             "croma": "https://www.croma.com/search/?text=" + quote(name.casefold())}
    out = []
    for key, label, _ in RETAILERS:
        if key in direct:
            out.append({"retailer": label, "url": direct[key], "direct": True})
        else:
            out.append({"retailer": label, "url": search.get(key) or built[key], "direct": False})
    return out


def brand_name(card: dict) -> str:
    raw = str(card.get("brand") or "").strip()
    return BRAND_DISPLAY.get(raw.casefold(), raw[:1].upper() + raw[1:] if raw.islower() else raw)


def phone_name(card: dict) -> str:
    if card.get("audit_display_name"):
        return str(card["audit_display_name"])
    from python.phone_research_pages import clean_title
    brand, model = brand_name(card), str(card.get("model") or "")
    return clean_title(model if model.casefold().startswith(brand.casefold() + " ") else f"{brand} {model}".strip())


def collect(destination: Path) -> list[dict]:
    from python.phone_repository import SAME_PHONE, phone_name as listed_name
    seen: dict[str, dict] = {}
    for name in FEEDS:
        path = destination / "data" / name
        if not path.is_file():
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        for card in (payload.get("model_cards") or []) + (payload.get("current_review_cards") or []):
            title = phone_name(card)
            title = SAME_PHONE.get(listed_name(card)) or SAME_PHONE.get(title, title)  # one phone, one entry
            key = re.sub(r"\s+", " ", title.casefold())
            fact = facts(card)
            known = sum(v is not None for v in fact.values())
            url = card.get("detail_url")
            if not url:
                guess = "/phones/" + slug(f'{card.get("brand")} {card.get("model")}') + "/"
                url = guess if (destination / guess.strip("/") / "index.html").is_file() else None
            ref = card.get("research_budget_reference") or {}
            price = ref.get("reference_price_inr")
            checked = re.search(r"\d{4}-\d{2}-\d{2}", str(ref.get("checked_at") or ""))
            entry = {"name": title, "brand": brand_name(card), "url": url, "facts": fact,
                     "retail": retail_links(card, title),
                     "price": int(price) if isinstance(price, (int, float)) and price > 0 else None,
                     "price_checked": checked.group(0) if checked else None,
                     "retailer": ref.get("retailer") or None, "_known": known}
            other = seen.get(key)
            if other is None:
                seen[key] = entry
                continue
            rank = lambda p: (bool(p["url"]), p["_known"], bool(p["price"]))
            kept, spare = (entry, other) if rank(entry) > rank(other) else (other, entry)
            seen[key] = kept
            # The row not kept may still hold a fact or a dated price.
            for fact, value in spare["facts"].items():
                if kept["facts"][fact] is None:
                    kept["facts"][fact] = value
            if not kept["price"] and spare["price"]:
                kept.update({k: spare[k] for k in ("price", "price_checked", "retailer")})
    same = {"mah": "battery_mah", "w": "charging_w", "hz": "refresh_hz", "ip": "ip", "sec": "security_years", "chip": "chipset"}
    checked = hand_checked()
    for phone in seen.values():
        found = checked.get(_key(phone["name"]), {})
        extra = {same[k]: v for k, v in found.items() if k in same}
        if "ois" in found:
            extra["ois"] = found["ois"] == "YES"
        if "panel" in found:
            extra["amoled"] = "oled" in found["panel"].lower()
        if "net" in found:
            extra["five_g"] = "5G" in found["net"]
        for fact, value in extra.items():
            if phone["facts"][fact] is None:
                phone["facts"][fact] = value
    phones = [dict((k, v) for k, v in p.items() if k != "_known") for p in seen.values()
              if sum(v is not None for v in p["facts"].values()) >= 3]
    phones.sort(key=lambda p: p["name"].casefold())
    return phones


FACT_CHECKS = Path(__file__).resolve().parents[1] / "data" / "phone_chooser_fact_checks.json"


def apply_fact_checks(phones: list[dict]) -> list[dict]:
    """Fill gaps from the hand-checked, sourced file; never overwrite a fact the feed already has."""
    if not FACT_CHECKS.is_file():
        return phones
    checks = json.loads(FACT_CHECKS.read_text(encoding="utf-8"))["phones"]
    by_name = {p["name"].casefold(): p for p in phones}
    for name, items in checks.items():
        phone = by_name.get(name.casefold())
        if not phone:
            continue
        for key, item in items.items():
            if phone["facts"].get(key) is not None:
                continue
            if "value" in item:
                phone["facts"][key] = item["value"]
                phone.setdefault("fact_sources", {})[key] = {"source": item["source"], "checked": item["checked"]}
            elif item.get("not_published"):
                phone.setdefault("unpublished", {})[key] = item["not_published"]
    return phones


def publish_chooser_data(destination: Path) -> list[dict]:
    phones = apply_fact_checks(collect(destination))
    (destination / "data" / "phone_chooser.json").write_text(
        json.dumps({"schema": "phone_chooser_v1", "count": len(phones), "phones": phones},
                   ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Phone chooser data: {len(phones)} phones with at least 3 recorded facts")
    return phones

"""Refresh the India 30-phone price watch using the existing research adapter."""

import argparse
from datetime import datetime, timedelta
from itertools import combinations
import json
import math
import os
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen
from urllib.parse import quote_plus, urlsplit
from zoneinfo import ZoneInfo
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "python")]

from paid_api_live_bridge import PINCODE, catalogue
from quickcommerce_flipkart_adapter import QuickCommerceFlipkartConnector
from scripts.refresh_api_comparison import FIELDS
from build_multi_retailer_public import build_observation_snapshot, observation_url
from quickcommerce_flipkart_adapter import _tokens
from python.category_research_pages import doc, esc
from python.phone_research_pages import slug_for
from python.homepage_store_prices import memory as home_memory, render as home_price_details
from python.front_price_photo import photo as front_photo
from python.product_artwork import GENERIC_CAPTION as GENERIC_PHONE_CAPTION, PHONE_ART as GENERIC_PHONE_ART

ROUTE = "/seo/india-30-phone-price-watch.html"
UPCOMING_ROUTE = "/phones/upcoming-india/"
PRICE_MAX_AGE = timedelta(hours=36)
SNAPSHOT_PATH = "data/india_daily_price_watch_snapshot.json"
PLATFORMS = ("Amazon", "Flipkart", "Croma")
IST = ZoneInfo("Asia/Kolkata")
DAILY_LIMIT = 60
LATEST_SALES = "Q3 India sell-through Top 5"
LATEST_SALES_RANKS = (
    "oppo|a6x 5g", "vivo|y11 5g", "vivo|y31 5g", "apple|iphone 17", "vivo|y21 5g",
)
SOURCES = {
    LATEST_SALES: "https://counterpointresearch.com/en/insights/top-5-smartphone-model-share-8-countries",
    "Q2 India sell-through Top 5": "https://counterpointresearch.com/en/insights/top-5-smartphone-model-share-8-countries",
    "Q3 model or portfolio mention": "https://omdia.tech.informa.com/pr/2026/oct/indias-smartphone-shipments-fell-26percent-to-a-decade-low-third-quarter-level-despite-festive-season",
    "Q3 Galaxy S26 series": "https://omdia.tech.informa.com/pr/2026/oct/indias-smartphone-shipments-fell-26percent-to-a-decade-low-third-quarter-level-despite-festive-season",
    "Counterpoint India sell-through tracked model": "https://dir.counterpointresearch.com/smartphones/in",
}


def worklist():
    rows = json.loads((ROOT / "data/india_daily_price_watch.json").read_text(encoding="utf-8"))
    keys = {row["model_key"] for row in rows}
    cards = catalogue()
    if len(rows) != 30 or len(keys) != 30 or any(key not in cards or cards[key].get("category") for key in keys):
        raise ValueError("Expected 30 distinct catalogue smartphones")
    for row in rows:
        if row["evidence"] not in SOURCES and not (row["evidence"] == "India product page" and row.get("source", "").startswith("https://")):
            raise ValueError("Unknown market evidence")
        url = row.get("croma_url")
        if url:
            match = re.search(r"/p/(\d{5,9})$", url)
            if not match or not observation_url("croma", {"id": match[1], "deeplink": url}):
                raise ValueError("Croma needs an exact product URL")
            row["croma_id"] = match[1]
    if {row["model_key"] for row in rows if row["evidence"] == LATEST_SALES} != set(LATEST_SALES_RANKS):
        raise ValueError("Latest India sales group must match the published five models")
    return rows, cards


def planned_calls(rows, day):
    calls = []
    for index, row in enumerate(rows):
        platforms = list(PLATFORMS[:2])
        if row.get("croma_id"):
            platforms = list(PLATFORMS)
            platforms.pop((day.toordinal() + index) % len(PLATFORMS))
        calls.extend((row, platform) for platform in platforms)
    if len(calls) != DAILY_LIMIT:
        raise ValueError("Unexpected daily API call budget")
    return calls


def read_previous():
    try:
        with urlopen("https://coupon-world.in/" + SNAPSHOT_PATH, timeout=10) as response:
            data = json.loads(response.read(2_000_000))
        if not isinstance(data, dict) or not isinstance(data.get("stores"), dict):
            return {}
        return data
    except (URLError, TimeoutError, ValueError):
        return {}


def collect(previous, rows, cards, client, now, pause=time.sleep):
    if str(getattr(client, "pincode", PINCODE)) != PINCODE:
        raise ValueError("Daily price watch uses only its fixed delivery PIN")
    day = now.astimezone(IST).date()
    stores = previous.get("stores", {})
    previous = dict(previous, stores={key: dict(value) for key, value in stores.items() if isinstance(value, dict)})
    if previous.get("attempted_on") == str(day):
        return previous
    previous.update(attempted_on=str(day), calls_attempted=0, run_status="completed")
    previous["stores"] = {row["model_key"]: previous["stores"].get(row["model_key"], {}) for row in rows}
    for row, platform in planned_calls(rows, day):
        key = row["model_key"]
        card = cards[key]
        brand, model = card["brand"], card["model"]
        query = model if model.lower().startswith(brand.lower() + " ") else brand + " " + model
        endpoint = "item" if platform == "Croma" else "search"
        params = {"item_id": row["croma_id"]} if endpoint == "item" else {"q": query}
        previous["calls_attempted"] += 1
        try:
            payload, checked = client.fetch_observation(endpoint, platform, **params)
            body = payload.get("data") or {}
            field = "items" if endpoint == "item" else "products"
            items = body.get(field)
            if payload.get("status") != "success" or body.get("platform", platform) != platform or not isinstance(items, list):
                raise ValueError("Unexpected provider response")
        except (URLError, TimeoutError, ValueError, OSError) as error:
            previous["stores"][key].setdefault(platform, {})["last_attempt"] = "provider_error"
            previous["run_status"] = "partial"
            if isinstance(error, HTTPError) and error.code in (401, 402, 403, 429):
                break
            pause(1)
            continue
        comparison_exclusions = {
            str(item.get("id") or item.get("item_id") or "") for item in items
            if isinstance(item, dict) and (
                any(item.get(key) for key in ("coupon_required", "card_required", "exchange_required", "conditional_price"))
                or _CONDITIONAL_PRICE.search(" ".join(str(item.get(key, "")) for key in ("name", "price_type", "price_basis")))
            )
        }
        if platform == "Croma":
            normalized = []
            for item in items:
                if not isinstance(item, dict):
                    continue
                pid = str(item.get("id") or item.get("item_id") or "")
                title = str(item.get("name") or "")
                reference = row["croma_title"]
                if pid != row["croma_id"] or _tokens(title).replace(" ", "") != _tokens(reference).replace(" ", ""):
                    continue
                # Croma displays RAM, storage, then color. Use the reviewed exact
                # ID and matching title to rearrange those fields for the parser.
                match = re.fullmatch(r".+\((?:(\d+GB RAM), )?(\d+(?:GB|TB)), ([^)]+)\)", reference, re.I)
                if not match:
                    continue
                ram, storage, color = match.groups()
                quantity = ram or ""
                item = dict(item, name=f"{query} ({color}, {storage}) {quantity}",
                            quantity=quantity, brand=brand)
                normalized.append(item)
            items = normalized
        snapshots = build_observation_snapshot({}, [card], [{
            "model_key": key, "endpoint": endpoint, "platform": platform, "params": params,
            "status": "success", "observed_at": checked,
            "items": [{k: v for k, v in item.items() if k in FIELDS} for item in items if isinstance(item, dict)]
        }])
        offers = []
        for config in snapshots["models"].get(key, []):
            offers.extend(dict(offer, variant=config["variant"], pincode=PINCODE,
                               conditional_price=offer["retailer_product_id"] in comparison_exclusions)
                          for offer in config["offers"])
        previous["stores"][key][platform] = {"checked_at": checked, "last_attempt": "checked", "pincode": PINCODE,
                                             "offers": offers[:12]}
        pause(1)
    return previous


HISTORY_DAYS = 180


def record_history(snapshot):
    """Keep one dated lowest in-stock price per phone variant (append-only, pruned)."""
    history = snapshot.setdefault("history", {})
    for key, stores in (snapshot.get("stores") or {}).items():
        for platform, observed in (stores or {}).items():
            if platform not in PLATFORMS or observed.get("last_attempt") != "checked":
                continue
            try:
                day = str(datetime.fromisoformat(observed["checked_at"]).astimezone(IST).date())
            except (KeyError, TypeError, ValueError):
                continue
            for offer in observed.get("offers", []):
                price, variant = offer.get("price"), offer.get("variant")
                if (type(price) not in (int, float) or price <= 0 or not variant
                        or offer.get("availability") != "in_stock" or offer.get("conditional_price")):
                    continue
                days = history.setdefault(key, {}).setdefault(variant, {})
                if day not in days or price < days[day][0]:
                    days[day] = [price, platform]
    cutoff = str(datetime.now(IST).date() - timedelta(days=HISTORY_DAYS))
    for variants in history.values():
        for variant, days in list(variants.items()):
            variants[variant] = {d: v for d, v in sorted(days.items()) if d >= cutoff}
            if not variants[variant]:
                del variants[variant]
    return snapshot


def render_history(history, variant):
    days = (history or {}).get(variant) or {}
    if len(days) < 2:
        return ""
    low_day, (low, low_store) = min(days.items(), key=lambda item: (item[1][0], item[0]))
    high = max(value[0] for value in days.values())
    first = datetime.fromisoformat(min(days)).strftime("%d %b")
    low_label = datetime.fromisoformat(low_day).strftime("%d %b %Y")
    latest = days[max(days)][0]
    drop = ""
    if high > latest:
        drop = (f' · <strong class="phone-watch-drop">latest ₹{latest:,.0f} is '
                f'{(high - latest) / high * 100:.0f}% below the highest</strong>')
    return (f'<p class="phone-watch-history"><strong>Price history</strong> · {esc(variant)}: '
            f'lowest ₹{low:,.0f} on {esc(low_store)} ({esc(low_label)}), highest ₹{high:,.0f} · '
            f'{len(days)} days checked since {esc(first)}{drop}</p>')


def amazon_search_url(name):
    return "https://www.amazon.in/s?k=" + quote_plus(name) + "&tag=guru07cc-21"


def displayable_prices(store, observed, now):
    try:
        checked = datetime.fromisoformat(observed.get("checked_at")).astimezone(IST)
    except (TypeError, ValueError):
        return None, []
    if not timedelta(0) <= now - checked <= PRICE_MAX_AGE:
        return checked, []
    prices = []
    for offer in observed.get("offers", []):
        price = offer.get("price")
        url = observation_url(store.lower(), offer)
        if type(price) in (int, float) and price > 0 and offer.get("availability") == "in_stock" and url:
            prices.append((price, url, offer["variant"]))
    return checked, sorted(prices)


def render_store(row, store, observed, now, name="", *, lowest=False, listed_price=None, reviewed_on=""):
    q = quote_plus(name)
    search_url = {
        "Amazon": amazon_search_url(name),
        "Flipkart": "https://www.flipkart.com/search?q=" + q,
        "Croma": row.get("croma_url") or "https://www.croma.com/searchB?q=" + q,
    }[store]
    checked, prices = displayable_prices(store, observed, now)
    classes = "phone-watch-store-link"
    label = store
    if not prices and not listed_price:
        classes += " phone-watch-price-cta"
        label = f"Check price on {store}"
    if not prices and listed_price:
        search_url = listed_price.get("listing", listed_price["source"])
    actions = (f'<a class="{classes}" rel="sponsored nofollow noopener" '
               f'href="{esc(search_url)}">{esc(label)} ↗</a>')
    if not prices and listed_price:
        amount = listed_price["price"]
        source = esc(listed_price["source"])
        variant = esc(listed_price["variant"])
        return (f'<li>{actions}<small class="phone-watch-croma-reference">'
                f'<a href="{source}">₹{amount:,} listed by Croma</a> · {variant}<br>'
                f'Reviewed {esc(reviewed_on)} · check stock for your PIN</small></li>')
    if not checked:
        details = "Open product listing" if store == "Croma" and row.get("croma_id") else f"Search on {store}"
    else:
        label = esc(checked.strftime("%d %b %Y, %H:%M IST"))
        if not timedelta(0) <= now - checked <= PRICE_MAX_AGE:
            details = f"Refresh pending · last checked {label}"
        else:
            items = []
            for index, (price, url, variant) in enumerate(prices[:3]):
                price_class = "phone-watch-price"
                label_prefix = ""
                if lowest and index == 0:
                    price_class += " phone-watch-lowest"
                    label_prefix = '<span class="phone-watch-lowest-label">Lowest price found</span> '
                items.append(
                    f'{label_prefix}<a class="{price_class}" href="{esc(url)}">₹{price:,.0f}</a> '
                    f'<span>{esc(variant)}</span>'
                )
            details = ("<br>".join(items) if items else "No in-stock match in this check · use the retailer link") + f"<br>{label}"
    return f'<li>{actions}<small>{details}</small></li>'


def watch_visual(media, output, name, loading="lazy"):
    """Return a licensed photograph when available, otherwise neutral site artwork."""
    photo = media.get("photo") or media.get("reviewed_model_photo")
    if photo and (output / photo["url"].lstrip("/")).is_file():
        path = photo["url"]
        alt = name + " model photograph"
        caption = (f'<a href="{esc(photo["source"])}">{esc(photo["author"])}</a> · '
                   f'<a href="{esc(photo["license_url"])}">{esc(photo["license"])}</a> · resized')
    else:
        path = GENERIC_PHONE_ART
        # Artwork is decorative: the visible caption communicates its status.
        alt = ""
        caption = GENERIC_PHONE_CAPTION
    image = (f'<img src="{esc(path)}" alt="{esc(alt)}" width="240" height="240" '
             f'loading="{loading}" decoding="async">')
    return image, caption


def render_image(media, output, name, dialog_id, *, first=False):
    image, caption = watch_visual(media, output, name, loading="eager" if first else "lazy")
    return (
        f'<figure class="phone-watch-image"><button type="button" class="phone-watch-image-button" '
        f'data-phone-dialog="{dialog_id}" aria-haspopup="dialog" aria-label="View {esc(name)} specifications">'
        f'{image}</button><figcaption>{caption}</figcaption></figure>'
    )


def render_research(research, review_date, has_api_price):
    if not research:
        return ""
    specs = " · ".join(esc(_tidy_mp(str(value))) for value in research["specs"])
    details = (f'<p class="phone-watch-specs">{specs} · '
               f'<a href="{esc(research["spec_source"])}">Official specs</a></p>')
    if has_api_price:
        return details
    listing = esc(research["listing"])
    reference = research.get("reference")
    if reference:
        review_date = reference.get("reviewed_on", review_date)
        amount = reference["amount"]
        variant = esc(reference["variant"])
        store = esc(reference["store"])
        details += (f'<p class="phone-watch-reference">Store price reference · '
                    f'<a href="{listing}" rel="nofollow noopener">{store} ₹{amount:,}</a> · {variant}<br>'
                    f'Source reviewed {esc(review_date)}. Check current price and stock with the store.</p>')
    else:
        details += f'<p><a href="{listing}" rel="nofollow noopener">View product listing</a></p>'
    return details


SPEC_FIELDS = (
    ("india_variant_description", "India RAM / storage options", ""),
    ("chipset", "Processor", ""),
    ("gpu", "GPU", ""),
    ("display_type_description", "Display", ""),
    ("display_type", "Display", ""),
    ("display_size_description", "Display size", ""),
    ("display_inches", "Display size", " inches"),
    ("display_resolution_description", "Display resolution", ""),
    ("display_refresh_description", "Refresh rate", ""),
    ("display_refresh_max_hz", "Refresh rate", " Hz"),
    ("battery_mah_typical", "Battery", " mAh"),
    ("battery_capacity_description", "Battery", ""),
    ("charging_description", "Charging", ""),
    ("wired_charging_max_w", "Charging", " W"),
    ("rear_camera_system", "Rear camera", ""),
    ("rear_main_mp", "Main camera", " MP"),
    ("rear_ultrawide_mp", "Ultrawide camera", " MP"),
    ("front_camera_system", "Front camera", ""),
    ("front_mp", "Front camera", " MP"),
    ("launch_android", "Android version at launch", ""),
    ("os_upgrade_generations", "OS upgrades", " generations"),
    ("security_support_years", "Security support", " years"),
    ("security_update_policy", "Security update policy", ""),
    ("network_support", "Network", ""),
)


def _tidy_mp(text):
    """Write "50.0 MP" as "50 MP" and "6,000 mAh" as "6000 mAh" like the phone
    pages; the number is unchanged."""
    text = re.sub(r"\b(\d{1,2}),(\d{3})(?=\s?mAh\b)", r"\1\2", text)
    return re.sub(r"\b(\d+)\.0(?=\s?MP\b)", r"\1", text)


# Audited extra fields that repeat a label already shown from the catalogue.
_EXTRA_SAME_AS = {
    "display_resolution": "Display resolution", "comparison_refresh_note": "Refresh rate",
    "wired_charge_reference": "Charging", "rear_ultrawide_note": "Ultrawide camera",
}


def spec_fields(card, reviewed, graphics_card=None):
    """Every sourced specification we hold for the phone: label -> (value, source)."""
    fields = {label: (_tidy_mp(str(value)), reviewed["source"]) for label, value in reviewed.get("fields", {}).items()}
    from python.phone_graphics_evidence import graphics_for, short_gpu
    gpu = graphics_for(graphics_card or card)
    if gpu and "GPU" not in fields:
        fields["GPU"] = (short_gpu(gpu), gpu["source_url"])
    catalogue_specs = card["specifications"]
    for key, label, unit in SPEC_FIELDS:
        entry = catalogue_specs.get(key, {})
        if not entry.get("source_url") or not entry.get("value") or label in fields:
            continue
        if label in ("Battery", "Charging") and "Battery and charging" in fields:
            continue
        if label == "Battery" and str(entry["value"]).isdigit():
            unit = " mAh"
        fields[label] = (_tidy_mp(str(entry["value"])) + unit, entry["source_url"])
    from python.phone_spec_completeness_reviews import enrich
    extra = enrich({"model_key": card.get("model_key"), "specifications": card.get("specifications") or {}})
    for key, fact in (extra.get("audit_extra_specifications") or {}).items():
        label = fact.get("label")
        if not label or not fact.get("value") or not fact.get("source_url"):
            continue
        if label in fields or _EXTRA_SAME_AS.get(key) in fields or (
                key == "wired_charge_reference" and "Battery and charging" in fields):
            continue
        fields[label] = (_tidy_mp(str(fact["value"])), fact["source_url"])
    return fields


def render_spec_list(fields):
    return "".join(
        f'<div><dt>{esc(label)}</dt><dd>{esc(value)} '
        f'<a href="{esc(source)}" aria-label="{esc(label)} source">{esc(urlsplit(source).netloc.removeprefix("www."))}</a></dd></div>'
        for label, (value, source) in fields.items()
    )


def render_spec_dialog(dialog_id, name, card, reviewed, graphics_card=None):
    specs = render_spec_list(spec_fields(card, reviewed, graphics_card))
    return (
        f'<dialog id="{dialog_id}" class="phone-watch-dialog" aria-labelledby="{dialog_id}-title">'
        '<form method="dialog"><button type="submit" autofocus>Close</button></form>'
        f'<div class="modal-title" id="{dialog_id}-title">{esc(name)}</div>'
        '<h3>Phone specifications</h3><dl>' + specs + '</dl>'
        '<h3>Prices by retailer and variant</h3>'
        '<div class="phone-watch-dialog-prices"></div></dialog>'
    )


def card_spec_summary(card):
    """Return a compact source-backed summary without inventing missing fields."""
    specs = card.get("specifications") or {}
    def value(*keys):
        for key in keys:
            entry = specs.get(key) or {}
            raw = entry.get("value") if isinstance(entry, dict) else entry
            if raw not in (None, "", [], {}):
                text = str(raw)
                units = {"display_inches": "in", "display_refresh_max_hz": "Hz",
                         "battery_mah_typical": "mAh", "wired_charging_max_w": "W",
                         "rear_main_mp": "MP", "battery_capacity_description": "mAh",
                         "display_refresh_description": "Hz", "charging_description": "W",
                         "display_size_description": "in"}
                if key in units and re.fullmatch(r"\d+(?:\.\d+)?", text):
                    return text + " " + units[key]
                return _tidy_mp(text)
        return ""
    groups = [
        value("chipset"),
        " · ".join(x for x in (value("display_type_description", "display_type"), value("display_size_description", "display_inches"), value("display_refresh_description", "display_refresh_max_hz")) if x),
        " / ".join(x for x in (value("battery_capacity_description", "battery_mah_typical"), value("charging_description", "wired_charging_max_w")) if x),
        value("rear_camera_system", "rear_main_mp"),
    ]
    return " · ".join(x for x in groups if x)


def phone_name(card):
    """Brand + model without repeating the brand ("Redmi Redmi 15A 5G" -> "Redmi 15A 5G")."""
    brand, model = str(card["brand"]).strip(), str(card["model"]).strip()
    parts = [p.strip().casefold() for p in brand.split("/") if p.strip()]
    if any(model.casefold().startswith(p + " ") for p in parts):
        return model
    return f"{brand} {model}".strip()


def render_watch_schema(rows, cards):
    elements = []
    for index, row in enumerate(rows, 1):
        card = cards[row["model_key"]]
        name = phone_name(card)
        anchor = re.sub(r"[^a-z0-9]+", "-", row["model_key"]).strip("-")
        elements.append({"@type": "ListItem", "position": index, "name": name,
                         "url": "https://coupon-world.in" + ROUTE + "#watch-" + anchor})
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": "India Top 30 Phones · Price Watch",
         "url": "https://coupon-world.in" + ROUTE,
         "inLanguage": "en-IN"},
        {"@type": "ItemList", "name": "India Top 30 phone price watch", "numberOfItems": len(elements),
         "itemListElement": elements}
    ]}


def render_home_watch(output, rows, cards, media, stores, now):
    """Use the same reviewed snapshot as the price-watch page; never collect here."""
    chosen, stocked = [], {}
    for row in rows:
        key = row["model_key"]
        offers = []
        for retailer in ("Flipkart",):
            checked, prices = displayable_prices(retailer, stores.get(key, {}).get(retailer, {}), now)
            if prices:
                amount, url, variant = prices[0]
                offers.append((amount, retailer, url, variant, checked))
        if offers:
            amount, retailer, url, variant, checked = min(offers, key=lambda offer: (offer[0], offer[1]))
            chosen.append((amount, key, retailer, url, variant, checked))
            stocked[key] = [offer[1] for offer in offers]
    chosen.sort(key=lambda item: (len(stocked[item[1]]) < 2, item[0], item[1]))
    # Do not promote Amazon-derived comparison amounts on a new surface;
    # the affiliate programme requires an authorized pricing source.
    # Croma's published terms require written permission for publication
    # from their site. Keep its exact outbound links, not headline amounts.
    gaps = []
    gap_keys = {pair[1] for pair in gaps}
    remaining = [item for item in chosen if item[1] not in gap_keys]
    slots = 6 - len(gaps)
    # Price-watch highlights are not a performance or demand ranking. Reserve
    # space for both budget and mid-range shoppers before filling empty slots.
    budget = [item for item in remaining if item[0] < 20_000][:(slots + 1) // 2]
    midrange = [item for item in remaining if 20_000 <= item[0] < 35_000][:slots // 2]
    selected_keys = {item[1] for item in budget + midrange}
    other = [item for item in remaining if item[1] not in selected_keys][:slots - len(selected_keys)]
    highlights = sorted(budget + midrange + other, key=lambda item: (item[0], item[1]))

    def tile(key, amount, retailer, url, variant, checked, *, gap=None):
        name = phone_name(cards[key])
        image, caption = watch_visual(media.get(key, {}), output, name)
        # No licensed photo: show the facts, not a box of stand-in artwork.
        figure = "" if caption == GENERIC_PHONE_CAPTION else f'<figure>{image}<figcaption>{caption}</figcaption></figure>'
        target = ROUTE + "#watch-" + re.sub(r"[^a-z0-9]+", "-", key).strip("-")
        price_label = "Dated store check"
        timing = f'{esc(retailer)} · <time datetime="{esc(checked.isoformat())}">{checked.strftime("%d %b %Y, %H:%M IST")}</time>'
        more = ""
        intent = "price_watch_lowest"
        if gap:
            difference, high = gap
            price_label = f'₹{difference:,} observed price gap'
            more = (f'<p class="cw-watch-time" data-watch-gap="{esc(high[2].isoformat())}">Compared with ₹{high[0]:,} at {esc(high[1])} · '
                    f'<time datetime="{esc(high[2].isoformat())}">{high[2].strftime("%d %b %Y, %H:%M IST")}</time></p>')
            intent = "price_watch_matched_gap"
        other = []
        for store in ("Flipkart", "Croma"):
            found_at, found = displayable_prices(store, (stores.get(key) or {}).get(store, {}), now)
            other += [(store, config, int(amt), link, found_at.date().isoformat(), f"PIN {PINCODE}")
                      for amt, link, config in found]
        _, amazon = displayable_prices("Amazon", (stores.get(key) or {}).get("Amazon", {}), now)
        scoped = home_memory(variant)
        amazon_link = next((link for _, link, config in amazon if config.strip().casefold() == variant.strip().casefold()), "")
        if not amazon_link:
            amazon_link = amazon_search_url(name + " " + variant)
        clean_slug = slug_for(cards[key])
        evidence = home_price_details(key, variant=scoped or (), slug=clean_slug, route=f"/phones/{clean_slug}/",
                                      amazon=amazon_link, primary=(retailer, amount), others=other, today=now.date())
        return (
            f'<article class="cw-watch-tile" data-watch-price-checked="{esc(checked.isoformat())}">'
            f'{figure}<div class="cw-watch-tile-copy"><span class="cw-watch-freshness" data-watch-status>{price_label}</span>'
            f'<h4><a href="{esc(target)}">{esc(name)}</a></h4>'
            f'<p class="cw-watch-amount" data-watch-amount><strong class="cw-front-amount">₹{amount:,.0f}</strong></p><p>{esc(variant)}</p>'
            f'<p class="cw-watch-time">{timing} · PIN {PINCODE}</p>{more}{evidence}'
            f'<a class="btn btn-primary" href="{esc(url)}" target="_blank" rel="sponsored noopener noreferrer" '
            f'data-analytics-intent="{intent}">Check price at {esc(retailer)} ↗</a>'
            f'<a class="cw-watch-specs" href="{esc(target)}">Specifications &amp; other stores →</a></div></article>'
        )

    def block(title, intro, tiles):
        if not tiles:
            return ""
        return (f'<div class="cw-home-watch-set"><h3>{title}</h3><p>{intro}</p>'
                '<div class="cw-home-watch-grid">' + "".join(tiles) + '</div></div>')

    body = block("Same phone, different store prices",
                 "Matched RAM, storage and colour. Both stores showed stock when checked, no more than 24 hours apart.",
                 [tile(key, low[0], low[1], low[3], variant, low[2], gap=(difference, high))
                  for difference, key, _, variant, low, high in gaps])
    body += block("More phones across budgets" if gaps else "Recent prices across budgets",
                  "Store selling prices, not MRP, with no bank or exchange offer included. Other stores may be cheaper. In price order, not a quality ranking.",
                  [tile(key, amount, retailer, url, variant, checked)
                   for amount, key, retailer, url, variant, checked in highlights])
    # Keep directly reviewed extra retailers findable when the rotating daily
    # feed is empty, stale, or selects a different set of exact configurations.
    shown = gap_keys | {key for _, key, *_ in highlights}
    supplemental = []
    for key, config in (("samsung|galaxy a37 5g", (8,128)),
                        ("redmi|redmi a7", (3,64)),
                        ("oppo|a6x 5g", (4,64))):
        if key in shown or key not in cards:
            continue
        card, name = cards[key], phone_name(cards[key])
        link = ROUTE + "#watch-" + re.sub(r"[^a-z0-9]+", "-", key).strip("-")
        evidence = home_price_details(key, variant=config, slug=slug_for(card),
                                      amazon=amazon_search_url(name), today=now.date())
        if evidence:
            supplemental.append(f'<article class="cw-watch-tile"><div class="cw-watch-tile-copy">'
                                f'<h4><a href="{esc(link)}">{esc(name)}</a></h4><p>{config[0]} GB / {config[1]} GB</p>'
                                + evidence + front_photo(key, name, root=output) + '</div></article>')
    body += block("More retailer checks", "Dated public listings. Confirm delivery PIN before comparing totals.", supplemental)
    if not body:
        body = ('<p>No saved in-stock price check is within 36 hours for this build. '
                'Open the price watch for dated store references and retailer links.</p>')
    section = (
        '<section class="container cw-home-watch" aria-labelledby="cwHomeWatchTitle">'
        '<div class="section-heading"><div><span class="section-kicker">PRICE WATCH · 30 INDIA PHONES</span>'
        '<h2 id="cwHomeWatchTitle">Compare recent prices before you buy</h2>'
        '<p>Delhi PIN 110001. Prices and stock are dated observations, not checkout quotes. '
        'Confirm your variant, delivery PIN and total at the store.</p></div>'
        f'<a href="{ROUTE}" class="btn btn-ghost">See all 30 phones →</a></div>' + body + '</section>'
    )
    home = output / "index.html"
    html = home.read_text(encoding="utf-8")
    marker = "<!-- HOMEPAGE_PRICE_WATCH -->"
    if html.count(marker) != 1:
        raise ValueError("Homepage price-watch placeholder missing or repeated")
    home.write_text(html.replace(marker, section), encoding="utf-8")


PRICE_PENDING = "Announced at launch"
UPCOMING_FACTS = (  # label on the box, matching data labels
    ("Processor", {"Processor"}),
    ("Display", {"Display"}),
    ("Camera", {"Rear cameras", "Main camera"}),
    ("Battery", {"Battery"}),
)
# Launch date is already the headline of the box and the pamphlet.
_DATE_LABELS = {"Launch date", "Launch month", "India launch"}


def _launch_day(model):
    return datetime.fromisoformat(model["launch_date"]).date() if model.get("launch_date") else None


def _anchor(key):
    return re.sub(r"[^a-z0-9]+", "-", key).strip("-")


def _day_label(value):
    """Format a calendar day portably on Windows and POSIX hosts."""
    return f"{value.day} {value.strftime('%b %Y')}"


def _source_rows(model):
    rows = []
    for label, url in model["sources"]:
        official = "(official)" in label
        text = re.sub(r"\s*\((official|report)\)$", "", label)
        tag = '<span class="uc-tag is-official">Official</span>' if official else '<span class="uc-tag">Report</span>'
        rows.append(f'<li>{tag}<a href="{esc(url)}" rel="noopener" target="_blank">{esc(text)}</a></li>')
    return "".join(rows)


def _fact(model, labels):
    """Return (value, from_abroad): the India-confirmed value first, else the launched foreign model's."""
    for label, value in model["confirmed"]:
        if label in labels:
            return value, False
    for label, value in (model.get("global_specs") or {}).get("rows", []):
        if label in labels:
            return value, True
    return None, False


def _fact_html(model, labels):
    value, abroad = _fact(model, labels)
    if value is None:
        return '<span class="uc-muted">Not confirmed</span>'
    return esc(value) + ('<sup title="From the launched global or China model">†</sup>' if abroad else "")


def _date_block(model):
    day = _launch_day(model)
    if day:
        return (f'<time class="uc-date" datetime="{day.isoformat()}"><b>{day.day}</b>'
                f'<span>{day.strftime("%b")}</span><small>{day.year}</small></time>')
    month = re.fullmatch(r"([A-Z][a-z]{2})[a-z]* (\d{4})", model.get("launch_window", ""))
    if month:
        return f'<span class="uc-date is-month"><b>{month[1]}</b><small>{month[2]}</small></span>'
    return '<span class="uc-date is-open"><b>TBA</b><small>Date</small></span>'


def _spec_boxes(rows):
    return "".join(f'<div><dt>{esc(label)}</dt><dd>{esc(value)}</dd></div>' for label, value in rows)


def render_upcoming_card(model, launched):
    """One compact box per phone. Its name opens the full pamphlet."""
    anchor = _anchor(model["model_key"])
    day = _launch_day(model)
    status = f"Launched · {_day_label(day)}" if launched else f'Upcoming · {model.get("launch_window") or model["launch_label"]}'
    known = [(label, _fact_html(model, labels)) for label, labels in UPCOMING_FACTS if _fact(model, labels)[0]]
    # A phone with little announced shows what its maker did confirm, not a wall of empty boxes.
    main = set().union(*(labels for _, labels in UPCOMING_FACTS))
    known += [(esc(label), esc(value)) for label, value in model["confirmed"] if label not in main | _DATE_LABELS]
    facts = "".join(f"<div><dt>{label}</dt><dd>{value}</dd></div>" for label, value in known[:4])
    missing = [label.lower() for label, labels in UPCOMING_FACTS if _fact(model, labels)[0] is None]
    missing_html = f'<p class="uc-missing">Not confirmed yet: {", ".join(missing)}</p>' if missing else ""
    segment = f'<span class="uc-chip">{esc(model["segment"])}</span>' if model.get("segment") else ""
    return (
        f'<article class="uc-card" id="upcoming-{anchor}">'
        f'<div class="uc-card-head">{_date_block(model)}<div class="uc-title">'
        f'<p class="uc-brand">{esc(model.get("brand", ""))}</p>'
        f'<h3><a href="#details-{anchor}" data-uc-open="details-{anchor}">{esc(model["name"])}</a></h3>'
        f'<span class="uc-badge{" is-launched" if launched else ""}">{esc(status)}</span>{segment}</div></div>'
        f'<dl class="uc-facts" aria-label="{esc(model["name"])} key details">{facts}</dl>{missing_html}'
        f'<span class="uc-open" aria-hidden="true">See full details</span></article>'
    )


def render_upcoming_pamphlet(model, launched):
    """Everything known about one phone, as a dialog that also works as a plain #link without JavaScript."""
    name = model["name"]
    anchor = _anchor(model["model_key"])
    day = _launch_day(model)
    if launched:
        when, label = _day_label(day), "Launched in India"
    elif day:
        when, label = _day_label(day), "India launch"
    else:
        when, label = model.get("launch_window") or model["launch_label"], "India launch"
    count = (f'<span class="uc-count" data-uc-launch="{day.isoformat()}" hidden></span>' if day and not launched else "")
    segment = f'<span class="uc-chip">{esc(model["segment"])}</span>' if model.get("segment") else ""
    confirmed = [row for row in model["confirmed"] if row[0] not in _DATE_LABELS]
    global_specs = model.get("global_specs")
    global_html = ""
    if global_specs:
        src_label, src_url = global_specs["source"]
        global_html = (
            '<section class="uc-block is-abroad"><h3>Specs of the model sold abroad</h3>'
            f'<p class="uc-fine">{esc(global_specs["label"])}. The India model may differ, so these are not India-confirmed.</p>'
            f'<dl class="uc-specs">{_spec_boxes(global_specs["rows"])}</dl>'
            f'<p class="uc-fine">Source: <a href="{esc(src_url)}" rel="noopener" target="_blank">{esc(src_label)}</a></p></section>'
        )
    unknown = "".join(f"<li>{esc(item)}</li>" for item in model.get("unknown", []))
    unknown_html = (f'<section class="uc-block"><h3>Not confirmed for India yet</h3><ul class="uc-unknown">{unknown}</ul></section>'
                    if unknown else "")
    page = model.get("page")
    if page:
        price = f'<a href="{esc(page)}">See the dated India price</a>'
        full = f'<a class="uc-btn" href="{esc(page)}">Open the full {esc(name)} page</a>'
    else:
        price, full = ("See dated launch sources below" if launched else PRICE_PENDING), ""
    return (
        f'<dialog class="uc-pamphlet" id="details-{anchor}" aria-labelledby="details-{anchor}-title">'
        f'<a class="uc-close" href="#upcoming-{anchor}" data-uc-close aria-label="Close {esc(name)} details">✕</a>'
        '<div class="uc-cover"><div class="uc-cover-text">'
        f'<p class="uc-brand">{esc(model.get("brand", ""))}</p><h2 id="details-{anchor}-title">{esc(name)}</h2>'
        f'<p class="uc-when"><span>{label}</span><strong>{esc(when)}</strong>{count}</p>{segment}</div>'
        f'<figure class="uc-figure"><img src="{GENERIC_PHONE_ART}" alt="" width="220" height="220" loading="lazy" decoding="async">'
        f'<figcaption>{GENERIC_PHONE_CAPTION}</figcaption></figure></div>'
        f'<div class="uc-body"><p class="uc-summary">{esc(model.get("summary", ""))}</p>'
        '<section class="uc-block is-confirmed"><h3>Confirmed for India</h3>'
        f'<dl class="uc-specs">{_spec_boxes(confirmed)}<div class="is-price"><dt>India price</dt><dd>{price}</dd></div></dl></section>'
        f'{global_html}{unknown_html}<p class="uc-pending">{esc(model["pending"])}</p>'
        f'<section class="uc-block"><h3>Sources</h3><ul class="uc-sources">{_source_rows(model)}</ul></section>'
        f'<div class="uc-actions">{full}<button type="button" class="uc-btn is-plain" data-uc-print>Print or save as PDF</button>'
        f'<button type="button" class="uc-btn is-plain" data-uc-share="{esc(name)}">Share</button></div></div></dialog>'
    )


def _upcoming_groups(upcoming, today):
    """Split into (waiting, launched). Exact dates first, then a known month, then no date; ties keep the reviewed order."""
    models = upcoming["models"]
    launched = [m for m in models if _launch_day(m) and _launch_day(m) <= today]
    waiting = sorted((m for m in models if m not in launched),
                     key=lambda m: (_launch_day(m) is None, _launch_day(m) or today,
                                    m.get("launch_window") == "Date not announced", models.index(m)))
    return waiting, launched


def upcoming_title(upcoming, today):
    """Name the month of the next dated launch, so the title never promises a month with nothing in it."""
    dated = [m for m in _upcoming_groups(upcoming, today)[0] if _launch_day(m)]
    month = f' ({_launch_day(dated[0]).strftime("%B %Y")})' if dated else ""
    return f"Upcoming Phones in India{month}: Launch Dates and Specs"


NEWS_DAYS = 45


def upcoming_news(upcoming, today):
    """Unconfirmed items still worth showing: recent, and not about a phone now confirmed for India."""
    confirmed = {m["name"].casefold() for m in upcoming["models"]}
    items = [n for n in upcoming.get("news", []) if n["phone"].casefold() not in confirmed
             and 0 <= (today - datetime.fromisoformat(n["published"]).date()).days <= NEWS_DAYS]
    return sorted(items, key=lambda n: n["published"], reverse=True)


def render_upcoming_news(items):
    if not items:
        return ""
    cards = "".join(
        f'<li><p class="uc-news-top"><span class="uc-badge">{esc(n["kind"])} · not confirmed</span>'
        f'<time datetime="{esc(n["published"])}">{esc(_day_label(datetime.fromisoformat(n["published"])))}</time></p>'
        f'<h3>{esc(n["phone"])}</h3><p>{esc(n["text"])}</p>'
        f'<p class="uc-fine">Reported by <a href="{esc(n["source"][1])}" rel="nofollow noopener" target="_blank">{esc(n["source"][0])}</a></p></li>'
        for n in items)
    return ('<section class="uc-section uc-news" id="news" aria-labelledby="news-title"><h2 id="news-title">Launch news and leaks</h2>'
            '<p>These phones have no maker-confirmed India launch yet, so dates and details can change. '
            'Once the maker confirms, the phone moves to the list above.</p>'
            f'<ul>{cards}</ul></section>')


def render_upcoming_page(upcoming, reviewed, now, output=None):
    """Upcoming models first; once the launch date passes a model moves to a 'Launched in <month>' section."""
    today = now.date()
    waiting, launched = _upcoming_groups(upcoming, today)
    news = render_upcoming_news(upcoming_news(upcoming, today))
    reviewed_on = _day_label(datetime.fromisoformat(upcoming["reviewed_on"]))
    dated = [m for m in waiting if _launch_day(m)]
    next_up = (f'<strong>{esc(dated[0]["name"])}</strong><span>{esc(_day_label(_launch_day(dated[0])))}</span>'
               if dated else '<strong>No date announced</strong><span>Watching for dates</span>')
    page = (
        '<header class="uc-hero"><p class="uc-kicker">India · launch tracker</p>'
        f'<h1>{esc(upcoming_title(upcoming, today))}</h1>'
        '<p>Every phone in the launch list has an India launch confirmed by its maker. Tap a phone’s name to open its full details: '
        'what is confirmed for India, the specs of the model sold abroad, what is still unknown, and every source.'
        + (' <a href="#news">Launch news and leaks</a> are kept separate.' if news else '') + '</p>'
        '<dl class="uc-stats">'
        f'<div><dt>Upcoming</dt><dd><strong>{len(waiting)}</strong><span>India-confirmed phones</span></dd></div>'
        f'<div><dt>Next launch</dt><dd>{next_up}</dd></div>'
        f'<div><dt>Last reviewed</dt><dd><strong>{esc(reviewed_on)}</strong><span>Sources re-checked</span></dd></div></dl></header>'
    )
    if waiting:
        slots = {}
        for model in waiting:
            slots.setdefault(model.get("launch_window") or model["launch_label"], []).append(model)
        steps = "".join(
            f'<li>{_date_block(items[0])}<div><p class="uc-when-label">{esc(slot)}</p><p>'
            + "".join(f'<a href="#details-{_anchor(m["model_key"])}" data-uc-open="details-{_anchor(m["model_key"])}">{esc(m["name"])}</a>'
                      for m in items) + '</p></div></li>'
            for slot, items in slots.items()
        )
        page += f'<nav class="uc-timeline" aria-label="Launch calendar"><h2>Launch calendar</h2><ol>{steps}</ol></nav>'
        page += ('<section class="uc-section" id="upcoming" aria-labelledby="upcoming-title">'
                 f'<h2 id="upcoming-title">Upcoming in India <small>({len(waiting)})</small></h2>'
                 '<div class="uc-grid">' + "".join(render_upcoming_card(m, False) for m in waiting) + '</div>'
                 '<p class="uc-fine">† From the maker’s page for the model already launched abroad; the India model may differ. '
                 'Unmarked values are confirmed for India.</p></section>')
        rows = "".join(
            f'<tr><th scope="row"><a href="#details-{_anchor(m["model_key"])}" data-uc-open="details-{_anchor(m["model_key"])}">{esc(m["name"])}</a></th>'
            f'<td>{esc(m.get("launch_window") or m["launch_label"])}</td>'
            + "".join(f'<td>{_fact_html(m, labels)}</td>' for _, labels in UPCOMING_FACTS)
            + f'<td>{_fact_html(m, {"Charging"})}</td><td>{_fact_html(m, {"Where to buy"})}</td></tr>'
            for m in waiting
        )
        page += ('<section class="uc-section uc-glance" aria-labelledby="glance-title"><h2 id="glance-title">Compare upcoming phones</h2>'
                 '<div class="table-wrap" tabindex="0" role="region" aria-labelledby="glance-title"><table><thead><tr>'
                 + "".join(f'<th scope="col">{label}</th>' for label in
                           ("Phone", "India launch", *(name for name, _ in UPCOMING_FACTS), "Charging", "Where to buy"))
                 + '</tr></thead><tbody>' + rows + '</tbody></table></div></section>')
    else:
        page += '<p>No confirmed upcoming models are listed right now.</p>'
    page += news
    by_month = {}
    for model in sorted(launched, key=_launch_day, reverse=True):
        by_month.setdefault(_launch_day(model).strftime("%B %Y"), []).append(model)
    for month, items in by_month.items():
        section_id = "launched-" + re.sub(r"[^a-z0-9]+", "-", month.lower())
        page += (f'<section class="uc-section" id="{section_id}" aria-labelledby="{section_id}-title">'
                 f'<h2 id="{section_id}-title">Launched in India · {esc(month)} <small>({len(items)})</small></h2>'
                 '<div class="uc-grid">' + "".join(render_upcoming_card(m, True) for m in items) + '</div></section>')

    def reviewed_name(row):
        slug = _anchor(row["name"].lower())
        if output is not None and (Path(output) / "phones" / slug / "index.html").is_file():
            return f'<a href="/phones/{slug}/">{esc(row["name"])}</a>'
        return esc(row["name"])

    entries = "".join(
        f'<li><strong>{reviewed_name(row)}</strong><span>{esc(row["note"])}</span>'
        f'<a class="uc-fine" href="{esc(row["source"])}" rel="noopener">Official source</a></li>'
        for row in reviewed
    )
    page += (
        '<section class="uc-section uc-checked"><h2>Already launched in 2026</h2>'
        '<p>Searching for one of these? They are no longer upcoming in India.</p>'
        f'<ul>{entries}</ul><p class="uc-links"><a class="uc-more" href="/phones/new-india-mobiles/">New phones in India</a>'
        f'<a class="uc-more" href="{ROUTE}">India Top 30 phone prices</a></p></section>'
    )
    page += "".join(render_upcoming_pamphlet(m, m in launched) for m in waiting + launched)
    return page, bool(upcoming["models"])


def render_upcoming_schema(upcoming, today):
    waiting, _ = _upcoming_groups(upcoming, today)
    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "Upcoming phones in India",
        "itemListElement": [
            {"@type": "ListItem", "position": index, "name": model["name"],
             "url": "https://coupon-world.in" + UPCOMING_ROUTE + "#details-" + _anchor(model["model_key"])}
            for index, model in enumerate(waiting, 1)
        ],
    }


def _gap_timestamp(raw):
    try:
        value = datetime.fromisoformat(raw)
        return value.astimezone(IST) if value.utcoffset() is not None else None
    except (TypeError, ValueError, OverflowError):
        return None


_GAP_VARIANT = re.compile(r"([1-9][0-9]?)GB RAM / ([1-9][0-9]{0,3})GB · ([^·]+)", re.I)
_CONDITIONAL_PRICE = re.compile(
    r"\b(?:coupon|cashback|exchange\s+(?:offer|price|bonus)|bank\s+(?:offer|discount|price)|"
    r"(?:with|after|on)\s+(?:(?:eligible|selected)\s+)?(?:bank|card|exchange)|conditional|effective price)\b", re.I,
)
_UNKNOWN_COLOUR = re.compile(r"^(?:n/?a|unknown|unspecified|not (?:stated|specified|applicable)|assorted|random)$", re.I)


def _gap_observations(store, record, now):
    checked = _gap_timestamp(record.get("checked_at"))
    # Legacy snapshots were generated by the same fixed-Delhi collector before
    # it stored the PIN explicitly. Never override an explicitly different PIN.
    pin = str(record.get("pincode", PINCODE))
    if (record.get("last_attempt") != "checked" or pin != PINCODE or checked is None
            or not timedelta(0) <= now - checked <= PRICE_MAX_AGE):
        return
    for offer in record.get("offers", []):
        if not isinstance(offer, dict):
            continue
        price, stamp = offer.get("price"), _gap_timestamp(offer.get("observed_at"))
        variant = _GAP_VARIANT.fullmatch(str(offer.get("variant", "")))
        if (not variant or offer.get("retailer") != store.lower() or offer.get("currency") != "INR"
                or offer.get("availability") != "in_stock" or str(offer.get("pincode", pin)) != pin
                or offer.get("comparison_eligible") is False or offer.get("conditional_price")
                or _CONDITIONAL_PRICE.search(" ".join(str(offer.get(key, "")) for key in ("title", "price_type", "price_basis")))
                or stamp != checked or type(price) not in (float, int)
                or not math.isfinite(price) or price <= 0 or price != int(price)):
            continue
        ram, storage, color = variant.groups()
        color = " ".join(color.split())
        if not color or _UNKNOWN_COLOUR.fullmatch(color):
            continue
        try:
            url = observation_url(store.lower(), offer)
        except ValueError:
            continue
        if not url:
            continue
        yield (int(ram), int(storage), color.casefold()), (int(price), store, stamp, url, color)


def price_gap_rows(rows, cards, stores, now, *, platforms=PLATFORMS):
    """Return up to five different phones, comparing only matching recent listings."""
    qualified = []
    for row in rows:
        key = row["model_key"]
        seen = {}
        for store in platforms:
            record = stores.get(key, {}).get(store, {})
            for identity, offer in _gap_observations(store, record, now):
                by_store = seen.setdefault(identity, {})
                if store not in by_store or offer[:4] < by_store[store][:4]:
                    by_store[store] = offer
        best = None
        for (ram, storage, _), offers in seen.items():
            for first, second in combinations(sorted(offers.values()), 2):
                diff = second[0] - first[0]
                if diff < 100 or abs(second[2] - first[2]) > timedelta(hours=24):
                    continue
                candidate = (diff, key, f"{ram}GB RAM / {storage}GB · {first[4]}", first, second)
                if best is None or candidate > best:
                    best = candidate
        if best is not None:
            gap, _, variant, first, second = best
            qualified.append((gap, key, phone_name(cards[key]), variant, first, second))
    return sorted(qualified, key=lambda row: (-row[0], row[1]))[:5]


def render_price_gaps(rows, cards, stores, now):
    pairs = price_gap_rows(rows, cards, stores, now)
    if not pairs:
        return ""
    def link(offer):
        price, store, checked, url, _ = offer
        return (f'<a href="{esc(url)}" rel="sponsored noopener noreferrer">'
                f'{esc(store)} · ₹{price:,}</a> '
                f'<small><time datetime="{esc(checked.isoformat())}">'
                f'{esc(checked.strftime("%d %b %Y, %H:%M IST"))}</time></small>')
    table = []
    for gap, key, name, variant, first, second in pairs:
        anchor = re.sub(r"[^a-z0-9]+", "-", key).strip("-")
        table.append(f'<tr><th scope="row"><a href="#watch-{anchor}">{esc(name)}</a></th>'
                     f'<td>{esc(variant)}</td><td>{link(first)}</td><td>{link(second)}</td>'
                     f'<td><strong>₹{gap:,}</strong></td></tr>')
    return (
        '<section id="price-gaps" class="phone-watch-summary" aria-labelledby="price-gaps-title">'
        '<h2 id="price-gaps-title">Same phone, different store prices</h2>'
        f'<p>Same RAM, storage and colour, in stock when observed for Delhi PIN {PINCODE}. '
        'The two checks are at most 24 hours apart and each is within 36 hours of this page update. '
        'No bank, exchange or coupon savings were applied by Coupon World. These are dated listing '
        'observations, not current stock or checkout quotes. Check your PIN and total before buying.</p>'
        '<div class="table-wrap" tabindex="0" role="region" aria-labelledby="price-gaps-title">'
        '<table><thead><tr><th scope="col">Model</th><th scope="col">Exact variant</th>'
        '<th scope="col">Lower observation</th><th scope="col">Higher observation</th>'
        '<th scope="col">Observed difference</th></tr></thead><tbody>' + "".join(table) +
        '</tbody></table></div></section>'
    )


def publish(output, snapshot_path=None):
    rows, cards = worklist()
    data = json.loads(Path(snapshot_path).read_text(encoding="utf-8")) if snapshot_path else {}
    stores = {row["model_key"]: data.get("stores", {}).get(row["model_key"], {}) for row in rows}
    data = {**data, "stores": stores}
    now = datetime.now(IST)
    from scripts.brand_store_price_reviews import load_reviews, render_brand_review
    brand_reviews = load_reviews()
    research = json.loads((ROOT / "data/india_phone_watch_research.json").read_text(encoding="utf-8"))
    # A later exact listing on file replaces an older hand-saved reference.
    from python.phone_public_price_checks import CATALOGUE_CHECKS, checked_on
    for key, entry in research["models"].items():
        saved = entry.get("reference")
        key = {"samsung|galaxy m36 5g": "samsung|galaxy m36 5g mobile velvet"}.get(key, key)
        if saved and key in CATALOGUE_CHECKS and checked_on(key) > saved.get("reviewed_on", research["reviewed_on"]):
            amount, ram, storage, colour, pid = CATALOGUE_CHECKS[key]
            entry["reference"] = {"amount": amount, "variant": f"{ram} GB / {storage} GB, {colour}" if ram else f"{storage} GB, {colour}",
                                  "store": "Flipkart", "reviewed_on": checked_on(key)}
            entry["listing"] = f"https://www.flipkart.com/-/p/-?pid={pid}"
    spec_reviews = json.loads((ROOT / "data/india_phone_watch_specs.json").read_text(encoding="utf-8"))
    media = {}
    for filename in ("mobile_research_catalogue", "india_sales_eight_research", "india_recent_manufacturer_research"):
        feed = json.loads((output / "data" / f"{filename}.json").read_text(encoding="utf-8"))
        media.update({card["model_key"]: card for card in feed["model_cards"]})
    # Connect research cards to the same model's current watch, without copying
    # a different memory variant's price into the research budget gate.
    watch_keys = {row["model_key"] for row in rows}
    for filename in ("mobile_research_catalogue", "india_sales_eight_research", "india_recent_manufacturer_research"):
        target = output / "data" / (filename + ".json")
        feed = json.loads(target.read_text(encoding="utf-8"))
        for card in feed["model_cards"]:
            if card["model_key"] in watch_keys:
                card["price_watch_url"] = ROUTE + "#watch-" + re.sub(r"[^a-z0-9]+", "-", card["model_key"]).strip("-")
        target.write_text(json.dumps(feed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    groups = {"reported-top-five": [], "market-tracked": [], "india-product": []}
    in_stock_count = 0
    reference_count = 0
    priority = {key: rank for rank, key in enumerate(LATEST_SALES_RANKS, 1)}
    display_rows = sorted(rows, key=lambda row: priority.get(row["model_key"], 6))
    first_visual_rendered = False
    for index, row in enumerate(display_rows, 1):
        key = row["model_key"]
        card = cards[key]
        dialog_id = f"phone-specs-{index}"
        name = card["model"] if card["model"].lower().startswith(card["brand"].lower() + " ") else f'{card["brand"]} {card["model"]}'
        evidence = row["evidence"]
        group = (
            "reported-top-five" if evidence == LATEST_SALES else
            "india-product" if evidence == "India product page" else "market-tracked"
        )
        source_label = {
            LATEST_SALES: f"No. {priority.get(key, 0)} · Counterpoint India sales, Q3 2026",
            "Q2 India sell-through Top 5": "Counterpoint · India top 5, Q2 2026",
            "Q3 model or portfolio mention": "Omdia · India shipments, Q3 2026",
            "Q3 Galaxy S26 series": "Omdia · India shipments, Q3 2026",
            "Counterpoint India sell-through tracked model": "Counterpoint · India smartphone tracker",
            "India product page": "Manufacturer’s India product page",
        }[evidence]
        source = f'<a href="{esc(row.get("source") or SOURCES[evidence])}">{esc(source_label)}</a>'
        observations = stores.get(key, {})
        price_candidates = []
        for store in PLATFORMS:
            _, prices = displayable_prices(store, observations.get(store, {}), now)
            if prices:
                price_candidates.append((prices[0][0], store, prices[0][2]))
        cheapest_store = min(price_candidates)[1] if price_candidates else None
        history_note = render_history(data.get("history", {}).get(key), min(price_candidates)[2]) if price_candidates else ""
        in_stock_count += bool(price_candidates)
        model_research = research["models"].get(key, {})
        brand_row = brand_reviews.get(key)
        has_brand_price = bool(brand_row and brand_row.get("price_inr") and
                               0 <= (now.date() - datetime.fromisoformat(brand_row["checked_on"]).date()).days < 2)
        croma_reference = research["croma_listed_prices"].get(key)
        if price_candidates:
            badge = '<span class="phone-watch-status has-price">Price and stock checked</span>'
        else:
            has_reference = bool(model_research.get("reference") or croma_reference or has_brand_price)
            reference_count += has_reference
            label = "Store price reference" if has_reference else "Check price and stock"
            badge = f'<span class="phone-watch-status no-price">{label}</span>'
        model_details = render_research(model_research, research["reviewed_on"], bool(price_candidates or brand_row))
        if not model_details:
            summary = card_spec_summary(card)
            model_details = f'<p class="phone-watch-specs">{esc(summary) if summary else "Manufacturer specifications are available in the dialog."}</p>'
        phone_slug = slug_for(card)
        phone_page = output / "phones" / phone_slug / "index.html"
        all_specs = spec_fields(card, spec_reviews.get(key, {}), graphics_card=media.get(key))
        internal_link = (
            f'<details class="phone-watch-allspecs"><summary>All specifications ({len(all_specs)})</summary>'
            f'<dl>{render_spec_list(all_specs)}</dl></details>'
            + (f'<p class="phone-watch-internal-link"><a href="/phones/{esc(phone_slug)}/">Full specs &amp; analysis page →</a></p>'
               if phone_page.is_file() else "")
        )
        shop_links = "".join(
            render_store(
                row, store, observations.get(store, {}), now, name,
                lowest=store == cheapest_store,
                listed_price=croma_reference if store == "Croma" else None,
                reviewed_on=research["croma_reviewed_on"],
            )
            for store in PLATFORMS
        )
        brand_note = (render_brand_review(brand_row, now.date())
                      if not price_candidates else "")
        model_image = render_image(media.get(key, {}), output, name, dialog_id, first=not first_visual_rendered)
        first_visual_rendered = first_visual_rendered or bool(model_image)
        groups[group].append(
            f'<article class="phone-watch-card" id="watch-{re.sub(r"[^a-z0-9]+", "-", key).strip("-")}">' + model_image +
            f'<div class="phone-watch-details">{badge}<h2><button type="button" data-phone-dialog="{dialog_id}" aria-haspopup="dialog">{esc(name)}</button></h2><p>{source}</p>'
            f'{model_details}{internal_link}<ul aria-label="{esc(name)} retailer options">{shop_links}</ul>{history_note}{brand_note}</div>' +
            render_spec_dialog(dialog_id, name, card, spec_reviews.get(key, {}), graphics_card=media.get(key)) + '</article>'
        )
    render_home_watch(output, rows, cards, media, stores, now)
    total = sum(map(len, groups.values()))
    check_count = total - in_stock_count - reference_count
    group_titles = {
        "reported-top-five": ("Start here · India sales Top 5", "Ranked by Counterpoint’s Q3 2026 India retail sales share, not by our recommendations or commission."),
        "market-tracked": ("Also tracked in India market reports", "These models were in a previous India sales Top 5 or appear in Counterpoint tracking or Omdia shipment coverage."),
        "india-product": ("More phones with official India listings", "These phones have a manufacturer India product page to support checking the model and its specifications."),
    }
    updated_at = esc(now.strftime("%d %b %Y, %H:%M IST"))
    page = (
        '<h1>India Top 30 Phones · Price Watch</h1>'
        '<p>Compare prices for 30 phones in India and check offers on Amazon, Flipkart and Croma. '
        'This is a curated watchlist, not a nationwide Top 30 sales ranking.</p>'
        f'<p><strong>All {total} phones are listed below.</strong> As of the {updated_at} page update, '
        f'{in_stock_count} had a retailer price with stock confirmed within the previous 36 hours for Delhi PIN 110001. '
        f'{reference_count} had a store price reference without a confirmed in-stock retailer check, and {check_count} had '
        'retailer links to check the price.</p>'
        '<p>Prices vary by storage, colour, seller and delivery PIN. Confirm your variant, '
        'availability and total price at checkout.</p>'
    )
    page += (
        '<section class="phone-watch-video" aria-labelledby="phone-watch-video-title">'
        '<h2 id="phone-watch-video-title">Video guide in Hindi: phones under ₹30,000</h2>'
        '<p>Gaming, battery, camera and overall picks, with variant prices checked on 7 Dec 2026. '
        'Prices change, so confirm the current price on the cards below.</p>'
        '<div style="position:relative;aspect-ratio:16/9;max-width:860px">'
        '<iframe src="https://www.youtube-nocookie.com/embed/ZjNwO1hEJHI" '
        'title="₹30,000 से कम में कौन-सा फोन लें? Gaming, Battery, Camera और Overall के Top 3" '
        'loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; web-share" '
        'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen '
        'style="position:absolute;inset:0;width:100%;height:100%;border:0"></iframe></div>'
        '<p><a href="https://youtu.be/ZjNwO1hEJHI" rel="noopener">Watch on YouTube</a></p>'
        '</section>'
    )
    page += render_price_gaps(rows, cards, stores, now)
    page += f'<p><a href="{UPCOMING_ROUTE}">Upcoming phones and India launch checks</a></p>'
    page += (
        '<aside class="phone-watch-selection" aria-label="Why these 30 phones">'
        '<h2>Why these 30?</h2>'
        '<p>Start with phones named in an India sales Top 5. The rest have market-report coverage or an official India product listing. '
        'The groups reflect the evidence for inclusion. Each card links to its source. No paid placement determines their order.</p>'
        '<nav aria-label="Jump to phone groups">' +
        " ".join(f'<a href="#{key}">{esc(title.split(" · ")[-1])} ({len(groups[key])})</a>'
                 for key, (title, _) in group_titles.items()) + '</nav></aside>'
    )
    price_rows = []
    for row in display_rows[:10]:
        key = row["model_key"]
        card = cards[key]
        name = phone_name(card)
        candidates = []
        for store in PLATFORMS:
            _, prices = displayable_prices(store, stores.get(key, {}).get(store, {}), now)
            if prices:
                candidates.append((prices[0][0], store))
        if candidates:
            amount, store = min(candidates)
            price_text = f'₹{amount:,.0f}'
        else:
            store, price_text = "Check retailer", "Not currently observed"
        anchor = re.sub(r"[^a-z0-9]+", "-", key).strip("-")
        price_rows.append(f'<tr><th scope="row"><a href="#watch-{anchor}">{esc(name)}</a></th><td>{esc(card.get("product_type") or "Phone")}</td><td>{esc(card_spec_summary(card) or "See card details")}</td><td>{price_text}</td><td>{esc(store)}</td></tr>')
    observed_rows = sum('Not currently observed' not in row for row in price_rows)
    page += '<section class="phone-watch-summary" aria-labelledby="phone-watch-summary-title"><h2 id="phone-watch-summary-title">Quick comparison: first ' + str(len(price_rows)) + ' phones (' + str(observed_rows) + ' with a recent store price)</h2><p>Prices below are dated observations for the selected variant and PIN, not a quality ranking or a guaranteed checkout offer.</p><div class="table-wrap"><table><thead><tr><th>Model</th><th>Category</th><th>Key documented specs</th><th>Lowest observed</th><th>Store</th></tr></thead><tbody>' + "".join(price_rows) + '</tbody></table></div></section>'
    for key, (title, description) in group_titles.items():
        page += (
            f'<section id="{key}" class="phone-watch-priority" aria-labelledby="{key}-title">'
            f'<h2 id="{key}-title">{esc(title)} <small>({len(groups[key])})</small></h2>'
            f'<p>{esc(description)}</p><div class="phone-watch-grid">'
            + "".join(groups[key]) + '</div></section>'
        )
    target = output / ROUTE.lstrip("/")
    target.parent.mkdir(parents=True, exist_ok=True)
    html = doc("India Top 30 Phones · Price Watch", "Dated Amazon, Flipkart and Croma price observations for selected India phones.", ROUTE, page, render_watch_schema(rows, cards))
    target.write_text(html.replace("</head>", '<link rel="stylesheet" href="/assets/phone-watch-grid.css?v=allspecs-v1"><script defer src="/assets/phone-watch-dialog.js?v=brand-fallback"></script>\n</head>'), encoding="utf-8")
    target = output / SNAPSHOT_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False) + "\n", encoding="utf-8")

    reviewed = json.loads((ROOT / "data/india_phone_launch_review.json").read_text(encoding="utf-8"))
    if {row["model_key"] for row in reviewed} & {row["model_key"] for row in rows}:
        raise ValueError("Launch review exclusions cannot appear in the price watch")
    upcoming = json.loads((ROOT / "data/india_upcoming_phones.json").read_text(encoding="utf-8"))
    if {row["model_key"] for row in upcoming["models"]} & ({row["model_key"] for row in rows} | {row["model_key"] for row in reviewed}):
        raise ValueError("Upcoming phones cannot also appear in the price watch or launch review")
    launch_page, has_upcoming = render_upcoming_page(upcoming, reviewed, now, output)
    target = output / UPCOMING_ROUTE.lstrip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    html = doc(upcoming_title(upcoming, now.date()),
               "Phones confirmed for India, with launch dates, processor, display, camera and battery. "
               "See what each maker has confirmed and what is still unknown.",
               UPCOMING_ROUTE, launch_page, render_upcoming_schema(upcoming, now.date()))
    if not has_upcoming:
        # With nothing tracked, the page is only a status note: keep it out of the index.
        html = html.replace('name="robots" content="index,follow"', 'name="robots" content="noindex,follow"', 1)
    target.write_text(html.replace("</head>", '<link rel="stylesheet" href="/assets/upcoming-india.css?v=news-v1"><script defer src="/assets/upcoming-india.js?v=pamphlet-v1"></script>\n</head>'), encoding="utf-8")

    # The price watch is indexable, linked from the homepage and a useful entry
    # point. Keep it in the generated sitemap so the indexability audit does not
    # report an avoidable orphan. The upcoming page joins it while it lists models.
    sitemap = output / "sitemap.xml"
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    tree = ET.parse(sitemap)
    root = tree.getroot()
    existing = {node.text for node in root.findall(f"{{{ns}}}url/{{{ns}}}loc") if node.text}
    for route in (ROUTE, UPCOMING_ROUTE) if has_upcoming else (ROUTE,):
        url = "https://coupon-world.in" + route
        if url in existing:
            continue
        entry = ET.SubElement(root, f"{{{ns}}}url")
        ET.SubElement(entry, f"{{{ns}}}loc").text = url
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    rows, cards = worklist()
    candidates = [read_previous()]
    for path in (args.output, ROOT / "data/india_daily_price_watch_seed.json"):
        try:
            saved = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(saved, dict) and isinstance(saved.get("stores"), dict):
                candidates.append(saved)
        except (OSError, ValueError):
            continue
    previous = max(candidates, key=lambda snapshot: snapshot.get("attempted_on", ""))
    if args.collect:
        if os.environ.get("QUICKCOMMERCE_API_KEY"):
            previous = collect(previous, rows, cards, QuickCommerceFlipkartConnector(pincode=PINCODE), datetime.now(IST))
        else:
            previous["run_status"] = "missing_provider_secret"
        print(json.dumps({key: previous.get(key) for key in ("attempted_on", "calls_attempted", "run_status")}))
    record_history(previous)
    args.output.write_text(json.dumps(previous, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()

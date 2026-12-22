"""Use only dated exact-model retailer observations, never legacy catalogue prices."""
from datetime import date
from functools import lru_cache
import json
import re
from pathlib import Path
from urllib.parse import urlsplit


def format_tv_price(amount):
    digits = str(amount)
    if len(digits) <= 3:
        return digits
    prefix, last = digits[:-3], digits[-3:]
    groups = [last]
    while prefix:
        groups.append(prefix[-2:])
        prefix = prefix[:-2]
    return ",".join(reversed(groups))


def price_context(observation, hindi=False):
    """Distinguish a recorded amount from availability at a particular delivery PIN."""
    pin = observation.get("pin")
    if not isinstance(pin, str) or not re.fullmatch(r"[1-9][0-9]{5}", pin):
        return ""
    suffix = f" · PIN {pin}"
    if observation.get("available_at_check") is False:
        suffix += " · तब उपलब्ध नहीं था" if hindi else " · Unavailable then"
    return suffix


@lru_cache(maxsize=1)
def tv_dated_prices():
    source = Path(__file__).resolve().parents[1] / "data" / "india_tv_earbuds_40_catalogue.json"
    result = {}
    for row in json.loads(source.read_text(encoding="utf-8"))["records"]:
        code = row.get("model_code")
        if row.get("category") != "tvs" or not code:
            continue
        for retailer, obs in row.get("retailers", {}).items():
            amount = obs.get("price_inr")
            dated = obs.get("checked_at")
            url = obs.get("observation_source_url") or ""
            if (type(amount) is not int or amount <= 0 or not dated
                    or obs.get("price_status") != "DATED_PUBLIC_LISTING_OBSERVATION"
                    or obs.get("exact_model_code_confirmed") != code
                    or not obs.get("exact_model_link_verified")
                    or urlsplit(url).scheme != "https"):
                continue
            try:
                date.fromisoformat(dated)
            except (ValueError, TypeError):
                continue
            if code not in result or dated > result[code]["date"]:
                result[code] = dict(price=amount, date=dated, url=url, store=retailer.capitalize())
    # Preserve the location and availability of each dated observation.
    manual = source.with_name("tv_dated_price_checks.json")
    for obs in json.loads(manual.read_text(encoding="utf-8"))["observations"]:
        code, amount, dated = (obs.get(key) for key in ("model_code", "price_inr", "date"))
        url, store = obs.get("url", ""), obs.get("store")
        parsed = urlsplit(url)
        trusted_route = (
            (store, parsed.hostname) == ("Reliance Digital", "www.reliancedigital.in")
            or (store, parsed.hostname) == ("Vasanth & Co.", "vasanthandco.in")
        )
        flipkart_exact = ((store, parsed.hostname, code) == ("Flipkart", "www.flipkart.com", "32HDGQMDDAQ")
                          and parsed.path == "/motorola-80-cm-32-inch-qled-hd-ready-smart-google-tv/p/itm247d6554b407b")
        if (not code or type(amount) is not int or amount <= 0 or not store
                or obs.get("status") != "EXACT_MODEL_PUBLIC_LISTING_NOT_CHECKOUT"
                or parsed.scheme != "https" or not (flipkart_exact or (trusted_route
                    and parsed.path.startswith("/product/") and code.lower() in parsed.path.lower()))):
            continue
        try:
            date.fromisoformat(dated)
        except (ValueError, TypeError):
            continue
        if code not in result or dated > result[code]["date"]:
            result[code] = dict(price=amount, date=dated, url=url, store=store,
                                pin=obs.get("pin"), available_at_check=obs.get("available_at_check"))
    # Same exact SKU references are shared with the model retailer rows.
    from python.tv_retailer_quotes import retailer_quotes
    from python.tv_50_live_page import load_50_rows
    for model in load_50_rows():
        code = model.get("code")
        quote = retailer_quotes(model)
        if quote.get("flipkart_price") and (code not in result or quote["date"] > result[code]["date"]):
            result[code] = dict(price=quote["flipkart_price"], date=quote["date"],
                                url=quote["flipkart_compact"], store="Flipkart",
                                pin=quote.get("pin"), available_at_check=quote.get("available_at_check"))
    return result

"""One approved, same-day refresh of registered India phones; observations only."""
from __future__ import annotations

import argparse
import copy
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import math
import re
import sys
import time
from urllib.error import HTTPError
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "python")]

from build_multi_retailer_public import build_observation_snapshot, observation_url
from paid_api_live_bridge import PINCODE, catalogue
from quickcommerce_flipkart_adapter import QuickCommerceFlipkartConnector
from scripts.daily_phone_prices import _CONDITIONAL_PRICE
from scripts.refresh_api_comparison import FIELDS

IST = ZoneInfo("Asia/Kolkata")
PLATFORMS = ("Flipkart", "Amazon")
STOP_HTTP = {401, 402, 403, 407, 423, 429}


def now_utc():
    return datetime.now(timezone.utc)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig")) if path and path.is_file() else {}


def registered_cards():
    from python.india_18_budget_phone_audit import CURRENT_SHORTLIST, load_audit
    from python.under_15000_review_search import build_overlay
    cards = {key: card for key, card in catalogue().items() if not card.get("category")}
    for raw in load_audit()["models"]:
        cards.setdefault(raw["model_key"], {
            "model_key": raw["model_key"], "brand": raw["brand"], "model": raw["name"],
            "specifications": {},
        })
    reviewed, _ = build_overlay(read(CURRENT_SHORTLIST))
    for card in reviewed:
        cards.setdefault(card["model_key"], card)
    return cards


def date_of(stamp, now):
    try:
        value = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        if value.tzinfo is None or value > now:
            return None
        return value.astimezone(IST).date().isoformat()
    except (AttributeError, TypeError, ValueError):
        return None


def observation_ok(offer):
    amount = offer.get("price")
    return (type(amount) in (int, float) and math.isfinite(amount) and amount > 0
            and offer.get("currency") == "INR" and offer.get("availability") == "in_stock"
            and not offer.get("conditional_price")
            and observation_url(offer.get("retailer"), offer) is not None)


def config_ok(config, key):
    storage, ram = config.get("storage_gb"), config.get("ram_gb")
    return (type(storage) is int and storage > 0
            and ((type(ram) is int and ram > 0) or key.startswith("apple|"))
            and str(config.get("pincode")) == PINCODE and config.get("purchase_eligible") is False)


def keys_today(models, day, now):
    return {key for key, configs in models.items() if any(
        config_ok(config, key) and any(observation_ok(offer) and date_of(offer.get("observed_at"), now) == day
                                       for offer in config.get("offers", []))
        for config in configs)}


def from_daily_watch(watch, cards, day, now):
    """Reuse only already-paid exact displayed rows, not raw/conditional prices."""
    models, checked = {}, set()
    for key, stores in watch.get("stores", {}).items():
        if key not in cards:
            continue
        by_variant = {}
        for platform, store in stores.items():
            if (store.get("last_attempt") != "checked" or str(store.get("pincode")) != PINCODE
                    or date_of(store.get("checked_at"), now) != day):
                continue
            checked.add((key, platform))
            for offer in store.get("offers", []):
                variant = str(offer.get("variant", ""))
                identity = re.fullmatch(r"(?:(\d+)GB RAM|RAM not stated) / (\d+)GB · (.+)", variant)
                if (not identity or offer.get("observed_at") != store.get("checked_at")
                        or offer.get("retailer") != platform.casefold() or offer.get("conditional_price") is not False
                        or not observation_ok(offer)):
                    continue
                ram, storage, color = identity.groups()
                config = {"ram_gb": int(ram) if ram else None, "storage_gb": int(storage), "color": color,
                          "variant": variant, "pincode": PINCODE, "purchase_eligible": False,
                          "comparison_eligible": ram is not None, "lowest_observed_retailer": None,
                          "comparison_scope": "Exact model, listed configuration and PIN only", "offers": []}
                if config_ok(config, key):
                    by_variant.setdefault(variant, config)["offers"].append(offer)
        if by_variant:
            models[key] = list(by_variant.values())
    return models, checked


def merge_models(target, updates):
    for key, configs in updates.items():
        saved = target.setdefault(key, [])
        for row in configs:
            match = next((c for c in saved if (c.get("variant"), c.get("pincode")) ==
                          (row["variant"], row["pincode"])), None)
            if match is None:
                saved.append(copy.deepcopy(row))
                continue
            offers = {o["retailer"]: o for o in match["offers"]}
            for offer in row["offers"]:
                prev = offers.get(offer["retailer"])
                if prev is None:
                    offers[offer["retailer"]] = offer
                elif offer.get("observed_at", "") > prev.get("observed_at", ""):
                    points = {x["observed_at"]: x for x in offer.get("history", []) if x.get("observed_at")}
                    if offer.get("retailer_product_id") == prev.get("retailer_product_id"):
                        points = {**{x["observed_at"]: x for x in prev.get("history", []) if x.get("observed_at")}, **points}
                    offers[offer["retailer"]] = {**offer, "history": [points[t] for t in sorted(points)[-90:]]}
            match.update(offers=list(offers.values()), lowest_observed_retailer=None)


def unconditional(item):
    return not (any(item.get(k) for k in ("coupon_required", "card_required", "exchange_required", "conditional_price"))
                or _CONDITIONAL_PRICE.search(" ".join(str(item.get(k, "")) for k in ("name", "price_type", "price_basis"))))


def collect(cards, daily, base, prior, day, client, *, clock=now_utc, pause=time.sleep):
    started = clock()
    if started.astimezone(IST).date().isoformat() != day:
        raise ValueError("This price-refresh approval is only valid on the specified India date")
    if str(getattr(client, "pincode", "")) != PINCODE:
        raise ValueError("Unexpected delivery PIN")
    cached = copy.deepcopy((prior.get("snapshot") or {}).get("models", {}))
    existing = copy.deepcopy(base.get("models", {}))
    merge_models(existing, cached)
    today_watch, checked = from_daily_watch(daily, cards, day, started)
    merge_models(cached, today_watch)
    merge_models(existing, today_watch)
    verified = keys_today(existing, day, started) & set(cards)
    reused = set(verified)
    attempted = set()
    calls = 0
    errors = []
    stop = None
    # Finish one pass over registered models before paying for fallbacks.
    for platform in PLATFORMS:
        for key, card in cards.items():
            if key in verified or (key, platform) in checked:
                continue
            if clock().astimezone(IST).date().isoformat() != day:
                stop = "approval_date_ended"
                break
            brand, model = card["brand"], card["model"]
            query = model if model.casefold().startswith(brand.casefold() + " ") else f"{brand} {model}"
            calls += 1
            attempted.add(key)
            try:
                payload, stamp = client.fetch_observation("search", platform, q=query)
                body = payload.get("data") or {}
                if (payload.get("status") != "success" or body.get("platform") != platform
                        or not isinstance(body.get("products"), list)):
                    raise ValueError("Provider did not return a valid success response")
                moment = clock()
                if date_of(stamp, moment) != day:
                    raise ValueError("Missing or invalid same-day observation timestamp")
                items = [{k: v for k, v in item.items() if k in FIELDS}
                         for item in body["products"] if isinstance(item, dict) and unconditional(item)]
                snapshot = build_observation_snapshot({}, [card], [
                    {"model_key": key, "endpoint": "search", "platform": platform,
                     "params": {"q": query}, "status": "success", "observed_at": stamp, "items": items}
                ], now=moment)
                merge_models(cached, snapshot["models"])
                current = keys_today(snapshot["models"], day, moment)
                verified.update(current)
            except (OSError, ValueError, RuntimeError, AttributeError, TypeError) as error:
                status = error.code if isinstance(error, HTTPError) else None
                errors.append({"model_key": key, "platform": platform, "http_status": status,
                               "type": type(error).__name__})
                if status in STOP_HTTP or status is None or status >= 500:
                    stop = f"provider_http_{status}" if status else "provider_error"
                    break
            pause(1)
        if stop:
            break
    stats = {"date_ist": day, "registered_models": len(cards), "reused_today": len(reused),
             "paid_calls_attempted": calls, "models_newly_priced": len(verified - reused),
             "models_with_price_today": len(verified), "no_price_today": len(set(cards) - verified),
             "provider_errors": len(errors), "stop_reason": stop}
    return {"summary": stats, "unpriced_model_keys": sorted(set(cards)-verified), "errors": errors,
            "snapshot": {"models": cached}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--day", required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--daily-watch", type=Path, required=True)
    args = p.parse_args()
    if not os.environ.get("QUICKCOMMERCE_API_KEY"):
        p.error("QUICKCOMMERCE_API_KEY is unavailable")
    base = read(ROOT / "data/retailer_price_observations.json")
    prior = read(args.output)
    result = collect(registered_cards(), read(args.daily_watch), base, prior, args.day,
                     QuickCommerceFlipkartConnector(pincode=PINCODE))
    temporary = args.output.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    temporary.replace(args.output)
    print(json.dumps(result["summary"], sort_keys=True), flush=True)


if __name__ == "__main__":
    main()

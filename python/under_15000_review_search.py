"""Reuse reviewed under-₹15k detail pages as exact-ID research overlays."""
from __future__ import annotations

from datetime import date, timedelta
import re
from urllib.parse import urlsplit

MODEL_IDS = {
    "infinix-smart-20-4g": ("Infinix Smart 20 4G", "infinix|smart 20 4g", "Infinix", "smart 20 4g", {"infinixmobiles.in"}),
    "lava-bold-n2-5g": ("Lava Bold N2 5G", "lava|bold n2 5g", "Lava", "bold n2 5g", {"lavamobiles.com", "www.lavamobiles.com", "shop.lavamobiles.com"}),
    "lava-shark-2-5g": ("Lava Shark 2 5G", "lava|shark 2 5g", "Lava", "shark 2 5g", {"lavamobiles.com", "www.lavamobiles.com", "shop.lavamobiles.com"}),
    "karbonn-rebel-4g": ("Karbonn Rebel 4G", "karbonn|rebel", "Karbonn", "rebel", {"karbonnr-bel.com", "www.karbonnr-bel.com", "karbonn.in", "www.karbonn.in"}),
    "poco-c85-5g": ("POCO C85 5G", "poco|c85 5g", "POCO", "c85 5g", {"poco.in", "www.poco.in", "www.mi.com"}),
}
FIELDS = {
    "Network": "network_support", "Chipset": "chipset", "Display": "display_type_description",
    "Rear camera": "rear_camera_system", "Front camera": "front_camera_system",
    "Battery": "battery_capacity_description", "Charging": "charging_description",
    "RAM/storage": "india_variant_description", "OS": "operating_system",
    "Durability": "durability", "Support": "security_update_policy", "Colours": "colour_options",
    "Dimensions/weight": "dimensions", "Connectivity": "wireless_connectivity",
    "Connectivity/security": "wireless_connectivity", "Security/connectivity": "wireless_connectivity",
}
DIRECT_STORES = {
    "Flipkart": ("www.flipkart.com", r"/(?:[^/?#]+/)*p/itm[a-z0-9]+"),
    "Amazon India": ("www.amazon.in", r"/dp/[A-Z0-9]{10}"),
    "Infinix India": ("infinixmobiles.in", r"/products/smart-20"),
    "Poorvika": ("www.poorvika.com", r"/lava-shark-2-5g-[a-z0-9-]+/p"),
}
STOCK_STATES = {
    "Delivery shown, PIN not checked": "DELIVERY_SHOWN_PINCODE_UNVERIFIED",
    "Seller and delivery shown, PIN not checked": "DELIVERY_SHOWN_PINCODE_UNVERIFIED",
    "Seller inventory shown, PIN not checked": "SELLER_LISTED_PINCODE_UNVERIFIED",
}


def _secure(value: str):
    u = urlsplit(value)
    if u.scheme != "https" or not u.hostname or u.username or u.password or u.port not in (None, 443):
        raise ValueError("Malformed reviewed source")
    return u


def _direct(retailer: str, url: str) -> bool:
    host, pattern = DIRECT_STORES.get(retailer, ("", r"(?!)"))
    u = _secure(url)
    return u.hostname == host and bool(re.fullmatch(pattern, u.path)) and (
        retailer != "Infinix India" or bool(re.fullmatch(r"variant=\d+", u.query))
    )


def _date(label: str) -> str:
    from datetime import datetime
    try:
        return datetime.strptime(label, "%d %B %Y").date().isoformat()
    except (TypeError, ValueError):
        return ""


def _variant(label: str):
    m = re.fullmatch(r"([1-9]\d?) GB / ([1-9]\d{1,3}) GB(?: \(listing reference\))?", label)
    return tuple(map(int, m.groups())) if m else None


def reviewed_budget_reference(row: dict, checked: str, hosts: set[str]) -> dict:
    """Opt in a dated reference only when an editor adds a reviewed evidence block.

    Generic displayed prices, launch RRPs and all out-of-stock/above-cap
    rows never substitute for this precise source contract.
    """
    proof = row.get("reviewed_top3_reference")
    if proof is None:
        return {}
    required = {"checked_at", "retailer", "url", "color", "ram_gb", "storage_gb",
                "reference_price_inr", "india_variant_url"}
    if set(proof) != required or row.get("price_state") != "dated_listing" or proof["checked_at"] != checked:
        raise ValueError("Invalid budget reference provenance")
    ram, storage = proof["ram_gb"], proof["storage_gb"]
    price = proof["reference_price_inr"]
    maker = _secure(proof["india_variant_url"])
    # Avoid accepting another network edition's generic vendor page. The
    # official variant document must actually identify the reviewed product.
    identifying_tokens = {
        "infinix-smart-20-4g": "smart20", "lava-bold-n2-5g": "boldn25g",
        "lava-shark-2-5g": "shark25g", "karbonn-rebel-4g": "rebel",
        "poco-c85-5g": "c855g",
    }
    marker = identifying_tokens.get(row.get("route"))
    maker_path = re.sub(r"[^a-z0-9]", "", maker.path.lower())
    retailer = proof["retailer"]
    url = proof["url"]
    color = proof["color"]
    offers = [offer for offer in row["offers"] if offer[4] == url and
              offer[0] == retailer + " · " + color and _variant(offer[1]) == (ram, storage)
              and offer[2] == price and offer[3] in STOCK_STATES]
    if (type(ram) is not int or not 1 <= ram <= 32 or
        type(storage) is not int or not 32 <= storage <= 2048 or
        type(price) is not int or not 5000 <= price < 15000 or not color.strip() or
        maker.hostname not in hosts or not marker or marker not in maker_path or
        (marker == "rebel" and "rebelpro" in maker_path) or
        not _direct(retailer, url) or len(offers) != 1):
        raise ValueError("Reviewed Top 3 reference does not match an available exact India SKU")
    return {
        "india_identity_evidence": {
            "status": "INDIA_EXACT_VARIANT_DOCUMENTED",
            "verified_variants": [{"ram_gb": ram, "storage_gb": storage, "source_url": proof["india_variant_url"],
                                    "india_exact_listing_url": url}],
            "current_stock_verified": False, "current_price_verified": False, "purchase_eligible": False,
        },
        "research_budget_reference": {
            "ram_gb": ram, "storage_gb": storage, "reference_price_inr": price, "color": color,
            "source_url": url, "retailer": retailer, "checked_at": checked,
            "expires_before_ist": (date.fromisoformat(checked) + timedelta(days=30)).isoformat(),
            "evidence_basis": "REVIEWED_CURRENT_BUDGET_LISTING", "delivery_status": "NOT_VERIFIED",
            "stock_indication": STOCK_STATES[offers[0][3]], "ranking_weight": 0, "live_offer": False,
        },
    }


def build_overlay(input_data: dict) -> tuple[list[dict], list[dict]]:
    if input_data["market"] != "India":
        raise ValueError("Expected reviewed India-only shortlist")
    checked = input_data["checked_on"]
    date.fromisoformat(checked)
    rows = {m["route"]: m for m in input_data["models"] if m["route"] in MODEL_IDS}
    if set(rows) != set(MODEL_IDS):
        raise ValueError("Expected the five reviewed India budget details")
    cards, records = [], []
    for slug, (exact, key, brand, name, hosts) in MODEL_IDS.items():
        row = rows[slug]
        if row["name"] != exact or not row.get("highlight"):
            raise ValueError("Reviewed phone identity changed: " + slug)
        src = row["source"]
        maker = row.get("manufacturer")
        if maker and _secure(maker).hostname not in hosts:
            raise ValueError("Unexpected manufacturer host: " + slug)
        urls = list(dict.fromkeys(u for u in (
            maker, src, row.get("launch_source"), row.get("stock_evidence"), *(o[4] for o in row["offers"])
        ) if u))
        for url in urls:
            _secure(url)
        specs = {
            target: {"value": row["specs"][label], "source_url": src, "evidence": "SOURCE_ATTRIBUTED"}
            for label, target in FIELDS.items() if row["specs"].get(label)
               and not row["specs"][label].startswith(("Not confirmed", "Long-term"))
        }
        specs["standout_feature"] = {"value": row["highlight"], "source_url": src, "evidence": "SOURCE_ATTRIBUTED"}
        # Only manufacturer-backed model sources may establish the hard 5G
        # filter. Direct retailer evidence still identifies an exact named 5G model.
        if slug == "lava-bold-n2-5g" and maker and specs.get("network_support"):
            specs["network_support"]["source_url"] = maker
        for label, attr, pattern in (
            ("Display", "display_refresh_max_hz", r"\b(\d{2,3}) Hz"),
            ("Battery", "battery_mah_typical", r"^(\d,\d{3}) mAh"),
            ("Rear camera", "rear_main_mp", r"^(\d{1,3}) MP"),
        ):
            feature = re.search(pattern, row["specs"].get(label, ""))
            if feature:
                specs[attr] = {"value": int(feature[1].replace(",", "")), "source_url": src,
                               "evidence": "SOURCE_ATTRIBUTED"}
        ranked = reviewed_budget_reference(row, checked, hosts)
        # Catalogue variant IDs are not purchasable or budget-qualified. They
        # document the exact physical RAM/storage of model-specific listings.
        variants = sorted({v for offer in row["offers"] if (v := _variant(offer[1]))})
        keys = []
        for ram, storage in variants or [(None, None)]:
            record_id = "current-budget-review|" + key + "|" + (f"{ram}/{storage}" if ram else "model")
            keys.append(record_id)
            records.append({"record_key": record_id, "status": "RESEARCH_ONLY",
                            "ram_gb": ram, "storage_gb": storage,
                            "variant_text": f"{ram}GB RAM / {storage}GB storage" if ram else "Exact retail SKU not confirmed",
                            "source_urls": urls, "commerce": {"price": None, "stock": None,
                                "purchase_cta_eligible": False, "publication_eligible": False}})
        cards.append({
            "model_key": key, "model": name, "brand": brand, "audit_display_name": exact,
            "source_audit_overlay": True, "current_budget_review": True,
            "status": "RESEARCH_ONLY", "status_reason": row["market_status"],
            "manufacturer_page": maker, "india_launch_date": _date(row.get("launch_date")),
            "source_urls": urls, "specifications": specs, "research_checked_at": checked,
            "image_status": "PLACEHOLDER", "photo": None, "verified_retailer_links": [],
            "detail_url": f"/phones/under-15000/{slug}/", "discovery_record_keys": keys,
            "purchase_eligible": False, "current_stock_verified": False, "current_price_verified": False,
            **ranked,
        })
    from python.phone_graphics_evidence import enrich as graphics
    from python.phone_spec_completeness_reviews import enrich as exact_specs
    return [exact_specs(graphics(card)) for card in cards], records

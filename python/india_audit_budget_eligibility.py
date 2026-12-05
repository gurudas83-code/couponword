"""Admit only human-reviewed India audit variants to local dated-budget matching."""
from datetime import date, timedelta
import re
from urllib.parse import urlsplit

# Each entry binds the physical RAM/storage and direct retailer listing to
# this audited edition, paired with official India launch/model evidence.
# Never infer a SKU from a different RAM/color selector or a sibling phone.
REVIEW_DATE = "2026-12-05"
REVIEWED = {
    "poco|m7 5g": (
        "6/128 Satin Black, unlocked", "Satin Black", "itm6bd5e3075275f", 12499,
        "https://www.poco.in/product-details/M75G",
        "https://www.youtube.com/watch?v=PeXbxexNcF8", "Delivery shown",
    ),
    "poco|m7 pro": (
        "6/128 Lunar Dust", "Lunar Dust", "itm59a079d57519a", 14999,
        "https://www.poco.in/product-details/M7Pro",
        "https://www.youtube.com/watch?v=2GfyFYWZBNo", "Delivery shown",
    ),
    "motorola|moto g45 5g": (
        "8/128 Brilliant Green (XT2363-8)", "Brilliant Green", "itm4f3bbebe58a57", 11999,
        "https://www.motorola.in/smartphones-moto-g-45-5g/p?skuId=536",
        "https://www.motorola.in/smartphones-moto-g-45-5g/p?skuId=536", "Delivery shown",
    ),
    "realme|p1 5g": (
        "6/128 Feather Blue (RMX3870)", "Feather Blue", "itmae4447062b5b5", 13999,
        "https://www.realme.com/in/realme-p1-5g/specs",
        "https://buy.realme.com/in/goods/691", "Limited stock displayed",
    ),
}


def reviewed_research_fields(model: dict, checked: str, specs: dict) -> dict:
    review = REVIEWED.get(model["model_key"])
    if review is None or checked != REVIEW_DATE:
        # Any changed audit date needs a new signed-off SKU observation.
        return {}
    exact_label, color, item, price, india_source, variant_source, availability = review
    listing = urlsplit(model["listing"])
    identity = re.fullmatch(r"(\d{1,2})/(\d{2,4}) .+", exact_label)
    if (
        identity is None or model["exact_variant"] != exact_label
        or model["observed_inr"] != price or type(price) is not int or not 10000 <= price < 15000
        or listing.scheme != "https" or listing.netloc != "www.flipkart.com"
        or not listing.path.endswith("/p/" + item)
        or model["availability"] != availability
        or model["checkout_pin_verified"] is not False
    ):
        # A mutated price, stock or URL is not a reviewed budget input.
        return {}
    ram, storage = map(int, identity.groups())
    network = model["specifications"].get("connectivity", "")
    if "5G" in network:
        specs["network_support"] = {"value": "5G", "source_url": india_source, "evidence": "SOURCE_ATTRIBUTED"}
    for audit_key, key, pattern in (
        ("display", "display_refresh_max_hz", r"\b(\d{2,3}) Hz\b"),
        ("battery_and_charging", "battery_mah_typical", r"^(\d,\d{3}) mAh\b"),
        ("rear_camera_description", "rear_main_mp", r"^(\d{1,3}) MP\b"),
    ):
        match = re.search(pattern, model["specifications"].get(audit_key, ""))
        if match:
            specs[key] = dict(specs[audit_key], value=int(match[1].replace(",", "")))
    if model["model_key"] == "poco|m7 pro" and "OIS" in model["specifications"]["rear_camera_description"]:
        specs["ois"] = dict(specs["rear_camera_description"], value="Yes")
    source = model["listing"]
    return {
        "india_identity_evidence": {
            "status": "INDIA_EXACT_VARIANT_DOCUMENTED", "manufacturer_india_url": india_source,
            "verified_variants": [{"ram_gb": ram, "storage_gb": storage, "source_url": variant_source,
                                   "india_exact_listing_url": source}],
            "current_stock_verified": False, "current_price_verified": False, "purchase_eligible": False,
        },
        "research_budget_reference": {
            "ram_gb": ram, "storage_gb": storage, "reference_price_inr": price, "color": color,
            "source_url": source, "retailer": "Flipkart", "checked_at": checked,
            "expires_before_ist": (date.fromisoformat(checked) + timedelta(days=30)).isoformat(),
            "evidence_basis": "REVIEWED_INDIA_AUDIT_LISTING", "delivery_status": "NOT_VERIFIED",
            "stock_indication": "DELIVERY_SHOWN_PINCODE_UNVERIFIED" if availability == "Delivery shown"
                else "SELLER_LISTED_PINCODE_UNVERIFIED",
            "ranking_weight": 0, "live_offer": False,
        },
    }

"""Publish manually reviewed India brand-store prices outside the offer/ranking engines."""
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
REVIEW_PATH = ROOT / "data/brand_store_price_reviews.json"
STATUS = {
    "delivery_unverified": "Check stock and delivery for your PIN",
    "unavailable": "This variant was unavailable at the brand store",
    "price_unverified": "No verified brand-store price",
}
PATH_PREFIX = {
    "www.apple.com": "/in/shop/buy-iphone/",
    "store.google.com": "/in/config/",
    "shop.iqoo.com": "/in/product/",
    "shop.vivo.com": "/in/product/",
    "infinixmobiles.in": "/products/",
    "www.motorola.in": "/",
    "in.nothing.tech": "/products/",
    "buy.realme.com": "/in/goods/",
    "www.oneplus.in": "/oneplus-",
    "www.samsung.com": "/in/smartphones/",
    "www.mi.com": "/in/product/",
    "www.oppo.com": "/in/smartphones/",
}

def load_reviews():
    from scripts.refresh_catalogue_today import registered_cards
    rows = json.loads(REVIEW_PATH.read_text(encoding="utf-8"))
    cards = registered_cards()
    for key, row in rows.items():
        if key not in cards:
            raise ValueError(f"Unknown exact catalogue key: {key}")
        url = urlsplit(row["source_url"])
        if (url.scheme != "https" or url.netloc not in PATH_PREFIX
                or not url.path.startswith(PATH_PREFIX[url.netloc]) or url.fragment):
            raise ValueError(f"Not a reviewed HTTPS manufacturer link: {key}")
        date.fromisoformat(row["checked_on"])
        if row["link_kind"] not in {"manufacturer_product", "brand_store"} or row["status"] not in STATUS:
            raise ValueError(f"Unknown brand listing type or availability: {key}")
        if "price_inr" in row:
            if (type(row["price_inr"]) is not int or not 500 < row["price_inr"] <= 500000
                    or row["link_kind"] != "brand_store" or row["status"] == "price_unverified"
                    or not re.fullmatch(r"(?:[1-9]\d? GB RAM / )?[1-9]\d{1,3} GB · [^<>·]+",
                                        row.get("variant", ""))
                    or (" GB RAM / " not in row["variant"] and not row["variant"].startswith("1 TB") and not key.startswith("apple|"))):
                raise ValueError(f"Brand price needs an exact variant and sale status: {key}")
    return rows

def publish(destination):
    path = destination / "data/retailer_price_observations.json"
    feed = json.loads(path.read_text(encoding="utf-8-sig"))
    # Keep legacy research in its own field; never convert brand prices into API
    # offers, purchase eligibility, price-gap comparisons, or budget ranks.
    feed["reviewed_brand_store_prices"] = load_reviews()
    path.write_text(json.dumps(feed, ensure_ascii=False) + "\n", encoding="utf-8")

def render_brand_review(row, today):
    from python.category_research_pages import esc
    if not row:
        return ""
    checked = date.fromisoformat(row["checked_on"])
    label = "Check brand store" if row["link_kind"] == "brand_store" else "Official product page"
    link = f'<a href="{esc(row["source_url"])}">{label} ↗</a>'
    if not 0 <= (today - checked).days < 2:
        return f'<p class="phone-watch-brand-reference">{link} · Recheck price and stock</p>'
    price = row.get("price_inr")
    amount = f' <strong>₹{price:,}</strong> · ' if price else ' · '
    label = "Brand store price" if price else "Brand listing"
    variant = f'{esc(row["variant"])} · ' if row.get("variant") else ""
    return (f'<p class="phone-watch-brand-reference" data-brand-checked="{checked.isoformat()}">'
            f'{label}{amount}{variant}{esc(STATUS[row["status"]])} · '
            f'<time datetime="{checked.isoformat()}">{checked.strftime("%d %b %Y")}</time> · {link}</p>')

#!/usr/bin/env python3
"""Build the approved public GitHub Pages artifact."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
for import_path in (ROOT, ROOT / "python"):
    if str(import_path) not in sys.path:
        sys.path.insert(0, str(import_path))
PUBLIC_FILES = (
    "index.html", "style.css", "app.js", "mobile-research-preview.js", "coupons.json", "CNAME",
    "robots.txt", "sitemap.xml", "google54faf165096b5622.html", "buying-guides.html", "buying-guides.js",
    # IndexNow ownership key (scripts/indexnow_submit.py).
    "c4de64799d6b2f35f3dc7fb21247aa55.txt",
)
PUBLIC_DATA_FILES = ("data/seo-pages.json", "data/mobile_research_preview.json", "data/retailer_price_observations.json")
PUBLIC_DIRECTORIES = ("assets", "seo", "guides")
PUBLIC_SOURCE_DIRECTORIES = ("assets", "products", "seo", "guides", "hi-static")
# Hand-written Hindi pages; copied to /hi/ in the public artifact.
PUBLIC_HINDI_STATIC_DIRECTORY = "hi-static"
FORBIDDEN_NAMES = {
    "admin.html", "validator.html", "python", "reports", "outputs",
    "backups", ".git", "phase_e_current.zip",
}
SECRET_PATTERNS = (
    re.compile(r"(?:OPENAI|GEMINI|TAVILY|ANTHROPIC)_API_KEY\s*[:=]", re.I),
    re.compile(r"-----BEGIN (?:RSA|OPENSSH|EC|PRIVATE) KEY-----", re.I),
    re.compile(r"(?:private_product_id|/outputs/|/reports/|C:\\Users\\)", re.I),
)


def _copy_file(relative: str, destination: Path) -> None:
    source = ROOT / relative
    if not source.is_file():
        raise FileNotFoundError(f"required public file is missing: {relative}")
    target = destination / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)


def _generate_product_pages(destination: Path) -> None:
    """Render product pages from current catalogue data into the artifact."""
    from python import build_product_pages as product_pages

    from python.technical_niche_publication import select_tech_products
    products = select_tech_products(product_pages.load_products())
    pages_root = destination / "products"
    for product in products:
        relative = product_pages.page_dir(product).relative_to(product_pages.OUT)
        target = pages_root / relative
        target.mkdir(parents=True, exist_ok=True)
        (target / "index.html").write_text(
            product_pages.render(product, products),
            encoding="utf-8",
        )



# Search Console: 20 Nov 2026 / Not found (404).
# These legacy product routes are deliberately retired from the public
# catalogue. Do not recreate them as redirects, product content, offers, or
# sitemap entries: the requested deletion should let GitHub Pages return its
# custom 404 page and allow Search Console to drop them over time.
GSC_RETIRED_PRODUCT_404_ROUTES = {
    "jiada-space-astronaut-stationery-set-for-boys-with-badge-notebook-and-1",
    "bausch-lomb-fresh-multi-purpose-500ml-contact-lens-solution-pack-of-1-4",
    "aasons-electric-drill-variable-angle-grinder-connecting-rod-with-1pc-w-5",
    "hebezon-expandable-appliance-roller-stand-with-wheels-heavy-duty-mobil-6",
    "keyboard-case-for-samsung-galaxy-tab-a11-tab-a9-plus-11-folio-cover-sm-2",
    "boat-airdopes-311-pro-tws-earbuds-32",
}


def _assert_retired_product_routes_absent(destination: Path) -> None:
    """Fail closed if any owner-requested retired route is regenerated."""
    for old_slug in GSC_RETIRED_PRODUCT_404_ROUTES:
        if (destination / "products" / old_slug).exists():
            raise RuntimeError("Retired GSC 404 URL reappeared in Pages artifact: " + old_slug)


def _prune_unverified_product_sitemap_entries(destination: Path) -> None:
    """Only offer-verified, indexable legacy pages belong in the live sitemap.

    This is a publication gate on the existing artifact, not a new catalogue,
    identity or recommendation engine. Preserve all old URLs for bookmarks.
    """
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    sitemap = destination / "sitemap.xml"
    tree = ET.parse(sitemap)
    root = tree.getroot()
    removed = 0
    retained = 0
    from python import build_product_pages as product_pages
    from python.technical_niche_publication import select_tech_products
    source_products = product_pages.load_products()
    kept_ids = {str(row["id"]) for row in select_tech_products(source_products)}
    retired_urls = {
        product_pages.page_url(row)
        for row in source_products if str(row["id"]) not in kept_ids
    }
    for entry in list(root.findall(f"{{{ns}}}url")):
        location = entry.find(f"{{{ns}}}loc")
        url = urlsplit(str(location.text or "") if location is not None else "")
        if url.hostname != "coupon-world.in" or not url.path.startswith("/products/"):
            continue
        if not url.path.endswith("/") or url.query or url.fragment:
            raise RuntimeError(f"Invalid canonical product URL in sitemap: {url.geturl()}")
        page_path = destination / url.path.lstrip("/") / "index.html"
        if not page_path.is_file():
            if url.geturl() in retired_urls:
                root.remove(entry)
                removed += 1
                continue
            raise RuntimeError(f"Sitemap refers to missing technical product page: {url.geturl()}")
        page = page_path.read_text(encoding="utf-8")
        meta = re.search(r'<meta[ ]+name="robots"[ ]+content="([^"]+)"', page, flags=re.I)
        if not meta:
            raise RuntimeError(f"Product page missing robots instruction: {page_path}")
        if "noindex" in meta.group(1).casefold():
            root.remove(entry)
            removed += 1
        else:
            retained += 1
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    print(f"Legacy product sitemap gate: {retained} verified indexable; {removed} unverified omitted")


def _render_verified_homepage_counts(destination: Path) -> None:
    """Homepage totals come from the one phone list, so they always agree with it."""
    directory = json.loads((destination / "data/phone_directory.json").read_text(encoding="utf-8"))
    counts = {
        "Phones listed": directory["count"],
        "With sourced specifications": directory["with_specs"],
        "Practical buying guides": len(
            json.loads((ROOT / "data/phone-guides.json").read_text(encoding="utf-8"))["pages"]
        ),
    }
    home = destination / "index.html"
    content = home.read_text(encoding="utf-8")
    for label, correct in counts.items():
        # Fail closed on structural drift; do not replace unrelated numeric text.
        pattern = r'(<strong>)\d+(</strong><span>' + re.escape(label) + r'</span>)'
        content, matches = re.subn(pattern, lambda m: m.group(1) + str(correct) + m.group(2), content)
        if matches != 1:
            raise RuntimeError("Cannot safely set homepage research count: " + label)
    home.write_text(content, encoding="utf-8")
    print("Homepage research counts verified against generated catalogue:", counts)


def _write_discovery_release_manifest(destination: Path) -> None:
    """Record exactly what this release *offers* for crawling, not GSC indexing.

    The checked-in root sitemap includes historical source entries. Only the
    generated public sitemap after editorial and noindex gates is authoritative.
    """
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    sitemap = destination / "sitemap.xml"
    urls = [
        node.text or ""
        for node in ET.parse(sitemap).getroot().iter(ns + "loc")
    ]
    if not urls or len(urls) != len(set(urls)):
        raise RuntimeError("Generated sitemap missing or contains duplicate locations")
    count_by_type = {
        "phone_research": 0,
        "phone_guides_and_budget": 0,
        "comparison_guides": 0,
        "tv_and_accessories": 0,
        "other": 0,
    }
    for url in urls:
        path = urlsplit(url).path
        if not url.startswith("https://coupon-world.in/"):
            raise RuntimeError("Generated sitemap contains an external/non-HTTPS URL")
        if path.startswith(("/phones/", "/hi/phones/")) and not path.startswith(
            ("/phones/under-25000/", "/hi/phones/under-25000/")
        ):
            key = "phone_research"
        elif path.startswith(("/seo/", "/guides/", "/hi/seo/", "/hi/guides/",
                              "/phones/under-25000/", "/hi/phones/under-25000/")):
            key = "phone_guides_and_budget"
        elif path.startswith(("/compare/", "/hi/compare/")):
            key = "comparison_guides"
        elif path.startswith(("/tvs/", "/accessories/", "/hi/tvs/", "/hi/accessories/")):
            key = "tv_and_accessories"
        else:
            key = "other"
        count_by_type[key] += 1
    for path in ("/", "/phones/", "/compare/", "/hi/compare/"):
        if "https://coupon-world.in" + path not in urls:
            raise RuntimeError("Priority discovery URL missing from generated sitemap: " + path)
    robots = (destination / "robots.txt").read_text(encoding="utf-8")
    if ("Allow: /" not in robots or
            "Sitemap: https://coupon-world.in/sitemap.xml" not in robots):
        raise RuntimeError("Public crawler and sitemap declarations are not valid")
    manifest = {
        "schema_version": 1,
        "site": "https://coupon-world.in",
        "generated_utc_date": date.today().isoformat(),
        "sitemap_url": "https://coupon-world.in/sitemap.xml",
        "generated_sitemap_url_count": len(urls),
        "generated_sitemap_categories": count_by_type,
        "priority_urls_verified_in_generated_sitemap": [
            "https://coupon-world.in" + path
            for path in ("/", "/phones/", "/compare/", "/hi/compare/")
        ],
        "google_search_console_status": "NOT_MEASURED",
        "google_indexed_url_count": None,
        "meaning": (
            "Technical sitemap and crawl-readiness report only. This file does "
            "not prove Google indexed, crawled, ranked, or accepted any URL."
        ),
    }
    target = destination / "data/discovery_release_status.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PUBLIC SITEMAP RELEASE:", len(urls), count_by_type, "GSC indexing: NOT_MEASURED")


def _render_recent_phone_sources(destination: Path) -> None:
    """Expose reviewed India model links without generating retail offers."""
    from python.india_recent_eight_import import APPROVED, detail_route

    data = json.loads((ROOT / "data/india_recent_phone_sources.json").read_text(encoding="utf-8"))
    date.fromisoformat(data["checked_on"])  # Validate the source snapshot.
    if data["market"] != "India":
        raise ValueError("recent phone sources must be scoped to India")

    def source_link(url: str, label: str) -> str:
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username is not None:
            raise ValueError(f"invalid phone source: {url}")
        return f'<a class="mobile-research-link" href="{escape(url)}">{escape(label)} ↗</a>'

    # Keep checking the India source data and routes, but don't render their
    # full cards again on the homepage. Dedicated phone pages retain sources.
    names = set()
    for model in data["models"]:
        name = model["name"]
        if not name.strip() or name.casefold() in names:
            raise ValueError(f"missing or repeated phone name: {name}")
        names.add(name.casefold())
        brand, model_id, _ = APPROVED[name]
        route = detail_route(f"{brand}|{model_id}")
        if not (destination / route.lstrip("/") / "index.html").is_file():
            raise ValueError(f"Missing exact detail page for {name}: {route}")
        source_link(model["source"], "Manufacturer page")
        if model.get("store"):
            source_link(model["store"], "Official store listing")
        if model.get("context"):
            source_link(model["context"], "Brand announcement")

    for answer in data["answers"]:
        for source in answer["sources"]:
            source_link(source["url"], source["label"])
    home = destination / "index.html"
    html = home.read_text(encoding="utf-8")
    from scripts.cuelinks_phone_deals import render_phone_deals
    home.write_text(html.replace("<!-- CUELINKS_PHONE_DEALS -->", render_phone_deals()), encoding="utf-8")



def _generate_assistant_category_research(destination: Path) -> None:
    """Publish a small factual subset for the on-site assistant, never internal offers."""
    records = []
    seen = set()
    for source in ("data/india_tv_earbuds_40_catalogue.json", "data/category_research_verified.json"):
        payload = json.loads((ROOT / source).read_text(encoding="utf-8"))
        if payload.get("mode") not in ("DATED_RESEARCH_ONLY_NO_LIVE_OFFERS", "CATEGORY_RESEARCH_ONLY"):
            raise RuntimeError("Assistant category catalogue source is no longer publication-approved")
        for row in payload.get("records", []):
            category = str(row.get("category", ""))
            if category == "accessories" and re.search(r"earbuds?|earphones?|true wireless|\\btws\\b", str(row.get("product_type", "")), re.I):
                category = "earbuds"
            if category not in {"tvs", "earbuds", "accessories"}:
                continue
            brand, model = str(row.get("brand", "")).strip(), str(row.get("model", "")).strip()
            key = (brand.casefold(), model.casefold())
            if not brand or not model or key in seen:
                continue
            source_url = str(row.get("source_url", ""))
            if not source_url.startswith("https://"):
                continue
            # Include only attributed factual specifications. Retain source
            # reliability labels and do not expose any dated merchant quote.
            fields = []
            for spec in row.get("specifications", []):
                if not isinstance(spec, dict):
                    continue
                label, value = str(spec.get("label", "")), str(spec.get("value", ""))
                field_url = str(spec.get("source_url", ""))
                if not (label.strip() and value.strip() and field_url.startswith("https://")):
                    continue
                fields.append({
                    "label": label[:90], "value": value[:250],
                    "source_url": field_url,
                    "evidence": str(spec.get("evidence", "SOURCE_ATTRIBUTED"))[:110],
                })
            if not fields:
                continue
            # Reuse ONLY existing reviewed retailer research URLs. Never
            # convert an exact-model research link into live-stock/buy eligibility.
            links = []
            approved_hosts = {
                "amazon": {"amazon.in", "www.amazon.in"},
                "flipkart": {"flipkart.com", "www.flipkart.com"},
                "croma": {"croma.com", "www.croma.com"},
            }
            for store in ("amazon", "flipkart", "croma"):
                info = (row.get("retailers") or {}).get(store)
                if not isinstance(info, dict):
                    continue
                url = str(info.get("retailer_research_url") or "").strip()
                parsed = urlsplit(url)
                if (parsed.scheme != "https" or parsed.netloc.lower() not in approved_hosts[store]
                        or parsed.username or parsed.password):
                    continue
                scope = str(info.get("link_scope") or "")
                if scope not in {
                    "EXACT_MODEL_LISTING_RESEARCH_NOT_LIVE_OFFER",
                    "EXACT_MODEL_SEARCH_NOT_VERIFIED_SKU_CTA",
                }:
                    continue
                exact = (scope == "EXACT_MODEL_LISTING_RESEARCH_NOT_LIVE_OFFER"
                         and info.get("exact_model_link_verified") is True)
                links.append({
                    "retailer": store, "url": url,
                    "exact_model_link": exact, "affiliate": store == "amazon",
                })
            records.append({
                "category": category, "brand": brand, "model": model,
                "model_code": str(row.get("model_code") or row.get("manufacturer_model_code") or "")[:90],
                "product_type": str(row.get("product_type", ""))[:90],
                "source_url": source_url,
                "source_status": str(row.get("source_status") or row.get("review_status") or "SOURCE_ATTRIBUTED")[:140],
                "reviewed_at": str(row.get("reviewed_at", ""))[:20],
                "specifications": fields[:20],
                "retailer_links": links,
            })
            seen.add(key)
    if not records:
        raise RuntimeError("No attributable category research for assistant")
    target = destination / "data" / "assistant_category_research.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({
        "mode": "PUBLIC_RESEARCH_ASSISTANT_NO_OFFERS", "records": records,
        "notice": "Dated source-attributed research, not independently tested rankings, live offers or availability.",
    }, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


NAMED_CHIPS = {
    "samsung|galaxy s26 ultra": {
        "value": "Snapdragon 8 Elite Gen 5 for Galaxy", "checked_at": "2026-12-30",
        "source_url": "https://news.samsung.com/in/samsung-india-launches-its-most-advanced-ai-phone-the-galaxy-s26-series-pre-order-now-for-exciting-offers"},
    "samsung|galaxy a37 5g": {
        "value": "Samsung Exynos 1480", "checked_at": "2026-12-09",
        "source_url": "https://images.samsung.com/is/content/samsung/assets/global/ir/docs/2026_3Q_Interim_Report.pdf#page=174"},
}


def _generate_research_catalogue(destination: Path) -> None:
    """Write a sanitized discovery index derived from existing research files."""
    from python.mobile_research_catalogue import build_public_catalogue
    from python.mobile_p0_identity import enrich_public_catalogue

    target = destination / "data" / "mobile_research_catalogue.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(enrich_public_catalogue(build_public_catalogue(ROOT), ROOT), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _drop_amazon_amounts(destination: Path) -> int:
    """Keep Amazon links and remove their saved amounts.

    Amazon prices may only be shown live from its own API, which we do not use.
    Every page, list and data file reads this copy, so no old amount can return.
    """
    path = destination / "data" / "retailer_price_observations.json"
    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    removed = 0
    for configuration in (c for rows in payload["models"].values() for c in rows):
        for offer in configuration.get("offers", []):
            if str(offer.get("retailer") or "").casefold() != "amazon":
                continue
            removed += offer.get("price") is not None
            offer["price"] = None
            for point in offer.get("history") or []:
                point["price"] = None
        if str(configuration.get("lowest_observed_retailer") or "").casefold() == "amazon":
            configuration["lowest_observed_retailer"] = None
    path.write_text(json.dumps(payload, ensure_ascii=False) + "\n", encoding="utf-8")
    return removed


def _merge_one_time_phone_observations(destination: Path) -> None:
    path = os.environ.get("CW_OUTSIDE_TOP30_SNAPSHOT")
    if not path or not Path(path).is_file():
        return
    staged = json.loads(Path(path).read_text(encoding="utf-8"))["snapshot"]
    target = destination / "data" / "retailer_price_observations.json"
    current = json.loads(target.read_text(encoding="utf-8-sig"))
    from scripts.refresh_catalogue_today import merge_models
    merge_models(current["models"], staged["models"])
    current["counts"].update(models=len(current["models"]),
                             configurations=sum(map(len, current["models"].values())),
                             retailer_rows=sum(len(c["offers"]) for rows in current["models"].values() for c in rows))
    target.write_text(json.dumps(current, ensure_ascii=False) + "\n", encoding="utf-8")


def _merge_authorized_offer_snapshot(destination: Path) -> None:
    """Expose a sanitized Top-30 price snapshot to the existing public panel.

    The offer store itself is private build input. Only exact retailer URL,
    variant, price, stock and timestamp fields are copied into the already
    allow-listed observation shape. Research-only QuickCommerce rows never
    enter this merge.
    """
    store_path = ROOT / "data" / "retailer_offers.json"
    target_path = destination / "data" / "retailer_price_observations.json"
    if not store_path.is_file() or not target_path.is_file():
        return
    store = json.loads(store_path.read_text(encoding="utf-8-sig"))
    payload = json.loads(target_path.read_text(encoding="utf-8-sig"))
    models = payload.setdefault("models", {})
    added = 0
    for offer in store.get("offers", []) if isinstance(store, dict) else []:
        if not isinstance(offer, dict) or offer.get("source_type") != "quickcommerce_authorized_api":
            continue
        model_key = str(offer.get("model_key") or offer.get("product_id") or "").strip()
        if not model_key:
            continue
        metadata = offer.get("metadata") if isinstance(offer.get("metadata"), dict) else {}
        variant = str(offer.get("variant") or "").strip()
        if not variant:
            continue
        configuration = next(
            (
                item for item in models.setdefault(model_key, [])
                if isinstance(item, dict) and str(item.get("variant") or "").strip() == variant
            ),
            None,
        )
        if configuration is None:
            configuration = {
                "ram_gb": metadata.get("ram_gb"),
                "storage_gb": metadata.get("storage_gb"),
                "color": metadata.get("color") or "Colour not stated",
                "variant": variant,
                "pincode": metadata.get("pincode") or "110001",
                "offers": [],
                "lowest_observed_retailer": None,
                "comparison_scope": "same exact provider-listed configuration; current authorized observation",
                "purchase_eligible": False,
            }
            models[model_key].append(configuration)
        observed = {
            "retailer": str(offer.get("retailer") or "flipkart"),
            "retailer_product_id": str(offer.get("retailer_product_id") or ""),
            "title": str(offer.get("title") or ""),
            "price": offer.get("price"),
            "currency": str(offer.get("currency") or "INR"),
            "availability": str(offer.get("availability") or "unknown"),
            "observed_at": str(offer.get("checked_at") or offer.get("last_checked") or ""),
            "product_url": str(offer.get("product_url") or ""),
            "source": "quickcommerce_authorized_api",
            "history": [{
                "observed_at": str(offer.get("checked_at") or offer.get("last_checked") or ""),
                "price": offer.get("price"),
                "availability": str(offer.get("availability") or "unknown"),
            }],
        }
        offers = configuration.setdefault("offers", [])
        replaced = False
        for index, current in enumerate(offers):
            if isinstance(current, dict) and (
                current.get("retailer") == observed["retailer"]
                and current.get("retailer_product_id") == observed["retailer_product_id"]
            ):
                offers[index] = observed
                replaced = True
                break
        if not replaced:
            offers.append(observed)
            added += 1
        configuration["purchase_eligible"] = any(
            isinstance(item, dict)
            and item.get("availability") == "in_stock"
            and isinstance(item.get("price"), (int, float))
            and item.get("price") > 0
            for item in offers
        )
    payload["authorized_offer_watch"] = {
        "provider": "quickcommerce_authorized_api",
        "refreshed_at_utc": store.get("refreshed_at_utc") if isinstance(store, dict) else None,
        "model_count": store.get("model_count") if isinstance(store, dict) else 0,
        "offer_count": store.get("offer_count") if isinstance(store, dict) else 0,
    }
    payload["counts"] = {
        **(payload.get("counts") if isinstance(payload.get("counts"), dict) else {}),
        "authorized_offer_rows_added": added,
        "authorized_offer_models": sum(
            1 for rows in models.values()
            if any(isinstance(row, dict) and any(
                isinstance(item, dict) and item.get("source") == "quickcommerce_authorized_api"
                for item in row.get("offers", [])
            ) for row in rows if isinstance(row, dict))
        ),
    }
    target_path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def _validate_public_content(output: Path) -> None:
    preview_path = output / "data" / "mobile_research_preview.json"
    preview = json.loads(preview_path.read_text(encoding="utf-8"))
    rows = preview.get("products")
    if preview.get("mode") != "PUBLIC_TECHNICAL_RESEARCH_PREVIEW" or not preview.get("default_enabled"):
        raise RuntimeError("public mobile research preview must remain explicitly enabled and research-only")
    if not isinstance(rows, list) or len(rows) != 10:
        raise RuntimeError("public mobile research preview must contain exactly 10 variants")
    ids = [row.get("canonical_product_id") for row in rows]
    if len(ids) != len(set(ids)) or any(not item for item in ids):
        raise RuntimeError("public mobile research preview contains duplicate or missing canonical IDs")
    for row in rows:
        commerce = row.get("commerce") or {}
        if any(commerce.get(key) not in (None, False, "") for key in ("price", "stock")):
            raise RuntimeError("research preview exposes commerce data")
        if commerce.get("purchase_cta_eligible") or commerce.get("publication_eligible"):
            raise RuntimeError("research preview exposes a commerce CTA")

    catalogue_path = output / "data" / "mobile_research_catalogue.json"
    catalogue = json.loads(catalogue_path.read_text(encoding="utf-8"))
    discovery_rows = catalogue.get("records")
    if catalogue.get("mode") != "PUBLIC_MOBILE_RESEARCH_CATALOGUE" or not isinstance(discovery_rows, list):
        raise RuntimeError("public mobile research catalogue has an invalid mode or record list")
    model_cards = catalogue.get("model_cards")
    if not isinstance(model_cards, list) or len(model_cards) != 232:
        raise RuntimeError("public mobile research catalogue must expose 232 primary model cards")
    if catalogue.get("source_counts", {}).get("visible_model_cards") != len(model_cards):
        raise RuntimeError("public model card count does not match source reconciliation")
    model_keys = [card.get("model_key") for card in model_cards]
    if any(not key for key in model_keys) or len(model_keys) != len(set(model_keys)):
        raise RuntimeError("public mobile research catalogue contains duplicate or missing model card keys")
    required_card_fields = {"brand", "model", "status", "specifications", "missing_specifications", "source_urls", "image_status"}
    for card in model_cards:
        if not required_card_fields <= set(card):
            raise RuntimeError("public model card is missing technical coverage metadata")
        photo = card.get("photo")
        if card["image_status"] == "VERIFIED_MATCH":
            if not photo or not (output / photo["url"].lstrip("/")).is_file():
                raise RuntimeError("approved model photo missing from the public artifact")
        elif card["image_status"] != "PLACEHOLDER" or photo:
            raise RuntimeError("public model card image rights are not explicitly cleared")
        for key, item in (card.get("specifications") or {}).items():
            if not isinstance(item, dict) or not str(item.get("source_url") or "").startswith("https://"):
                raise RuntimeError("public model card contains an unsupported specification source")
        if not isinstance(card.get("missing_specifications"), list):
            raise RuntimeError("public model card missing-specification list is invalid")
    keys = [row.get("record_key") for row in discovery_rows]
    if any(not key for key in keys) or len(keys) != len(set(keys)):
        raise RuntimeError("public mobile research catalogue contains duplicate or missing record keys")
    allowed_statuses = {"OFFICIAL_VERIFIED", "PARTIALLY_VERIFIED", "RESEARCH_ONLY", "NEEDS_VERIFICATION"}
    for row in discovery_rows:
        if row.get("status") not in allowed_statuses:
            raise RuntimeError("public mobile research catalogue contains an unknown evidence status")
        commerce = row.get("commerce") or {}
        if any(commerce.get(key) not in (None, False, "") for key in ("price", "stock")):
            raise RuntimeError("public mobile research catalogue exposes commerce data")
        if commerce.get("purchase_cta_eligible") or commerce.get("publication_eligible"):
            raise RuntimeError("public mobile research catalogue exposes a commerce CTA")
        if row.get("status") == "OFFICIAL_VERIFIED" and not set(("brand", "model", "ram_gb", "storage_gb")) <= set(row.get("verified_fields") or []):
            raise RuntimeError("officially verified discovery row is missing exact variant fields")
    # India identity remains independent from research specifications and stock.
    # No unconfirmed India model or RAM/storage variant becomes a purchase CTA.
    for card in model_cards:
        identity = card.get("india_identity_evidence") or {}
        variants = identity.get("verified_variants") or []
        if identity.get("status") not in {"INDIA_EXACT_VARIANT_DOCUMENTED", "INDIA_IDENTITY_OR_VARIANT_UNCONFIRMED"}:
            raise RuntimeError("Missing strict Indian market identity gate: " + str(card.get("model_key")))
        if bool(variants) != (identity["status"] == "INDIA_EXACT_VARIANT_DOCUMENTED"):
            raise RuntimeError("India status/variant contradiction: " + card["model_key"])
        if identity.get("purchase_eligible") is not False or identity.get("current_stock_verified") is not False or identity.get("current_price_verified") is not False:
            raise RuntimeError("India manufacturer proof was incorrectly promoted to a live retailer offer")
        if len(variants) != len({(v["ram_gb"], v["storage_gb"]) for v in variants}):
            raise RuntimeError("Duplicated India variant for " + card["model_key"])

    card_record_keys = [key for card in model_cards for key in (card.get("discovery_record_keys") or [])]
    if sorted(card_record_keys) != sorted(keys):
        raise RuntimeError("public model cards do not retain each discovery record exactly once")
    preview_ids = [row.get("canonical_product_id") for row in rows]
    card_preview_ids = [key for card in model_cards for key in (card.get("frozen_variant_ids") or [])]
    if sorted(card_preview_ids) != sorted(preview_ids):
        raise RuntimeError("public model cards do not retain each frozen variant exactly once")

    coupons_path = output / "coupons.json"
    coupons = json.loads(coupons_path.read_text(encoding="utf-8"))
    if not isinstance(coupons, list):
        raise RuntimeError("public coupons.json must contain a list")
    approved_hosts = {"amazon.in", "www.amazon.in", "amzn.in", "www.amzn.in", "flipkart.com", "www.flipkart.com", "croma.com", "www.croma.com"}
    for row in coupons:
        if not isinstance(row, dict) or row.get("cta_eligible") is not True:
            continue
        try:
            from urllib.parse import urlparse

            parsed = urlparse(str(row.get("link") or ""))
            price = float(str(row.get("price") or "").replace(",", "").replace("₹", ""))
        except (TypeError, ValueError):
            raise RuntimeError("public CTA row has an invalid price or URL")
        if row.get("active") is not True or price <= 0 or str(row.get("availability") or "").casefold() not in {"in_stock", "in stock", "available", "available_now"}:
            raise RuntimeError("public CTA row is missing active, positive-price and in-stock evidence")
        if parsed.scheme != "https" or parsed.hostname not in approved_hosts:
            raise RuntimeError("public CTA row points to an unapproved retailer host")
        if row.get("identity_verified") is not True and str(row.get("catalog_status") or "").casefold() != "verified":
            raise RuntimeError("public CTA row is missing verified identity evidence")

    for path in output.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".html", ".js", ".json", ".css", ".txt", ".xml", ".svg"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                raise RuntimeError(f"sensitive content pattern found in public artifact: {path.relative_to(output)}")
        if "products" in path.relative_to(output).parts:
            # Product pages must not carry an active CTA beside an
            # unavailable price. Verified offer pages are allowed only
            # through the renderer's explicit offer decision.
            if re.search(r"price-unavailable.*?<a class=\"cta\" href=", text, re.S):
                raise RuntimeError(f"stale active CTA beside unavailable price: {path.relative_to(output)}")


def build(output: Path) -> Path:
    output = output.resolve()
    if output == ROOT or output in ROOT.parents:
        raise ValueError("public artifact output cannot replace the repository")
    source_paths = [ROOT / item for item in PUBLIC_FILES + PUBLIC_SOURCE_DIRECTORIES]
    if any(output == source or source in output.parents for source in source_paths):
        raise ValueError("public artifact output cannot overlap a source path")
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)

    for relative in PUBLIC_FILES + PUBLIC_DATA_FILES:
        _copy_file(relative, output)
    for relative in PUBLIC_DIRECTORIES:
        source = ROOT / relative
        if not source.is_dir():
            raise FileNotFoundError(f"required public directory is missing: {relative}")
        shutil.copytree(source, output / relative)
    hindi_static = ROOT / PUBLIC_HINDI_STATIC_DIRECTORY
    if hindi_static.is_dir():
        shutil.copytree(hindi_static, output / "hi", dirs_exist_ok=True)

    # Fail closed: source history stays intact, but visitors and the public
    # catalogue see only reviewed technical products.
    from python import build_product_pages as legacy_product_pages
    from python.technical_niche_publication import publish_tech_subset
    technical_report = publish_tech_subset(output, legacy_product_pages.load_products())
    print("TECHNICAL-NICHE PUBLICATION:", technical_report)

    _generate_research_catalogue(output)
    from python.phone_graphics_evidence import enrich as enrich_phone_graphics
    from python.phone_spec_completeness_reviews import enrich as enrich_phone_spec_completeness
    graphics_catalogue = output / "data/mobile_research_catalogue.json"
    gpu_feed = json.loads(graphics_catalogue.read_text(encoding="utf-8"))
    # Search, budget lists and guides read this file, so it carries the newest check on file.
    from python.newest_catalogue_price import refresh as refresh_catalogue_prices
    print("Catalogue phones moved to a newer price check:", refresh_catalogue_prices(gpu_feed["model_cards"]))
    for card in gpu_feed["model_cards"]:
        enrich_phone_graphics(card)
        enrich_phone_spec_completeness(card)
        # Samsung's sheet gives only clock speeds here; its own India launch note and filing name the chip.
        if chip := NAMED_CHIPS.get(card["model_key"]):
            clock = card["specifications"].get("chipset", {})
            card["specifications"]["cpu_clock"] = {**clock, "label": "CPU clock"}
            card["specifications"]["chipset"] = {**clock, "label": "Chipset", **chip}
        # Samsung India's product page lists 6000 mAh; an older launch note said 5000.
        # One phone must not show two capacities, so the product page wins.
        if card["model_key"].startswith("samsung|galaxy m17e"):
            card["specifications"].pop("battery_and_charging", None)
    graphics_catalogue.write_text(json.dumps(gpu_feed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _merge_authorized_offer_snapshot(output)
    _merge_one_time_phone_observations(output)
    print("Saved Amazon amounts left out:", _drop_amazon_amounts(output))
    from scripts.brand_store_price_reviews import publish as publish_brand_store_reviews
    publish_brand_store_reviews(output)
    _generate_assistant_category_research(output)
    # Add the eight missing market-source models as a separate research lane;
    # never mutate the frozen 232-model catalogue or quality ranking.
    from python.india_missing_eight_pages import publish_eight
    publish_eight(output)
    # Source-only additions: public research search, never commercial catalogue.
    from python.india_recent_eight_import import publish_recent
    publish_recent(output)
    # Apply existing reviewed media permissions independently of SKU/price eligibility.
    from python.mobile_research_catalogue import _load_model_photos
    for filename in ("india_sales_eight_research", "india_recent_manufacturer_research"):
        target = output / "data" / (filename + ".json")
        feed = json.loads(target.read_text(encoding="utf-8"))
        photos = _load_model_photos(ROOT, feed["model_cards"], intake=True)
        for card in feed["model_cards"]:
            if card["model_key"] in photos:
                card["reviewed_model_photo"] = photos[card["model_key"]]
                card["photo_rights_status"] = "CLEARED_LICENSED_MODEL_PHOTOGRAPH"
        target.write_text(json.dumps(feed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _render_recent_phone_sources(output)

    # Product pages are generated from the same fail-closed renderer used
    # for local review. Never copy stale HTML from the source checkout.
    _generate_product_pages(output)
    _assert_retired_product_routes_absent(output)

    from python.phone_guides import render_phone_guides
    render_phone_guides(output)

    # Publish only an editorially selected subset of the same source-linked
    # mobile research catalogue. No ranking, new engines or offers are added.
    from python.phone_research_pages import render_phone_research_pages
    render_phone_research_pages(output)

    # Hindi pages reuse exactly the same curated English guide/model sources;
    # category budget pages stay noindex until strict ranked evidence exists.
    from python.phone_hindi_pages import build as render_hindi_phone_pages
    render_hindi_phone_pages(output)

    # One topic gets a bespoke, data-led page in both languages (lab runtimes
    # joined with maker battery specs); it replaces the generic template.
    from python.battery_runtime_guide import render as render_battery_runtime_guide
    render_battery_runtime_guide(output)

    # Extend the same evidence-first static publication path to both adjacent
    # categories. Research pages do not change core recommendation/offer gates.
    from python.category_research_pages import publish_category_research_pages
    publish_category_research_pages(output)

    # Publish the expanded 50-model TV research catalogue with AI illustrations
    # and retailer research links. This remains a research catalogue: no live
    # stock or lowest-price claim is admitted by this route.
    from python.tv_50_live_page import build as publish_tv_50_catalogue
    publish_tv_50_catalogue(output)

    # Add the dated TV/earbud research routes after the 50-TV hub is rendered,
    # so indexable Luxone pages remain linked from the final TV hub.
    from python.tv_earbuds_workbook_pages import publish_workbook_catalogue
    publish_workbook_catalogue(output)

    from python.tv_size_calculator import publish as publish_tv_size_calculator
    publish_tv_size_calculator(output)

    from python.tv_guide_pages import publish as publish_tv_guide
    publish_tv_guide(output)

    # Add source-supported Q3 India market-demand research from the same
    # reviewed public Pages path. The 232-phone core remains unchanged.
    from python.india_sales_priority_pages import publish_sales_priority
    publish_sales_priority(output)

    # Use historical demand only to prioritize source-backed editorial coverage.
    from python.search_demand_pages import link_existing_hindi_demand_specs, publish_search_demand
    publish_search_demand(output)

    # Reuse the approved model publication gate: two bilingual Top30 research hubs,
    # no thin unverified model SEO pages, new scores, offers or ranking engine.
    from python.search_demand_pages import publish_top30_research_hubs
    publish_top30_research_hubs(output)

    # Publish the reviewed long-tail smartphone intent pages. These pages use
    # OEM-linked model evidence and keep dated/reference prices separate from
    # live stock claims, so keyword coverage does not create thin duplicates.
    from python.long_tail_mobile_pages import publish as publish_long_tail_mobile_pages
    publish_long_tail_mobile_pages(output)

    # Dated, OEM-linked under-₹15,000 India shortlist and detail pages.
    # This is a research lane; it does not promote unverified stock to a live offer.
    from python.under_15000_current_pages import publish as publish_under_15000
    publish_under_15000(output)
    from python.oppo_a6x_mobile_layout import apply as polish_oppo_a6x_mobile
    polish_oppo_a6x_mobile(output)

    # Add a source-only listing audit; the frozen model and retailer registries
    # stay untouched, and the existing public search overlays duplicate IDs.
    from python.india_18_budget_phone_audit import publish as publish_eighteen_audit
    publish_eighteen_audit(output)

    from scripts.daily_phone_prices import publish as publish_daily_phone_prices
    publish_daily_phone_prices(output, os.environ.get("CW_DAILY_PRICE_SNAPSHOT"))

    # Consolidate repeated/unsupported landing-page batches into reviewed guides.
    # Smartphone buying guide with the 3-step phone checker (also linked from the homepage).
    from python.smartphone_buying_guide import publish_buying_guide
    publish_buying_guide(output)
    from python.publication_policy import apply_policy
    apply_policy(output)

    # Publish only reviewed, source-backed question answers after cleanup. The
    # publisher groups 1,000 historical wordings into semantic questions and
    # adds only the approved answer routes to the sitemap.
    from python.mobile_query_answers import publish_answers
    publish_answers(output)
    # One place that lists every researched phone (and the assistant's name -> page map).
    from python.x500_iphone_comparison import publish as publish_x500_iphone_comparison
    publish_x500_iphone_comparison(output)
    from python.new_phone_intake import publish as publish_new_phones
    print("New phones from the intake file:", publish_new_phones(output))
    from python.new_gadget_intake import publish as publish_new_gadgets
    print("New TVs and accessories from the intake file:", publish_new_gadgets(output))
    from python.phone_fact_pages import publish_pages as publish_fact_pages, reserve_data_page
    print("Phone pages from complete specifications:", publish_fact_pages(output))
    reserve_data_page(output)
    from python.iqoo_buyer_pages import publish as publish_iqoo_comparison
    print("iQOO 15 vs OnePlus 15 comparison pages:", publish_iqoo_comparison(output))
    from python.charger_box_page import reserve as reserve_charger_page
    reserve_charger_page(output)
    from python.price_moves_page import reserve as reserve_price_page
    reserve_price_page(output)
    from python.phone_repository import publish_repository
    publish_repository(output)
    # Search results use the same "one phone, one entry" list as /phones/all/.
    from python.phone_repository import mark_same_phones
    print("Store rows folded into their phone:", mark_same_phones(output))
    link_existing_hindi_demand_specs(output)
    _render_verified_homepage_counts(output)

    # Publish the exact, source-linked flagship pages requested for the current
    # vivo X500 Pro vs iPhone 18 Pro comparison. Keep this before sitemap and
    # internal-link reconciliation so the routes are audited like every other
    # public page.
    from python.coupon_world_audit13 import add_hub_links
    add_hub_links(output)

    from python.phone_box_protection import publish as publish_phone_buyer_extras
    buyer_extras = publish_phone_buyer_extras(output)
    print("Phone buyer extras:", len(buyer_extras["pages"]), "detail pages;",
          len(buyer_extras["box_pages"]), "with sourced box notes;",
          len(buyer_extras["rated_pages"]), "with source-backed IP ratings;",
          len(buyer_extras["archive_entries"]), "catalogue-only cards with evidence")

    from python.product_launch_prices import publish_launch_prices
    print("Source-verified India launch prices: updated", publish_launch_prices(output), "pages")

    from python.product_store_offer_notes import publish_details_and_expiry
    publish_details_and_expiry(output)

    # The source sitemap still lists historical catalogue URLs. Keep those
    # pages online, but do not encourage indexing without current offer proof.
    _prune_unverified_product_sitemap_entries(output)
    # GSC "Discovered - not indexed" focus: noindex duplicate/thin routes
    # before reconcile drops them from the sitemap; then hold /hi/ leaves.
    from python import india_sales_rank
    print("India sales rank notes:", len(india_sales_rank.apply(output)))
    from python import browse_more
    print("Keep-browsing blocks on phone pages:", browse_more.apply(output))
    print("Keep-reading blocks on guides and answers:", browse_more.apply_guides(output))
    from python import crawl_focus
    focused = crawl_focus.apply_noindex(output)
    print("Crawl focus: noindex,follow on", len(focused), "duplicate/thin routes")
    # The checked-in source sitemap is historical. Remove only nonindexable,
    # redirecting, alternate-canonical or missing URLs in the built artifact.
    from scripts.sitemap_canonical_audit import reconcile
    sitemap_report = reconcile(output)
    print("Crawl focus: held", crawl_focus.trim_sitemap(output), "/hi/ pages out of the sitemap")
    report_path = output / "data/sitemap_integrity_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(sitemap_report, indent=2) + "\n", encoding="utf-8")
    print("Generated sitemap cleanup:", sitemap_report["retained"], "retained,", sitemap_report["removed"], "stale removed")
    # Attach only current, exact-model Cuelinks offers to existing pages;
    # canonical URLs and deliberately held noindex pages remain unchanged.
    from scripts.cuelinks_model_offers import publish_model_offers
    publish_model_offers(output)

    from python.budget_answers_front import publish as publish_budget_answers
    print("Research shortlist coverage:", publish_budget_answers(output))
    from python import price_consistency
    print("Budget cards pointing to a newer check on the same page:", price_consistency.apply(output))
    _write_discovery_release_manifest(output)

    # Homepage entry block: source-checked phones by budget and TVs by size.
    from python.homepage_picks import inject as inject_homepage_picks
    inject_homepage_picks(output)
    home_file = output / "index.html"
    home_html = home_file.read_text(encoding="utf-8")
    if "data-cw-bank-expiry=" in home_html and "/assets/expire-bank-offers.js" not in home_html:
        home_file.write_text(home_html.replace("</head>", '<script defer src="/assets/expire-bank-offers.js"></script></head>', 1), encoding="utf-8")

    from python.phone_final_pilot import apply as apply_phone_final_pilot
    apply_phone_final_pilot(output)

    from python.affiliate_links import tag_public_artifact
    tag_public_artifact(output)

    # Measure whether a Googlebot-like HTML-link crawl can discover pages.
    # Sitemap visibility is not indexing; never claim GSC success here.
    from scripts.internal_link_audit import audit as audit_internal_links, verify_priority
    link_report = audit_internal_links(output)
    verify_priority(link_report)
    target = output / "data/internal_link_discovery_report.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(link_report, indent=2) + "\n", encoding="utf-8")
    print("STATIC HTML LINK DISCOVERY:", link_report["sitemap_urls_reachable_from_home"],
          "/", link_report["sitemap_indexable_url_count"], "sitemap URLs reachable;",
          link_report["sitemap_urls_without_homepage_link_path"], "unlinked")

    leaked = []
    for path in output.rglob("*"):
        parts = path.relative_to(output).parts
        if path.name in FORBIDDEN_NAMES or any(part in FORBIDDEN_NAMES for part in parts):
            leaked.append(str(path.relative_to(output)))
    if leaked:
        raise RuntimeError("forbidden files entered public artifact: " + ", ".join(leaked))
    # One lightweight shared stylesheet keeps the generated guides, model pages,
    # TV/audio research and price watch aligned with the homepage branding.
    for page in output.rglob("*.html"):
        if page == output / "index.html":
            continue
        markup = page.read_text(encoding="utf-8")
        if "</head>" in markup and re.search(r"<body\b", markup):
            markup = markup.replace("</head>", '<link rel="stylesheet" href="/assets/cw-site-theme.css?v=20261223"></head>', 1)
            markup = re.sub(r"<body\b", '<body data-cw-theme="navy-mint"', markup, count=1)
            page.write_text(markup, encoding="utf-8")
    # Site-wide search / AI-search baseline (OG image, titles, descriptions, JSON-LD, llms.txt).
    from python.seo_polish import polish as seo_polish
    seo_polish(output)
    # One privacy-controlled GA4 tag for all public content pages.
    from python.pilot_analytics import inject as inject_pilot_analytics
    print("GA4-ready public content pages:", inject_pilot_analytics(output))
    from python.search_link_hygiene import rewrite_research_links
    rewritten_search_links = 0
    for page in output.rglob("*.html"):
        updated, count = rewrite_research_links(page.read_text(encoding="utf-8"))
        if count:
            page.write_text(updated, encoding="utf-8")
            rewritten_search_links += count
    print("Shareable phone search links:", rewritten_search_links, "use in-page fragments")
    from python.owner_photo_pages import inject as inject_owner_photos
    print("Owner in-store photos placed on pages:", inject_owner_photos(output))
    from python.footer_disclaimer import inject as inject_disclaimer
    print("Footer disclaimer added to pages:", inject_disclaimer(output))
    from python.indexed_route_prices import publish_indexed_price_references
    print("Indexed recommendation price references:", publish_indexed_price_references(output), "pages")
    from python.priority_price_front import publish as publish_priority_price_front
    print("Priority prices surfaced:", len(publish_priority_price_front(output)), "pages")
    # One menu, one phone list, no duplicate or dead-end page.
    from python.site_flow import publish as publish_site_flow
    print("Site flow:", publish_site_flow(output))
    _write_discovery_release_manifest(output)
    # Last, so the assistant repeats exactly what the finished pages say.
    from python.assistant_knowledge import publish as publish_assistant_knowledge
    print("Assistant knowledge:", publish_assistant_knowledge(output))
    from python.phone_fact_pages import finish as finish_phone_pages
    print("Phone pages measured against each other:", finish_phone_pages(output))
    from python.indexed_tops import publish as publish_indexed_tops
    print("Indexed hubs that answer first:", publish_indexed_tops(output))
    from python.winnable_pages import publish as publish_winnable_pages
    print("Narrow buyer questions:", publish_winnable_pages(output))
    from python.unread_answers import publish as publish_unread_answers
    print("Answers Google has not opened yet:", publish_unread_answers(output))
    from python.a37_buyer_page import publish as publish_a37
    publish_a37(output)
    # Answers Search Console's "not indexed" reasons; needs the finished pages.
    from python.index_focus import publish as publish_index_focus
    print("Index focus:", publish_index_focus(output))
    _write_discovery_release_manifest(output)
    # Dated exact-PDP display does not change recommendation/rank inputs.
    from python.phone_detail_prices import publish_direct_rechecks
    from python.priority_price_front import CSS as front_price_css
    print("Exact detail price rechecks:", len(publish_direct_rechecks(output, front_price_css)))
    from python.search_questions import publish as publish_search_questions
    print("Buyer questions answered:", publish_search_questions(output))
    from python.query_sections import publish as publish_query_sections
    print("Search questions answered on indexed pages:", publish_query_sections(output))
    from python.main_pages import publish as publish_main_pages
    print("Main hub pages that answer first:", publish_main_pages(output))
    from python.hub_questions import publish as publish_hub_questions
    print("Searched questions answered on the hubs:", publish_hub_questions(output))
    from python.under_25k_5g import fold as fold_older_research
    for path, hindi in ((output / "answers/5g-mobile-under-25000/index.html", False), (output / "hi/answers/5g-mobile-under-25000/index.html", True)):
        path.write_text(fold_older_research(path.read_text("utf-8"), hindi), "utf-8")
    from python.phone_page_consistency import publish as publish_phone_consistency
    print("Phone pages with contradicting lines corrected:", publish_phone_consistency(output))
    # Last: the same short, tap-to-open layout on every phone page.
    from python.compact_phone_pages import publish as publish_compact_phones
    print("Phone pages in the compact layout:", publish_compact_phones(output))
    # Every TV page, English and Hindi, gets the same boxes and a link to every other TV.
    from python.tv_buyer_boxes import publish as publish_tv_boxes
    print("TV pages in the box layout:", publish_tv_boxes(output))
    # The homepage in the same tap-to-open boxes, once all its parts are final.
    from python.home_boxes import publish as publish_home_boxes
    print("Homepage boxes:", publish_home_boxes(output))
    from python.main_pages import publish_hindi_home
    print("Hindi homepage budget table:", publish_hindi_home(output))
    from python.hub_questions import publish_hindi_home as publish_hindi_questions
    print("Searched questions on the Hindi homepage:", publish_hindi_questions(output))
    from python.page_tidy import publish as tidy_pages
    print("Pages tidied:", tidy_pages(output))
    from python.plain_words import publish as publish_plain_words
    print("Pages with plainer words:", publish_plain_words(output))
    from scripts.guide_daily import publish as publish_guide_watch
    publish_guide_watch(output)
    # Weak duplicates forward, thin repeats go, and every indexable page opens with an answer.
    from python.retired_pages import publish as publish_retired_pages
    print("Weak pages forwarded:", publish_retired_pages(output))
    from python.page_slimming import publish as publish_page_slimming
    print("Repeated lines and page size:", publish_page_slimming(output))
    from python.answer_first import publish as publish_answers_first
    print("Direct answers near the top:", publish_answers_first(output))
    from python.phone_answers import publish as publish_phone_answers
    print("Phone pages that answer buyers first:", publish_phone_answers(output))
    from python.ten_pages import publish as publish_ten_pages
    print("Ten pages to lift first:", publish_ten_pages(output))
    from python.unread_answers_design import publish_indexed_boxes
    print("New indexed buyer pages in boxes:", publish_indexed_boxes(output))
    # The guide pages in the same tap-to-open boxes as the TV pages.
    from python.box_pages import publish as publish_box_pages
    print("Guide pages in boxes:", publish_box_pages(output))
    from python.hub_questions import add_ask_forms
    print("Buyer pages with a question box:", add_ask_forms(output))
    from python.assistant_knowledge import refresh_guides
    print("Assistant FAQs on finished pages:", refresh_guides(output))
    _write_discovery_release_manifest(output)
    _validate_public_content(output)
    return output


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(f"public artifact ready: {build(args.output)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

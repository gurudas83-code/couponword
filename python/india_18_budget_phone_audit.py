"""Publish the 5 December India audit on the existing under-₹15k research lane."""
from __future__ import annotations

from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from python.under_15000_current_pages import DATA as CURRENT_SHORTLIST, SITE, esc, page
from scripts.sitemap_canonical_audit import PageMetadata

SOURCE = Path(__file__).resolve().parents[1] / "data" / "india_18_budget_phone_audit.json"
AUDIT_FEED = "india_18_budget_phone_research"
HUB = "/phones/under-15000/"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
LABELS = {
    "chipset": "Processor", "display": "Display", "memory": "India memory and storage",
    "rear_camera_description": "Cameras", "battery_and_charging": "Battery and charging",
    "os_and_updates": "Software and stated support", "connectivity": "Connectivity and audio",
    "build_and_sensors": "Build and sensors",
}
BUCKETS = (
    ("verified_in_budget", "Verified in-budget checkout"),
    ("delivery_signal", "Under ₹15,000 listed with a delivery or stock signal"),
    ("pin_pending", "Under ₹15,000 listed; exact checkout or PIN pending"),
    ("over_budget", "Observed listing above ₹15,000"),
    ("unavailable", "Out of stock or listing unresolved"),
)
UNAVAILABLE = re.compile(r"out of stock|notify me|unresolved", re.I)
DELIVERY = {"Delivery shown", "Limited stock displayed"}
H1 = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.I | re.S)

# Composite rows can include both shared hardware and an India-only or
# seller-reported detail. Do not attribute those details to the global/site
# marketing family page. The first link is emitted in the search feed; all
# applicable links appear on each detailed technical row.
SOURCE_LABELS = {
    "manufacturer": "Primary model / launch evidence",
    "listing": "Exact retailer or OEM store listing",
    "secondary_listing": "Alternate listing or SKU",
    "launch_source": "India launch coverage",
    "reporting": "Corroborating specification source",
}
SKU_AUDITED = {
    "poco-m7-5g": {
        **dict.fromkeys(LABELS, ("listing", "manufacturer", "reporting")),
        "os_and_updates": ("reporting", "manufacturer"),
    },
    "lava-virat-v1-5g": {
        **dict.fromkeys(LABELS, ("listing", "launch_source")),
        "display": ("launch_source", "manufacturer", "listing"),
        "chipset": ("launch_source", "manufacturer"),
        "battery_and_charging": ("listing", "launch_source", "reporting"),
        "build_and_sensors": ("listing", "reporting"),
    },
    "poco-m7-pro-5g": {
        "memory": ("listing", "manufacturer"),
        "battery_and_charging": ("manufacturer", "listing"),
        "os_and_updates": ("reporting", "manufacturer"),
        "connectivity": ("manufacturer", "reporting"),
    },
    "poco-x6-neo-5g": {
        "display": ("manufacturer", "listing"),
        "memory": ("manufacturer", "listing"),
        "build_and_sensors": ("listing", "manufacturer"),
    },
    "infinix-note-40x-5g": {
        "memory": ("listing", "launch_source"),
        "rear_camera_description": ("listing", "launch_source"),
        "battery_and_charging": ("listing", "launch_source"),
        "build_and_sensors": ("listing", "secondary_listing"),
    },
    "tecno-pova-curve-5g": {
        "display": ("manufacturer", "reporting", "launch_source"),
        "rear_camera_description": ("launch_source", "manufacturer"),
    },
    "samsung-galaxy-a16-5g": {
        "chipset": ("launch_source", "manufacturer"),
        "memory": ("manufacturer", "secondary_listing", "listing"),
    },
    "moto-g34-5g": {"os_and_updates": ("reporting", "listing", "manufacturer")},
}



def load_audit() -> dict:
    return json.loads(SOURCE.read_text(encoding="utf-8"))


def bucket(model: dict) -> str:
    price = model["observed_inr"]
    if not price or UNAVAILABLE.search(model["availability"]):
        return "unavailable"
    if price > 15000:
        return "over_budget"
    # No current snapshot is promoted to a live guarantee. This is an
    # observation-only editorial intake, not a retailer or recommendation API.
    # Any authenticated checkout strategy belongs in the existing price engine.
    return "delivery_signal" if model["availability"] in DELIVERY else "pin_pending"


def _https(value: str) -> bool:
    try:
        url = urlsplit(value)
        return url.scheme == "https" and bool(url.hostname) and not url.username and not url.password
    except (ValueError, TypeError):
        return False


def validate_audit(audit: dict) -> None:
    date.fromisoformat(audit["date_ist"])
    models = audit["models"]
    if len(models) != 18 or any(len({m[k] for m in models}) != 18 for k in ("slug", "model_key", "name")):
        raise ValueError("Expected 18 distinct audited phone identities")
    for model in models:
        if not (re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", model["slug"])
                and re.fullmatch(r"[a-z0-9]+\|[a-z0-9 ]+", model["model_key"])
                and model["highlight"] and model["name"] and model["exact_variant"]
                and set(LABELS) == set(model["specifications"])
                and all(isinstance(v, str) and v for v in model["specifications"].values())
                and _https(model["manufacturer"]) and _https(model["listing"])
                and model["checkout_pin_verified"] is False):
            raise ValueError("Invalid audit evidence: " + model["name"])
        for link in ("launch_source", "secondary_listing", "reporting"):
            if model[link] and not _https(model[link]):
                raise ValueError("Invalid audit source URL")
        price = model["observed_inr"]
        if price is not None and (type(price) is not int or price <= 0):
            raise ValueError("Invalid observed reference price")


def _normalize(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", label.lower()).strip()


def _reusable_route(output: Path, model: dict, existing: dict[str, list[str]]) -> str | None:
    key = model["model_key"].replace("|", "-").replace(" ", "-")
    for route in list(dict.fromkeys(existing.get(model["model_key"], []) + [
        "/phones/" + model["slug"] + "/", "/phones/" + key + "/",
        "/phones/new-india-mobiles/" + model["slug"] + "/", HUB + model["slug"] + "/",
    ])):
        if not re.fullmatch(r"/phones/(?:[a-z0-9-]+/){1,2}", route):
            continue
        path = output / route.strip("/") / "index.html"
        if not path.is_file():
            continue
        markup = path.read_text(encoding="utf-8")
        info = PageMetadata()
        info.feed(markup)
        title = H1.search(markup)
        source_route = route in existing.get(model["model_key"], [])
        if (info.canonicals == [SITE + route] and not info.redirect and "</main>" in markup
                and title and (source_route or _normalize(re.sub(r"<[^>]*>", "", title.group(1))).startswith(
                    _normalize(model["name"]) + " ")
                    or (title and _normalize(title.group(1)) == _normalize(model["name"])))):
            return route
    return None


def _link(url: str, label: str) -> str:
    return (
        f'<a href="{esc(url)}" rel="nofollow noopener" target="_blank">{esc(label)} ↗</a>'
        if url else ""
    )


def _spec_sources(model: dict, key: str) -> list[tuple[str, str]]:
    labels = SKU_AUDITED.get(model["slug"], {}).get(key, ("manufacturer",))
    # Explicit audit qualifiers take precedence over a broad model page.
    value = model["specifications"].get(key, "")
    if re.search(r"per retailer|retailer lists|adapter listed|charger listed|in box", value, re.I):
        labels = tuple(dict.fromkeys(("listing", *labels)))
    if re.search(r"launch coverage|reported at launch", value, re.I):
        labels = tuple(dict.fromkeys(("launch_source", "reporting", *labels)))
    seen = set()
    links = []
    for label in labels:
        url = model.get(label)
        if url and url not in seen:
            links.append((url, SOURCE_LABELS[label]))
            seen.add(url)
    return links or [(model["manufacturer"], SOURCE_LABELS["manufacturer"])]


def _reference(model: dict) -> str:
    price = model["observed_inr"]
    return f"₹{price:,} observed listing (not a checkout quote)" if price else "No reliable exact-variant listing price"


def _detail(model: dict, checked: str) -> str:
    sources = [
        _link(model["manufacturer"], "Primary model/specification evidence"),
        _link(model["launch_source"], "India launch or first-sale source"),
        _link(model["listing"], "Exact listing source"),
        _link(model["secondary_listing"], "Alternate listing to compare"),
        _link(model["reporting"], "Supporting cross-check"),
    ]
    specs = "".join(
        f'<tr><th scope="row">{esc(LABELS[key])}</th><td>{esc(model["specifications"][key])}</td>'
        f'<td>{" · ".join(_link(url, label) for url, label in _spec_sources(model, key))}</td></tr>'
        for key in LABELS
    )
    return (
        '<section id="india-phone-evidence-audit"><h2>India evidence check</h2>'
        f'<p><strong>Standout feature:</strong> {esc(model["highlight"])} '
        + _link(model["manufacturer"], "Model source") + "</p>"
        f'<p><strong>Checked observation:</strong> {esc(_reference(model))} · {esc(checked)} IST</p>'
        f'<p><strong>Listing variant:</strong> {esc(model["exact_variant"])} · '
        f'<strong>Availability evidence:</strong> {esc(model["availability"])}</p>'
        f'<p>{esc(model["listing_notes"])} No checkout PIN was verified in this audit.</p>'
        f'<p><strong>India launch:</strong> {esc(model["launch_date"])} · '
        f'<strong>First sale:</strong> {esc(model["sale_date"])} · '
        f'<strong>Historical launch price:</strong> {esc(model["historical_launch_price"])}</p>'
        '<p>Technical rows link to the relevant model, launch or exact-SKU evidence. '
        'Some rows combine sources; retail-listed and regional details are not necessarily manufacturer-confirmed.</p>'
        f'<div style="overflow:auto"><table><caption>Documented hardware and software</caption>'
        '<thead><tr><th>Specification</th><th>India audit finding</th><th>Supporting evidence</th></tr></thead>'
        f'<tbody>{specs}</tbody></table></div>'
        f'<p><strong>Maker and India distribution:</strong> {esc(model["maker_and_distribution"])}</p>'
        '<p>Manufacturer claims are not independent tests. Retailer observations, launch offers, '
        'bank benefits and checkout prices are separate.</p><ul>'
        + "".join("<li>" + link + "</li>" for link in sources if link) + "</ul>"
        f'<p><a href="{HUB}#india-eighteen-audit">See the other audited India models ↗</a></p></section>'
    )


def _feed_card(model: dict, route: str, checked: str) -> dict:
    maker_url = model["manufacturer"]
    source_urls = list(dict.fromkeys(url for url in (maker_url, model["launch_source"],
                            model["listing"], model["secondary_listing"], model["reporting"]) if url))
    spec = {key: {"value": value, "source_url": _spec_sources(model, key)[0][0],
                  "evidence": "SOURCE_ATTRIBUTED"}
            for key, value in model["specifications"].items()}
    spec["standout_feature"] = {"value": model["highlight"], "source_url": maker_url, "evidence": "SOURCE_ATTRIBUTED"}
    model_key = model["model_key"]
    return {
        "model_key": model_key, "model": model["name"], "brand": model["brand"],
        "audit_display_name": model["name"], "source_audit_overlay": True,
        "status": "RESEARCH_ONLY", "status_reason": "Reviewed model evidence; not a live retailer quote or verified checkout.",
        "manufacturer_page": maker_url, "india_launch_date": model["launch_date"],
        "source_urls": source_urls, "specifications": spec,
        "missing_specifications": [], "image_status": "PLACEHOLDER", "photo": None,
        "discovery_record_keys": ["budget-audit|" + model_key],
        "verified_retailer_links": [], "frozen_variant_ids": [], "verified_india_variants": [],
        "detail_url": route, "audit_checked_on": checked,
        "purchase_eligible": False, "current_stock_verified": False, "current_price_verified": False,
    }


def _source_routes(output: Path, existing_models: list[dict]) -> dict[str, list[str]]:
    located: dict[str, list[str]] = {}
    for model in existing_models:
        specific = model.get("detail_url")
        if specific:
            located.setdefault(model["model_key"], []).append(specific)
    # The curated static routes do not store detail_url in the frozen feed.
    from python.phone_research_pages import slug_for
    for model in existing_models:
        route = "/phones/" + slug_for(model) + "/"
        if (output / route.strip("/") / "index.html").is_file():
            located.setdefault(model["model_key"], []).append(route)
    return located


def publish(output: Path) -> dict:
    audit = load_audit()
    validate_audit(audit)
    checked = audit["date_ist"]
    models = audit["models"]
    data = output / "data"
    original = []
    for name in ("mobile_research_catalogue", "india_sales_eight_research", "india_recent_manufacturer_research"):
        original.extend(json.loads((data / f"{name}.json").read_text(encoding="utf-8"))["model_cards"])
    known = {card["model_key"] for card in original}
    existing = _source_routes(output, original)
    previous_slugs = {row["route"] for row in json.loads(CURRENT_SHORTLIST.read_text(encoding="utf-8"))["models"]}
    feed, records, published, groups = [], [], [], {group_id: [] for group_id, _ in BUCKETS}
    route_by_model = {}
    for model in models:
        slug = model["slug"]
        route = _reusable_route(output, model, existing)
        detail = _detail(model, checked)
        if route:
            path = output / route.strip("/") / "index.html"
            prior = path.read_text(encoding="utf-8")
            if 'id="india-phone-evidence-audit"' in prior:
                raise RuntimeError("Duplicate phone audit section")
            path.write_text(prior.replace("</main>", detail + "</main>", 1), encoding="utf-8")
        else:
            if slug in previous_slugs:
                raise RuntimeError("Unable to safely reuse existing shortlist route: " + slug)
            route = HUB + slug + "/"
            path = output / route.strip("/") / "index.html"
            if path.exists():
                raise RuntimeError("Unable to safely reuse audited model route: " + route)
            path.parent.mkdir(parents=True, exist_ok=True)
            body = (
                f'<p><a href="/">Home</a> / <a href="{HUB}#india-eighteen-audit">India phone audit</a></p>'
                f'<h1>{esc(model["name"])} — complete specifications and price check</h1>' + detail
            )
            path.write_text(page(model["name"] + " India specifications and listing check",
                                 "Manufacturer sources, exact variant listing observations and India specifications for " + model["name"],
                                 route, body), encoding="utf-8")
            published.append(route)
        route_by_model[model["model_key"]] = route
        key = bucket(model)
        groups[key].append(
            f'<article data-audit-state="{key}"><h4><a href="{route}">{esc(model["name"])}</a></h4>'
            f'<p><strong>Standout feature:</strong> {esc(model["highlight"])}</p>'
            f'<p>{esc(_reference(model))} · {esc(model["exact_variant"])} · {esc(model["availability"])}</p></article>'
        )
        card = _feed_card(model, route, checked)
        feed.append(card)
        records.append({"record_key": card["discovery_record_keys"][0], "status": "RESEARCH_ONLY",
                        "ram_gb": None, "storage_gb": None, "variant_text": "Exact checkout not verified",
                        "source_urls": card["source_urls"], "commerce": {"price": None, "stock": None,
                        "purchase_cta_eligible": False, "publication_eligible": False}})

    if len(set(route_by_model.values())) != len(models):
        raise RuntimeError("Two audited models resolved to the same detail route")
    hub = output / HUB.strip("/") / "index.html"
    markup = hub.read_text(encoding="utf-8")
    if "</main>" not in markup or 'id="india-eighteen-audit"' in markup:
        raise RuntimeError("Unexpected phone hub markup")
    block = (
        '<section id="india-eighteen-audit"><h2>18 additional India phone listing checks</h2>'
        f'<p>Checked {checked} IST. This audit is separate from the editorial shortlist above. '
        'No under-₹15,000 checkout PIN was verified. The figures are observed listing references, '
        'not current-buy promises; delivery may change with variant, seller and PIN.</p>'
        + "".join(
            f'<h3>{heading} ({len(groups[group_id])})</h3><div class="grid">' +
            ("".join(groups[group_id]) or "<p>None confirmed in this audit.</p>") + "</div>"
            for group_id, heading in BUCKETS
        ) + "</section>"
    )
    shortlist_count = len(previous_slugs)
    markup = markup.replace(f"Compare all {shortlist_count} phones side by side",
                            f"Compare the {shortlist_count} original shortlist phones side by side")
    hub.write_text(markup.replace("</main>", block + "</main>", 1), encoding="utf-8")

    sitemap = output / "sitemap.xml"
    tree = ET.parse(sitemap)
    urls = {node.text for node in tree.getroot().iter("{" + NS + "}loc")}
    for route in published:
        if SITE + route in urls:
            raise RuntimeError("Audit detail duplicates a sitemap URL")
        entry = ET.SubElement(tree.getroot(), "{" + NS + "}url")
        ET.SubElement(entry, "{" + NS + "}loc").text = SITE + route
    ET.register_namespace("", NS)
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)

    export = {"mode": "AUDITED_INDIA_PHONE_MODELS_RESEARCH_ONLY", "checked_on": checked,
              "model_cards": feed, "records": records}
    (data / (AUDIT_FEED + ".json")).write_text(json.dumps(export, ensure_ascii=False, indent=2) + "\n",
                                               encoding="utf-8")
    result = {"audited_models": len(feed), "new_catalogue_ids": sum(c["model_key"] not in known for c in feed),
              "reused_catalogue_ids": sum(c["model_key"] in known for c in feed),
              "new_model_pages": len(published), "reused_model_pages": len(feed) - len(published),
              "buckets": dict(Counter(bucket(model) for model in models))}
    print("INDIA 18-MODEL RESEARCH AUDIT:", json.dumps(result))
    return result

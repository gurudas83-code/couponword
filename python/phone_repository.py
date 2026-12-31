"""One India phone repository: every researched phone on one page, grouped by brand.

Reads the phone feeds already written to the build (data/*.json), so it always
lists exactly the phones the site publishes elsewhere. For each phone it shows
documented key specs, a dated price only where one is recorded, and a link to
the phone's own page when one exists. It also writes data/phone_directory.json,
which the research assistant uses to link a named phone to its entry.
"""
from __future__ import annotations

from python.owner_phone_photos import load as owner_photos, owner_assets

import html
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

SITE = "https://coupon-world.in"
ROUTE = "/phones/all/"
FEEDS = (
    "mobile_research_catalogue.json",
    "india_18_budget_phone_research.json",
    "india_recent_manufacturer_research.json",
    "india_sales_eight_research.json",
)
BRAND_DISPLAY = {"lava": "Lava", "samsung": "Samsung", "iqoo": "iQOO", "poco": "POCO", "oppo": "OPPO",
                 "cmf": "CMF", "hmd": "HMD", "realme": "realme", "vivo": "vivo", "tecno": "Tecno",
                 "xiaomi/redmi": "Redmi", "xiaomi redmi": "Redmi", "karbonn": "Karbonn", "infinix": "Infinix"}


# Store rows that name a colour or memory size, or drop "5G", for a phone already
# listed. Each was matched on chipset, screen, battery and camera. Phones that
# really differ (Lava Bold N2 and Bold N2 5G, for example) are not here.
SAME_PHONE = {
    "Apple iPhone 15 256GB": "Apple iPhone 15",
    "Apple iPhone 15 512GB": "Apple iPhone 15",
    "Apple iPhone 15 Plus 256GB": "Apple iPhone 15 Plus",
    "Apple iPhone 16e 256GB": "Apple iPhone 16e",
    "Apple iPhone 17e 512GB": "Apple iPhone 17e",
    "Infinix Note 50X": "Infinix Note 50X 5G",
    "Infinix Smart 8 128GB": "Infinix Smart 8",
    "Karbonn Rebel 4G": "Karbonn Rebel",
    "Lava Yuva 5G 128GB": "Lava Yuva 5G",
    "OnePlus 15R 16GB 512GB": "OnePlus 15R",
    "OPPO A3X 128GB": "OPPO A3X",
    "OPPO K13 Turbo": "OPPO K13 Turbo 5G",
    "POCO M7 Pro": "POCO M7 Pro 5G",
    "POCO X7 Pro": "POCO X7 Pro 5G",
    "realme C61 6GB RAM": "realme C61",
    "realme narzo 100 Lite 5G Frost": "realme narzo 100 Lite 5G",
    "realme narzo 100 Lite 5G Thunder": "realme narzo 100 Lite 5G",
    "realme NARZO 100x 5G Midnight": "realme narzo 100x 5G",
    "realme narzo 80 Lite 4G See": "realme narzo 80 Lite 4G",
    "realme P4R 5G Smartphone": "realme P4R 5G",
    "Redmi Note 15": "Redmi Note 15 5G",
    "Samsung Galaxy A06 5G Light": "Samsung Galaxy A06 5G",
    "Samsung Galaxy F06 5G Bahama": "Samsung Galaxy F06 5G",
    "Samsung Galaxy F36 5G Violet": "Samsung Galaxy F36 5G",
    "Samsung Galaxy M04 128GB": "Samsung Galaxy M04",
    "Samsung Galaxy M17 5G Mobile Moonlight": "Samsung Galaxy M17 5G",
    "Samsung Galaxy M17 5G Mobile Sapphire": "Samsung Galaxy M17 5G",
    "Samsung Galaxy M36 5G Mobile Velvet": "Samsung Galaxy M36 5G",
    "Samsung Galaxy S24 5G": "Samsung Galaxy S24",
    "vivo T4x": "vivo T4x 5G",
    "vivo T5 Pro": "vivo T5 Pro 5G",
    "vivo T5x": "vivo T5x 5G",
}
# Phones with their own page here but no row in the feeds above.
UNDER_15000 = Path(__file__).resolve().parents[1] / "data/under_15000_current_research.json"
STANDALONE = (
    ("vivo X500 Pro", "vivo", "/phones/vivo-x500-pro/", [
        ("Processor", "MediaTek Dimensity 9600 Pro"), ("Display", "6.36 inch, 144 Hz"),
        ("Battery", "6,510 mAh"), ("Main camera", "50 MP"), ("Network", "5G")]),
    ("Apple iPhone 18 Pro", "Apple", "/phones/iphone-18-pro/", []),
)


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).replace("+", " plus ").casefold()).strip("-")


def brand_name(card: dict) -> str:
    raw = str(card.get("brand") or "").strip()
    return BRAND_DISPLAY.get(raw.casefold(), raw[:1].upper() + raw[1:] if raw.islower() else raw)


def phone_name(card: dict) -> str:
    if card.get("audit_display_name"):
        return str(card["audit_display_name"])
    brand, model = brand_name(card), str(card.get("model") or "")
    return model if model.casefold().startswith(brand.casefold() + " ") else f"{brand} {model}".strip()


def _value(card: dict, *keys) -> str:
    specs = card.get("specifications") or {}
    for key in keys:
        item = specs.get(key)
        value = item.get("value") if isinstance(item, dict) else item
        if value not in (None, "", [], {}):
            return str(value)
    return ""


def key_specs(card: dict) -> list[tuple[str, str]]:
    """Up to four recorded headline facts, as written in the feed."""
    out = []
    chip = _value(card, "chipset")
    if chip:
        first = re.split(r"[,;]", chip)[0].strip().rstrip(".")
        # Some maker pages give only a clock speed; do not present it as a chip name.
        out.append(("Processor speed" if re.fullmatch(r"[\d. ]+GHz", first) else "Processor", first))
    size = _value(card, "display_inches", "display_size_description")
    refresh = _value(card, "display_refresh_max_hz")
    if not size:
        match = re.search(r"\d+(?:\.\d+)?\s*(?:-?\s*inch|″|\")", _value(card, "display_type_description", "display"), re.I)
        size = match.group(0) if match else ""
    if size:
        size = f"{size} inch" if re.fullmatch(r"\d+(?:\.\d+)?", size) else size
        hz = f"{refresh} Hz" if re.fullmatch(r"\d+", refresh) else refresh
        out.append(("Display", f"{size}{', ' + hz if hz else ''}"))
    battery = _value(card, "battery_mah_typical", "battery_capacity_description")
    if not battery:
        match = re.search(r"\d[\d,]*\s*mAh", _value(card, "battery_and_charging"), re.I)
        battery = match.group(0) if match else ""
    if battery:
        out.append(("Battery", f"{battery} mAh" if re.fullmatch(r"\d+", battery) else battery))
    camera = _value(card, "rear_main_mp")
    if not camera:
        match = re.search(r"\d+(?:\.\d+)?\s*MP", _value(card, "rear_camera_system", "rear_camera_description"), re.I)
        camera = match.group(0) if match else ""
    if camera:
        out.append(("Main camera", f"{camera} MP" if re.fullmatch(r"\d+(?:\.\d+)?", camera) else camera))
    network = _value(card, "network_support")
    if network and re.search(r"\b5G\b", network) and not re.search(
            r"not 5G|no (?:mobile )?5G|5G (?:is )?not supported|4G only", network, re.I):
        out.append(("Network", "5G"))
    elif network:
        out.append(("Network", "4G"))
    return [(label, re.sub(r"\s+", " ", value)[:60]) for label, value in out]


def mark_same_phones(destination: Path) -> int:
    """Tell the browser search which feed rows repeat a phone already listed."""
    marked = 0
    for name in FEEDS:
        path = destination / "data" / name
        if not path.is_file():
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        changed = 0
        for card in (payload.get("model_cards") or []) + (payload.get("current_review_cards") or []):
            canonical = SAME_PHONE.get(phone_name(card))
            if canonical:
                card["canonical_name"] = canonical
                changed += 1
        if changed:
            path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            marked += changed
    return marked


def _own_pages(destination: Path) -> list[dict]:
    """Published phone pages that the feeds do not carry, so none is left out."""
    from python.new_phone_intake import rows as new_phone_rows
    rows = list(STANDALONE) + new_phone_rows()
    for model in json.loads(UNDER_15000.read_text(encoding="utf-8"))["models"]:
        name = re.sub(r"^moto g", "Moto G", model["name"]).replace("power", "Power")
        specs = model.get("specs") or {}
        facts = [("Processor", re.split(r"[,;]", specs.get("Chipset") or "")[0].strip())]
        for label, field, pattern in (("Display", "Display", r"\d+(?:\.\d+)?\s*-?\s*inch"),
                                      ("Battery", "Battery", r"\d[\d,]*\s*mAh"),
                                      ("Main camera", "Rear camera", r"\d+\s*MP")):
            found = re.search(pattern, specs.get(field) or "", re.I)
            facts.append((label, found.group(0) if found else ""))
        rows.append((name, name.split()[0] if not name.startswith("Moto ") else "Motorola",
                     f'/phones/under-15000/{model["route"]}/', [x for x in facts if x[1]]))
    out = []
    for name, brand, url, specs in rows:
        if not (destination / url.strip("/") / "index.html").is_file():
            raise RuntimeError("phone page missing for the repository: " + url)
        out.append({"model_key": "page|" + slug(name), "name": name, "brand": brand, "anchor": slug(name),
                    "url": url, "specs": specs, "price": None, "price_checked": "", "retailer": "", "version": ""})
    return out


def collect(destination: Path) -> list[dict]:
    phones: dict[str, dict] = {}
    for name in FEEDS:
        path = destination / "data" / name
        if not path.is_file():
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        for card in (payload.get("model_cards") or []) + (payload.get("current_review_cards") or []):
            key = card.get("model_key")
            if not key:
                continue
            if key in phones and phones[key].get("detail_url") and not card.get("detail_url"):
                continue
            phones[key] = card
    out = []
    for key, card in phones.items():
        name = phone_name(card)
        url = card.get("detail_url")
        if not url:
            guess = "/phones/" + slug(f'{card.get("brand")} {card.get("model")}') + "/"
            for guess in (guess, f"/phones/{slug(SAME_PHONE.get(name, name))}/"):
                if (destination / guess.strip("/") / "index.html").is_file():
                    url = guess
                    break
        ref = card.get("research_budget_reference") or {}
        price = ref.get("reference_price_inr")
        checked = re.search(r"\d{4}-\d{2}-\d{2}", str(ref.get("checked_at") or ""))
        out.append({"model_key": key, "name": name, "brand": brand_name(card), "anchor": slug(name),
                    "url": url, "specs": key_specs(card),
                    "price": price if isinstance(price, (int, float)) and price > 0 else None,
                    "price_checked": checked.group(0) if checked else "",
                    "retailer": ref.get("retailer") or "",
                    "version": f'{ref["ram_gb"]} GB RAM / {ref["storage_gb"]} GB' if ref.get("ram_gb") and ref.get("storage_gb") else ""})
    out += _own_pages(destination)
    # One phone, one entry: variants and repeated identities join the same row,
    # and every old key and #link keeps pointing to it.
    merged: dict[str, dict] = {}
    for phone in out:
        anchors = [phone["anchor"]]
        name = SAME_PHONE.get(phone["name"], phone["name"])
        phone = dict(phone, name=name, anchor=slug(name))
        name_key = re.sub(r"\s+", " ", name.casefold())
        best = merged.get(name_key)
        if best is None:
            merged[name_key] = dict(phone, keys=[phone["model_key"]], anchors=anchors)
            continue
        keys, anchors = best["keys"] + [phone["model_key"]], best["anchors"] + anchors
        rank = lambda p: (bool(p["url"]), len(p["specs"]), bool(p["price"]))
        first, other = (phone, best) if rank(phone) > rank(best) else (best, phone)
        have = {label for label, _ in first["specs"]}
        first = dict(first, name=best["name"], anchor=best["anchor"], keys=keys, anchors=anchors,
                     specs=first["specs"] + [x for x in other["specs"] if x[0] not in have])
        if not first["price"]:
            first.update({k: other[k] for k in ("price", "price_checked", "retailer", "version")})
        merged[name_key] = first
    out = list(merged.values())
    out.sort(key=lambda p: (p["brand"].casefold(), p["name"].casefold()))
    return out


# Publication is permissioned per asset, not by OEM domain. This image is
# listed in Google's Image Library, whose publication condition is its credit.
PRESS_PHOTOS = {
    "google|pixel 8a": {
        "asset": "/assets/phone-photos/google-pixel-8a-oem.webp",
        "alt": "Angled front view of the Google Pixel 8a in Obsidian",
        "source": "https://blog.google/image-library/",
        "credit": "Source: Google.",
        "size": 600,
    },
}


def _press_photo(model_key: str) -> str:
    photo = PRESS_PHOTOS.get(model_key)
    if not photo:
        return ""
    return (
        f'<figure class="repo-press-photo" style="margin:.25rem 0">'
        f'<img src="{esc(photo["asset"])}" alt="{esc(photo["alt"])}" '
        f'width="{photo["size"]}" height="{photo["size"]}" loading="lazy" decoding="async" '
        f'style="display:block;width:min(100%,10rem);height:auto">'
        f'<figcaption>Official product image. <a href="{esc(photo["source"])}">'
        f'{esc(photo["credit"])}</a></figcaption></figure>'
    )


# Match Coupon World's photos by exact model. Keep the official Pixel asset separate.
OWNER_CARD_PHOTOS = owner_assets()
OWNER_PHOTO_DETAIL_LINKS = {
    "oppo|reno16 5g": ("/phones/india-market-demand-q3-2026/oppo-reno16-5g/", "View this phone’s model page"),
    "realme|c83 5g": ("/phones/realme-c83-5g/", "View this phone’s model page"),
}


def _owner_card_photo(phone: dict) -> str:
    for key in phone["keys"]:
        if photo := OWNER_CARD_PHOTOS.get(key):
            asset, width, height = photo
            row = owner_photos()[key]
            alt, credit = phone["name"], "© Coupon World"
            if row.get("in_store", True):
                alt, credit = "In-store photo of " + alt, "In-store photo by Coupon World."
            detail = OWNER_PHOTO_DETAIL_LINKS.get(key)
            link = f' <a href="{esc(detail[0])}">{esc(detail[1])}</a>' if detail else ""
            if row.get("closeups") and phone.get("url"):
                link = f' · <a href="{esc(phone["url"])}#phone-photos">All photos</a>'
            return (
                '<figure class="repo-owner-photo" style="margin:.25rem 0">'
                f'<img src="/assets/phone-photos/{esc(asset)}" alt="{esc(alt)}" '
                f'width="{width}" height="{height}" loading="lazy" decoding="async" '
                'style="display:block;width:min(100%,10rem);height:auto">'
                f'<figcaption>{credit}{link}</figcaption></figure>'
            )
    return ""


def page(phones: list[dict]) -> str:
    brands: dict[str, list[dict]] = {}
    for phone in phones:
        brands.setdefault(phone["brand"], []).append(phone)
    nav = "".join(f'<a href="#brand-{slug(b)}">{esc(b)} <small>{len(p)}</small></a>' for b, p in brands.items())
    from python.product_store_offer_notes import notes_html
    from python.product_launch_prices import catalogue_snippet
    sections = []
    for brand, items in brands.items():
        rows = []
        for p in items:
            facts = "".join(f"<li><span>{esc(l)}</span> {esc(v)}</li>" for l, v in p["specs"]) or \
                "<li>Specifications are being checked against the maker's page</li>"
            price = (f'<p class="repo-price">₹{p["price"]:,.0f} seen at {esc(p["retailer"])} on {esc(p["price_checked"])} '
                     f'<small>({p["version"] + "; " if p["version"] else ""}dated, not today\'s price)</small></p>') if p["price"] else ""
            from python.phone_public_price_checks import CHECKED, SOLD_OUT, listing_price, sold_line, sold_out_on
            if p["price_checked"] <= CHECKED:
                for key in p["keys"]:
                    if verified_listing := listing_price(key, catalogue=True):
                        price = verified_listing
                        break
            gone = next((key for key in p["keys"] if key in SOLD_OUT), "")
            if gone and (not price or p["price_checked"] <= sold_out_on(gone)):
                price = sold_line(gone)
            title = f'<a href="{esc(p["url"])}">{esc(p["name"])}</a>' if p["url"] else esc(p["name"])
            more = (f'<a class="repo-open" href="{esc(p["url"])}">Full specifications →</a>' if p["url"] else
                    f'<a class="repo-open" href="/?q={esc(re.sub(" ", "+", p["name"]))}#mobileResearchSearch">Open in phone search →</a>')
            old = "".join(f'<span id="{esc(a)}"></span>' for a in sorted(set(p["anchors"]) - {p["anchor"]}))
            rows.append(f'<article class="repo-phone" id="{esc(p["anchor"])}" data-name="{esc(p["name"].casefold())}">'
                        f'{old}<h3>{title}</h3>{_press_photo(p["model_key"])}{_owner_card_photo(p)}<ul class="repo-facts">{facts}</ul>{price}{notes_html("phone", p["anchor"])}{catalogue_snippet(p["anchor"])}{more}</article>')
        sections.append(f'<section class="repo-brand" id="brand-{slug(brand)}"><h2>{esc(brand)} '
                        f'<small>{len(items)} {"phone" if len(items) == 1 else "phones"}</small></h2><div class="repo-grid">{"".join(rows)}</div></section>')
    with_page = sum(1 for p in phones if p["url"])
    body = (
        '<p class="repo-crumb"><a href="/">Home</a> / <a href="/phones/">Phones</a> / All phones</p>'
        f'<h1>India phone repository: all {len(phones)} phones</h1>'
        f'<p class="repo-lead">Every phone Coupon World has researched, in one place, grouped by brand. '
        f'{with_page} phones have their own full specification page; the rest open in the phone search. '
        'Specifications come from the maker’s pages. A price is shown only where we recorded one, with its store and date.</p>'
        '<nav class="repo-shortcuts" aria-label="Shortlists"><a href="/seo/top-30-phone-research-india.html">Top 30 phones list</a>'
        '<a href="/phones/under-25000/">Phones under ₹25,000</a><a href="/phones/under-15000/">Phones under ₹15,000</a>'
        '<a href="/compare/">Compare phones</a><a href="/answers/">Phone questions answered</a></nav>'
        '<label class="repo-search">Find a phone <input id="repo-query" type="search" placeholder="Galaxy A56, Redmi Note 14, iPhone 17" '
        'autocomplete="off"></label><p id="repo-count" class="repo-count" aria-live="polite"></p>'
        f'<nav class="repo-brands" aria-label="Brands">{nav}</nav>{"".join(sections)}'
        '<p class="repo-note">This list is alphabetical by brand and model. It is not a ranking or a sales chart. <a href="/phones/open-data/">Download this list as CSV or JSON</a>.</p>'
    )
    schema = {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"India phone repository: all {len(phones)} phones",
              "url": SITE + ROUTE, "inLanguage": "en-IN",
              "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                  {"@type": "ListItem", "position": 2, "name": "Phones", "item": SITE + "/phones/"},
                  {"@type": "ListItem", "position": 3, "name": "All phones", "item": SITE + ROUTE}]}}
    title = f"All {len(phones)} phones in India: specs by brand"
    description = (f"Coupon World's India phone repository: {len(phones)} phones grouped by brand, with processor, display, "
                   "battery and camera from the maker, and a link to each phone's full specifications.")
    return f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | Coupon World</title><meta name="description" content="{esc(description)}">
<meta name="robots" content="index,follow,max-snippet:-1"><link rel="canonical" href="{SITE + ROUTE}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Coupon World"><meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{SITE + ROUTE}">
<link rel="stylesheet" href="/assets/phone-guides.css?v=compact-catalogue-20261205">
<link rel="stylesheet" href="/assets/phone-repository.css?v=20261207">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False).replace("<", "\\u003c")}</script>
<script defer src="/assets/pilot-analytics.js?v=site-20261206" data-cw-ga-id="G-921WL91ZGW"></script></head>
<body><header><nav aria-label="Main navigation"><a href="/">Coupon World</a><a href="/phones/all/" aria-current="page">All phones</a>
<a href="/seo/top-30-phone-research-india.html">Top 30</a><a href="/phones/">Phone guides</a><a href="/compare/">Compare</a><a href="/answers/">Questions</a></nav></header>
<main id="main" class="repo">{body}</main>
<footer><p>Editorial research from manufacturer sources. No hands-on testing or live price is claimed. As an Amazon Associate I earn from qualifying purchases.</p></footer>
<script>(function(){{var q=document.getElementById("repo-query"),c=document.getElementById("repo-count");if(!q)return;
var cards=[].slice.call(document.querySelectorAll(".repo-phone")),secs=[].slice.call(document.querySelectorAll(".repo-brand"));
function run(){{var t=q.value.trim().toLowerCase().replace(/\\s+/g," "),n=0;cards.forEach(function(a){{var m=!t||a.getAttribute("data-name").indexOf(t)>=0||a.textContent.toLowerCase().indexOf(t)>=0;a.hidden=!m;if(m)n++;}});
secs.forEach(function(s){{s.hidden=!s.querySelector(".repo-phone:not([hidden])");}});c.textContent=t?n+" phones match":"";}}
q.addEventListener("input",run);}})();</script></body></html>'''


CSS = """.repo{max-width:1180px;margin:0 auto;padding:1.25rem}
.repo h1{font-size:clamp(1.7rem,4vw,2.6rem);margin:.4rem 0}
.repo-lead{max-width:760px;line-height:1.7}
.repo-crumb{font-size:.9rem}
.repo-shortcuts,.repo-brands{display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0}
.repo .repo-shortcuts a{padding:.5rem .85rem;border-radius:8px;background:#123b63;color:#fff;text-decoration:none;font-weight:600}
.repo-brands{position:sticky;top:0;z-index:2;background:#fff;padding:.5rem 0;border-bottom:1px solid #e2e8f0}
.repo-brands a{padding:.35rem .7rem;border:1px solid #c8d4df;border-radius:999px;text-decoration:none;font-size:.88rem}
.repo-brands small{color:#5b6b78}
.repo-search{display:flex;flex-direction:column;gap:.35rem;font-weight:600;max-width:520px;margin-top:1rem}
.repo-search input{min-height:44px;padding:.5rem .75rem;border:1px solid #b8c6d4;border-radius:8px;font-size:1rem}
.repo-count{min-height:1.2em;color:#155d4b;font-weight:600}
.repo-brand{margin-top:2rem;scroll-margin-top:70px}
.repo-brand h2 small{font-size:.9rem;color:#5b6b78;font-weight:400}
.repo-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
.repo article.repo-phone{margin:0;max-width:none;width:auto;box-shadow:none}
.repo-phone{border:1px solid #e2e8f0;border-radius:12px;padding:12px 14px;background:#fff;display:flex;flex-direction:column;gap:6px;scroll-margin-top:70px}
.repo-phone:target{outline:3px solid #1d6fb8}
.repo-phone h3{font-size:1.02rem;margin:0}
.repo-facts{list-style:none;margin:0;padding:0;font-size:.88rem;line-height:1.55}
.repo-facts span{color:#5b6b78;display:inline-block;min-width:92px}
.repo-price{font-size:.85rem;margin:0;color:#1f6b3a}
.repo-price small{color:#5b6b78}
.repo-gone{font-size:.85rem;line-height:1.5;margin:0;color:#5b4636}
.repo-open{margin-top:auto;font-weight:600;font-size:.9rem}
.repo-note{margin-top:2rem;color:#5b6b78}
"""


def publish_repository(destination: Path) -> dict:
    phones = collect(destination)
    target = destination / ROUTE.strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page(phones), encoding="utf-8")
    (destination / "assets").mkdir(exist_ok=True)
    (destination / "assets" / "phone-repository.css").write_text(CSS, encoding="utf-8")
    directory = {key: {"name": p["name"], "brand": p["brand"], "url": p["url"] or ROUTE + "#" + p["anchor"]}
                 for p in phones for key in p["keys"]}
    (destination / "data" / "phone_directory.json").write_text(
        json.dumps({"route": ROUTE, "count": len(phones), "with_specs": sum(bool(p["specs"]) for p in phones), "phones": directory}, ensure_ascii=False) + "\n", encoding="utf-8")
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    sitemap = destination / "sitemap.xml"
    tree = ET.parse(sitemap)
    root = tree.getroot()
    if SITE + ROUTE not in {n.text for n in root.iter(f"{{{ns}}}loc")}:
        node = ET.SubElement(root, f"{{{ns}}}url")
        ET.SubElement(node, f"{{{ns}}}loc").text = SITE + ROUTE
        tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    _link_from_hubs(destination, len(phones))
    print(f"Phone repository: {len(phones)} phones on {ROUTE}; {sum(1 for p in phones if p['url'])} with their own page")
    return {"count": len(phones)}


def _link_from_hubs(destination: Path, count: int) -> None:
    """Make the repository reachable from the homepage, the phone hub and the Top 30 list."""
    banner = (f'<p class="repo-link-banner"><a href="{ROUTE}"><strong>All {count} phones in one place →</strong></a> '
              'Every phone we have researched, grouped by brand.</p>')
    for rel, marker in (("phones/index.html", "</h1>"), ("seo/top-30-phone-research-india.html", "</h1>")):
        path = destination / rel
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            if ROUTE not in text.split(marker, 1)[-1][:600] and marker in text:
                path.write_text(text.replace(marker, marker + banner, 1), encoding="utf-8")
    home = destination / "index.html"
    if home.is_file():
        text = home.read_text(encoding="utf-8")
        # The early build validates existing links before the repository exists.
        # Upgrade the one static home link only after the repository is built.
        marker = 'href="/phones/" data-home-repository-link'
        if text.count(marker) != 1:
            raise RuntimeError("homepage phone-repository link marker moved")
        home.write_text(text.replace(marker, f'href="{ROUTE}"', 1), encoding="utf-8")

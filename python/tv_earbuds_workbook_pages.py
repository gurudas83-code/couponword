#!/usr/bin/env python3
"""Publish the 20-TV / 20-earbuds workbook as dated, evidence-labelled research.

This is a projection into the existing static Pages artifact, NOT another
shopping engine. No live offer, availability, SKU identity or performance
ranking can be inferred from an editorial workbook or retailer search URL.
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from python.product_artwork import EARBUD_ART as EARBUD_THUMB_ART, GENERIC_CAPTION, artwork_figure
from python.category_research_pages import esc, doc, schema, section_name, SITE

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "india_tv_earbuds_40_catalogue.json"
SPEC_REVIEW = ROOT / "data" / "earbuds_spec_review.json"
OEM_AUDIT = ROOT / "data" / "earbuds_oem_audit_20261205.json"
ROUTES = {
    "tvs": ("india-20", "22 TVs to research in India", "Televisions"),
    "accessories": ("earbuds-20", "20 wireless earbuds to research in India", "Earbuds"),
}
HOSTS = {"amazon": ("amazon.in", "amzn.in"),
         "flipkart": ("flipkart.com",), "croma": ("croma.com",)}

OBSERVATION_ASSETS = '<link rel="stylesheet" href="/assets/retailer-observations.css?v=shopper-ux-20261118">' \
    '<script defer src="/assets/retailer-observations.js?v=shopper-ux-20261118"></script>'

def observation_control(item):
    return '<div class="api-price-observations"><button type="button" data-price-observations="' + \
        esc(item["id"]) + '" aria-expanded="false">View saved price &amp; stock checks</button>' \
        '<div data-api-price-panel hidden aria-live="polite"></div></div>'

def clean_url(url):
    return str(url or "").strip()

def load_catalogue():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    if data.get("mode") != "DATED_RESEARCH_ONLY_NO_LIVE_OFFERS":
        raise ValueError("Untrusted workbook catalogue mode")
    items = data.get("records", [])
    if len(items) != 42 or len({x.get("id") for x in items}) != 42:
        raise ValueError("Exactly 42 unique records required")
    if sum(x.get("category") == "tvs" for x in items) != 22 or \
       sum(x.get("category") == "accessories" for x in items) != 20:
        raise ValueError("Expected 22 TVs and 20 accessories")
    for x in items:
        if x.get("product_status") != "RESEARCH_ONLY" or x.get("purchase_cta_eligible") is not False or \
           x.get("performance_ranking_eligible") is not False or x.get("price_ranking_weight") != 0:
            raise ValueError("Research product promoted into commerce or ranking")
        if not x.get("brand") or not x.get("model") or not x.get("evidence_caveat"):
            raise ValueError("Missing research identity or limitations")
        specs = x.get("specifications")
        if not isinstance(specs, list):
            raise ValueError("Invalid specifications")
        for spec in specs:
            if not spec.get("label") or not spec.get("value"):
                raise ValueError("Blank specification field")
        for store, info in x.get("retailers", {}).items():
            if store not in HOSTS or info.get("live_offer") is not False or info.get("checkout_eligible") is not False:
                raise ValueError("Unapproved merchant admission")
            url = clean_url(info.get("retailer_research_url"))
            parsed = urlsplit(url)
            if parsed.scheme != "https" or not any(
                parsed.hostname == host or (parsed.hostname or "").endswith("." + host)
                for host in HOSTS[store]
            ):
                raise ValueError("Invalid retailer research URL: " + store)
            price = info.get("price_inr")
            if price is not None:
                if isinstance(price, bool) or not isinstance(price, (int, float)) or price <= 0:
                    raise ValueError("Invalid dated retailer reference")
                if not info.get("checked_at") or not info.get("observation_source_url"):
                    raise ValueError("Unsubstantiated dated price reference")
    # Refresh only the previously matched exact listing and same variant.
    rechecks = json.loads(SOURCE.with_name("earbud_flipkart_price_rechecks.json").read_text(encoding="utf-8"))
    for item in items:
        if item.get("category") != "accessories" or not (check := rechecks.get(item["id"])):
            continue
        offer = item["retailers"]["flipkart"]
        if (check["store"] != "flipkart" or offer["retailer_research_url"] != check["source"]
                or not offer.get("exact_model_link_verified") or not offer.get("price_variant")
                or type(check["price_inr"]) is not int or check["price_inr"] <= 0):
            raise ValueError("Earbud recheck must match the existing variant and retailer")
        if check["checked_on"] >= offer["checked_at"]:
            offer.update(price_inr=check["price_inr"], checked_at=check["checked_on"],
                         observation_source_url=check["source"], link_audit_date=check["checked_on"])
    apply_spec_review(items)
    apply_latest_oem_audit(items)
    return data


def apply_spec_review(items):
    """Overlay the 30 Nov 2026 one-by-one earbud spec review: each field keeps its source and source type."""
    review = json.loads(SPEC_REVIEW.read_text(encoding="utf-8"))
    checked = review["checked"]
    def tagged(spec, item):
        url = clean_url(spec.get("source_url")) or clean_url(item.get("source_url"))
        if urlsplit(url).scheme != "https" or not spec.get("label") or not str(spec.get("value") or "").strip():
            raise ValueError("Spec review field without a source")
        return {"label": spec["label"], "value": spec["value"], "source_url": url,
                "source_type": spec["source_type"], "evidence": "SPEC_REVIEW_" + checked}
    for item in items:
        if item.get("category") != "accessories":
            continue
        key = item["id"]
        item["spec_checked"] = checked
        if key in review["reviews"]:
            row = review["reviews"][key]
            item["source_url"] = row["source_url"]
            item["source_grade"] = row["source_grade"]
            item["evidence_caveat"] = row.get("caveat", item["evidence_caveat"])
            item["buyer_use_case"] = row.get("use", item["buyer_use_case"])
            item["specifications"] = [tagged(spec, item) for spec in row["specs"]]
            continue
        specs = [spec for spec in item["specifications"] if spec["label"] not in review.get("remove", {}).get(key, [])]
        for extra in review.get("additions", {}).get(key, []):
            specs = [spec for spec in specs if spec["label"] != extra["label"]] + [tagged(extra, item)]
        for spec in specs:
            spec.setdefault("source_type", "Manufacturer page" if item["source_grade"].startswith("Manufacturer") else "Retailer or press listing")
        item["specifications"] = specs

def apply_latest_oem_audit(items):
    """Publish only source-linked fresh facts as the basis for each full dossier."""
    audit = json.loads(OEM_AUDIT.read_text(encoding="utf-8"))
    checked = audit["checked"]
    if date.fromisoformat(checked) > date.today():
        raise ValueError("Future earbuds audit")
    rows = audit["records"]
    by_id = {row["id"]: row for row in rows}
    want = {item["id"] for item in items if item["category"] == "accessories"}
    if set(by_id) != want or len(rows) != len(want):
        raise ValueError("Every catalogue earbud needs one exact audit row")
    def source_type(url):
        host = (urlsplit(url).hostname or "").lower()
        if host.endswith(("aliexpress-media.com", "tatacroma.com")):
            return "Manufacturer manual (retailer-hosted)"
        if host.endswith("abt.com"):
            return "Manufacturer spec sheet (US, dealer-hosted)"
        if host.endswith("youtube.com"):
            return "Official brand announcement (video)"
        if "/ru/" in url or "/id/" in url or "checkout-us.nothing.tech" in host:
            return "Manufacturer (regional source)"
        if host.endswith("fonearena.com"):
            return "Press launch report"
        if host == "nothing.community":
            return "Brand community launch post"
        return "Manufacturer source"

    for item in items:
        if item["category"] != "accessories":
            continue
        row = by_id[item["id"]]
        if not row.get("standout") or not row.get("caution") or urlsplit(row["source"]).scheme != "https":
            raise ValueError(f"Missing exact source or buyer notes for {item['id']}")
        specs = []
        seen = set()
        for fact in row["facts"]:
            label, value, source = fact["label"], fact["value"], fact["source"]
            key = label.casefold()
            if not label.strip() or not value.strip() or key in seen or urlsplit(source).scheme != "https":
                raise ValueError(f"Missing or repeated audit evidence for {item['id']}: {label}")
            seen.add(key)
            fact_checked = fact.get("checked_on", checked)
            if not date.fromisoformat(checked) <= date.fromisoformat(fact_checked) <= date.today():
                raise ValueError(f"Invalid fact date for {item['id']}: {label}")
            specs.append({"label":label,"value":value,"source_url":source,"source_type":source_type(source),
                          "evidence":"OEM_AUDIT_"+fact_checked})
        # The later audit read maker pages only. Keep the earlier one-by-one facts
        # (store or launch report, each with its own source) that it did not cover.
        have = {_spec_key(spec) for spec in specs}
        specs += [spec for spec in item["specifications"] if str(spec.get("evidence", "")).startswith("SPEC_REVIEW_")
                  and spec["label"].casefold() in TILE_KEYS and _spec_key(spec) not in have]
        # Introduce stronger facts without changing the indexing tier of pre-existing stubs.
        item["prior_indexable"] = earbud_indexable(item)
        item.update(spec_checked=checked, latest_audit=row, specifications=specs, source_url=row["source"],
                    source_grade="Manufacturer / model evidence", evidence_caveat=row["caution"],
                    buyer_use_case=row["standout"])


def model_route(item):
    category = item["category"]
    folder = ROUTES[category][0]
    return "/" + category + "/" + folder + "/" + item["id"].lower() + "/"

def list_route(category):
    return "/" + category + "/" + ROUTES[category][0] + "/"

def research_specifications(item):
    # The quote is dated, not an official maker specification. Keep separate.
    return item["specifications"]

def retailer_link(info, retailer, category):
    exact = info.get("exact_model_link_verified") is True
    if category == "tvs" and not exact:
        return '<span class="cw-link-unverified" aria-label="Exact product link not verified">Exact product link unavailable</span>'
    label = ("Verified product on " if exact else "Search model on ") + retailer.title()
    return '<a href="' + esc(info["retailer_research_url"]) + \
        '" target="_blank" rel="noopener noreferrer nofollow" aria-label="' + esc(label) + '">' + esc(label) + '</a>'

def quote_text(info, store):
    if store == "amazon":
        # An Amazon affiliate account does not imply Creators API price rights.
        return ""
    value = info.get("price_inr")
    if value is not None and info.get("price_variant"):
        note = info.get("delivery_note")
        return (f'<b class="eb-price">₹{round(value):,}</b> · {esc(info["price_variant"])}'
                f'<br>Checked <time datetime="{esc(info["checked_at"])}">{esc(short_date(info["checked_at"]))}</time>'
                + ("<br>" + esc(note) if note else ""))
    return "₹" + format(round(value), ",") + " · dated " + esc(info.get("checked_at")) \
        if value is not None else "Not verified"

EARBUD_LABELS = {
    "buds+case anc off (h)": ("Battery with case, ANC off", " h"),
    "buds+case anc on (h)": ("Battery with case, ANC on", " h"),
    "buds battery anc off (h)": ("Earbuds alone, ANC off", " h"),
    "buds battery anc on (h)": ("Earbuds alone, ANC on", " h"),
    "claimed max anc db": ("Claimed max ANC", " dB"),
}

def display_spec(field):
    """Readable label and unit for an earbud spec; the recorded number is not changed."""
    label, value = str(field["label"]), str(field["value"])
    known = EARBUD_LABELS.get(label.casefold())
    if known and re.fullmatch(r"\d+(?:\.\d+)?", value.strip()):
        return {**field, "label": known[0], "value": value.strip() + known[1]}
    if label.casefold() == "drivers":
        value = re.sub(r"(\d)\s*\+\s*(\d)", r"\1 + \2", value)
        value = re.sub(r"(\d)mm\b", r"\1 mm", value)
        # "11 + 6 mm" -> "11 mm + 6 mm", the style the other earbud pages use.
        value = re.sub(r"(\d+(?:\.\d+)?) \+ (\d+(?:\.\d+)?) mm\b", r"\1 mm + \2 mm", value)
    if label.casefold() == "codecs":
        # Same list style as the other accessory pages: "LHDC 5.0 / AAC / SBC".
        value = re.sub(r"\s*/\s*", " / ", value)
    return {**field, "label": label, "value": value}

def display_name(item):
    model = str(item["model"])
    brand = str(item["brand"])
    return model if model.casefold().startswith(brand.casefold()) else brand + " " + model

SPEC_ORDER = ("anc type / status", "claimed max anc db", "drivers", "buds+case anc off (h)", "ip rating",
              "bluetooth version", "codecs", "buds battery anc off (h)", "buds battery anc on (h)",
              "buds+case anc on (h)", "dual connection")


def spec_rank(field):
    label = str(field.get("label", "")).casefold()
    return SPEC_ORDER.index(label) if label in SPEC_ORDER else len(SPEC_ORDER)


# Labels that name the same fact; the later audit sometimes adds a second row.
SPEC_SYNONYMS = {"driver": "drivers", "bluetooth": "bluetooth version",
                 "dual-device connection": "dual connection"}

def _spec_key(field):
    label = str(field.get("label") or "").strip().casefold()
    return SPEC_SYNONYMS.get(label, label)

def public_specs(item):
    hidden = {"unknown", "unverified", "not verified", "n/a", "none", ""}
    shown = sorted([field for field in research_specifications(item)
            if str(field.get("value") or "").strip().casefold() not in hidden
            and not any(token in str(field.get("value") or "").casefold() for token in ("unknown", "unverified"))],
            key=spec_rank)
    # One row per fact: keep the first (highest-ranked) row for each label, and
    # drop a summary "Connection" row when Bluetooth and codecs are already shown.
    seen, unique = set(), []
    for field in shown:
        key = _spec_key(field)
        if key in seen:
            continue
        seen.add(key)
        unique.append(field)
    if {"bluetooth version", "codecs"} <= seen:
        unique = [field for field in unique if _spec_key(field) != "connection"]
    return unique

def card_specs(item):
    """Card rows without a playback summary that only repeats the battery rows above it."""
    fields = [display_spec(field) for field in public_specs(item)]
    figures = lambda text: set(re.findall(r"\d+(?:\.\d+)?(?= ?h)", text))
    battery = set().union(*(figures(f["value"]) for f in fields if re.match(r"(?:Battery with case|Earbuds alone), ANC", f["label"])), set())
    return [f for f in fields if not ("playback" in f["label"].casefold() and figures(f["value"]) and figures(f["value"]) <= battery)]

def dated_reference(item):
    for store in ("flipkart", "croma"):
        info = item["retailers"].get(store, {})
        if info.get("price_inr") is not None and info.get("checked_at"):
            return "₹" + format(round(info["price_inr"]), ",") + " on " + store.title() + " (" + short_date(info["checked_at"]) + ")"
    return ""

def short_date(value):
    try:
        return date.fromisoformat(str(value)[:10]).strftime("%-d %b %Y")
    except ValueError:
        return str(value)

def amazon_cta(info, model):
    url = clean_url(info.get("retailer_research_url"))
    label = "Verified product on Amazon" if info.get("exact_model_link_verified") else "Search model on Amazon"
    return '<a class="cw-amazon-cta" href="' + esc(url) + '" target="_blank" rel="nofollow sponsored noopener noreferrer" aria-label="' + esc(label + " for " + model) + '">' + esc(label) + ' ↗</a>'

def accessory_retailer_choices(item):
    choices = ["<li>" + amazon_cta(item["retailers"]["amazon"], item["model"]) + "</li>"]
    for store in ("flipkart", "croma"):
        info = item["retailers"].get(store, {})
        url = clean_url(info.get("retailer_research_url"))
        label = ("Verified product on " if info.get("exact_model_link_verified") else "Search model on ") + store.title()
        quote = quote_text(info, store) if info.get("price_inr") is not None else ""
        choices.append('<li><a class="cw-retailer-cta" href="' + esc(url) + '" target="_blank" rel="nofollow sponsored noopener noreferrer">' + esc(label) + ' ↗</a>' +
                       ('<small class="cr-muted">' + quote + '</small>' if quote else '') + '</li>')
    return "".join(choices)

def who_its_for(item):
    fields = {str(field["label"]).casefold(): str(field["value"]) for field in public_specs(item)}
    anc = fields.get("anc type / status", "").casefold()
    model = item["model"]
    if "no active anc" in anc:
        return "For everyday listeners who prefer long battery life and a simple fit without active noise cancellation."
    if "pro" in model.casefold() or "sony wf" in model.casefold() or "buds3 pro" in model.casefold():
        return "For premium listeners who want an ANC-focused feature set and are willing to verify fit, codec support and current warranty."
    if "adaptive" in anc or "dynamic" in anc or "active" in anc:
        return "For commuters and calls who want active noise control, with real-world ANC performance still needing independent testing."
    return "For buyers comparing everyday ANC earbuds by documented features, fit, battery claims and device compatibility."

def earbud_table(items):
    rows = []
    for item in items:
        fields = {str(field["label"]).casefold(): str(display_spec(field)["value"]) for field in public_specs(item)}
        def cell(*labels):
            for label in labels:
                if label.casefold() in fields:
                    return esc(fields[label.casefold()])
            return "—"
        title = (cell("ANC type / status") if not fields.get("claimed max anc db") else
                 cell("ANC type / status") + " · up to " + cell("Claimed max ANC dB"))
        rows.append('<tr><th scope="row"><a href="#' + esc(item["id"].lower()) + '">' + esc(display_name(item)) +
                    '</a></th><td>' + title + '</td><td>' + cell("Buds battery ANC on (h)") +
                    '</td><td>' + cell("Buds+case ANC on (h)") + '</td><td>' + cell("Buds+case ANC off (h)") +
                    '</td><td>' + cell("IP rating") + '</td></tr>')
    return ('<div class="cw-table-wrap" role="region" tabindex="0" aria-label="Scrollable comparison table"><table class="cw-earbud-table">'
            '<caption>Maker maximums, not lab results. Compare mode and fit; see the individual cards for the test conditions. — means we have no figure for that mode; see the model’s card.</caption>'
            '<thead><tr><th scope="col">Model</th><th scope="col">Listening ANC</th><th scope="col">Buds only · ANC on</th>'
            '<th scope="col">With case · ANC on</th><th scope="col">With case · ANC off</th><th scope="col">IP rating</th></tr></thead>'
            '<tbody>' + "".join(rows) + '</tbody></table></div>')

def earbud_groups(items):
    groups = [
        ("Models 01–05", items[:5], "Everyday options and a starting point for ANC research."),
        ("Models 06–10", items[5:10], "Compare brand claims, codec support and the available evidence."),
        ("Models 11–15", items[10:15], "Compare charging options, fit and device-specific features."),
        ("Models 16–20", items[15:], "More options spanning flagships and everyday models. Order is not a ranking."),
    ]
    return '<div class="cw-earbud-groups" id="cr-grid">' + "".join('<section class="cw-earbud-group"><h2>' + esc(title) + '</h2><p class="cw-group-note">' + esc(note) + '</p><div class="cr-grid">' + "".join(card(item) for item in group) + '</div></section>' for title, group, note in groups) + '</div>'

def earbuds_schema(items, route):
    item_list = {
        "@type": "ItemList", "name": "20 wireless earbuds research shortlist in India",
        "itemListOrder": "https://schema.org/ItemListOrderAscending", "numberOfItems": len(items),
        "itemListElement": [{"@type": "ListItem", "position": position, "name": item["model"],
                              "url": SITE + model_route(item)} for position, item in enumerate(items, 1)]
    }
    return {"@context": "https://schema.org", "@graph": [item_list]}

def research_visual(item):
    """Original CSS/SVG-style television illustration, never a model photograph."""
    if item.get("category") != "tvs":
        return ""
    import hashlib
    import re
    # Keep the TV object stable; vary only its surrounding background. 50 deterministic
    # palettes give every catalogue card a distinct visual without implying a real SKU photo.
    palette = []
    for i in range(50):
        hue = (i * 137.5) % 360
        palette.append((f"hsl({hue:.1f} 56% 92%)", f"hsl({(hue + 34) % 360:.1f} 66% 78%)"))
    ordinal = re.search(r"(\d+)$", str(item.get("id", "")))
    palette_index = (int(ordinal.group(1)) - 1) % len(palette) if ordinal else int(hashlib.sha256(item["id"].encode()).hexdigest()[:2], 16) % len(palette)
    bg_a, bg_b = palette[palette_index]
    return (
        '<div class="cw-tv-visual" role="img" aria-label="Illustrative television graphic, not an exact product photo" '
        'style="--cw-tv-bg-a:' + bg_a + ';--cw-tv-bg-b:' + bg_b + '">'
        '<div class="cw-tv-bezel"><div class="cw-tv-screen"><span class="cw-tv-glow"></span>'
        '<span class="cw-tv-landscape"></span></div></div>'
        '<div class="cw-tv-foot"></div><span class="cw-tv-visual-caption">' + GENERIC_CAPTION + '</span></div>'
    )

TV_VISUAL_CSS = """<style>
.cw-tv-visual{width:100%;max-width:420px;box-sizing:border-box;display:flex;align-items:center;flex-direction:column;justify-content:center;padding:18px 18px 9px;border-radius:16px;background:linear-gradient(145deg,var(--cw-tv-bg-a),var(--cw-tv-bg-b));margin:12px auto 16px}
.cw-tv-bezel{width:90%;aspect-ratio:16/9;padding:5px;border-radius:9px;background:linear-gradient(135deg,#202937,#05080d);box-shadow:0 13px 23px #192c4836,0 2px 3px #15233d40}
.cw-tv-screen{width:100%;height:100%;position:relative;overflow:hidden;border-radius:4px;background:linear-gradient(130deg,#0d1b2d 0%,#1d365e 45%,#3a5874 100%)}
.cw-tv-glow{position:absolute;inset:-30% -10%;background:radial-gradient(ellipse at 78% 23%,#ffffffaa,transparent 34%),radial-gradient(ellipse at 22% 80%,#50e4f5aa,transparent 48%);transform:rotate(-9deg)}
.cw-tv-landscape{position:absolute;left:-10%;right:-10%;bottom:-25%;height:68%;border-radius:50% 45% 0 0;background:linear-gradient(155deg,#ffffff66,#121d5eaa);transform:rotate(-11deg)}
.cw-tv-foot{width:27%;height:13px;border-bottom:4px solid #424a58;background:linear-gradient(90deg,transparent 44%,#525e6e 44%,#525e6e 56%,transparent 56%);border-radius:0 0 45% 45%}
.cw-tv-visual-caption{font-size:10px;letter-spacing:.03em;color:#596778;margin-top:8px}
@media(prefers-color-scheme:dark){.cw-tv-visual{background:linear-gradient(145deg,#252c39,#1c2431)}.cw-tv-visual-caption{color:#bdc7d7}}
</style>"""

def earbud_buyer_questions():
    from python.coupon_world_audit13 import questions
    return questions((
        ("Can I compare ANC dB claims across brands?", "Not directly. An advertised maximum can be measured at a different frequency or fit. Compare independent tests with the same method when possible."),
        ("Will LDAC or LHDC work on my iPhone?", "Do not buy earbuds for LDAC or LHDC on an iPhone. Check the AAC or SBC fallback and whether the maker offers its companion app on iOS."),
        ("Does the earbud IP rating cover the case?", "Only if the maker lists a separate case rating. A rating for the buds alone tells you nothing about the charging case."),
        ("Why does the box quote more battery hours?", "Box totals usually count recharges from the case. For one uninterrupted trip, compare the buds alone with ANC on at similar volume and codec settings."),
    ), "Earbud buying questions")


def card(item):
    route = model_route(item)
    if item["category"] == "accessories":
        fields = card_specs(item)
        from python.product_store_offer_notes import notes_html
        ident = item["id"].lower()
        facts = "".join(
            '<div><dt>' + esc(field["label"]) + '</dt><dd>' + esc(field["value"]) +
            (' <a class="cw-spec-src" href="' + esc(field["source_url"]) + '" aria-label="Source for ' +
             esc(field["label"] + " · " + field.get("source_type", "Source")) + '" title="' + esc(field.get("source_type", "Source")) + '">Source ↗</a>'
             if urlsplit(clean_url(field.get("source_url"))).scheme == "https" else '') +
            '</dd></div>' for field in fields
        )
        audit = item.get("latest_audit", {})
        confidence = "Maker specs linked" if maker_share(item) >= .5 else "Evidence limited"
        official = clean_url(audit.get("source")) or (clean_url(item.get("source_url")) if
                   item["source_grade"].startswith("Manufacturer") else "")
        source_button = ('<a href="' + esc(official) + '">Manufacturer source ↗</a>') if official else ""
        caution = audit.get("caution") or item["evidence_caveat"]
        feature = audit.get("standout") or who_its_for(item)
        search = " ".join([display_name(item), feature] + [f["label"]+" "+f["value"] for f in fields])
        return f'''<article class="cr-card cw-earbud-card cw-full-earbud" id="{esc(ident)}" data-model="{esc(ident)}"
data-brand="{esc(item["brand"])}" data-type="{esc(item["product_type"])}" data-search="{esc(search.casefold())}">
<div class="cr-card-head"><span class="cr-tag">{esc(item["brand"])} · {esc(ident.upper())}</span><span class="cr-check">{confidence}</span></div>
<h3><a href="{esc(route)}">{esc(display_name(item))}</a></h3>
{artwork_figure(EARBUD_THUMB_ART, "cw-earbud-card-art")}
<p class="cw-earbud-feature">{esc(feature)}</p>
<p class="cw-earbud-caution"><strong>Check before buying:</strong> {esc(caution)}</p>
<details class="cw-earbud-specs"><summary>Documented specifications · {len(fields)} facts</summary>
<dl class="cw-full-earbud-facts">{facts or '<div><dt>Specifications</dt><dd>No exact-model specifications established from the sources reviewed.</dd></div>'}</dl></details>
<div class="cw-store-title"><strong>Retailer links</strong> · Exact listing or store search as labelled</div>
<ul class="cw-retailer-prices">{accessory_retailer_choices(item)}</ul>{notes_html("earbuds", item["id"])}{observation_control(item)}
<div class="cr-card-foot"><a href="{esc(route)}">Open individual model page</a>{source_button}<label class="cr-compare-label"><input type="checkbox" data-compare="{esc(ident)}"> Compare</label></div></article>'''
    fields = research_specifications(item)
    summary = "; ".join(str(f["label"]) + ": " + str(f["value"]) for f in fields)
    search = " ".join((item["brand"], item["model"], summary)).casefold()
    choices = "".join(
        "<li><b>" + esc(store.title()) + ":</b> " + quote_text(item["retailers"][store], store) +
        " · " + retailer_link(item["retailers"][store], store, item["category"]) + "</li>"
        for store in ("amazon", "flipkart", "croma")
    )
    visual = research_visual(item)
    if visual:
        visual = '<a class="cw-tv-visual-link" href="#cw-retailers-' + esc(item["id"].lower()) + '" aria-label="View Amazon, Flipkart and Croma options for ' + esc(item["model"]) + '">' + visual + '</a>'
    first = "".join("<dt>" + esc(f["label"]) + "</dt><dd>" + esc(f["value"]) + "</dd>"
                    for f in fields[:3])
    return f'''<article class="cr-card" data-model="{esc(item["id"].lower())}"
data-brand="{esc(item["brand"])}" data-type="{esc(item["product_type"])}"
data-search="{esc(search)}">
<div class="cr-card-head"><span class="cr-tag">{esc(item["brand"])}</span>
<span class="cr-check">{esc(item["source_grade"])}</span></div>
{visual}\n<h3><a href="{esc(route)}">{esc(item["model"])}</a></h3>
<dl class="cr-facts">{first}</dl>
<p class="cr-muted">Prices are dated research references, not current offers.</p>
<p class="cw-store-title"><strong>Check retailer options</strong> · exact links only where verified</p>\n<ul id="cw-retailers-{esc(item["id"].lower())}" class="cw-retailer-prices">{choices}</ul>{observation_control(item)}
<div class="cr-card-foot"><a href="{esc(route)}">Detailed research</a>
<label class="cr-compare-label"><input type="checkbox" data-compare="{esc(item["id"].lower())}"> Compare</label></div></article>'''

def item_payload(item):
    # Existing category-research.js supports source-linked spec comparisons.
    return {
        "slug": item["id"].lower(), "brand":item["brand"],
        "model":item["model"], "product_type":item["product_type"],
        "specifications": [display_spec(field) for field in public_specs(item)] if item["category"] == "accessories" else research_specifications(item),
        "source_grade":item["source_grade"],
    }

EARBUD_VIDEO = ('<figure class="eb-video"><video autoplay muted loop playsinline preload="metadata" width="960" height="540" '
                'poster="/assets/earbuds/earbuds-video-poster.webp" aria-label="Short animation: wireless earbuds and the specs we check">'
                '<source src="/assets/earbuds/earbuds-specs-960.mp4" type="video/mp4"></video>'
                '<figcaption>12-second animation made by Coupon World — an illustration, not a real product.</figcaption></figure>'
                '<style>.eb-video{max-width:860px;margin:22px auto 8px}.eb-video video{display:block;width:100%;height:auto;'
                'border-radius:18px;background:#071319;box-shadow:0 14px 34px #0b2a3240}.eb-video figcaption{font-size:.8rem;'
                'opacity:.8;margin-top:6px;text-align:center}</style>')


EARBUD_CATALOGUE_STYLE = """<style>
body.category-research .cr-hero.cw-earbud-hero{color:#effdfb;background:radial-gradient(ellipse at right,#245d60,transparent 67%),#102c33;border:1px solid #275357;display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);align-items:center;gap:1rem}
body.category-research .cr-hero.cw-earbud-hero h1{font-size:clamp(2.15rem,4.4vw,3.65rem);line-height:1.05;color:#fff;letter-spacing:-.045em;max-width:16ch}
.cw-earbud-hero .cr-eyebrow,.cw-earbud-hero a:not(.cr-primary){color:#b6f4df}
.cw-earbud-hero .cr-primary{background:#a4f2d1;color:#12342d!important}
.cw-earbud-hero p{max-width:58ch;color:#d5eae7}
.cw-earbud-hero .eb-art{margin:0;text-align:center}
.cw-earbud-hero .eb-art img{display:block;width:100%;height:auto;max-width:270px;border-radius:17px;margin:auto}
.cw-earbud-hero .eb-art figcaption{font-size:.78rem;margin-top:.4rem}
body.category-research .cw-earbud-hero .cw-buying-steps{background:#1b4346;border-color:#507573;color:#effdfb}
.cw-earbud-metrics{display:flex;gap:.45rem;flex-wrap:wrap}
.cw-earbud-metrics span{background:#1e484b;border:1px solid #507573;border-radius:8px;color:#e5f7f1;padding:.3rem .5rem;font-size:.78rem}
.cw-earbud-metrics strong{color:#fff}
.cw-earbud-hero .cw-research-disclosure{font-size:.85rem}
.cw-earbud-index{background:#fff;border:1px solid #d1e0dd;border-radius:17px;margin:1.4rem 0;padding:1.2rem}
.cw-earbud-index h2{margin:.2rem 0 .7rem}
.cw-earbud-index ol{margin:0;padding:0;list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:.45rem}
.cw-earbud-index a{display:flex;align-items:center;gap:.5rem;padding:.45rem .55rem;min-height:44px;background:#f4f9f8;border:1px solid #d4e6e0;border-radius:8px;font-size:.88rem;font-weight:700;text-decoration:none}
.cw-earbud-index a:hover{text-decoration:underline}
.cw-earbud-index small{color:#3b625b}
.cw-earbud-groups .cw-earbud-group{padding:0;background:transparent;border:0}
.cw-earbud-groups .cr-grid{grid-template-columns:repeat(2,minmax(0,1fr));align-items:start}
.cw-full-earbud{border-radius:18px;border-color:#bfd8d2;border-top:4px solid #247a69;scroll-margin-top:1rem;min-width:0}
.cw-full-earbud:target{outline:3px solid #247a69;outline-offset:2px}
.cw-full-earbud h3{font-size:clamp(1.35rem,2.3vw,1.8rem);margin:.2rem 0}
.cw-full-earbud h4{margin:.65rem 0 .1rem}
.cw-full-earbud h4 span{font-weight:500;font-size:.82rem;color:#4b635e}
.cw-earbud-feature{margin:.1rem 0;padding:.62rem .8rem;background:#e8f7ef;border-radius:9px;color:#244b40;font-weight:650}
.cw-earbud-caution{margin:.1rem 0;padding:.55rem .75rem;background:#fff6e8;border-left:3px solid #ad722d;border-radius:7px;color:#523b22;font-size:.9rem}
.cw-full-earbud-facts{margin:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.4rem}
.cw-full-earbud-facts div{margin:0;padding:.5rem .55rem;border:1px solid #e0ebe7;border-radius:8px;overflow-wrap:anywhere;background:#f7faf9}
.cw-full-earbud-facts dt{font-size:.76rem;font-weight:800;color:#45615b}
.cw-full-earbud-facts dd{margin:0;font-size:.91rem;line-height:1.4}
.cw-full-earbud-facts a{font-size:.71rem;white-space:nowrap}
.cw-full-earbud .cw-retailer-prices{display:flex;flex-wrap:wrap;gap:.3rem .5rem;background:transparent;padding:0}
.cw-full-earbud .cw-retailer-prices li{margin:0}
body.category-research .cw-full-earbud .cw-retailer-cta,body.category-research .cw-full-earbud .cw-amazon-cta{font-size:.84rem;padding:.45rem .6rem;border-radius:8px}
.cw-earbud-groups .cr-grid>.cw-full-earbud:last-child:nth-child(odd){grid-column:1/-1}
.cw-blind-compare{border:1px solid #c2d9d3;border-radius:13px;padding:.7rem .9rem;background:#f6fbfa}
.cw-blind-compare summary{font-weight:750;cursor:pointer}
.cw-full-earbud .cw-retailer-prices small{display:block;padding:0 .55rem}
.cw-earbud-groups .cw-earbud-group[hidden]{display:none!important}
@media(max-width:760px){
 body.category-research .cr-hero.cw-earbud-hero,.cw-earbud-groups .cr-grid{grid-template-columns:minmax(0,1fr)}
 .cw-earbud-hero .eb-art img{max-width:150px}
}
</style>"""

def hub(category, items):
    folder,title,_=ROUTES[category]
    route = list_route(category)
    brands = sorted({x["brand"] for x in items})
    option = "".join('<option value="' + esc(x) + '">' + esc(x) + '</option>' for x in brands)
    serialized = json.dumps({"category": category, "records":[item_payload(x) for x in items]},
                            ensure_ascii=False).replace("<", "\\u003c").replace("&","\\u0026")
    is_earbuds = category == "accessories"
    eyebrow = ("Earbuds buying guide · India" if is_earbuds
               else "India · 5 November 2026 · Dated research snapshot")
    listing = earbud_groups(items) if is_earbuds else '<div class="cr-grid" id="cr-grid">' + ''.join(card(x) for x in items) + '</div>'
    direct_answer = """<section class="cw-direct-answer"><h2>Compare like with like</h2>
<p><strong>Noise:</strong> ANC ratings are brand claims, not a test leaderboard. Noise reduction for calls is not listening ANC. <strong>Battery:</strong> compare earbuds alone before adding case top-ups, and keep ANC-on and ANC-off figures separate. <strong>Fit:</strong> check tips, device compatibility and whether the case shares the buds’ IP rating.</p>
<p>Independent labs use repeatable battery, noise and microphone protocols. We show source-checked specifications and buying cautions, not lab scores. See the <a href="https://www.rtings.com/headphones/learn/how-we-test">RTINGS test methodology</a> or <a href="https://www.soundguys.com/how-we-test/">SoundGuys test methodology</a> for what independent tests measure.</p></section>""" if is_earbuds else ""
    index = ('<nav class="cw-earbud-index" aria-label="Jump to any earbud"><h2>Jump to a model</h2><ol>'
             + "".join(f'<li><a href="#{esc(x["id"].lower())}"><small>{n:02}</small>{esc(display_name(x))}</a></li>'
                       for n, x in enumerate(items, 1)) + '</ol></nav>') if is_earbuds else ""
    comparison_table = ('<details class="cw-blind-compare"><summary>All-model comparison table</summary>' + earbud_table(items) + '</details>') if is_earbuds else ""
    hero_class = "cr-hero cw-earbud-hero" if is_earbuds else "cr-hero"
    compliance_note = '''<section class="cr-guidance"><h2>Affiliate, price and evidence note</h2><p>Amazon prices are not displayed because no authorized live Amazon India API quote is connected. Use the labelled <strong>Amazon link</strong> to check the current listing or search result; availability, payable price and delivery can change.</p><p><strong>Dated price references:</strong> Flipkart and Croma amounts are shown only where recorded. Dated price references are not current offers. Missing fields are omitted rather than guessed.</p></section>''' if is_earbuds else '''<section class="cr-guidance"><h2>Price evidence and safety</h2><p>Amazon: no authorized live-price API connected; any attributed historical Amazon quotes stay out of public price promotion. Flipkart/Croma: amounts shown are dated public references, may vary by colour, seller, region or delivery address. Missing quote means unknown—not zero or unavailable.</p><p>The order is our editorial order, not a Top 20 ranking. Price plays no part in the order, and this page doesn’t tell you which one to buy.</p></section>'''
    body=f'''<p class="cr-crumb"><a href="/">Home</a> / <a href="/{esc(category)}/">{esc(section_name(category))}</a> / Research shortlist</p>
{EARBUD_CATALOGUE_STYLE if is_earbuds else ""}
<section class="{hero_class}"><div>
<p class="cr-eyebrow">{eyebrow}</p>
<h1>{esc(title)}</h1>
<p>Pick by what you need: long battery with noise cancelling on, a case that survives dust, or the best match for your phone. Makers’ figures, not our tests.</p>
{('<div class="cw-earbud-metrics"><span><strong>20</strong> model dossiers</span><span><strong>' + str(sum(len(public_specs(x)) for x in items)) + '</strong> linked specification fields</span><span><strong>3</strong> retailer paths per model</span></div>') if is_earbuds else ""}\n<p class="cw-buying-steps"><strong>How to use:</strong> Choose a model → check its specification and exact size/variant → open a verified listing or a labelled retailer search. Confirm today's price and stock at the retailer.</p>
<p class="cw-research-disclosure">Manufacturer claims, not hands-on tests. Prices and stock are not live.</p>
<div class="cr-actions"><a class="cr-primary" href="#research-list">Browse all 20</a><a href="/{esc(category)}/">Accessories buying guide</a></div></div>
{('<figure class="cw-licensed-tv-photo"><img src="https://c.pxhere.com/photos/af/b7/photo-156633.jpg!d" alt="Generic television in a room, CC0 public-domain editorial photograph; not one of the listed TV models" loading="lazy" decoding="async" referrerpolicy="no-referrer" width="960" height="640"><figcaption>Illustrative television photograph, not a listed model. <a href="https://pxhere.com/en/photo/156633" rel="noopener noreferrer nofollow" target="_blank">Photo source and CC0 public-domain license: PxHere</a>.</figcaption></figure><style>.cw-licensed-tv-photo{max-width:780px;margin:20px auto 24px}.cw-licensed-tv-photo img{width:100%;height:auto;max-height:360px;object-fit:cover;border-radius:18px;box-shadow:0 10px 28px #0002}.cw-licensed-tv-photo figcaption{font-size:12px;color:inherit;opacity:.82;margin-top:8px;text-align:center}</style>' if category == "tvs" else "")}
{EARBUD_ART if is_earbuds else ""}
</section>
{index}
{direct_answer}
{comparison_table}
<section aria-labelledby="research-list"><h2 id="research-list">Search and compare all 20</h2>
<form class="cr-filters" id="cr-filters" role="search">
<label>Search model or specifications <input type="search" id="cr-query" placeholder="Brand, model or technical feature"></label>
<label>Brand <select id="cr-brand"><option value="">All brands</option>{option}</select></label>
<label>Type <select id="cr-type"><option value="">All types</option><option value="{esc(items[0]["product_type"])}">{esc(items[0]["product_type"])}</option></select></label>
<button type="reset">Clear</button></form>
<p id="cr-status" role="status">20 researched models shown.</p>
<p class="cr-section-intro">Tick <strong>Compare</strong> on up to three cards; the comparison appears just below these filters. Use a model link above to start over.</p>
<section class="cr-comparison" id="cr-comparison" hidden>
<h2>Compare documented product specifications</h2><p id="cr-comparison-status" role="status"></p><div class="cr-scroll" id="cr-comparison-table"></div>
<button type="button" id="cr-clear-compare">Clear comparison</button></section>
{TV_VISUAL_CSS if category == "tvs" else ""}
{listing}
<p id="cr-no-results" hidden>No model in this list of 20 matches your search.</p></section>
{('<details class="cw-blind-compare"><summary>See how to read earbuds specs (illustration)</summary>' + EARBUD_VIDEO.replace("autoplay muted loop", "controls muted").replace('preload="metadata"', 'preload="none"') + '</details>') if is_earbuds else ""}
{earbud_buyer_questions() if is_earbuds else ""}
{compliance_note}'''
    script=f'<script type="application/json" id="cr-payload">{serialized}</script>' \
           '<script defer src="/assets/category-research.js?v=earbud-catalogue-20261205"></script>' + OBSERVATION_ASSETS
    meta_title = "20 Wireless Earbuds in India: ANC & Specs" if is_earbuds else title
    meta_description = "Compare 20 wireless earbuds in India by ANC, drivers, Bluetooth, IP rating and dated retailer references. Amazon prices are not shown." if is_earbuds else "Comparison of 20 India-market televisions with dated retailer research links and source-grade disclosure."
    return doc(meta_title, meta_description, route,body,earbuds_schema(items, route) if is_earbuds else schema(title,route,category),script)

def detail(item):
    if item["category"] == "accessories":
        return earbud_detail(item)
    route = model_route(item)
    cat=item["category"]
    fields = "".join(
        '<div class="cr-fact"><dt>'+esc(spec["label"])+
        '</dt><dd>'+esc(spec["value"])+'</dd></div>'
        for spec in (display_spec(field) if cat == "accessories" else field for field in item["specifications"]))
    original_source=clean_url(item.get("source_url"))
    sources='<a target="_blank" rel="noopener noreferrer nofollow" href="'+esc(original_source)+'">Acerpure official television page ↗</a>' \
       if urlsplit(original_source).scheme == "https" else "No product-specific source certified"
    if cat == "tvs":
        sources += ' · <a target="_blank" rel="noopener noreferrer nofollow" href="https://acerpure.com/in/warranty/in-warranty">Acerpure India warranty page ↗</a>'
    # Editorial coverage must never be represented as an exact retailer SKU listing.
    editorial = ""
    for reference in item.get("editorial_references") or []:
        ref_url = clean_url(reference.get("url"))
        if urlsplit(ref_url).scheme != "https":
            continue
        if reference.get("source_kind") != "SERIES_LEVEL_EDITORIAL_LAUNCH_REFERENCE":
            continue
        editorial += (
            '<p class="cr-editorial-reference"><b>Additional series coverage (not a product listing):</b> '
            '<a href="' + esc(ref_url) + '" rel="noopener noreferrer nofollow" target="_blank">'
            + esc(reference.get("publisher") or "Editorial source") + ' launch article</a>. '
            'This article is not evidence of this model code, current Croma stock or a verified price.</p>'
        )
    merchant=''.join(
        '<tr><th scope="row">'+esc(s.title())+'</th><td>'+quote_text(item["retailers"][s],s)+
        '</td><td>'+retailer_link(item["retailers"][s],s,item["category"])+'</td></tr>'
        for s in ("amazon","flipkart","croma")
    )
    visual = research_visual(item)
    if visual:
        visual = '<a class="cw-tv-visual-link" href="#cw-retailer-detail" aria-label="View retailer options for ' + esc(item["model"]) + '">' + visual + '</a>'
    luxone = item.get("id") in {"TV21", "TV22"}
    size = "85-inch" if item.get("id") == "TV21" else "100-inch"
    seo_intro = (f'<section class="cw-seo-answer"><h2>Acerpure Luxone {size} TV: price and specifications in India</h2>'
                 f'<p>If you are searching for the <strong>Acerpure Luxone QD Mini LED {size} TV price in India</strong>, '
                 f'<strong>Acerpure Luxone {size} QD Mini LED specifications</strong>, or whether this large-screen TV is available, '
                 f'the current evidence is summarised here. The reported launch price is shown separately from live retailer pricing. '
                 f'Acerpure has announced the Luxone series size and QD Mini LED technology, but has not yet published a complete exact-SKU technical sheet.</p></section>') if luxone else ""
    faq = (f'<section class="cw-faq"><h2>Frequently asked questions about Acerpure Luxone {size}</h2>'
           f'<h3>What is the Acerpure Luxone {size} price in India?</h3>'
           f'<p>The reported launch price is shown in the specifications above. It is not a live retailer offer, and current stock or final payable price is not verified.</p>'
           f'<h3>Is Acerpure Luxone {size} a 4K TV?</h3>'
           f'<p>Acerpure has not published the exact Luxone resolution in the launch specification reviewed here. Do not assume 4K until the manufacturer publishes the model sheet.</p>'
           f'<h3>Does Acerpure Luxone support 120Hz gaming?</h3>'
           f'<p>Acerpure announced 120Hz High Speed Refresh for its gaming-ready TV range. The native panel refresh rate of the exact Luxone SKU is not separately confirmed.</p>'
           f'<h3>Where is the official Acerpure manufacturer link?</h3>'
           f'<p>Use the <a href="https://www.acerpure.com/in/products/television" rel="nofollow">official Acerpure television page</a> and the <a href="https://acerpure.com/in/warranty/in-warranty" rel="nofollow">official Acerpure India warranty page</a>.</p>'
           f'<h3>Are HDMI ports, dimensions and weight confirmed?</h3>'
           f'<p>No. Acerpure has not published these Luxone-specific fields in the launch material currently available; this page marks them as not disclosed rather than copying details from another Acerpure TV.</p></section>') if luxone else ""
    body=f'''<p class="cr-crumb"><a href="/">Home</a> / <a href="/{esc(cat)}/">{esc(cat.title())}</a> / <a href="{esc(list_route(cat))}">20-model shortlist</a> / {esc(item["model"])}</p>
<article class="cr-detail">
<p class="cr-eyebrow">{esc(item["brand"])} · Research-only model</p>
<h1>{esc(display_name(item))}</h1>\n{TV_VISUAL_CSS if cat == "tvs" else ""}\n{visual}
<p class="cr-lead">Specs and dated store prices we collected. We haven’t tested this product, and prices here aren’t live.</p>
{seo_intro}
<p><b>Evidence grade:</b> {esc(item["source_grade"])} · <b>Model code:</b> {esc(item.get("model_code") or "Not established")}</p>
<h2>Documented / researched specifications</h2>
<dl class="cr-detail-facts">{fields}</dl>
<p>We collected these specs from the sources linked below; not every one has been confirmed for the exact version sold in India. {sources}</p>\n{editorial}
<section id="cw-retailer-detail"><h2>Amazon, Flipkart and Croma</h2>
<p>Only links marked <strong>Verified product</strong> have an independently matched product identity. Links marked <strong>Search model</strong> are retailer searches, not exact-product buy buttons. No current stock or shipping guarantee is made.</p>
<div class="cr-scroll"><table class="cr-compare-table"><thead><tr><th>Retailer</th><th>Dated quoted reference</th><th>Research link</th></tr></thead><tbody>{merchant}</tbody></table></div></section>
{observation_control(item)}
<section><h2>Why this product may be considered</h2><p>{esc(item["buyer_use_case"] or "Model-specific suitability remains under review.")}</p></section>
<section><h2>Important gaps and buyer checks</h2><p>{esc(public_caveat(item) if cat == "tvs" else item["evidence_caveat"])}</p>
<ul><li>{"Confirm the precise model suffix, screen size and features" if cat == "tvs" else "Confirm the precise model suffix, earbud colour and features"}</li>
<li>Check manufacturer model page and Indian warranty before purchase</li>
<li>Verify current payable price, availability and delivery at the retailer</li>
<li>Do not infer performance winners from manufacturer specs or dated price differences</li></ul></section>
{faq}
<p><a href="{esc(list_route(cat))}">Back to 20-model comparison</a></p></article>'''
    page_title = (f"Acerpure Luxone {size} QD Mini LED TV Price in India & Specs" if luxone
                  else display_name(item)+" research India")
    page_description = (f"Acerpure Luxone {size} QD Mini LED TV price in India, local dimming, Google TV 5.0, gaming, availability, official manufacturer links and confirmed limitations."
                        if luxone else display_name(item)+" manufacturer, editorial and dated retailer references for India.")
    page=doc(page_title,page_description,route,body,schema(display_name(item),route,cat),OBSERVATION_ASSETS)
    if not luxone:
        page = page.replace('name="robots" content="index,follow"',
                            'name="robots" content="noindex,follow"',1)
    return page

EARBUD_ART = ('<figure class="eb-art"><img src="/assets/earbuds/earbuds-3d-600.webp" '
              'srcset="/assets/earbuds/earbuds-3d-300.webp 300w, /assets/earbuds/earbuds-3d-600.webp 600w" '
              'sizes="(min-width: 860px) 300px, 70vw" width="600" height="600" '
              'alt="3D illustration of a pair of wireless earbuds and case">'
              '<figcaption>' + GENERIC_CAPTION + '</figcaption></figure>')

EARBUD_STYLE = """<style>
.eb-page{max-width:980px;margin:0 auto}
.eb-hero{display:grid;gap:20px;align-items:center;padding:26px;border-radius:22px;color:#fff;
  background:radial-gradient(ellipse at 78% 40%,#145463 0%,#0b2830 45%,#071419 100%);box-shadow:0 18px 40px #0b2a3233}
.eb-hero h1{color:#fff!important;margin:.2em 0 .3em;font-size:clamp(1.9rem,4.4vw,3rem);line-height:1.06}
.eb-hero .cr-eyebrow{color:#7cefe3}
.eb-hero .eb-byline{color:#cfe9e6;font-size:.92rem;margin:0 0 .8em}
.eb-hero .eb-answer{font-size:1.06rem;line-height:1.55;color:#f2fffd;margin:0}
.eb-art{margin:0;text-align:center}.eb-art img{width:100%;max-width:300px;height:auto;border-radius:18px}
.eb-art figcaption{font-size:.74rem;color:#bfdcd8;margin-top:4px}
@media(min-width:860px){.eb-hero{grid-template-columns:minmax(0,1.6fr) minmax(0,1fr)}}
@media(max-width:600px){.eb-art img{max-width:190px}}
.eb-tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:22px 0}
.eb-tile{background:#fff;border:1px solid #d6e4e1;border-radius:14px;padding:14px 16px}
.eb-tile span{display:block;font-size:.78rem;color:#4b6a70;font-weight:600;text-transform:uppercase;letter-spacing:.04em}
.eb-tile strong{display:block;font-size:1.12rem;color:#10283a;margin-top:4px}
.eb-tile.eb-missing strong{color:#5b6b71;font-weight:500;font-size:.95rem}
.eb-table th[scope=row]{width:32%}.eb-src{font-size:.85rem}.eb-src small{display:block;color:#5d7176}
@media(max-width:640px){.eb-table{min-width:0}.eb-table thead{display:none}.eb-table tr{display:grid;grid-template-columns:1fr 1fr;border-bottom:1px solid #d6e4e1}
.eb-table th[scope=row],.eb-table td{width:auto;border:0}.eb-table td.eb-src{grid-column:1/-1;padding-top:0}}
.eb-video{max-width:860px;margin:22px auto 8px}.eb-video video{display:block;width:100%;height:auto;border-radius:18px;background:#071319;box-shadow:0 14px 34px #0b2a3240}
.eb-video figcaption{font-size:.8rem;opacity:.8;margin-top:6px;text-align:center}
.eb-similar{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;padding:0;list-style:none}
.eb-similar a{display:block;padding:12px 14px;border:1px solid #d6e4e1;border-radius:12px;background:#fff;text-decoration:none;font-weight:600}
.eb-similar small{display:block;font-weight:400;color:#5d7176}
</style>"""

TILE_FIELDS = (
    ("Noise cancelling", ("anc type / status",)),
    ("Claimed ANC", ("claimed max anc db",)),
    ("Driver", ("drivers",)),
    ("Battery with case", ("buds+case anc off (h)",)),
    ("Bluetooth", ("bluetooth version", "bluetooth")),
    ("Water resistance", ("ip rating",)),
)
TILE_KEYS = {key for _, keys in TILE_FIELDS for key in keys} | {"buds+case anc on (h)"}
# Maker pages read on 31 Dec 2026 that describe the ANC but publish no dB figure.
NO_DB_FIGURE = {"EB14", "EB15", "EB16", "EB17", "EB18", "EB19", "EB20"}


def maker_share(item):
    specs = public_specs(item)
    if not specs:
        return 0.0
    return sum(str(f.get("source_type", "")).startswith("Manufacturer") for f in specs) / len(specs)


def earbud_indexable(item):
    """Index only pages where most fields come from the maker's own pages."""
    return item.get("prior_indexable", True) and maker_share(item) >= 0.5 and len(public_specs(item)) >= 6


def earbud_answer(item, values):
    name = display_name(item)
    anc = values.get("anc type / status", "")
    if anc.casefold().startswith("no active anc"):
        lead = f"{name} are true wireless earbuds without active noise cancelling"
    elif not anc:
        lead = f"{name} are listed as wireless earbuds; active noise cancellation is not confirmed"
    else:
        db = values.get("claimed max anc db")
        phrase = anc if (not anc or anc.startswith("ANC")) else anc[0].lower() + anc[1:]
        lead = f"{name} are true wireless earbuds with {phrase or 'ANC'}" + (f" (brand claim up to {db})" if db else "")
    parts = []
    if values.get("drivers"):
        parts.append(values["drivers"] + " drivers")
    if values.get("buds+case anc off (h)"):
        parts.append("up to " + values["buds+case anc off (h)"] + " of total playback with ANC off")
    if values.get("bluetooth version"):
        parts.append("Bluetooth " + values["bluetooth version"])
    if values.get("ip rating"):
        parts.append(values["ip rating"] + " water resistance")
    if not parts:
        return lead + "."
    listed = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]
    return lead + ". Key specs: " + listed + "."


def public_caveat(item):
    """TV workbook caveats are internal audit notes; show the same facts in plain words."""
    from python.tv_50_live_page import public_notes
    return public_notes(item["evidence_caveat"])


def earbud_checks(item, values):
    if item.get("latest_audit"):
        return [item["latest_audit"]["caution"], "Check the exact model, India warranty and current checkout price before paying."]
    checks = [item["evidence_caveat"].rstrip(".") + "."]
    codecs = values.get("codecs", "")
    if any(c in codecs for c in ("LHDC", "LDAC")):
        checks.append("LHDC and LDAC only work with phones that support them; iPhones use AAC.")
    if "Samsung" in codecs or "Galaxy" in item["brand"] + item["model"]:
        checks.append("Samsung's own codec and AI features work fully only with recent Galaxy phones.")
    if values.get("claimed max anc db") and "lab" not in item["evidence_caveat"].casefold():
        checks.append("ANC dB figures are the brand's own lab numbers, not an independent test; fit of the ear tip matters as much.")
    if "case" not in values.get("ip rating", "").casefold() and values.get("ip rating"):
        checks.append("The IP rating usually covers the earbuds, not the charging case.")
    checks.append("Check the exact model name, warranty and today's price on the store page before you pay.")
    return checks


def earbud_stores(item, priced):
    stores = item["retailers"]
    if priced:
        cards = []
        for store in ("flipkart", "croma", "amazon"):
            info = stores[store]
            link = retailer_link(info, store, item["category"])
            quote = quote_text(info, store) or "Check the price on Amazon."
            cards.append(f'<div class="eb-tile">{link}<br>{quote}</div>')
        return f'''<section id="cw-retailer-detail">
<h2>Prices on Amazon, Flipkart and Croma</h2>
<p>Prices can change after the dates shown. Enter your PIN code at the store to check delivery and the final price.</p>
<div class="cr-grid" role="group" aria-label="Dated quoted references">{''.join(cards)}</div></section>'''
    merchant = ''.join(
        '<tr><th scope="row">' + esc(s.title()) + '</th><td>' + quote_text(stores[s], s) +
        '</td><td>' + retailer_link(stores[s], s, item["category"]) + '</td></tr>'
        for s in ("amazon", "flipkart", "croma"))
    return f'''<section id="cw-retailer-detail"><h2>Amazon, Flipkart and Croma</h2>
<p>Links marked <strong>Verified product</strong> open the exact model. Links marked <strong>Search model</strong> open a store search. Prices shown are dated references, not today's price.</p>
<div class="cr-scroll"><table class="cr-compare-table"><thead><tr><th>Retailer</th><th>Dated quoted reference</th><th>Link</th></tr></thead><tbody>{merchant}</tbody></table></div></section>'''


def earbud_detail(item):
    route = model_route(item)
    name = display_name(item)
    specs = public_specs(item)
    raw = {str(f["label"]).casefold(): f for f in specs}
    values = {k: str(display_spec(f)["value"]) for k, f in raw.items()}
    checked = item.get("spec_checked", "")
    checked_text = short_date(checked) if checked else ""
    tiles = ""
    for title, keys in TILE_FIELDS:
        value = next((values[k] for k in keys if k in values), "")
        if not value and title == "Claimed ANC" and values.get("anc type / status", "").casefold().startswith("no active anc"):
            value = "No ANC"
        if not value and title == "Claimed ANC" and item["id"] in NO_DB_FIGURE:
            value = "Maker gives no dB figure"
        if not value and title == "Battery with case" and values.get("buds+case anc on (h)"):
            value = values["buds+case anc on (h)"] + " (ANC on)"
        tiles += ('<div class="eb-tile' + ("" if value else " eb-missing") + '"><span>' + esc(title) + '</span><strong>' +
                  esc(value or "Not confirmed") + '</strong></div>')
    rows = ""
    for field in specs:
        shown = display_spec(field)
        url = clean_url(field.get("source_url"))
        kind = field.get("source_type") or "Source"
        link = ('<a href="' + esc(url) + '" target="_blank" rel="noopener noreferrer nofollow">' + esc(kind) + ' ↗</a>'
                if urlsplit(url).scheme == "https" else esc(kind))
        label = {"ANC type / status": "Noise cancelling (ANC)", "Claimed max ANC": "Claimed ANC depth"}.get(shown["label"], shown["label"])
        rows += ('<tr><th scope="row">' + esc(label) + '</th><td>' + esc(shown["value"]) +
                 '</td><td class="eb-src">' + link + (f'<small>Checked {esc(checked_text)}</small>' if checked_text else "") + '</td></tr>')
    priced = any(item["retailers"][s].get("price_variant") and item["retailers"][s].get("price_inr")
                 for s in ("flipkart", "croma"))
    stores = earbud_stores(item, priced) + "\n" + observation_control(item)
    siblings = [x for x in load_catalogue()["records"] if x["category"] == "accessories" and x["id"] != item["id"]]
    index = int(re.sub(r"\D", "", item["id"]) or 1)
    similar = sorted(siblings, key=lambda x: abs(int(re.sub(r"\D", "", x["id"])) - index))[:4]
    similar_html = "".join(
        '<li><a href="' + esc(model_route(x)) + '">' + esc(display_name(x)) + '<small>' +
        esc(next((str(display_spec(f)["value"]) for f in public_specs(x) if str(f["label"]).casefold() == "anc type / status"), "")) +
        '</small></a></li>' for x in similar)
    checks = "".join("<li>" + esc(c) + "</li>" for c in earbud_checks(item, values))
    body = f'''<p class="cr-crumb"><a href="/">Home</a> / <a href="/accessories/">Accessories</a> / <a href="{esc(list_route("accessories"))}">20 wireless earbuds</a> / {esc(name)}</p>
{EARBUD_STYLE}
<article class="eb-page" data-spec-review="{esc(checked)}">
<section class="eb-hero"><div>
<p class="cr-eyebrow">{esc(item["brand"])} · Wireless earbuds · India</p>
<h1>{esc(name)} specifications in India</h1>
<p class="eb-byline">Specs checked one by one: <time datetime="{esc(checked)}">{esc(checked_text)}</time> · Main source: {esc(item["source_grade"])}</p>
<p class="eb-answer"><strong>Short answer:</strong> {esc(item.get("latest_audit", {}).get("standout") or earbud_answer(item, values))}</p>
</div>{EARBUD_ART}</section>{stores if priced else ""}
<div class="eb-tiles">{tiles}</div>
<section><h2>Specifications and original sources</h2>
<p>{len(specs)} specs, each linked to where we found it. A field no source confirmed is left out rather than guessed. We have not tested these earbuds ourselves.</p>
<div class="cr-scroll"><table class="cr-compare-table eb-table"><thead><tr><th>Spec</th><th>Value</th><th>Source</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section><h2>What to check on this model</h2><ul>{checks}</ul></section>
{"" if priced else stores}
<section><h2>Similar earbuds to compare</h2><ul class="eb-similar">{similar_html}</ul></section>
<p><a href="{esc(list_route("accessories"))}">Compare all 20 wireless earbuds</a></p></article>'''
    description = (name + " specs in India: ANC, drivers, battery, Bluetooth and IP rating, each linked to its source. "
                   "Checked " + checked_text + ".")
    page = doc(name + " specs India", description, route, body, schema(name, route, "accessories"), OBSERVATION_ASSETS)
    if not earbud_indexable(item):
        page = page.replace('name="robots" content="index,follow"', 'name="robots" content="noindex,follow"', 1)
    return page


def redirect_page(target, title):
    url = SITE + target
    return ('<!doctype html><html lang="en-IN"><head><meta charset="utf-8">'
            f'<title>{esc(title)} | Coupon World</title><meta name="robots" content="noindex,follow">'
            f'<link rel="canonical" href="{esc(url)}"><meta http-equiv="refresh" content="0; url={esc(target)}">'
            f'</head><body><p>This page has moved: <a href="{esc(target)}">{esc(title)}</a>.</p></body></html>')


def publish_tv_redirects(destination, records):
    """Keep the legacy research URLs as noindex redirects into the merged TV hub."""
    from python.tv_50_live_page import load_50_rows
    from python.tv_picker import model_journey, model_route as tv_route
    from python.tv_delivery import route_check
    norm = lambda value: re.sub(r"[^a-z0-9]", "", str(value or "").casefold())
    rows = load_50_rows()
    folder = destination / "tvs" / "india-20"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(redirect_page("/tvs/", "Compare smart TVs in India"), encoding="utf-8")
    for item in records:
        code = norm(item.get("model_code"))
        row = next((r for r in rows if code and norm(r.get("code")) == code), None)
        target = tv_route(row) if row else "/tvs/"
        dst = folder / item["id"].lower()
        dst.mkdir(parents=True, exist_ok=True)
        # New series entries without a published India SKU get a full research
        # page, while exact legacy models retain their merged-hub redirect.
        if item.get("id") in {"TV21", "TV22"}:
            route = f'/tvs/india-20/{item["id"].lower()}/'
            dossier_row = next(r for r in rows if tv_route(r) == route)
            page = detail(item).replace("</main>", model_journey(dossier_row, rows, "en") + "</main>", 1)
            delivery = route_check(dossier_row, "en")
            if delivery:
                page = page.replace("</h1>", "</h1>" + delivery, 1)
        else:
            page = redirect_page(target, display_name(item))
        (dst / "index.html").write_text(page, encoding="utf-8")
    hub = destination / "tvs" / "index.html"
    if hub.exists():
        html = hub.read_text(encoding="utf-8")
        links = ('<section class="cr-guidance"><h2>New Acerpure Luxone research</h2>'
                 '<p>See the <a href="/tvs/india-20/tv21/">Acerpure Luxone 85-inch QD Mini LED TV price and specifications</a> '
                 'and <a href="/tvs/india-20/tv22/">Acerpure Luxone 100-inch QD Mini LED TV price and specifications</a>. '
                 'These are source-backed research pages; exact model codes, live stock and some technical fields remain to be confirmed.</p></section>')
        if "New Acerpure Luxone research" not in html:
            hub.write_text(html.replace("</main>", links + "</main>", 1), encoding="utf-8")


def publish_workbook_catalogue(destination):
    data=load_catalogue()
    urls=[]
    detail_urls=[]
    publish_tv_redirects(destination,[x for x in data["records"] if x["category"]=="tvs"])
    detail_urls.extend(SITE+model_route(x) for x in data["records"]
                       if x.get("id") in {"TV21", "TV22"})
    for cat in ("accessories",):
        subset=[x for x in data["records"] if x["category"]==cat]
        folder=ROUTES[cat][0]
        folderroot=destination / cat / folder
        folderroot.mkdir(parents=True,exist_ok=True)
        (folderroot/"index.html").write_text(hub(cat,subset),encoding="utf-8")
        url=SITE+list_route(cat)
        urls.append(url)
        for item in subset:
            dst=folderroot/item["id"].lower()
            dst.mkdir(parents=True,exist_ok=True)
            (dst/"index.html").write_text(detail(item),encoding="utf-8")
            if cat == "accessories" and earbud_indexable(item):
                detail_urls.append(SITE+model_route(item))
        # Link the list on the existing source-reviewed hub without altering
        # its curated manufacturer-only records or its static model pages.
        oldhub=destination / cat / "index.html"
        html=oldhub.read_text(encoding="utf-8")
        insertion='<section class="cr-guidance"><h2>Expanded India research list</h2>' \
            '<p>Explore <a href="'+list_route(cat)+'">the 20-model India '+ \
            ('TV' if cat=="tvs" else 'earbuds')+ \
            ' comparison</a> with Amazon, Flipkart and Croma links and dated Flipkart/Croma price ' \
            'references where recorded. Not current stock or verified purchase offers.</p></section>'
        if 'Expanded India research list' not in html:
            html=html.replace("</main>",insertion+"</main>",1)
            oldhub.write_text(html,encoding="utf-8")
    ns="http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns)
    sitemap=destination/"sitemap.xml"
    tree=ET.parse(sitemap);root=tree.getroot()
    existing={str(e.text) for e in root.findall(f"{{{ns}}}url/{{{ns}}}loc")}
    # Only the two fully researched Luxone pages and substantive list pages are
    # indexable; legacy workbook detail pages remain noindex.
    for url in urls + detail_urls:
        # Idempotent regeneration: the collection page may already be in the sitemap
        # after a prior publish. Do not add a duplicate entry on visual-only updates.
        if url in existing:
            continue
        node=ET.SubElement(root,f"{{{ns}}}url")
        ET.SubElement(node,f"{{{ns}}}loc").text=url
    for entry in root.findall(f"{{{ns}}}url"):
        loc = entry.findtext(f"{{{ns}}}loc") or ""
        if loc.startswith(SITE+"/tvs/india-20/") and not loc.endswith(("/tv21/", "/tv22/")):
            root.remove(entry)
    tree.write(sitemap,encoding="utf-8",xml_declaration=True)
    print("Expanded research: 22 TVs + 20 earbuds; /tvs/india-20/ merged into /tvs/ (redirect pages)")
    return urls

if __name__=="__main__":
    print(load_catalogue()["counts"])


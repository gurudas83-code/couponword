"""Publish the 5 December India audit on the existing under-₹15k research lane."""
from __future__ import annotations

from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from python.tecno_pova_curve_price_first import supports as _tecno_pova_curve_price_first_supported
from python.moto_g45_price_first import supports as _moto_g45_price_first_supported
from python.realme_p1_price_first import supports as _realme_p1_price_first_supported
from python.poco_x6_neo_price_first import supports as _poco_x6_neo_price_first_supported
from python.infinix_note_40x_price_first import supports as _note_40x_price_first_supported
from python.infinix_note_40_price_first import supports as _note_40_price_first_supported
from python.galaxy_a16_price_first import supports as _galaxy_a16_price_first_supported
from python.galaxy_m36_price_first import supports as _galaxy_m36_price_first_supported
from python.product_artwork import GENERIC_CAPTION
from python.redmi_15_price_first import supports as _redmi_15_price_first_supported
from python.under_15000_buyer_panel import card_spec_summary, listing_observation
from python.under_15000_standouts import AUDIT_USE, STYLE as STANDOUT_STYLE, standout
from python.under_15000_current_pages import DATA as CURRENT_SHORTLIST, MODEL_SUMMARY_STYLE, SITE, esc, page
from scripts.sitemap_canonical_audit import PageMetadata

SOURCE = Path(__file__).resolve().parents[1] / "data" / "india_18_budget_phone_audit.json"
AUDIT_FEED = "india_18_budget_phone_research"
AUDIT_IMAGE = "/assets/phone-illustrations/india-budget-audit-3d.webp"
AUDIT_IMAGE_ALT = "Generic smartphone rendered as a 3D illustration"

AUDIT_IMAGE_LABEL = GENERIC_CAPTION
VISUAL_STYLE = """<style id="india-budget-audit-visual">
.audit-phone-name-row{display:flex;align-items:center;justify-content:space-between;gap:clamp(.55rem,2vw,1.2rem)}
.audit-phone-name-row h1,.audit-phone-name-row h4{min-width:0;margin:.35rem 0;overflow-wrap:anywhere}
.audit-phone-illustration{flex:0 0 104px;max-width:40%;margin:0;text-align:center}
.audit-phone-name-detail .audit-phone-illustration{flex-basis:128px}
.audit-phone-illustration img{display:block;width:100%;height:auto;border-radius:.62rem}
.audit-phone-illustration figcaption{font-size:.69rem;line-height:1.25;color:#4b5b55;margin-top:.28rem}
</style>"""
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
    if model["slug"] == "poco-m7-pro-5g" and key == "connectivity":
        return [("https://www.poco.in/product-details/M7Pro", "POCO India documented bands"),
                (model["manufacturer"], SOURCE_LABELS["manufacturer"])]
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


def _availability_text(value: str) -> str:
    if value in DELIVERY and value != "Delivery shown":
        return "Retailer inventory signal displayed"
    return value


def _listing_note(value: str) -> str:
    # Preserve dated seller evidence without copying scarcity/urgency language
    # as a claim that a quantity remains available now.
    value = re.sub(r"(?i)\b(?:only\s+)?(?:\d+|one|two)\s+left\b", "an inventory signal", value)
    return re.sub(r"(?i)\blimited stock\b", "a seller inventory signal", value)


def _takeaway(model: dict) -> str:
    short, fit, caveat, key = AUDIT_USE[model["slug"]]
    url, _ = _spec_sources(model, key)[0]
    return standout(short, fit, caveat, _link(url, "Feature evidence"))


# Exact editorial opt-ins; do not change the source data, raw rows or photos.
BUYER_FLOW = {
    "moto-g45-5g": ("About 183 g", "Can I use a microSD card with two SIMs?",
        "No. The microSD card uses the second SIM position. Both RAM variants have 128 GB of internal storage.",
        "https://www.motorola.in/smartphones-moto-g-45-5g/p?skuId=536"),
    "realme-p1-5g": ("About 188 g", "Does Dynamic RAM add physical RAM?",
        "No. The 6 GB / 128 GB variant has 6 GB of physical RAM. Dynamic RAM uses some of the phone’s storage.",
        "https://www.realme.com/in/realme-p1-5g/specs"),
    "poco-m7-pro-5g": ("190 g", "Does optical stabilization freeze a moving subject?",
        "No. OIS can reduce blur from hand movement, but it cannot stop motion from the subject.",
        "https://www.mi.com/global/product/poco-m7-pro-5g/specs/"),
    "poco-m7-5g": ("About 205.39 g", "Does the supplied 33 W adapter make the phone charge at 33 W?",
        "No. The reviewed India listing rates the phone at up to 18 W; 33 W is the adapter’s rating.",
        "https://www.flipkart.com/poco-m7-5g-satin-black-128-gb/p/itm6bd5e3075275f"),
}


# Presentation only: the audit ledger, price history and finder are not changed.
DETAIL_COMPACT = {
    "moto-g45-5g": {
        "chipset": [("chipset", "Processor", "Snapdragon 6s Gen 3, 6 nm")],
        "display": [("display_refresh_max_hz", "Display refresh rate", "Up to 120 Hz")],
        "memory": [("storage_options", "India RAM and storage options", "4 GB / 128 GB or 8 GB / 128 GB")],
        "rear_camera_description": [("rear_main_mp", "Main camera", "50 MP with PDAF")],
        "battery_and_charging": [("battery_mah_typical", "Battery capacity", "5,000 mAh"),
                                 ("charge_protocol", "Charging protocols", "QC / USB Power Delivery")],
        "connectivity": [("network_support", "India 5G bands", "n1/n3/n5/n7/n8/n20/n28/n38/n40/n41/n77/n78")],
        "build_and_sensors": [("colours", "Colours", "Brilliant Blue, Brilliant Green, Viva Magenta")],
    },
    "realme-p1-5g": {
        "chipset": [("chipset", "Processor", "Dimensity 7050")],
        "display": [("display_refresh_max_hz", "Display refresh rate", "Up to 120 Hz")],
        "memory": [("india_variant_pairs", "India RAM and storage options", "6 GB / 128 GB and 8 GB / 256 GB at launch; 8 GB / 128 GB also listed")],
        "rear_camera_description": [("rear_main_mp", "Main camera", "50 MP main + 2 MP monochrome secondary camera"),
                                    ("front_mp", "Front camera", "16 MP")],
        "battery_and_charging": [("battery_mah_typical", "Battery capacity", "5,000 mAh typical")],
        "connectivity": [("network_support", "India 5G SA bands", "n1/n3/n5/n8/n28A/n40/n41/n77/n78"),
                         ("dual_standby", "SIM standby", "Dual standby"),
                         ("wifi", "Wi-Fi", "Dual-band"),
                         ("wired_audio", "Headphone jack", "3.5 mm"),
                         ("fingerprint", "Fingerprint sensor", "In-display")],
        "build_and_sensors": [("dimensions", "Dimensions (H × W × D)", "162.95 × 75.45 × approximately 7.97 mm")],
    },
    "poco-m7-pro-5g": {
        "display": [("display_type", "Display type", "6.67-inch AMOLED"),
                    ("display_resolution", "Display resolution", "2400 × 1080 pixels"),
                    ("display_refresh_max_hz", "Display refresh rate", "Up to 120 Hz"),
                    ("display_protection", "Display protection", "Gorilla Glass 5"),
                    ("display_hdr", "Display video formats", "HDR10+ / Dolby Vision")],
        "memory": [],
        "rear_camera_description": [("rear_main_mp", "Main camera", "50 MP with OIS + 2 MP secondary camera")],
        "battery_and_charging": [("battery_mah_typical", "Battery capacity", "5,110 mAh typical"),
                                 ("wired_charge_reference", "Wired charging", "Up to 45 W")],
        "connectivity": [("network_support", "India 5G bands", "SA n1/n3/n5/n8/n28/n40/n78; NSA n1/n3/n8/n40/n78"),
                         ("wired_audio", "Headphone jack", "3.5 mm"),
                         ("speaker_system", "Speakers", "Stereo with Dolby Atmos"),
                         ("fingerprint", "Fingerprint sensor", "In-display")],
        "build_and_sensors": [("dimensions", "Dimensions (H × W × D)", "162.4 × 75.7 × 7.99 mm"),
                              ("colours", "Colours", "Lunar Dust, Lavender Frost, Olive Twilight")],
    },
    "poco-m7-5g": {
        "chipset": [("chipset", "Processor", "Snapdragon 4 Gen 2")],
        "display": [("display_touch_sampling", "Touch sampling rate", "Up to 240 Hz")],
        "memory": [("storage_expansion", "Expandable storage", "Up to 1 TB; the unlocked Satin Black 6 GB / 128 GB listing specifies a dedicated microSD slot")],
        "rear_camera_description": [("rear_main_mp", "Main camera", "50 MP Sony IMX852, with an auxiliary rear camera")],
        "battery_and_charging": [("battery_mah_typical", "Battery capacity", "5,160 mAh typical")],
        "connectivity": [("network_support", "Mobile network", "5G SA / NSA, dual SIM and 4G VoLTE"),
                         ("positioning", "Positioning", "GPS"),
                         ("wired_audio", "Headphone jack", "3.5 mm"),
                         ("fingerprint", "Fingerprint sensor", "Side-mounted")],
        "build_and_sensors": [("dimensions", "Dimensions (H × W × D)", "171.88 × 77.8 × 8.22 mm"),
                              ("colours", "Colours", "Satin Black, Mint Green, Ocean Blue")],
    },
}
DETAIL_DECISIONS = {
    "moto-g45-5g": (
        "You want stereo speakers, a headphone jack and the option of 8 GB physical RAM.",
        "You need a sharper Full HD+ screen, an ultrawide camera or more than the single Android upgrade promised at launch.",
        (("How many Android updates did Motorola promise?", "One major upgrade to Android 15 and three years of security maintenance from launch.", None),
         ("Does the India box have a charger?", "The exact Brilliant Green 8 GB / 128 GB listing includes a 20 W adapter; handset input is rated up to 18 W. Verify what the selected seller will send.", "listing"))),
    "realme-p1-5g": (
        "You want a flat Full HD+ AMOLED display and up to 45 W wired charging.",
        "You need a dedicated ultrawide lens, a confirmed OIS feature or a verified India support end date.",
        (("Does the P1 5G take a microSD card?", "realme India lists two nano-SIM slots but does not specify microSD expansion here. Choose internal storage without relying on a card.", "manufacturer"),
         ("Is a charger included in the standard India box?", "Yes. realme India lists a power adapter, cable, protective case and screen film. It lists up to 45 W phone charging separately; check the selected seller’s pack for the precise adapter rating.", "manufacturer"))),
    "poco-m7-pro-5g": (
        "You want a Full HD+ AMOLED display and OIS on the main camera for steadier handheld shots.",
        "You need 4K video, a dedicated ultrawide lens, or verified simultaneous use of two SIMs and a microSD card.",
        (("Can the rear camera record 4K?", "No 4K mode is documented for the reviewed India listing; rear main video is listed up to 1080p at 30 fps.", "listing"),
         ("Can I use two SIMs and microSD at once?", "The Lunar Dust listing gives inconsistent tray details, and the global maker sheet describes a shared tray. Confirm the exact India tray before buying.", "listing"),
         ("Does this Lunar Dust listing include a 45 W charger?", "Yes, the exact 6 GB / 128 GB listing names a 45 W charger. Confirm the selected seller and condition.", "listing"))),
    "poco-m7-5g": (
        "You want a large 120 Hz-class screen, a headphone jack and an unlocked India model.",
        "You want a compact phone, Full HD+ or AMOLED, a dedicated ultrawide camera, or confirmed OIS.",
        (("What's the difference between unlocked and Airtel prepaid listings?", "The listing reviewed here is unlocked. Before ordering, make sure the selected title does not say Locked with Airtel Prepaid.", "listing"),
         ("Is the card slot separate from the SIM tray positions?", "The exact unlocked Satin Black listing specifies a dedicated microSD slot, up to 1 TB. Check the selected variant if you need both SIMs and the card.", "listing"),
         ("What software support was reported at the India launch?", "Two Android upgrades and four years of security updates from launch were reported, not from the purchase date.", "reporting"))),
}


def _compact_detail_specs(entries, model):
    slug = model["slug"]
    tagged = DETAIL_COMPACT[slug]
    rows = []
    for entry in entries:
        key = entry["key"]
        if key == "os_and_updates":
            # The granular comparison_software row carries the same commitment or caveat.
            continue
        if key == "gpu" and slug in {"moto-g45-5g", "realme-p1-5g", "poco-m7-5g"}:
            if slug == "moto-g45-5g":
                entry = dict(entry, value="Qualcomm Adreno 619 on the exact India listing; Qualcomm’s brief names the Adreno family without a number.", source=model["listing"], source_label="Exact Brilliant Green India listing")
            elif slug == "realme-p1-5g":
                entry = dict(entry, value="Arm Mali-G68 MC4", source=model["manufacturer"], source_label="realme India specifications")
            else:
                entry = dict(entry, value="Qualcomm Adreno; the earlier audit recorded 613, but the manufacturer and the exact listing reviewed do not confirm the number.")
        if slug == "poco-m7-pro-5g" and entry["label"] in {"Bluetooth", "Wi-Fi", "USB OTG"}:
            value = {"Bluetooth": "Bluetooth 5.3", "Wi-Fi": "Wi-Fi 5 (2.4 GHz and 5 GHz)",
                     "USB OTG": "Supported"}[entry["label"]]
            entry = dict(entry, value=value + " on the reviewed Lunar Dust 6 GB / 128 GB India listing.", source=model["listing"], source_label="Exact Lunar Dust India listing")
        if slug == "poco-m7-pro-5g":
            if entry["label"] in {"Physical RAM", "RAM type", "Storage technology"}:
                # Exact pairings and both technologies are in Storage configurations.
                continue
            if entry["label"] == "Rear ultrawide":
                entry = dict(entry, value="No dedicated rear ultrawide on the reviewed India model.")
        if slug == "realme-p1-5g":
            if entry["label"] == "India storage options":
                # The exact India RAM/storage pairs above already carry both capacities.
                continue
            if entry["label"] == "Rear ultrawide":
                entry = dict(entry, value="No dedicated rear ultrawide on the reviewed India model.")
        if key in LABELS and key in tagged:
            rows.extend(dict(entry, key=k, label=l, value=v) for k, l, v in tagged[key])
        else:
            rows.append(entry)
    if slug == "poco-m7-pro-5g":
        rows.append({"key": "sim_type", "label": "SIM / microSD tray",
                     "value": "POCO’s global sheet lists a shared SIM / microSD slot. The Lunar Dust India retailer fields disagree, so simultaneous use of two SIMs and a microSD card is not verified.",
                     "source": model["manufacturer"], "source_label": "POCO global tray specifications"})
    return rows


def _detail(model: dict, checked: str, *, gpu=None, card=None) -> str:
    has_amazon_listing = any(
        urlsplit(model[key]).hostname in {"amazon.in", "www.amazon.in"}
        for key in ("listing", "secondary_listing") if model[key]
    )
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
    if gpu:
        from python.phone_graphics_evidence import display_label, short_gpu
        specs += (f'<tr><th scope="row">GPU</th><td>{esc(short_gpu(gpu))}</td>'
                  f'<td>{_link(gpu["source_url"], display_label(gpu))}</td></tr>')
    from python.spec_sheet import render as render_spec_sheet, tiles as render_spec_tiles
    from python.phone_spec_completeness_reviews import extra_spec_entries
    entries = [{"key": key, "label": LABELS[key], "value": model["specifications"][key],
                "source": _spec_sources(model, key)[0][0], "source_label": _spec_sources(model, key)[0][1]}
               for key in LABELS]
    if gpu:
        from python.phone_graphics_evidence import display_label as gpu_label, short_gpu as gpu_short
        entries.append({"key": "gpu", "label": "GPU", "value": gpu_short(gpu), "source": gpu["source_url"],
                        "source_label": gpu_label(gpu)})
    entries += extra_spec_entries(card or {})
    flow = BUYER_FLOW.get(model["slug"])
    if flow:
        tiles = render_spec_tiles(entries, extra_tiles=(("software", "OS at launch", "Android 14", ""),
                                                       ("build", "Weight", flow[0], "")))
        sheet = render_spec_sheet(_compact_detail_specs(entries, model),
                                  sources_heading="Documented hardware and software sources",
                                  show_tiles=False, show_badges=False)
        sheet = sheet.replace('<div class="cw-spec-sheet">', '<div class="cw-spec-sheet">' + tiles, 1)
    else:
        sheet = render_spec_sheet(entries, sources_heading="Documented hardware and software sources")
    if model["slug"] == "infinix-note-40-5g" and _note_40_price_first_supported(model, checked):
        from python.infinix_note_40_price_first import detail
        return detail(model, checked, HUB, sheet, sources, image=AUDIT_IMAGE,
                      alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "infinix-note-40x-5g" and _note_40x_price_first_supported(model, checked):
        from python.infinix_note_40x_price_first import detail
        return detail(model, checked, HUB, sheet, sources, image=AUDIT_IMAGE,
                      alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "poco-x6-neo-5g" and _poco_x6_neo_price_first_supported(model, checked):
        from python.poco_x6_neo_price_first import detail
        return detail(model, checked, HUB, sheet, sources, image=AUDIT_IMAGE,
                      alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "realme-p1-5g":
        observation = listing_observation("realme-p1-5g")
        if _realme_p1_price_first_supported(model, observation):
            from python.realme_p1_price_first import detail
            return detail(model, HUB, sheet, sources, observation=observation, image=AUDIT_IMAGE,
                          alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "moto-g45-5g":
        observation = listing_observation("moto-g45-5g")
        if _moto_g45_price_first_supported(model, observation):
            from python.moto_g45_price_first import detail
            return detail(model, HUB, sheet, sources, observation=observation, image=AUDIT_IMAGE,
                          alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "tecno-pova-curve-5g" and _tecno_pova_curve_price_first_supported(model, checked):
        from python.tecno_pova_curve_price_first import detail
        return detail(model, checked, HUB, sheet, sources, image=AUDIT_IMAGE,
                      alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "samsung-galaxy-a16-5g" and _galaxy_a16_price_first_supported(model, checked):
        from python.galaxy_a16_price_first import detail
        return detail(model, checked, HUB, sheet, sources, image=AUDIT_IMAGE,
                      alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "samsung-galaxy-m36-5g" and _galaxy_m36_price_first_supported(model, checked):
        from python.galaxy_m36_price_first import detail
        return detail(model, checked, HUB, sheet, sources, image=AUDIT_IMAGE,
                      alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "redmi-15-5g" and _redmi_15_price_first_supported(model, checked):
        from python.redmi_15_price_first import detail
        return detail(model, checked, HUB, sheet, sources, image=AUDIT_IMAGE,
                      alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "redmi-15c-5g":
        from python.redmi_15c_price_first import detail
        return detail(model, checked, HUB, sheet, sources, image=AUDIT_IMAGE,
                      alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "lava-virat-v1-5g":
        from python.lava_virat_v1_price_first import detail
        return detail(model, checked, HUB, sheet, sources, image=AUDIT_IMAGE,
                      alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "iqoo-z9x-5g":
        from python.iqoo_z9x_price_first import detail
        return detail(model, checked, HUB, sheet, sources, image=AUDIT_IMAGE,
                      alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "samsung-galaxy-m35-5g":
        from python.galaxy_m35_price_first import detail
        return detail(model, checked, HUB, sheet, sources, image=AUDIT_IMAGE,
                      alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "cmf-phone-1":
        from python.cmf_phone_1_price_first import detail
        return detail(model, checked, HUB, sheet, sources, image=AUDIT_IMAGE,
                      alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "poco-m7-pro-5g":
        from python.poco_m7_pro_price_first import detail
        observation = listing_observation("poco-m7-pro-5g")
        if not observation:
            raise RuntimeError("Missing reviewed POCO M7 Pro India listing observation")
        return detail(model, checked, HUB, sheet, sources, observation=observation,
                      image=AUDIT_IMAGE, alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "poco-m7-5g":
        from python.poco_m7_price_first import detail
        observation = listing_observation("poco-m7-5g")
        if not observation:
            raise RuntimeError("Missing reviewed POCO M7 India listing observation")
        return detail(model, checked, HUB, sheet, sources, observation=observation,
                      image=AUDIT_IMAGE, alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    if model["slug"] == "iqoo-z10x-5g":
        from python.iqoo_z10x_price_first import detail
        return detail(model, checked, HUB, sheet, sources, image=AUDIT_IMAGE,
                      alt=AUDIT_IMAGE_ALT, caption=AUDIT_IMAGE_LABEL)
    buyer = """<section id="buyer-verdict"><h2>Who should buy the Galaxy M35 5G?</h2>
<p><strong>Consider it if you want a 120 Hz Super AMOLED screen and a large battery, and do not mind a heavier phone.</strong> Samsung India lists 6,000 mAh typical and 222 g for the reviewed 6 GB / 128 GB India model. Typical capacity is not tested runtime. <a href="https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m35-5g-gray-128gb-sm-m356bzabins/">Samsung India M35 specifications</a>.</p>
<h3>Which India variant?</h3><p>Compare 6 GB / 128 GB, 8 GB / 128 GB and 8 GB / 256 GB. Pay for 256 GB if you often store videos offline, or compare the 128 GB versions if you only need more physical RAM. <a href="https://news.samsung.com/in/samsung-unveils-galaxy-m35-5g-with-segment-leading-monster-features-in-india">Samsung India launch variants</a>.</p>
<h3 id="buyer-comparison">Galaxy M35 or Galaxy M36?</h3><p>The <a href="/phones/under-15000/samsung-galaxy-m36-5g/">M36 5G</a> is the lighter option at 197 g for the reviewed India 6 GB variant, with a listed 5,000 mAh battery. Both list 120 Hz Super AMOLED and 25 W charging. Choose based on the weight and battery trade-off, then compare exact retail variants. <a href="https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m36-5g-velvet-black-128gb-sm-m366bzkdins/">Samsung India M36 specifications</a>.</p>
<h3>Is the 25 W charger included?</h3><p>Samsung says the compatible 25 W wall charger is sold separately. Match the seller’s exact pack. The 6,000 mAh figure above is typical; a separate minimum rating was not used here because the reviewed manufacturer figures did not agree.</p></section>""" if model["slug"] == "samsung-galaxy-m35-5g" else ""
    if model["slug"] == "iqoo-z10x-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the iQOO Z10x 5G?</h2>
<p>Consider it if you want a large battery and Full HD+ text without moving up to an AMOLED model. iQOO India lists a 6,500 mAh typical battery and up to 44 W wired charging. The audited 6 GB + 128 GB OEM listing was above ₹15,000, so do not assume the phone fits this budget today.</p>
<h3>Which India variant?</h3><p>Choose 6 GB + 128 GB if you keep few large apps, 8 GB + 128 GB for extra physical RAM, or 8 GB + 256 GB if you need more room for recordings. Listed variants are not stock confirmations.</p>
<h3 id="buyer-comparison">iQOO Z10x 5G vs iQOO Z9x 5G</h3><p>Both list up to 44 W, but the <a href="/phones/under-15000/iqoo-z9x-5g/">Z9x 5G</a> lists 6,000 mAh typical and weighs 199 g, versus 6,500 mAh typical and 204 g on the Z10x. Compare exact variants and payable prices rather than assuming longer use from capacity alone.</p>
<details><summary>Is 6,500 mAh the rated minimum?</summary><p>No. The manufacturer labels 6,500 mAh as typical and does not specify a separate rated minimum on the India specification page.</p></details>
<p><a href="https://www.iqoo.com/in/products/param/z10x">iQOO India specifications</a> · <a href="https://shop.iqoo.com/in/product/2062?skuId=8370">India variant choices</a> · <a href="https://www.iqoo.com/in/products/param/z9x_5g">iQOO India Z9x specifications</a></p></section>"""
    if model["slug"] == "redmi-15c-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the Redmi 15C 5G?</h2>
<p><strong>Consider it if you want a large 120 Hz-capable screen and an included 33 W charger.</strong> It is a 6.9-inch HD+ panel, not Full HD+. The India phone lists 6,000 mAh typical and up to 10 W wired reverse charging for compatible devices.</p>
<h3>Which India variant?</h3><p>4 GB, 6 GB and 8 GB are the physical RAM options; all include 128 GB. Compare the 6 GB and 8 GB versions for multitasking rather than buying more RAM to get extra storage.</p>
<h3 id="buyer-comparison">Redmi 15C 5G vs Redmi 17C 5G</h3><p>Both India phones list 6,000 mAh typical, a 33 W in-box charger and 10 W wired reverse. The <a href="/phones/new-india-mobiles/redmi-17c-5g/">17C</a> starts on Android 16 versus Android 15 on 15C, but Xiaomi India lists only up to 6 GB physical RAM on 17C. Choose based on software or memory, not a battery figure they share.</p>
<p><a href="https://www.mi.com/in/product/redmi-15c-5g/specs/">Xiaomi India 15C specs</a> · <a href="https://www.mi.com/in/product/redmi-17c-5g/specs/">Xiaomi India 17C specs</a></p></section>"""
    if model["slug"] == "redmi-15-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the Redmi 15 5G?</h2>
<p><strong>Consider it if you want a larger battery and sharper text than on the 15C.</strong> Xiaomi India lists 7,000 mAh typical and a 6.9-inch Full HD+ display, with up to 144 Hz limited to supported apps. The supplied charger is 33 W; 18 W refers to reverse charging a compatible device, not charging the phone.</p>
<h3>Which India variant?</h3><p>Choose 6 GB + 128 GB for lighter storage use, or 8 GB + 256 GB for more physical RAM and local storage. Do not treat the historical launch price as today's checkout price.</p>
<h3 id="buyer-comparison">Redmi 15 5G vs Redmi 15C 5G</h3><p>The <a href="/phones/under-15000/redmi-15c-5g/">15C 5G</a> has a 6,000 mAh typical battery and an HD+ screen. Both variants list a 33 W in-box charger, but wired reverse charging is up to 18 W on 15 and 10 W on 15C. These are specifications, not runtime or charge-time tests.</p>
<p><a href="https://www.mi.com/in/product/redmi-15-5g/specs/">Xiaomi India Redmi 15 specifications</a> · <a href="https://www.mi.com/in/product/redmi-15c-5g/specs/">Xiaomi India Redmi 15C specifications</a></p></section>"""
    if model["slug"] == "moto-g45-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the Moto G45 5G?</h2>
<p><strong>Consider it if you want stereo speakers but still use wired headphones.</strong> Motorola India lists a 3.5 mm jack, Snapdragon 6s Gen 3, and a 6.5-inch HD+ IPS screen at up to 120 Hz. The resolution is 1600 × 720, not Full HD+.</p>
<h3>Which India variant?</h3><p>The 4 GB + 128 GB and 8 GB + 128 GB options have the same internal storage. Choose 8 GB if you switch between apps often or specifically want the Smart Connect feature listed for that variant at launch. An added microSD card uses the second SIM position.</p>
<h3 id="buyer-comparison">Moto G45 5G vs Moto G34 5G</h3><p>Both are 120 Hz-class HD+ phones with stereo speakers. The <a href="/phones/under-15000/moto-g34-5g/">G34</a> uses Snapdragon 695; the G45 uses Snapdragon 6s Gen 3. Match the physical RAM and checkout price on the listing; processor names alone do not prove a speed advantage.</p>
<p><a href="https://www.motorola.in/smartphones-moto-g-45-5g/p?skuId=536">Motorola India G45 specifications</a> · <a href="https://bwi-api-react.businesswireindia.com/Uploads/news-multimedia/documents/8f34a50f-1154-439f-ad69-e73368e2e02a.pdf">Motorola India launch variant footnote</a> · <a href="https://www.flipkart.com/motorola-g34-5g-charcoal-black-128-gb/p/itmcf3922f5c94b2">Exact India Moto G34 listing</a></p></section>"""
    if model["slug"] == "moto-g34-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the Moto G34 5G?</h2>
<p><strong>Consider it if you want 5G and stereo audio and are comfortable with an HD+ screen.</strong> The Snapdragon 695 powers the reviewed India model; its 120 Hz-capable LCD is 1600 × 720. Refresh rate does not make it Full HD+.</p>
<h3>Which India variant?</h3><p>The reviewed India listings show 4 GB + 128 GB and 8 GB + 128 GB. Storage is the same, so choose 8 GB only if you need more physical RAM for apps; advertised RAM Boost is not additional physical memory.</p>
<h3 id="buyer-comparison">Moto G34 5G vs Moto G45 5G</h3><p>The <a href="/phones/under-15000/moto-g45-5g/">G45</a> also has an up-to-120 Hz HD+ display and stereo speakers. It uses Snapdragon 6s Gen 3 instead of the G34's Snapdragon 695. Check the exact variant and the delivered price rather than assuming one processor is faster from its name.</p>
<p><a href="https://www.flipkart.com/motorola-g34-5g-ocean-green-128-gb/p/itm3420a8e79e129">India Moto G34 4/128 listing</a> · <a href="https://www.flipkart.com/motorola-g34-5g-charcoal-black-128-gb/p/itmcf3922f5c94b2">India Moto G34 8/128 listing</a> · <a href="https://www.motorola.in/smartphones-moto-g-45-5g/p?skuId=536">Motorola India G45 specifications</a></p></section>"""
    if model["slug"] == "samsung-galaxy-m36-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the Galaxy M36 5G?</h2>
<p><strong>Consider it if you want a lighter Samsung AMOLED phone with a stabilized main camera and longer stated software support.</strong> The reviewed India handset weighs 197 g, has a 120 Hz Full HD+ AMOLED display and a 50 MP main camera with OIS. Samsung announced six OS generations and six years of security support from launch, not from purchase.</p>
<h3>Which India variant?</h3><p>6 GB + 128 GB and 8 GB + 128 GB have the same storage; the latter adds physical RAM. Choose 8 GB + 256 GB if you want more space without using the hybrid slot for microSD.</p>
<h3 id="buyer-comparison">Galaxy M36 5G vs Galaxy M35 5G</h3><p>The <a href="/phones/under-15000/samsung-galaxy-m35-5g/">M35</a> weighs 222 g and lists a 6,000 mAh typical battery. M36 is lighter and Samsung India specifies 5,000 mAh typical / 4,905 mAh rated. Both list 25 W charging and sell the matching wall adapter separately. Capacity is not a runtime measurement.</p>
<p><a href="https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m36-5g-velvet-black-128gb-sm-m366bzkdins/">Samsung India M36 8/128</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m36-5g-serene-green-256gb-sm-m366blggins/">India M36 8/256</a> · <a href="https://news.samsung.com/in/samsung-launches-galaxy-m36-5g-in-india-introduces-advanced-ai-innovations-in-mid-segment-smartphones">India launch policy and variants</a></p></section>"""
    if model["slug"] == "realme-p1-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the realme P1 5G?</h2>
<p><strong>Consider it for an FHD+ 120 Hz AMOLED screen and up to 45 W wired charging.</strong> This is the India P1 with Dimensity 7050, not the P1 Pro or P1 Speed. realme lists 5,000 mAh typical and 4,880 mAh rated, not measured runtime.</p>
<h3>Which India variant?</h3><p>Choose 6 GB + 128 GB for standard use or look for 8 GB + 128 GB at the same storage. The reviewed India listing also shows 8 GB + 256 GB for more storage; that is not confirmation of current stock. Dynamic RAM uses storage and is separate from physical RAM.</p>
<h3 id="buyer-comparison">realme P1 5G vs realme 14x 5G</h3><p>Choose P1 for the FHD+ AMOLED screen. The <a href="/phones/under-15000/realme-14x-5g/">14x</a> lists an HD+ display, 6,000 mAh typical and IP69 under laboratory tests. Both list 45 W charging. Choose by screen, capacity or documented ingress rating rather than assuming one is a better deal.</p>
<p><a href="https://www.realme.com/in/realme-p1-5g/specs">realme India P1 specifications</a> · <a href="https://www.flipkart.com/realme-p1-5g-phoenix-red-256-gb/p/itm855b3041eb227">Exact India P1 8 GB / 256 GB listing</a> · <a href="https://www.realme.com/in/realme-14x-5g/specs">India 14x 5G comparison</a></p></section>"""
    if model["slug"] == "tecno-pova-curve-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the TECNO POVA Curve 5G?</h2>
<p><strong>Consider it if you want a curved 144 Hz AMOLED screen without a heavy handset.</strong> TECNO lists 177 g, 7.45 mm thickness and 5,500 mAh. Refresh rate is a screen specification, not a guarantee that every game runs at 144 frames per second. <a href="https://pova.me/products/pova-curve">TECNO POVA Curve model specifications</a>.</p>
<h3>Which India variant?</h3><p>Match the exact memory option at checkout. One India retail page groups multiple memory options and can change its heading when you choose a SKU. A 6 GB / 128 GB listing is not interchangeable with an 8 GB / 256 GB listing. <a href="https://www.flipkart.com/tecno-pova-curve-5g-geek-black-128-gb/p/itma403c7d655267">Reviewed India selector</a>.</p>
<h3 id="buyer-comparison">POVA Curve or POCO M7 Pro?</h3><p>Compare the <a href="/phones/under-15000/poco-m7-pro-5g/">M7 Pro</a> if a stabilized main camera matters more than the curved panel. Do not pick by refresh rate alone. Compare how the edges feel in your hand and check the exact payable price.</p>
<h3>Is this the POVA Curve 2?</h3><p>No. TECNO lists the Curve 2 separately. Its specifications should not be reused for this original POVA Curve.</p></section>"""
    if model["slug"] == "iqoo-z9x-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the iQOO Z9x 5G?</h2>
<p><strong>Consider it for a Full HD+ LCD, stereo speakers and up to 44 W wired charging in a 199 g phone.</strong> iQOO lists 6,000 mAh typical and 5,870 mAh minimum for India; neither is a runtime measurement. <a href="https://www.iqoo.com/in/products/param/z9x_5g">iQOO India specifications</a>.</p>
<h3>Which India variant?</h3><p>India lists 4 GB, 6 GB and 8 GB of physical RAM, all with 128 GB internal storage. A refurbished listing is not the same as a new handset, so compare condition and warranty as well as RAM. <a href="https://shop.iqoo.com/in/product/2045">Official India Z9x listing</a>.</p>
<h3 id="buyer-comparison">Z9x 5G or Z10x 5G?</h3><p>The <a href="/phones/under-15000/iqoo-z10x-5g/">Z10x 5G</a> lists 6,500 mAh typical and has a 256 GB option. Pick the Z9x if it is meaningfully cheaper in the same condition and 128 GB is enough. <a href="https://www.iqoo.com/in/products/param/z10x">iQOO India Z10x specifications</a>.</p>
<h3>Are all RAM options also larger-storage options?</h3><p>No. The reviewed Z9x India specification shows 128 GB for the 4 GB, 6 GB and 8 GB memory choices.</p></section>"""
    if model["slug"] == "poco-m7-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the POCO M7 5G?</h2>
<p><strong>Consider the unlocked India M7 if you mainly want a large display for calls, messaging and scrolling.</strong> The India listing shows a 6.88-inch HD+ panel at up to 120 Hz. A high refresh rate does not make small text sharper. <a href="https://www.flipkart.com/poco-m7-5g-satin-black-128-gb/p/itm6bd5e3075275f">Reviewed India 6 GB / 128 GB listing</a>.</p>
<h3>Which India variant?</h3><p>The reviewed unlocked listings offer 6 GB or 8 GB physical RAM with the same 128 GB storage. Choose 8 GB for frequent app switching if it costs little more. <a href="https://www.flipkart.com/poco-m7-5g-satin-black-128-gb/p/itmfcda6248f1fdd">India 8 GB / 128 GB listing</a>.</p>
<h3 id="buyer-comparison">POCO M7 or M7 Pro?</h3><p>Compare the <a href="/phones/under-15000/poco-m7-pro-5g/">M7 Pro</a> if a sharper AMOLED screen and a stabilized main camera are more useful to you. Stay with the M7 if a larger, lower-resolution panel is enough and the unlocked variant costs less at checkout.</p>
<h3>Can I buy any listing with the same RAM and storage?</h3><p>Check the full title. An Airtel prepaid-locked listing is a different purchase from the unlocked India model, even if both show 6 GB and 128 GB.</p></section>"""
    if model["slug"] == "poco-m7-pro-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the POCO M7 Pro 5G?</h2>
<p><strong>Consider it for a 120 Hz AMOLED screen and optical stabilization on the 50 MP main camera.</strong> OIS helps with hand shake; it does not guarantee better pictures of moving subjects. <a href="https://www.po.co/global/product/poco-m7-pro-5g/specs/">POCO hardware specifications</a> and <a href="https://www.flipkart.com/poco-m7-pro-5g-lunar-dust-128-gb/p/itm59a079d57519a">reviewed India 6 GB / 128 GB listing</a>.</p>
<h3>Which India variant?</h3><p>Compare 6 GB + 128 GB with 8 GB + 256 GB if you keep many photos or videos on the phone. Check the exact storage and seller; the dated observation here is for the 6 GB / 128 GB Lunar Dust SKU. <a href="https://www.flipkart.com/poco-m7-pro-5g-lunar-dust-256-gb/p/itmf2e9e7e09f237">India 8 GB / 256 GB listing</a>.</p>
<h3 id="buyer-comparison">POCO M7 Pro or M7?</h3><p>The <a href="/phones/under-15000/poco-m7-5g/">M7 5G</a> has a larger 6.88-inch screen but is HD+. The Pro is worth comparing if you care more about screen sharpness and a stabilized main camera. Do not assume the same camera merely because the model names are similar.</p>
<h3>Does OIS mean 4K video?</h3><p>No. The reviewed India Lunar Dust listing specifies up to 1080p at 30 fps on the rear main camera. Check a different model if 4K matters.</p></section>"""
    if model["slug"] == "poco-x6-neo-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the POCO X6 Neo 5G?</h2>
<p><strong>Consider it if you want a lighter phone with a 120 Hz Full HD+ AMOLED screen.</strong> The reviewed 8 GB + 128 GB India pack lists a 175 g handset, a 33 W charger in the box and a rear main video limit of 1080p at 30 fps. <a href="https://www.flipkart.com/poco-x6-neo-5g-astral-black-128-gb/p/itm62ea93415afb4">Exact India 8 GB / 128 GB listing</a>.</p>
<h3>Which India variant?</h3><p>Choose the 8 GB + 128 GB version if you have modest storage needs, or compare the 12 GB + 256 GB pack for offline video and more physical RAM. That is a hardware comparison, not confirmation either pack is in stock. <a href="https://www.flipkart.com/poco-x6-neo-5g-astral-black-256-gb/p/itm92b6e8a77371b">Exact India 12 GB / 256 GB listing</a>.</p>
<h3 id="buyer-comparison">POCO X6 Neo or M7 Pro?</h3><p>Compare the <a href="/phones/under-15000/poco-m7-pro-5g/">M7 Pro</a> when optical stabilization is important. The X6 Neo remains worth a look for the lighter body if you find the right SKU at a good price.</p>
<h3>Can I keep two SIMs and a microSD card in the reviewed pack?</h3><p>Not at the same time. The 8 GB / 128 GB India listing describes a hybrid slot, so a memory card uses the second SIM position.</p></section>"""
    if model["slug"] == "samsung-galaxy-a16-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the Galaxy A16 5G?</h2>
<p><strong>Consider it if software support matters more than top-end performance.</strong> Samsung India states up to six generations of OS upgrades and six years of security maintenance as its model policy. That is not six years from the day you buy an older unit. <a href="https://www.samsung.com/in/multistore/in_family/feature.SM-A166PZKBINS-R/">Samsung India A16 5G 6 GB / 128 GB specifications</a>.</p>
<h3>Which India variant?</h3><p>Check the exact RAM and storage, not just the Gold or Blue Black colour. The reviewed Samsung listings include 6 GB + 128 GB, 8 GB + 128 GB and 8 GB + 256 GB. <a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a16-5g-gold-256gb-sm-a166pzdiins/">Samsung India 8 GB / 256 GB example</a>.</p>
<h3 id="buyer-comparison">Galaxy A16 5G or M35 5G?</h3><p>Compare the <a href="/phones/under-15000/samsung-galaxy-m35-5g/">M35 5G</a> if a larger battery and optical stabilization on the main camera matter more to you. Choose the A16 for the stated update policy if the exact variant and seller price make sense.</p>
<h3>Is the 25 W charger supplied?</h3><p>Samsung describes the compatible 25 W wall charger as sold separately. Confirm the exact seller pack. <a href="https://www.samsung.com/in/multistore/in_1001/feature.SM-A166PZKIINS-R/">Samsung India charger note</a>.</p></section>"""
    if model["slug"] == "infinix-note-40x-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the Infinix Note 40X 5G?</h2>
<p><strong>Consider it if 256 GB matters more than faster charging.</strong> The reviewed X6838 India listing identifies UFS 2.2 storage, stereo speakers and 18 W USB-C charging. <a href="https://www.flipkart.com/infinix-note-40x-5g/p/itm9c39960257804">India X6838 listing</a>.</p>
<h3>Which India variant?</h3><p>Both 8 GB and 12 GB physical RAM options were offered with 256 GB internal storage. Compare the exact RAM and colour; the retailer may show a different selected variant than the URL wording.</p>
<h3 id="buyer-comparison">Note 40X or Note 40?</h3><p>Compare the <a href="/phones/under-15000/infinix-note-40-5g/">Note 40 5G</a> if you want its documented 15 W wireless charging. These are different models; do not transfer the Note 40’s charging options to the Note 40X.</p>
<h3>Why aren’t all online specifications identical?</h3><p>Some listings combine details from different Note 40-family devices. Match the India X6838 model code before relying on a specification.</p></section>"""
    if model["slug"] == "cmf-phone-1":
        buyer = """<section id="buyer-verdict"><h2>Who should buy CMF Phone 1?</h2>
<p><strong>Consider it if you want a 120 Hz AMOLED display and a back cover you can change yourself.</strong> A replaceable back cover does not mean a removable battery: Nothing lists only the enclosure parts that customers can remove.</p>
<h3>Which India variant?</h3><p>Look for 6 GB + 128 GB or 8 GB + 128 GB. Both give you the same internal storage. If you switch among many apps, the 8 GB model has more physical RAM.</p>
<h3 id="buyer-comparison">CMF Phone 1 vs POCO M7 Pro</h3><p>Choose by the feature you will use: CMF has a changeable back cover; the <a href="/phones/under-15000/poco-m7-pro-5g/">POCO M7 Pro</a> has optical stabilization on its main camera. Match condition and delivered price before deciding.</p>
<h3>Will it get Nothing OS 5.0?</h3><p>No. Nothing lists the CMF Phone 1 as having reached the end of major software support. That statement is about major OS versions, not a claim that security patches ended on the same date.</p>
<p><a href="https://in.nothing.tech/products/cmf-phone-1">Nothing India specifications</a> · <a href="https://www.croma.com/nothing-cmf-phone-1-5g-6gb-ram-128gb-blue-/p/308336">India 6 GB / 128 GB listing</a> · <a href="https://in.nothing.tech/nothing-os">Nothing India software support notice</a></p></section>"""
    if model["slug"] == "infinix-note-40-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy Infinix Note 40 5G?</h2>
<p><strong>Consider it if you want a 120 Hz AMOLED display and wireless charging.</strong> The India Note 40 5G, model X6852, lists up to 33 W wired and 15 W wireless charging. These are charging specifications, not timed results or a promise of what a retailer includes.</p>
<h3>Which India variant?</h3><p>Infinix India shows 8 GB physical RAM and 256 GB storage. Treat marketed extended memory as separate from the physical RAM. Confirm the exact model and accessory contents before checkout.</p>
<h3 id="buyer-comparison">Note 40 5G vs Note 40X 5G</h3><p>The similarly named <a href="/phones/under-15000/infinix-note-40x-5g/">Note 40X 5G</a> is model X6838 and lists 18 W wired charging. Do not carry over the Note 40 wireless-charging claim to its 40X namesake.</p>
<p><a href="https://infinixmobiles.in/pages/note-40-5g-specs">Infinix India Note 40 5G specifications</a> · <a href="https://infinixmobiles.in/products/note-40-5g">India configuration</a> · <a href="https://infinixmobiles.in/pages/note-40x-5g-specs">India Note 40X specifications</a></p></section>"""
    if model["slug"] == "lava-virat-v1-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the Lava Virat V1 5G?</h2>
<p><strong>Consider it for 5G and a 6,000 mAh listed battery if a 720 × 1600 screen suits you.</strong> The reviewed Arya Blue India listing identifies 4 GB + 128 GB and 198 g. This is not a weight claim about the 64 GB model or any of the Pro variants.</p>
<h3>Which India variant?</h3><p>Confirm the selected 128 GB or 64 GB option in the retailer's title. A listing URL may still show a different selected storage option. Check the final seller and condition before comparing a dated price.</p>
<h3 id="buyer-comparison">Virat V1 5G vs Virat V1 Pro 5G</h3><p>The <a href="/phones/under-15000/lava-virat-v1-pro-5g/">Virat V1 Pro 5G</a> India reference is the Spiti Frost 6 GB + 128 GB model. Compare it for more physical RAM; do not transfer specifications or prices from that model to this 4 GB handset.</p>
<p><a href="https://www.flipkart.com/lava-virat-v1-5g-arya-blue-128-gb/p/itm11c9a497c9644?BU=Mobile&amp;param=22213">Reviewed India Arya Blue 4/128 source</a> · <a href="https://www.flipkart.com/lava-virat-v1-pro-5g-spiti-frost-128-gb/p/itmd2711f16b802e">Reviewed India Virat V1 Pro 6/128 source</a></p></section>"""
    price = f'<p><strong>Checked observation:</strong> {esc(_reference(model))} · {esc(checked)} IST</p>'
    availability = (f'<p><strong>Listing variant:</strong> {esc(model["exact_variant"])} · '
                    f'<strong>Availability evidence:</strong> {esc(_availability_text(model["availability"]))}</p>'
                    f'<p>{esc(_listing_note(model["listing_notes"]))} No checkout PIN was verified in this audit.</p>')
    intro = buyer
    closing = ""
    if flow:
        _, question, answer, source = flow
        observation = listing_observation(model["slug"])
        if not observation or observation[3] != model["listing"]:
            raise RuntimeError("Priority price must match the exact India listing")
        variant, amount, observed_on, retailer = observation
        buy, skip, extra_faq = DETAIL_DECISIONS[model["slug"]]
        decisions = (f'<ul class="buyer-decisions"><li><strong>Buy if:</strong> {esc(buy)}</li>'
                     f'<li><strong>Skip or compare first if:</strong> {esc(skip)}</li></ul>')
        buyer = buyer.replace("<h3>Which India variant?", decisions + "<h3>Which India variant?", 1)
        faq_html = "".join(
            f'<details><summary>{esc(q)}</summary><p>{esc(answer_text)}'
            + (" " + _link(model[source_key], "See the source") + "." if source_key else "")
            + "</p></details>" for q, answer_text, source_key in extra_faq)
        price, availability = "", ""
        intro = (
            '<section id="india-price-availability"><h2>India price and availability</h2>'
            f'<p><strong>₹{amount:,}</strong> on Flipkart · <time datetime="{esc(observed_on)}">{esc(observed_on)}</time> (IST)</p>'
            f'<p><strong>Exact variant:</strong> {esc(variant)}. Price checked directly on the listing, before bank or exchange discounts. '
            'Stock, delivery and final price depend on your PIN and seller and were not verified at checkout.</p>'
            + "<p>" + _link(retailer, "Check this exact India listing on Flipkart") + "</p></section>" + buyer)
        closing = (
            '<section id="before-you-pay"><h2>Before you pay</h2>'
            f'<p>Match {esc(model["exact_variant"])} on the listing. Check the selected seller, sealed-box contents, '
            'warranty, and total after setting your delivery PIN. The price reference above is not a live checkout quote.</p>'
            f'<p><a href="{HUB}#budget-cost">Calculate your total cost</a></p></section>'
            f'<section id="buyer-faqs"><h2>Buyer FAQ</h2><details><summary>{esc(question)}</summary>'
            f'<p>{esc(answer)} {_link(source, "See the source")}.</p></details>'
            + faq_html + "</section>")
    return (intro +
        '<section id="india-phone-evidence-audit"><h2>India evidence check</h2>'
        + ("" if flow else f'<p><strong>Standout feature:</strong> {esc(model["highlight"])} '
            + _link(model["manufacturer"], "Model source") + "</p>") + _takeaway(model)
        + price + availability
        + f'<p><strong>India launch:</strong> {esc(model["launch_date"])} · '
        f'<strong>First sale:</strong> {esc(model["sale_date"])} · '
        f'<strong>Historical launch price:</strong> {esc(model["historical_launch_price"])}</p>'
        '<p>Technical rows link to the relevant model, launch or exact-SKU evidence. '
        'Some rows combine sources; retail-listed and regional details are not necessarily manufacturer-confirmed.</p>'
        + sheet
        + f'<p><strong>Maker and India distribution:</strong> {esc(model["maker_and_distribution"])}</p>'
        '<p>Manufacturer claims are not independent tests. Retailer observations, launch offers, '
        'bank benefits and checkout prices are separate.</p><ul>'
        + "".join("<li>" + link + "</li>" for link in sources if link) + "</ul>"
        + ("<p>As an Amazon Associate I earn from qualifying purchases.</p>" if has_amazon_listing else "")
        + f'<p><a href="{HUB}#india-eighteen-audit">See the other audited India models ↗</a></p></section>'
        + closing
    )


def _feed_card(model: dict, route: str, checked: str) -> dict:
    maker_url = model["manufacturer"]
    source_urls = list(dict.fromkeys(url for url in (maker_url, model["launch_source"],
                            model["listing"], model["secondary_listing"], model["reporting"]) if url))
    spec = {key: {"value": value, "source_url": _spec_sources(model, key)[0][0],
                  "evidence": "SOURCE_ATTRIBUTED"}
            for key, value in model["specifications"].items()}
    spec["standout_feature"] = {"value": model["highlight"], "source_url": maker_url, "evidence": "SOURCE_ATTRIBUTED"}
    from python.india_audit_budget_eligibility import reviewed_research_fields
    ranked = reviewed_research_fields(model, checked, spec)
    from python.phone_graphics_evidence import graphics_for
    gpu = graphics_for({"model_key":model["model_key"], "specifications":spec})
    if gpu:
        spec["gpu"] = gpu
    model_key = model["model_key"]
    card = {
        "model_key": model_key, "model": model["name"], "brand": model["brand"],
        "audit_display_name": model["name"], "source_audit_overlay": True,
        "status": "RESEARCH_ONLY", "status_reason": "Reviewed model evidence; not a live retailer quote or verified checkout.",
        "manufacturer_page": maker_url, "india_launch_date": model["launch_date"],
        "source_urls": source_urls, "specifications": spec,
        "missing_specifications": [], "image_status": "PLACEHOLDER", "photo": None,
        "discovery_record_keys": ["budget-audit|" + model_key],
        "verified_retailer_links": [], "frozen_variant_ids": [], "verified_india_variants": [],
        "detail_url": route, "audit_checked_on": checked, "research_checked_at": checked,
        "purchase_eligible": False, "current_stock_verified": False, "current_price_verified": False,
        **ranked,
    }
    from python.phone_spec_completeness_reviews import enrich
    return enrich(card)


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


def _illustrated_name(heading: str, *, detail: bool = False) -> str:
    width, height = (128, 96) if detail else (104, 78)
    loading = "eager" if detail else "lazy"
    modifier = " audit-phone-name-detail" if detail else ""
    # The figure is a sibling, not part of the model label or Product schema.
    return (
        f'<div class="audit-phone-name-row{modifier}">{heading}'
        f'<figure class="audit-phone-illustration"><img src="{AUDIT_IMAGE}" '
        f'alt="{esc(AUDIT_IMAGE_ALT)}" width="{width}" height="{height}" '
        f'loading="{loading}" decoding="async"><figcaption>{esc(AUDIT_IMAGE_LABEL)}</figcaption></figure></div>'
    )


def _with_visual_styles(markup: str) -> str:
    if markup.count("</head>") != 1 or VISUAL_STYLE in markup:
        raise RuntimeError("Unexpected audited model visual style target")
    styles = VISUAL_STYLE + (STANDOUT_STYLE if STANDOUT_STYLE not in markup else "")
    return markup.replace("</head>", styles + "</head>", 1)


def _add_detail_visual(markup: str) -> str:
    heading = H1.search(markup)
    if not heading or 'class="audit-phone-illustration"' in markup:
        raise RuntimeError("Unexpected audited model heading for the illustration")
    visual = _illustrated_name(heading.group(0), detail=True)
    return _with_visual_styles(markup[:heading.start()] + visual + markup[heading.end():])


def _ensure_visual_asset(output: Path) -> None:
    path = output / AUDIT_IMAGE.lstrip("/")
    if not path.is_file() or not 12 < path.stat().st_size <= 120 * 1024:
        raise RuntimeError("Missing or oversized audited phone illustration")
    with path.open("rb") as image:
        prefix = image.read(12)
    if prefix[:4] != b"RIFF" or prefix[8:] != b"WEBP":
        raise RuntimeError("Audited phone illustration is not WebP")


def publish(output: Path) -> dict:
    _ensure_visual_asset(output)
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
        card = _feed_card(model, route or "", checked)
        gpu = card["specifications"].get("gpu")
        from python.phone_spec_completeness_reviews import render_extra_specs
        detail = _detail(model, checked, gpu=gpu, card=card)
        if route:
            path = output / route.strip("/") / "index.html"
            prior = path.read_text(encoding="utf-8")
            if 'id="india-phone-evidence-audit"' in prior:
                raise RuntimeError("Duplicate phone audit section")
            path.write_text(_add_detail_visual(prior.replace("</main>", detail + "</main>", 1)), encoding="utf-8")
        else:
            if slug in previous_slugs:
                raise RuntimeError("Unable to safely reuse existing shortlist route: " + slug)
            route = HUB + slug + "/"
            path = output / route.strip("/") / "index.html"
            if path.exists():
                raise RuntimeError("Unable to safely reuse audited model route: " + route)
            path.parent.mkdir(parents=True, exist_ok=True)
            if slug in BUYER_FLOW:
                crumb = (f'<nav aria-label="Breadcrumb"><a href="/">Home</a> / '
                         f'<a href="{HUB}">Phones under ₹15,000</a> / <span aria-current="page">{esc(model["name"])}</span></nav>')
            else:
                crumb = f'<p><a href="/">Home</a> / <a href="{HUB}#india-eighteen-audit">India phone audit</a></p>'
            body = crumb + f'<h1>{esc(model["name"])} — complete specifications and price check</h1>' + detail
            if slug == "redmi-15-5g" and _redmi_15_price_first_supported(model, checked):
                from python.redmi_15_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "infinix-note-40-5g" and _note_40_price_first_supported(model, checked):
                from python.infinix_note_40_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "infinix-note-40x-5g" and _note_40x_price_first_supported(model, checked):
                from python.infinix_note_40x_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "poco-x6-neo-5g" and _poco_x6_neo_price_first_supported(model, checked):
                from python.poco_x6_neo_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "realme-p1-5g" and _realme_p1_price_first_supported(model, listing_observation(slug)):
                from python.realme_p1_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "moto-g45-5g" and _moto_g45_price_first_supported(model, listing_observation(slug)):
                from python.moto_g45_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "tecno-pova-curve-5g" and _tecno_pova_curve_price_first_supported(model, checked):
                from python.tecno_pova_curve_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "samsung-galaxy-a16-5g" and _galaxy_a16_price_first_supported(model, checked):
                from python.galaxy_a16_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "samsung-galaxy-m36-5g" and _galaxy_m36_price_first_supported(model, checked):
                from python.galaxy_m36_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "redmi-15c-5g":
                from python.redmi_15c_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "lava-virat-v1-5g":
                from python.lava_virat_v1_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "iqoo-z9x-5g":
                from python.iqoo_z9x_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "samsung-galaxy-m35-5g":
                from python.galaxy_m35_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "cmf-phone-1":
                from python.cmf_phone_1_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "poco-m7-pro-5g":
                from python.poco_m7_pro_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "poco-m7-5g":
                from python.poco_m7_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            elif slug == "iqoo-z10x-5g":
                from python.iqoo_z10x_price_first import META, TITLE
                markup = _with_visual_styles(page(TITLE, META, route, detail))
            else:
                markup = _add_detail_visual(page(
                    model["name"] + " India specifications and listing check",
                    "Manufacturer sources, exact variant listing observations and India specifications for " + model["name"],
                    route, body))
            if slug in BUYER_FLOW:
                markup = markup.replace("</head>", MODEL_SUMMARY_STYLE + "</head>", 1)
            path.write_text(markup, encoding="utf-8")
            published.append(route)
        route_by_model[model["model_key"]] = route
        key = bucket(model)
        groups[key].append(
            f'<article class="u15-list-card" data-audit-state="{key}">'
            f'<h4><a href="{route}">{esc(model["name"])}</a></h4>'
            f'<p class="u15-highlight">{esc(AUDIT_USE[model["slug"]][0])}</p>'
            f'<p class="u15-price-state">{esc(_reference(model))} · {esc(_availability_text(model["availability"]))}</p>'
            f'<div class="u15-actions"><a href="{route}">Full specifications →</a></div>'
            '<details><summary>Variant, specifications, trade-offs &amp; sources</summary>'
            + f'<p>{esc(model["exact_variant"])}</p>'
            + card_spec_summary({
                label: model["specifications"][key]
                for label, key in (
                    ("RAM/storage", "memory"), ("Display", "display"), ("Chipset", "chipset"),
                    ("Battery & charging", "battery_and_charging"), ("Cameras", "rear_camera_description"),
                    ("Software & support", "os_and_updates"), ("Connectivity", "connectivity"),
                    ("Build & protection", "build_and_sensors"),
                ) if model["specifications"].get(key)
            }, audit_record=True) + _takeaway(model)
            + '<p>' + _link(model["manufacturer"], "Maker source") + ' · '
            + _link(model["listing"], "Reviewed listing") + '</p></details></article>' 
        )
        card = _feed_card(model, route, checked)
        feed.append(card)
        ref = card.get("research_budget_reference") or {}
        ram, storage = ref.get("ram_gb"), ref.get("storage_gb")
        records.append({"record_key": card["discovery_record_keys"][0], "status": "RESEARCH_ONLY",
                        "ram_gb": ram, "storage_gb": storage,
                        "variant_text": f"{ram}GB RAM / {storage}GB storage" if ram else "Exact checkout not verified",
                        "source_urls": card["source_urls"], "commerce": {"price": None, "stock": None,
                        "purchase_cta_eligible": False, "publication_eligible": False}})

    if len(set(route_by_model.values())) != len(models):
        raise RuntimeError("Two audited models resolved to the same detail route")
    hub = output / HUB.strip("/") / "index.html"
    markup = hub.read_text(encoding="utf-8")
    if "</main>" not in markup or 'id="india-eighteen-audit"' in markup:
        raise RuntimeError("Unexpected phone hub markup")
    block = (
        '<details id="india-eighteen-audit" class="u15-market-audit">'
        '<summary>Extended market audit &amp; out-of-budget checks (18 models)</summary>'
        '<h2>18 additional India phone listing checks</h2>'
        f'<p>Checked {checked} IST. This audit is separate from the editorial shortlist above. '
        'The figures are dated listing references, '
        'not current-buy promises; delivery may change with variant, seller and PIN.</p>'
        '<p><a href="/?q=top%203%20phones%20under%2015000#mobileResearchSearch">Compare the Research-Verified Top 3 under ₹15,000</a>. '
        'Only documented exact India variants enter that comparison.</p>'
        + "".join(
            f'<h3>{heading} ({len(groups[group_id])})</h3><div class="grid">' +
            ("".join(groups[group_id]) or "<p>None confirmed in this audit.</p>") + "</div>"
            for group_id, heading in BUCKETS
        ) + "</details>"
    )
    shortlist_count = len(previous_slugs)
    markup = markup.replace(f"Compare all {shortlist_count} phones side by side",
                            f"Compare the {shortlist_count} original shortlist phones side by side")
    hub.write_text(markup.replace("</main>", block + "</main>", 1).replace(
        "</head>", (STANDOUT_STYLE if STANDOUT_STYLE not in markup else "") + "</head>", 1
    ), encoding="utf-8")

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

    from python.under_15000_review_search import build_overlay
    review_cards, review_records = build_overlay(json.loads(CURRENT_SHORTLIST.read_text(encoding="utf-8")))
    if {card["model_key"] for card in review_cards} & set(route_by_model):
        raise RuntimeError("Duplicate phone identity across budget review batches")
    export = {"mode": "AUDITED_INDIA_PHONE_MODELS_RESEARCH_ONLY", "checked_on": checked,
              "model_cards": feed, "records": records,
              "current_review_cards": review_cards, "current_review_records": review_records}
    (data / (AUDIT_FEED + ".json")).write_text(json.dumps(export, ensure_ascii=False, indent=2) + "\n",
                                               encoding="utf-8")
    result = {"audited_models": len(feed), "new_catalogue_ids": sum(c["model_key"] not in known for c in feed),
              "reused_catalogue_ids": sum(c["model_key"] in known for c in feed),
              "new_model_pages": len(published), "reused_model_pages": len(feed) - len(published),
              "buckets": dict(Counter(bucket(model) for model in models))}
    print("INDIA 18-MODEL RESEARCH AUDIT:", json.dumps(result))
    return result

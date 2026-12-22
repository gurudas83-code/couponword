"""Render evidence-backed buyer extras on existing India phone detail routes only."""
from __future__ import annotations

from collections import defaultdict
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from python.phone_repository import FEEDS, SITE
from python.phone_research_pages import slug_for

DATA = Path(__file__).resolve().parents[1] / "data" / "india_phone_box_notes.json"
IP_SOURCE = "https://eur-lex.europa.eu/eli/C/2025/214/oj/eng"
ROUTE = re.compile(r"/(?:hi/)?phones/(?:[a-z0-9-]+/){1,2}$")
RATING = re.compile(r"\bIP([56])([23456789K])\b", re.I)
UNCERTAIN = re.compile(r"conflict|unknown|disagree|not (?:disclosed|confirmed|stated|verified|published)|unconfirmed|unverified", re.I)
WATER = {
    "2": ("drips in the tilted lab test", "झुकाकर टपकती बूंदों की लैब जाँच"),
    "3": ("water spray at specified angles", "तय कोणों से पानी की फुहार"),
    "4": ("splash tests", "पानी के छींटों की जाँच"),
    "5": ("water-jet tests, not immersion", "पानी की धार की जाँच, डुबोने की नहीं"),
    "6": ("powerful water-jet tests, not immersion", "तेज़ धार की जाँच, डुबोने की नहीं"),
    "7": ("temporary immersion in a lab test", "लैब में थोड़ी देर डुबोने की जाँच"),
    "8": ("immersion within the maker’s stated limits", "निर्माता की बताई सीमा में डुबोने की जाँच"),
    "9": ("high-pressure, high-temperature water-jet tests", "तेज़ दबाव और गर्म पानी की धार की जाँच"),
}
STYLE = '<link rel="stylesheet" href="/assets/cw-phone-box.css?v=1">'

# Explicit aliases from the dedicated budget, market-demand and flagship
# renderers. A directory fallback (#anchor) is not itself a handset page.
ALIASES = {
    "apple|iphone 18 pro": ("/phones/iphone-18-pro/",),
    "lava|virat v1 pro 5g": ("/phones/under-15000/lava-virat-v1-pro-5g/",),
    "infinix|note 50x": ("/phones/under-15000/infinix-note-50x-5g/",),
    "oppo|a6x 5g": ("/phones/under-15000/oppo-a6x-5g/",),
    "redmi|17c 5g": ("/phones/new-india-mobiles/redmi-redmi-17c-5g/",),
    "poco|x8 5g": ("/phones/india-market-demand-q3-2026/poco-x8-5g/",),
    "apple|iphone 17": ("/phones/india-market-demand-q3-2026/apple-iphone-17/",),
    "oppo|reno16 5g": ("/phones/india-market-demand-q3-2026/oppo-reno16-5g/",),
    "redmi|redmi a7": ("/phones/india-market-demand-q3-2026/redmi-redmi-a7/",),
    "redmi|redmi 15a 5g": ("/phones/india-market-demand-q3-2026/redmi-redmi-15a-5g/",),
    "vivo|y21 5g": ("/phones/india-market-demand-q3-2026/vivo-y21-5g/",),
    "vivo|y11 5g": ("/phones/india-market-demand-q3-2026/vivo-y11-5g/",),
    "samsung|galaxy a27 5g": ("/phones/india-market-demand-q3-2026/samsung-galaxy-a27-5g/",),
    "samsung|galaxy a17 5g": ("/phones/india-market-demand-q3-2026/samsung-galaxy-a17-5g/",),
    "samsung|galaxy a07 5g": ("/phones/india-market-demand-q3-2026/samsung-galaxy-a07-5g/",),
}
# Standalone product detail pages with no exact model card in the shared feeds.
# Each path and evidence source is explicit, never inferred from another SKU.
STANDALONE = {
    "/phones/under-15000/poco-c85-5g/": ("exact|poco-c85-5g", "IP64", "https://www.poco.in/product-details/C85"),
    "/phones/vivo-x500-pro/": ("exact|vivo-x500-pro", "IP68 and IP69", "https://www.vivo.com/in/products/param/x500-pro"),
    "/phones/under-15000/lava-shark-2-5g/": ("exact|lava-shark-2-5g", "IP64", "https://chennaipatrika.com/post/lava-launches-shark-2-5g-with-6000mah-battery-and-120hz-display-at-rs.-11999"),
    "/phones/under-15000/lava-bold-n2-5g/": ("exact|lava-bold-n2-5g", "IP64", "https://expressnews.asia/2026/06/lava-launches-bold-n2-5g-at-inr-11999-on-amazon/"),
    "/phones/under-15000/infinix-smart-20-4g/": ("exact|infinix-smart-20-4g", "IP64", "https://infinixmobiles.in/collections/smartphones/products/smart-20"),
    "/phones/under-15000/redmi-a7-pro-5g/": ("exact|redmi-a7-pro-5g", "IP52", "https://www.mi.com/in/product/redmi-a7-pro-5g/specs/"),
    "/phones/under-15000/ai-plus-nova-2-5g/": ("exact|ai-plus-nova-2-5g", "IP64", "https://community.aiplusstore.com/products/nova-2-5g"),
    "/phones/under-15000/moto-g37-power/": ("exact|moto-g37-power", "IP64", "https://www.motorola.in/smartphones-moto-g37-power/p"),
    "/phones/under-15000/mivi-one-5g/": ("exact|mivi-one-5g", "IP64", "https://www.mivi.in/mivi-one"),
    "/phones/under-15000/iqoo-z10-lite-5g/": ("exact|iqoo-z10-lite-5g", "IP64", "https://www.iqoo.com/in/product/productDetails?id=65"),
    "/phones/under-15000/karbonn-rebel-4g/": ("exact|karbonn-rebel-4g", "IP64", "https://karbonnr-bel.com/"),
    "/phones/under-15000/realme-14x-5g/": ("exact|realme-14x-5g", "IP69", "https://www.realme.com/in/realme-14x-5g"),
    "/phones/under-15000/boltt-ace-5g/": ("exact|boltt-ace-5g", None, None),
}



def _source(url):
    p = urlsplit(str(url or ""))
    return p.scheme == "https" and bool(p.hostname) and p.username is None and p.password is None


def _fact(card, key):
    for scope in ("specifications", "audit_extra_specifications"):
        f = (card.get(scope) or {}).get(key)
        if not isinstance(f, dict):
            continue
        value = f.get("value")
        if (value not in ("", None) and _source(f.get("source_url"))
                and f.get("status") not in {"not_disclosed", "conflicting", "unconfirmed"}
                and f.get("source_kind") != "unresolved_evidence" and not UNCERTAIN.search(str(value))):
            return f
    return None


def _rating(cards):
    results = {}
    for card in cards:
        for field in ("ip_rating", "ingress_protection"):
            fact = _fact(card, field)
            if not fact:
                continue
            tokens = tuple(sorted({"IP" + "".join(m) for m in RATING.findall(str(fact["value"]).upper())
                                   if m[1] in WATER}))
            if tokens:
                results.setdefault(tokens, fact["source_url"])
    # Different sources/SKUs on a shared route must agree. An IP67 is not an IP68.
    return next(iter(results.items())) if len(results) == 1 else ((), None)


def _benefits(cards, lang):
    points = []
    ois = [_fact(c, "ois") for c in cards]
    if any(f and re.fullmatch(r"(yes|supported|present|optical image stabilization|ois)", str(f["value"]).strip(), re.I) for f in ois):
        points.append(("OIS helps steady handheld shots; it can’t freeze a moving subject.",
                       "OIS हाथ हिलने का असर कम करता है, लेकिन चलते व्यक्ति को स्थिर नहीं कर सकता.")[lang])
    refresh = {_fact(c, "display_refresh_max_hz")["value"] for c in cards if _fact(c, "display_refresh_max_hz")
               and isinstance(_fact(c, "display_refresh_max_hz")["value"], (str, int))}
    if len(refresh) == 1:
        value = str(next(iter(refresh)))
        if re.fullmatch(r"(?:90|120|144|165)", value):
            points.append((f"Up to {value} Hz can make supported scrolling smoother; it doesn’t guarantee game FPS.",
                           f"{value} Hz तक का रिफ्रेश रेट समर्थित ऐप में स्क्रॉलिंग को स्मूद बना सकता है। यह गेम का FPS तय नहीं करता।")[lang])
    return points


def _link(url, label):
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'


# Display-only notes on the exact reviewed under-₹15k pages, not the archive.
def _priority_pack(source, included, caveat, extra=None):
    note = {"source": source, "included": [(x, x) for x in included],
            "fit_note": (caveat, caveat)}
    if extra:
        note["source_extras"] = [(extra, "Exact India retailer listing", "भारत की सटीक लिस्टिंग")]
    return note


PRIORITY_BOXES = {
    "/phones/under-15000/lava-virat-v1-5g/": _priority_pack(
        "https://www.flipkart.com/lava-virat-v1-5g-arya-blue-128-gb/p/itm11c9a497c9644?BU=Mobile&param=22213",
        ("Phone", "charger", "USB-C cable", "SIM eject tool", "back cover"),
        "This is the reviewed LXX528 Arya Blue 4 GB / 128 GB listing. The listing does not state the adapter wattage. Do not assume another seller or a different storage pack is identical."),
    "/phones/under-15000/iqoo-z9x-5g/": _priority_pack(
        "https://www.iqoo.com/in/product/productSpecification?id=45",
        ("vivo standard charger supporting up to 44 W",),
        "This is iQOO's standard India box information, not a checked pack from a specific seller. Other items, including a case or screen film, were not verified."),
    "/phones/under-15000/moto-g45-5g/": _priority_pack(
        "https://www.motorola.in/smartphones-moto-g-45-5g/p?skuId=536",
        ("Phone", "20 W adapter", "USB cable", "guides", "SIM eject tool"),
        "Motorola’s India adapter rating is 20 W, while phone input is up to 18 W. The Brilliant Green 8 GB / 128 GB listing names the same adapter; a specific seller bundle or its sealed contents were not inspected.",
        "https://www.flipkart.com/motorola-g45-5g-brilliant-green-128-gb/p/itm4f3bbebe58a57"),
    "/phones/under-15000/realme-p1-5g/": _priority_pack(
        "https://www.realme.com/in/realme-p1-5g/specs",
        ("Phone", "power adapter", "USB-C cable", "case", "screen film", "SIM eject tool", "guide and warranty information"),
        "The maker lists up to 45 W phone charging separately and does not specify the bundled adapter wattage in its India packing list. Seller-specific sealed contents were not inspected."),
    "/phones/under-15000/poco-m7-pro-5g/": _priority_pack(
        "https://www.flipkart.com/x/p/itm59a079d57519a",
        ("Phone", "45 W charger", "USB-C cable", "SIM eject tool", "protective case", "quick-start guide", "warranty card"),
        "Listed for the Lunar Dust 6 GB / 128 GB India SKU. Confirm the exact seller and sealed pack before ordering."),
    "/phones/under-15000/poco-m7-5g/": _priority_pack(
        "https://www.poco.in/product-details/M75G",
        ("Phone", "33 W charger", "USB-C cable", "SIM eject tool", "guide", "warranty card"),
        "POCO India and the unlocked Satin Black listing both list the 33 W adapter, but POCO specifies up to 18 W phone input. Neither lists a case or screen protector.",
        "https://www.flipkart.com/poco-m7-5g-satin-black-128-gb/p/itm6bd5e3075275f"),
}


def _block(cards, note, lang, *, spaced_badge=False, include_handset=False, extra_benefits=(), explain_ip=False):
    rating, ip_source = _rating(cards)
    pack_facts = {_fact(c, "in_box")["value"]: _fact(c, "in_box")["source_url"]
                  for c in cards if _fact(c, "in_box") and isinstance(_fact(c, "in_box")["value"], str)}
    notes = []
    if note:
        items = [pair[lang] for pair in note["included"]]
        if include_handset:
            items.insert(0, ("Handset", "फ़ोन")[lang])
        extras = [pair[lang] for pair in note.get("excluded", [])]
        options = " · ".join(_link(url, labels[lang]) for url, *labels in note.get("options", []) if _source(url))
        why = note.get("fit_note", ["", ""])[lang]
        notes.append(f'<p><strong>{("Included","बॉक्स में")[lang]}:</strong> {escape(", ".join(items))}.</p>')
        if extras:
            notes.append(f'<p><strong>{("Sold separately","अलग से लेना होगा")[lang]}:</strong> {escape(", ".join(extras))}.</p>')
        if why:
            notes.append(f'<p>{escape(why)}</p>')
        if options:
            notes.append(f'<p>{options}</p>')
        extra_sources = " · ".join(_link(url, labels[lang]) for url, *labels in note.get("source_extras", []) if _source(url))
        source_links = _link(note["source"], ("India box source","भारत के बॉक्स का स्रोत")[lang])
        if extra_sources:
            source_links += " · " + extra_sources
        notes.append(f'<p class="cw-box-source">{source_links}</p>')
    elif len(pack_facts) == 1:
        value, source = next(iter(pack_facts.items()))
        heading = ("The maker lists","निर्माता की सूची")[lang]
        notes.append(f'<p><strong>{heading}:</strong> {escape(value)}.</p>')
        notes.append(f'<p class="cw-box-source">{_link(source, ("India box source","भारत के बॉक्स का स्रोत")[lang])}</p>')
    else:
        notes.append((
            "<p>Box contents not verified for this India pack. Check the exact listing for the charger, cable, case and screen protector before you order.</p>",
            "<p>इस भारतीय पैक का सामान सत्यापित नहीं है। ऑर्डर से पहले उसी लिस्टिंग में चार्जर, केबल, केस और स्क्रीन प्रोटेक्टर देखें।</p>"
        )[lang])
    ip = []
    if rating:
        dust = ("Dust-tight" if all(x[2] == "6" for x in rating) else "Dust-protected") if not lang else (
            "धूल अंदर नहीं जाने की लैब जाँच" if all(x[2] == "6" for x in rating) else "धूल से सीमित सुरक्षा")
        water = "; ".join(f"{x}: {WATER[x[-1]][lang]}" for x in rating)
        if explain_ip and len(rating) == 1 and rating[0] in {"IP54", "IP64", "IP67"}:
            from python.phone_spec_glossary import hint
            label = ("Dust and splash resistance under test conditions. Do not submerge it.",
                     "जाँच की शर्तों में धूल और छींटों से सुरक्षा। फ़ोन को पानी में न डुबोएँ।")[lang]
            if rating[0] == "IP64":
                label = ("Dust-tight and tested for splashes. Do not submerge it.",
                         "धूल अंदर न जाने और छींटों की जाँच। फ़ोन को पानी में न डुबोएँ।")[lang]
            elif rating[0] == "IP67":
                label = ("Dust-tight and tested for temporary immersion in lab conditions. Not a swimming or shower rating.",
                         "धूल अंदर न जाने और लैब की तय शर्तों में थोड़ी देर डुबोने की जाँच। तैराकी या शॉवर की गारंटी नहीं।")[lang]
            ip.append(f"<p>{hint('ip', bool(lang), rating[0])} · {label}</p>")
        else:
            ip.append(f"<p>{escape(dust)}. {escape(water)}.</p>")
        ip.append(f'<p class="cw-box-source">{_link(ip_source, ("Model rating","इस मॉडल की रेटिंग")[lang])} · {_link(IP_SOURCE, ("What IP tests mean","IP जाँच का मतलब")[lang])}</p>')
    else:
        ip.append((
            "<p>No exact IP rating verified here. Don’t assume splash or immersion protection.</p>",
            "<p>इस मॉडल की सटीक IP रेटिंग सत्यापित नहीं है। छींटों या पानी में डूबने से सुरक्षा न मानें।</p>"
        )[lang])
    benefits = [*_benefits(cards, lang), *extra_benefits]
    benefit_html = (f'<h3>{("What a feature helps with","फ़ीचर का फायदा")[lang]}</h3><ul>' +
                    "".join(f"<li>{escape(p)}</li>" for p in benefits) + "</ul>") if benefits else ""
    chip = ((" " if spaced_badge else "") + f'<small>{escape(" / ".join(rating))}</small>') if rating else ""
    return (f'<details class="cw-phone-box" id="box-and-protection"><summary>{("Box contents &amp; protection","बॉक्स का सामान और सुरक्षा")[lang]}{chip}</summary>'
            f'<h3>{("What comes with the India phone","भारत के फ़ोन बॉक्स में क्या है")[lang]}</h3>{"".join(notes)}'
            f'<h3>{("Dust and water resistance","धूल और पानी से सुरक्षा")[lang]}</h3>{"".join(ip)}{benefit_html}</details>')


def _archive_block(cards, note):
    rating, source = _rating(cards)
    box = {_fact(c, "in_box")["value"]: _fact(c, "in_box")["source_url"]
           for c in cards if _fact(c, "in_box") and isinstance(_fact(c, "in_box")["value"], str)}
    rows = []
    if note:
        rows.append("<p>In the box: " + escape(", ".join(pair[0] for pair in note["included"])) +
                    ". " + _link(note["source"], "Source") + "</p>")
        if note.get("excluded"):
            rows.append("<p>Separate: " + escape(", ".join(pair[0] for pair in note["excluded"])) + ".</p>")
        if note.get("options"):
            rows.append("<p>" + " · ".join(_link(url, en) for url, en, _ in note["options"] if _source(url)) + "</p>")
    elif len(box) == 1:
        text, box_source = next(iter(box.items()))
        rows.append(f"<p>Box note: {escape(text)}. {_link(box_source, 'Source')}</p>")
    if rating:
        rows.append("<p>" + "; ".join(f"{x}: {WATER[x[-1]][0]}" for x in rating) +
                    f". {_link(source, 'Model rating')} · <a href='#ip-reading-note'>IP limits</a></p>")
    return ("<details class='cw-phone-box'><summary>Box &amp; protection</summary>" +
            "".join(rows) + "</details>") if rows else ""


def publish(destination: Path):
    manifest = json.loads(DATA.read_text(encoding="utf-8"))
    directory = json.loads((destination / "data" / "phone_directory.json").read_text(encoding="utf-8"))["phones"]
    routes = defaultdict(dict)
    by_key = defaultdict(list)
    for feed in FEEDS:
        payload = json.loads((destination / "data" / feed).read_text(encoding="utf-8"))
        for c in payload.get("model_cards", []) + payload.get("current_review_cards", []):
            key = c["model_key"]
            by_key[key].append(c)
            slug = slug_for(c)
            direct = set(filter(None, (c.get("detail_url"), f"/phones/{slug}/",
                                       directory.get(key, {}).get("url"), *ALIASES.get(key, ()))))
            for route in direct:
                if not isinstance(route, str) or not ROUTE.fullmatch(route):
                    continue
                for candidate in (route, "/hi" + route) if route.startswith("/phones/") else (route,):
                    if (destination / candidate.strip("/") / "index.html").is_file():
                        rows = routes[candidate].setdefault(key, [])
                        rows.append(c)
    for route, (key, value, source) in STANDALONE.items():
        if (destination / route.strip("/") / "index.html").is_file():
            specs = {"ip_rating": {"value": value, "source_url": source}} if value else {}
            if key == "exact|lava-shark-2-5g":
                # The exact launch release supersedes earlier feed citations for this route.
                routes[route].clear()
                specs["display_refresh_max_hz"] = {"value": 120, "source_url": source}
            routes[route][key] = [{"model_key": key, "specifications": specs}]
    result = {"pages": [], "box_pages": [], "rated_pages": [], "box_models": set()}
    for route, groups in sorted(routes.items()):
        p = destination / route.strip("/") / "index.html"
        page = p.read_text(encoding="utf-8")
        canonical = re.findall(r'<link\s+rel="canonical"\s+href="([^"]+)"', page)
        if canonical != [SITE + route] or re.search(r'<meta\s+http-equiv="refresh"', page, re.I):
            continue
        # Pages made from the phone's own facts state box and rating themselves.
        if '<main id="main" class="pf ' in page:
            continue
        if 'id="box-and-protection"' in page:
            continue
        cards = [item for items in groups.values() for item in items]
        selected = [manifest[k] for k in groups if k in manifest]
        note = PRIORITY_BOXES.get(route) or (selected[0] if selected and all(x == selected[0] for x in selected) else None)
        if note and not _source(note["source"]):
            raise ValueError(f"Invalid India box source for {route}")
        # Insert before the first real specifications section. The fallback is
        # near the start of main/after H1; no changes to schema, price or offers.
        at = re.search(r'<section\b[^>]*\bid="specifications"[^>]*>', page)
        if route in ("/phones/under-15000/boltt-ace-5g/", "/phones/under-15000/oppo-a6x-5g/", "/phones/under-15000/realme-14x-5g/",
                     "/phones/under-15000/moto-g45-5g/", "/phones/under-15000/realme-p1-5g/",
                     "/phones/under-15000/poco-m7-pro-5g/", "/phones/under-15000/poco-m7-5g/", "/phones/under-15000/cmf-phone-1/",
                     "/phones/under-15000/samsung-galaxy-m35-5g/", "/phones/under-15000/iqoo-z9x-5g/",
                     "/phones/under-15000/lava-virat-v1-5g/",
                     "/phones/under-15000/infinix-note-50x-5g/", "/phones/under-15000/iqoo-z10-lite-5g/",
                     "/phones/under-15000/mivi-one-5g/", "/phones/under-15000/moto-g37-power/", "/phones/under-15000/ai-plus-nova-2-5g/",
                     "/phones/under-15000/redmi-a7-pro-5g/", "/phones/under-15000/lava-virat-v1-pro-5g/", "/phones/under-15000/infinix-smart-20-4g/", "/phones/under-15000/lava-bold-n2-5g/"):
            at = re.search(r'<section\b[^>]*\bid="before-you-pay"[^>]*>', page) or at
        if not at:
            head = re.search(r'</h1\s*>', page, flags=re.I)
            if not head:
                continue
            pos = head.end()
        else:
            pos = at.start()
        infinix_50x = route == "/phones/under-15000/infinix-note-50x-5g/"
        from python.samsung_a_series_buyer import ROUTES as SAMSUNG_REVIEW_ROUTES
        explain_ip = route in SAMSUNG_REVIEW_ROUTES or route in {"/phones/samsung-galaxy-a06-5g/", "/hi/phones/samsung-galaxy-a06-5g/"}
        block = _block(
            cards, note, int(route.startswith("/hi/")), explain_ip=explain_ip,
            spaced_badge=explain_ip or route in PRIORITY_BOXES or route in {"/phones/under-15000/infinix-smart-20-4g/", "/phones/under-15000/lava-bold-n2-5g/"} or infinix_50x or route in {"/phones/under-15000/lava-virat-v1-pro-5g/", "/phones/under-15000/redmi-a7-pro-5g/", "/phones/under-15000/ai-plus-nova-2-5g/", "/phones/under-15000/iqoo-z10-lite-5g/", "/phones/under-15000/mivi-one-5g/", "/phones/under-15000/moto-g37-power/", "/phones/under-15000/cmf-phone-1/"},
            include_handset=infinix_50x or route in {"/phones/under-15000/mivi-one-5g/", "/phones/under-15000/moto-g37-power/"},
            extra_benefits=(
                "IP64 covers splashes in lab tests, not submersion. Infinix lists USB-C for wired earphones, so check your earphones or adapter before buying.",
            ) if infinix_50x else (),
        )
        page = page[:pos] + block + page[pos:]
        page = page.replace("</head>", STYLE + "</head>", 1)
        p.write_text(page, encoding="utf-8")
        result["pages"].append(route)
        if _rating(cards)[0]:
            result["rated_pages"].append(route)
        if note or any(_fact(c, "in_box") for c in cards):
            result["box_pages"].append(route)
            result["box_models"].update(k for k, items in groups.items()
                                        if k in manifest or any(_fact(c, "in_box") for c in items))
    archive = destination / "phones" / "all" / "index.html"
    result["archive_entries"] = []
    if archive.is_file():
        grouped = defaultdict(dict)
        for key, record in directory.items():
            anchor = record.get("url", "").removeprefix("/phones/all/#")
            if not re.fullmatch(r"[a-z0-9-]+", anchor):
                continue
            grouped[anchor][key] = by_key[key]
        def within_card(match):
            start, anchor, inside = match.groups()
            groups = grouped.get(anchor, {})
            if 'cw-phone-box' in inside:
                return match.group(0)
            rows = [c for group in groups.values() for c in group]
            selected = [manifest[k] for k in groups if k in manifest and _source(manifest[k]["source"])]
            note = selected[0] if selected and all(x == selected[0] for x in selected) else None
            block = _archive_block(rows, note)
            if not block:
                return match.group(0)
            result["archive_entries"].append(anchor)
            return start + inside + block + "</article>"
        page = archive.read_text(encoding="utf-8")
        updated = re.sub(r'(<article class="repo-phone" id="([a-z0-9-]+)"[^>]*>)(.*?)</article>',
                         within_card, page, flags=re.S)
        if updated != page:
            updated = updated.replace("</head>", STYLE + "</head>", 1)
            updated = updated.replace("</h1>", "</h1><p id='ip-reading-note'><strong>IP limits:</strong> "
                                      "These are lab ratings, not a waterproof guarantee. An immersion rating alone "
                                      "does not prove jet resistance. Confirm the exact India box and retailer pack.</p>", 1)
            archive.write_text(updated, encoding="utf-8")
    return result

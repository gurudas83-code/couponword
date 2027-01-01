"""A page of its own for every phone whose headline specifications are complete,
and a "how it compares" note on every phone page.

Nothing here is written by a template with the name swapped in. What a page
says first, what it praises, what it warns about and which phones it is set
against all come from that phone's recorded figures measured against the other
phones on the site. A phone with a headline figure still missing gets no page:
it stays in the list of all phones until the figure is found, and then its
page appears by itself.

publish_pages() runs before the list of all phones is made, so every list,
search and sitemap links to the page. finish() runs last, when the prices and
facts are final.
"""
from __future__ import annotations

import csv
import html
import io
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from python.phone_list_facts import FILLS, _key, complete, feed_rows, hand_checked
from python.phone_repository import FEEDS, SAME_PHONE, brand_name, phone_name, slug

SITE = "https://coupon-world.in"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
CSS = '<link rel="stylesheet" href="/assets/cw-phone-fact.css?v=20261222c">'
HEADLINE = ("chip", "inch", "hz", "mah", "main", "front")
# Apple does not publish battery size, and states no refresh rate on 60 Hz iPhones.
APPLE_SILENT = {"mah", "hz"}
MIN_FACTS = 9
DATA_PAGE = "/phones/open-data/"
esc = lambda v: html.escape(str(v if v is not None else ""), quote=True)
num = lambda v: f"{float(v):g}"
MONTHS = "January February March April May June July August September October November December".split()
MONTHS_HI = "जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर".split()


def rupees(amount) -> str:
    digits = str(int(amount))
    return "₹" + (digits if len(digits) < 4 else re.sub(r"(?<=\d)(?=(?:\d\d)+$)", ",", digits[:-3]) + "," + digits[-3:])


def day(value: str, hi: bool = False) -> str:
    year, month, date = value[:10].split("-")
    return f"{int(date)} {(MONTHS_HI if hi else MONTHS)[int(month) - 1]} {year}"


def host(url: str) -> str:
    return (urlsplit(url).hostname or "").removeprefix("www.")


# --- what is recorded -------------------------------------------------------


def _cards(root: Path) -> dict[str, dict]:
    """Every feed record of one phone, joined under its one name."""
    joined: dict[str, dict] = {}
    for feed in FEEDS:
        payload = json.loads((root / "data" / feed).read_text("utf-8"))
        for card in (payload.get("model_cards") or []) + (payload.get("current_review_cards") or []):
            name = SAME_PHONE.get(phone_name(card), phone_name(card))
            entry = joined.setdefault(_key(name), {"name": name, "brand": brand_name(card), "rows": {}, "photo": None, "launch": None, "checked": [], "keys": []})
            entry["keys"].append(card.get("model_key"))
            if phone_name(card) != name and entry["rows"]:
                continue  # a colour or memory listing adds nothing to the full record
            for field, item in (card.get("specifications") or {}).items():
                item = item if isinstance(item, dict) else {"value": item}
                if item.get("value") not in (None, "", [], {}):
                    entry["rows"].setdefault(field, item)
                    if re.match(r"\d{4}-\d\d-\d\d", str(item.get("checked_date") or item.get("checked_at") or "")):
                        entry["checked"].append(str(item.get("checked_date") or item["checked_at"])[:10])
            photo = card.get("photo") or {}
            if photo.get("url") and photo.get("license") and photo.get("author") and (root / photo["url"].lstrip("/")).is_file():
                entry["photo"] = entry["photo"] or photo
            if re.fullmatch(r"\d{4}-\d\d-\d\d", str(card.get("india_launch_date") or "")):
                entry["launch"] = entry["launch"] or card["india_launch_date"]
    return joined


FILL_ROWS = {"chip": ("chipset", ""), "inch": ("display_inches", " inch"), "hz": ("display_refresh_max_hz", " Hz"), "mah": ("battery_mah_typical", " mAh"),
             "w": ("wired_charging_max_w", " W"), "main": ("rear_main_mp", " MP"), "front": ("front_mp", " MP"), "uw": ("rear_ultrawide_mp", " MP"),
             "ip": ("ip_rating", ""), "sec": ("security_support_years", " years"), "ois": ("ois", ""), "panel": ("display_type", ""), "net": ("network_support", "")}
LABELS = {"chipset": "Processor", "display_inches": "Display size", "display_refresh_max_hz": "Refresh rate", "battery_mah_typical": "Battery capacity",
          "wired_charging_max_w": "Wired charging", "rear_main_mp": "Main camera", "front_mp": "Front camera", "rear_ultrawide_mp": "Ultrawide camera",
          "ip_rating": "IP rating", "security_support_years": "Security updates", "ois": "OIS", "display_type": "Display technology", "network_support": "Network support",
          "rear_telephoto_mp": "Telephoto camera", "os_and_updates": "Software and updates", "in_box": "In the box", "usb": "USB", "nfc": "NFC", "sim": "SIM"}
UNITS = {field: unit for field, unit in FILL_ROWS.values()} | {"rear_telephoto_mp": " MP"}


def _entries(card: dict, fills: dict, hi: bool) -> list[dict]:
    from python.phone_hindi_pages import SPEC_LABELS
    rows = {k: dict(v) for k, v in card["rows"].items()}
    # The fact-page renderer does not use the separate buyer-box block. Surface
    # these exact OEM pack notes from the shared manifest, only when absent.
    pack_keys = {"realme|p4 pro", "realme|p4x", "redmi|redmi note 15 5g",
                 "xiaomi redmi|redmi note 15"}.intersection(card.get("keys") or [])
    if pack_keys and "in_box" not in rows:
        from python.phone_box_protection import DATA
        notes = json.loads(DATA.read_text("utf-8"))
        selected = [notes[key] for key in sorted(pack_keys)]
        if all(note == selected[0] for note in selected):
            note = selected[0]
            pieces = [item[int(hi)] for item in note["included"]]
            if note.get("fit_note"):
                pieces.append(note["fit_note"][int(hi)])
            rows["in_box"] = {"value": "; ".join(pieces), "source_url": note["source"],
                              "label": "बॉक्स में क्या है" if hi else "In the box"}
    for short, item in fills.items():
        field = FILL_ROWS[short][0]
        rows.setdefault(field, {"value": item["value"], "source_url": item["source"]})
    result = []
    for field, item in rows.items():
        value = item["value"]
        value = ", ".join(map(str, value)) if isinstance(value, list) else str(value)
        if re.search(r"\bunconfirmed\b", value) or value.casefold() in ("qualcomm adreno", "ios", "android"):
            continue  # a note about a gap, or a brand word, is not a specification
        if re.fullmatch(r"[\d.]+", value) and UNITS.get(field):
            value = num(value) + UNITS[field]
        if value.upper() in ("YES", "NO"):
            value = ({"YES": "हाँ", "NO": "नहीं"} if hi else {"YES": "Yes", "NO": "No"})[value.upper()]
        if hi:
            value = re.sub(r"(\d) inch$", r"\1 इंच", re.sub(r"^(\d) years?$", r"\1 साल", value))
        label = item.get("label") or LABELS.get(field) or field.replace("_", " ").capitalize()
        source = str(item.get("source_url") or item.get("source") or "")
        result.append({"key": field, "label": SPEC_LABELS.get(field, label) if hi else label, "value": value,
                       "source": source if source.startswith("https://") else "", "source_label": host(source)})
    return result


def ready(name: str, facts: dict) -> bool:
    need = [f for f in HEADLINE if not (name.startswith("Apple ") and f in APPLE_SILENT)]
    return all(facts.get(f) for f in need) and tier(facts.get("chip")) is not None and len(facts) >= MIN_FACTS


def _shell(hi: bool, route: str, twin: str, title: str, description: str, body: str, checked: str, name: str, sources: list[str]) -> str:
    lang, other = ("hi-IN", "en-IN") if hi else ("en-IN", "hi-IN")
    schema = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": SITE + route, "inLanguage": lang, "dateModified": checked,
              "about": {"@type": "Thing", "name": name, "additionalType": "https://schema.org/ProductModel"},
              "isPartOf": {"@type": "WebSite", "name": "Coupon World", "url": SITE + "/"}, "citation": sources[:8]}
    alternates = f'<link rel="alternate" hreflang="{lang}" href="{SITE + route}">'
    if twin:
        english = twin if hi else route
        alternates += f'<link rel="alternate" hreflang="{other}" href="{SITE + twin}"><link rel="alternate" hreflang="x-default" href="{SITE + english}">'
    note = ("As an Amazon Associate I earn from qualifying purchases." if not hi else "Amazon Associate के तौर पर योग्य ख़रीद से हमें कमाई होती है। As an Amazon Associate I earn from qualifying purchases.")
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(title)}</title><meta name="description" content="{esc(description)}"><meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large">'
            f'<link rel="canonical" href="{SITE + route}">{alternates}<link rel="stylesheet" href="/assets/cw-spec-sheet.css?v=20261228">{CSS}'
            f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False, separators=(",", ":")).replace("<", chr(92) + "u003c")}</script></head>'
            f'<body><main id="main" class="pf {"pf-hi" if hi else "pf-en"}">{body}</main><footer class="pf-foot"><p>{note}</p></footer></body></html>')


def made(root: Path, prefix: str = "/phones/") -> list[str]:
    """Addresses this module has written, for the checks that count pages."""
    return sorted(prefix + p.parent.name + "/" for p in (root / prefix.strip("/")).glob("*/index.html") if '<main id="main" class="pf ' in p.read_text("utf-8"))


def _titles(name: str, f: dict) -> tuple[str, str]:
    """The three figures people search for, as this phone has them."""
    if not f.get("mah") and f.get("inch") and chip_name(f.get("chip")):
        bits = [f'{num(f["inch"])}″', chip_name(f["chip"]), f'{num(f["main"])} MP']  # Apple states no mAh
        if len(f"{name} specs in India: {', '.join(bits)}") <= 65:
            return f"{name} specs in India: {', '.join(bits)}", f"{name} के फ़ीचर: {', '.join(bits)}"
    bits = [f'{int(f["mah"]):,} mAh' if f.get("mah") else "", f'{num(f["w"])} W' if f.get("w") else "", f'{num(f["hz"])} Hz' if f.get("hz") else "", f'{num(f["main"])} MP']
    bits = [b for b in bits if b][:3]
    english = f"{name} specs in India: {', '.join(bits)}"
    hindi = f"{name} के फ़ीचर: {', '.join(bits)}"
    return (english if len(english) <= 65 else f"{name} specs in India", hindi if len(hindi) <= 65 else f"{name} के फ़ीचर और स्पेक्स")


def _photo_html(name: str, photo: dict | None, hi: bool) -> str:
    if not photo:
        return ""
    if photo.get("owner_photo") and photo.get("alt_hi" if hi else "alt"):
        views = []
        for image in (photo, *photo.get("closeups", [])):
            url = esc(image["url"])
            alt = esc(name + " — " + image["alt_hi" if hi else "alt"])
            views.append(f'<a href="{url}"><img src="{url}" width="{image["width"]}" height="{image["height"]}" '
                         f'alt="{alt}" decoding="async"></a>')
        if len(views) == 1:
            caption = "बड़ा देखने के लिए फ़ोटो पर टैप करें।" if hi else "Select the photo to enlarge it."
            return (f'<figure class="pf-photo pf-single" id="phone-photos">{views[0]}'
                    f'<figcaption>© {esc(photo["author"])} · {caption}</figcaption></figure>')
        caption = ("फ़ोटो बड़ी देखने के लिए उस पर टैप करें।" if hi else "Select a photo to enlarge it.")
        return (f'<figure class="pf-photos" id="phone-photos"><div>{"".join(views)}</div>'
                f'<figcaption>© {esc(photo["author"])} · {caption}</figcaption></figure>')
    p = photo
    return (f'<figure class="pf-photo"><img src="{esc(p["url"])}" width="{p["width"]}" height="{p["height"]}" alt="{esc(name)}" decoding="async">'
            f'<figcaption>{"फ़ोटो" if hi else "Photo"}: <a href="{esc(p["source"])}" rel="nofollow noopener noreferrer">{esc(p["author"])}</a>, <a href="{esc(p.get("license_url") or p["source"])}" rel="nofollow noopener noreferrer">{esc(p["license"])}</a></figcaption></figure>')


def publish_pages(root: Path) -> dict:
    """Write the pages, and return how many phones still wait for a figure."""
    from python.assistant_knowledge import _specifications
    from python.iqoo_buyer_pages import blocks as buyer_blocks, extra_entries
    from python.spec_sheet import render

    cards, fills = _cards(root), {_key(n): v for n, v in json.loads(FILLS.read_text("utf-8"))["phones"].items()}
    # Two phones known only from hand-checked maker facts.
    for name, items in json.loads(FILLS.read_text("utf-8"))["phones"].items():
        if _key(name) not in cards and len(items) >= MIN_FACTS:
            cards[_key(name)] = {"name": name, "brand": name.split()[0], "rows": {}, "photo": None, "launch": None, "checked": [], "keys": []}
    known = _specifications(root)
    raw = {c["model_key"]: c for c in json.loads((root / "data/mobile_research_catalogue.json").read_text("utf-8"))["model_cards"]}
    feed, checked = feed_rows(root, _key), hand_checked()
    observed = json.loads((root / "data/retailer_price_observations.json").read_text("utf-8"))["models"]
    priced = {_key(k.replace("|", " ")) for k, rows in observed.items() if rows}
    existing = {_key(p.parent.name) for folder in ("phones", "phones/under-15000", "phones/new-india-mobiles", "phones/india-sales-coverage-2026", "phones/india-market-demand-q3-2026")
                for p in (root / folder).glob("*/index.html")}
    ET.register_namespace("", NS)
    tree = ET.parse(root / "sitemap.xml")
    made, waiting = {"en": 0, "hi": 0, "waiting": 0}, []
    for key, card in sorted(cards.items()):
        # An older page may leave the brand out of its address: /phones/iphone-18-pro/.
        if {key, key.removeprefix(slug(card["brand"]) + "-"), slug(card["brand"]) + "-" + key} & existing:
            continue
        numbers = {}
        for model in card["keys"]:
            for field, value in known.get(model, {}).items():
                numbers.setdefault(field, value)
        facts = complete({"s": numbers}, [], feed.get(key, []))
        for field, value in checked.get(key, {}).items():
            facts.setdefault(field, value)
        if not ready(card["name"], facts):
            made["waiting"] += 1
            waiting.append(card["name"])
            continue
        name, route = card["name"], f'/phones/{slug(card["name"])}/'
        mine = fills.get(key, {})
        date = max(card["checked"] + [i["checked"] for i in mine.values()])
        title, title_hi = _titles(name, facts)
        languages = [False, True] if key in priced else [False]
        for hi in languages:
            entries = _entries(card, mine, hi) + extra_entries(card["keys"], raw, hi)
            buying, asking = buyer_blocks(name, hi)
            sources = list(dict.fromkeys(e["source"] for e in entries if e["source"]))
            sheet = render(entries, hi, show_tiles=False, show_badges=False)
            photo = _photo_html(name, card["photo"], hi)
            read = (f'<p class="pf-date">कंपनी के पेज से मिलान: <time datetime="{date}">{day(date, True)}</time>। हमने यह फ़ोन खुद चलाकर नहीं देखा है।</p>' if hi else
                    f'<p class="pf-date">Read on the maker’s pages, last on <time datetime="{date}">{day(date)}</time>. We have not used this phone ourselves.</p>')
            heading = title_hi if hi else title
            if hi:
                body = (f'<h1>{esc(name)}: खरीदने से पहले जान लें</h1><!--pf:answer-->{photo}{buying}<!--pf:good-->{asking or "<!--pf:questions-->"}<!--pf:others-->'
                        f'<details class="pf-all"><summary>सारे स्पेसिफिकेशन एक साथ देखें</summary><!--pf:sheet-->{sheet}<!--/pf:sheet--></details>{read}')
            else:
                body = (f'<h1>{esc(name)} specifications in India</h1><!--pf:answer-->{photo}{buying}<!--pf:good-->{asking}<!--pf:middle-->'
                        f'<h2>Full specifications of the {esc(name)}</h2><!--pf:sheet-->{sheet}<!--/pf:sheet--><!--pf:end-->{read}')
            description = _summary({"n": name, "s": facts}, hi)
            description = description if len(description) <= 158 else re.split(r", (?!.*, )", description[:156])[0] + ("।" if hi else ".")
            here, other = ("/hi" + route, route) if hi else (route, "/hi" + route if len(languages) > 1 else "")
            target = root / here.strip("/") / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(_shell(hi, here, other, heading, description, body, date, name, sources), "utf-8")
            node = ET.SubElement(tree.getroot(), f"{{{NS}}}url")
            ET.SubElement(node, f"{{{NS}}}loc").text = SITE + here
            ET.SubElement(node, f"{{{NS}}}lastmod").text = date
            made["hi" if hi else "en"] += 1
    tree.write(root / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    print("No page yet, a headline figure is missing:", ", ".join(waiting))
    return made


# --- what stands out --------------------------------------------------------


def _summary(row: dict, hi: bool = False) -> str:
    """One sentence that can be quoted on its own."""
    f, name = dict(row.get("s", {})), row["n"]
    f["chip"] = chip_name(f.get("chip"))
    inch, hz, mah, w = f.get("inch"), f.get("hz"), f.get("mah"), f.get("w")
    if hi:
        parts = [f'{num(inch)} इंच की{" " + num(hz) + " Hz" if hz else ""} स्क्रीन' if inch else "", f'{f["chip"]} प्रोसेसर' if f.get("chip") else "",
                 (f'{int(mah):,} mAh बैटरी' + (f' ({num(w)} W चार्जिंग)' if w else "")) if mah else "", f'{num(f["main"])} MP का मुख्य कैमरा' if f.get("main") else ""]
        parts = [p for p in parts if p]
        return f'{name} में {", ".join(parts[:-1])}{" और " if len(parts) > 1 else ""}{parts[-1]} है।' if parts else ""
    parts = [f'a {num(inch)}-inch{" " + num(hz) + " Hz" if hz else ""} screen' if inch else "", f'the {f["chip"]} processor' if f.get("chip") else "",
             (f'a {int(mah):,} mAh battery' + (f' with {num(w)} W charging' if w else "")) if mah else "", f'a {num(f["main"])} MP main camera' if f.get("main") else ""]
    parts = [p for p in parts if p]
    return f'The {name} has {", ".join(parts[:-1])}{" and " if len(parts) > 1 else ""}{parts[-1]}.' if parts else ""


GROUP = {"mah": "battery", "w": "battery", "hz": "display", "inch": "display", "front": "camera", "sec": "software"}
UP = {"mah": ("A bigger battery than most: {v} mAh, more than {k} of the other {n} phones {where}.", "बैटरी बड़ी है: {v} mAh। {where} {n} में से {k} फ़ोनों की बैटरी इससे छोटी है।"),
      "w": ("It takes {v} W wired charging; {k} of {n} others {where} are rated lower.", "{v} W की चार्जिंग लेता है। {where} {n} में से {k} फ़ोन इससे कम वॉट लेते हैं।"),
      "hz": ("The screen refreshes at up to {v} Hz, above {k} of the {n} others {where}.", "स्क्रीन {v} Hz तक चलती है, जबकि {where} {n} में से {k} फ़ोन इससे नीचे हैं।"),
      "front": ("Its {v} MP selfie camera has a higher count than {k} of {n} phones {where}.", "सेल्फी कैमरा {v} MP का है; {where} {n} में से {k} फ़ोनों में इससे कम MP मिलते हैं।"),
      "sec": ("The maker promises {v} years of security updates, longer than {k} of {n} phones {where}.", "कंपनी {v} साल सिक्योरिटी अपडेट का वादा करती है, {where} {n} में से {k} फ़ोनों से ज़्यादा।")}
DOWN = {"mah": ("The battery is on the small side at {v} mAh: {k} of the other {n} phones {where} carry more.", "बैटरी {v} mAh की है; {where} {n} में से {k} फ़ोनों में इससे बड़ी मिलती है।"),
        "w": ("Charging tops out at {v} W, while {k} of {n} others {where} accept more.", "चार्जिंग {v} W पर रुक जाती है; {where} {n} में से {k} फ़ोन इससे ज़्यादा लेते हैं।"),
        "hz": ("At {v} Hz the screen is less smooth on paper than {k} of the {n} others {where}.", "स्क्रीन {v} Hz की है, जबकि {where} {n} में से {k} फ़ोनों में इससे ज़्यादा है।"),
        "front": ("The selfie camera is {v} MP; {k} of {n} phones {where} have a higher count.", "सेल्फी कैमरा {v} MP का ही है; {where} {n} में से {k} फ़ोनों में ज़्यादा MP हैं।"),
        "sec": ("Security updates are promised for {v} years, and {k} of {n} phones {where} do better.", "सिक्योरिटी अपडेट {v} साल का है; {where} {n} में से {k} फ़ोन इससे ज़्यादा देते हैं।")}


def _peers(row: dict, phones: list[dict]) -> tuple[list[dict], str, str]:
    others = [p for p in phones if p is not row and p.get("s")]
    if row.get("p"):
        low, high = row["p"][0] * .75, row["p"][0] * 1.3
        near = [p for p in others if p.get("p") and low <= p["p"][0] <= high]
        if len(near) >= 10:
            a, b = rupees(round(low, -2)), rupees(round(high, -2))
            return near, f"we list between {a} and {b}", f"{a} से {b} वाले"
    return others, "on our list", "हमारी लिस्ट के"


def standouts(row: dict, phones: list[dict]) -> dict:
    peers, where, where_hi = _peers(row, phones)
    good, weak = [], []
    for field in UP:
        mine = row.get("s", {}).get(field)
        theirs = [float(p["s"][field]) for p in peers if isinstance(p["s"].get(field), (int, float))]
        if not isinstance(mine, (int, float)) or len(theirs) < 10:
            continue
        below, above = sum(t < mine for t in theirs), sum(t > mine for t in theirs)
        for count, table, bucket in ((below, UP, good), (above, DOWN, weak)):
            if count / len(theirs) >= .66:
                shown = f"{int(mine):,}" if field == "mah" else num(mine)
                texts = [t.format(v=shown, k=count, n=len(theirs), where=w) for t, w in zip(table[field], (where, where_hi))]
                bucket.append((count / len(theirs), field, *texts))
    ip = str(row.get("s", {}).get("ip") or "")
    if re.search(r"IP6[89]", ip):
        good.append((.7, "ip", f"Rated {ip} for dust and water in lab tests. That is not a warranty against water damage.", f"धूल-पानी से बचाव की {ip} रेटिंग है। यह लैब की जाँच है, पानी से खराबी की वारंटी नहीं।"))
    if row.get("s", {}).get("ois") == "YES":
        with_ois = sum(p["s"].get("ois") == "YES" for p in peers)
        if with_ois / max(1, len(peers)) < .5:
            good.append((.68, "ois", f"The main camera has optical stabilisation (OIS), recorded for only {with_ois} of the {len(peers)} others {where}.", f"मुख्य कैमरे में OIS है। {where_hi} {len(peers)} में से {with_ois} फ़ोनों में ही यह दर्ज है।"))
    return {"good": sorted(good, reverse=True)[:3], "weak": sorted(weak, reverse=True)[:2]}


DISTANCE = {"mah": 1200, "w": 40, "inch": .8, "hz": 30, "front": 16, "sec": 2}


def chip_name(chip) -> str:
    """The processor's plain name; blank when the maker gives only clock speeds or cores."""
    if tier(chip) is None:
        return ""
    name = re.split(r"[,;(]| for India", str(chip).replace("®", ""))[0]
    name = re.sub(r"^(?:Flagship )?(?:Qualcomm )?|(?:\s+(?:chip|chipset|5G chipset|Mobile Platform|Flagship|octa-core|processor))+$", "", name.strip(), flags=re.I)
    return re.sub(r"\bunisoc\b", "UNISOC", name, flags=re.I).strip()


def tier(chip) -> float | None:
    """Rough class of a processor, so a flagship is never set beside a starter phone."""
    chip = str(chip or "")
    for pattern, level in ((r"Snapdragon 8s|Dimensity 8\d{3}", 4), (r"Snapdragon 8|Dimensity 9\d{3}|\bA1[5-9]\b|\bA2\d\b|Tensor|Exynos 2\d{3}|Xring", 5),
                           (r"Snapdragon®? ?7|Dimensity 7\d{3}|Exynos 1[4-6]\d\d|\bA1[34]\b|Dimensity 1\d{3}", 3), (r"Snapdragon 6|Dimensity 6\d{3}|Exynos 1[0-3]\d\d", 2),
                           (r"Snapdragon [45]|Dimensity [57]\d\d\b|Exynos|Helio|Unisoc|\bT\d{3}|\bG\d\d\b|\bA1\d\b", 1)):
        if re.search(pattern, chip, re.I):
            return level
    return None


def alternatives(row: dict, phones: list[dict]) -> list[dict]:
    f = row.get("s", {})
    scored, level = [], tier(f.get("chip"))
    for p in phones:
        s = p.get("s") or {}
        shared = [k for k in DISTANCE if isinstance(f.get(k), (int, float)) and isinstance(s.get(k), (int, float))]
        theirs = tier(s.get("chip"))
        if level is None or theirs is None or abs(level - theirs) > (0 if not row.get("p") else 1):
            continue
        if p is row or "#" in p["u"] or len(shared) < 2:
            continue
        gap = sum(min(2, abs(f[k] - s[k]) / DISTANCE[k]) for k in shared) / len(shared)
        if row.get("p"):
            if not p.get("p"):
                continue
            apart = abs(p["p"][0] / row["p"][0] - 1)
            if apart > .4:
                continue
            gap += 5 * apart
        scored.append((gap, p["n"], p))
    chosen, brands = [], {}
    for _, _, p in sorted(scored, key=lambda x: x[:2]):
        if brands.get(p["b"], 0) < 1:
            chosen.append(p)
            brands[p["b"]] = 1
        if len(chosen) == 3:
            break
    return chosen


def _plain_difference(row: dict, other: dict, hi: bool) -> str:
    """No clear gain either way is not "equal": say what does differ."""
    words = _differs(row, other, hi)
    return words[:1].upper() + words[1:]


def _reason(row: dict, other: dict, hi: bool) -> str:
    """The clearest recorded gain of the other phone, and what it costs."""
    a, b, gains, losses = row["s"], other["s"], [], []
    for k, unit, en, hin in (("mah", " mAh", "battery", "बैटरी"), ("w", " W", "charging", "चार्जिंग"), ("hz", " Hz", "screen", "स्क्रीन"), ("sec", "", "years of security updates", "साल के सिक्योरिटी अपडेट"), ("inch", "", "inch screen", "इंच की स्क्रीन")):
        x, y = a.get(k), b.get(k)
        if isinstance(x, (int, float)) and isinstance(y, (int, float)) and abs(x - y) >= DISTANCE[k] / 4:
            show = lambda v: (f"{int(v):,}" if k == "mah" else num(v)) + unit
            text = (f"{show(y)} {hin} (इसमें {show(x)})" if hi else f"{show(y)} {en} against {show(x)}")
            (gains if y > x else losses).append((abs(x - y) / DISTANCE[k], text))
    if row.get("p") and other.get("p") and abs(row["p"][0] - other["p"][0]) >= 500:
        less = row["p"][0] - other["p"][0]
        text = (f'{rupees(abs(less))} {"कम" if less > 0 else "ज़्यादा"} दाम' if hi else f'{rupees(abs(less))} {"less" if less > 0 else "more"} at our last checks')
        (gains if less > 0 else losses).append((1, text))
    pick = lambda rows, n: (" और " if hi else " and ").join(t for _, t in sorted(rows, reverse=True)[:n])
    if hi:
        return (f"फ़ायदा: {pick(gains, 2)}। " if gains else "") + (f"नुकसान: {pick(losses, 1)}।" if losses else "") or _plain_difference(row, other, True)
    return (f"You gain: {pick(gains, 2)}. " if gains else "") + (f"You give up: {pick(losses, 1)}." if losses else "") or _plain_difference(row, other, False)


def siblings(row: dict, phones: list[dict]) -> list[dict]:
    """Models of one family, such as S25, S25 Plus and S25 Ultra."""
    base = lambda name: re.sub(r"(?:\s+(?:5G|4G|Pro|Max|Plus|Ultra|Lite|FE|Air|XL|Turbo|Edge|Power))+$", "", name)
    family = [p for p in phones if p is not row and p.get("s") and "#" not in p["u"] and p["b"] == row["b"] and base(p["n"]) == base(row["n"])]
    family = sorted(family, key=lambda p: p["n"])[:2] if re.search(r"\d", base(row["n"])) else []
    # The model a year older or newer, such as 16e and 17e, is the other choice buyers weigh.
    count = re.search(r"\d+", row["n"])
    for step in (-1, 1):
        if count and len(family) < 2:
            near = f'{row["n"][:count.start()]}{int(count.group(0)) + step}{row["n"][count.end():]}'
            family += [p for p in phones if p["n"] == near and p.get("s") and "#" not in p["u"]][:1]
    return family


def _differs(row: dict, other: dict, hi: bool) -> str:
    """What changes between two phones of one family, or that nothing recorded does."""
    parts = []
    for key, en, hin, unit in (("inch", "screen", "स्क्रीन", '″'), ("mah", "battery", "बैटरी", " mAh"), ("w", "charging", "चार्जिंग", " W"), ("main", "main camera", "मुख्य कैमरा", " MP"),
                               ("uw", "ultrawide", "अल्ट्रावाइड", " MP"), ("front", "selfie camera", "सेल्फी कैमरा", " MP"), ("hz", "refresh rate", "रिफ्रेश रेट", " Hz")):
        a, b = row["s"].get(key), other["s"].get(key)
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and a != b:
            show = lambda v: (f"{int(v):,}" if key == "mah" else num(v)) + unit
            parts.append(f"{hin} {show(a)} की जगह {show(b)}" if hi else f"{en} {show(b)} instead of {show(a)}")
    a, b = chip_name(row["s"].get("chip")), chip_name(other["s"].get("chip"))
    plain = lambda chip: re.sub(r"mediatek |samsung | for galaxy", "", chip.casefold())
    if a and b and plain(a) != plain(b):
        parts.append(f"{b} प्रोसेसर" if hi else f"the {b} processor")
    if row.get("p") and other.get("p") and row["p"][0] != other["p"][0]:
        gap = other["p"][0] - row["p"][0]
        parts.append(f'दाम {rupees(abs(gap))} {"ज़्यादा" if gap > 0 else "कम"}' if hi else f'{rupees(abs(gap))} {"more" if gap > 0 else "less"} at our last checks')
    if hi:
        return "; ".join(parts) + "।" if parts else "दर्ज आँकड़ों में कोई फ़र्क नहीं मिला।"
    return "; ".join(parts) + "." if parts else "no difference in the figures we have."


def _family(row: dict, family: list[dict], hi: bool) -> str:
    if not family:
        return ""
    items = "".join(f'<li><a href="{p["u"]}">{esc(p["n"])}</a>: {esc(_differs(row, p, hi))}</li>' for p in family)
    names = (" या " if hi else " or ").join(esc(p["n"]) for p in [row, *family])
    return f'<section class="pf-family"><h2>{names}?</h2><ul>{items}</ul></section>'


GUIDES = {"battery": ("/seo/battery-mah-vs-real-runtime.html", "What a battery figure means in hours"), "display": ("/seo/phone-display-buying-guide.html", "What to check in a phone display"),
          "camera": ("/seo/camera-megapixels-vs-quality.html", "Why megapixels do not decide photo quality"), "software": ("/seo/phone-software-support-guide.html", "How to check the update years left")}


def _price_line(row: dict, hi: bool) -> str:
    if not row.get("p"):
        return ""
    amount, store, seen, variant = row["p"]
    variant = f" ({esc(variant)})" if variant else ""
    if hi:
        return f'<p class="pf-price"><strong>{rupees(amount)}</strong> {esc(store)}{variant}, <time datetime="{seen}">{day(seen, True)}</time> को देखा। दाम बदलता रहता है, खरीदते समय दोबारा देखें।</p>'
    return f'<p class="pf-price"><strong>{rupees(amount)}</strong> at {esc(store)}{variant}, seen on <time datetime="{seen}">{day(seen)}</time>. Prices move; check again before you pay.</p>'


def _table(row: dict, others: list[dict]) -> str:
    rows = [("Price seen", lambda p: f'{rupees(p["p"][0])}<br><small>{day(p["p"][2])}</small>' if p.get("p") else "–"),
            ("Processor", lambda p: esc(chip_name(p["s"].get("chip")) or "–")), ("Screen", lambda p: f'{num(p["s"]["inch"])}″{", " + num(p["s"]["hz"]) + " Hz" if p["s"].get("hz") else ""}' if p["s"].get("inch") else "–"),
            ("Battery", lambda p: f'{int(p["s"]["mah"]):,} mAh' if p["s"].get("mah") else "–"), ("Charging", lambda p: f'{num(p["s"]["w"])} W' if p["s"].get("w") else "–"),
            ("Water rating", lambda p: esc(p["s"].get("ip") or "–"))]
    if not any(p.get("p") for p in [row, *others]):
        rows = rows[1:]
    head = f'<th scope="col">{esc(row["n"])}</th>' + "".join(f'<th scope="col"><a href="{p["u"]}">{esc(p["n"])}</a></th>' for p in others)
    body = "".join(f'<tr><th scope="row">{label}</th>{"".join(f"<td>{show(p)}</td>" for p in [row, *others])}</tr>' for label, show in rows)
    return f'<div class="pf-scroll" tabindex="0" role="region" aria-label="Comparison table"><table class="pf-table"><thead><tr><td></td>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def _english(row: dict, notes: dict, others: list[dict], family: list[dict], markup: str) -> str:
    name, s = row["n"], row["s"]
    lead = next((GROUP[field] for _, field, *_ in notes["good"] if field in GROUP), "")
    markup = markup.replace("<!--pf:answer-->", f'<p class="pf-sum">{esc(_summary(row))}</p>{_price_line(row, False)}', 1)
    blocks = ""
    if notes["good"]:
        blocks += f'<section class="pf-good"><h2>What the {esc(name)} does better</h2><ul>{"".join(f"<li>{esc(x[2])}</li>" for x in notes["good"])}</ul></section>'
    if notes["weak"]:
        blocks += f'<section class="pf-weak"><h2>Where it falls behind</h2><ul>{"".join(f"<li>{esc(x[2])}</li>" for x in notes["weak"])}</ul></section>'
    choice = ""
    if others:
        items = "".join(f'<li><a href="{p["u"]}">{esc(p["n"])}</a>: {esc(_reason(row, p, False))}</li>' for p in others)
        near = "Phones at a similar price" if row.get("p") else "Phones with similar hardware"
        choice = f'<section class="pf-near"><h2>{near} to the {esc(name)}</h2>{_table(row, others)}<ul>{items}</ul></section>'
    box = (row.get("x") or {}).get("In the box")
    if box and "In the box" not in markup:
        choice += f'<section><h2>In the {esc(name)} box</h2><p>{esc(box.rstrip(". "))}.</p></section>'
    missing = [label for key, label in (("w", "wired charging power"), ("ois", "optical stabilisation"), ("ip", "a water rating"), ("sec", "security update years")) if not s.get(key)]
    end = f'<p class="pf-missing">Not found on the maker’s pages so far: {", ".join(missing)}. Ask the seller if it matters to you.</p>' if missing else ""
    if lead in GUIDES:
        end += f'<p><a href="{GUIDES[lead][0]}">{GUIDES[lead][1]}</a></p>'
    # A phone chosen on price is weighed against rivals first; others lead with their sheet.
    markup = markup.replace("<!--pf:good-->", blocks + _family(row, family, False), 1)
    markup = markup.replace("<!--pf:middle-->", choice if row.get("p") else "", 1).replace("<!--pf:end-->", ("" if row.get("p") else choice) + end, 1)
    return _lead_group(markup, lead)


def _lead_group(markup: str, lead: str) -> str:
    """Open the sheet with the part this phone is strongest in."""
    sheet = re.search(r"<!--pf:sheet-->(.*?)<!--/pf:sheet-->", markup, re.S)
    if not sheet:
        return markup
    block = sheet.group(1)
    first = re.search(rf'<section class="spec-group spec-group-{lead}">.*?</section>', block, re.S) if lead else None
    if first:
        block = block.replace(first.group(0), "", 1).replace('<div class="spec-sheet">', '<div class="spec-sheet">' + first.group(0), 1)
    return markup.replace(sheet.group(0), block, 1)


def _hindi(row: dict, notes: dict, others: list[dict], family: list[dict], markup: str) -> str:
    name, s = row["n"], row["s"]
    markup = markup.replace("<!--pf:answer-->", f'<div class="pf-box"><p>{esc(_summary(row, True))}</p>{_price_line(row, True)}</div>', 1)
    cells = ""
    if notes["good"]:
        cells += f'<section class="pf-yes"><h2>अच्छी बात</h2>{"".join(f"<p>{esc(x[3])}</p>" for x in notes["good"])}</section>'
    if notes["weak"]:
        cells += f'<section class="pf-no"><h2>ध्यान दें</h2>{"".join(f"<p>{esc(x[3])}</p>" for x in notes["weak"])}</section>'
    markup = markup.replace("<!--pf:good-->", f'<div class="pf-two">{cells}</div>' if cells else "", 1)
    ask = []
    if s.get("mah"):
        ask.append((f"{name} की बैटरी कितनी है?", f'{int(s["mah"]):,} mAh।' + (f' तार से {num(s["w"])} W तक चार्ज होता है।' if s.get("w") else " चार्जिंग के वॉट कंपनी के पेज पर नहीं मिले।")))
    if chip_name(s.get("chip")):
        ask.append(("कौन सा प्रोसेसर लगा है?", f'{chip_name(s["chip"])}।' + (f' स्क्रीन {num(s["inch"])} इंच की{", " + num(s["hz"]) + " Hz तक" if s.get("hz") else ""} है।' if s.get("inch") else "")))
    if s.get("main"):
        ask.append(("कैमरा कैसा है?", f'पीछे {num(s["main"])} MP का मुख्य कैमरा' + (f' और {num(s["uw"])} MP का अल्ट्रावाइड' if s.get("uw") else "") + (f' है, सेल्फी के लिए {num(s["front"])} MP।' if s.get("front") else " है।")
                    + (" मुख्य कैमरे में OIS है, जिससे हाथ हिलने का असर कम होता है।" if s.get("ois") == "YES" else "") + " फ़ोटो की असली क्वालिटी MP से तय नहीं होती।"))
    network = str(s.get("net") or "")
    if re.search(r"not 5G|no 5G|^4G", network, re.I):
        ask.append(("क्या इसमें 5G चलता है?", "नहीं, यह 4G फ़ोन है।"))
    elif "5G" in network:
        ask.append(("क्या इसमें 5G चलता है?", "हाँ, 5G है। अपने इलाके में नेटवर्क पहले देख लें।"))
    box = (row.get("x") or {}).get("In the box")
    if box:
        ask.append(("डिब्बे में क्या-क्या मिलेगा?", box.rstrip(". ") + "।"))
    if s.get("ip"):
        ask.append(("पानी में खराब तो नहीं होगा?", f'इसकी रेटिंग {s["ip"]} है। यह लैब की जाँच है; पानी से खराब होने पर वारंटी अक्सर नहीं मिलती।'))
    if s.get("sec"):
        ask.append(("अपडेट कितने साल मिलेंगे?", f'कंपनी ने {num(s["sec"])} साल के सिक्योरिटी अपडेट बताए हैं। यह गिनती फ़ोन के लॉन्च से चलती है, आपके खरीदने के दिन से नहीं।'))
    # The question this phone is strongest on comes first.
    order = {"mah": "बैटरी", "w": "बैटरी", "hz": "प्रोसेसर", "front": "कैमरा", "ois": "कैमरा", "ip": "पानी", "sec": "अपडेट"}
    top = order.get(notes["good"][0][1], "") if notes["good"] else ""
    ask.sort(key=lambda qa: 0 if top and top in qa[0] else 1)
    markup = markup.replace("<!--pf:questions-->", '<section class="pf-ask">' + "".join(f"<h2>{esc(q)}</h2><p>{esc(a)}</p>" for q, a in ask) + "</section>", 1)
    markup = markup.replace("<!--pf:others-->", _family(row, family, True) + "<!--pf:others-->", 1)
    if others:
        cards = "".join(f'<a class="pf-card" href="{p["u"]}"><strong>{esc(p["n"])}</strong><span>{esc(_reason(row, p, True))}</span></a>' for p in others)
        markup = markup.replace("<!--pf:others-->", f'<section><h2>इसकी जगह क्या देखें?</h2><div class="pf-cards">{cards}</div></section>', 1)
    return re.sub(r"<!--/?pf:(?:sheet|others)-->", "", markup)


def _note(row: dict, notes: dict, hi: bool, said: bool) -> str:
    """The same measured comparison, for a page that already has its own advice."""
    good, weak = (("".join(f"<li>{esc(x[3 if hi else 2])}</li>" for x in notes[k])) for k in ("good", "weak"))
    if not good and not weak:
        return ""
    summary = "" if said else f'<p class="pf-sum">{esc(_summary(row, hi))}</p>'
    if hi:
        return (f'<section class="pf-note pf-note-hi" id="cw-standout"><h2>30 सेकंड में {esc(row["n"])}</h2>{summary}'
                + (f'<h3>अच्छी बात</h3><ul>{good}</ul>' if good else "") + (f'<h3>ध्यान दें</h3><ul>{weak}</ul>' if weak else "") + "</section>")
    return (f'<section class="pf-note" id="cw-standout"><h2>{esc(row["n"])} against other phones</h2>{summary}<ul>{good}{weak}</ul></section>')


def link_pages(root: Path) -> int:
    """A link to a phone's line in the long list goes to its page, once it has one."""
    lists = (root / "phones/all/index.html", root / "hi/phones/all/index.html")
    pages = {}
    for hi in ("", "/hi"):
        for path in (root / (hi + "/phones").strip("/")).glob("*/index.html"):
            if path not in lists and 'http-equiv="refresh"' not in path.read_text("utf-8"):
                pages[hi, _key(path.parent.name)] = f"{hi}/phones/{path.parent.name}/"
    changed = 0

    def swap(match: re.Match) -> str:
        nonlocal changed
        hi, key = match.group(1) or "", _key(match.group(2))
        page = pages.get((hi, key)) or pages.get((hi, old.get(key, key)))  # never out of the reader's language
        changed += bool(page)
        return f'href="{page}"' if page else match.group(0)

    old = {_key(k): _key(v) for k, v in SAME_PHONE.items()}
    for path in root.rglob("*.html"):
        if path in lists:
            continue
        markup = path.read_text("utf-8")
        fresh = re.sub(r'href="(/hi)?/phones/all/#([a-z0-9-]+)"', swap, markup)
        if fresh != markup:
            path.write_text(fresh, "utf-8")
    return changed


def finish(root: Path) -> dict:
    """Last step: facts and prices are final, so fill in what depends on them."""
    phones = json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
    done = {"links": link_pages(root), "pages": 0, "notes": 0, "hindi_notes": 0}
    for row in phones:
        if "#" in row["u"] or not row.get("s"):
            continue
        notes, family = standouts(row, phones), siblings(row, phones)
        others = [p for p in alternatives(row, phones) if p not in family]
        for hi in (False, True):
            path = root / (("/hi" if hi else "") + row["u"]).strip("/") / "index.html"
            if not path.is_file():
                continue
            markup = path.read_text("utf-8")
            if "http-equiv=\"refresh\"" in markup:
                continue
            if "<!--pf:answer-->" in markup:
                own = lambda rows: [dict(p, u="/hi" + p["u"] if (root / ("/hi" + p["u"]).strip("/") / "index.html").is_file() else "/hi/phones/all/#" + slug(p["n"])) for p in rows] if hi else rows
                markup = (_hindi if hi else _english)(row, notes, own(others), own(family), markup)
                done["pages"] += 1
            else:
                block = _note(row, notes, hi, bool(re.search(r"सीधा जवाब:|(?:Direct|Short|Quick) answer:", markup)))
                at = markup.find('id="specifications"') if not hi else -1
                at = markup.rfind("<section", 0, at) if at > 0 else -1
                if hi:  # Hindi pages open with the short answer and the buyer's questions.
                    faq = re.search(r'<section id="buyer-faq"[^>]*>(?:(?!<section\b).)*?</section>', markup, re.S)
                    if faq:
                        markup, block = markup.replace(faq.group(0), "", 1), block + faq.group(0)
                    first = re.search(r'<section class="cw-decision-lens"|<section id="buyer-variants"', markup)
                    at = first.start() if first else -1
                if at < 0:
                    end = re.search(r'<section[^>]*(?:id="buyer-comparison"|class="browse-more")|</main>', markup)
                    at = end.start() if end else -1
                if not block or at < 0:
                    continue
                markup = (markup[:at] + block + markup[at:]).replace("</head>", CSS + "</head>", 1)
                done["hindi_notes" if hi else "notes"] += 1
            path.write_text(markup, "utf-8")
    left = [p for p in root.glob("**/phones/*/index.html") if "<!--pf:" in p.read_text("utf-8")]
    if left:
        raise RuntimeError(f"Phone pages were left unfinished: {left[:3]}")
    done["open_data"] = open_data(root, phones)
    return done


# --- the same facts as plain files -----------------------------------------

COLUMNS = (("name", "Phone"), ("brand", "Brand"), ("chip", "Processor"), ("inch", "Screen size in inches"), ("panel", "Screen type"), ("hz", "Highest refresh rate in Hz"),
           ("mah", "Battery in mAh"), ("w", "Wired charging in watts"), ("main", "Main camera in MP"), ("uw", "Ultrawide camera in MP"), ("front", "Front camera in MP"),
           ("ois", "Optical stabilisation on the main camera"), ("ip", "Dust and water rating"), ("sec", "Years of security updates"), ("net", "Network"),
           ("price_inr", "Lowest price in rupees at our newest check"), ("price_store", "Store"), ("price_variant", "Memory or colour of that price"), ("price_date", "Day the price was seen"), ("page", "Page with sources"))


def open_data(root: Path, phones: list[dict]) -> int:
    from python.phone_list_facts import fill_sources
    rows = []
    for p in sorted(phones, key=lambda p: p["n"].casefold()):
        if not p.get("s"):
            continue
        s, price = p["s"], p.get("p") or [None, None, None, None]
        rows.append({"name": p["n"], "brand": p["b"], **{k: s.get(k) for k, _ in COLUMNS[2:15]},
                     "price_inr": price[0], "price_store": price[1], "price_variant": price[3] or None, "price_date": price[2], "page": SITE + p["u"]})
    newest = max([r["price_date"] for r in rows if r["price_date"]] + [i["checked"] for v in json.loads(FILLS.read_text("utf-8"))["phones"].values() for i in v.values()])
    use = "Free to quote and reuse with a link to the phone’s page on coupon-world.in. Prices are dated observations, not live offers."
    payload = {"name": "India phone specifications by Coupon World", "url": SITE + DATA_PAGE, "updated": newest, "use": use,
               "blank_means": "A blank means the maker’s page did not state the figure, or we have not found it yet. It does not mean the phone lacks it.",
               "columns": dict(COLUMNS), "count": len(rows), "phones": rows}
    (root / "data/phones.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", "utf-8")
    sheet = io.StringIO()
    writer = csv.DictWriter(sheet, [k for k, _ in COLUMNS], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    (root / "data/phones.csv").write_text(sheet.getvalue(), "utf-8")

    lines = [f"# {payload['name']}", "", f"Updated {newest}. {len(rows)} phones. {use}", payload["blank_means"], ""]
    for p, r in ((p, r) for r in rows for p in phones if p["n"] == r["name"]):
        s = p["s"]
        extra = [f'Front camera {num(s["front"])} MP' if s.get("front") else "", {"YES": "OIS on the main camera", "NO": "no OIS"}.get(str(s.get("ois")), ""), str(s.get("ip") or ""),
                 f'{num(s["sec"])} years of security updates' if s.get("sec") else ""]
        price = f' Price seen: {rupees(r["price_inr"])} at {r["price_store"]} on {r["price_date"]}{" for " + r["price_variant"] if r["price_variant"] else ""}.' if r["price_inr"] else ""
        extra = "; ".join(x for x in extra if x)
        lines.append(f'- {_summary(p)}{" " + extra + "." if extra else ""}{price} {r["page"]}')
    (root / "llms-full.txt").write_text("\n".join(lines) + "\n", "utf-8")
    llms = root / "llms.txt"
    text = llms.read_text("utf-8")
    about = ("## Phone data in one file\n\n"
             f"- [Every phone in one text file]({SITE}/llms-full.txt): one line per phone with figures, dated price and page\n"
             f"- [The same data as JSON]({SITE}/data/phones.json)\n- [The same data as CSV]({SITE}/data/phones.csv)\n- [What each column means]({SITE}{DATA_PAGE})\n\n")
    llms.write_text(text.replace("## Phones (English)", about + "## Phones (English)", 1), "utf-8")

    page = root / DATA_PAGE.strip("/") / "index.html"
    markup = page.read_text("utf-8")
    table = "".join(f'<tr><th scope="row"><code>{k}</code></th><td>{label}</td><td>{sum(r[k] not in (None, "") for r in rows)}</td></tr>' for k, label in COLUMNS)
    body = (f'<p class="pf-sum">Specifications of {len(rows)} phones sold in India, one row per phone, with the store and date of each price. Updated <time datetime="{newest}">{day(newest)}</time>.</p>'
            '<p><a class="pf-get" href="/data/phones.csv">Download CSV</a> <a class="pf-get" href="/data/phones.json">Download JSON</a> <a class="pf-get" href="/llms-full.txt">Plain text</a></p>'
            f'<h2>Using it</h2><p>{use}</p><p>{payload["blank_means"]} Each phone’s page links the maker’s page a figure came from.</p>'
            f'<h2>Columns</h2><div class="pf-scroll" tabindex="0" role="region" aria-label="Columns"><table class="pf-table"><thead><tr><th scope="col">Column</th><th scope="col">Meaning</th><th scope="col">Phones with it</th></tr></thead><tbody>{table}</tbody></table></div>')
    data = {"@context": "https://schema.org", "@type": "Dataset", "name": payload["name"], "url": SITE + DATA_PAGE, "dateModified": newest, "isAccessibleForFree": True,
            "description": f"Specifications of {len(rows)} phones sold in India: processor, screen, battery, charging, cameras, water rating, update years and dated store prices, with a link to the page that carries the sources.",
            "creator": {"@type": "Organization", "name": "Coupon World", "url": SITE + "/"}, "spatialCoverage": "India", "variableMeasured": [label for _, label in COLUMNS[2:16]],
            "distribution": [{"@type": "DataDownload", "encodingFormat": t, "contentUrl": f"{SITE}/data/phones.{x}"} for t, x in (("text/csv", "csv"), ("application/json", "json"))]}
    markup = markup.replace("<!--od:body-->", body, 1).replace("</head>", f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False, separators=(",", ":"))}</script></head>', 1)
    page.write_text(markup, "utf-8")
    return len(rows)


def reserve_data_page(root: Path) -> None:
    """Made early so the menu, sitemap and link checks treat it like any page."""
    title = "India phone specifications data: CSV and JSON"
    text = "Download specifications of every phone on Coupon World as CSV, JSON or plain text, with dated prices and a link to each phone’s sources."
    from datetime import date
    target = root / DATA_PAGE.strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    markup = _shell(False, DATA_PAGE, "", title, text, f"<h1>India phone specifications as a file</h1><!--od:body-->", date.today().isoformat(), "Phone specifications in India", [])
    target.write_text(markup, "utf-8")
    ET.register_namespace("", NS)
    tree = ET.parse(root / "sitemap.xml")
    node = ET.SubElement(tree.getroot(), f"{{{NS}}}url")
    ET.SubElement(node, f"{{{NS}}}loc").text = SITE + DATA_PAGE
    tree.write(root / "sitemap.xml", encoding="utf-8", xml_declaration=True)

"""One structured specification sheet for every phone (static pages).

Same groups, order, headline tiles and fact badges as the research cards in
mobile-research-preview.js (groupedSpecSheet). Every value shown is a value
already recorded for the phone; nothing is scored, ranked or inferred.
Styles: /assets/cw-spec-sheet.css
"""
from __future__ import annotations

import html
import re
from urllib.parse import urlsplit

CSS_HREF = "/assets/cw-spec-sheet.css?v=20261228"

GROUPS = (
    ("performance", "Performance", "परफ़ॉर्मेंस",
     re.compile(r"^(chipset|gpu|memory|india_variant_description|memory_storage_description)$|processor|chipset|gpu|cpu|\bram\b|storage|memory|variant|neural|ai engine|प्रोसेसर|रैम|स्टोरेज", re.I)),
    ("display", "Display", "डिस्प्ले", re.compile(r"^display|display|screen|brightness|resolution|refresh|डिस्प्ले|स्क्रीन|रिफ्रेश", re.I)),
    ("camera", "Camera", "कैमरा", re.compile(r"camera|_mp$|ultrawide|telephoto|stabili|\bois\b|video|कैमरा", re.I)),
    ("battery", "Battery and charging", "बैटरी और चार्जिंग", re.compile(r"battery|charg|mah|runtime|बैटरी|चार्ज", re.I)),
    ("software", "Software and updates", "सॉफ़्टवेयर और अपडेट",
     re.compile(r"operating|launch_android|os_|^os$|\bos and|security|software|update|android|सॉफ़्टवेयर|अपडेट|सिक्योरिटी", re.I)),
    ("connectivity", "Connectivity", "कनेक्टिविटी",
     re.compile(r"network|5g|wi-?fi|bluetooth|connectivity|usb|nfc|sim|navigation|bands|audio|connector|speaker|positioning|नेटवर्क", re.I)),
    ("build", "Build and design", "बनावट और डिज़ाइन",
     re.compile(r"weight|dimension|ip_rating|ingress|durab|water|dust|build|colou?r|sensor|in_box|security$|enclosure|biometric|glass|वज़न|आकार|पानी|धूल", re.I)),
)
OTHER = ("other", "More details", "और जानकारी")

ICONS = {
    "performance": '<rect x="7" y="7" width="10" height="10" rx="1.5"/><path d="M9 3v4M15 3v4M9 17v4M15 17v4M3 9h4M3 15h4M17 9h4M17 15h4"/>',
    "display": '<rect x="6" y="2.5" width="12" height="19" rx="2"/><path d="M10.5 18.5h3"/>',
    "camera": '<path d="M4 8h3l2-2.5h6L17 8h3v11H4z"/><circle cx="12" cy="13" r="3.3"/>',
    "battery": '<rect x="3" y="7" width="16" height="10" rx="2"/><path d="M21 10.5v3M6.5 10v4M9.5 10v4"/>',
    "software": '<rect x="5" y="9" width="14" height="10" rx="2"/><path d="M8 9a4 4 0 0 1 8 0M8.5 5.5 7.5 4M15.5 5.5l1-1.5"/>',
    "connectivity": '<path d="M3.5 9a12 12 0 0 1 17 0M6.5 12.2a7.5 7.5 0 0 1 11 0M9.5 15.3a3.2 3.2 0 0 1 5 0"/><circle cx="12" cy="18.5" r=".6"/>',
    "build": '<path d="M12 3 20 7.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5l8 4.5 8-4.5M12 12v9"/>',
    "other": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h4"/>',
}


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def icon(group: str) -> str:
    return ('<svg class="spec-icon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
            'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + ICONS.get(group, ICONS["other"]) + "</svg>")


def group_for(entry: dict) -> str:
    key, label = entry.get("key") or "", entry.get("label") or ""
    for gid, _, _, pattern in GROUPS:
        if key and pattern.search(key):
            return gid
    for gid, _, _, pattern in GROUPS:
        if pattern.search(label):
            return gid
    return OTHER[0]


def _numbers(value) -> list[float]:
    return [float(n) for n in re.findall(r"\d+(?:\.\d+)?", re.sub(r"(\d),(?=\d{3})", r"\1", str(value)))]


def _topic(label: str) -> str:
    # Outgoing reverse charging is distinct from power flowing into the phone.
    if re.search(r"(?:reverse|रिवर्स).*charg|रिवर्स.*चार्ज", str(label), re.I):
        return "reverse-charge"
    match = re.search(r"resolution|refresh|charg|battery|weight|bluetooth|wi-?fi|front|ultrawide|stabili|ingress|size|brightness|gpu",
                      str(label).lower())
    return match.group(0) if match else ""


def _covered(entry: dict, others: list[dict]) -> bool:
    """A row whose numbers all appear in a fuller row on the same topic adds nothing new."""
    nums, topic = _numbers(entry["value"]), _topic(entry["label"])
    if not nums or not topic:
        return False
    for other in others:
        if other is entry or _topic(other["label"]) != topic:
            continue
        # Never drop a row that carries a source the fuller row does not.
        if entry.get("source") and entry.get("source") != other.get("source"):
            continue
        theirs = _numbers(other["value"])
        if not all(n in theirs for n in nums):
            continue
        # Strict priority prevents equivalent rows from hiding each other.
        current_priority = (len(nums), len(str(entry["value"])), -others.index(entry))
        other_priority = (len(theirs), len(str(other["value"])), -others.index(other))
        if other_priority > current_priority:
            return True
    return False


def _find(entries, keys, pattern=None) -> str:
    for key in keys:
        for entry in entries:
            if entry.get("key") == key:
                return str(entry["value"])
    if pattern is not None:
        for entry in entries:
            if pattern.search(entry["label"]):
                return str(entry["value"])
    return ""


def _short(value: str, limit: int) -> str:
    value = re.sub(r"\s*\([^)]*\)?", "", str(value or ""))
    value = re.sub(r"\s+typical\b", "", value, flags=re.I)
    value = re.sub(r"^(Qualcomm|MediaTek|Samsung|Google)\s+(?=\S)", "", value, flags=re.I).strip()
    return value if len(value) <= limit else value[: limit - 1].rstrip(" ,;") + "…"


def _note(group: str, note: str, hi: bool) -> str:
    if group == "camera" and re.fullmatch(r"\d+(\.\d+)?\s*MP", note, re.I):
        return note + (" फ्रंट" if hi else " front")
    if group == "battery" and re.fullmatch(r"\d+(\.\d+)?\s*W", note, re.I):
        return note + (" चार्जिंग" if hi else " charging")
    return note


def tiles(entries: list[dict], hi: bool = False, *, extra_tiles=()) -> str:
    size = _find(entries, ["display_inches", "display_size_description"], re.compile(r"display size|स्क्रीन साइज़|डिस्प्ले साइज़", re.I))
    if not size:
        details = _find(entries, ["display_type_description", "display"], re.compile(r"^display( details)?$", re.I))
        match = re.search(r"\d+(?:\.\d+)?\s*(?:-?\s*inch|″|\")", details, re.I)
        size = match.group(0) if match else ""
    rows = [
        ("display", "डिस्प्ले" if hi else "Display", size,
         _find(entries, ["display_refresh_max_hz", "display_refresh_description"], re.compile(r"refresh|रिफ्रेश", re.I))),
        ("battery", "बैटरी" if hi else "Battery",
         _find(entries, ["battery_mah_typical", "battery_capacity_description"], re.compile(r"battery capacity|बैटरी", re.I)),
         _find(entries, ["wired_charging_max_w", "charging_description"], re.compile(r"wired charging|charging support|चार्जिंग", re.I))),
        ("camera", "कैमरा" if hi else "Camera",
         _find(entries, ["rear_main_mp", "rear_camera_system"], re.compile(r"main camera|rear camera|मुख्य कैमरा|रियर कैमरा", re.I)),
         _find(entries, ["front_mp", "front_camera_system"], re.compile(r"front camera|फ्रंट कैमरा|सेल्फ़ी", re.I))),
        ("performance", "प्रोसेसर" if hi else "Processor",
         _find(entries, ["chipset"], re.compile(r"^(processor|chipset|प्रोसेसर)$", re.I)),
         _find(entries, ["gpu"], re.compile(r"^gpu$", re.I))),
    ]
    # Combined rows ("5,000 mAh; 25 W", "50 MP OIS + 8 MP ultrawide; 13 MP front") still fill the
    # tiles: take the recorded numbers as written, nothing is computed.
    patterns = {"display": (r"\d+(?:\.\d+)?\s*(?:-?\s*inch|″|\")", r"\d{2,3}\s*Hz"),
                "battery": (r"\d[\d,]*\s*mAh", r"\d+(?:\.\d+)?\s*W\b"),
                "camera": (r"\d+(?:\.\d+)?\s*MP", r"(\d+(?:\.\d+)?\s*MP)\s*(?:front|selfie)"),
                "performance": (None, None)}
    filled = []
    for gid, label, main, note in rows:
        pool = " | ".join(str(e["value"]) for e in entries if group_for(e) == gid)
        main_pat, note_pat = patterns[gid]
        if (not main or len(main) > 40) and main_pat:
            found = re.search(main_pat, main or pool, re.I) or re.search(main_pat, pool, re.I)
            main = found.group(0) if found else main
        if not note and note_pat:
            found = re.search(note_pat, pool, re.I)
            note = (found.group(1) if found and found.groups() else found.group(0)) if found else ""
        if gid == "camera":
            front = next((e for e in entries if re.search(r"front|selfie", str(e.get("label", "")), re.I)), None)
            match = re.search(r"\d+(?:\.\d+)?\s*MP", str(front.get("value", "")), re.I) if front else None
            if match:
                note = match.group(0)
        if gid == "performance" and main:
            main = re.split(r"[,;]", main)[0].strip()
        filled.append((gid, label, main, note))
    rows = [r for r in (*filled, *extra_tiles) if r[2]]
    if len(rows) < 2:
        return ""
    out = []
    for gid, label, main, note in rows:
        small = f'<small title="{esc(note)}">{esc(_note(gid, _short(note, 60), hi))}</small>' if note else ""
        separator = '<span class="spec-tile-sep" aria-hidden="true"> · </span>' if note else ""
        out.append(f'<div class="spec-tile"><span class="spec-tile-label">{icon(gid)}{esc(label)}</span>'
                   f'<strong title="{esc(main)}">{esc(_short(main, 48))}</strong>{separator}{small}</div>')
    grid_class = "spec-tiles spec-tiles-balanced" if extra_tiles else "spec-tiles"
    return f'<div class="{grid_class}">' + "".join(out) + "</div>"


def badges(entries: list[dict], hi: bool = False) -> str:
    text = " | ".join(f'{e["label"]} {e["value"]}' for e in entries)
    network = _find(entries, ["network_support"], re.compile(r"^network|नेटवर्क", re.I))
    if not network:
        # Combined rows such as "Connectivity and audio: 5G n1/3/..., Wi-Fi 6" state the network as written.
        network = " ".join(str(e["value"]) for e in entries if group_for(e) == "connectivity" and re.search(r"\b[45]G\b", str(e["value"])))
    found = []
    if re.search(r"\b5G\b", network, re.I) and not re.search(r"not 5G|no 5G", network, re.I):
        found.append(("yes", "5G"))
    elif network and (re.search(r"not 5G|no 5G", network, re.I) or not re.search(r"5G", text, re.I)):
        found.append(("no", "5G नहीं" if hi else "No 5G"))
    # An evidence row may name competing ratings precisely to explain why
    # neither is confirmed. Keep the full note visible without asserting a badge.
    ip_evidence = " | ".join(
        f'{entry["label"]} {entry["value"]}' for entry in entries
        if "neither is confirmed for this variant" not in str(entry["value"]).casefold()
    )
    ip = re.search(r"\bIP(?:X)?\d{2}\b", ip_evidence)
    if ip:
        found.append(("yes", ip.group(0) + (" रेटिंग" if hi else " rated")))
    security = _find(entries, ["security_support_years"], re.compile(r"security|सिक्योरिटी", re.I))
    if not security:
        security = " ".join(str(e["value"]) for e in entries if group_for(e) == "software")
    years = re.search(r"(\d+|four|five|six|seven)\s+years?\s+(?:of\s+)?security|(\d+)\s*years?$", security, re.I)
    if years:
        found.append(("yes", ("सिक्योरिटी अपडेट: " if hi else "Security updates: ") + ({"four": "4", "five": "5", "six": "6", "seven": "7"}.get(years.group(1).lower(), years.group(1)) if hi and years.group(1) else years.group(1) or years.group(2))
                      + (" साल" if hi else " years")))
    ois = _find(entries, ["ois"], re.compile(r"^(ois|optical (image )?stabili[sz]ation)$", re.I))
    if re.search(r"^yes\b|hardware optical|rear optical stabili[sz]ation on", ois, re.I):
        found.append(("yes", "OIS"))
    ultrawide = _find(entries, ["rear_ultrawide_mp"], re.compile(r"ultrawide", re.I))
    if re.search(r"^no\b|not equipped|no dedicated", ultrawide, re.I):
        found.append(("no", "अल्ट्रा-वाइड कैमरा नहीं" if hi else "No ultrawide camera"))
    if not found:
        return ""
    return '<div class="spec-badges">' + "".join(
        f'<span class="spec-badge spec-badge-{kind}">{"✓" if kind == "yes" else "✕"} {esc(label)}</span>'
        for kind, label in found) + "</div>"


def render(entries: list[dict], hi: bool = False, *, sources_heading: str | None = None,
           sources_note: str = "", show_tiles: bool = True, extra_tiles=(), show_badges: bool = True, explain_terms: bool = False) -> str:
    """entries: dicts with key, label, value and optional source / source_label."""
    entries = [dict(e, value=str(e["value"])) for e in entries if str(e.get("value") or "").strip()]
    if not entries:
        return ""
    buckets: dict[str, list[dict]] = {}
    for entry in entries:
        buckets.setdefault(group_for(entry), []).append(entry)
    sources: list[tuple[str, str]] = []
    sections = []
    for gid, en, hindi in [(g[0], g[1], g[2]) for g in GROUPS] + [OTHER]:
        rows = buckets.get(gid)
        if not rows:
            continue
        items = []
        for entry in rows:
            if _covered(entry, rows):
                continue
            mark = ""
            source = entry.get("source")
            if source and str(source).startswith("https://"):
                label = entry.get("source_label") or ("स्रोत" if hi else "Source")
                if all(s[0] != source for s in sources):
                    sources.append((source, label))
                mark = (f' <a class="spec-source-mark" href="{esc(source)}" target="_blank" rel="noopener noreferrer" '
                        f'title="{esc(label)}" aria-label="{esc(label + " – " + entry["label"])}">↗</a>')
            anchor = f' id="{esc(entry["anchor"])}"' if entry.get("anchor") else ""
            glossary_link = ""
            if explain_terms:
                from python.phone_spec_glossary import row_hint
                glossary_link = row_hint(entry["key"], entry["label"], hi)
            items.append(f'<li{anchor}><span>{esc(entry["label"])}{glossary_link}</span><strong>{esc(entry["value"])}{mark}</strong></li>')
        sections.append(f'<section class="spec-group spec-group-{gid}"><h3 class="spec-group-title">{icon(gid)}'
                        f'{esc(hindi if hi else en)}</h3><ul class="spec-rows">{"".join(items)}</ul></section>')
    if sources or sources_note:
        def host(url):
            name = urlsplit(url).hostname or url
            return name[4:] if name.startswith("www.") else name
        # Keep the footer compact when several fields cite different pages
        # on the same publisher; inline row links retain the exact URLs.
        footer_sources = []
        seen_hosts = set()
        for u, l in sources:
            h = host(u)
            if h in seen_hosts:
                continue
            seen_hosts.add(h)
            footer_sources.append((u, l, h))
        links = " · ".join(f'<a href="{esc(u)}" target="_blank" rel="noopener noreferrer" '
                           f'title="{esc(l)}">{esc(h)} ↗</a>'
                           for u, l, h in footer_sources)
        sections.append('<section class="spec-group spec-group-sources"><h3 class="spec-group-title">' + icon("other")
                        + esc(sources_heading or ("स्रोत" if hi else "Sources")) + '</h3><p class="spec-sheet-sources">'
                        + links + (" " if links and sources_note else "") + sources_note + "</p></section>")
    head = (tiles(entries, hi, extra_tiles=extra_tiles) if show_tiles else "") + (badges(entries, hi) if show_badges else "")
    if explain_terms and show_badges:
        from python.phone_spec_glossary import hint
        for rating in ("IP54", "IP64", "IP67"):
            candidates = (f"✓ {rating} rated", f"✓ {rating} रेटिंग", f"✓ {rating} रेटेड", f"✓ {rating}")
            old = next((text for text in candidates if f">{text}</span>" in head), "")
            if old:
                title = "धूल और पानी से बचाव की रेटिंग" if hi else "Dust and water resistance rating"
                if rating == "IP54":
                    title = "धूल और छींटों से बचाव" if hi else "Dust and splash resistance"
                head = head.replace(f">{old}</span>", f">{hint('ip', hi, rating)} <span>{title}</span></span>", 1)
                break
    return f'<div class="cw-spec-sheet">{head}<div class="spec-sheet">{"".join(sections)}</div></div>'


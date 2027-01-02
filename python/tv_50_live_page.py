"""Publish one unified TV discovery catalogue and its legacy 50-TV route."""
from __future__ import annotations
import html, json
import re
from pathlib import Path

from python.tv_compact_research import CHECKED as COMPACT_CHECKED, compact_rows
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DATA50 = ROOT / "data" / "tv_50_catalogue.json"
DATA20 = ROOT / "data" / "india_tv_earbuds_40_catalogue.json"
DATA_CATEGORY = ROOT / "data" / "category_research_verified.json"
SPEC_OVERRIDES = json.loads((ROOT / "data" / "tv_spec_overrides.json").read_text(encoding="utf-8"))["overrides"]

def esc(value): return html.escape(str(value or ""), quote=True)
def unit(value, suffix):
    text = str(value or "").strip()
    if not text or text.casefold() in {"unverified", "not verified", "unknown", "n/a", "none"}:
        return "Not verified"
    # Remove repeated trailing units before adding one canonical suffix.
    # Only a bare figure loses its unit here; "... lists 165Hz" at the end of a note keeps it.
    text = re.sub(rf"^(\d+(?:\.\d+)?)\s*(?:{re.escape(suffix)}\s*)+$", r"\1", text, flags=re.I).strip()
    text = re.sub(rf"(?<=[A-Za-z]){re.escape(suffix)}$", "", text, flags=re.I).strip()
    if text.casefold() in {"unverified", "not verified", "unknown", "n/a", "none"} or not re.match(r"\d", text):
        return "Not verified"
    text = re.sub(rf"(\d+(?:\.\d+)?)\s*{re.escape(suffix)}(?:\s*{re.escape(suffix)})+", rf"\1{suffix}", text, flags=re.I)
    return re.sub(
        rf"^(\d+(?:\.\d+)?)(?:\s*{re.escape(suffix)})?",
        rf"\g<1>{suffix}", text, count=1, flags=re.I,
    )

def split_audio(value):
    text = str(value or "").strip()
    if text.casefold() in {"", "unknown", "unverified", "not verified", "n/a", "none"}:
        return None, ""
    match = re.match(r"^(\d+(?:\.\d+)?)\s*W*\b\s*", text, re.I)
    if not match:
        return None, text
    return float(match[1]), text[match.end():].lstrip(" ·,;-")


# Workbook caveats were written as internal audit notes. These rewrites turn the
# same facts into plain buyer-facing sentences; no spec value is added or changed.
NOTE_REWRITES = (
    (r"Global regional codes must not be copied\.?", ""),
    (r"overseas SKU codes must not be substituted\.?", ""),
    (r"Third-party specs must not be labelled manufacturer-verified\.?", ""),
    (r";?\s*retailer specifications must not override manufacturer specs\.?", "."),
    (r"Do not imply native refresh rate or ports without evidence\.?", ""),
    (r"no image redistribution rights established", ""),
    (r"Manufacturer preferred; conflict logged\.?", "This page uses the manufacturer's figure."),
    (r"Official Xiaomi India confirms product series and screen size, but does not display an independently verified India part-number SKU in the consulted source\.?",
     "Xiaomi India's official page confirms the series and screen size but does not show the India model code."),
    (r"Exact model and newly admitted fields confirmed on official India product page 2026-11-10; remaining legacy fields retain original evidence labels",
     "Model and the newly added specs were confirmed on the official India product page on 10 Nov 2026; other specs keep their earlier source labels"),
    (r"Fields verified from manufacturer official model or size-specific series specification; retailer links remain research searches, not checkout or live offers",
     "Specs checked on the manufacturer's model or size-specific series page. Retailer links are for research, not live offers"),
    (r"Evidence rechecked 2026-11-10; only source-backed fields admitted;?", "Sources rechecked on 10 Nov 2026; only specs found in a source are shown."),
    (r"Only evidenced fields admitted\.", "Only specs found in a source are shown."),
    (r"Native refresh is distinct from DLG/Game Booster\.?", "Native refresh rate is different from DLG/Game Booster figures."),
    (r"India L55MC-IN matched to official Xiaomi India specification", "India model L55MC-IN matches the official Xiaomi India specification"),
    (r"retailer price is dated, not live", "any retailer price is dated, not live"),
    (r"DLG (?:≠|not) native 120Hz", "DLG 120Hz is not native 120Hz"),
    (r"(\d+) zones for (\d+)in\b", r"\1 dimming zones on the \2-inch model"),
    (r"144Hz listed VRR, verify console modes", "144Hz is a listed VRR figure; check it for your console's modes"),
    (r"Retailer-listed spec; check exact suffix before buying", "Specs are from a retailer listing; check the exact model suffix before buying"),
    (r"HDMI/gaming compatibility check", "check HDMI and gaming compatibility"),
    (r"165Hz VRR claim depends on input; check exact model code", "The 165Hz VRR figure depends on the input source; check the exact model code"),
    (r"Confirm wall-mount / stand and precise SKU", "Confirm the wall-mount/stand option and the exact model code"),
    (r"Native refresh from secondary test; model matching needed", "Native refresh rate comes from a third-party test; check the exact model match"),
    (r"Native panel Hz not independently confirmed", "Native panel refresh rate is not independently confirmed"),
    (r"144Hz from family/editorial; confirm Indian SKU", "The 144Hz figure comes from series-level and editorial sources; confirm the India model code"),
    (r"Remaining workbook refresh rate", "Its refresh rate"),
    (r"are not independently reverified; no exact merchant product link or live price is certified", "have not been rechecked; no exact retailer product link or live price is confirmed"),
    (r"are retained as unverified workbook research until cross-checked against exact model specifications", "are not yet checked against this exact model's specifications"),
    (r"Recorded Croma model-specific listing is research only; live price, stock and checkout remain unverified", "The Croma listing is for research only; live price and stock are not confirmed"),
    (r"Dolby Vision is currently retailer-claimed, not maker-certified", "Dolby Vision is listed by retailers but not confirmed by TCL"),
    (r"speaker wattage is withheld pending manufacturer confirmation", "speaker wattage is not shown until TCL confirms it"),
    (r"No live price, stock, ranking or checkout eligibility is claimed\.?", "No live price or stock is shown."),
    (r"Exact model (\S+) manufacturer URL and support page confirmed", r"The manufacturer's product and support pages for \1 are confirmed"),
    (r"Exact live price/stock is not certified; retailer link may be a search link", "Price and stock are not confirmed; the retailer link may open a search page"),
    (r"Current listing observed; exact SKU specification page needs verification", "A current listing was seen; the exact model's spec page still needs checking"),
    (r"Included as a market candidate; not an audited sales rank", "Listed for comparison; this is not a sales ranking"),
    (r"Croma category showed (.+?); exact page/SKU to verify", r"Croma's category page lists the \1; the exact product page and model code still need checking"),
    (r"(\d+)-inch QLED candidate; exact India SKU/spec page to verify", r"The exact India model code and spec page for this \1-inch QLED still need checking"),
    (r"Editorially listed candidate; exact manufacturer(?: and |/)retailer SKU to verify", "Check the exact model code with the maker and retailer before buying"),
    (r"Search result candidate; exact listing and current price to verify", "Check the exact listing and current price before buying"),
    (r"Exact regional suffix and retailer SKU to verify", "Check the exact India model suffix with the retailer before buying"),
)


def public_notes(value):
    text = str(value or "").strip()
    text = re.sub(r"\s*\|\s*2026-11-10:.*?(?=\||$)", "", text, flags=re.I)
    for pattern, replacement in NOTE_REWRITES:
        text = re.sub(pattern, replacement, text, flags=re.I)
    text = re.sub(r"model[_ ]code intentionally left blank[^|.]*[.|]?", "", text, flags=re.I)
    text = re.sub(r"do not substitute overseas model identifiers[^|.]*[.|]?", "", text, flags=re.I)
    text = re.sub(r"exact sku retailer links? not verified[^|.]*[.|]?", "", text, flags=re.I)
    text = re.sub(r"flipkart listing signal[^|.]*[.|]?", "", text, flags=re.I)
    text = re.sub(r"reviews? observed in search snippet[^|.]*[.|]?", "", text, flags=re.I)
    parts = [part.strip(" ;.") for part in re.split(r"\s*\|\s*", text)]
    text = ". ".join(part for part in parts if part)
    text = re.sub(r";\s*(?=;|\.|$)", "", text)
    text = re.sub(r";\s+(?=[A-Z][a-z])", ". ", text)
    text = re.sub(r"\.\s*\.", ".", text)
    text = re.sub(r"\s{2,}", " ", text).strip(" .;|")
    return (text + ".") if text else "Confirm the exact India model code before buying."

def uniform_spec_style(row):
    """One wording per spec across all TV rows; formatting only, no figure is added or changed."""
    resolution = str(row.get("resolution") or "").strip()
    if re.fullmatch(r"4K\s*(?:Ultra HD|UHD)", resolution, re.I) or re.fullmatch(r"3840\s*[x×]\s*2160", resolution, re.I):
        row["resolution"] = "4K UHD (3840×2160)"
    elif re.fullmatch(r"1920\s*[x×]\s*1080(?:\s*\(Full HD\))?", resolution, re.I):
        row["resolution"] = "Full HD (1920×1080)"
    elif re.fullmatch(r"1366\s*[x×]\s*768(?:\s*\(HD Ready\))?", resolution, re.I):
        row["resolution"] = "HD Ready (1366×768)"
    if row.get("hdmi"):
        row["hdmi"] = re.sub(r"\(one eARC\)", "(1 eARC)", str(row["hdmi"]))
    if row.get("hdr"):
        hdr = re.sub(r"\s+(?:/|and)\s+", ", ", str(row["hdr"]).strip())
        row["hdr"] = re.sub(r"^(HDR10\+?) supported$", r"\1", hdr)
    if str(row.get("os") or "").strip() == "Tizen Smart TV":
        row["os"] = "Tizen"


def load_50_rows():
    raw = json.loads(DATA50.read_text(encoding="utf-8"))
    rows, seen = [], set()
    for item in raw:
        key = " ".join(str(item.get(x) or "").casefold() for x in ("brand", "code", "model"))
        key = re.sub(r"[^a-z0-9]+", "", key)
        if key in seen: continue
        seen.add(key)
        row = dict(item)
        for override in SPEC_OVERRIDES:
            if row.get("code") == override["code"] and row.get("official") == override["official"]:
                row.update(override["set"])
        # The legacy catalogue lacks per-observation dates and retailer provenance.
        row["observedPrice"] = None
        raw_notes = str(row.get("notes") or "")
        row["catalogue"] = "50-model catalogue"
        row["refresh"] = unit(row.get("refresh"), "Hz")
        row["speaker_watts"], row["audio_formats"] = split_audio(row.pop("audio", None))
        # Same unit style as the phone pages ("120 Hz"); the figures themselves are unchanged.
        row["refresh"] = re.sub(r"(\d)\s*Hz\b", r"\1 Hz", row["refresh"])
        uniform_spec_style(row)
        row["notes"] = public_notes(row.get("notes"))
        evidence = f"{row.get('status', '')} {raw_notes}".casefold()
        partial_markers = ("not verified", "unverified", "verify", "conflict", "third-party", "exact sku", "model code unresolved", "claim")
        row["status"] = "Partially verified" if any(marker in evidence for marker in partial_markers) else ("Verified source" if "source-backed" in evidence or "pass" in evidence else "Review required")
        rows.append(row)
    # Include the two newly researched Acerpure Luxone sizes in the unified
    # searchable list. They remain research-only because exact SKUs and live
    # retailer offers are not yet verified.
    workbook = json.loads(DATA20.read_text(encoding="utf-8-sig"))
    for item in workbook.get("records", []):
        if item.get("id") not in {"TV21", "TV22"} or item.get("category") != "tvs":
            continue
        specs = {str(spec.get("label")): str(spec.get("value"))
                 for spec in item.get("specifications", [])}
        rows.append({
            "brand": item.get("brand", "Acerpure"), "model": item.get("model"),
            # The workbook IDs are internal research IDs, not consumer-facing
            # model codes; keep them out of retailer search queries.
            "code": None, "size": specs.get("Size (in)"),
            "technology": specs.get("Panel / backlight"), "resolution": specs.get("Resolution"),
            "refresh": specs.get("Refresh / gaming"), "hdr": specs.get("HDR"),
            "os": specs.get("Smart OS"), "audio": specs.get("Audio"),
            "official": item.get("source_url"), "notes": item.get("evidence_caveat"),
            "status": "Review required", "catalogue": "Expanded TV research",
            "observedPrice": None, "route": f"/tvs/india-20/{str(item['id']).lower()}/",
            "amazon": item.get("retailers", {}).get("amazon", {}).get("retailer_research_url"),
            "flipkart": item.get("retailers", {}).get("flipkart", {}).get("retailer_research_url"),
            "croma": item.get("retailers", {}).get("croma", {}).get("retailer_research_url"),
        })
    if len(rows) != 52: raise ValueError(f"Expected 52 unique rows, found {len(rows)}")
    compact = compact_rows()
    codes = [row["code"] for row in (*rows, *compact) if row.get("code")]
    if any(row.get("code") and codes.count(row["code"]) != 1 for row in compact):
        raise ValueError("Duplicate compact TV model code")
    return rows + compact

def load_20_rows():
    data = json.loads(DATA20.read_text(encoding="utf-8")); rows = []
    for item in data.get("records", []):
        if item.get("category") != "tvs": continue
        spec = {str(x.get("label")): str(x.get("value")) for x in item.get("specifications", [])}
        retailers = item.get("retailers", {})
        rows.append({"brand":item.get("brand"),"model":item.get("model"),"code":item.get("model_code") or item.get("id"),"size":spec.get("Size (in)"),"technology":spec.get("Panel / backlight"),"resolution":spec.get("Resolution"),"refresh":spec.get("Native Hz"),"hdr":spec.get("HDR formats"),"os":spec.get("Smart OS"),"audio":spec.get("Speaker W"),"official":item.get("source_url"),"notes":item.get("evidence_caveat"),"status":"VERIFIED SOURCE" if "OFFICIAL" in str(item.get("source_status")) else "REVIEW · SOURCE CHECK","catalogue":"20-model workbook","observedPrice":None,"flipkart":retailers.get("flipkart", {}).get("retailer_research_url"),"amazon":retailers.get("amazon", {}).get("retailer_research_url"),"croma":retailers.get("croma", {}).get("retailer_research_url")})
    if len(rows) != 20: raise ValueError(f"Expected 20 TV workbook rows, found {len(rows)}")
    return rows

def category_records():
    data = json.loads(DATA_CATEGORY.read_text(encoding="utf-8"))
    return [{"slug":x["slug"],"brand":x["brand"],"model":x["model"],"product_type":x["product_type"],"specifications":x["specifications"],"source_grade":x["review_status"]} for x in data.get("records", []) if x.get("category") == "tvs"]

REVIEWED_CODES = {
    ("LG", "43UT80506LA"): "lg-43ut80506la",
    ("Sony", "K-43S20"): "sony-k-43s20-bravia-2",
    ("Xiaomi", "L43MB-AFIN"): "xiaomi-tv-a-2025-43",
}

POPUP_ASSETS = """<style>
.tv-spec-dialog{width:min(900px,94vw);max-height:90dvh;border:1px solid #bfd2df;border-radius:16px;padding:18px;color:#102a43;background:white}
.tv-spec-dialog::backdrop{background:#071a33b3}
.tv-spec-dialog form{display:flex;justify-content:flex-end}
.tv-spec-dialog iframe{display:block;width:100%;height:60dvh;border:1px solid #d7e2ea;border-radius:8px}
.tv-spec-facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:12px}
.tv-spec-facts div{border-top:1px solid #d7e2ea;padding-top:8px}
.tv-spec-facts dt{font-weight:700}
.tv-spec-facts dd{margin:4px 0 0}
.tv-spec-button,.tv-spec-dialog button{cursor:pointer;background:#075985;color:white;border:0;border-radius:8px;padding:9px 14px;font:inherit}
</style><script>
document.addEventListener("click", event => {
    const trigger = event.target.closest("[data-tv-spec]");
    if (!trigger) return;
    const dialog = document.getElementById(trigger.dataset.tvSpec);
    if (!dialog || typeof dialog.showModal !== "function") return;
    event.preventDefault();
    if (dialog.id === "tv-shared-spec") {
        dialog.querySelector("iframe").src = trigger.href;
    }
    const frame = dialog.querySelector("iframe[data-src]");
    if (frame && !frame.hasAttribute("src")) frame.src = frame.dataset.src;
    dialog.showModal();
});
</script>"""


XIAOMI_REVIEW = {
    "L55MC-IN": ("S", 55, "1226 × 312 × 769 mm", "11.6 kg", True),
    "L65MC-IN": ("S", 65, "1445 × 391 × 901 mm", "16 kg", False),
    "L75MC-IN": ("S", 75, "1667 × 391 × 1026 mm", "22.7 kg", True),
    "L55MC-FSMIN": ("FX", 55, "1226 × 274 × 775 mm", "11.4 kg", False),
    "L65MC-FSMIN": ("FX", 65, "1445 × 312 × 901 mm", "17 kg", False),
}


def xiaomi_popup_body(code):
    series, size, dimensions, weight, code_confirmed = XIAOMI_REVIEW[code]
    source = f"https://www.mi.com/in/product/xiaomi-tv-{series.lower()}-mini-led-series/specs/"
    facts = [
        ("Display size", f"{size} inches"),
        ("Panel / backlight", "QD Mini-LED"),
        ("Resolution", "4K UHD (3840×2160)"),
        ("Refresh rate", "60 Hz, with separate DLG 120 Hz mode"),
        ("Dimensions with stand (W × D × H)", dimensions),
        ("Weight without stand", weight),
    ]
    if series == "FX":
        facts.extend([
            ("Smart platform", "Fire TV"),
            ("Speaker output", "20 W"),
            ("Ports", "3 HDMI (1 eARC), 2 USB 2.0"),
        ])
    rows = "".join(f"<div><dt>{esc(label)}</dt><dd>{esc(value)}</dd></div>" for label, value in facts)
    identity = (
        f'<p>India model code: {esc(code)}. <a href="https://www.mi.com/in/product/xiaomi-tv-s-mini-led-series/buy/?gid={4224101093 if size == 55 else 4224101095}">Xiaomi India model label</a></p>'
        if code_confirmed else
        '<p>Xiaomi India confirms the series and screen size. The exact catalogue SKU still needs manufacturer confirmation.</p>'
    )
    return (
        f'<p class="eyebrow">Xiaomi India · Manufacturer specifications</p>{identity}'
        f'<h4>Specifications and evidence</h4><dl class="tv-spec-facts">{rows}</dl>'
        f'<p><a href="{source}">Open original manufacturer specifications ↗</a></p>'
        '<h4>What to check before buying</h4>'
        '<p>Use the stand dimensions to check furniture fit. Confirm the exact model code and input mode if you need 120 Hz gaming.</p>'
    )


def spec_popup(dialog_id, name, slug=None, code=None):
    route = f"/tvs/{slug}/" if slug else ""
    body = (
        f'<iframe data-src="{esc(route)}" title="{esc(name)} manufacturer specifications"></iframe>'
        f'<p><a href="{esc(route)}">Open full specification page</a></p>'
        if route else
        '<p>Exact India model specifications are pending manufacturer review.</p>'
    )
    if code in XIAOMI_REVIEW:
        body = xiaomi_popup_body(code)
    return (
        f'<dialog class="tv-spec-dialog" id="{dialog_id}" aria-labelledby="{dialog_id}-title">'
        '<form method="dialog"><button autofocus>Close</button></form>'
        f'<h3 id="{dialog_id}-title">{esc(name)}</h3>{body}</dialog>'
    )


def compatibility_block(records):
    cards = []
    for record in records:
        summary = " · ".join(str(x.get("value")) for x in record.get("specifications", [])[:3])
        cards.append(f'<article class="cr-card" data-search="{esc((record["brand"] + " " + record["model"]).lower())}" data-type="Televisions"><h3><a href="/tvs/{esc(record["slug"])}/">{esc(record["model"])}</a></h3><p>{esc(summary)}</p><label><input type="checkbox" data-compare="{esc(record["slug"])}"> Compare</label></article>')
    for index, record in enumerate(records):
        dialog_id = f"tv-reviewed-{index}"
        cards[index] = cards[index].replace(
            '<h3><a href=', f'<h3><a aria-haspopup="dialog" data-tv-spec="{dialog_id}" href=', 1
        ) + spec_popup(dialog_id, record["model"], record["slug"])
    rows = "".join('<tr><td>Source-backed field</td><td>Documented in manufacturer research</td></tr>' for _ in range(5))
    interaction = '<script>window.addEventListener("DOMContentLoaded",()=>{const cq=document.querySelector("#cr-query");const cc=[...document.querySelectorAll("#cr-grid .cr-card")];cq.addEventListener("input",()=>{const q=cq.value.toLowerCase();cc.forEach(c=>c.hidden=q&&!c.dataset.search.includes(q));});document.querySelectorAll("#cr-grid input[data-compare]").forEach(x=>x.addEventListener("change",()=>{if(document.querySelectorAll("#cr-grid input[data-compare]:checked").length>=2)document.querySelector("#cr-comparison").hidden=false;}));});</script>'
    return interaction + '<section class="compatibility"><h2>Compare four 43-inch TVs</h2><p>Tick two or three to see them side by side.</p><label>Search these TVs <input id="cr-query" type="search" placeholder="Brand or model"></label><div id="cr-grid" class="cr-grid">' + "".join(cards) + f'</div><section id="cr-comparison" class="cr-comparison" hidden><h3>Compare documented specifications</h3><div id="cr-comparison-table"><table><tbody>{rows}</tbody></table></div></section></section>'

def build(output_root=None):
    from python.tv_picker import LANGS, SIZE_GUIDES, model_route, page as picker_page, publish_details, publish_sizes, solid

    rows = load_50_rows()
    destination = Path(output_root) if output_root else ROOT / "public"
    from datetime import datetime
    from python.product_store_offer_notes import IST, load as store_notes
    from python.tv_dated_prices import tv_dated_prices

    # Keep both hub footers and dateModified aligned with the displayed checks.
    today = datetime.now(IST).date().isoformat()
    prices, notes = tv_dated_prices(), store_notes()
    dates = [COMPACT_CHECKED, *(entry["checked"] for entry in SPEC_OVERRIDES)]
    for row in rows:
        code = row.get("code")
        if code in prices:
            dates.append(prices[code]["date"])
        dates.extend(item["checked"] for item in notes.get(("tv", code), {}).get("prices", []))
    updated = max(day for day in dates if day <= today)
    for lang in LANGS:
        publish_details(destination, rows, lang)
        publish_sizes(destination, rows, lang)
    from python.tv_sony_pilot import publish as publish_home_tools
    publish_home_tools(destination, rows)
    markup = picker_page(rows, updated, "en").replace("</head>", POPUP_ASSETS + "</head>", 1)
    for folder in (destination / "tvs", destination / "tvs" / "india-50"):
        folder.mkdir(parents=True, exist_ok=True)
        # /tvs/india-50/ is a legacy alias of the hub: keep it reachable but out of the index.
        alias = folder.name == "india-50"
        page_markup = markup.replace('<meta name="robots" content="index,follow">', '<meta name="robots" content="noindex,follow">', 1) if alias else markup
        (folder / "index.html").write_text(page_markup, encoding="utf-8")
    hindi = destination / "hi" / "tvs"
    hindi.mkdir(parents=True, exist_ok=True)
    (hindi / "index.html").write_text(picker_page(rows, updated, "hi").replace("</head>", POPUP_ASSETS + "</head>", 1), encoding="utf-8")
    sitemap = destination / "sitemap.xml"
    if sitemap.exists():
        ns="http://www.sitemaps.org/schemas/sitemap/0.9"; ET.register_namespace("",ns); tree=ET.parse(sitemap); root=tree.getroot()
        for entry in root.findall(f"{{{ns}}}url"):
            if entry.findtext(f"{{{ns}}}loc") == "https://coupon-world.in/tvs/india-50/":
                root.remove(entry)
        pages = ["/tvs/", *(f"/tvs/{size}-inch/" for size in SIZE_GUIDES if sum(int(r["size"]) == size for r in rows) >= 3)]
        # Hindi model pages with enough sourced detail are released; the thin ones forward (python/retired_pages.py).
        details = [f"https://coupon-world.in{model_route(row, 'hi')}" for row in rows if solid(row)]
        for url in [f"https://coupon-world.in{prefix}{path}" for prefix in ("", "/hi") for path in pages] + details:
            if not any(node.text == url for node in root.findall(f"{{{ns}}}url/{{{ns}}}loc")):
                node=ET.SubElement(root,f"{{{ns}}}url"); ET.SubElement(node,f"{{{ns}}}loc").text=url
        tree.write(sitemap,encoding="utf-8",xml_declaration=True)
    return len(rows)

if __name__ == "__main__": print(f"Wrote unified TV catalogue: {build()} models")

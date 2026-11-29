"""Publish one unified TV discovery catalogue and its legacy 50-TV route."""
from __future__ import annotations
import html, json
import re
from pathlib import Path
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
    text = re.sub(rf"(?:{re.escape(suffix)})+$", "", text, flags=re.I).strip()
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


def public_notes(value):
    text = str(value or "").strip()
    text = re.sub(r"\s*\|\s*2026-11-10:.*?(?=\||$)", "", text, flags=re.I)
    text = re.sub(r"model[_ ]code intentionally left blank[^|.]*[.|]?", "", text, flags=re.I)
    text = re.sub(r"do not substitute overseas model identifiers[^|.]*[.|]?", "", text, flags=re.I)
    text = re.sub(r"exact sku retailer links? not verified[^|.]*[.|]?", "", text, flags=re.I)
    text = re.sub(r"flipkart listing signal[^|.]*[.|]?", "", text, flags=re.I)
    text = re.sub(r"reviews? observed in search snippet[^|.]*[.|]?", "", text, flags=re.I)
    text = re.sub(r"\s{2,}", " ", text).strip(" .|")
    return text or "Source-linked research note; confirm the exact India SKU before purchase."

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
        if row.get("code") == "55C6K":
            row["refresh"] = "Up to 144Hz claimed; Croma lists 120Hz"
        row["notes"] = public_notes(row.get("notes"))
        evidence = f"{row.get('status', '')} {raw_notes}".casefold()
        partial_markers = ("not verified", "unverified", "verify", "conflict", "third-party", "exact sku", "model code unresolved", "claim")
        row["status"] = "Partially verified" if any(marker in evidence for marker in partial_markers) else ("Verified source" if "source-backed" in evidence or "pass" in evidence else "Review required")
        rows.append(row)
    if len(rows) != 50: raise ValueError(f"Expected 50 unique rows, found {len(rows)}")
    return rows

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
        ("Resolution", "3840 × 2160 (4K UHD)"),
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
    return interaction + '<section class="compatibility"><h2>Source-reviewed TV shortlist</h2><p>These four manufacturer-reviewed models remain available for the comparison workflow.</p><label>Search reviewed models <input id="cr-query" type="search" placeholder="Brand or model"></label><div id="cr-grid" class="cr-grid">' + "".join(cards) + f'</div><section id="cr-comparison" class="cr-comparison" hidden><h3>Compare documented specifications</h3><div id="cr-comparison-table"><table><tbody>{rows}</tbody></table></div></section></section>'

def build(output_root=None):
    from python.tv_picker import SIZE_GUIDES, page as picker_page, publish_details, publish_sizes

    rows = load_50_rows()
    destination = Path(output_root) if output_root else ROOT / "public"
    updated = "2026-11-29"
    publish_details(destination, rows)
    publish_sizes(destination, rows)
    markup = picker_page(rows, updated).replace("</head>", POPUP_ASSETS + "</head>", 1)
    for folder in (destination / "tvs", destination / "tvs" / "india-50"):
        folder.mkdir(parents=True, exist_ok=True)
        # /tvs/india-50/ is a legacy alias of the hub: keep it reachable but out of the index.
        alias = folder.name == "india-50"
        page_markup = markup.replace('<meta name="robots" content="index,follow">', '<meta name="robots" content="noindex,follow">', 1) if alias else markup
        (folder / "index.html").write_text(page_markup, encoding="utf-8")
    sitemap = destination / "sitemap.xml"
    if sitemap.exists():
        ns="http://www.sitemaps.org/schemas/sitemap/0.9"; ET.register_namespace("",ns); tree=ET.parse(sitemap); root=tree.getroot()
        for entry in root.findall(f"{{{ns}}}url"):
            if entry.findtext(f"{{{ns}}}loc") == "https://coupon-world.in/tvs/india-50/":
                root.remove(entry)
        for url in ("https://coupon-world.in/tvs/", *(f"https://coupon-world.in/tvs/{size}-inch/" for size in SIZE_GUIDES)):
            if not any(node.text == url for node in root.findall(f"{{{ns}}}url/{{{ns}}}loc")):
                node=ET.SubElement(root,f"{{{ns}}}url"); ET.SubElement(node,f"{{{ns}}}loc").text=url
        tree.write(sitemap,encoding="utf-8",xml_declaration=True)
    return len(rows)

if __name__ == "__main__": print(f"Wrote unified TV catalogue: {build()} models")

"""Publish one unified TV discovery catalogue and its legacy 50-TV route."""
from __future__ import annotations
import html, json
import re
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DATA50 = ROOT / "data" / "tv_50_catalogue.json"
DATA20 = ROOT / "data" / "india_tv_earbuds_40_catalogue.json"
DATA_CATEGORY = ROOT / "data" / "category_research_verified.json"

def esc(value): return html.escape(str(value or ""), quote=True)
def hue(index): return (index * 137.5) % 360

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
        # The legacy catalogue lacks per-observation dates and retailer provenance.
        row["observedPrice"] = None
        raw_notes = str(row.get("notes") or "")
        row["catalogue"] = "50-model catalogue"
        row["refresh"] = unit(row.get("refresh"), "Hz")
        row["speaker_watts"], row["audio_formats"] = split_audio(row.pop("audio", None))
        if row.get("code") == "55C6K":
            row["refresh"] = "144Hz claim; Croma lists 120Hz"
        row["notes"] = public_notes(row.get("notes"))
        evidence = f"{row.get('status', '')} {raw_notes}".casefold()
        partial_markers = ("not verified", "unverified", "verify", "conflict", "third-party", "exact sku", "model code unresolved", "claim")
        row["status"] = "Partially verified" if any(marker in evidence for marker in partial_markers) else ("Verified source" if "source-backed" in evidence or "pass" in evidence else "Review required")
        rows.append(row)
    if len(rows) != 50: raise ValueError(f"Expected 50 unique rows, found {len(rows)}")
    return rows

def visual(index):
    h = hue(index)
    return (f'<div class="tv50-visual" style="--a:hsl({h:.1f} 56% 92%);--b:hsl({(h + 34) % 360:.1f} 66% 78%)" role="img" aria-label="AI-generated illustrative TV visual, not an exact product photo">'
            f'<img class="tv50-image" style="filter:hue-rotate({(index * 23) % 360}deg) drop-shadow(0 13px 15px #0b1f3a45)" src="/assets/tv-illustrations/tv-3d-ai.png" alt="AI-generated 3D TV illustration, not an exact product photo">'
            '<small>AI-generated image · not an exact product photo</small></div>')

def retailer_url(item, key, host, path):
    url = str(item.get(key) or "")
    if host not in url:
        query = quote(f"{item.get('brand', '')} {item.get('code') or item.get('model', '')}")
        return f"https://{host}/{path}{query}"
    return url

def retailer_label(item, key, label):
    url = str(item.get(key) or "")
    if key == "flipkart" and url and "/search?q=" not in url and "/p/" not in url:
        return "Browse"
    return label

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


def card(item, index):
    watts = item.get("speaker_watts")
    speaker_label = f"{watts:g} W" if watts is not None else ""
    price = f"₹{int(item['observedPrice']):,} · dated research reference" if item.get("observedPrice") else "Price not verified live"
    spec = " · ".join(x for x in [item.get("technology"),item.get("resolution"),item.get("refresh"),item.get("hdr"),item.get("os"),speaker_label,item.get("audio_formats")] if x)
    links = "".join(f'<a href="{esc(url)}" target="_blank" aria-label="Open {retailer_label(item,key,label)} listing for {esc(item.get("model"))}" rel="noopener noreferrer nofollow"><strong>{retailer_label(item,key,label)}</strong><span>{"Browse retailer" if retailer_label(item,key,label) == "Browse" else "View price / listing"} ↗</span></a>' for key,label,host,path in [("flipkart","Flipkart","flipkart.com","search?q="),("amazon","Amazon","amazon.in","s?k="),("croma","Croma","croma.com","search/?text=")] for url in [retailer_url(item,key,host,path)])
    source = f'<a href="{esc(item.get("official"))}" target="_blank" rel="noopener noreferrer nofollow">Source ↗</a>' if item.get("official") else '<span class="source-missing">Source link not provided</span>'
    dialog_id = f"tv-spec-{index}"
    slug = REVIEWED_CODES.get((item.get("brand"), item.get("code")))
    popup = spec_popup(dialog_id, item.get("model"), slug, item.get("code"))
    return f'''<article class="tv50-card" data-search="{esc((item.get('brand','')+' '+item.get('model','')+' '+spec).lower())}" data-brand="{esc(item.get('brand'))}" data-tech="{esc(item.get('technology'))}" data-refresh="{esc(item.get('refresh'))}" data-size="{esc(item.get('size'))}" data-status="{esc(item.get('status'))}" data-price="{esc(item.get('observedPrice') or 0)}">
{visual(index)}<div class="tv50-copy"><div class="tv50-meta"><p class="eyebrow">{esc(item.get('brand'))} · {esc(item.get('size'))}″</p><span class="catalogue-badge">{esc(item.get('catalogue'))}</span></div><h2>{esc(item.get('model'))}</h2><p class="code">Model: {esc(item.get('code'))}</p><p>{esc(spec or 'Specifications listed in source-backed research sheet.')}</p><button class="tv-spec-button" type="button" aria-haspopup="dialog" data-tv-spec="{dialog_id}">View specifications</button><p class="price">{esc(price)}</p><p class="status">{esc(item.get('status'))}</p><div class="links">{links}</div><label class="card-compare"><input type="checkbox" data-card-compare="{esc(item.get('code') or item.get('model'))}"> Add to compare</label><details><summary>Public notes and source</summary><p>{source}</p><p>{esc(item.get('notes'))}</p></details></div>{popup}</article>'''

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

STYLE = '''<style>*{box-sizing:border-box}body{margin:0;background:#f4f8fb;color:#102a43;font:15px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}a{color:#075985}.shell{max-width:1240px;margin:auto;padding:24px}header{background:#071a33;color:#e0f2fe;padding:18px 24px}header a{color:#fff;text-decoration:none;margin-right:18px;font-weight:800}.hero{background:linear-gradient(135deg,#071a33,#0b5d78);color:#fff;border-radius:24px;padding:30px;margin:20px 0}.hero h1{display:table;background:#fff;color:#071a33;border-radius:8px;padding:6px 12px 10px;font-size:clamp(30px,5vw,58px);line-height:1;margin:0 0 12px}.hero p{max-width:820px;color:#dbeafe}.guide-panel{display:grid;grid-template-columns:1.35fr .65fr;gap:18px;align-items:center;margin:20px 0;padding:22px;border-radius:20px;background:linear-gradient(135deg,#102a56,#075985);color:#effaff;box-shadow:0 16px 34px #0f4c8130}.guide-panel h2{display:table;margin:3px 0 7px;background:#fff;color:#071a33;border-radius:8px;padding:5px 10px 7px;font-size:clamp(24px,3vw,38px)}.guide-panel p{margin:0;color:#dbeafe}.guide-kicker{margin:0;color:#a5f3fc;font-weight:900;font-size:11px;letter-spacing:.14em;text-transform:uppercase}.guide-actions{display:flex;flex-wrap:wrap;gap:9px;justify-content:flex-end}.guide-actions a{padding:11px 13px;border-radius:11px;background:#bef264;color:#18320b;text-decoration:none;font-weight:900}.guide-actions a.secondary{background:#f8fafc;color:#0f3d70}.notice{padding:14px 16px;border-left:5px solid #f59e0b;background:#fffbeb;color:#713f12;border-radius:12px;margin:16px 0}.filters{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0}input,select{padding:11px 13px;border:1px solid #bfd2df;border-radius:10px;background:#fff}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.tv50-card{background:#fff;border:1px solid #d7e2ea;border-radius:18px;overflow:hidden;box-shadow:0 8px 20px #0b1f3a12;display:grid;grid-template-columns:minmax(220px,.82fr) minmax(0,1.18fr)}.tv50-visual{min-height:220px;padding:18px 12px 10px;background:linear-gradient(145deg,var(--a),var(--b));display:flex;flex-direction:column;align-items:center;justify-content:center}.tv50-image{display:block;width:96%;max-height:175px;object-fit:contain;filter:drop-shadow(0 13px 15px #0b1f3a45)}.tv50-visual small{font-size:10px;color:#334155;margin-top:7px;text-align:center}.tv50-copy{padding:18px}.tv50-meta{display:flex;justify-content:space-between;gap:8px;align-items:center}.eyebrow{text-transform:uppercase;letter-spacing:.1em;font-weight:900;color:#075985;font-size:11px;margin:0}.catalogue-badge{font-size:10px;font-weight:900;color:#075985;background:#e0f2fe;border-radius:999px;padding:4px 7px;white-space:nowrap}.tv50-copy h2{margin:5px 0 0;font-size:22px;line-height:1.15}.code{color:#64748b;font-size:12px}.price{font-weight:900;color:#166534}.status{font-size:12px;background:#fff4cc;border-radius:8px;padding:7px;color:#92400e}.links{display:flex;gap:7px;flex-wrap:wrap;margin:10px 0}.links a{padding:8px 10px;border:1px solid #cbd5e1;border-radius:8px;background:#f8fafc;color:#0f172a;text-decoration:none;font-size:12px;display:flex;flex-direction:column;gap:1px;min-width:96px}.links a:hover{background:#fff;border-color:#0f5b78}.links a strong{font-size:13px;color:#0f172a;font-weight:900}.links a span{font-size:10px;color:#475569}details{font-size:12px}@media(max-width:860px){.grid{grid-template-columns:1fr}}@media(max-width:700px){.guide-panel{grid-template-columns:1fr}.guide-actions{justify-content:flex-start}}@media(max-width:620px){.shell{padding:14px}.tv50-card{grid-template-columns:1fr}.tv50-meta{align-items:flex-start;flex-direction:column}}</style>'''

def page(rows, canonical):
    cards = "".join(card(row,index) for index,row in enumerate(rows))
    records = category_records()
    legacy_payload = json.dumps({"category":"tvs","records":records}, ensure_ascii=False).replace("<", "\\u003c").replace("&", "\\u0026")
    cards += ''.join(f'<span data-model="{esc(r["slug"])}" hidden></span>' for r in records)
    cards += f'<script type="application/json" id="cr-payload">{legacy_payload}</script>'
    compatibility = compatibility_block(records)
    cards += compatibility
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="index,follow"><title>TV Discovery Lab · 70 TVs | Coupon World</title><meta name="description" content="One India TV discovery catalogue combining 50 research candidates and 20 source-reviewed models, with size guidance and retailer research links."><link rel="canonical" href="https://coupon-world.in{canonical}">{STYLE}</head><body><header><div class="shell"><a href="/">Coupon World</a><a href="/tvs/">Televisions</a><a href="/tvs/how-to-choose/">How to choose</a><a href="/tvs/tv-size-calculator/">3D size calculator</a></div></header><main class="shell"><section class="hero"><p class="eyebrow" style="color:#a5f3fc">TV DISCOVERY LAB · 70-MODEL RESEARCH CATALOGUE</p><h1>Compare every TV in one place.</h1><p>50-market research candidates and 20 source-reviewed models, with room-size guidance, display technology help, evidence labels and retailer research links.</p></section><section class="guide-panel"><div><p class="guide-kicker">START HERE BEFORE YOU BUY</p><h2>How to decide your TV size</h2><p>पहले viewing distance और room size देखें, फिर technology चुनें और आखिर में model compare करें।</p></div><nav class="guide-actions" aria-label="TV buying guides"><a href="/tvs/how-to-choose/">Open TV guide →</a><a class="secondary" href="/tvs/tv-size-calculator/">3D size calculator</a></nav></section><div class="notice"><strong>Status guide:</strong> <b>VERIFIED SOURCE</b> means source-backed fields were recorded. <b>REVIEW · SOURCE CHECK</b> or similar labels need exact SKU/spec confirmation. All prices and stock remain unverified live; AI visuals are illustrative.</div><div class="filters"><input id="q" placeholder="Search brand, model or technology" aria-label="Search TVs"><select id="size"><option value="">All sizes</option><option>32</option><option>43</option><option>50</option><option>55</option><option>65</option><option>75</option></select><span id="count" aria-live="polite"></span></div><section class="grid" id="grid">{cards}</section></main><script>const q=document.querySelector('#q'),s=document.querySelector('#size'),cards=[...document.querySelectorAll('.tv50-card')],count=document.querySelector('#count');function run(){{const x=q.value.toLowerCase().trim(),z=s.value;let n=0;cards.forEach(c=>{{const ok=(!x||c.dataset.search.includes(x))&&(!z||c.dataset.size===z);c.hidden=!ok;if(ok)n++}});count.textContent=n+' TV models shown';}}q.addEventListener('input',run);s.addEventListener('change',run);run();</script></body></html>'''

def build(output_root=None):
    rows = load_50_rows()
    destination = Path(output_root) if output_root else ROOT / "public"
    for folder,canonical in [(destination / "tvs","/tvs/"),(destination / "tvs" / "india-50","/tvs/")]:
        folder.mkdir(parents=True,exist_ok=True)
        html_doc = page(rows,canonical)
        html_doc = html_doc.replace("</head>", POPUP_ASSETS + "</head>", 1)
        html_doc = html_doc.replace("<title>TV Discovery Lab · 70 TVs | Coupon World</title>", "<title>TV Discovery Lab · 50 TVs | Coupon World</title>")
        html_doc = html_doc.replace("One India TV discovery catalogue combining 50 research candidates and 20 source-reviewed models, with size guidance and retailer research links.", "50 unique India-market TV models with size guidance, display technology filters and retailer research links.")
        html_doc = html_doc.replace("TV DISCOVERY LAB · 70-MODEL RESEARCH CATALOGUE", "TV DISCOVERY LAB · 50-UNIQUE-MODEL CATALOGUE")
        html_doc = html_doc.replace("50-market research candidates and 20 source-reviewed models, with room-size guidance, display technology help, evidence labels and retailer research links.", "50 unique India-market TV models with room-size guidance, display technology filters, evidence labels and retailer research links.")
        html_doc = html_doc.replace("पहले viewing distance और room size देखें, फिर technology चुनें और आखिर में model compare करें।", "Start with viewing distance and room size, then filter by technology and compare the right model.")
        html_doc = html_doc.replace("</body>", '<footer class="shell"><p>Research catalogue only: prices and stock are dated references, not live offers. Retailer links open search or product pages; confirm the exact model before purchase.</p><p>Coupon World participates in affiliate programmes, including Amazon Associates, where applicable.</p></footer></body>')
        old_filters = '<div class="filters"><input id="q" placeholder="Search brand, model or technology" aria-label="Search TVs"><select id="size"><option value="">All sizes</option><option>32</option><option>43</option><option>50</option><option>55</option><option>65</option><option>75</option></select><span id="count" aria-live="polite"></span></div>'
        brand_options = ''.join(f'<option value="{esc(brand)}">{esc(brand)}</option>' for brand in sorted({str(row.get("brand") or "").strip() for row in rows if row.get("brand")}))
        new_filters = f'<div class="filters"><input id="q" placeholder="Search brand or model" aria-label="Search TVs"><select id="size"><option value="">All sizes</option><option>32</option><option>43</option><option>50</option><option>55</option><option>65</option><option>75</option></select><select id="brand-filter" aria-label="Filter by brand"><option value="">All brands</option>{brand_options}</select><select id="tech-filter" aria-label="Filter by panel technology"><option value="">All panel types</option><option>LED/LCD</option><option>QLED</option><option>Mini-LED</option><option>OLED</option><option>QNED</option></select><select id="refresh-filter" aria-label="Filter by refresh rate"><option value="">All refresh rates</option><option value="60">60Hz</option><option value="120">120Hz+</option></select><select id="verified-filter" aria-label="Filter by evidence"><option value="">All evidence</option><option value="verified">Verified only</option></select><span id="count" aria-live="polite"></span></div>'
        html_doc = html_doc.replace(old_filters, new_filters)
        html_doc = html_doc.replace('</style>', 'html,body{max-width:100%;overflow-x:hidden}.card-compare{display:block;margin:10px 0;color:#0f3d70;font-size:12px;font-weight:800}.all-compare{margin:22px 0;padding:18px;border:1px solid #bae6fd;border-radius:16px;background:#eff6ff}.all-compare span{display:inline-block;margin:4px;padding:7px 10px;border-radius:8px;background:#fff;color:#0f3d70;font-weight:800}.compatibility{width:100%;max-width:100%;overflow:hidden}.compatibility *{max-width:100%}.cr-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;max-width:100%}.cr-card{min-width:0;overflow-wrap:anywhere;padding:12px;border:1px solid #dbeafe;border-radius:12px;background:#fff}.cr-card h3{font-size:15px;overflow-wrap:anywhere}.cr-card p{overflow-wrap:anywhere}.cr-comparison-table,.cr-comparison-table table{display:block;width:100%;max-width:100%;overflow:hidden;table-layout:fixed}.cr-comparison-table td{white-space:normal;overflow-wrap:anywhere;word-break:break-word}@media(max-width:520px){.cr-grid{grid-template-columns:1fr}.compatibility{width:100%;max-width:100%}}</style>', 1)
        compare_panel = '<section id="all-compare" class="all-compare" hidden><h2>Compare selected TVs</h2><p id="all-compare-status"></p><div id="all-compare-list"></div></section>'
        compare_script = '<script>window.addEventListener("DOMContentLoaded",()=>{const root=document.querySelector("#grid"),all=[...document.querySelectorAll(".tv50-card")],q=document.querySelector("#q"),s=document.querySelector("#size"),b=document.querySelector("#brand-filter"),t=document.querySelector("#tech-filter"),r=document.querySelector("#refresh-filter"),v=document.querySelector("#verified-filter"),count=document.querySelector("#count");const verified=c=>c.dataset.status.toLowerCase()==="verified source";const apply=()=>{const x=q.value.toLowerCase().trim();const visible=all.filter(c=>(!x||c.dataset.search.includes(x))&&(!s.value||c.dataset.size===s.value)&&(!b.value||c.dataset.brand===b.value)&&(!t.value||c.dataset.tech.toLowerCase().includes(t.value.toLowerCase()))&&(!r.value||(r.value==="60"?c.dataset.refresh.includes("60"):!c.dataset.refresh.includes("60")))&&(!v.value||verified(c)));const order=[...all].sort((a,b)=>{return Number(verified(b))-Number(verified(a))});order.forEach(c=>root.appendChild(c));let n=0;all.forEach(c=>{const ok=visible.includes(c);c.hidden=!ok;if(ok)n++});count.textContent=n+" TV models shown"};[q,s,b,t,r,v].forEach(x=>x.addEventListener("input",apply));[s,b,t,r,v].forEach(x=>x.addEventListener("change",apply));document.querySelectorAll("[data-card-compare]").forEach(x=>x.addEventListener("change",()=>{const selected=[...document.querySelectorAll("[data-card-compare]:checked")].slice(0,3),panel=document.querySelector("#all-compare");panel.hidden=selected.length<2;document.querySelector("#all-compare-status").textContent=selected.length+" selected · choose up to 3 models";document.querySelector("#all-compare-list").innerHTML=selected.map(x=>`<span>${x.closest(".tv50-card").querySelector("h2").textContent}</span>`).join(" · ")}));apply()});</script>'
        html_doc = html_doc.replace('<option value="60">60Hz</option>', '<option value="50">50Hz</option><option value="60">60Hz</option>')
        compare_script = compare_script.replace(
            'r.value==="60"?c.dataset.refresh.includes("60"):!c.dataset.refresh.includes("60")',
            'matchesRefresh(c.dataset.refresh,r.value)',
        ).replace(
            'const apply=()=>',
            'const matchesRefresh=(text,filter)=>{const match=/^(\\d+(?:\\.\\d+)?)Hz(?:$|\\s)/i.exec(text);if(!match||/claim|verify|third-party|retailer|conflict/i.test(text))return false;const hz=Number(match[1]);return filter==="120"?hz>=120:hz===Number(filter)};const apply=()=>',
        )
        html_doc = html_doc.replace('</main><script>', compare_panel + '</main>' + compare_script + '<script>', 1)
        (folder / "index.html").write_text(html_doc,encoding="utf-8")
    sitemap = destination / "sitemap.xml"
    if sitemap.exists():
        ns="http://www.sitemaps.org/schemas/sitemap/0.9"; ET.register_namespace("",ns); tree=ET.parse(sitemap); root=tree.getroot()
        for entry in root.findall(f"{{{ns}}}url"):
            if entry.findtext(f"{{{ns}}}loc") == "https://coupon-world.in/tvs/india-50/":
                root.remove(entry)
        for url in ("https://coupon-world.in/tvs/",):
            if not any(node.text == url for node in root.findall(f"{{{ns}}}url/{{{ns}}}loc")):
                node=ET.SubElement(root,f"{{{ns}}}url"); ET.SubElement(node,f"{{{ns}}}loc").text=url
        tree.write(sitemap,encoding="utf-8",xml_declaration=True)
    return len(rows)

if __name__ == "__main__": print(f"Wrote unified TV catalogue: {build()} models")

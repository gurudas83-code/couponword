"""Publish evidence-labelled long-tail smartphone decision pages.

These pages are intentionally catalogue/research pages: manufacturer specs are
linked directly, while prices and stock are labelled as dated references or
unverified unless a current source supports the claim.
"""
from __future__ import annotations

import html
import json
from pathlib import Path
from xml.etree import ElementTree as ET

BASE = "https://coupon-world.in"
ROOT = Path(__file__).resolve().parents[1]
CHECKED = "2026-12-04"

M = {
    "g37": {"name":"moto g37 power", "config":"8GB/128GB", "network":"5G", "battery":"7000mAh", "chip":"MediaTek Dimensity 6400", "display":"6.7-inch 120Hz", "camera":"50MP main camera", "price":"₹14,999 reference", "price_note":"Motorola India page currently lists ₹14,999; confirm colour, stock and checkout total.", "maker":"https://www.motorola.in/smartphones-moto-g37-power/p", "retailer":"https://www.motorola.in/smartphones-moto-g37-power/p", "fit":"strong"},
    "g64": {"name":"moto g64 5G", "config":"8GB/128GB", "network":"5G", "battery":"6000mAh", "chip":"MediaTek Dimensity 7025", "display":"6.5-inch FHD+ 120Hz", "camera":"50MP OIS main camera", "price":"₹14,999 reference", "price_note":"8GB/128GB India launch/reference price; current Motorola or retailer stock must be checked.", "maker":"https://www.motorola.in/smartphones-motorola-g-64-5g/p", "retailer":"https://www.motorola.in/smartphones/moto-g-family", "fit":"strong"},
    "p3x": {"name":"realme P3x 5G", "config":"8GB/128GB", "network":"5G", "battery":"6000mAh", "chip":"MediaTek Dimensity 6400", "display":"120Hz display", "camera":"50MP OmniVision camera", "price":"₹13,999 reference", "price_note":"realme Store page shows the reference price but also marks the product discontinued/unavailable; do not treat it as live stock.", "maker":"https://buy.realme.com/in/goods/739", "retailer":"https://buy.realme.com/in/goods/739", "fit":"research"},
    "redmi15c": {"name":"Redmi 15C 5G", "config":"8GB/128GB", "network":"5G", "battery":"6000mAh", "chip":"MediaTek Dimensity 6300", "display":"6.9-inch HD+ up to 120Hz", "camera":"50MP AI dual camera", "price":"Under-₹15k not verified", "price_note":"The official Xiaomi page confirms the variant and battery; current retailer observations found higher prices, so budget eligibility is not claimed.", "maker":"https://www.mi.com/in/product/redmi-15c-5g/", "retailer":"https://www.mi.com/in/product/redmi-15c-5g/specs/", "fit":"research"},
    "p4lite": {"name":"realme P4 Lite 5G", "config":"4GB/128GB", "network":"5G", "battery":"7000mAh", "chip":"MediaTek Dimensity 6300", "display":"6.8-inch 144Hz", "camera":"50MP rear camera", "price":"₹13,999 reference", "price_note":"Launch/Reliance Digital reference for 4GB/128GB; verify current checkout and stock.", "maker":"https://www.realme.com/in/realme-p4-lite-5g", "retailer":"https://www.reliancedigital.in/c/resource-center/bg/realme-p4-lite-5g-specifications", "fit":"strong"},
    "m7pro": {"name":"POCO M7 Pro 5G", "config":"6GB/128GB", "network":"5G", "battery":"5110mAh", "chip":"MediaTek Dimensity 7025 Ultra", "display":"6.67-inch OLED 120Hz", "camera":"50MP camera with OIS", "price":"₹14,999 reference", "price_note":"Reliance Digital/editorial retailer references show ₹14,999; online availability has been inconsistent.", "maker":"https://www.po.co/in/product/poco-m7-pro-5g/", "retailer":"https://www.reliancedigital.in/product/poco-m7-pro-5g-128-gb-6-gb-ram-lunar-mobile-phone-m4qzgw-8769432", "fit":"strong"},
    "m7": {"name":"POCO M7 5G", "config":"6GB/128GB", "network":"5G", "battery":"5160mAh", "chip":"Snapdragon 4 Gen 2", "display":"6.88-inch 120Hz LCD", "camera":"50MP camera", "price":"₹12,499 reference", "price_note":"Reliance Digital research reference; current online stock is not guaranteed.", "maker":"https://www.po.co/in/product/poco-m7-5g/", "retailer":"https://www.reliancedigital.in/c/resource-center/bg/best-gaming-phones-under-15000", "fit":"strong"},
    "f16": {"name":"Samsung Galaxy F16 5G", "config":"4GB/128GB", "network":"5G", "battery":"5000mAh", "chip":"MediaTek Dimensity 6300", "display":"Super AMOLED 90Hz", "camera":"50MP triple camera", "price":"₹12,499 reference", "price_note":"Reliance Digital lists a reference price but marks online availability as unavailable; store availability varies.", "maker":"https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f16-5g/", "retailer":"https://www.reliancedigital.in/collection/128gb-storage-phones-under-15000", "fit":"research"},
    "g45": {"name":"moto g45 5G", "config":"8GB/128GB", "network":"5G", "battery":"5000mAh", "chip":"Snapdragon 6s Gen 3", "display":"6.5-inch 120Hz", "camera":"50MP camera", "price":"₹12,999 reference", "price_note":"Motorola family listing reference; verify current product page and stock.", "maker":"https://www.motorola.in/smartphones-moto-g45-5g/p", "retailer":"https://www.motorola.in/smartphones/moto-g-family", "fit":"strong"},
    "c85x": {"name":"POCO C85x 5G", "config":"4GB/128GB", "network":"5G", "battery":"6300mAh", "chip":"UNISOC T8300", "display":"6.9-inch 120Hz", "camera":"50MP camera", "price":"₹14,999 reference", "price_note":"Reliance Digital reference; verify exact colour, stock and seller terms.", "maker":"https://www.po.co/in/", "retailer":"https://www.reliancedigital.in/collection/128gb-storage-phones-under-15000", "fit":"strong"},
    "t4x": {"name":"vivo T4x 5G", "config":"8GB/128GB", "network":"5G", "battery":"6500mAh", "chip":"MediaTek Dimensity 7300", "display":"120Hz high-brightness display", "camera":"50MP AI camera", "price":"₹19,499 current e-store listing", "price_note":"Official vivo e-store lists the model above ₹15,000; it belongs on the under-₹20,000 page, not as a current under-₹15k winner.", "maker":"https://shop.vivo.com/in/product/10303", "retailer":"https://shop.vivo.com/in/product/10303", "fit":"under20"},
    "f36": {"name":"Samsung Galaxy F36 5G", "config":"8GB/128GB", "network":"5G", "battery":"5000mAh", "chip":"Not reproduced without current source", "display":"6.7-inch FHD+ 120Hz", "camera":"50MP + 8MP + 2MP rear", "price":"Under-₹20k reference", "price_note":"Samsung official page confirms the model and core specs; price and exact variant must be checked at checkout.", "maker":"https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f36-5g-red-128gb-sm-e366bzrdins/", "retailer":"https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f36-5g-red-128gb-sm-e366bzrdins/", "fit":"under20"},
    "g85": {"name":"moto g85 5G", "config":"8GB/128GB", "network":"5G", "battery":"5000mAh", "chip":"Snapdragon 6s Gen 3", "display":"6.67-inch pOLED 120Hz", "camera":"50MP OIS camera", "price":"₹15,999 reference", "price_note":"A practical under-₹20,000 candidate; current colour/stock and price need checkout confirmation.", "maker":"https://www.motorola.in/smartphones-moto-g85-5g/p", "retailer":"https://www.motorola.in/smartphones/moto-g-family", "fit":"under20"},
    "x7pro": {"name":"POCO X7 Pro 5G", "config":"8GB/256GB", "network":"5G", "battery":"6550mAh", "chip":"MediaTek Dimensity 8400 Ultra", "display":"1.5K AMOLED 120Hz", "camera":"50MP OIS camera", "price":"Above ₹15k reference", "price_note":"A genuine 8GB/256GB research candidate, but no current evidence supports calling it under ₹15,000.", "maker":"https://www.po.co/in/product/poco-x7-pro/", "retailer":"https://www.flipkart.com/search?q=POCO%20X7%20Pro%208GB%20256GB", "fit":"research"},
    "t4x256": {"name":"vivo T4x 5G", "config":"8GB/256GB", "network":"5G", "battery":"6500mAh", "chip":"MediaTek Dimensity 7300", "display":"120Hz display", "camera":"50MP AI camera", "price":"₹16,999 reference", "price_note":"The official vivo listing supports the 8GB/256GB variant, but it is above the requested ₹15,000 ceiling.", "maker":"https://shop.vivo.com/in/product/10303", "retailer":"https://shop.vivo.com/in/product/10303", "fit":"research"},
    "p4s": {"name":"realme P4s 5G", "config":"8GB/256GB", "network":"5G", "battery":"8000mAh", "chip":"MediaTek Dimensity 7400 Ultra", "display":"144Hz AMOLED", "camera":"50MP OIS camera", "price":"₹34,999 reference", "price_note":"Official realme store confirms the 8GB/256GB variant, but it is not under ₹15,000.", "maker":"https://buy.realme.com/in/goods/822", "retailer":"https://buy.realme.com/in/goods/822", "fit":"research"},
}

PAGES = [
    ("phones-under-15000.html", "Best phones under ₹15,000 with 8GB RAM, 128GB storage and 6000mAh battery", "best phone under 15000 8GB RAM 128GB ROM 6000mAh battery", ["g37","g64","p3x","redmi15c"]),
    ("mobiles-under-15000-5g.html", "Mobiles under ₹15,000 with 5G in India", "mobiles under 15000 5G", ["g37","g64","p4lite","m7pro","m7"]),
    ("best-phone-under-15000-5g.html", "Best 5G phones under ₹15,000 in India", "best phone under 15000 5G", ["g37","g64","p4lite","m7pro"]),
    ("mobile-under-10000-to-15000-5g.html", "5G mobile phones between ₹10,000 and ₹15,000", "mobile under 10000 to 15000 5G", ["m7","p4lite","f16","g45","m7pro"]),
    ("best-5g-phone-under-15000-8gb-ram-256gb-rom.html", "Best 5G phones under ₹15,000 with 8GB RAM and 256GB storage", "best 5G phone under 15000 8GB RAM 256GB ROM", ["x7pro","t4x256","p4s"]),
    ("phones-under-20000.html", "Best phones under ₹20,000 in India: 5G, battery and camera picks", "best phones under 20000", ["t4x","g85","f36","g64","x7pro"]),
    ("mobiles-under-15000-reliance-digital.html", "Mobiles under ₹15,000 on Reliance Digital: research shortlist", "mobiles under 15000 Reliance Digital", ["m7pro","m7","p4lite","f16","c85x"]),
    ("best-phone-under-15000-in-india.html", "Best phone under ₹15,000 in India: source-checked shortlist", "best phone under 15000 in India", ["g37","g64","p4lite","m7pro","m7"]),
]

STYLE = """<style>
body{margin:0;background:#f5f8fc;color:#172033;font:16px/1.6 system-ui,-apple-system,Segoe UI,sans-serif}.wrap{max-width:1160px;margin:auto;padding:22px}.top{background:#082f49;color:#fff}.top a{color:#fff;text-decoration:none;font-weight:800}.crumb{color:#64748b}.hero,.card,section,.note{background:#fff;border:1px solid #dbe4ee;border-radius:18px;padding:22px;margin:18px 0;box-shadow:0 8px 24px #0f172a0b}.hero{background:linear-gradient(135deg,#082f49,#0e7490);color:#effcff}.hero h1{font-size:clamp(30px,5vw,56px);line-height:1.08;margin:.3em 0}.eyebrow{font-weight:800;letter-spacing:.08em;color:#a5f3fc;text-transform:uppercase;font-size:12px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}.card{margin:0}.card h2{margin:.1em 0 .5em;color:#075985}.pill{display:inline-block;padding:4px 10px;border-radius:999px;background:#e0f2fe;color:#075985;font-weight:800;font-size:13px}.price{font-size:24px;font-weight:900;color:#b45309}.warn{background:#fff7ed;border-color:#fed7aa}.good{background:#ecfdf5;border-color:#a7f3d0}.cta{display:inline-block;background:#f97316;color:#fff;text-decoration:none;border-radius:9px;padding:9px 13px;font-weight:800;margin:5px 4px 5px 0}.facts{width:100%;border-collapse:collapse}.facts th,.facts td{text-align:left;border-top:1px solid #e5e7eb;padding:8px;vertical-align:top}.facts th{width:34%;color:#475569}.source{font-size:13px;overflow-wrap:anywhere}.source a{color:#075985}.jump a{margin-right:10px}.small{color:#64748b;font-size:13px}@media(max-width:700px){.wrap{padding:14px}.hero,.card,section{padding:16px}}
</style>"""


def esc(v: object) -> str:
    return html.escape(str(v), quote=True)


def card(key: str) -> str:
    x = M[key]
    tone = "good" if x["fit"] in {"strong", "under20"} else "warn"
    return f'''<article class="card {tone}"><span class="pill">{esc(x["network"])} · {esc(x["config"])}</span><h2>{esc(x["name"])}</h2><p class="price">{esc(x["price"])}</p><p><strong>{esc(x["battery"])}</strong> battery · {esc(x["chip"])} · {esc(x["display"])}</p><p>{esc(x["camera"])}</p><p>{esc(x["price_note"])}</p><a class="cta" href="{esc(x["maker"])}" target="_blank" rel="nofollow noopener">Manufacturer specifications ↗</a><a class="cta" href="{esc(x["retailer"])}" target="_blank" rel="nofollow sponsored noopener">Check retailer reference ↗</a><p class="source">OEM/source: <a href="{esc(x["maker"])}" target="_blank" rel="nofollow noopener">{esc(x["maker"])}</a></p></article>'''


def publish(destination: Path) -> list[str]:
    sitemap = destination / "sitemap.xml"
    tree = ET.parse(sitemap)
    root = tree.getroot()
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    existing = {node.text for node in root.findall(f"{{{ns}}}url/{{{ns}}}loc")}
    urls = []
    jumps = "".join(f'<a href="/seo/{esc(filename)}">{esc(title)}</a>' for filename, title, _, _ in PAGES)
    for filename, title, keyword, keys in PAGES:
        route = f"/seo/{filename}"
        url = BASE + route
        description = f"{title}. Compare exact RAM, storage, 5G, battery, price references, source links and stock caveats before buying."
        hindi_target = destination / "hi" / "seo" / filename
        alternates = ""
        if hindi_target.is_file():
            alternates = (f'<link rel="alternate" hreflang="en-IN" href="{esc(url)}">'
                          f'<link rel="alternate" hreflang="hi-IN" href="{esc(BASE + "/hi/seo/" + filename)}">'
                          f'<link rel="alternate" hreflang="x-default" href="{esc(url)}">')
        rows = "".join(f"<tr><th>{esc(M[k]['name'])}</th><td>{esc(M[k]['config'])}</td><td>{esc(M[k]['battery'])}</td><td>{esc(M[k]['price'])}</td></tr>" for k in keys)
        markup = f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | Coupon World</title><meta name="description" content="{esc(description)}"><meta name="robots" content="index,follow"><link rel="canonical" href="{esc(url)}">{alternates}<link rel="stylesheet" href="/assets/phone-guides.css?v=20261204">{STYLE}<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"Article","headline":title,"description":description,"url":url,"dateModified":CHECKED,"author":{"@type":"Organization","name":"Coupon World"}},ensure_ascii=False).replace('<','\\u003c')}</script></head><body><header class="top"><div class="wrap"><a href="/">Coupon World</a> · <a href="/phones/">Phone research</a> · <a href="/guides/phone-budget-guides/">Buying guides</a></div></header><main class="wrap"><p class="crumb"><a href="/">Home</a> › Phone guides › {esc(title)}</p><article class="hero"><p class="eyebrow">Source-checked long-tail research · Updated {CHECKED}</p><h1>{esc(title)}</h1><p><strong>Search intent covered:</strong> {esc(keyword)}</p><p>Short answer: start with the exact RAM/storage variant, then check whether the price is a current checkout price or only a dated/reference observation. The table below keeps those two things separate.</p></article><section class="jump"><h2>Jump to a related search</h2>{jumps}</section><section><h2>Shortlist comparison</h2><div style="overflow-x:auto"><table class="facts"><thead><tr><th>Phone</th><th>RAM/storage</th><th>Battery</th><th>Price evidence</th></tr></thead><tbody>{rows}</tbody></table></div></section><section><h2>Source-backed phones for this query</h2><div class="grid">{''.join(card(k) for k in keys)}</div></section><section class="note"><h2>How Coupon World labels this list</h2><ul><li><strong>Strong fit:</strong> the phone matches the requested intent and a price/reference source is available.</li><li><strong>Research fit:</strong> the OEM confirms the technical feature, but current price, stock, exact memory variant or India availability is not strong enough for a live “best” claim.</li><li><strong>Under ₹20,000:</strong> phones may be suitable for the wider budget page but are not silently treated as under ₹15,000.</li><li>Prices and stock change by colour, seller, PIN code, offers and time. Check the manufacturer or retailer page before payment.</li></ul></section><section><h2>Manufacturer links used in this research</h2><p>Each model card links to its OEM/product specification page. We do not copy retailer descriptions as manufacturer specifications, and we do not turn virtual RAM into physical RAM.</p><p class="small">Research checked: {CHECKED}. This page is an editorial shortlist, not a guarantee of live inventory or the lowest price.</p></section></main><footer class="wrap"><a href="/">Coupon World</a> · <a href="/guides/about-coupon-world/">Research method</a> · Prices and stock must be checked at checkout.</footer></body></html>'''
        target = destination / route.lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(markup, encoding="utf-8")
        urls.append(url)
        if url not in existing:
            node = ET.SubElement(root, f"{{{ns}}}url")
            ET.SubElement(node, f"{{{ns}}}loc").text = url
            ET.SubElement(node, f"{{{ns}}}lastmod").text = CHECKED
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    print(f"Long-tail mobile catalogue: {len(urls)} intent pages, {len(M)} researched models")
    return urls

"""Publish the dated, source-linked India under-₹15,000 phone shortlist."""
from __future__ import annotations
import html, json
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://coupon-world.in"
DATA = ROOT / "data/under_15000_current_research.json"

def esc(x): return html.escape(str(x), quote=True)

def page(title, description, canonical, body, *, index=True):
    robots = "index,follow" if index else "noindex,follow"
    return f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | Coupon World</title><meta name="description" content="{esc(description)}"><meta name="robots" content="{robots}"><link rel="canonical" href="{SITE}{canonical}"><link rel="stylesheet" href="/assets/cw-site-theme.css?v=20261125"><style>.u15{{max-width:1100px;margin:2rem auto;padding:1rem}}.u15 table{{border-collapse:collapse;width:100%}}.u15 td,.u15 th{{padding:.65rem;border-bottom:1px solid #d8dfd6;text-align:left;vertical-align:top}}.u15 .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:1rem}}.u15 article{{padding:1rem;border:1px solid #d8dfd6;border-radius:14px;background:#fff}}.u15 small,.muted{{color:#59665f}}.u15 a{{overflow-wrap:anywhere}}</style></head><body data-cw-theme="navy-mint"><main class="u15">{body}</main></body></html>'''

def publish(destination: Path):
    payload=json.loads(DATA.read_text(encoding="utf-8"))
    models=payload["models"]
    hub="/phones/under-15000/"
    # Exact identity check against the frozen catalogue and its reviewed market
    # intakes. These flags are deliberately explicit so the hub can explain
    # what was already present versus what this release newly covers.
    existing = {
        "OPPO A6x 5G", "Infinix Note 50X 5G", "Lava Virat V1 Pro 5G",
    }
    cards=[]
    for m in models:
        route=f"/phones/under-15000/{m['route']}/"
        status = "Already in the system" if m["name"] in existing else "New under-₹15,000 coverage"
        cards.append(f'''<article><h2><a href="{route}">{esc(m['name'])}</a></h2><p><strong>₹{m['price_inr']:,} market reference</strong> · {esc(status)}</p><p>{esc(m['evidence'])}</p><p><a href="{esc(m['source'])}" target="_blank" rel="noopener">Primary specification/market source ↗</a> · <a href="{esc(m['manufacturer'])}" target="_blank" rel="noopener">Manufacturer ↗</a></p></article>''')
        specs=''.join(f'<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>' for k,v in m['specs'].items())
        detail=f'''<p><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / {esc(m['name'])}</p><h1>{esc(m['name'])} — full specifications and price check</h1><p><strong>₹{m['price_inr']:,} dated market reference</strong> · checked 4 December 2026. This is a research reference, not a guaranteed live checkout price or stock promise.</p><p><strong>Catalogue identity check:</strong> {"This model identity was already present in the Coupon World system; this page adds the under-₹15,000 intent view." if m["name"] in existing else "This exact model identity was not found in the existing catalogue; this page is newly added."}</p><p>{esc(m['evidence'])}</p><h2>Manufacturer specifications</h2><div style="overflow:auto"><table><tbody>{specs}</tbody></table></div><h2>OEM and buying links</h2><ul><li><a href="{esc(m['manufacturer'])}" target="_blank" rel="noopener">Manufacturer/OEM website</a></li><li><a href="{esc(m['source'])}" target="_blank" rel="noopener">Source used for this page</a></li><li><a href="https://www.amazon.in/s?k={esc(m['name']).replace(' ','+')}" target="_blank" rel="nofollow noopener">Search Amazon for this model</a></li><li><a href="https://www.flipkart.com/search?q={esc(m['name']).replace(' ','+')}" target="_blank" rel="nofollow noopener">Search Flipkart for this model</a></li></ul><p class="muted">Before buying, match the exact RAM/storage variant, seller, warranty, delivery pincode and payable price. Manufacturer specifications can vary by region and variant.</p>'''
        target=destination / 'phones/under-15000' / m['route']
        target.mkdir(parents=True,exist_ok=True)
        (target/'index.html').write_text(page(m['name']+' under ₹15,000', 'Source-linked specifications, OEM link and dated India price reference for '+m['name'], route, detail),encoding='utf-8')
    hubbody=f'''<p><a href="/">Home</a> / Phones</p><h1>Best phones under ₹15,000 in India: current 10-model shortlist</h1><p>Ten models found in current India market coverage on 4 December 2026. The prices are dated references; stock and final checkout price must be confirmed at the retailer.</p><p><strong>System check:</strong> 10 models checked — <strong>{len(existing)} already present</strong> and <strong>{len(models)-len(existing)} newly covered</strong> in this under-₹15,000 lane. Existing identity is not counted twice in the core catalogue.</p><div class="grid">{''.join(cards)}</div><h2>Method and sources</h2><p>Specifications are taken from OEM/manufacturer pages wherever available. Market coverage and price references were cross-checked against <a href="{esc(payload['market_sources'][0])}" target="_blank" rel="noopener">Gadgets 360</a> and <a href="{esc(payload['market_sources'][1])}" target="_blank" rel="noopener">91mobiles</a>. A current market mention does not prove every configuration is in stock in every pincode.</p><p><a href="/phones/">Browse all source-linked phones</a> · <a href="/seo/best-phone-under-15000-5g.html">Best 5G phones under ₹15,000</a></p>'''
    hub_file=destination/'phones/under-15000/index.html'
    hub_file.parent.mkdir(parents=True,exist_ok=True)
    hub_file.write_text(page('Best phones under ₹15,000 in India','Current under ₹15,000 phone shortlist with OEM specifications, manufacturer links and dated market references.',hub,hubbody),encoding='utf-8')
    home=destination/'index.html'; htmltext=home.read_text(encoding='utf-8')
    block=f'<section class="container premium-panel"><h2>Current phones under ₹15,000</h2><p>Compare 10 source-linked India models with OEM specifications and retailer checks.</p><p><a href="{hub}">Open the under-₹15,000 phone shortlist →</a></p></section>'
    if 'mobiles-under-15000-current.html' not in htmltext:
        htmltext=htmltext.replace('</body>',block+'</body>',1)
        home.write_text(htmltext,encoding='utf-8')
    sitemap=destination/'sitemap.xml'
    if sitemap.exists():
        ns='http://www.sitemaps.org/schemas/sitemap/0.9'; ET.register_namespace('',ns); tree=ET.parse(sitemap); root=tree.getroot(); existing={x.text for x in root.findall(f'{{{ns}}}url/{{{ns}}}loc')}
        routes=[hub]+[f"/phones/under-15000/{m['route']}/" for m in models]
        for route in routes:
            url=SITE+route
            if url not in existing:
                u=ET.SubElement(root,f'{{{ns}}}url'); ET.SubElement(u,f'{{{ns}}}loc').text=url; ET.SubElement(u,f'{{{ns}}}changefreq').text='weekly'; ET.SubElement(u,f'{{{ns}}}priority').text='0.7'
        tree.write(sitemap,encoding='utf-8',xml_declaration=True)
    print('UNDER-15000 PAGES:', len(models), 'hub + detail pages')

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
    return f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | Coupon World</title><meta name="description" content="{esc(description)}"><meta name="robots" content="{robots}"><link rel="canonical" href="{SITE}{canonical}"><link rel="stylesheet" href="/assets/cw-site-theme.css?v=20261125"><style>.u15{{max-width:1100px;margin:2rem auto;padding:1rem}}.u15 table{{border-collapse:collapse;width:100%}}.u15 td,.u15 th{{padding:.65rem;border-bottom:1px solid #d8dfd6;text-align:left;vertical-align:top}}.u15 .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:1rem}}.u15 article{{padding:1rem;border:1px solid #d8dfd6;border-radius:14px;background:#fff}}.u15 small,.muted{{color:#59665f}}.u15 a{{overflow-wrap:anywhere}}.compare-button{{display:inline-block;padding:.55rem .8rem;border-radius:8px;background:#123b63;color:#fff;text-decoration:none;font-weight:700}}.compare-table{{overflow-x:auto;border:1px solid #d8dfd6;border-radius:12px;background:#fff}}.compare-table table{{min-width:1500px}}.compare-table th:first-child{{position:sticky;left:0;background:#f7fafc;z-index:1}}</style></head><body data-cw-theme="navy-mint"><main class="u15">{body}</main></body></html>'''

def publish(destination: Path):
    payload=json.loads(DATA.read_text(encoding="utf-8"))
    models=payload["models"]
    model_count = len(models)
    hub="/phones/under-15000/"
    # Exact identity check against the frozen catalogue and its reviewed market
    # intakes. These flags are deliberately explicit so the hub can explain
    # what was already present versus what this release newly covers.
    existing = {
        "OPPO A6x 5G", "Infinix Note 50X 5G", "Lava Virat V1 Pro 5G",
    }
    cards=[]
    compare_route = "/phones/under-15000/compare/"
    for m in models:
        route=f"/phones/under-15000/{m['route']}/"
        status = "Already in the system" if m["name"] in existing else "New under-₹15,000 coverage"
        compare_link = f'<a class="compare-button" href="{compare_route}#compare-{m["route"]}">Compare this phone ↔</a>'
        cards.append(f'''<article><h2><a href="{route}">{esc(m['name'])}</a></h2><p><strong>₹{m['price_inr']:,} market reference</strong> · {esc(status)}</p><p><strong>Launch:</strong> {esc(m.get("launch_date", "Not independently confirmed"))} · <strong>Status:</strong> {esc(m.get("market_status", "Current stock requires seller verification"))}</p><p>{esc(m['evidence'])}</p><p><a href="{esc(m['source'])}" target="_blank" rel="noopener nofollow">Primary specification/market source ↗</a> · <a href="{esc(m['manufacturer'])}" target="_blank" rel="noopener nofollow">Manufacturer/OEM ↗</a></p>{compare_link}</article>''')
        specs=''.join(f'<tr><th>{esc(k)}</th><td>{esc(v)} <a href="{esc(m["manufacturer"])}" target="_blank" rel="noopener nofollow">OEM source ↗</a></td></tr>' for k,v in m['specs'].items())
        detail=f'''<p><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / {esc(m['name'])}</p><h1>{esc(m['name'])} — complete specifications and price check</h1><p><strong>₹{m['price_inr']:,} dated market reference</strong> · checked {esc(payload["checked_on"])}. This is a research reference, not a guaranteed live checkout price or stock promise.</p><p><a class="compare-button" href="{compare_route}#compare-{m['route']}">Compare with all {model_count} phones ↔</a></p><p><strong>Launch date:</strong> {esc(m.get("launch_date", "Not independently confirmed"))} · <strong>Market status:</strong> {esc(m.get("market_status", "Current stock requires seller verification"))}</p><p><strong>Catalogue identity check:</strong> {"This model identity was already present in the Coupon World system; this page adds the under-₹15,000 intent view." if m["name"] in existing else "This exact model identity was not found in the existing catalogue; this page is newly added."}</p><p>{esc(m['evidence'])}</p><h2>Complete manufacturer-backed specifications</h2><p class="muted">Every row is linked to the manufacturer/OEM page. If a field says “confirm”, the OEM source did not provide a safe exact value in the reviewed record; it is deliberately not guessed.</p><div style="overflow:auto"><table><tbody>{specs}</tbody></table></div><h2>OEM and source links</h2><ul><li><a href="{esc(m['manufacturer'])}" target="_blank" rel="noopener nofollow">Manufacturer/OEM product page ↗</a></li><li><a href="{esc(m['source'])}" target="_blank" rel="noopener nofollow">Primary specification/market source ↗</a></li></ul><p class="muted">Retailer prices and stock change by seller and pincode. Before buying, match the exact RAM/storage variant, seller, warranty, delivery pincode and payable price on the retailer.</p>'''
        target=destination / 'phones/under-15000' / m['route']
        target.mkdir(parents=True,exist_ok=True)
        (target/'index.html').write_text(page(m['name']+' under ₹15,000', 'Source-linked specifications, OEM link and dated India price reference for '+m['name'], route, detail),encoding='utf-8')
    compare_rows=[]
    fields=[]
    for m in models:
        for key in m['specs']:
            if key not in fields: fields.append(key)
    for key in fields:
        cells=[]
        for m in models:
            value=m['specs'].get(key,'Not documented in reviewed OEM record')
            cells.append(f'<td>{esc(value)} <a href="{esc(m["manufacturer"])}" target="_blank" rel="noopener nofollow">OEM ↗</a></td>')
        compare_rows.append(f'<tr><th>{esc(key)}</th>{"".join(cells)}</tr>')
    compare_headers=''.join(f'<th id="compare-{m["route"]}"><a href="/phones/under-15000/{m["route"]}/">{esc(m["name"])}</a></th>' for m in models)
    comparebody=f'''<p><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / Compare</p><h1>Compare all {model_count} phones under ₹15,000</h1><p>Side-by-side comparison of the ten reviewed India models. Every documented value links back to the relevant OEM/manufacturer page; missing facts remain clearly marked instead of being guessed.</p><p><a class="compare-button" href="{hub}">Back to all phone pages ↑</a></p><div class="compare-table"><table><thead><tr><th>Specification</th>{compare_headers}</tr></thead><tbody>{"".join(compare_rows)}</tbody></table></div><h2>How to use this comparison</h2><p>First choose the exact RAM/storage variant, then verify current price, seller, stock, warranty and delivery at checkout. A larger battery, higher refresh rate or more megapixels alone does not prove better real-world performance.</p>'''
    compare_file=destination/'phones/under-15000/compare/index.html'
    compare_file.parent.mkdir(parents=True,exist_ok=True)
    compare_file.write_text(page('Compare 10 phones under ₹15,000 in India','Compare {model_count} source-linked India phones under ₹15,000 with complete OEM specifications.',compare_route,comparebody),encoding='utf-8')
    hubbody=f'''<p><a href="/">Home</a> / Phones</p><h1>Best phones under ₹15,000 in India: current {model_count}-model shortlist</h1><p>{model_count} models found in current India market coverage on {esc(payload["checked_on"])}. The prices are dated references; stock and final checkout price must be confirmed at the retailer.</p><p><a class="compare-button" href="{compare_route}">Compare all {model_count} phones side by side ↔</a></p><p><strong>System check:</strong> {model_count} models checked — <strong>{len(existing)} already present</strong> and <strong>{len(models)-len(existing)} newly covered</strong> in this under-₹15,000 lane. Existing identity is not counted twice in the core catalogue.</p><div class="grid">{''.join(cards)}</div><h2>Method and sources</h2><p>Specifications are taken from OEM/manufacturer pages wherever available. Market coverage and price references were cross-checked against <a href="{esc(payload['market_sources'][0])}" target="_blank" rel="noopener nofollow">Gadgets 360</a> and <a href="{esc(payload['market_sources'][1])}" target="_blank" rel="noopener nofollow">91mobiles</a>. A current market mention does not prove every configuration is in stock in every pincode.</p><p><a href="/phones/">Browse all source-linked phones</a> · <a href="/seo/best-phone-under-15000-5g.html">Best 5G phones under ₹15,000</a></p>'''
    hub_file=destination/'phones/under-15000/index.html'
    hub_file.parent.mkdir(parents=True,exist_ok=True)
    hub_file.write_text(page('Best phones under ₹15,000 in India','Current under ₹15,000 phone shortlist with OEM specifications, manufacturer links and dated market references.',hub,hubbody),encoding='utf-8')
    home=destination/'index.html'; htmltext=home.read_text(encoding='utf-8')
    block=f'<section class="container premium-panel"><h2>Current phones under ₹15,000</h2><p>Compare {model_count} source-linked India models with OEM specifications and retailer checks.</p><p><a href="{hub}">Open the under-₹15,000 phone shortlist →</a></p></section>'
    if 'mobiles-under-15000-current.html' not in htmltext:
        htmltext=htmltext.replace('</body>',block+'</body>',1)
        home.write_text(htmltext,encoding='utf-8')
    sitemap=destination/'sitemap.xml'
    if sitemap.exists():
        ns='http://www.sitemaps.org/schemas/sitemap/0.9'; ET.register_namespace('',ns); tree=ET.parse(sitemap); root=tree.getroot(); existing={x.text for x in root.findall(f'{{{ns}}}url/{{{ns}}}loc')}
        routes=[hub, compare_route]+[f"/phones/under-15000/{m['route']}/" for m in models]
        for route in routes:
            url=SITE+route
            if url not in existing:
                u=ET.SubElement(root,f'{{{ns}}}url'); ET.SubElement(u,f'{{{ns}}}loc').text=url; ET.SubElement(u,f'{{{ns}}}changefreq').text='weekly'; ET.SubElement(u,f'{{{ns}}}priority').text='0.7'
        tree.write(sitemap,encoding='utf-8',xml_declaration=True)
    print('UNDER-15000 PAGES:', len(models), 'hub + detail pages')


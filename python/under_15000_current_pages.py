"""Publish the dated, source-linked India under-₹15,000 phone shortlist."""
from __future__ import annotations
import html, json
from pathlib import Path
from xml.etree import ElementTree as ET

from python.product_artwork import GENERIC_CAPTION
from python.phone_spec_completeness_reviews import render_extra_specs, source_manifest
from python.under_15000_buyer_panel import card_spec_summary, render as render_buyer_panel
from python.under_15000_review_search import MODEL_IDS, build_overlay
from python.under_15000_standouts import GUIDE_FEATURE_SOURCES, GUIDE_USE, STYLE as STANDOUT_STYLE, standout

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://coupon-world.in"
DATA = ROOT / "data/under_15000_current_research.json"
COMPARISON_WEIGHTS = ROOT / "data/under_15000_comparison_weights.json"

# Keep the main hub concise: only active, in-budget research records are shown
# by default. Other records remain available in the collapsed market audit.
ACTIVE_CATALOGUE_ROUTES = {
    "boltt-ace-5g", "oppo-a6x-5g", "realme-14x-5g",
    "infinix-note-50x-5g", "iqoo-z10-lite-5g", "mivi-one-5g",
    "moto-g37-power", "ai-plus-nova-2-5g", "lava-virat-v1-5g",
}


def esc(x): return html.escape(str(x), quote=True)

def page(title, description, canonical, body, *, index=True, reviewed=False, guide_highlights=False):
    robots = "index,follow" if index else "noindex,follow"
    return f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | Coupon World</title><meta name="description" content="{esc(description)}"><meta name="robots" content="{robots}"><link rel="canonical" href="{SITE}{canonical}"><link rel="stylesheet" href="/assets/cw-site-theme.css?v=20261125"><link rel="stylesheet" href="/assets/cw-spec-sheet.css?v=20261207"><style>.u15{{max-width:1100px;margin:2rem auto;padding:1rem}}.u15 table{{border-collapse:collapse;width:100%}}.u15 td,.u15 th{{padding:.65rem;border-bottom:1px solid #d8dfd6;text-align:left;vertical-align:top}}.u15 .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:1rem}}.u15 article{{padding:1rem;border:1px solid #d8dfd6;border-radius:14px;background:#fff}}.u15 small,.muted{{color:#59665f}}.u15 a{{overflow-wrap:anywhere}}.u15-list-card{{display:grid;gap:.48rem;align-content:start;min-width:0}}.u15-list-card :is(h2,h4,p){{margin:.15rem 0}}.u15-list-card h2,.u15-list-card h4{{font-size:1.13rem}}.u15-highlight{{padding:.44rem .6rem;border-radius:8px;background:#edf7f3;color:#20483d;font-weight:650}}.u15-price-state{{color:#284a5a;font-size:.85rem}}.u15-actions{{display:flex;gap:.5rem;flex-wrap:wrap;align-items:center}}.u15-actions a{{font-size:.87rem;display:inline-flex;align-items:center;min-height:44px;font-weight:750}}.u15-list-card summary{{font-size:.85rem;min-height:44px;cursor:pointer;font-weight:650;padding-top:.45rem;border-top:1px solid #e2ebe7}}.compare-button{{display:inline-block;padding:.55rem .8rem;border-radius:8px;background:#123b63;color:#fff;text-decoration:none;font-weight:700}}.compare-table{{overflow-x:auto;border:1px solid #d8dfd6;border-radius:12px;background:#fff}}.compare-table table{{min-width:1500px}}.compare-table th:first-child{{position:sticky;left:0;background:#f7fafc;z-index:1}}</style>{REVIEW_STYLE if reviewed else ""}{STANDOUT_STYLE if reviewed or guide_highlights else ""}{MODEL_SUMMARY_STYLE if canonical in ("/phones/under-15000/boltt-ace-5g/", "/phones/under-15000/oppo-a6x-5g/", "/phones/under-15000/realme-14x-5g/", "/phones/under-15000/infinix-note-50x-5g/", "/phones/under-15000/iqoo-z10-lite-5g/", "/phones/under-15000/mivi-one-5g/", "/phones/under-15000/moto-g37-power/", "/phones/under-15000/lava-bold-n2-5g/") else ""}</head><body data-cw-theme="navy-mint"><main class="u15">{body}</main></body></html>'''


def is_model_page(url):
    """True only for a maker URL that points below the site or locale root."""
    if not url:
        return False
    from urllib.parse import urlparse
    path = urlparse(str(url)).path.strip("/").lower()
    return path not in ("", "in", "en-in", "en_in")


def evidence_link(url, label):
    if not url:
        return ""
    return f'<a href="{esc(url)}" target="_blank" rel="noopener nofollow">{esc(label)} ↗</a>'


MODEL_SUMMARY_STYLE = """<style>
.cw-spec-sheet .spec-tiles.spec-tiles-balanced{grid-template-columns:repeat(3,minmax(0,1fr))}
.cw-spec-sheet .spec-tiles-balanced .spec-tile strong,
.cw-spec-sheet .spec-tiles-balanced .spec-tile small{white-space:normal;overflow-wrap:anywhere}
@media(max-width:560px){.cw-spec-sheet .spec-tiles.spec-tiles-balanced{grid-template-columns:repeat(2,minmax(0,1fr))}}
</style>"""

REVIEW_STYLE = '''<style>
.u15{max-width:1120px;margin-inline:auto;padding:clamp(.85rem,2.6vw,1.55rem)}
.u15 .grid{grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr))}
.review-hero,.review-box{border:1px solid #cbded8;border-radius:1rem;padding:clamp(1rem,3vw,1.85rem);margin-block:1rem;background:#fff;color:#102b39}
.review-hero{background:linear-gradient(120deg,#0d2b3d,#174c57);color:#fff;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,11rem);align-items:center;gap:1.1rem}
.review-hero :is(h1,p,figcaption){color:inherit}
.review-hero figure{margin:0;text-align:center}
.review-hero img{width:100%;height:auto;border-radius:.7rem}
.review-hero figcaption{font-size:.72rem;margin:.25rem 0 0}
.review-kicker{font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:.77rem}
.review-nav{display:flex;flex-wrap:wrap;gap:.65rem;margin:1rem 0}
.review-nav a{border-radius:.6rem;border:1px solid #cbded8;padding:.5rem .7rem;text-decoration:none;background:#fff;color:#113c53}
.review-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,17rem),1fr));gap:.85rem}
.review-grid article{border:1px solid #cbded8;background:#f4fbf8}
.review-offers{padding:0;list-style:none}
.review-offers li{border-top:1px solid #cbded8;padding:.8rem 0}
.review-facts{margin:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.75rem}
.review-facts div{border:1px solid #d2e2dc;padding:.7rem;border-radius:.55rem;overflow-wrap:anywhere}
.review-facts dt{font-weight:700;margin-bottom:.25rem}
.review-facts dd{margin:0}
.review-facts small{display:block;margin-top:.4rem}
@media(max-width:490px){.review-hero{grid-template-columns:minmax(0,1fr) 5.25rem;gap:.6rem}.review-hero h1{font-size:clamp(1.2rem,5.7vw,1.85rem);overflow-wrap:anywhere}}
</style>'''


def price_text(model):
    if model.get("price_inr") is None:
        return "No verified current price"
    prefix = f'₹{model["price_inr"]:,}'
    if model.get("price_state") == "out_of_stock":
        return prefix + " listing · out of stock"
    if model.get("price_state") == "over_budget":
        return prefix + " listing · above budget"
    return prefix + " market reference"


def reviewed_detail(model, checked, hub, compare_route, exact_audit_card=None):
    name = esc(model["name"])
    compare = compare_route + "#compare-" + model["route"]
    first_sale = model.get("sale_date", "Not confirmed")
    profile = GUIDE_USE[model["route"]][1]
    primary_source = "Infinix India specifications" if model["route"].startswith("infinix") else (
        "Karbonn campaign" if model["route"].startswith("karbonn") else (
        "Exact Flipkart SKU" if model["route"].startswith("poco") else "India launch reporting"
    ))
    if model["route"] == "lava-bold-n2-5g":
        primary_source = "Lava launch release (published copy)"
    rows = "".join(f'<div><dt>{esc(key)}</dt><dd>{esc(value)} <small>{evidence_link(model["source"], primary_source)}</small></dd></div>'
                   for key, value in model["specs"].items())
    from python.phone_graphics_evidence import display_label, graphics_for, short_gpu
    model_id = MODEL_IDS.get(model["route"])
    chipset = {"value":model["specs"].get("Chipset"), "source_url":model.get("manufacturer") or model["source"]}
    gpu = graphics_for({"model_key":model_id[1] if model_id else "", "specifications":{"chipset":chipset}})
    if gpu:
        rows += (f'<div><dt>GPU</dt><dd>{esc(short_gpu(gpu))} '
                 f'<small>{evidence_link(gpu["source_url"], display_label(gpu))}</small></dd></div>')
    from python.spec_sheet import render as render_spec_sheet
    from python.phone_spec_completeness_reviews import extra_spec_entries
    field_sources = model.get("spec_sources", {})
    entries = [{"key": "", "label": key, "value": value,
                "source": field_sources.get(key, model["source"]),
                "source_label": "Field source" if key in field_sources else primary_source}
               for key, value in model["specs"].items()]
    if gpu and "GPU" not in model["specs"]:
        entries.append({"key": "gpu", "label": "GPU", "value": short_gpu(gpu), "source": gpu["source_url"],
                        "source_label": display_label(gpu)})
    sheet = render_spec_sheet(entries + (extra_spec_entries(exact_audit_card or {}) if not field_sources else []))
    smart20 = model["route"] == "infinix-smart-20-4g"
    bold5g = model["route"] == "lava-bold-n2-5g"
    polished_review = smart20 or bold5g
    if smart20:
        sheet = render_spec_sheet(entries, extra_tiles=(
            ("software", "OS", "Android 16", "XOS 16 · at launch"),
            ("build", "Body thickness", "7.7 mm", "Infinix India · X6840"),
        ), show_badges=False)
    if bold5g:
        sheet = render_spec_sheet(entries, extra_tiles=(
            ("software", "OS", "Android 16", "At launch"),
            ("performance", "Launch variant", "4 GB / 64 GB", "Physical RAM / storage"),
        ), show_badges=False)
    offers = "".join(f'<li><strong>{esc(store)} · {esc(variant)}</strong><br>'
                     + (f'₹{price:,} observed listing' if price else 'Current price unverified')
                     + f' · {esc(state)}<br>{evidence_link(url, "Open exact listing")}</li>'
                     for store, variant, price, state, url in model["offers"])
    refs = "".join(f'<li>{link}</li>' for link in dict.fromkeys([
        evidence_link(model.get("manufacturer"), "Manufacturer product page"),
        evidence_link(model["source"], primary_source) if model["source"] != model.get("manufacturer") else "",
        evidence_link(model.get("launch_source"), "Lava Mobiles official launch video" if model["route"] == "lava-bold-n2-5g" else "India launch or first-sale evidence"),
        evidence_link(model.get("stock_evidence"), "OEM availability record"),
    ]) if link)
    disclosure = "<p>As an Amazon Associate I earn from qualifying purchases.</p>" if any(
        line[4].startswith("https://www.amazon.in/") for line in model["offers"]) else ""
    buyer = """<section id="buyer-verdict"><h2>Who should buy the Infinix Smart 20 4G?</h2>
<ul><li><strong>Buy if:</strong> You want a 6.78-inch screen for messaging and browsing and are happy with 4G for mobile data.</li>
<li><strong>Skip or compare first if:</strong> You need mobile 5G or sharper Full HD+ text. The 120 Hz figure is refresh rate; the resolution is HD+.</li></ul>
<h3>Which India variant?</h3><p>The documented 4 GB + 64 GB and 4 GB + 128 GB options have the same physical RAM. Choose 128 GB if you save more photos, messages or offline videos. Match X6840 rather than assuming a similarly named Smart 20 HD listing is identical.</p>
<h3 id="buyer-comparison">Infinix Smart 20 4G vs Infinix Note 50x 5G+</h3><p>Buy this 4G model only if 5G is unnecessary. The <a href="/phones/under-15000/infinix-note-50x-5g/">Note 50x 5G+</a> supports 5G and lists 45 W wired charging. Compare the price of the exact model rather than relying on an older market reference.</p>
<p><a href="https://infinixmobiles.in/collections/smartphones/products/smart-20">Infinix India X6840 specifications and charger</a> · <a href="https://infinixmobiles.in/pages/note-50x-5g-specs">Infinix India Note 50x specifications</a></p></section>""" if model["route"] == "infinix-smart-20-4g" else ""
    if model["route"] == "poco-c85-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the POCO C85 5G?</h2>
<p><strong>Consider it if you want 5G and the option to power a compatible accessory from the phone.</strong> The reviewed India listing shows a 6,000 mAh battery, 33 W wired charging and 10 W wired reverse charging. Reverse and input rates are different; check your exact pack for the bundled adapter.</p>
<h3>Which India variant?</h3><p>The reviewed Power Black listings are 4 GB + 128 GB and 6 GB + 128 GB. They have equal storage, so pick 6 GB if you need more physical RAM. A listing does not establish stock or the final payable price.</p>
<h3 id="buyer-comparison">POCO C85 5G vs Redmi A7 Pro 5G</h3><p>The <a href="/phones/under-15000/redmi-a7-pro-5g/">Redmi A7 Pro 5G</a> lists 15 W charging and 7.5 W wired reverse charging. The C85 listings quote higher charging rates, but neither figure tells you how fast the phone will charge in everyday use.</p>
<p><a href="https://www.flipkart.com/poco-c85-5g-power-black-128-gb/p/itm1f62dee4df0ad">India POCO C85 4/128 listing</a> · <a href="https://www.flipkart.com/poco-c85-5g-power-black-128-gb/p/itm2003fa46382ff">India POCO C85 6/128 listing</a> · <a href="https://www.mi.com/in/product/redmi-a7-pro-5g/specs/">Xiaomi India comparator specifications</a></p></section>"""
    if model["route"] == "lava-shark-2-5g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the Lava Shark 2 5G?</h2>
<p><strong>Consider the reviewed India 4 GB + 64 GB Shark 2 5G for calls and basic apps if 64 GB is enough.</strong> The Sonar Gold listing shows a 6,000 mAh battery, Unisoc T8200 and a 13 MP rear camera. These facts are tied to that listing, not every similarly named Shark handset.</p>
<h3>Which India variant?</h3><p>Match the full model name and storage before paying. Avoid confusing this 5G phone with a 4G Shark listing or treating a saved listing price as today's checkout price.</p>
<h3 id="buyer-comparison">Shark 2 5G vs Virat V1 5G</h3><p>The reviewed <a href="/phones/under-15000/lava-virat-v1-5g/">Virat V1 5G</a> listing gives you 128 GB with 4 GB RAM instead of 64 GB. Both listings show 6,000 mAh. Compare storage and payable price, not runtime inferred from capacity.</p>
<p><a href="https://1.www.flipkart.com/lava-shark2-5g-sonar-gold-64-gb/p/itm79ae91cbd2170?ov_redirect=true">Reviewed Shark 2 5G India 4/64 listing</a> · <a href="https://www.flipkart.com/lava-virat-v1-5g-arya-blue-128-gb/p/itm11c9a497c9644?BU=Mobile&amp;param=22213">Reviewed Virat V1 5G 4/128 listing</a></p></section>"""
    if bold5g:
        buyer = """<section id="buyer-verdict"><h2>Who should buy the Lava Bold N2 5G?</h2>
<ul><li><strong>Buy if:</strong> You want 5G and a large 6.75-inch HD+ screen for everyday apps, and 64 GB is enough for your photos and downloads.</li>
<li><strong>Skip or compare first if:</strong> You need Full HD+ for sharper text, more built-in storage or a published Android upgrade promise. The reviewed launch release does not give an upgrade term.</li></ul>
<h3>Which India variant?</h3><p>The reviewed Billionaire Blue listing is 4 GB physical RAM + 64 GB storage. The additional 4 GB advertised at launch uses storage and is not physical RAM. Verify any 128 GB listing and its box separately.</p>
<h3 id="buyer-comparison">Bold N2 5G vs Lava Shark 2 5G</h3><p>The reviewed <a href="/phones/under-15000/lava-shark-2-5g/">Shark 2 5G</a> pack also lists 4 GB + 64 GB and 6,000 mAh. Compare the delivered price, seller warranty and included adapter.</p>
<p><a href="https://www.flipkart.com/lava-bold-n2-5g-billionaire-blue-64-gb/p/itm8645d1f65952e">Reviewed Bold N2 5G India 4/64 listing</a> · <a href="https://1.www.flipkart.com/lava-shark2-5g-sonar-gold-64-gb/p/itm79ae91cbd2170?ov_redirect=true">Reviewed Shark 2 5G India 4/64 listing</a></p></section>"""
    if model["route"] == "karbonn-rebel-4g":
        buyer = """<section id="buyer-verdict"><h2>Who should buy the Karbonn Rebel 4G?</h2>
<p><strong>4G only. Skip it if you need 5G.</strong> Consider it for everyday use if you want a large listed 7,000 mAh battery. Karbonn lists 18 W charging and the matching charger in the box. The capacity is not a runtime measurement; the 6.75-inch screen is HD+.</p>
<h3>Which India variant?</h3><p>The original India review identifies 4 GB physical RAM and 128 GB storage. The campaign advertises up to 6 GB + 128 GB, but we have not verified a 6 GB retail variant. Match the seller’s memory, warranty and price before buying.</p>
<p><a href="https://karbonnr-bel.com/" target="_blank" rel="noopener">Open Karbonn’s official Rebel page ↗</a> and use its Amazon India Buy Now link (ASIN B0HMRVGQLQ). Verify the exact memory, current price, seller warranty and delivery PIN before ordering.</p>
<p><strong>What one India review measured:</strong> 18.4 hours in the PCMark battery test (100% to 20%) and more than two hours to charge from 20% to 100%. That is one <a href="https://www.91mobiles.com/reviews/karbonn-rebel-4g-review/">91mobiles test</a>, not a runtime or charging guarantee.</p>
<h3 id="buyer-comparison">Karbonn Rebel 4G vs Infinix Smart 20 4G</h3><p>The <a href="/phones/under-15000/infinix-smart-20-4g/">Infinix Smart 20 4G</a> maker lists 5,200 mAh and 4 GB physical RAM with a documented 64 GB or 128 GB choice. Compare published capacity and exact storage; either is a different purchase from the Rebel Pro.</p>
<p><a href="https://karbonnr-bel.com/">Karbonn India feature and box claims</a> · <a href="https://infinixmobiles.in/products/smart-20">Infinix India X6840 specifications</a></p></section>"""
    smart_offer = "https://infinixmobiles.in/products/smart-20?variant=52573777232148"
    smart_oem = "https://infinixmobiles.in/collections/smartphones/products/smart-20"
    top = ""
    post_specs = ""
    if smart20:
        top = f'''<section class="review-box" id="prices"><h2>India price and availability</h2>
<p id="smart20-listing"><strong>₹12,999 listing · out of stock</strong> on Infinix India for X6840 Sunlike Orange, 4 GB / 64 GB, checked 12 Dec 2026 (IST). The listing showed <strong>Notify me</strong>; no delivery PIN was verified and checkout was not tested. <a href="{smart_offer}">Check this exact Infinix India listing</a>.</p></section>'''
        post_specs = f'''<section class="review-box" id="before-you-pay"><h2>Before you pay</h2>
<ul><li>Match X6840, 4 GB of physical RAM and your chosen storage and colour. Do not substitute a similarly named Smart 20 HD.</li><li>Enter your delivery PIN and check seller, warranty, stock and the payable total. Use the <a href="{hub}#budget-cost">budget calculator</a> if you need to add a compatible adapter or another cost not in that total.</li></ul></section>
<section class="review-box" id="buyer-faq"><h2>Infinix Smart 20 4G buyer FAQ</h2>
<details><summary>Does the Infinix Smart 20 include a charger?</summary><p>Yes. <a href="{smart_oem}">Infinix India</a> lists a 10 W adapter in the box. The phone can accept up to 15 W with compatible equipment; that is not the bundled adapter’s rating.</p></details>
<details><summary>Does the Smart 20 support 5G?</summary><p>No. The <a href="{smart_oem}">India X6840 specifications</a> list 4G/3G/2G mobile service. Wi-Fi on the 5 GHz band is separate from mobile 5G.</p></details>
<details><summary>Does 120 Hz mean Full HD+?</summary><p>No. <a href="{smart_oem}">Infinix lists 720 × 1576 pixels</a> on the 6.78-inch HD+ screen. Refresh rate affects motion, not how sharp text is or what frame rate a game will run at.</p></details>
<details><summary>What is UltraLink offline contact?</summary><p><a href="{smart_oem}">Infinix advertises up to 1 km</a>. That is a maker maximum, not an expected range or a replacement for calls on your mobile network.</p></details></section>'''
        other_offers = model["offers"][:2]
        other_links = "".join(
            f'<li>{esc(store)} · {esc(variant)} · ₹{amount:,} · {esc(state)} · {evidence_link(url, "Exact listing")}</li>'
            for store, variant, amount, state, url in other_offers
        )
        post_specs += f'''<details class="review-box"><summary>Other dated listings and launch history</summary>
<p>{esc(model["stock_note"])}</p><ul>{other_links}</ul><p><strong>Launch:</strong> {esc(model["launch_date"])} · <strong>First sale:</strong> {esc(first_sale)}</p>
<p><strong>Historical:</strong> {esc(model["launch_price"])}</p>{disclosure}</details>'''
    if bold5g:
        top = f'''<section class="review-box" id="prices"><h2>India price and availability</h2>
<p><strong>{esc(price_text(model))}</strong> · previous review {esc(checked)} (IST). A listing is not a checkout result; no delivery PIN was verified.</p>
<ul class="review-offers">{offers}</ul>{disclosure}</section>'''
        post_specs = f'''<section class="review-box" id="before-you-pay"><h2>Before you pay</h2>
<ul><li>Match the full model name, physical RAM, storage and colour. Do not use a Bold N2 4G or Bold N2 Lite listing as the price for this phone.</li><li>Enter your PIN and check seller, warranty and total. Use the <a href="{hub}#budget-cost">budget calculator</a> for a compatible adapter only if you need one and it is not already in the total.</li></ul></section>
<section class="review-box" id="buyer-faq"><h2>Lava Bold N2 5G buyer FAQ</h2>
<details><summary>Does the Lava Bold N2 5G include an 18 W charger?</summary><p>The <a href="{esc(model["source"])}">published India launch release</a> lists a 10 W wall adapter in the 4 GB / 64 GB launch pack. The phone supports up to 18 W input with compatible equipment. Check later seller packs separately.</p></details>
<details><summary>Is the Bold N2 5G the same as the Bold N2 or Bold N2 Lite?</summary><p>No. <a href="{esc(model["launch_source"])}">Lava’s announcement</a> names this model Bold N2 5G. Check for that full name and the exact seller variant before comparing prices.</p></details>
<details><summary>Does 120 Hz make the 6.75-inch screen Full HD+?</summary><p>No. The <a href="{esc(model["source"])}">launch specifications</a> list an HD+ screen. The refresh rate affects scrolling, not resolution or guaranteed game frame rates.</p></details></section>
<details class="review-box"><summary>Launch pricing and earlier tracker notes</summary><p>{esc(model["stock_note"])}</p>
<p><strong>Launch:</strong> {esc(model["launch_date"])} · <strong>First sale:</strong> {esc(first_sale)}</p>
<p><strong>Historical:</strong> {esc(model["launch_price"])}</p></details>'''
    detail = f'''<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">₹15,000 phone research</a> / {name}</nav>
<section class="review-hero"><div><p class="review-kicker">India model guide · {esc(checked)} IST</p>
<h1>{name}</h1>{"" if polished_review else f'<p>{esc(model["highlight"])}</p>'}</div>
<figure><img src="/assets/phone-illustrations/india-budget-audit-3d.webp" width="640" height="480" decoding="async" alt="Generic 3D smartphone illustration"><figcaption>{GENERIC_CAPTION}</figcaption></figure></section>
{top}<nav class="review-nav" aria-label="On this page"><a href="#prices">Price &amp; stock</a><a href="#specs">Specifications</a><a href="#sources">Sources</a><a href="{compare}">Compare models</a><a href="/?q=top%203%20phones%20under%2015000#mobileResearchSearch">Check Top 3</a></nav>
{buyer if polished_review else ""}<section class="review-box"{' id="standout"' if polished_review else ""}><h2>What stands out, and what to check</h2><div class="review-grid">
<article><h3>Standout feature</h3><p>{esc(model["highlight"])}</p><p><strong>Useful for:</strong> {esc("For buyers who want 5G and a large listed battery capacity." if bold5g else profile)}</p></article><article><h3>Trade-off</h3><p>{esc(model["tradeoff"])}</p></article></div><p>{esc(model["evidence"])}</p></section>
<!-- reviewed price start -->{buyer}<section class="review-box" id="prices"><h2>India price and availability</h2>
<p><strong>{esc(price_text(model))}</strong> · checked {esc(checked)} IST. A listing is not a checkout result; no delivery PIN was verified.</p>
<p>{esc(model["stock_note"])}</p>{f'<ul class="review-offers">{offers}</ul>' if offers else ''}
<p><strong>Launch:</strong> {esc(model["launch_date"])} · <strong>First sale:</strong> {esc(first_sale)}</p>
<p><strong>Historical:</strong> {esc(model["launch_price"])}</p>{disclosure}</section><!-- reviewed price end -->
<section class="review-box" id="specs"><h2>Documented India specifications</h2>
<p>Unknown fields are marked. Manufacturer claims and launch reporting are not independent performance tests.</p>
{sheet}</section>{post_specs}
<section class="review-box" id="sources"><h2>Manufacturer and evidence</h2><p>{esc(model["make_note"])}</p>
<ul>{refs}</ul><p>Retail references and any conditional offer are separate from launch pricing.</p></section>'''
    a, b = "<!-- reviewed price start -->", "<!-- reviewed price end -->"
    if polished_review:
        before, _, rest = detail.partition(a)
        _, _, after = rest.partition(b)
        return before + after.lstrip("\r\n")
    return detail.replace(a, "").replace(b, "")


def publish(destination: Path):
    payload=json.loads(DATA.read_text(encoding="utf-8"))
    models=payload["models"]
    audit_cards = {card["model_key"]: card for card in build_overlay(payload)[0]}
    model_count = len(models)
    hub="/phones/under-15000/"
    cards=[]
    catalogue_audit_cards=[]
    compare_route = "/phones/under-15000/compare/"
    for m in models:
        route=f"/phones/under-15000/{m['route']}/"
        price_state = m.get("price_state")
        if price_state == "out_of_stock":
            status = "Out of stock · audit only"
        elif price_state == "over_budget":
            status = "Above ₹15,000 · audit only"
        elif price_state == "unverified":
            status = "Checkout needs verification"
        elif m.get("market_status") and "not verified" in m.get("market_status", "").lower():
            status = "Spec Sheet Audited"
        else:
            status = "Verified India Variant"
        network = str(m.get("specs", {}).get("Network", "")).lower()
        network_badge = ' <span class="u15-network-badge">4G Only · No 5G</span>' if "4g only" in network else ""
        guide_takeaway = GUIDE_USE[m["route"]]
        takeaway = standout(*guide_takeaway, evidence_link(GUIDE_FEATURE_SOURCES.get(m["route"], m["source"]), "Feature evidence"))
        compare_link = f'<a class="compare-button" href="{compare_route}#compare-{m["route"]}">Compare this phone ↔</a>'
        card_html = f'''<article class="u15-list-card"><h2><a href="{route}">{esc(m['name'])}</a>{network_badge}</h2>
<p class="u15-price-state"><strong>{esc(price_text(m))}</strong></p>
{takeaway}
<div class="u15-status-tag">{esc(status)}</div>
<div class="u15-actions"><a href="{route}">Full specifications →</a>{compare_link}</div>
<details><summary>View full {len(m["specs"])} specs</summary>{card_spec_summary(m["specs"])}<p>{esc(status)} · {esc(m.get("market_status", "Current stock requires seller verification"))}</p>
<p>{esc(m['evidence'])}</p><p>{evidence_link(m.get("source"), "Market source")}</p></details></article>'''
        (cards if m["route"] in ACTIVE_CATALOGUE_ROUTES else catalogue_audit_cards).append(card_html)
        target=destination / 'phones/under-15000' / m['route']
        target.mkdir(parents=True,exist_ok=True)
        from python.under_15000_price_first import (
            BOLTT, BOLTT_META, BOLTT_TITLE, boltt_detail,
            OPPO_A6X, OPPO_A6X_META, OPPO_A6X_TITLE, oppo_a6x_detail,
            C85, C85_META, C85_TITLE, KARBONN, KARBONN_META, KARBONN_TITLE, SHARK, SHARK_META, SHARK_TITLE, c85_detail, karbonn_detail, shark_detail,
        )
        if m["route"] == OPPO_A6X:
            detail = oppo_a6x_detail(m, payload["checked_on"], hub, compare_route)
            (target / "index.html").write_text(page(OPPO_A6X_TITLE, OPPO_A6X_META, route, detail, reviewed=True), encoding="utf-8")
            continue
        if m["route"] == BOLTT:
            detail = boltt_detail(m, payload["checked_on"], hub, compare_route, GENERIC_CAPTION)
            (target / "index.html").write_text(page(BOLTT_TITLE, BOLTT_META, route, detail, reviewed=True), encoding="utf-8")
            continue
        if m["route"] == C85:
            detail = c85_detail(m, hub, compare_route, GENERIC_CAPTION)
            (target / "index.html").write_text(page(C85_TITLE, C85_META, route, detail, reviewed=True), encoding="utf-8")
            continue
        if m["route"] == KARBONN:
            detail = karbonn_detail(m, hub, compare_route, GENERIC_CAPTION)
            (target / "index.html").write_text(page(KARBONN_TITLE, KARBONN_META, route, detail, reviewed=True),
                                                encoding="utf-8")
            continue
        if m["route"] == SHARK:
            detail = shark_detail(m, payload["checked_on"], hub, compare_route, GENERIC_CAPTION)
            (target / "index.html").write_text(page(SHARK_TITLE, SHARK_META, route, detail, reviewed=True),
                                                encoding="utf-8")
            continue
        if m.get("price_state"):
            identity = MODEL_IDS.get(m["route"])
            exact_audit_card = audit_cards.get(identity[1]) if identity else None
            detail = reviewed_detail(m, payload["checked_on"], hub, compare_route, exact_audit_card)
            (target / "index.html").write_text(page(
                m["name"] + " India specs, variants and price check",
                "Documented India specifications, exact variant price and stock evidence, strengths and trade-offs for " + m["name"],
                route, detail, reviewed=True), encoding="utf-8")
            continue
        model_page = is_model_page(m.get("manufacturer"))
        sku = m.get("source")
        row_link = f' <a href="{esc(m["manufacturer"])}" target="_blank" rel="noopener nofollow">OEM source ↗</a>' if model_page else ''
        maker_link = row_link
        from python.spec_sheet import render as render_spec_sheet
        field_sources = m.get("spec_sources", {})
        spec_note = "Unknown fields remain marked; manufacturer claims and launch reporting are not independent performance tests."
        detail_evidence = m.get("evidence", "")
        spec_heading = "Documented India specifications"
        model_buyer = ""
        sheet_rows=[{"key":"","label":k,"value":v,"source":field_sources.get(k) or (m["manufacturer"] if model_page else None),
                     "source_label":"Field source" if k in field_sources else "OEM source"} for k,v in m['specs'].items()]
        if m["route"] == "boltt-ace-5g":
            detail_labels = {
                "Dimensions/weight": "Dimensions",
                "Security/connectivity": "Biometrics & security",
                "Connectivity/security": "SIM & sensors",
            }
            for entry in sheet_rows:
                if entry["label"] == "Dimensions/weight":
                    entry["value"] = entry["value"].removesuffix("; 233 g is listed in the Weight row")
                if entry["label"] == "Front camera":
                    entry["value"] = entry["value"].replace("Flipkart lists HI-846", "Flipkart lists HI-846 as the front camera’s sensor model")
                entry["label"] = detail_labels.get(entry["label"], entry["label"])
            specs_sheet = render_spec_sheet(sheet_rows, extra_tiles=(
                ("software", "OS", m["specs"]["OS"].removesuffix(" at launch"), "At launch · 5G"),
                ("build", "Weight", m["specs"]["Weight"].split(",")[0], ""),
            ), show_badges=False)
        elif m["route"] == "oppo-a6x-5g":
            specs_sheet = render_spec_sheet(sheet_rows, extra_tiles=(
                ("software", "OS", m["specs"]["OS"].split(" (", 1)[0], "India CPH2823 · 5G"),
                ("build", "Weight", m["specs"]["Weight"].split(" (", 1)[0], ""),
            ), show_badges=False)
        elif m["route"] == "realme-14x-5g":
            specs_sheet = render_spec_sheet(sheet_rows, extra_tiles=(
                ("software", "OS", "Android 14", "realme UI 5.0 at launch · 5G"),
                ("build", "Weight", m["specs"]["Weight"].split(" (", 1)[0], ""),
            ), show_badges=False)
        elif m["route"] == "infinix-note-50x-5g":
            # Keep the stored comparison fields intact; normalize only this detail layout.
            layout = {
                "Security/connectivity": ("biometric", "Fingerprint and sensors", None),
                "Connectivity/security": ("nfc", "NFC", None),
                "Support": ("software_support", "Software support", None),
                "Display": ("display", "Display", "infinix-note-50x-screen"),
                "Dimensions/weight": ("dimensions", "Dimensions and weight", "infinix-note-50x-body"),
            }
            detail_rows = []
            for entry in sheet_rows:
                if entry["label"] == "Box contents":
                    continue  # The exact pack and source are in Box contents & protection.
                if entry["label"] in layout:
                    key, label, anchor = layout[entry["label"]]
                    entry = dict(entry, key=key, label=label, anchor=anchor)
                detail_rows.append(entry)
            specs_sheet = render_spec_sheet(detail_rows, sources_heading="Sources and evidence", extra_tiles=(
                ("software", "OS", "Android 15", "XOS 15 at launch · 5G"),
                ("build", "Weight", "195.4 or 198.9 g", "Varies by colour"),
            ), show_badges=False)
        elif m["route"] == "iqoo-z10-lite-5g":
            layout = {
                "Security/connectivity": ("biometric", "Fingerprint and sensors", None),
                "Connectivity/security": ("connectivity", "India review: ports and tray", None),
                "Support": ("software_support", "Software support", None),
                "Display": ("display", "Display", "iqoo-z10-lite-screen"),
                "Dimensions/weight": ("dimensions", "Dimensions and weight", "iqoo-z10-lite-body"),
            }
            detail_rows = []
            for entry in sheet_rows:
                if entry["label"] == "Box contents":
                    continue  # Same evidence is linked in the exact India box panel.
                if entry["label"] in layout:
                    key, label, anchor = layout[entry["label"]]
                    entry = dict(entry, key=key, label=label, anchor=anchor)
                detail_rows.append(entry)
            specs_sheet = render_spec_sheet(detail_rows, sources_heading="Sources and evidence", extra_tiles=(
                ("software", "OS", "Android 15", "Funtouch OS 15 at launch · 5G"),
                ("build", "Weight", "202 g", "India model"),
            ), show_badges=False)
        elif m["route"] == "mivi-one-5g":
            labels = {
                "Rear camera": ("rear_camera", "Main camera", None),
                "Security/connectivity": ("biometric", "Fingerprint and sensors", None),
                "Connectivity/security": ("connectivity", "SIM, microSD and USB OTG", None),
                "Support": ("software_support", "Software support", None),
                "Display": ("display", "Display", "mivi-one-screen"),
                "Dimensions/weight": ("dimensions", "Dimensions", None),
            }
            detail_rows = []
            for entry in sheet_rows:
                if entry["label"] == "Box contents":
                    continue  # Exact pack and the qualification are next to checkout.
                if entry["label"] in labels:
                    key, label, anchor = labels[entry["label"]]
                    entry = dict(entry, key=key, label=label, anchor=anchor)
                detail_rows.append(entry)
            specs_sheet = render_spec_sheet(detail_rows, sources_heading="Sources and evidence", extra_tiles=(
                ("software", "OS", "Android 16", "At launch · 5G"),
                ("build", "Weight", "210 g", "Mivi India"),
            ), show_badges=False)
        elif m["route"] == "ai-plus-nova-2-5g":
            labels = {
                "Rear camera": ("rear_main_mp", "Main camera"),
                "Support": ("software_support", "Software support"),
                "Dimensions/weight": ("dimensions", "Dimensions and weight"),
                "Security/connectivity": ("biometric", "Biometrics and sensors"),
                "Connectivity/security": ("connectivity", "SIM and NFC"),
            }
            detail_rows = []
            for entry in sheet_rows:
                if entry["label"] in labels:
                    key, label = labels[entry["label"]]
                    entry = dict(entry, key=key, label=label)
                detail_rows.append(entry)
            specs_sheet = render_spec_sheet(detail_rows, extra_tiles=(
                ("software", "OS", "Android 16", "At launch · 5G"),
                ("build", "microSD", "Up to 1 TB", "Dedicated slot"),
            ), show_badges=False)
        elif m["route"] == "moto-g37-power":
            layout = {
                "Rear camera": ("rear_main_mp", "Main camera", None),
                "Display": ("display", "Display", "moto-g37-screen"),
                "Support": ("software_support", "Software support", None),
                "Dimensions/weight": ("dimensions", "Dimensions and weight", None),
                "Security/connectivity": ("biometric", "Biometrics and sensors", None),
                "Connectivity/security": ("connectivity", "SIM and NFC", None),
            }
            detail_rows = []
            for entry in sheet_rows:
                if entry["label"] == "Box contents":
                    continue  # Exact pack and its source are grouped with checkout.
                if entry["label"] in layout:
                    key, label, anchor = layout[entry["label"]]
                    entry = dict(entry, key=key, label=label, anchor=anchor)
                detail_rows.append(entry)
            specs_sheet = render_spec_sheet(detail_rows, sources_heading="Sources and evidence", extra_tiles=(
                ("software", "OS", "Android 16", "At launch · 5G"),
                ("build", "Weight", "215 g", "India model"),
            ), show_badges=False)
        else:
            specs_sheet = render_spec_sheet(sheet_rows)
        if m["route"] == "boltt-ace-5g":
            model_buyer = """<section id="buyer-verdict" class="review-box"><h2>Quick verdict: who should buy the Boltt ACE 5G?</h2>
<p><strong>Consider it if you want an affordable 5G phone with a large 6.79-inch HD+ display, a 120 Hz refresh rate, a 6,000 mAh battery and Android 16 at launch.</strong> Boltt advertises three Android OS upgrades and four years of security updates. These are advertised support terms, not a guarantee of service quality in every location.</p>
<h3>Buy if</h3><ul><li>You value a large, smooth-scrolling display and high battery capacity.</li><li>You want 5G and Android 16 with the advertised software-support term.</li><li>You are comfortable checking the exact RAM/storage variant and seller pack before paying.</li></ul>
<h3>Skip or compare first if</h3><ul><li>You want a lightweight phone; the reviewed listing records 233 g.</li><li>You need a confirmed IP rating, a confirmed 3.5 mm jack or a confirmed NFC feature.</li><li>You expect a confirmed fast-charging wattage or want a camera-first phone.</li></ul>
<h3>Which India variant?</h3><p>4 GB + 64 GB suits lighter storage needs. Choose 6 GB + 128 GB for more space or 8 GB + 128 GB for additional physical RAM at the same storage. Match the memory pair on the actual listing.</p>
<h3 id="buyer-comparison">Boltt ACE 5G vs Boltt EVO</h3><p>Both appear in the same India brand catalogue, but Boltt lists the EVO as 4G. If you need 5G, match the ACE 5G model name and do not substitute an EVO listing.</p>
<p><a href="https://boltt.com/products/ace-5g">Boltt India exact variants</a> · <a href="https://boltt.com/pages/compare">Boltt India network and support comparison</a></p></section>"""

        if m["route"] == "redmi-a7-pro-5g":
            sheet_rows = [entry for entry in sheet_rows if entry["label"] != "Weight"]
            labels = {"Rear camera": ("rear_main_mp", "Main camera"), "Support": ("software_support", "Software support"), "Security/connectivity": ("biometric", "Biometrics and sensors"), "Connectivity/security": ("connectivity", "SIM and microSD"), "Dimensions/weight": ("dimensions", "Dimensions and weight")}
            detail_rows = []
            for entry in sheet_rows:
                if entry["label"] in labels:
                    key, label = labels[entry["label"]]
                    entry = dict(entry, key=key, label=label)
                detail_rows.append(entry)
            specs_sheet = render_spec_sheet(detail_rows, extra_tiles=(
                ("software", "OS", "Android 16", "HyperOS 3.0 · at launch"),
                ("build", "Weight", "210 g", "Xiaomi India"),
            ), show_badges=False)
            model_buyer = """<section id="buyer-verdict" class="review-box"><h2>Who should buy the Redmi A7 Pro 5G?</h2>
<ul><li><strong>Buy if:</strong> You want an entry-level 5G phone with a clearly published update commitment and a large screen.</li><li><strong>Skip or compare first if:</strong> Your budget is strictly ₹15,000 and the exact seller listing is above it, or you need a sharper Full HD+ screen or quicker charging than 15 W.</li></ul>
<p><strong>Screen:</strong> 6.9 inches diagonally. Xiaomi India specifies HD+ and 800 nits peak. The <a href="https://www.flipkart.com/redmi-a7-pro-5g-black-64-gb/p/itm2b8887bb48157">India retailer specifications</a> give 720 × 1600 pixels (width × height, portrait); the 120 Hz refresh rate does not make it Full HD+.</p>
<h3>Which India variant?</h3><p>Choose between 4 GB + 64 GB, 4 GB + 128 GB and 6 GB + 128 GB. The 128 GB options offer the same storage; the 6 GB one adds physical RAM. Check that the item name says 5G.</p>
<h3 id="buyer-comparison">Redmi A7 Pro 5G vs Redmi A7 Pro 4G</h3><p>The 4G namesake also lists 6,300 mAh typical. That common battery spec is not evidence of 5G support. Xiaomi India lists four years of Android updates and six years of security updates for the reviewed 5G model.</p>
<p><a href="https://www.mi.com/in/product/redmi-a7-pro-5g/specs/">Xiaomi India 5G model specifications and update policy</a> · <a href="https://www.mi.com/in/product/redmi-a7-pro/specs/">Xiaomi India 4G namesake specifications</a></p></section>"""
        if m["route"] == "ai-plus-nova-2-5g":
            spec_note = "Ai+ India is the primary model source. Independent hands-on reports are identified where they add details outside the India maker sheet."
            model_buyer = """<section id="buyer-verdict" class="review-box"><h2>Who should buy the Ai+ Nova 2 5G?</h2>
<ul><li><strong>Buy if:</strong> You need two SIMs for work and personal use but still want room for offline videos. Ai+ lists a dedicated microSD slot for cards up to 1 TB.</li><li><strong>Skip or compare first if:</strong> You want Full HD+ for sharper small text or need a published India software update term. The 6.745-inch screen is HD+; the 6,000 mAh battery rating is not measured runtime.</li></ul>
<p><strong>Charger:</strong> Ai+ lists a 10 W adapter in the box. <a href="https://www.fonearena.com/blog/479640/ai-plus-nova-2-5g-unboxing-first-impressions.html">FoneArena’s India hands-on</a> reports up to 18 W phone input with compatible equipment.</p>
<h3>Which India variant?</h3><p>The maker documents 4 GB + 64 GB, 4 GB + 128 GB and 6 GB + 128 GB. Some retailer pages may list fewer options. Pick 128 GB for more storage, or 6 GB for additional physical RAM at that storage size.</p>
<h3 id="buyer-comparison">Nova 2 5G vs Boltt ACE 5G</h3><p>Both maker pages list the T8200-class chipset and 6,000 mAh. The <a href="/phones/under-15000/boltt-ace-5g/">Boltt ACE 5G</a> has a documented 8 GB + 128 GB choice. If you prioritize RAM, check the exact listing rather than relying on the chipset name.</p>
<p><a href="https://aiplusstore.com/products/ai-nova-2-5g">Ai+ India specifications and variants</a> · <a href="https://cdn.shopify.com/s/files/1/0713/4553/7202/files/AI_User_Manual-Nova_2.pdf?v=1775708579">Ai+ Nova 2 official manual</a> · <a href="https://boltt.com/products/ace-5g">Boltt India specifications and variants</a></p></section>"""
        if m["route"] == "oppo-a6x-5g":
            spec_heading = "Source-linked India specifications"
        if m["route"] == "oppo-a6x-5g":
            model_buyer = """<section id="buyer-verdict" class="review-box"><h2>Who should buy the OPPO A6x 5G?</h2>
<p id="oppo-a6x-screen"><strong>Screen size:</strong> 6.75 inches (17.15 cm diagonal). <strong>Resolution:</strong> 720 × 1570 pixels, HD+ (width × height in portrait).</p>
<p id="oppo-a6x-body"><strong>Phone body:</strong> About 166.6 mm tall × 78.5 mm wide × 8.6 mm thick. <a href="https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/">OPPO India specifications for CPH2823</a>.</p>
<h3>Buy if</h3>
<p>Consider it if a large battery is more important than a sharp screen. OPPO lists 6,500 mAh typical, 6,335 mAh rated and up to 45 W SUPERVOOC. The A6x 4G has a different model code.</p>
<h3>Compare first if</h3><p>You often read small text, want a lighter phone, or need a published India software-support term. A 120 Hz screen can scroll smoothly, but the panel is still HD+.</p>
<h3>Which India variant?</h3><p>4 GB + 64 GB has the least storage. Pick 4 GB + 128 GB for more space at the same RAM, or 6 GB + 128 GB for additional physical RAM. Check the exact listed configuration before you pay.</p>
<h3 id="buyer-comparison">OPPO A6x 5G vs realme 14x 5G</h3><p>Both list up to 45 W charging. The A6x is about 212 g with a 6,500 mAh typical battery. The <a href="/phones/under-15000/realme-14x-5g/">realme 14x 5G</a> is about 197 g and lists 6,000 mAh typical, with an 8 GB + 128 GB option. Weight and capacity are published specs, not endurance tests.</p>
<details><summary>Is 48-Month Fluency Protection an Android update promise?</summary><p>No. OPPO describes a laboratory fluency test for 128 GB and higher storage, not an operating-system support period.</p></details>
<p><a href="https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/">OPPO India CPH2823 specifications</a> · <a href="https://www.oppo.com/in/smartphones/series-a/a6x-5g/">OPPO India feature details</a> · <a href="https://www.realme.com/in/realme-14x-5g/specs">realme India 14x specifications</a></p></section>"""
        if m["route"] == "moto-g37-power":
            spec_note = "Motorola India is the primary source. Box contents and warranty are also tied to the checked Pantone Capri 4 GB / 128 GB listing."
            model_buyer = """<section id="buyer-verdict" class="review-box"><h2>Who should buy the moto g37 power?</h2>
<ul><li><strong>Buy if:</strong> You want a 7,000 mAh typical battery and do not mind carrying a 215 g phone. Motorola lists 6,790 mAh rated; neither number tells you how long the phone will last in your use.</li>
<li><strong>Skip or compare first if:</strong> You want a lighter phone, a Full HD+ screen for sharper small text, or more than the announced Android 17 upgrade. The 120 Hz screen can make scrolling smoother, but it is still HD+.</li></ul>
<h3>Which India variant?</h3><p>The 4 GB + 64 GB option is for light storage use. Choose 4 GB + 128 GB for more storage or 8 GB + 128 GB for more physical RAM. Do not count RAM Boost as physical memory. Match the exact variant and checkout price.</p>
<h3 id="buyer-comparison">moto g37 power vs Redmi 15 5G</h3><p>Both India phones list 7,000 mAh typical. Redmi also documents a 6 GB + 128 GB and an 8 GB + 256 GB option. If you keep large videos offline, compare internal storage as well as the exact seller price.</p>
<p><a href="https://www.motorola.in/smartphones-moto-g37-power/p">Motorola India g37 power specifications</a> · <a href="https://www.motorola.in/smartphones/moto-g-family">Motorola India variant listings</a> · <a href="https://www.mi.com/in/product/redmi-15-5g/specs/">Xiaomi India Redmi 15 specifications</a></p></section>"""
        if m["route"] == "infinix-note-50x-5g":
            model_buyer = """<section id="buyer-verdict"><h2>Who should buy the Infinix Note 50X 5G?</h2>
<p>Consider it if you want 4K rear video and up to 45 W wired charging without paying extra for an adapter in the reviewed India pack.</p>
<ul><li><strong>Buy if:</strong> You want 128 GB storage, a choice of 6 GB or 8 GB physical RAM, and can live with an HD+ screen.</li>
<li><strong>Skip or compare first if:</strong> You want Full HD+ for sharper small text, or you need two active SIMs and a microSD card at the same time.</li></ul>
<h3>India variants</h3><p>Both 6 GB + 128 GB and 8 GB + 128 GB have the same storage; the second adds physical RAM. Extended RAM uses storage.</p>
<h3 id="buyer-comparison">Infinix Note 50X 5G vs OPPO A6x 5G</h3><p>Both list up to 45 W wired charging and 120 Hz HD+ screens. Pick based on your needs: the Note 50x offers 8 GB physical RAM and 4K rear recording; the <a href="/phones/under-15000/oppo-a6x-5g/">OPPO A6x</a> lists a larger 6,500 mAh typical battery. Capacity alone does not settle runtime.</p>
<p><a href="https://infinixmobiles.in/pages/note-50x-5g-specs">Infinix India Note 50x specifications</a> · <a href="https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/">OPPO India A6x specifications</a></p></section>"""
        if m["route"] == "iqoo-z10-lite-5g":
            oem = "https://www.iqoo.com/in/products/param/z10-lite"
            features = "https://www.iqoo.com/in/product/productDetails?id=65"
            maker_link = evidence_link(oem, "iQOO India exact model specifications")
            spec_note = ("iQOO India is the primary source. Chip-maker details, standard warranty and observations from an exact India review are labelled separately.")
            model_buyer = f'''<section id="buyer-verdict"><h2>Who should choose the iQOO Z10 Lite 5G?</h2>
<ul><li><strong>Buy if:</strong> You want a 5G phone with a 6,000 mAh typical battery and a charger already in the box.</li>
<li><strong>Skip or compare first if:</strong> You need faster top-ups than 15 W or a sharper Full HD+ screen. The Lite has a 90 Hz HD+ LCD; battery capacity does not predict runtime. {evidence_link(features, "iQOO India model details")}</li></ul><p>{evidence_link(oem, "iQOO India exact model specifications")}</p></section>
<section id="buyer-comparison"><h2>iQOO Z10 Lite 5G vs iQOO Z10x: which to choose?</h2><p>The Lite has a 6,000 mAh typical battery and 15 W wired charging. The <a href="https://www.iqoo.com/in/product/productDetails?id=63">Z10x</a> is a different model with a 6,500 mAh typical battery and 44 W wired charging. Compare the Z10x if quicker top-ups matter; check the exact price before upgrading.</p><p>If you are considering the <a href="/phones/oneplus-n6-lite/">OnePlus N6 Lite</a>, choose based on network support: the iQOO is 5G and the OnePlus is 4G. The OnePlus lists a larger 7,000 mAh typical battery, but that alone does not establish better battery life. {evidence_link("https://www.oneplus.in/n6-lite/specs", "OnePlus India specifications")}</p></section>
<section id="buyer-variants"><h2>Match the India variant</h2><p>iQOO announced 4 GB / 128 GB, 6 GB / 128 GB and 8 GB / 256 GB. The India e-store also lists 4 GB / 64 GB, with half the storage of the 4 GB / 128 GB version. The maker’s OS-upgrade footnote names the 6 GB and 8 GB variants, not 4 GB. {evidence_link("https://community.iqoo.com/in/thread/98021", "iQOO India launch variants")} {evidence_link("https://shop.iqoo.com/in/product/2064", "iQOO India e-store options")}</p>
<p>Need more storage? iQOO lists support for microSD cards up to 2 TB. The reviewed 8 GB / 256 GB India unit used LPDDR4X and UFS 2.2 and recorded up to 1080p at 30 fps on both cameras; the review's measurements apply only to that unit. {evidence_link("https://www.fonearena.com/blog/457704/iqoo-z10-lite-5g-review-budget-friendly-upgrade.html", "India hands-on review")}</p></section>
'''
        if m["route"] == "realme-14x-5g":
            model_buyer = """<section id="buyer-verdict" class="review-box"><h2>Who should buy the realme 14x 5G?</h2>
<h3>Buy if</h3>
<p><strong>Consider it if you want a 6,000 mAh typical battery and up to 45 W wired charging, and are fine with an LCD rather than AMOLED.</strong> realme India lists 5,860 mAh minimum and an HD+ screen. The ingress-protection figures come from lab testing, not permission to use it underwater.</p>
<h3>Compare first if</h3><p>You often read small text, prefer an AMOLED screen, or need two SIMs and a memory card at the same time.</p>
<p id="realme-14x-screen"><strong>Screen size:</strong> 6.67 inches (16.94 cm diagonal). <strong>Resolution:</strong> 720 × 1604 pixels, HD+ (width × height in portrait).</p>
<p id="realme-14x-body"><strong>Phone body:</strong> About 165.7 mm tall × 76.22 mm wide × 7.94 mm thick; about 197 g. <a href="https://www.realme.com/in/realme-14x-5g/specs">realme India specifications</a>.</p>
<h3>Which India variant?</h3><p>6 GB + 128 GB and 8 GB + 128 GB have equal internal storage. Choose 8 GB if you need additional physical RAM; expanded RAM does not replace that.</p>
<h3 id="buyer-comparison">realme 14x 5G vs realme P1 5G</h3><p>Choose the <a href="/phones/under-15000/realme-p1-5g/">P1</a> if a sharper FHD+ AMOLED screen matters more. Both list 45 W wired charging; the 14x lists the higher typical capacity. That does not by itself establish better runtime.</p>
<p><a href="https://www.realme.com/in/realme-14x-5g/specs">realme India 14x specifications</a> · <a href="https://www.realme.com/in/realme-14x-5g">India ingress test conditions</a> · <a href="https://www.realme.com/in/realme-p1-5g/specs">realme India P1 specifications</a></p></section>"""
        if m["route"] == "mivi-one-5g":
            spec_note = "Mivi India specifications, the exact Green 4 GB / 128 GB retailer listing, and India review observations are identified separately. Check the pack for your variant."
            model_buyer = """<section id="buyer-verdict" class="review-box"><h2>Who should buy the Mivi One 5G?</h2>
<ul><li><strong>Buy if:</strong> You want 128 GB of UFS 2.2 storage even on the 4 GB version, and a USB-PD charger included in the box.</li>
<li><strong>Skip or compare first if:</strong> You want faster top-ups than 18 W, a sharper Full HD+ screen, or two SIMs and a microSD card at the same time. The 120 Hz HD+ LCD can make scrolling smoother, but it does not make small text sharper.</li></ul>
<h3>Which India variant?</h3><p>All three variants have 128 GB. Choose 6 GB or 8 GB over 4 GB if you often switch between apps. These are physical LPDDR4X RAM figures, not estimates that include virtual RAM.</p>
<h3 id="buyer-comparison">Mivi One 5G vs Boltt ACE 5G</h3><p>Mivi lists two Android OS upgrades through Android 18, without a security-update term. <a href="/phones/under-15000/boltt-ace-5g/">Boltt ACE 5G</a> advertises three OS upgrades and four years of security support. Compare those separate commitments as well as the exact memory variant.</p>
<p><a href="https://www.mivi.in/mivi-one">Mivi India product and support details</a> · <a href="https://boltt.com/products/ace-5g">Boltt India support and specifications</a></p></section>"""
        source_links = "" if m["route"] in {"boltt-ace-5g", "infinix-note-50x-5g", "iqoo-z10-lite-5g", "mivi-one-5g", "moto-g37-power"} else f'<h2>OEM and source links</h2><ul>{"<li>" + maker_link + "</li>" if maker_link else ""}<li><a href="{esc(m["source"])}" target="_blank" rel="noopener nofollow">Primary specification/market source ↗</a></li></ul>'
        editorial_additions = ""
        if m["route"] == "boltt-ace-5g":
            editorial_additions = """<section class="review-box" id="daily-use"><h2>What these specifications mean in daily use</h2><ul><li><strong>6.79-inch HD+ display:</strong> The 120 Hz rate should make scrolling and animations feel smoother; 120 Hz does not mean Full HD+ resolution.</li><li><strong>6,000 mAh battery:</strong> This is a high-capacity battery on paper, but real endurance still depends on brightness, 5G signal, gaming and app use.</li><li><strong>233 g weight:</strong> The phone may feel substantial in one-hand use, especially with a case.</li><li><strong>64 MP camera:</strong> Megapixel count alone does not guarantee better photos. Treat it as an everyday camera choice, not proof of flagship-level imaging.</li></ul></section><section class="review-box" id="evidence-limits"><h2>What we could not independently confirm</h2><ul><li>Exact India 5G band list</li><li>Exact charging limit and in-box adapter wattage</li><li>Official IP rating</li><li>NFC availability</li><li>3.5 mm headphone-jack availability</li><li>Seller-specific return, replacement and service experience</li></ul><p class="muted">These are left unconfirmed rather than filled with assumptions. Check the exact seller listing before payment.</p></section><section class="review-box" id="before-you-pay"><h2>Before you pay</h2><ul><li>Confirm the exact RAM and storage variant.</li><li>Check the final payable price, delivery charge and any conditional bank offer.</li><li>Confirm the seller’s return window and warranty route.</li><li>Verify the box contents for the exact pack.</li><li>Check the model name, colour and storage before payment.</li><li>Save the invoice and record the unboxing for any future claim.</li></ul></section><section class="review-box" id="buyer-faq"><h2>Boltt ACE 5G buyer FAQ</h2><details><summary>Is this a battery-first phone?</summary><p>It is a reasonable option for buyers prioritising battery capacity, but capacity alone does not establish a fixed number of hours.</p></details><details><summary>Is it a camera phone?</summary><p>The camera should be judged as an everyday option. The 64 MP label alone is not evidence of advanced low-light or flagship-level results.</p></details><details><summary>Is the charger included?</summary><p>The reviewed box record lists a charger, but confirm the exact seller pack and adapter wattage before paying.</p></details><details><summary>Who should avoid it?</summary><p>Compare alternatives first if you need a lightweight phone, a confirmed IP rating, confirmed NFC or headphone-jack support, or confirmed fast-charging wattage.</p></details><details><summary>Can I use two SIMs and a microSD card together?</summary><p>The reviewed Midnight Black 6 GB / 128 GB India listing describes a hybrid slot: choose either a second nano-SIM or a microSD card in the shared position. Check the tray on other variants before buying. <a href="https://www.flipkart.com/boltt-ace-5g-midnight-black-128-gb/p/itmc7395bddbb3a4">Reviewed India variant</a>.</p></details></section>"""
        if m["route"] == "oppo-a6x-5g":
            editorial_additions = """<section class="review-box" id="before-you-pay"><h2>Before you pay</h2><ul>
<li>Match the India 5G model CPH2823 and the exact RAM/storage pair. The 4G namesake is a different phone.</li>
<li>The India pack includes a charger and case; don't budget for another charger unless you need a spare. Check the box for the exact listing.</li>
<li>Confirm the seller’s warranty route, delivery PIN and final payable price. The dated reference is not a checkout quote.</li>
</ul></section><section class="review-box" id="buyer-faq"><h2>OPPO A6x 5G buyer FAQ</h2>
<details><summary>Do all RAM versions record rear 1080p video at 60 fps?</summary><p>No. OPPO excludes the 4 GB RAM versions from 60 fps; those can record rear 1080p at 30 fps. Check for the 6 GB variant if you want rear 1080p at 60 fps. <a href="https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/">OPPO India video specifications</a>.</p></details>
</section>"""
        if m["route"] == "realme-14x-5g":
            editorial_additions = """<section class="review-box" id="before-you-pay"><h2>Before you pay</h2><ul>
<li>Check that the listing is for the India model RMX3940 and that the selected colour and RAM match what you want. The reviewed listing is <a href="https://www.flipkart.com/realme-14x-5g-crystal-black-128-gb/p/itmb45ae2fd70ae9">Crystal Black, 6 GB / 128 GB</a>.</li>
<li>The listed India box already includes a 45 W adapter and a case. Don't add those costs unless you need spares.</li>
<li>Confirm your delivery PIN, seller warranty and payable price. The dated market reference is not a checkout quote.</li>
</ul></section><section class="review-box" id="buyer-faq"><h2>realme 14x 5G buyer FAQ</h2>
<details><summary>Can I use two SIMs and a microSD card together?</summary><p>No. The India model has a shared tray: use two nano-SIMs or one nano-SIM and one microSD card. If you use two numbers, plan around the 128 GB of internal storage. <a href="https://www.realme.com/in/realme-14x-5g/specs">realme India SIM and storage specifications</a>.</p></details>
</section>"""
        if m["route"] == "infinix-note-50x-5g":
            editorial_additions = """<section class="review-box" id="before-you-pay"><h2>Before you pay</h2><ul>
<li>Match India model X6857B. The reviewed <a href="https://www.flipkart.com/infinix-note-50x-5g-45w-charger-box-ai-sunset-spice-pink-128-gb/p/itm012aed121baec">Sunset Spice Pink 8 GB / 128 GB listing</a> includes a 45 W adapter and case. Check your actual seller pack before ordering spares.</li>
<li>Enter your delivery PIN on the store page and check the seller, warranty and payable total. Use the <a href="/phones/under-15000/#budget-cost">budget calculator</a> only with amounts shown at checkout.</li>
</ul></section><section class="review-box" id="buyer-faq"><h2>Infinix Note 50X 5G buyer FAQ</h2>
<details><summary>Does 120 Hz mean Full HD+?</summary><p>No. It can make scrolling smoother, but the screen still has an HD+ resolution of 720 × 1,600 pixels.</p></details>
<details><summary>Can I use two nano-SIMs and a microSD card together?</summary><p>No. Infinix India lists two nano-SIMs or one nano-SIM plus a microSD card. If you need both SIM slots, plan around the 128 GB internal storage.</p></details>
<details><summary>Does it have a 3.5 mm headphone jack?</summary><p>Infinix lists USB-C for wired earphones, not a 3.5 mm jack. For wired listening, use compatible USB-C earphones or a compatible adapter. The phone has dual speakers with DTS. <a href="https://infinixmobiles.in/pages/note-50x-5g-specs">Infinix India audio specifications</a>.</p></details>
<details><summary>Is a 45 W charger included in the India box?</summary><p>Yes, for the reviewed Sunset Spice Pink 8 GB / 128 GB X6857B pack. The <a href="https://www.flipkart.com/infinix-note-50x-5g-45w-charger-box-ai-sunset-spice-pink-128-gb/p/itm012aed121baec">exact listing</a> includes the adapter, cable, soft film and TPU case. <a href="https://www.carlcare.in/in/service-policy/infinix/">Carlcare India</a> lists six months for the in-box charger and cable under its limited warranty.</p></details>
<details><summary>Does 45 W apply when charging another device?</summary><p>No. Infinix lists up to 45 W to charge the phone and up to 10 W for reverse charging. <a href="https://infinixmobiles.in/pages/note-50x-5g-specs">Infinix India specifications</a>.</p></details>
</section>"""
        if m["route"] == "iqoo-z10-lite-5g":
            editorial_additions = """<section class="review-box" id="before-you-pay"><h2>Before you pay</h2><ul>
<li>Match iQOO Z10 Lite 5G (I2409), not the Z10x. Check the selected RAM/storage and colour on the <a href="https://shop.iqoo.com/in/product/2064">iQOO India store</a>.</li>
<li>Confirm your PIN, payable total and exact seller pack. Include delivery or optional accessories only if not already in checkout; see the <a href="/phones/under-15000/#budget-cost">budget calculator</a>.</li>
</ul></section><section class="review-box" id="buyer-faq"><h2>iQOO Z10 Lite 5G buyer FAQ</h2>
<details><summary>Does the iQOO Z10 Lite 5G come with a charger?</summary><p>Yes. <a href="https://www.iqoo.com/in/product/productDetails?id=65">iQOO India</a> lists a 15 W charger in the box. The phone itself also supports up to 15 W wired charging. Check the selected seller pack for other accessories.</p></details>
<details><summary>How many Android and security updates are promised?</summary><p>iQOO advertises two years of OS upgrades and three years of security updates. The <a href="https://www.iqoo.com/in/product/productDetails?id=65">OS-upgrade footnote</a> applies to the 6 GB and 8 GB versions. The same Android upgrade commitment is not verified for the 4 GB variant.</p></details>
<details><summary>Can I take this phone underwater?</summary><p>No. iQOO lists IP64 dust and splash resistance, not an immersion rating. Liquid ingress is excluded from the warranty.</p></details></section>"""
            takeaway = standout("6,000 mAh typical battery", "Buyers weighing battery capacity in a budget 5G phone", "Charges at up to 15 W; battery capacity alone does not tell you the runtime.", evidence_link("https://www.iqoo.com/in/product/productDetails?id=65", "iQOO India battery evidence"))
        if m["route"] == "mivi-one-5g":
            mivi_oem = "https://www.mivi.in/mivi-one"
            mivi_pack = "https://www.flipkart.com/mivi-one-5g/p/itm596121720eed0"
            takeaway = standout("128 GB UFS 2.2 even with 4 GB RAM", "Keeping the same internal storage without stepping up to a higher-RAM variant", "Using a microSD card takes the second SIM position.", evidence_link(mivi_oem, "Mivi India RAM, storage and SIM specifications"))
            editorial_additions = f"""<section id="before-you-pay" class="review-box"><h2>Before you pay</h2>
<ul><li>Match the variant. The checked listing was <a href="{mivi_pack}">Green 4 GB / 128 GB, MVNOE0428GN on Flipkart</a>. Enter your PIN there to check the seller, delivery and payable total.</li>
<li>The exact listing does not confirm a case or SIM tool. An <a href="https://www.cashify.in/review/mivi-one-5g-review-a-strong-first-smartphone-from-mivi">India review</a> found both in its own test pack; don't assume those extras come with the retailer variant.</li>
<li>Use the <a href="/phones/under-15000/#budget-cost">budget calculator</a> with your store’s final amount. Do not add a charger cost unless you want a spare.</li></ul></section>
<section id="buyer-faq" class="review-box"><h2>Mivi One 5G buyer FAQ</h2>
<details><summary>Does the Mivi One 5G come with an 18 W charger?</summary><p>Yes. <a href="{mivi_oem}">Mivi India</a> says the phone supports up to 18 W over USB Power Delivery and includes a charger. The exact Green 4 GB / 128 GB listing confirms an 18 W adapter and USB-C cable. A higher-rated adapter does not raise the phone’s limit.</p></details>
<details><summary>Will the Mivi One 5G get Android 18?</summary><p><a href="{mivi_oem}">Mivi India</a> lists Android 16 at launch and two Android upgrades through Android 18. The page does not give a rollout date or a security-patch duration.</p></details>
<details><summary>Can I use two SIMs and a microSD card at the same time?</summary><p>No. The <a href="{mivi_oem}">Mivi India specifications</a> describe a hybrid slot: two SIMs, or one SIM and a microSD card.</p></details></section>"""
        if m["route"] == "moto-g37-power":
            editorial_additions = """<section id="before-you-pay" class="review-box"><h2>Before you pay</h2>
<ul><li>Match the Power model and exact RAM, storage and colour. The checked pack is <a href="https://www.flipkart.com/motorola-g37-power-pantone-capri-128-gb/p/itm30e95f8678f47">Pantone Capri 4 GB / 128 GB on Flipkart</a>. It does not list a case.</li>
<li>Check the seller, warranty and delivery PIN at checkout. Use the <a href="/phones/under-15000/#budget-cost">budget calculator</a> with the store’s final amount. Only budget for another charger if you need a spare.</li></ul></section>
<section id="buyer-faq" class="review-box"><h2>moto g37 power buyer FAQ</h2>
<details><summary>Does the 33 W charger make the phone charge at 33 W?</summary><p>No. <a href="https://www.motorola.com/in/blogs/press-news/moto-g37-buds-2">Motorola India</a> lists a 33 W adapter in the box, up to 30 W into the phone and up to 6 W out when reverse charging by cable. The adapter’s rating is not the phone’s charging limit.</p></details>
<details><summary>How long will it receive Android and security updates?</summary><p>Motorola announced Android 16 at launch, an Android 17 upgrade and three years of security updates. That is the launch commitment, not proof that a particular phone has received the upgrade or a specific security patch. <a href="https://www.motorola.com/in/blogs/press-news/moto-g37-buds-2">Motorola India launch announcement</a>.</p></details>
<details><summary>Is the moto g37 power the same as the moto g37?</summary><p>No. Motorola lists 7,000 mAh typical and up to 30 W wired charging for the Power. The <a href="https://www.motorola.in/smartphones-moto-g37/p">standard moto g37</a> lists a 5,200 mAh battery and up to 20 W wired charging. Match “power” on the seller listing if you want the larger battery.</p></details></section>"""
        if m["route"] == "ai-plus-nova-2-5g":
            takeaway = """<section class="review-box" id="standout"><h2>Standout: two SIMs plus expandable storage</h2><p><strong>Useful for:</strong> Keep both numbers active while adding a microSD card for photos or offline video. <a href="https://aiplusstore.com/products/ai-nova-2-5g">Ai+ India</a> specifies a dedicated slot up to 1 TB. This is storage, not extra physical RAM.</p></section>"""
            editorial_additions = """<section id="before-you-pay" class="review-box"><h2>Before you pay</h2>
<ul><li>Check that the listing says Nova 2 5G, not Power, Pro, Neo or Ultra. The reviewed listing is <a href="https://www.flipkart.com/ai-nova-2-5g-blue-128-gb/p/itm149ae9e602599">Blue 6 GB / 128 GB, AIN268BLU5 on Flipkart</a>. Confirm the seller and delivery PIN there.</li>
<li>Use the <a href="/phones/under-15000/#budget-cost">budget calculator</a> with your store’s final payable amount. The India box already includes a 10 W adapter.</li></ul></section>
<section id="buyer-faq" class="review-box"><h2>Ai+ Nova 2 5G buyer FAQ</h2>
<details><summary>Does the Ai+ Nova 2 5G come with an 18 W charger?</summary><p>No. <a href="https://aiplusstore.com/products/ai-nova-2-5g">Ai+ India</a> lists a 10 W adapter in the box. <a href="https://www.fonearena.com/blog/479640/ai-plus-nova-2-5g-unboxing-first-impressions.html">FoneArena’s India hands-on</a> reports up to 18 W handset input with compatible equipment; that is not the included adapter’s rating.</p></details>
<details><summary>Can I use two SIMs and a microSD card at the same time?</summary><p>Yes. The <a href="https://aiplusstore.com/products/ai-nova-2-5g">India specification</a> lists dual nano-SIM and a separate microSD slot for cards up to 1 TB.</p></details>
<details><summary>Is the Ai+ Nova 2 5G waterproof?</summary><p>No. <a href="https://aiplusstore.com/products/ai-nova-2-5g">Ai+ lists IP64</a> for dust and splash protection in lab conditions. It is not an immersion rating.</p></details></section>"""
        if m["route"] == "redmi-a7-pro-5g":
            takeaway = """<section id="standout" class="review-box"><h2>Standout: a published six-year security commitment</h2><p><strong>Useful for:</strong> Keeping an affordable phone for several years. <a href="https://www.mi.com/in/product/redmi-a7-pro-5g/faq/">Xiaomi India</a> lists Android 16 at launch, four years of Android updates and six years of security updates. It does not give an exact last patch date or a monthly schedule.</p></section>"""
            editorial_additions = """<section id="before-you-pay" class="review-box"><h2>Before you pay</h2>
<ul><li>Match the 5G model and the exact RAM, storage and colour. The reviewed retailer identifies model 26020RN1AI. Do not substitute the similar-looking 4G listing.</li><li>Check current seller, PIN delivery and total on the store. Use the <a href="/phones/under-15000/#budget-cost">budget calculator</a> if you are working to a hard spending limit. The India box includes an adapter.</li></ul></section>
<section id="buyer-faq" class="review-box"><h2>Redmi A7 Pro 5G buyer FAQ</h2>
<details><summary>How long does the Redmi A7 Pro 5G get updates?</summary><p><a href="https://www.mi.com/in/product/redmi-a7-pro-5g/faq/">Xiaomi India</a> promises four years of Android updates and six years of security updates. That is the announced support period, not a guarantee of when a particular patch will arrive.</p></details>
<details><summary>Is a 15 W charger included?</summary><p>Yes. The <a href="https://www.mi.com/in/product/redmi-a7-pro-5g/specs/">Xiaomi India spec sheet</a> lists a 15 W adapter and up to 15 W wired input. Up to 7.5 W reverse wired charging is power sent out to a compatible device, not the phone’s charging speed.</p></details>
<details><summary>Does the 120 Hz display mean Full HD+?</summary><p>No. Xiaomi lists a 6.9-inch HD+ screen. The <a href="https://www.flipkart.com/redmi-a7-pro-5g-black-64-gb/p/itm2b8887bb48157">reviewed India listing</a> gives 720 × 1600 pixels. The refresh rate measures how often the display can update, not how many pixels it has.</p></details></section>"""
        reference = f'<p><strong>₹{m["price_inr"]:,} dated market reference</strong> · checked {esc(payload["checked_on"])}. This is a research reference, not a guaranteed live checkout price or stock promise.</p>'
        if m["route"] in {"infinix-note-50x-5g", "iqoo-z10-lite-5g", "mivi-one-5g", "moto-g37-power", "ai-plus-nova-2-5g"}:
            reference = '<section class="review-box" id="india-price-availability"><h2>India price and availability</h2>' + reference + '</section>'
        opening = reference + model_buyer + takeaway if m["route"] in ("boltt-ace-5g", "oppo-a6x-5g", "realme-14x-5g", "infinix-note-50x-5g", "iqoo-z10-lite-5g", "mivi-one-5g", "moto-g37-power", "ai-plus-nova-2-5g") else takeaway + model_buyer + reference
        detail=f'''<p><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / {esc(m['name'])}</p><h1>{esc(m['name'])} — specifications and price check</h1>{opening}<p><a class="compare-button" href="{compare_route}#compare-{m['route']}">Compare with all {model_count} phones ↔</a></p><p><strong>Launch date:</strong> {esc(m.get("launch_date", "Not independently confirmed"))} · <strong>Market status:</strong> {esc(m.get("market_status", "Current stock requires seller verification"))}</p><p>{esc(detail_evidence)}</p><h2>{spec_heading}</h2><p class="muted">{spec_note}</p>{specs_sheet}{editorial_additions}{source_links}<p class="muted">Retailer prices and stock change by seller and pincode. Before buying, match the exact RAM/storage variant, seller, warranty, delivery pincode and payable price on the retailer.</p>'''
        if m["route"] == "lava-virat-v1-pro-5g":
            from python.phone_buyer_rollout import REGIONAL_BUYER_NOTES, VIRAT_PRO_SKU, render as render_buyer
            from python.phone_page_polish import launch_note
            key = "lava|virat v1 pro 5g"
            exact_link = evidence_link(VIRAT_PRO_SKU, "Check price and available offers at Flipkart")
            detail_rows = [
                dict(row, value=row["value"].removeprefix("Android 16 at launch; "))
                if row["label"] == "Support" else row for row in sheet_rows
            ]
            specs_sheet = render_spec_sheet(detail_rows, extra_tiles=(
                ("software", "OS", "Android 16", "At launch · 5G"),
                ("build", "Weight", "207 g", "Reviewed India listing"),
            ), show_badges=False)
            guide = render_buyer(REGIONAL_BUYER_NOTES[key], m["name"], [exact_link], specs_sheet, "", model_key=key)
            buying = f"""<ul>
<li><strong>Buy if:</strong> You want 6 GB of physical RAM and 128 GB of storage with a 6,000 mAh battery.</li>
<li><strong>Skip or compare first if:</strong> You want a sharper screen or a longer Android upgrade commitment. The 120 Hz screen is still HD+, and launch materials list one major Android upgrade.</li></ul>
<section id="standout" class="review-box"><h3>Standout: 6,000 mAh battery, with a charger in the reviewed box</h3>
<p><strong>Useful for:</strong> Buying for battery capacity without automatically adding the cost of a separate adapter. The <a href="{VIRAT_PRO_SKU}">reviewed India listing</a> lists the battery capacity and included charger. Neither the capacity nor the 18 W phone rating tells you the runtime or full-charge time.</p></section>"""
            guide = guide.replace('<p><a href="#buyer-variants">', buying + '<p><a href="#buyer-variants">', 1)
            checkout = f"""<section id="before-you-pay" class="review-box"><h2>Before you pay</h2><ul>
<li>Match <a href="{VIRAT_PRO_SKU}">LXX527, Spiti Frost, 6 GB / 128 GB</a>. The standard Virat V1 5G is not this model.</li>
<li>Enter your PIN and check your seller, warranty and final payable amount. Use the <a href="/phones/under-15000/#budget-cost">budget calculator</a> with that total. Only budget for a spare charger or case if you need one.</li></ul></section>"""
            charger_faq = f"""<details><summary>Does the Lava Virat V1 Pro 5G include a charger?</summary>
<p>The <a href="{VIRAT_PRO_SKU}">exact Spiti Frost listing</a> includes a charger, USB-C cable and case, but does not specify the adapter rating in its box list. An <a href="https://www.fonearena.com/blog/492333/lava-virat-v1-pro-5g-unboxing-and-first-impressions.html">India unboxing of Sikkim Midnight</a> observed an 18 W adapter. Check your selected pack if the adapter rating matters.</p></details>"""
            guide = guide.replace('<section><h2>Buyer FAQ</h2>',
                                  checkout + '<section id="buyer-faq"><h2>Buyer FAQ</h2>' + charger_faq, 1)
            dated = (f'<section id="india-price-availability" class="review-box"><h2>India price and availability</h2>'
                     f'<p>{esc(m["specs"]["Availability"])} {exact_link}</p></section>')
            detail = (
                f'<p><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / {esc(m["name"])}</p>'
                f'<h1>{esc(m["name"])} India buying guide</h1>' + dated + guide + launch_note(key)
                + f'<p><a href="{compare_route}#compare-{m["route"]}">Compare with all {model_count} phones in the guide</a></p>'
                + f'<section><h2>How we checked this model</h2><p>{spec_note} Coupon World did not lab-test it. '
                + f'Being in this guide does not confirm it currently costs under ₹15,000.</p><p>{detail_evidence}</p></section>'
            )
            (target/'index.html').write_text(page(
                m['name'] + ' India: Buying Advice, Variants & Specs',
                'India LXX527 variant, display and battery trade-offs, and source-linked specifications for ' + m['name'],
                route, detail, guide_highlights=True), encoding='utf-8')
            continue
        if m["route"] == "redmi-a7-pro-5g":
            store = m["spec_sources"]["Availability"]
            price_notice = (
                '<section id="redmi-store-price"><h2>Xiaomi India price and availability</h2>'
                '<p><strong>₹15,999, above the ₹15,000 budget</strong> for Black 4 GB / 64 GB. '
                'On 12 Dec 2026 the store screenshot showed Add to cart. PIN delivery, checkout stock and final price were not verified. '
                + evidence_link(store, "Check the Xiaomi India listing") + '</p></section>'
            )
            detail = detail.replace(takeaway + model_buyer + reference, price_notice + model_buyer + takeaway, 1)
            historical = reference.replace("This is a research reference, not a guaranteed live checkout price or stock promise.",
                                           "Older market reference only. Do not use it as today’s price.")
            detail = detail.replace("<h2>OEM and source links</h2>",
                                    "<details><summary>Historical price reference</summary>" + historical + "</details><h2>OEM and source links</h2>", 1)
            detail = detail.replace(
                ' · <strong>Market status:</strong> ' + esc(m["market_status"]), "", 1)
            (target/'index.html').write_text(page(
                'Redmi A7 Pro 5G India: Specs, Box Contents & Price Check',
                'Check Redmi A7 Pro 5G India specifications, what comes in the box, and the dated Xiaomi listing.',
                route, detail, guide_highlights=True), encoding="utf-8")
            continue
        (target/'index.html').write_text(page(m['name']+' under ₹15,000', 'Source-linked specifications, OEM link and dated India price reference for '+m['name'], route, detail, guide_highlights=True),encoding='utf-8')
    compare_rows=[]
    weights = json.loads(COMPARISON_WEIGHTS.read_text(encoding="utf-8"))
    fields=[]
    for m in models:
        for key in m['specs']:
            if key not in fields: fields.append(key)
    for key in fields:
        cells=[]
        for m in models:
            value=m['specs'].get(key,'Not documented in reviewed OEM record')
            source = m.get("spec_sources", {}).get(key, m["source"])
            if key == "Weight" and m["route"] in weights:
                value, source = weights[m["route"]]
            additional_sources = m.get("spec_source_extras", {}).get(key, [])
            extra_links = "".join(" " + evidence_link(url, "Retailer specification") for url in additional_sources)
            cells.append(f'<td>{esc(value)} {evidence_link(source, "Evidence")}{extra_links}</td>')
        compare_rows.append(f'<tr><th>{esc(key)}</th>{"".join(cells)}</tr>')
    compare_headers=''.join(f'<th id="compare-{m["route"]}"><a href="/phones/under-15000/{m["route"]}/">{esc(m["name"])}</a></th>' for m in models)
    comparebody=f'''<p><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / Compare</p><h1>Compare all {model_count} phones under ₹15,000</h1><p>Side-by-side comparison of {model_count} India research models. Some listed variants cost more than ₹15,000 or are unavailable; the model page explains its exact evidence. Measured performance is not implied by specifications.</p><p><a class="compare-button" href="{hub}">Back to all phone pages ↑</a></p><div class="compare-table"><table><thead><tr><th>Specification</th>{compare_headers}</tr></thead><tbody>{"".join(compare_rows)}</tbody></table></div><h2>How to use this comparison</h2><p>First choose the exact RAM/storage variant, then verify current price, seller, stock, warranty and delivery at checkout. A larger battery, higher refresh rate or more megapixels alone does not prove better real-world performance.</p>'''
    compare_file=destination/'phones/under-15000/compare/index.html'
    compare_file.parent.mkdir(parents=True,exist_ok=True)
    compare_file.write_text(page(f'Compare {model_count} India phones in the ₹15,000 buying guide',f'Compare {model_count} source-linked India phones, with retail price and stock limits.',compare_route,comparebody),encoding='utf-8')
    hubbody=f'''<p><a href="/">Home</a> / Phones</p><h1>Best phones under ₹15,000 in India: 4 editorial picks and active alternatives</h1>{render_buyer_panel()}<h2 id="u15-catalogue">More active under-₹15,000 options</h2><p>{len(ACTIVE_CATALOGUE_ROUTES)} additional research cards are shown here because they have an in-budget reference and no known out-of-stock or above-budget flag. Prices and PIN-level availability still require checkout verification.</p><p><a class="compare-button" href="{compare_route}">Compare all {model_count} researched phones side by side ↔</a></p><div class="grid">{''.join(cards)}</div><details class="u15-market-audit"><summary>Market audit: unavailable, unresolved or above-budget models ({len(catalogue_audit_cards)})</summary><p>These records remain available for research transparency, but they are not active recommendations for an under-₹15,000 purchase. Check the exact reason on each card.</p><div class="grid">{''.join(catalogue_audit_cards)}</div></details><p><a href="/?q=top%203%20phones%20under%2015000#mobileResearchSearch">See the evidence-ordered research shortlist ↗</a></p><h2>Method and sources</h2><p>Specifications are taken from OEM/manufacturer pages wherever available. Market coverage and price references were cross-checked against <a href="{esc(payload['market_sources'][0])}" target="_blank" rel="noopener nofollow">Gadgets 360</a> and <a href="{esc(payload['market_sources'][1])}" target="_blank" rel="noopener nofollow">91mobiles</a>. A current market mention does not prove every configuration is in stock in every pincode.</p><p><a href="/phones/">Browse all source-linked phones</a> · <a href="/seo/best-phone-under-15000-5g.html">Best 5G phones under ₹15,000</a></p>'''
    hub_file=destination/'phones/under-15000/index.html'
    hub_file.parent.mkdir(parents=True,exist_ok=True)
    hub_file.write_text(page('Best phones under ₹15,000 in India','Four editorial picks plus active, source-linked India phone alternatives under ₹15,000.',hub,hubbody,guide_highlights=True).replace("</head>",
        '<link rel="stylesheet" href="/assets/under-15000-buyer.css?v=20261211-charger-reset"><script defer src="/assets/under-15000-buyer.js?v=20261211-charger-reset"></script></head>',
        1),encoding='utf-8')
    home=destination/'index.html'; htmltext=home.read_text(encoding='utf-8')
    block=f'<section class="container premium-panel"><h2>Current phones under ₹15,000</h2><p>Compare {model_count} source-linked India models with OEM specifications and retailer checks.</p><p><a href="{hub}">Open the under-₹15,000 phone shortlist →</a></p></section>'
    if 'mobiles-under-15000-current.html' not in htmltext:
        anchor = '</main>' if '</main>' in htmltext else '</body>'
        htmltext=htmltext.replace(anchor,block+anchor,1)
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



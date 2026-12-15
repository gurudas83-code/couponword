"""Price-first buyer layout for the existing CMF Phone 1 India audit."""
from html import escape

TITLE = "CMF Phone 1 price in India: 6 GB and 8 GB variants"
META = "Compare CMF Phone 1 India variants, the dated Blue listing, 33 W charging without a bundled adapter and the removable back cover."
CROMA6 = "https://www.croma.com/nothing-cmf-phone-1-5g-6gb-ram-128gb-blue-/p/308336"
SUPPORT = "https://in.nothing.tech/nothing-os"


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    if model["exact_variant"] != "8/128 Blue":
        raise ValueError("CMF Phone 1 audit record must retain its original Blue 8/128 GB key")
    amount = model["observed_inr"]
    croma8 = escape(model["listing"])
    flip = escape(model["secondary_listing"])
    maker = escape(model["manufacturer"])
    name = escape(model["name"])
    return f"""
<style>
.u15 .cmf-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .cmf-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .cmf-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #india-price-availability .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 .cmf-variant-link{{padding:.15rem .55rem;white-space:normal}}
.u15 .cmf-price-note{{margin:.75rem 0}}
.u15 .cmf-launch > summary{{cursor:pointer;padding:.4rem 0}}
.u15 .cmf-launch > summary::marker{{font-size:0}}
.u15 #india-phone-evidence-audit .spec-tile strong,.u15 #india-phone-evidence-audit .spec-tile small{{white-space:normal;overflow-wrap:anywhere}}
@media print{{.u15 .cmf-scroll{{overflow:visible}}.u15 #buyer-comparison table{{min-width:0}}.u15 .cmf-launch::details-content{{content-visibility:visible}}}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .cmf-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="cmf-scroll" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>Blue India variants</caption>
<thead><tr><th scope="col">RAM and storage</th><th scope="col">Exact retailer listing</th></tr></thead>
<tbody><tr><th scope="row">6 GB + 128 GB · Blue</th><td><a class="compare-button cmf-variant-link" href="{CROMA6}">Check 6/128 GB on Croma</a></td></tr>
<tr><th scope="row">8 GB + 128 GB · Blue</th><td><a class="compare-button cmf-variant-link" href="{croma8}">Check 8/128 GB on Croma</a></td></tr></tbody></table></div>
<p id="buyer-variants">Both have 128 GB of storage. The 8 GB version adds RAM, not storage.</p>
<p class="cmf-price-note"><strong>Older Flipkart reference:</strong> ₹{amount:,} · <time datetime="{escape(checked)}">5 Dec 2026 IST</time> (above ₹15,000). The <a href="{flip}">saved listing</a> mixes 6 GB and 8 GB RAM labels, so it cannot confirm the price for either exact variant. No checkout PIN was verified.</p>
<details class="cmf-launch"><summary>★ Historical launch prices (not current offers)</summary><p>India launch {escape(model["launch_date"])} · first sale {escape(model["sale_date"])}. Historical launch price: {escape(model["historical_launch_price"])} For today’s price, check the exact retailer listing above.</p></details></section>
<section id="bank-offers"><h2>Bank offers and coupons</h2>
<p>Check your exact listing and PIN for any eligible discount. Add the cost of a compatible wall charger if you need one.</p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="cmf-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want to change how the phone looks without replacing it. Nothing designed the back cover to be changed; that does not mean a removable battery.</li>
<li>You want a flat Full HD+ 120 Hz AMOLED screen for reading and scrolling.</li>
<li>You can spare the second SIM slot for a microSD card if you need more room for offline files.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>You want newer major Android versions; Nothing says major software support has ended for this model.</li><li>You need a wall adapter in the box, or you want a dedicated ultrawide camera.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.67-inch Full HD+ AMOLED, 2400 × 1080, up to 120 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Dimensity 7300 5G.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP Sony main + portrait/depth sensor; 16 MP front. Rear up to 4K at 30 fps.</td></tr>
<tr><th scope="row">Battery and charging</th><td>5,000 mAh; up to 33 W wired and 5 W reverse wired charging.</td></tr>
<tr><th scope="row">5G bands and OS</th><td><a href="{croma8}">Reviewed India 8/128 GB listing</a>: n1/n3/n5/n8/n28/n38/n40/n41/n77/n78. Android 14 / Nothing OS 2.6 at launch.</td></tr>
<tr><th scope="row">In the box</th><td>USB‑C cable and a pre-applied protective film are listed. Wall adapter separate.</td></tr></tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<p>Manufacturer claims are not independent tests. Retailer observations, launch offers, bank benefits and checkout prices are separate.</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}</ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Check whether the unit is new, open-box or refurbished. For older stock, confirm the seller’s return terms, warranty and latest installed security patch. Set your PIN and <a href="{hub}#budget-cost">calculate the final total</a>.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Is the battery user-replaceable?</summary><p>No. <a href="{maker}">Nothing India</a> describes the back cover as user-removable, not the battery. Ask authorised service about battery replacement.</p></details>
<details><summary>Will CMF Phone 1 get Nothing OS 5.0?</summary><p>No. <a href="{SUPPORT}">Nothing’s software notice</a> says it reached the end of major software support. This is not a statement that security patches ended on the same date.</p></details>
<details><summary>Can I keep two SIMs and use a card together?</summary><p>The <a href="{croma8}">reviewed India version</a> lists a hybrid tray: the card uses the second SIM position.</p></details></div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare the POCO M7 Pro if main-camera OIS matters more than the changeable cover, or the realme P1 if you want a Full HD+ AMOLED screen and a documented India box adapter. Compare matching condition, warranty and delivered price.</p>
<div class="cmf-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}poco-m7-pro-5g/">POCO M7 Pro 5G</a></th><th scope="col"><a href="{hub}realme-p1-5g/">realme P1 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check Croma variant listings</a></td><td><a href="{hub}poco-m7-pro-5g/#india-price-availability">Check retailer options</a></td><td><a href="{hub}realme-p1-5g/#india-price-availability">Check retailer options</a></td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 7300 5G</td><td>Dimensity 7025-Ultra</td><td>Dimensity 7050</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main · 16 MP front</td><td>50 MP main with OIS · 20 MP front</td><td>50 MP main · 16 MP front</td></tr>
<tr><th scope="row">Battery</th><td>5,000 mAh</td><td>5,110 mAh</td><td>5,000 mAh</td></tr></tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

"""Price-first buyer layout for the existing Samsung Galaxy M35 5G India audit."""
from html import escape

TITLE = "Samsung Galaxy M35 5G price in India: variants and charger"
META = "Compare Galaxy M35 5G India variants, the dated Thunder Grey listing, 6,000 mAh battery and separate 25 W wall charger."
M36 = "https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m36-5g-velvet-black-128gb-sm-m366bzkbins/"


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    if model["exact_variant"] != "6/128 Thunder Grey SM-M356BZABINS":
        raise ValueError("Galaxy M35 5G price evidence must match the Thunder Grey 6/128 GB India variant")
    amount = model["observed_inr"]
    date = escape(checked)
    flip = escape(model["listing"])
    maker = escape(model["manufacturer"])
    launch = escape(model["launch_source"])
    name = escape(model["name"])
    return f"""
<style>
.u15 .m35-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .m35-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .m35-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #bank-offers .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .m35-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
<p>The <time datetime="{date}">{date} (IST)</time> Flipkart check recorded ₹{amount:,} for Thunder Grey, 6 GB / 128 GB. That was above ₹15,000. It was a listing observation, not today's price or a checkout quote.</p></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="m35-scroll" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>India variants and dated listing evidence</caption>
<thead><tr><th scope="col">Variant</th><th scope="col">Flipkart price</th><th scope="col">Amazon price</th></tr></thead>
<tbody><tr><th scope="row">6 GB + 128 GB · Thunder Grey<br>SM-M356BZABINS</th><td><a href="{flip}">₹{amount:,}</a> · {date} IST (older reference)</td><td>No exact price verified</td></tr>
<tr><th scope="row">8 GB + 128 GB</th><td>No exact price verified</td><td>No exact price verified</td></tr>
<tr><th scope="row">8 GB + 256 GB</th><td>No exact price verified</td><td>No exact price verified</td></tr></tbody></table></div>
<p id="buyer-variants">Choose 256 GB for extra space for offline videos, or compare both 128 GB variants if you only need more physical RAM. The dated listing was from TWO SHADES OF BLACK on Flipkart. No checkout PIN was verified. Check current stock and delivery before ordering.</p>
<details><summary>Historical launch prices</summary><p><a href="{launch}">India launch {escape(model["launch_date"])}</a> · first sale {escape(model["sale_date"])}. Historical launch price: {escape(model["historical_launch_price"])} Those launch discounts are not current offers.</p></details></section>
<section id="bank-offers"><h2>Lowest price with bank offers and coupons</h2>
<p>No current instant bank discount or coupon is verified for this SKU. Set your PIN to check the delivered price, and count a compatible wall charger only if you need to buy one.</p>
<p><a class="compare-button" href="{flip}">Check latest price on Flipkart: Thunder Grey 6/128 GB</a></p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="m35-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want 6,000 mAh typical capacity without giving up a Full HD+ 120 Hz Super AMOLED screen. Capacity is not measured runtime.</li>
<li>You want optical stabilization on the main camera to help reduce the effect of hand shake.</li>
<li>You want microSD storage and only need one SIM when a memory card is fitted.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>You want a lighter phone. The reviewed M35 weighs 222 g, 25 g more than the reviewed M36 at 197 g.</li><li>You need a 25 W wall charger in the pack or a verified IP rating for the phone.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.6-inch Full HD+ Super AMOLED, 2340 × 1080, up to 120 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>Samsung Exynos 1380.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main with OIS, 8 MP ultrawide, 2 MP macro; 13 MP front. Rear video up to 4K at 30 fps.</td></tr>
<tr><th scope="row">Battery and charging</th><td>6,000 mAh typical; up to 25 W wired.</td></tr>
<tr><th scope="row">5G bands and OS</th><td><a href="{maker}">Samsung India 6/128 GB:</a> n1/n3/n5/n7/n8/n20/n28/n38/n40/n41/n66/n77/n78. Android 14 / One UI at launch.</td></tr>
<tr><th scope="row">In the box</th><td><a href="{maker}">Samsung India</a> says the 25 W wall adapter is sold separately. Other contents of the reviewed seller pack were not verified.</td></tr></tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<p>The headline uses typical battery capacity. Manufacturer material uses different minimum-capacity figures; the existing evidence row above is retained as recorded, not used for a runtime or minimum-capacity claim.</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}</ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Match the RAM, storage, colour and model code. Check whether the unit is sealed and covered by the seller’s return policy and Samsung India warranty. <a href="{hub}#budget-cost">Calculate the final total</a> with delivery and any charger you actually need.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Does the Galaxy M35 5G include a 25 W charger?</summary><p>No in-box 25 W wall charger is listed by <a href="{maker}">Samsung India</a>; Samsung says it is sold separately. A retailer bundle is a separate offer.</p></details>
<details><summary>Can I use two SIMs and a microSD card together?</summary><p>No on this India model. The card fits in the <a href="{maker}">hybrid tray</a> position used by SIM 2.</p></details>
<details><summary>How long did Samsung promise updates?</summary><p><a href="{launch}">Samsung’s India launch announcement</a> states four OS generations and five years of security updates. That is not five years from your purchase date.</p></details></div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare the <a href="{M36}">197 g Galaxy M36 5G</a> if the M35’s weight matters more than the larger listed battery. Check POCO M7 Pro 5G if staying near ₹15,000 matters most. These are dated references, not confirmed delivered prices.</p>
<div class="m35-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}samsung-galaxy-m36-5g/">Samsung Galaxy M36 5G</a></th><th scope="col"><a href="{hub}poco-m7-pro-5g/">POCO M7 Pro 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td>See dated reference above</td><td>See dated price on its page</td><td>₹14,999 (6/128 GB, 12 Dec 2026)</td></tr>
<tr><th scope="row">Processor</th><td>Exynos 1380</td><td>Exynos 1380</td><td>Dimensity 7025-Ultra</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main with OIS · 13 MP front</td><td>50 MP main with OIS · 13 MP front</td><td>50 MP main with OIS · 20 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh typical</td><td>5,000 mAh typical</td><td>5,110 mAh</td></tr></tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

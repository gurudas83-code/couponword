"""Buyer flow for the existing India iQOO Z10x 5G audit route."""
from datetime import date
from html import escape

TITLE = "iQOO Z10x 5G price in India: 128 GB vs 256 GB variants"
META = "Compare iQOO Z10x 5G India variants, dated listing prices, 6,500 mAh battery, 44 W charging and which storage option to choose."


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    maker = escape(model["manufacturer"], quote=True)
    mapping = "https://shop.iqoo.com/in/product/2062?skuId="
    flip = escape(model["secondary_listing"], quote=True)
    name = escape(model["name"])
    day = date.fromisoformat(checked)
    market_date = f"{day.day} {day:%b %Y} IST"
    return f"""
<style>
.u15 .z10x-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .z10x-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .z10x-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #prices .z10x-actions{{display:flex;flex-wrap:wrap;gap:.3rem .55rem}}
.u15 #prices .z10x-actions a{{display:inline-flex;align-items:center;min-height:44px}}
.u15 .z10x-history > summary{{cursor:pointer;padding:.55rem 0}}
.u15 .z10x-history > summary::marker{{font-size:0}}
@media print{{.u15 .z10x-scroll{{overflow:visible}}.u15 #buyer-comparison table{{min-width:0}}.u15 .z10x-history::details-content{{content-visibility:visible}}}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .z10x-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
<p>Choose between 128 GB and 256 GB. Both 8 GB RAM versions have the same RAM, so compare their prices to see what the extra storage costs.</p></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="prices"><h2>{name} price and India variants</h2>
<div id="india-price-availability" class="z10x-scroll" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>Dated India listing references, not current checkout prices</caption>
<thead><tr><th scope="col">RAM and storage</th><th scope="col">Recorded price and listing</th></tr></thead>
<tbody>
<tr><th scope="row">6 GB + 128 GB</th><td>
<p><strong>Flipkart:</strong> ₹14,000 · Titanium · out of stock when checked<br><strong>iQOO Store:</strong> ₹{model["observed_inr"]:,} · Ultramarine (MRP ₹17,499)<br><time datetime="{checked}">{market_date}</time> · both records</p>
<div class="z10x-actions"><a href="{flip}">Check Flipkart · Titanium</a><a href="{mapping}8367">Check iQOO Store · Ultramarine</a></div></td></tr>
<tr><th scope="row">8 GB + 128 GB</th><td><div class="z10x-actions"><a href="{mapping}8370">Check iQOO Store · Titanium</a></div></td></tr>
<tr><th scope="row">8 GB + 256 GB</th><td><div class="z10x-actions"><a href="{mapping}8372">Check iQOO Store · Titanium</a></div></td></tr></tbody></table></div>
<p id="buyer-variants">No dated price was verified for either 8 GB variant, and no exact Amazon price was verified. The iQOO Store’s exchange notice does not confirm stock.</p>
<details class="z10x-history"><summary>★ Historical India launch prices: {escape(model["historical_launch_price"])}</summary>
<p>These are launch prices, not today’s offers. India launch: <time datetime="{escape(model["launch_date"])}">11 Apr 2025</time> · first sale: <time datetime="{escape(model["sale_date"])}">22 Apr 2025</time>. <a href="#india-price-availability">Check retailer listings</a>.</p></details></section>
<section id="bank-offers"><h2>Bank offers and coupons</h2>
<p>No current card discount, coupon or checkout total for a delivery PIN was verified. Count a discount only if it appears in your order summary. Exchange is separate.</p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="z10x-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want a 6,500 mAh typical battery and a Full HD+ LCD for reading or watching videos. Capacity isn't measured runtime.</li>
<li>You record video or download a lot and want an 8 GB + 256 GB option.</li>
<li>You want up to 44 W wired charging with compatible equipment.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>You need AMOLED; the Z10x uses an LCD.</li><li>You have a hard ₹15,000 limit and the exact in-stock offer is still above it.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.72-inch Full HD+ LCD, 2408 × 1080, up to 120 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Dimensity 7300.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP autofocus main + 2 MP bokeh; 8 MP front. iQOO advertises rear 4K video.</td></tr>
<tr><th scope="row">Battery and charging</th><td>6,500 mAh typical; up to 44 W wired.</td></tr>
<tr><th scope="row">5G bands and OS</th><td><a href="{maker}">iQOO India</a>: SA n1/n3/n5/n8/n28B/n40/n77/n78; NSA n1/n3/n40/n77/n78. Funtouch OS 15 based on Android 15 at launch.</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td>Charger and accessory contents were not confirmed for the reviewed exact India packs. 44 W is handset charging support, not a confirmed adapter rating. IP64 covers dust and splashes in lab tests, not immersion.</td></tr>
</tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
<p>Technical rows link to the applicable India model or listing. Manufacturer claims are not independent tests.</p>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<ul>{''.join('<li>' + link + '</li>' for link in sources if link)}<li><a href="https://www.iqoo.com/in/products/z10x">iQOO India features and charging</a></li><li><a href="https://www.iqoo.com/in/products/param/z9x_5g">iQOO India Z9x 5G specifications</a></li></ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a> · <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP ratings mean</a>.</p></details>
<p id="before-you-pay">Check that the listing says Z10x, not Z10 or Z10 Lite. Match storage, condition, seller and delivery PIN, then <a href="{hub}#budget-cost">calculate the total</a>.</p>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>When is 256 GB worth paying for?</summary><p>Compare the two 8 GB RAM variants so you are only paying extra for storage. If you keep 4K recordings or offline downloads, check how much space they use on your current phone first. Otherwise, 128 GB may be enough.</p></details>
<details><summary>Is the ₹14,000 Flipkart price a buyable offer?</summary><p>Not in the dated check: the 6/128 GB Titanium listing was out of stock. Check the exact listing with your PIN before ordering.</p></details></div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>The Z9x 5G weighs 199 g, versus 204 g on the Z10x. Compare the Z10 Lite if a lower budget matters more than extra storage or faster charging. Battery capacity isn't runtime.</p>
<div class="z10x-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}iqoo-z9x-5g/">iQOO Z9x 5G</a></th><th scope="col"><a href="{hub}iqoo-z10-lite-5g/">iQOO Z10 Lite 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check retailer listings</a></td><td><a href="{hub}iqoo-z9x-5g/#india-price-availability">Check listings and condition</a></td><td><a href="{hub}iqoo-z10-lite-5g/#india-price-availability">Check retailer listings</a></td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 7300</td><td>Snapdragon 6 Gen 1</td><td>Dimensity 6300</td></tr>
<tr><th scope="row">Camera</th><td>50 + 2 MP rear · 8 MP front</td><td>50 + 2 MP rear · 8 MP front</td><td>50 + 2 MP rear · 5 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,500 mAh typical</td><td>6,000 mAh typical</td><td>6,000 mAh typical</td></tr></tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

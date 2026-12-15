"""Buyer flow for the existing India iQOO Z10x 5G audit route."""
from html import escape

TITLE = "iQOO Z10x 5G price in India: 128 GB vs 256 GB variants"
META = "Compare iQOO Z10x 5G India variants, dated listing prices, 6,500 mAh battery, 44 W charging and which storage option to choose."


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    maker = escape(model["manufacturer"], quote=True)
    mapping = "https://shop.iqoo.com/in/product/2062?skuId="
    flip = escape(model["secondary_listing"], quote=True)
    name = escape(model["name"])
    return f"""
<style>
.u15 .z10x-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .z10x-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .z10x-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #bank-offers .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .z10x-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
<p>The dated 6 GB / 128 GB iQOO Store price was above ₹15,000. The lower Flipkart reference was out of stock when checked. Check the exact listing before counting this phone as under budget.</p></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="prices"><h2>{name} price and India variants</h2>
<div class="z10x-scroll" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>Dated India listing references, not current checkout prices</caption>
<thead><tr><th scope="col">Variant</th><th scope="col">Flipkart price</th><th scope="col">Amazon price</th></tr></thead>
<tbody>
<tr><th scope="row">6 GB + 128 GB</th><td><a href="{flip}">₹14,000 · Titanium</a><br><time datetime="{checked}">{checked}</time> IST · out of stock when checked</td><td>No exact price verified</td></tr>
<tr><th scope="row">8 GB + 128 GB</th><td>No exact price verified</td><td>No exact price verified</td></tr>
<tr><th scope="row">8 GB + 256 GB</th><td>No exact price verified</td><td>No exact price verified</td></tr></tbody></table></div>
<p id="buyer-variants"><strong>iQOO Store:</strong> <a href="{mapping}8367">6/128 GB Ultramarine · ₹{model["observed_inr"]:,} on <time datetime="{checked}">{checked}</time> IST</a>.
For the same Titanium colour, compare <a href="{mapping}8370">8/128 GB</a> and <a href="{mapping}8372">8/256 GB</a> to see what the extra storage costs. Their prices were not verified in this review.</p>
<details><summary>Historical launch and listing notes</summary>
<p>{escape(model["listing_notes"])} The observations are not checkout quotes; No checkout PIN was verified.</p>
<p>India launch: {escape(model["launch_date"])} · first sale: {escape(model["sale_date"])} · Historical launch prices: {escape(model["historical_launch_price"])}.</p></details></section>
<section id="bank-offers"><h2>Lowest price with bank offers and coupons</h2>
<p>No current instant bank discount or coupon is verified for these exact variants. Compare the base price and final total; don't count exchange as a discount everyone gets.</p>
<p><a class="compare-button" href="{flip}">Check latest price on Flipkart (Titanium 6/128 GB)</a> · <a href="{mapping}8367">Check the exact iQOO Store variant</a></p></section>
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
<tbody><tr><th scope="row">Price</th><td>See dated listings above</td><td>Check exact condition and listing</td><td>See dated price on its page</td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 7300</td><td>Snapdragon 6 Gen 1</td><td>Dimensity 6300</td></tr>
<tr><th scope="row">Camera</th><td>50 + 2 MP rear · 8 MP front</td><td>50 + 2 MP rear · 8 MP front</td><td>50 + 2 MP rear · 5 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,500 mAh typical</td><td>6,000 mAh typical</td><td>6,000 mAh typical</td></tr></tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

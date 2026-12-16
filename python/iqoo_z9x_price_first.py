"""Price-first presentation for the existing India iQOO Z9x 5G audit."""
from datetime import date
from html import escape

TITLE = "iQOO Z9x 5G price in India: 128 GB variants and 44 W charger"
META = "Compare India iQOO Z9x 5G RAM variants, dated prices, the standard 44 W charger and alternatives. Check exact condition before buying."
PACK = "https://www.iqoo.com/in/product/productSpecification?id=45"


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    if model["exact_variant"] != "4/128 Storm Grey":
        raise ValueError("Z9x price evidence requires the reviewed Storm Grey 4/128 GB India variant")
    checked_date = date.fromisoformat(checked)
    market_date = f"{checked_date.day} {checked_date:%b %Y} IST"
    amount = model["observed_inr"]
    store = escape(model["listing"])
    flip = escape(model["secondary_listing"])
    name = escape(model["name"])
    return f"""
<style>
.u15 .z9x-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .z9x-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .z9x-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #india-price-availability .z9x-link{{display:inline-flex;align-items:center;min-height:44px}}
.u15 .z9x-history > summary{{cursor:pointer;padding:.55rem 0}}
.u15 .z9x-history > summary::marker{{font-size:0}}
@media print{{.u15 .z9x-scroll{{overflow:visible}}.u15 #buyer-comparison table{{min-width:0}}.u15 .z9x-history::details-content{{content-visibility:visible}}}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .z9x-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
<p>All three India RAM options come with 128 GB internal storage. Compare the price of extra RAM only after checking that both listings are for phones in the same condition.</p></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="z9x-scroll" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>India listing records from <time datetime="{checked_date}">{market_date}</time>, not current offers</caption>
<thead><tr><th scope="col">RAM and storage</th><th scope="col">Recorded price and listing</th></tr></thead>
<tbody>
<tr><th scope="row">4 GB + 128 GB</th><td><strong>iQOO Store:</strong> ₹{amount:,} · Storm Grey 4/128 GB<br><a class="z9x-link" href="{store}">Check iQOO Store · Storm Grey</a></td></tr>
<tr><th scope="row">6 GB + 128 GB</th><td><strong>Flipkart:</strong> ₹11,999 · Tornado Green · out of stock in the dated check<br><a class="z9x-link" href="{flip}">Check Flipkart · confirm selected variant</a></td></tr>
<tr><th scope="row">8 GB + 128 GB</th><td><a class="z9x-link" href="https://shop.iqoo.com/in/product/2045?skuId=8275">Check iQOO Store · Storm Grey</a></td></tr>
</tbody></table></div>
<p id="buyer-variants">No price was verified for the 8 GB variant or on Amazon. Match the RAM and colour in the seller’s selector to the listing title.</p>
<p><strong>Refurbished is separate:</strong> <a href="https://shop.iqoo.com/in/product/2055">iQOO Store lists a refurbished Storm Grey 6/128 GB pack without accessories</a>. Check its warranty and what is included before comparing it with a new unit.</p>
<details class="z9x-history"><summary>★ Historical launch prices</summary><p>India launch: <time datetime="{escape(model["launch_date"])}">16 May 2024</time> · first sale: <time datetime="{escape(model["sale_date"])}">21 May 2024</time>. {escape(model["historical_launch_price"])} These prices and introductory offers are not current quotes. <a href="#india-price-availability">Check retailer listings</a>.</p></details></section>
<section id="bank-offers"><h2>Bank offers and coupons</h2>
<p>No checkout PIN was verified. Confirm any card discount or coupon in the order summary before counting it.</p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="z9x-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want a 6,000 mAh typical battery and a standard 44 W charger without stepping above roughly 200 g. iQOO lists 199 g; capacity is not measured runtime.</li>
<li>You want a Full HD+ LCD and stereo speakers for videos.</li>
<li>128 GB is enough, or you can spare the second SIM position for microSD.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>You need AMOLED, or you want two SIMs and a memory card inserted at once.</li><li>You're paying close to the price of a newer phone in the same condition, or you need more than 128 GB of internal storage.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.72-inch Full HD+ LCD, 2408 × 1080, up to 120 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>Qualcomm Snapdragon 6 Gen 1.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main + 2 MP bokeh; 8 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>6,000 mAh typical, 5,870 mAh minimum; up to 44 W wired.</td></tr>
<tr><th scope="row">5G bands and OS</th><td><a href="{PACK}">iQOO India</a>: n1/n3/n5/n8/n28B/n40/n77 (3300–3800 MHz)/n78. Funtouch OS 14 based on Android 14 at launch.</td></tr>
<tr><th scope="row">In the box</th><td><a href="{PACK}">iQOO India</a> lists a standard vivo charger supporting up to 44 W. Other exact seller pack contents were not verified.</td></tr></tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<p>Manufacturer claims are not independent tests. Retailer observations, launch offers and checkout prices are separate.</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}</ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Match Z9x rather than Z9 or Z10x, confirm RAM, colour, warranty and whether the unit is new or refurbished. Check delivery charges and <a href="{hub}#budget-cost">calculate the final total</a>.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Do I need to buy a 44 W charger separately?</summary><p><a href="{PACK}">iQOO India</a> documents a standard charger capable of up to 44 W for the Z9x 5G. Check the exact seller pack, particularly if the device is refurbished or used.</p></details>
<details><summary>Can I use two SIMs and a microSD card at once?</summary><p>No. <a href="{PACK}">iQOO India</a> lists one dedicated nano-SIM position and one hybrid position shared by the second SIM and memory card.</p></details>
<details><summary>Which RAM variant has 256 GB?</summary><p>None in the <a href="{PACK}">listed India Z9x range</a>. If you need 256 GB inside the phone, compare the Z10x instead.</p></details></div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare Z10x if you want 256 GB or a listed 6,500 mAh battery. Z10 Lite also lists 6,000 mAh, but charges at up to 15 W and has an HD+ display. Check prices in the same condition before choosing.</p>
<div class="z9x-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}iqoo-z10x-5g/">iQOO Z10x 5G</a></th><th scope="col"><a href="{hub}iqoo-z10-lite-5g/">iQOO Z10 Lite 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check listings and condition</a></td><td><a href="{hub}iqoo-z10x-5g/#india-price-availability">Check retailer listings</a></td><td><a href="{hub}iqoo-z10-lite-5g/#india-price-availability">Check retailer listings</a></td></tr>
<tr><th scope="row">Processor</th><td>Snapdragon 6 Gen 1</td><td>Dimensity 7300</td><td>Dimensity 6300</td></tr>
<tr><th scope="row">Camera</th><td>50 + 2 MP rear · 8 MP front</td><td>50 + 2 MP rear · 8 MP front</td><td>50 + 2 MP rear · 5 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh typical</td><td>6,500 mAh typical</td><td>6,000 mAh typical</td></tr></tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

"""Price-first layout for individually reviewed existing budget phone pages."""
from html import escape

SHARK = "lava-shark-2-5g"
SHARK_TITLE = "Lava Shark 2 5G price in India: variants and where to check"
SHARK_META = (
    "Compare Lava Shark 2 5G India variants, check exact Flipkart and Amazon listings, "
    "and see the 10 W box charger, key specs and two alternatives."
)
FLIPKART = "https://1.www.flipkart.com/lava-shark2-5g-sonar-gold-64-gb/p/itm79ae91cbd2170?ov_redirect=true"
UNISOC = "https://www.unisoc.com/en/product/SmartPhoneUS/T8200"


def shark_detail(model, checked, hub, compare, artwork_caption):
    """Render the audited Shark route only; do not infer price, stock or pack parity."""
    name = escape(model["name"])
    source = escape(model["source"], quote=True)
    _, _, _, _, amazon = next(row for row in model["offers"] if row[0] == "Amazon India")
    amazon = escape(amazon, quote=True)
    poorvika = [row for row in model["offers"] if row[0].startswith("Poorvika")]
    history = (
        f'<a href="{escape(row[4], quote=True)}">{escape(row[1])} at Poorvika</a>: '
        f'₹{row[2]:,} effective online listing, out of stock' for row in poorvika
    )
    old_quotes = "; ".join(history)
    return f"""
<style>
.u15 .price-first-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .price-first-table table{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .price-first-table table{{min-width:34rem}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.42rem}}}}
.u15 .price-first-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 .price-first-actions{{display:flex;flex-wrap:wrap;gap:.55rem}}
.u15 .price-first-actions a{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 .price-first-legal{{font-size:.88rem}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / {name}</nav>
<header class="review-hero"><div><h1>{name} price in India: Flipkart and Amazon listings</h1>
<p>No current purchase price or instant card discount is confirmed for the exact India variants reviewed. Match the storage before you compare: the listings below are 4 GB / 64 GB and 4 GB / 128 GB.</p></div>
<figure><img src="/assets/phone-illustrations/india-budget-audit-3d.webp" width="640" height="480" decoding="async" alt="Generic 3D smartphone illustration"></figure></header>
<section class="review-box" id="prices"><h2>{name} price and India variants</h2>
<div class="price-first-table" tabindex="0" role="region" aria-label="Flipkart and Amazon variant price table">
<table><caption>Retailer listing price check</caption><thead><tr><th scope="col">Variant</th><th scope="col">Flipkart price</th><th scope="col">Amazon price</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 64 GB</th><td>Sonar Gold listing; check current price</td><td>No matching listing checked</td></tr>
<tr><th scope="row">4 GB + 128 GB</th><td>No matching listing checked</td><td>Arya Blue listing; check current price</td></tr></tbody></table></div>
<p>Confirm the seller, stock and delivery to your PIN on the exact listing. The 64 GB model launched at ₹11,999; that is not a current sale price.</p>
<details><summary>Earlier Poorvika listings ({escape(checked)} IST)</summary><p>{old_quotes}. These were not standard checkout prices.</p></details></section>
<section class="review-box" id="bank-offers"><h2>Lowest price with bank offers and coupons</h2>
<p>No instant card discount or coupon is confirmed for these listings. Compare the base price at each retailer; subtract a discount only once it applies to your card and variant at checkout.</p>
<div class="price-first-actions"><a class="compare-button" rel="sponsored nofollow noopener" href="{escape(FLIPKART, quote=True)}">Check latest price on Flipkart (4/64 GB)</a>
<a class="compare-button" rel="sponsored nofollow noopener" href="{amazon}">Check latest price on Amazon (4/128 GB)</a></div>
<p><a href="{hub}#budget-cost">Calculate the amount you actually pay</a></p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul><li><strong>Useful for:</strong> Everyday apps on 5G if you want a listed 6,000 mAh battery.</li>
<li>You like a large 6.75-inch screen for messages and browsing.</li><li>A USB-C cable and a basic charger in the launch pack are enough for you.</li></ul></article>
<article><h3>Skip if</h3><ul><li>You want a sharper Full HD+ screen. The launch display is HD+.</li>
<li>You download many files and can find only the 64 GB pack. The 128 GB retailer pack is a separate listing.</li></ul></article></div>
<p>Check the full model name. Shark 2 4G and Shark 2 Pro 5G are different phones.</p></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India launch pack specifications</caption><tbody>
<tr><th scope="row">Display</th><td>6.75-inch HD+, up to 120 Hz in the launch release. Exact pixel count and panel type are not stated there. The reviewed Amazon 128 GB listing title says 90 Hz; confirm that pack's screen before buying.</td></tr>
<tr><th scope="row">Processor</th><td>6 nm octa-core UNISOC T8200. <a href="{UNISOC}">UNISOC: Arm Mali-G57 MC2 @ 850 MHz</a></td></tr>
<tr><th scope="row">Camera</th><td>13 MP rear and 5 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>6,000 mAh listed; up to 18 W wired input. Capacity is not a runtime test.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>Lava's launch release says it covers major Indian 5G bands but gives no exact count or list. Android 16 at launch.</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td>10 W wall adapter, USB-C cable and protective cover in the India 4 GB / 64 GB launch pack. Confirm the exact retailer pack. IP64 covers dust and splashes, not immersion.</td></tr>
</tbody></table>
<p id="sources"><a href="{source}">Lava launch release (published copy)</a> · <a href="{compare}#compare-{SHARK}">Full India specs and sources</a></p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Two alternatives with earlier references below ₹15,000. Prices are dated, not today’s checkout offers. Camera numbers and battery capacity are not tests of quality or runtime.</p>
<div class="price-first-table" tabindex="0" role="region" aria-label="Shark 2 5G comparison with two alternatives"><table>
<caption>Shark 2 5G, Moto G45 5G and iQOO Z10 Lite 5G</caption>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col">Moto G45 5G</th><th scope="col">iQOO Z10 Lite 5G</th></tr></thead><tbody>
<tr><th scope="row">Price</th><td>No purchase price confirmed</td><td>₹11,999 on Flipkart · 8/128 GB, Brilliant Green · 12 Dec 2026</td><td>₹10,813 market reference · 5 Dec 2026</td></tr>
<tr><th scope="row">Processor</th><td>UNISOC T8200</td><td>Snapdragon 6s Gen 3</td><td>Dimensity 6300</td></tr>
<tr><th scope="row">Camera</th><td>13 MP rear · 5 MP front</td><td>50 MP main + 2 MP macro · 16 MP front</td><td>50 MP main + 2 MP bokeh · 5 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh listed</td><td>5,000 mAh</td><td>6,000 mAh typical</td></tr>
</tbody></table></div>
<p>Compare: <a href="{hub}moto-g45-5g/">Moto G45 5G</a> · <a href="{hub}iqoo-z10-lite-5g/">iQOO Z10 Lite 5G</a></p></section>
<footer class="price-first-legal"><p>{escape(artwork_caption)}.</p><p>As an Amazon Associate I earn from qualifying purchases.</p></footer>"""

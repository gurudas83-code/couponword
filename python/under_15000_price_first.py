"""Price-first layout for individually reviewed existing budget phone pages."""
from html import escape
from datetime import date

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
.u15 #prices .shark-price-link{{display:inline-flex;align-items:center;min-height:44px}}
.u15 .shark-history > summary{{cursor:pointer;padding:.55rem 0}}
.u15 .shark-history > summary::marker{{font-size:0}}
.u15 .shark-history > summary:focus-visible{{outline:2px solid currentColor;outline-offset:3px}}
@media print{{.u15 .shark-history::details-content{{content-visibility:visible}}.u15 #buyer-comparison .price-first-table table{{min-width:0}}}}
.u15 .price-first-legal{{font-size:.88rem}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / {name}</nav>
<section class="review-hero" aria-labelledby="shark-title"><div><h1 id="shark-title">{name} price in India: Flipkart and Amazon listings</h1>
<p>Compare the 64 GB and 128 GB variants before ordering. Both reviewed listings identify 4 GB of RAM.</p></div>
<figure><img src="/assets/phone-illustrations/india-budget-audit-3d.webp" width="640" height="480" decoding="async" alt="Generic 3D smartphone illustration"></figure></section>
<section class="review-box" id="prices"><h2>{name} price and India variants</h2>
<div class="price-first-table" tabindex="0" role="region" aria-label="Flipkart and Amazon variant price table">
<table><caption>Reviewed India listings</caption><thead><tr><th scope="col">Variant</th><th scope="col">Where to check the price</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 64 GB · Sonar Gold</th><td><a class="shark-price-link" rel="sponsored nofollow noopener" href="{escape(FLIPKART, quote=True)}">Check latest price on Flipkart (4/64 GB)</a></td></tr>
<tr><th scope="row">4 GB + 128 GB · Arya Blue</th><td><a class="shark-price-link" rel="sponsored nofollow noopener" href="{amazon}">Check latest price on Amazon (4/128 GB)</a></td></tr></tbody></table></div>
<p>No current purchase price or instant card discount is confirmed. Confirm the seller, stock and delivery to your PIN on the exact listing.</p>
<details id="shark-launch-price" class="shark-history"><summary>★ Historical launch price</summary><p><a href="{source}">Reported India launch</a>, <time datetime="2026-05-26">26 May 2026</time>: ₹11,999 for 4 GB / 64 GB. This is not a current sale price.</p></details>
<details class="shark-history"><summary>Earlier Poorvika listings ({escape(checked)} IST)</summary><p>{old_quotes}. These were not standard checkout prices.</p></details></section>
<section class="review-box" id="bank-offers"><h2>Bank offers and coupons</h2>
<p>Compare the base price at each retailer and count only the card discount or coupon that appears in your order summary.</p>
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
<p>Compare Moto G45 for a reviewed 128 GB pack or iQOO Z10 Lite for another phone with a listed 6,000 mAh battery. Camera numbers and battery capacity are not tests of quality or runtime.</p>
<div class="price-first-table" tabindex="0" role="region" aria-label="Shark 2 5G comparison with two alternatives"><table>
<caption>Shark 2 5G, Moto G45 5G and iQOO Z10 Lite 5G</caption>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col">Moto G45 5G</th><th scope="col">iQOO Z10 Lite 5G</th></tr></thead><tbody>
<tr><th scope="row">Price</th><td><a href="#prices">Check retailer prices</a></td><td><a href="{hub}moto-g45-5g/#india-price-availability">Check retailer prices</a></td><td><a href="{hub}iqoo-z10-lite-5g/#prices">Check retailer prices</a></td></tr>
<tr><th scope="row">Processor</th><td>UNISOC T8200</td><td>Snapdragon 6s Gen 3</td><td>Dimensity 6300</td></tr>
<tr><th scope="row">Camera</th><td>13 MP rear · 5 MP front</td><td>50 MP main + 2 MP macro · 16 MP front</td><td>50 MP main + 2 MP bokeh · 5 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh listed</td><td>5,000 mAh</td><td>6,000 mAh typical</td></tr>
</tbody></table></div>
<details class="shark-history"><summary>Earlier prices for these alternatives</summary><ul><li>Moto G45 5G: ₹11,999 on Flipkart · 8/128 GB, Brilliant Green · 12 Dec 2026.</li><li>iQOO Z10 Lite 5G: ₹10,813 market reference · 5 Dec 2026.</li></ul></details>
<p>Compare: <a href="{hub}moto-g45-5g/">Moto G45 5G</a> · <a href="{hub}iqoo-z10-lite-5g/">iQOO Z10 Lite 5G</a></p></section>
<footer class="price-first-legal"><p>{escape(artwork_caption)}.</p><p>As an Amazon Associate I earn from qualifying purchases.</p></footer>"""


KARBONN = "karbonn-rebel-4g"
KARBONN_TITLE = "Karbonn Rebel 4G price in India: 4/128 GB and alternatives"
KARBONN_META = (
    "Check the India Karbonn Rebel 4G 4 GB / 128 GB variant, 7,000 mAh battery, "
    "charger and two alternatives. No verified current price or card offer."
)


def karbonn_detail(model, hub, compare, artwork_caption):
    """Reader-facing layout for the reviewed Rebel 4G; campaign link is not a verified listing."""
    name = escape(model["name"])
    campaign = escape(model["manufacturer"], quote=True)
    review = escape(model["spec_sources"]["Chipset"], quote=True)
    return f"""
<style>
.u15 .price-first-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .price-first-table table{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .price-first-table table{{min-width:34rem}}
.u15 .price-first-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 .price-first-actions a{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 .price-first-legal{{font-size:.88rem}}
.u15 .rebel-history > summary{{cursor:pointer;padding:.55rem 0}}
.u15 .rebel-history > summary::marker{{font-size:0}}
.u15 .rebel-history > summary:focus-visible{{outline:2px solid currentColor;outline-offset:3px}}
@media print{{.u15 .rebel-history::details-content{{content-visibility:visible}} .u15 #buyer-comparison .price-first-table table{{min-width:0}}}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.42rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / {name}</nav>
<section class="review-hero" aria-labelledby="karbonn-title"><div><h1 id="karbonn-title">{name} price in India and variants</h1>
<p>This is the 4G-only Rebel, not the Rebel Pro.</p></div>
<figure><img src="/assets/phone-illustrations/india-budget-audit-3d.webp" width="640" height="480" decoding="async" alt="Generic 3D smartphone illustration"></figure></section>
<section class="review-box" id="prices"><h2>{name} price and India variants</h2>
<div class="price-first-table" tabindex="0" role="region" aria-label="Karbonn Rebel 4G variant and retailer options">
<table><caption>Reviewed India configuration</caption><thead><tr><th scope="col">Variant</th><th scope="col">Where to check the price</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 128 GB</th><td><div class="price-first-actions"><a class="compare-button" href="{campaign}">Check Amazon via Karbonn</a></div></td></tr></tbody></table></div>
<p>No verified current price or matching Flipkart listing. On Karbonn’s campaign page, use its Amazon India Buy Now link (ASIN B0HMRVGQLQ) and confirm the RAM and storage. Karbonn advertises up to 6 GB + 128 GB, but a separate 6 GB retail variant was not verified.</p>
<details class="rebel-history" id="rebel-launch-price"><summary>★ Historical launch price</summary><p>₹11,999 for 4 GB / 128 GB, reported around launch by the <a href="{review}">India review</a>. This is not a current price.</p></details></section>
<section class="review-box" id="bank-offers"><h2>Bank offers and coupons</h2>
<p>No instant card discount or coupon was verified. Confirm the seller warranty and any discount in checkout; no delivery PIN was verified.</p>
<p><a href="{hub}#budget-cost">Calculate the amount you actually pay</a></p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul><li><strong>Useful for:</strong> Calls and everyday apps if you want a listed 7,000 mAh battery and 4G is enough.</li>
<li>You want 128 GB of storage to start with.</li><li>You use wired headphones and want a 3.5 mm jack.</li></ul></article>
<article><h3>Skip if</h3><ul><li><strong>4G only. Skip it if you need 5G.</strong></li><li>You prefer a sharper Full HD+ screen or a lighter phone. The reviewed Rebel is HD+ and 215 g.</li></ul></article></div>
<p><strong>One India review:</strong> 18.4 hours in PCMark (100% to 20%) and over two hours to charge from 20% to 100%. That is one <a href="{review}">91mobiles test</a>, not a runtime or charging guarantee.</p></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>Reviewed India handset and Karbonn's published figures</caption><tbody>
<tr><th scope="row">Display</th><td>6.75-inch HD+ IPS LCD, 90 Hz on the reviewed unit.</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Helio G81 on the reviewed unit.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main + 0.8 MP auxiliary; 5 MP front on the reviewed unit.</td></tr>
<tr><th scope="row">Battery and charging</th><td>7,000 mAh listed; up to 18 W charging. Karbonn does not specify typical versus minimum capacity.</td></tr>
<tr><th scope="row">Network and OS</th><td>4G only; exact LTE bands not verified. Android 16 at launch.</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td>Karbonn lists an included charger alongside 18 W charging. Verify the exact pack for the cable and case. Karbonn lists IP64 for dust and splashes, not immersion.</td></tr>
</tbody></table>
<p id="sources"><a href="{campaign}">Karbonn's published specs and box claims</a> · <a href="{review}">India hands-on review</a> · <a href="{compare}#compare-{KARBONN}">Full India specifications and sources</a></p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare the Smart 20 if 4G is enough, or the Moto G45 if you want 5G.</p>
<div class="price-first-table" tabindex="0" role="region" aria-label="Karbonn Rebel 4G compared with two alternatives"><table>
<caption>Rebel 4G, Infinix Smart 20 4G and Moto G45 5G</caption>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col">Infinix Smart 20 4G</th><th scope="col">Moto G45 5G</th></tr></thead><tbody>
<tr><th scope="row">Price</th><td><a href="#prices">Check retailer options</a></td><td><a href="{hub}infinix-smart-20-4g/#prices">Check Infinix Store and retailer options</a></td><td><a href="{hub}moto-g45-5g/#india-price-availability">Check retailer options</a></td></tr>
<tr><th scope="row">Processor</th><td>Helio G81</td><td>Helio G81 Ultimate</td><td>Snapdragon 6s Gen 3</td></tr>
<tr><th scope="row">Camera</th><td>50 MP + 0.8 MP rear · 5 MP front</td><td>8 MP rear · 8 MP front</td><td>50 MP + 2 MP macro · 16 MP front</td></tr>
<tr><th scope="row">Battery</th><td>7,000 mAh listed</td><td>5,200 mAh typical</td><td>5,000 mAh</td></tr>
</tbody></table></div>
<details class="rebel-history"><summary>Earlier prices for these alternatives</summary><ul><li>Infinix Smart 20 4G: ₹12,999 on Infinix India · 4/64 GB, Sunlike Orange · 12 Dec 2026 · out of stock at check.</li><li>Moto G45 5G: ₹11,999 on Flipkart · 8/128 GB, Brilliant Green · 12 Dec 2026.</li></ul></details>
<p>Compare: <a href="{hub}infinix-smart-20-4g/">Infinix Smart 20 4G</a> · <a href="{hub}moto-g45-5g/">Moto G45 5G</a></p></section>
<footer class="price-first-legal"><p>{escape(artwork_caption)}.</p></footer>"""


C85 = "poco-c85-5g"
C85_TITLE = "POCO C85 5G price in India: compare 128 GB variants"
C85_META = (
    "Compare India's POCO C85 5G variants, dated prices and the 33 W pack. "
    "See the 10 W reverse charging limit and two lower-priced alternatives."
)


def c85_detail(model, hub, compare, artwork_caption):
    """Scoped C85 5G layout; the observed price is not PIN-confirmed checkout."""
    name = escape(model["name"])
    maker = "https://www.poco.in/product-details/C85"
    f4 = "https://www.flipkart.com/poco-c85-5g-power-black-128-gb/p/itm1f62dee4df0ad"
    f6 = "https://www.flipkart.com/poco-c85-5g-power-black-128-gb/p/itm2003fa46382ff"
    f8 = "https://www.flipkart.com/poco-c85-5g-power-black-128-gb/p/itm6d362ee1eec68"
    reliance = "https://www.reliancedigital.in/product/poco-c85-5g-128-gb-6-gb-ram-black-mobile-phone-mj70to-9690586"
    return f"""
<style>
.u15 .price-first-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .price-first-table table{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .price-first-table table{{min-width:34rem}}
.u15 .price-first-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #india-price-availability a{{display:inline-flex;align-items:center;min-height:44px}}
.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .price-first-legal{{font-size:.88rem}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.42rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / {name}</nav>
<section class="review-hero" aria-labelledby="c85-title"><div><h1 id="c85-title">{name} price in India: variant and budget check</h1>
<p>All three Power Black options have 128 GB of storage. Pick the RAM you need, then check the delivered price for your PIN.</p></div>
<figure><img src="/assets/phone-illustrations/india-budget-audit-3d.webp" width="640" height="480" decoding="async" alt="Generic 3D smartphone illustration"></figure></section>
<section class="review-box" id="prices"><h2>{name} price and India variants</h2>
<div class="price-first-table" tabindex="0" role="region" id="india-price-availability" aria-label="Exact POCO C85 5G India retailer listings">
<table><caption>Open the exact India variant</caption><thead><tr><th scope="col">Variant</th><th scope="col">Retailer listing</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 128 GB · Power Black</th><td><a href="{f4}">Check Flipkart</a></td></tr>
<tr><th scope="row">6 GB + 128 GB · Power Black</th><td><a href="{f6}">Check Flipkart</a></td></tr>
<tr><th scope="row">6 GB + 128 GB · Black</th><td><a href="{reliance}">Check Reliance Digital</a></td></tr>
<tr><th scope="row">8 GB + 128 GB · Power Black</th><td><a href="{f8}">Check Flipkart</a></td></tr></tbody></table></div>
<p>The Flipkart 4 GB + 128 GB and Reliance Digital 6 GB + 128 GB checks were both above ₹15,000. These saved prices are not current checkout prices. No delivery PIN was verified.</p>
<ul id="c85-dated-prices">
<li data-checked-on="2026-12-13">Flipkart · Power Black · 4 GB + 128 GB: ₹16,050 on 13 Dec 2026, above ₹15,000.</li>
<li>Reliance Digital · Black · 6 GB + 128 GB: <strong>₹17,999</strong> · <time datetime="2026-12-12">12 Dec 2026</time>.</li>
</ul>
<details><summary>Earlier Flipkart price <span aria-hidden="true">★</span></summary><p>Power Black 4 GB + 128 GB: ₹15,880 listing · above budget · <time datetime="2026-12-05">5 Dec 2026</time>. This is not a current checkout price. <a href="{f4}">Check today’s price on Flipkart</a>.</p></details></section>
<section class="review-box" id="bank-offers"><h2>Bank offers and coupons</h2>
<p>No instant discount or coupon is confirmed for the checked price. Enter your PIN and count a card discount only if it is applied to the exact variant at checkout.</p>
<p><a href="{hub}#budget-cost">Calculate the amount you actually pay</a></p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul><li><strong>Useful for:</strong> Everyday 5G use if you want a 6,000 mAh listed battery and can stay within your budget.</li>
<li>You want to top up a compatible accessory by cable with 10 W wired reverse charging.</li><li>You use wired headphones and want a 3.5 mm jack.</li></ul></article>
<article><h3>Skip if</h3><ul><li>₹15,000 is a hard limit. The checked 4 GB listing was over it, without a confirmed discount.</li>
<li>You want sharper Full HD+ text or a dedicated ultrawide camera. This phone is HD+ and no dedicated ultrawide is listed.</li></ul></article></div>
<p>Choose 6 GB or 8 GB if you tend to keep more apps open. You get the same 128 GB of storage either way. Check the SIM and microSD tray for your pack; the Flipkart and Reliance descriptions differ.</p></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>Reviewed India specifications</caption><tbody>
<tr><th scope="row">Display</th><td>6.9-inch HD+ LCD, 1600 × 720 pixels, up to 120 Hz; 660 nits typical, 810 nits HBM.</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Dimensity 6300; Arm Mali-G57 MC2.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main plus auxiliary, 8 MP front. Rear video up to 1080p at 30 fps. POCO India does not specify optical stabilization.</td></tr>
<tr><th scope="row">Battery and charging</th><td>6,000 mAh typical; 33 W wired charging input and 10 W wired reverse charging output.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>India SA n1/n3/n5/n8/n28/n40/n78; NSA n1/n3/n40/n78. HyperOS 2 on Android 15 at launch; two years of OS updates and four years of security updates stated in India launch evidence.</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td>Reliance Digital Black 6 GB / 128 GB lists a 33 W adapter, USB-C cable, SIM tool, case and manual. Confirm other packs. IP64 covers dust and splashes, not immersion.</td></tr>
</tbody></table>
<p>POCO India lists 211 g handset weight. The Reliance listing’s 503 g packing-information figure is not the handset weight. Bluetooth 5.4 is listed on the reviewed 6 GB Flipkart variant.</p>
<p id="sources"><a href="{maker}">POCO India specifications</a> · <a href="{reliance}">Exact Reliance pack and box evidence</a> · <a href="{compare}#compare-{C85}">Full India specifications and sources</a></p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Two alternatives with dated checks below ₹15,000. These are not promises of today’s checkout price, stock or battery life.</p>
<div class="price-first-table" tabindex="0" role="region" aria-label="POCO C85 5G compared with two alternatives"><table>
<caption>POCO C85 5G, Moto G45 5G and iQOO Z10 Lite 5G</caption>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col">Moto G45 5G</th><th scope="col">iQOO Z10 Lite 5G</th></tr></thead><tbody>
<tr><th scope="row">Price</th><td><a href="#prices">Check retailer listings</a></td><td><a href="{hub}moto-g45-5g/#india-price-availability">Check retailer listings</a></td><td><a href="{hub}iqoo-z10-lite-5g/#prices">Check retailer listings</a></td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 6300</td><td>Snapdragon 6s Gen 3</td><td>Dimensity 6300</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main plus auxiliary · 8 MP front</td><td>50 MP main + 2 MP macro · 16 MP front</td><td>50 MP main + 2 MP bokeh · 5 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh typical</td><td>5,000 mAh</td><td>6,000 mAh typical</td></tr>
</tbody></table></div>
<details><summary>Earlier prices for these alternatives</summary><ul><li>Moto G45 5G: ₹11,999 on Flipkart · 8/128 GB, Brilliant Green · 12 Dec 2026.</li><li>iQOO Z10 Lite 5G: ₹10,813 market reference · 5 Dec 2026.</li></ul></details>
<p>Compare: <a href="{hub}moto-g45-5g/">Moto G45 5G</a> · <a href="{hub}iqoo-z10-lite-5g/">iQOO Z10 Lite 5G</a></p></section>
<footer class="price-first-legal"><p>{escape(artwork_caption)}.</p></footer>"""


BOLTT = "boltt-ace-5g"
BOLTT_TITLE = "Boltt ACE 5G price in India: Flipkart variants and box contents"
BOLTT_META = (
    "Compare Boltt ACE 5G India variants and dated Flipkart prices. Check the included "
    "charger, hybrid microSD slot, software support and two alternatives."
)


def boltt_detail(model, checked, hub, compare, artwork_caption):
    """One exact India page; storefront observations are not checkout quotes."""
    name = escape(model["name"])
    maker = escape(model["manufacturer"], quote=True)
    pack = escape(model["spec_sources"]["Box contents"], quote=True)
    gpu = escape(model["spec_sources"]["GPU"], quote=True)
    warranty = escape(model["spec_sources"]["Warranty"], quote=True)
    f4 = "https://www.flipkart.com/boltt-ace-5g-burgundy-bliss-64-gb/p/itm8eb4d0780889a"
    f6 = "https://www.flipkart.com/boltt-ace-5g-lavender-bloom-64-gb/p/itm2eb0f483effdd?pageUID=1790841056691"
    f8 = "https://www.flipkart.com/boltt-ace-5g-burgundy-bliss-128-gb/p/itm46174bc539701"
    amazon = "https://www.amazon.in/s?k=Boltt+ACE+5G"
    checked_date = date.fromisoformat(checked)
    market_day = f"{checked_date.day} {checked_date:%b %Y}"
    return f"""
<style>
.u15 .price-first-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .price-first-table table{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .price-first-table table{{min-width:34rem}}
.u15 .price-first-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 .price-first-actions{{display:flex;flex-wrap:wrap;gap:.55rem}}
.u15 .price-first-actions a{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 .price-first-legal{{font-size:.88rem}}
.u15 #prices .price-first-actions{{padding:.4rem .55rem .65rem}}
.u15 .boltt-history summary{{display:inline-flex;align-items:center;gap:.25rem;min-height:44px;cursor:pointer}}
.u15 .boltt-history-star{{font-size:1.2rem;font-weight:700}}
@media print{{.u15 .price-first-table{{overflow:visible}}.u15 #buyer-comparison .price-first-table table{{min-width:0}}}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.42rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / {name}</nav>
<section class="review-hero" aria-labelledby="boltt-title"><div><h1 id="boltt-title">{name} price in India: Flipkart variants and box contents</h1>
<p>See what changes between the 64 GB and 128 GB versions before you compare retailer listings.</p></div>
<figure><img src="/assets/phone-illustrations/india-budget-audit-3d.webp" width="640" height="480" decoding="async" alt="Generic 3D smartphone illustration"></figure></section>
<section class="review-box" id="prices"><h2>{name} price and India variants</h2>
<div class="price-first-table" tabindex="0" role="region" aria-label="Dated Flipkart variant prices and retailer links">
<table><caption>Base prices shown on Flipkart, 13 Dec 2026 (IST)</caption><thead><tr><th scope="col">Variant</th><th scope="col">Recorded Flipkart price</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 64 GB</th><td><a href="{f4}">₹13,999 · Lavender Bloom</a></td></tr>
<tr><th scope="row">6 GB + 128 GB</th><td><a href="{f6}">₹14,999 · Sky Blue</a></td></tr>
<tr><th scope="row">8 GB + 128 GB</th><td><a href="{f8}">₹15,999 · Arctic White</a></td></tr></tbody></table>
<div class="price-first-actions"><a class="compare-button" href="{amazon}">Search on Amazon</a></div></div>
<p>Flipkart displayed a separate ₹129 Protect Promise fee on all three listings. If charged, the ₹14,999 listing comes to ₹15,128 before delivery or discounts. Check the colour and RAM/storage shown after opening the listing. Enter your delivery PIN to see the seller, charges and checkout total.</p>
<details class="boltt-history"><summary><span>₹14,999 dated market reference · <time datetime="{checked_date}">{market_day}</time></span><span class="boltt-history-star" aria-label="price note">*</span></summary><p>This earlier reference is not today’s checkout price. Use the variant links above to check Flipkart.</p></details></section>
<section class="review-box" id="bank-offers"><h2>Bank offers and coupons</h2>
<p>Flipkart showed conditional offers. Eligibility was not verified, so count only the discounts in your order summary.</p>
<p><a href="{hub}#budget-cost">Calculate the amount you actually pay</a></p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul><li><strong>Useful for:</strong> Larger on-screen controls and smoother scrolling on its 6.79-inch, 120 Hz screen.</li>
<li>You want 5G and prefer a phone with a listed 6,000 mAh battery. Capacity alone does not tell you how long it will last.</li>
<li>You value the advertised update term: three Android OS upgrades and four years of security updates, not four years from purchase.</li></ul></article>
<article><h3>Skip if</h3><ul><li>You want a lighter phone or sharper Full HD+ text. This is an HD+ display, and the phone weighs 233 g.</li>
<li>You need confirmed NFC, a 3.5 mm jack, fast-charging wattage or a model-specific IP rating. Those were not confirmed in the India evidence reviewed.</li></ul></article></div>
<p>Boltt lists the EVO as 4G. For 5G, check that the product name on the listing says ACE 5G.</p></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>Reviewed India model; retailer-only details are scoped to the original pack</caption><tbody>
<tr><th scope="row">Display</th><td>6.79-inch HD+ (1640 × 720), 120 Hz; Boltt states 600 nits peak, not HBM.</td></tr>
<tr><th scope="row">Processor</th><td>Octa-core UNISOC T8200, up to 2.3 GHz. <a href="{gpu}">Arm Mali-G57 MC2 at 850 MHz</a>.</td></tr>
<tr><th scope="row">Camera</th><td>64 MP main with autofocus; 8 MP fixed-focus front camera (HI-846 on the reviewed listing). Flipkart lists Full HD rear video without a frame rate.</td></tr>
<tr><th scope="row">Battery and charging</th><td>6,000 mAh listed; separate rated minimum and exact wired-input wattage not confirmed.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>5G, 4G LTE and VoLTE are listed; exact India 5G bands not confirmed. Android 16 at launch.</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td>Reviewed BGMP5G01 Midnight Black 6 GB / 128 GB pack: charger, USB cable, case, SIM tool, warranty card and manual. No headset. The charger wattage is not confirmed; check your exact seller pack.</td></tr>
</tbody></table>
<p id="sources"><a href="{maker}">Boltt India product details</a> · <a href="{pack}">Original Midnight Black pack evidence</a> · <a href="{compare}#compare-{BOLTT}">Full 22 specifications and sources</a></p>
<details><summary>Can I use two SIMs and a microSD card together?</summary><p>The reviewed Midnight Black 6/128 GB listing describes a shared slot: choose the second nano-SIM or a microSD card (up to 1 TB on that listing). Confirm the tray on other packs.</p></details>
<details><summary>What does the India warranty cover?</summary><p><a href="{warranty}">Boltt’s India warranty terms</a> list 12 months for the phone and built-in battery, and six months for the original charger and cable. Confirm the seller’s return or replacement window separately.</p></details></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Two alternatives with earlier references under ₹15,000. Dates and configurations differ; these figures do not promise current prices, stock or battery life.</p>
<div class="price-first-table" tabindex="0" role="region" aria-label="Boltt ACE 5G compared with two alternatives"><table>
<caption>Boltt ACE 5G, Moto G45 5G and iQOO Z10 Lite 5G</caption>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}moto-g45-5g/">Moto G45 5G</a></th><th scope="col"><a href="{hub}iqoo-z10-lite-5g/">iQOO Z10 Lite 5G</a></th></tr></thead><tbody>
<tr><th scope="row">Price</th><td>₹13,999 before fee · 4/64 GB Lavender Bloom · 13 Dec 2026<br><a href="#prices">Check today’s price</a></td><td>₹11,999 on Flipkart · 8/128 GB Brilliant Green · 12 Dec 2026<br><a href="{hub}moto-g45-5g/#india-price-availability">Check today’s price</a></td><td>₹10,813 market reference · 5 Dec 2026<br><a href="{hub}iqoo-z10-lite-5g/#prices">Check today’s price</a></td></tr>
<tr><th scope="row">Processor</th><td>UNISOC T8200</td><td>Snapdragon 6s Gen 3</td><td>Dimensity 6300</td></tr>
<tr><th scope="row">Camera</th><td>64 MP rear · 8 MP front</td><td>50 MP main + 2 MP macro · 16 MP front</td><td>50 MP main + 2 MP bokeh · 5 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh listed</td><td>5,000 mAh</td><td>6,000 mAh typical</td></tr>
</tbody></table></div></section>
<footer class="price-first-legal"><p>{escape(artwork_caption)}.</p></footer>"""


OPPO_A6X = "oppo-a6x-5g"
OPPO_A6X_TITLE = "OPPO A6x 5G price in India: variants and ₹15,000 budget check"
OPPO_A6X_META = "Check OPPO A6x 5G India variants, dated Amazon prices, the 6,500 mAh battery and which RAM option records 1080p video at 60 fps."


def oppo_a6x_detail(model, checked, hub, compare):
    """Keep the recorded specifications intact and separate price observations from checkout."""
    name = escape(model["name"])
    maker = escape(model["manufacturer"], quote=True)
    oppo_store = "https://www.oppo.com/in/product/a6x-5g.P.P1110110?sku=5011110388"
    watch = "/seo/india-30-phone-price-watch.html#watch-oppo-a6x-5g"
    ice = "https://www.amazon.in/dp/B0HRPPWP4L?tag=guru07cc-21"
    olive = "https://www.amazon.in/dp/B0HRQ5FWTF?tag=guru07cc-21"
    ice6 = "https://www.amazon.in/dp/B0G3XH5M9M?tag=guru07cc-21"
    croma = escape(model["spec_sources"]["Warranty"], quote=True)
    facts = "".join(
        f'<tr><th scope="row">{escape(label)}</th><td>{escape(value)} '
        f'<a href="{escape(model["spec_sources"][label], quote=True)}">Evidence</a></td></tr>'
        for label, value in model["specs"].items()
    )
    return f"""
<style>
.u15 .a6x-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .a6x-table table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .a6x-table table{{min-width:34rem}}
.u15 .a6x-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #prices .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #prices td a+a{{margin-top:.35rem}}
.u15 #specs summary{{padding:.55rem 0;cursor:pointer}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.42rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / {name}</nav>
<section class="review-box" aria-labelledby="oppo-a6x-title"><h1 id="oppo-a6x-title">{name} price in India and variants</h1>
</section>
<section class="review-box" id="prices"><h2>{name} price and India variants</h2>
<div id="india-price-availability" class="a6x-table" tabindex="0" role="region" aria-label="OPPO A6x 5G India variants">
<table><caption>Choose the RAM, storage and colour before ordering</caption>
<thead><tr><th scope="col">RAM + storage</th><th scope="col">Store listings</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 64 GB</th><td><a class="compare-button" href="{ice}" rel="sponsored nofollow">Amazon · Ice Blue</a><br><a class="compare-button" href="{olive}" rel="sponsored nofollow">Amazon · Olive Green</a></td></tr>
<tr><th scope="row">4 GB + 128 GB</th><td><a class="compare-button" href="{oppo_store}">OPPO India · Ice Blue</a></td></tr>
<tr><th scope="row">6 GB + 128 GB</th><td><a class="compare-button" href="{ice6}" rel="sponsored nofollow">Amazon · Ice Blue</a><br><a class="compare-button" href="{croma}">Croma · Ice Blue</a></td></tr></tbody></table></div>
<p><strong>Recorded Amazon prices, not current checkout prices:</strong> <a href="{watch}"><time datetime="2026-12-13T08:34:00+05:30">13 Dec 2026 · 08:34 IST</time></a>. The 4/64 GB Ice Blue was ₹17,680 and the 4/64 GB Olive Green was ₹17,999; 6/128 GB Ice Blue was ₹26,999. All three recorded prices were above ₹15,000.</p>
<p>At 128 GB you can choose 4 GB or 6 GB of physical RAM; choose the 6 GB version if you need rear 1080p at 60 fps.</p>
<details><summary>Earlier market reference</summary><p>₹{model["price_inr"]:,} dated market reference · checked {escape(checked)}. It is not a current price for an exact colour and configuration.</p></details></section>
<section class="review-box" id="bank-offers"><h2>Bank offers and coupons</h2>
<p>Check the store for eligible offers. Only count the discount if it appears in your order summary. <a href="{hub}#budget-cost">Calculate your checkout total</a>.</p>
<p id="before-you-pay">Before you pay, match CPH2823 (the India 5G model), RAM/storage and colour. Check your delivery PIN, delivery charges, seller and warranty. Do not confuse this with the A6x 4G.</p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul>
<li><strong>Useful for:</strong> You want a larger battery on paper: 6,500 mAh typical, 6,335 mAh rated. That is capacity, not a tested runtime.</li>
<li>You want a charger and case included in the India pack, with up to 45 W SUPERVOOC supported by the phone.</li>
<li>You use wired headphones and want a 3.5 mm jack.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul>
<li>Your limit is ₹15,000, or you want a lighter phone or sharper small text: the dated Amazon records were above budget, the phone weighs about 212 g, and the screen is HD+.</li>
<li>You need a published India software-update commitment. The advertised fluency test is not an update policy.</li></ul></article></div></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model CPH2823</caption><tbody>
<tr id="oppo-a6x-screen"><th scope="row">Display</th><td><strong>Screen size:</strong> 6.75 inches (17.15 cm diagonal). LCD, up to 120 Hz. <strong>Resolution:</strong> 720 × 1570 pixels, HD+.</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Dimensity 6300, octa-core.</td></tr>
<tr><th scope="row">Camera</th><td>13 MP rear and 5 MP front. Rear 1080p at 60 fps is excluded on 4 GB RAM versions.</td></tr>
<tr><th scope="row">Battery and charging</th><td>6,500 mAh typical / 6,335 mAh rated; up to 45 W SUPERVOOC input.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>India 5G: n1/n3/n5/n8/n28B/n38/n40/n41/n48/n77/n78. ColorOS 15.0.</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td>OPPO India lists a charger, USB data cable, SIM ejector, case and quick guide with the phone. Check the exact seller pack.</td></tr>
</tbody></table>
<p id="oppo-a6x-body"><strong>Phone body:</strong> About 166.6 mm tall × 78.5 mm wide × 8.6 mm thick. <a href="{maker}">OPPO India specifications</a>.</p>
<details id="source-linked-specs"><summary>Source-linked India specifications (all {len(model["specs"])} fields)</summary>
<div class="a6x-table" tabindex="0" role="region" aria-label="All sourced OPPO A6x 5G specifications"><table><tbody>{facts}</tbody></table></div>
<p>{escape(model["evidence"])}</p></details>
<div id="buyer-faq"><h3>Buyer FAQ</h3>
<details><summary>Do all RAM versions record rear 1080p video at 60 fps?</summary><p>No. OPPO excludes the 4 GB RAM versions from 60 fps; those can record rear 1080p at 30 fps. Choose 6 GB if you need 60 fps. <a href="{maker}">OPPO India video specifications</a>.</p></details>
<details><summary>Is 48-Month Fluency Protection an Android update promise?</summary><p>No. <a href="https://www.oppo.com/in/smartphones/series-a/a6x-5g/">OPPO India</a> describes a laboratory fluency test for 128 GB and higher storage, not a guaranteed OS or security update period.</p></details></div>
<p><a href="{compare}#compare-{OPPO_A6X}">Compare all 22 specifications with other phones</a></p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>The alternatives had earlier references under ₹15,000. These are different configurations and dates; check an exact listing before you buy. Megapixels and battery capacity alone do not establish photo quality or battery life.</p>
<div class="a6x-table" tabindex="0" role="region" aria-label="OPPO A6x 5G compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}realme-14x-5g/">realme 14x 5G</a></th><th scope="col"><a href="{hub}moto-g45-5g/">Moto G45 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check retailer price</a></td><td>₹14,999 market reference · 5 Dec 2026</td><td>₹11,999 · Flipkart Brilliant Green 8/128 GB · 12 Dec 2026</td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 6300</td><td>Dimensity 6300</td><td>Snapdragon 6s Gen 3</td></tr>
<tr><th scope="row">Camera</th><td>13 MP rear · 5 MP front</td><td>50 MP rear · 8 MP front</td><td>50 MP main + 2 MP macro · 16 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,500 mAh typical</td><td>6,000 mAh typical</td><td>5,000 mAh</td></tr></tbody></table></div>
<p>Compared with the A6x, the realme 14x 5G weighs about 197 g and also lists 45 W charging. <a href="https://www.realme.com/in/realme-14x-5g/specs">realme India specifications</a>.</p></section>
<footer><small>As an Amazon Associate I earn from qualifying purchases.</small></footer>"""

REALME_14X = "realme-14x-5g"
REALME_14X_TITLE = "realme 14x 5G price in India: 6 GB and 8 GB variants"
REALME_14X_META = (
    "Compare realme 14x 5G India variants and the dated price reference. "
    "Check the 45 W charger in the box, shared SIM tray and two alternatives."
)


def realme_14x_detail(model, checked, hub, compare):
    """An individually scoped layout; retain all sourced India facts verbatim."""
    name = escape(model["name"])
    sources = model["spec_sources"]
    maker = escape(model["manufacturer"], quote=True)
    flipkart = escape(sources["Availability"], quote=True)
    checked_date = date.fromisoformat(checked)
    market_day = f"{checked_date.day} {checked_date:%b %Y}"
    facts = "".join(
        f'<tr><th scope="row">{escape(label)}</th><td>{escape(value)} '
        f'<a href="{escape(sources[label], quote=True)}">Evidence</a></td></tr>'
        for label, value in model["specs"].items()
    )
    return f"""
<style>
.u15 .r14x-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .r14x-table table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .r14x-table table{{min-width:33rem}}
.u15 .r14x-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 :is(#prices,#bank-offers) .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 .r14x-history > summary{{padding:.55rem 0;cursor:pointer}}
.u15 #specs summary{{padding:.55rem 0;cursor:pointer}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.42rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<section class="review-box" aria-labelledby="realme-14x-title"><h1 id="realme-14x-title">{name} price in India and variants</h1>
<p>India model RMX3940. The <time datetime="{checked_date}">{market_day}</time> market record is below the retailer links. The India model includes a 45 W charger and a case.</p></section>
<section class="review-box" id="prices"><h2>{name} price and India variants</h2>
<div class="review-grid">
<article><h3>6 GB + 128 GB</h3><p>Crystal Black · Flipkart</p><p><a class="compare-button" href="{flipkart}">Check price on Flipkart</a></p></article>
<article><h3>8 GB + 128 GB</h3><p>More physical RAM, not more storage. Extended RAM is not a substitute for physical RAM.</p><p>If you pick this version, confirm the listing says 8 GB of physical RAM.</p></article>
</div>
<p><a href="https://buy.realme.com/in/goods/732?from=storebanner">View at realme India Store</a> · <a href="{maker}">realme India variant specifications</a>.</p>
<details class="r14x-history" id="recorded-price"><summary>Earlier market reference: ₹{model["price_inr"]:,} · {market_day}</summary><p>This is a dated market reference, not today’s checkout price or a quote for either variant.</p></details>
<details class="r14x-history"><summary>India launch and first sale</summary><p><a href="https://www.realme.com/in/newsroom/realme-14x-5g-launching">India launch</a> and <a href="https://www.realme.com/in/offer/realme-14x-Warranty-Insurance-First-Sale">first sale</a>: <time datetime="2024-12-18">18 Dec 2024</time>.</p></details></section>
<section class="review-box" id="bank-offers"><h2>Lowest price with bank offers and coupons</h2>
<p><a href="{flipkart}">Check Flipkart’s current offer terms</a>. Count a discount only if it appears in your order summary.</p>
<p id="before-you-pay">Before you pay, match India model RMX3940, RAM, storage and colour to the <a href="{flipkart}">reviewed 6/128 GB Crystal Black listing</a>. Enter your delivery PIN and confirm seller, warranty and payable total. <a href="{hub}#budget-cost">Check your checkout total</a>.</p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul>
<li><strong>Useful for:</strong> You want documented IP68 and IP69 protection. These are separate controlled tests, not permission to use the phone underwater.</li>
<li>You want a large battery on paper: 6,000 mAh typical, 5,860 mAh minimum. Capacity is not a runtime test.</li>
<li>You want 45 W wired charging without buying the adapter and case separately for the manufacturer-listed India pack.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul>
<li>You often read small text or prefer AMOLED. This model has an HD+ LCD.</li>
<li>You need two SIMs and a microSD card at the same time; the second SIM slot doubles as the card slot.</li></ul></article></div></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model RMX3940</caption><tbody>
<tr id="realme-14x-screen"><th scope="row">Display</th><td>6.67-inch (16.94 cm) diagonal LCD, up to 120 Hz; HD+ 720 × 1604 pixels in portrait.</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Dimensity 6300 5G.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main and 8 MP front; both up to 1080p at 30 fps.</td></tr>
<tr><th scope="row">Battery and charging</th><td>6,000 mAh typical / 5,860 mAh minimum; up to 45 W SUPERVOOC by USB-C.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>India 5G: n1/n3/n5/n8/n28B/n40/n41/n77/n78. Android 14 with realme UI 5.0 at launch.</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td>realme India lists a 45 W adapter, USB data cable, SIM tool, case and quick guide with the phone. Confirm the seller pack.</td></tr>
</tbody></table>
<p id="realme-14x-body"><strong>Phone body:</strong> About 165.7 mm tall × 76.22 mm wide × 7.94 mm thick; about 197 g. <a href="{maker}">realme India specifications</a>.</p>
<details id="source-linked-specs"><summary>Source-linked India specifications (all {len(model["specs"])} fields)</summary>
<div class="r14x-table" tabindex="0" role="region" aria-label="All sourced {name} specifications"><table><tbody>{facts}</tbody></table></div>
<p>{escape(model["evidence"])}</p></details>
<div id="buyer-faq"><h3>Buyer FAQ</h3>
<details><summary>Can I use two SIMs and a microSD card together?</summary><p>No. Use two nano-SIMs or one nano-SIM and one microSD card. If you use two numbers, plan around the 128 GB of internal storage. <a href="{maker}">realme India SIM specifications</a>.</p></details>
<details><summary>Does IP69 mean liquid damage is covered?</summary><p>No. IP69 and IP68 refer to different lab tests. realme excludes liquid damage from the standard warranty. <a href="{escape(sources['Durability'], quote=True)}">realme India test and warranty notes</a> · <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP tests mean</a>.</p></details></div>
<p><a href="{compare}#compare-{REALME_14X}">Compare all 22 specifications with other phones</a></p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Choose the realme P1 5G if a sharper FHD+ AMOLED display matters more. Both list 45 W wired charging; the 14x has higher stated battery capacity, which does not prove longer runtime. Use the retailer links for today’s prices.</p>
<div class="r14x-table" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}realme-p1-5g/">realme P1 5G</a></th><th scope="col"><a href="{hub}moto-g45-5g/">Moto G45 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#prices">Check retailer price</a></td><td><a href="{hub}realme-p1-5g/#india-price-availability">Check retailer price</a></td><td><a href="{hub}moto-g45-5g/#india-price-availability">Check retailer price</a></td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 6300</td><td>Dimensity 7050</td><td>Snapdragon 6s Gen 3</td></tr>
<tr><th scope="row">Camera</th><td>50 MP rear · 8 MP front</td><td>50 MP main + 2 MP monochrome · 16 MP front</td><td>50 MP main + 2 MP macro · 16 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh typical</td><td>5,000 mAh typical</td><td>5,000 mAh</td></tr></tbody></table></div>
<details class="r14x-history"><summary>Earlier comparison prices</summary><ul><li>realme P1 5G: ₹13,999 · Flipkart 6/128 GB · 12 Dec 2026</li><li>Moto G45 5G: ₹11,999 · Flipkart Brilliant Green 8/128 GB · 12 Dec 2026</li></ul></details>
<p><a href="https://www.realme.com/in/realme-p1-5g/specs">realme India P1 specifications</a> · <a href="https://www.motorola.in/smartphones-moto-g-45-5g/p">Motorola India G45 specifications</a></p></section>"""


INFINIX_50X = "infinix-note-50x-5g"
INFINIX_50X_TITLE = "Infinix Note 50X 5G price in India: 6 GB and 8 GB variants"
INFINIX_50X_META = (
    "Compare Infinix Note 50X 5G India variants and its dated price reference. "
    "Check 4K video, the 45 W charger in the reviewed pack and two alternatives."
)


def infinix_50x_detail(model, checked, hub, compare):
    """Restructure only this India model page; preserve the evidence rows."""
    name = escape(model["name"])
    specs, sources = model["specs"], model["spec_sources"]
    maker = escape(model["manufacturer"], quote=True)
    store = escape(sources["Availability"], quote=True)
    flipkart = escape(sources["Box contents"], quote=True)
    amazon = "https://www.amazon.in/s?k=Infinix+Note+50X+5G+X6857B+128GB"
    checked_date = date.fromisoformat(checked)
    market_day = f"{checked_date.day} {checked_date:%b %Y}"
    facts = "".join(
        f'<tr><th scope="row">{escape(label)}</th><td>{escape(value)} '
        f'<a href="{escape(sources[label], quote=True)}">Evidence</a></td></tr>'
        for label, value in specs.items()
    )
    return f"""
<style>
.u15 .n50x-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .n50x-table table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .n50x-table table{{min-width:33rem}}
.u15 .n50x-table caption{{text-align:left;padding:.6rem;font-weight:700}}
#prices .u15-actions{{padding:.3rem .6rem .65rem}}
#prices .compare-button{{color:#fff}}
#prices .n50x-heading{{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}}
.n50x-history summary{{min-height:44px;display:inline-flex;align-items:center;gap:.25rem;cursor:pointer}}
.n50x-history-star{{font-size:1.2rem;font-weight:700}}
.n50x-print-note{{display:none}}
#source-linked-specs tbody th{{width:27%;padding-right:1rem;overflow-wrap:normal}}
#source-linked-specs tbody td{{overflow-wrap:anywhere}}
@media(max-width:430px){{
  #source-linked-specs tbody tr{{display:grid;row-gap:.2rem;border-bottom:1px solid #d8dfd6}}
  #source-linked-specs tbody :is(th,td){{width:auto;border:0;padding:.25rem .55rem}}
}}
@media print{{
  .u15 .n50x-table{{overflow:visible!important}}
  .u15 #buyer-comparison .n50x-table table{{min-width:0}}
  .n50x-history{{display:none}}
  .n50x-print-note{{display:block}}
  #source-linked-specs tr{{break-inside:avoid}}
}}
.u15 #specs summary{{padding:.55rem 0;cursor:pointer}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.42rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<section class="review-box" aria-labelledby="infinix-note-50x-title"><h1 id="infinix-note-50x-title">{name} price in India and variants</h1></section>
<section class="review-box" id="prices"><h2 class="n50x-heading">Variant prices</h2>
<div id="india-price-availability" class="n50x-table" tabindex="0" role="region" aria-label="{name} variant prices">
<table><caption>India model X6857B: both variants have 128 GB of storage</caption>
<thead><tr><th scope="col">India variant</th><th scope="col">Where to check</th></tr></thead>
<tbody><tr><th scope="row">6 GB + 128 GB</th><td><a href="{store}">View Infinix India variants</a></td></tr>
<tr><th scope="row">8 GB + 128 GB</th><td>Reviewed Flipkart variant: Sunset Spice Pink</td></tr></tbody></table>
<div class="u15-actions"><a class="compare-button" href="{flipkart}">Check price on Flipkart</a><a class="compare-button" href="{amazon}">Search on Amazon</a></div></div>
<p>The 8 GB version adds physical RAM, not storage. The Flipkart listing details show 8 GB for Sunset Spice Pink. Confirm the selected RAM, colour and delivery PIN before relying on a price. <a href="{maker}">Infinix India variant specifications</a>.</p>
<details class="n50x-history"><summary><span>Earlier market reference: ₹{model["price_inr"]:,} · {market_day}</span><span class="n50x-history-star" aria-label="price note">*</span></summary>
<p>* It is not a current checkout price or tied to a specific RAM or colour option. <a href="{flipkart}">Check today’s price on Flipkart.</a></p></details>
<p class="n50x-print-note">Earlier market reference: ₹{model["price_inr"]:,} · <time datetime="{checked_date}">{market_day}</time>*<br>* It is not a current checkout price or tied to a specific RAM or colour option. <a href="{flipkart}">Check today’s price on Flipkart.</a></p>
</section>
<section class="review-box" id="bank-offers"><h2>Bank offers and coupons</h2>
<p>For instant bank discounts or coupons, check the retailer’s listing or the <a href="{store}">official Infinix India store</a>. Count a discount only if it appears in your order summary.</p>
<p id="before-you-pay">Before you pay, match model X6857B and the pack contents. Check the seller, warranty and payable total for your PIN. <a href="{hub}#budget-cost">Check your checkout total</a>.</p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul>
<li><strong>Useful for:</strong> You want to record short clips at up to 4K/30 fps on the rear camera. That is a recording mode, not a test of video quality.</li>
<li>You want 128 GB of storage whichever physical RAM option you choose.</li>
<li>You want up to 45 W charging and prefer a pack that lists the adapter and case.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul>
<li>You want a Full HD+ screen for sharper small text. This is a 120 Hz HD+ LCD.</li>
<li>You use two SIMs and need a microSD card at the same time. The second SIM slot is shared.</li></ul></article></div></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>Infinix India X6857B</caption><tbody>
<tr id="infinix-note-50x-screen"><th scope="row">Display</th><td>{escape(specs["Display"])}</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Dimensity 7300 Ultimate.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main, up to 4K at 30 fps; 8 MP front, up to 2K at 30 fps.</td></tr>
<tr><th scope="row">Battery and charging</th><td>{escape(specs["Battery"])}. {escape(specs["Charging"])}</td></tr>
<tr><th scope="row">5G bands and OS</th><td>{escape(specs["Network"])} {escape(specs["OS"])}</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td>Flipkart lists a 45 W adapter, cable and case in the reviewed 8/128 GB Sunset Spice Pink pack. Confirm your pack. IP64 is for dust and splashes, not immersion.</td></tr>
</tbody></table>
<p id="infinix-note-50x-body"><strong>Dimensions and weight:</strong> {escape(specs["Dimensions/weight"])}</p>
<details id="source-linked-specs"><summary>Source-linked India specifications (all {len(specs)} fields)</summary>
<div class="n50x-table" tabindex="0" role="region" aria-label="All sourced {name} specifications"><table><tbody>{facts}</tbody></table></div>
<p>{escape(model["evidence"])} <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP tests mean</a>.</p></details>
<div id="buyer-faq"><h3>Buyer FAQ</h3>
<details><summary>Does it have a 3.5 mm headphone jack?</summary><p>Infinix lists USB-C for wired earphones, not a 3.5 mm jack. Use compatible USB-C earphones or a compatible adapter. <a href="{maker}">Infinix India audio specifications</a>.</p></details>
<details><summary>Can it record 4K on both cameras?</summary><p>No. Infinix lists up to 4K at 30 fps for the rear camera and up to 2K at 30 fps for the front camera. Use the rear camera when you need 4K. <a href="{maker}">Infinix India video specifications</a>.</p></details>
<details><summary>Is a 45 W charger included in the India box?</summary><p>The <a href="{flipkart}">8/128 GB Sunset Spice Pink listing</a> says yes and also lists a cable, film and case. This is not proof of all seller packs. The phone takes up to 45 W; it supplies up to 10 W when reverse-charging another device.</p></details></div>
<p id="sources"><a href="{maker}">Infinix India specifications</a> · <a href="{compare}#compare-{INFINIX_50X}">Compare all {len(specs)} specifications</a></p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare the OPPO A6x 5G if you want a larger stated battery and a 3.5 mm jack, or the Moto G45 5G if you want stereo speakers and a 3.5 mm jack. Check the same RAM and storage at the retailer before deciding.</p>
<div class="n50x-table" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}oppo-a6x-5g/">OPPO A6x 5G</a></th><th scope="col"><a href="{hub}moto-g45-5g/">Moto G45 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="{flipkart}">Check today’s price at retailers</a></td><td><a href="{hub}oppo-a6x-5g/#prices">Check today’s price at retailers</a></td><td><a href="{hub}moto-g45-5g/#india-price-availability">Check today’s price at retailers</a></td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 7300 Ultimate</td><td>Dimensity 6300</td><td>Snapdragon 6s Gen 3</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main · 8 MP front</td><td>13 MP main · 5 MP front</td><td>50 MP main + 2 MP macro · 16 MP front</td></tr>
<tr><th scope="row">Battery</th><td>5,500 mAh typical</td><td>6,500 mAh typical</td><td>5,000 mAh</td></tr>
</tbody></table></div>
<p><a href="https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/">OPPO India A6x specifications</a> · <a href="https://www.motorola.in/smartphones-moto-g-45-5g/p">Motorola India G45 specifications</a></p></section>"""


IQOO_Z10_LITE = "iqoo-z10-lite-5g"
IQOO_Z10_LITE_TITLE = "iQOO Z10 Lite 5G price in India: variants and 15 W box charger"
IQOO_Z10_LITE_META = (
    "Compare four iQOO Z10 Lite 5G India variants, the included 15 W charger, "
    "the 4 GB update caveat and differences from the iQOO Z10x."
)


def iqoo_z10_lite_detail(model, checked, hub, compare):
    """Apply the buyer format to this one route, without changing its evidence."""
    name = escape(model["name"])
    specs, sources = model["specs"], model["spec_sources"]
    maker = escape(model["manufacturer"], quote=True)
    store = escape(sources["Availability"], quote=True)
    features = escape(sources["Support"], quote=True)
    review = escape(sources["Box contents"], quote=True)
    amazon = "https://www.amazon.in/dp/B0H1JG89ZB?th=1&amp;psc=1"
    z10x = "https://www.iqoo.com/in/product/productDetails?id=63"
    oneplus = "https://www.oneplus.in/n6-lite/specs"
    checked_date = date.fromisoformat(checked)
    market_day = f"{checked_date.day} {checked_date:%b %Y}"
    facts = "".join(
        f'<tr><th scope="row">{escape(label)}</th><td>{escape(value)} '
        f'<a href="{escape(sources[label], quote=True)}">Evidence</a></td></tr>'
        for label, value in specs.items()
    )
    return f"""
<style>
.u15 .z10lite-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .z10lite-table table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .z10lite-table table{{min-width:33rem}}
.u15 .z10lite-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #prices .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #prices .compare-button{{white-space:normal;padding:.2rem .6rem}}
.u15 .z10lite-market > summary{{cursor:pointer;padding:.5rem 0}}
.u15 .z10lite-market > summary::marker{{font-size:0}}
@media print{{.u15 .z10lite-table{{overflow:visible}}.u15 #buyer-comparison .z10lite-table table{{min-width:0}}.u15 .z10lite-market::details-content{{content-visibility:visible}}}}
.u15 #specs summary{{padding:.55rem 0;cursor:pointer}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.42rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<section class="review-box" aria-labelledby="iqoo-z10-lite-title"><h1 id="iqoo-z10-lite-title">{name} price in India and variants</h1>
<p>The Lite has a 6,000 mAh typical battery and a 15 W charger in the standard India box. If you often charge in short breaks, compare the Z10x first.</p></section>
<section class="review-box" id="prices"><h2>{name} price and India variants</h2>
<div id="india-price-availability" class="z10lite-table" tabindex="0" role="region" aria-label="{name} variant prices">
<table><caption>India model I2409: check RAM and storage before comparing listings</caption>
<thead><tr><th scope="col">RAM and storage</th><th scope="col">Variant listing</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 64 GB · Titanium Blue 2026</th><td><a class="compare-button" href="{amazon}">Check 4/64 GB on Amazon</a></td></tr>
<tr><th scope="row">4 GB + 128 GB</th><td rowspan="3"><a href="{store}">View iQOO India variants</a><br>No exact retailer prices verified.</td></tr>
<tr><th scope="row">6 GB + 128 GB</th></tr>
<tr><th scope="row">8 GB + 256 GB</th></tr></tbody></table></div>
<p id="buyer-variants">The 4 GB / 64 GB option has half the storage of 4 GB / 128 GB. iQOO announced <a href="https://community.iqoo.com/in/thread/98021">three launch combinations</a>; the <a href="{store}">India store also lists 4 GB / 64 GB</a>. Expanded RAM uses storage and does not change the physical RAM in the table.</p>
<details class="z10lite-market"><summary>★ Earlier dated market reference: ₹{model["price_inr"]:,} · <time datetime="{checked_date}">{market_day} IST</time></summary><p>Not a current checkout price or a quote for a specific variant. India launch: {escape(model["launch_date"])}.</p></details></section>
<section class="review-box" id="bank-offers"><h2>Bank offers and coupons</h2>
<p>No current checkout price or instant card discount is verified here. Count a discount only if it appears in your order summary.</p>
<p id="before-you-pay">Before you pay, make sure the listing still shows Z10 Lite 5G, not Z10x. Confirm RAM, storage, colour, seller pack and delivery for your PIN. <a href="{hub}#budget-cost">Check your checkout total</a>.</p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul>
<li><strong>Useful for:</strong> You want a big battery in a 5G phone and can usually leave it plugged in long enough for 15 W charging. Capacity does not tell you how many hours it will last.</li>
<li>You want a basic 5G phone with a charger in the standard India box.</li>
<li>You want to pick 128 GB or 256 GB now or add a microSD card later. iQOO lists support up to 2 TB.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul>
<li>You frequently need quick top-ups. The Z10x supports up to 44 W; the Lite supports 15 W.</li>
<li>You want a Full HD+ screen for small text. This model has a 90 Hz HD+ LCD.</li></ul></article></div></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model I2409</caption><tbody>
<tr id="iqoo-z10-lite-screen"><th scope="row">Display</th><td>{escape(specs["Display"])}</td></tr>
<tr><th scope="row">Processor</th><td>{escape(specs["Chipset"])}</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main + 2 MP bokeh; 5 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>{escape(specs["Battery"])} {escape(specs["Charging"])}</td></tr>
<tr><th scope="row">5G bands and OS</th><td>{escape(specs["Network"])} {escape(specs["OS"])}</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td><a href="{features}">iQOO lists an included 15 W charger</a>. A <a href="{review}">reviewed Titanium Blue 8/256 GB pack</a> also had a cable, case, SIM ejector and papers. Confirm the pack you select. IP64 covers dust and splashes, not immersion.</td></tr>
</tbody></table>
<p id="iqoo-z10-lite-body"><strong>Dimensions and weight:</strong> {escape(specs["Dimensions/weight"])}</p>
<details id="source-linked-specs"><summary>Source-linked India specifications (all {len(specs)} fields)</summary>
<div class="z10lite-table" tabindex="0" role="region" aria-label="All sourced {name} specifications"><table><tbody>{facts}</tbody></table></div>
<p>{escape(model["evidence"])} <a href="{review}">The reviewed 8/256 GB India unit</a> used LPDDR4X and UFS 2.2 and recorded up to 1080p at 30 fps on both cameras. The review does not establish that for every pack. <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP tests mean</a>.</p></details>
<div id="buyer-faq"><h3>Buyer FAQ</h3>
<details><summary>Does the iQOO Z10 Lite 5G come with a charger?</summary><p>Yes. <a href="{features}">iQOO India lists a 15 W charger in the standard box</a>, and the phone supports up to 15 W wired charging. Check the seller’s pack for other accessories.</p></details>
<details><summary>Does the 4 GB version get the same Android updates?</summary><p><a href="{features}">iQOO advertises two years of OS upgrades and three years of security updates</a>. Its OS-upgrade footnote names the 6 GB and 8 GB RAM models only. The 4 GB Android-upgrade term and the exact security patch end date are not confirmed.</p></details>
<details><summary>Is the Z10 Lite the same as the Z10x?</summary><p>No. The Lite has a 6,000 mAh typical battery and 15 W charging. <a href="{z10x}">iQOO lists 6,500 mAh typical and 44 W for the Z10x</a>.</p></details>
<details><summary>Can I take it underwater?</summary><p>No. iQOO’s IP64 rating covers dust and splashes, not immersion, and liquid ingress is excluded from its warranty.</p></details></div>
<p id="sources"><a href="{maker}">iQOO India exact model specifications</a> · <a href="{compare}#compare-{IQOO_Z10_LITE}">Compare all {len(specs)} specifications</a></p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Check the Z10x if faster charging matters. The OnePlus N6 Lite is a 4G alternative with a larger stated battery, not a tested runtime winner. Check the exact price before switching.</p>
<div class="z10lite-table" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="/phones/under-15000/iqoo-z10x-5g/">iQOO Z10x 5G</a></th><th scope="col"><a href="/phones/oneplus-n6-lite/">OnePlus N6 Lite</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check retailer options</a></td><td><a href="https://shop.iqoo.com/in/product/2062">Check India store</a></td><td><a href="/phones/oneplus-n6-lite/#buyer-retailers">Check retailer options</a></td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 6300</td><td>Dimensity 7300</td><td>UNISOC T7250</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main + 2 MP bokeh · 5 MP front</td><td>50 MP main + 2 MP bokeh · 8 MP front</td><td>13 MP main · 5 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh typical</td><td>6,500 mAh typical</td><td>7,000 mAh typical</td></tr>
</tbody></table></div>
<p><a href="https://www.iqoo.com/in/products/param/z10x">iQOO India Z10x specifications</a> · <a href="{oneplus}">OnePlus India N6 Lite specifications</a></p></section>
<footer><small>As an Amazon Associate I earn from qualifying purchases.</small></footer>"""


MIVI_ONE = "mivi-one-5g"
MIVI_ONE_TITLE = "Mivi One 5G price in India: 128 GB variants and 18 W charger"
MIVI_ONE_META = (
    "Compare Mivi One 5G India variants with 128 GB UFS 2.2, the exact Flipkart pack, "
    "Android updates, 18 W charging and the shared SIM tray."
)


def mivi_one_detail(model, checked, hub, compare):
    """Present the stored Mivi evidence without treating a dated price as fresh."""
    name = escape(model["name"])
    specs, sources = model["specs"], model["spec_sources"]
    maker = escape(model["manufacturer"], quote=True)
    pack = escape(sources["Box contents"], quote=True)
    review = escape(sources["Audio"], quote=True)
    flipkart_6 = "https://www.flipkart.com/mivi-one-5g-dark-blue-128-gb/p/itm85a0ca1efac46"
    flipkart_8 = "https://www.flipkart.com/mivi-one-5g-dark-blue-128-gb/p/itmc4fe391b356ab"
    checked_date = date.fromisoformat(checked)
    market_day = f"{checked_date.day} {checked_date:%b %Y}"
    facts = "".join(
        f'<tr><th scope="row">{escape(label)}</th><td>{escape(value)} '
        f'<a href="{escape(sources[label], quote=True)}">Evidence</a></td></tr>'
        for label, value in specs.items()
    )
    return f"""
<style>
.u15 .mivi-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .mivi-table table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .mivi-table table{{min-width:33rem}}
.u15 .mivi-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #prices .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #prices .mivi-table td{{padding-left:.75rem}}
.u15 #specs summary{{padding:.55rem 0;cursor:pointer}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.42rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<section class="review-box" aria-labelledby="mivi-one-title"><h1 id="mivi-one-title">{name} price in India and variants</h1>
</section>
<section class="review-box" id="prices"><h2>India variants and retailer links</h2>
<div id="india-price-availability" class="mivi-table" tabindex="0" role="region" aria-label="{name} India variants">
<table><caption>All three RAM options have 128 GB of UFS 2.2 storage.</caption>
<thead><tr><th scope="col">RAM + storage</th><th scope="col">Flipkart listing</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 128 GB</th><td><a class="compare-button" href="{pack}">Check Flipkart · Green</a></td></tr>
<tr><th scope="row">6 GB + 128 GB</th><td><a class="compare-button" href="{flipkart_6}">Check Flipkart · Dark Blue</a></td></tr>
<tr><th scope="row">8 GB + 128 GB</th><td><a class="compare-button" href="{flipkart_8}">Check Flipkart · Dark Blue</a></td></tr></tbody></table></div>
<p><strong>Earlier market reference:</strong> ₹{model["price_inr"]:,} · <time datetime="{checked_date}">{market_day}</time>. This is not a current checkout price.</p>
<p id="buyer-variants">The RAM figures are physical RAM, not virtual RAM. Pick 6 GB or 8 GB for more room to switch between apps, not for more storage. The checked Green 4 GB / 128 GB pack is model MVNOE0428GN. <a href="{maker}">View Mivi India specifications</a>.</p></section>
<section class="review-box" id="bank-offers"><h2>Bank offers and coupons</h2>
<p>Check Flipkart for eligible offers. Compare the base price first and count a card discount only if it appears in the order summary.</p>
<p id="before-you-pay">Before you pay, match the RAM, model number, seller and delivery PIN. The selected pack already lists a charger; only add a spare if you need it. <a href="{hub}#budget-cost">Check your checkout total</a>.</p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul>
<li><strong>Useful for:</strong> You want 128 GB of UFS 2.2 storage without buying a higher-RAM variant.</li>
<li>You want Android 16 at launch and Mivi’s stated path through Android 18.</li>
<li>You want a compatible USB-PD adapter in the box and can plan around 18 W charging.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul>
<li>You need two SIMs and a microSD card at once. The tray shares the second SIM position.</li>
<li>You want a sharper Full HD+ screen or faster top-ups. This is a 120 Hz HD+ LCD with up to 18 W wired charging.</li></ul></article></div></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model specifications</caption><tbody>
<tr id="mivi-one-screen"><th scope="row">Display</th><td>{escape(specs["Display"])}</td></tr>
<tr><th scope="row">Processor</th><td>{escape(specs["Chipset"])}</td></tr>
<tr><th scope="row">Camera</th><td>50 MP Samsung ISOCELL main and auxiliary camera · 8 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>{escape(specs["Battery"])} {escape(specs["Charging"])}</td></tr>
<tr><th scope="row">5G bands and OS</th><td>{escape(specs["Network"])} {escape(specs["OS"])}</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td>The <a href="{pack}">Green 4/128 GB Flipkart pack</a> lists a handset, 18 W USB-PD adapter and USB-C cable. It does not confirm a case or SIM tool. IP64 covers dust and splashes, not immersion.</td></tr>
</tbody></table>
<p id="mivi-one-body"><strong>Dimensions and weight:</strong> {escape(specs["Dimensions/weight"])} Listed weight: {escape(specs["Weight"])}.</p>
<details id="source-linked-specs"><summary>Source-linked India specifications (all {len(specs)} fields)</summary>
<div class="mivi-table" tabindex="0" role="region" aria-label="All sourced {name} specifications"><table><tbody>{facts}</tbody></table></div>
<p>{escape(model["evidence"])} <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP tests mean</a>.</p></details>
<div id="buyer-faq"><h3>Buyer FAQ</h3>
<details><summary>Does the Mivi One 5G come with an 18 W charger?</summary><p>Yes. <a href="{maker}">Mivi lists 18 W USB Power Delivery and an included charger</a>. The <a href="{pack}">exact Green 4/128 GB listing</a> confirms the adapter and cable. A higher-rated charger does not raise the phone’s limit.</p></details>
<details><summary>Will the Mivi One 5G get Android 18?</summary><p><a href="{maker}">Mivi lists two Android OS upgrades through Android 18</a>, starting from Android 16. It does not state the rollout date or how long security patches will be provided.</p></details>
<details><summary>Can I use two SIMs and a microSD card at the same time?</summary><p>No. The <a href="{maker}">India specification</a> lists a hybrid tray: two SIMs, or one SIM and a microSD card.</p></details>
<details><summary>Are a case and SIM tool included?</summary><p>An <a href="{review}">India hands-on review</a> found both in its own test pack. The checked Green listing does not say those extras come with the retailer variant. Confirm the pack before ordering accessories.</p></details></div>
<p id="sources"><a href="{maker}">Mivi India model specifications</a> · <a href="{compare}#compare-{MIVI_ONE}">Compare all {len(specs)} specifications</a></p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare the Boltt ACE 5G if a stated security-update term matters: Boltt advertises three OS upgrades and four years of security support. Compare the Ai+ Nova 2 5G if you need two SIMs and a microSD card at once; it lists a dedicated slot. Confirm the exact variant and checkout price before switching.</p>
<div class="mivi-table" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}boltt-ace-5g/">Boltt ACE 5G</a></th><th scope="col"><a href="{hub}ai-plus-nova-2-5g/">Ai+ Nova 2 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check retailer price</a></td><td><a href="{hub}boltt-ace-5g/#prices">Check retailer price</a></td><td><a href="{hub}ai-plus-nova-2-5g/#india-price-availability">Check retailer price</a></td></tr>
<tr><th scope="row">Processor</th><td>Snapdragon 4 Gen 2</td><td>UNISOC T8200</td><td>UNISOC T8200</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main · 8 MP front</td><td>64 MP main · 8 MP front</td><td>50 MP main · 8 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh</td><td>6,000 mAh</td><td>6,000 mAh</td></tr>
</tbody></table></div>
<p><a href="https://boltt.com/products/ace-5g">Boltt India specifications</a> · <a href="https://aiplusstore.com/products/ai-nova-2-5g">Ai+ India specifications</a></p></section>"""


MOTO_G37_POWER = "moto-g37-power"
MOTO_G37_POWER_TITLE = "moto g37 power price in India: 7,000 mAh battery and variants"
MOTO_G37_POWER_META = (
    "Compare India moto g37 power variants, the dated price reference, 7,000 mAh battery, "
    "30 W charging and the included 33 W adapter."
)


def moto_g37_power_detail(model, checked, hub, compare):
    """Keep the existing India specifications and dated price separate from retailer links."""
    name = escape(model["name"])
    specs, sources = model["specs"], model["spec_sources"]
    maker = escape(model["manufacturer"], quote=True)
    pack = escape(sources["Box contents"], quote=True)
    launch = escape(sources["Support"], quote=True)
    amazon = "https://www.amazon.in/Motorola-Impenetrable-Dimensity-Processor-Expandable/dp/B0H2X3K2BP"
    flipkart_64 = "https://www.flipkart.com/motorola-g37-power-pantone-capri-64-gb/p/itmde5e2403ff964"
    flipkart_8 = "https://www.flipkart.com/motorola-g37-power-pantone-impenetrable-128-gb/p/itme156c3f7d6280"
    checked_date = date.fromisoformat(checked)
    market_day = f"{checked_date.day} {checked_date:%b %Y}"
    facts = "".join(
        f'<tr><th scope="row">{escape(label)}</th><td>{escape(value)} '
        f'<a href="{escape(sources[label], quote=True)}">Evidence</a></td></tr>'
        for label, value in specs.items()
    )
    return f"""
<style>
.u15 .moto-power-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .moto-power-table table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .moto-power-table table{{min-width:33rem}}
.u15 .moto-power-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #prices .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #prices .moto-store-links{{display:flex;flex-wrap:wrap;gap:.4rem}}
.u15 #specs summary{{padding:.55rem 0;cursor:pointer}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.42rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<section class="review-box" aria-labelledby="moto-g37-title"><h1 id="moto-g37-title">{name} price in India and variants</h1>
</section>
<section class="review-box" id="prices"><h2>India variants and retailer links</h2>
<div id="india-price-availability" class="moto-power-table" tabindex="0" role="region" aria-label="{name} India variants"><table>
<caption>Match the RAM, storage and colour before ordering</caption>
<thead><tr><th scope="col">RAM + storage</th><th scope="col">Retailer listings</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 64 GB</th><td><a class="compare-button" href="{flipkart_64}">Flipkart · Pantone Capri</a></td></tr>
<tr><th scope="row">4 GB + 128 GB</th><td><a class="compare-button" href="{pack}">Flipkart · Pantone Capri</a></td></tr>
<tr><th scope="row">8 GB + 128 GB</th><td><div class="moto-store-links"><a class="compare-button" href="{flipkart_8}">Flipkart · Pantone Impenetrable</a><a class="compare-button" href="{amazon}">Amazon · Pantone Impenetrable</a></div></td></tr></tbody></table></div>
<p><strong>Earlier market reference:</strong> ₹{model["price_inr"]:,} was the market reference on <time datetime="{checked_date}">{market_day}</time>. This is not a current checkout price. If ₹15,000 is your limit, check the total for your variant before buying.</p>
<p id="buyer-variants">The 128 GB launch variants use UFS 2.2. Don't assume the 64 GB option uses the same storage type. RAM Boost uses storage; it does not increase the phone's physical RAM. <a href="https://www.motorola.in/smartphones/moto-g-family">Motorola India variant listings</a>.</p></section>
<section class="review-box" id="bank-offers"><h2>Bank offers and coupons</h2>
<p>Check the retailer for eligible offers. Compare the base price first and only subtract a discount if it appears in your order summary.</p>
<p id="before-you-pay">Before you pay, confirm the Power model, RAM, storage, seller, warranty and delivery PIN. Only budget for a second charger if you need a spare. <a href="{hub}#budget-cost">Check your checkout total</a>.</p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul>
<li><strong>Useful for:</strong> You spend much of the day away from a socket and would trade a lighter phone for a 7,000 mAh typical battery.</li>
<li>You listen through wired headphones or want stereo speakers without using a headset.</li>
<li>You want a matching wall adapter in the box and wired reverse charging for an occasional accessory top-up.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul>
<li>You want a lighter phone or a sharper Full HD+ screen. This one weighs 215 g and has an HD+ LCD.</li>
<li>You want more than the announced Android 17 upgrade.</li></ul></article></div></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>Motorola India model specifications</caption><tbody>
<tr id="moto-g37-screen"><th scope="row">Display</th><td>{escape(specs["Display"])}</td></tr>
<tr><th scope="row">Processor</th><td>{escape(specs["Chipset"])}</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main · 8 MP front. The other rear module is a light/flicker sensor, not a second camera.</td></tr>
<tr><th scope="row">Battery and charging</th><td>{escape(specs["Battery"])} {escape(specs["Charging"])}</td></tr>
<tr><th scope="row">5G bands and OS</th><td>12 India NR bands listed: n1/n2/n3/n5/n8/n28/n38/n40/n41/n48/n77/n78. {escape(specs["OS"])}</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td>The <a href="{pack}">Pantone Capri 4 GB / 128 GB listing</a> lists a TurboPower 33 W charger, USB-C cable, SIM tool and guides with the handset. It does not list a case. IP64 is for dust and splashes, not immersion.</td></tr></tbody></table>
<details id="source-linked-specs"><summary>Source-linked India specifications (all {len(specs)} fields)</summary>
<div class="moto-power-table" tabindex="0" role="region" aria-label="All sourced {name} specifications"><table><tbody>{facts}</tbody></table></div>
<p>India launch: {escape(model["launch_date"])}. {escape(model["evidence"])}</p></details>
<div id="buyer-faq"><h3>Buyer FAQ</h3>
<details><summary>Does the 33 W charger make the phone charge at 33 W?</summary><p>No. The <a href="{maker}">Motorola India specifications</a> separate the 33 W included adapter from the phone's 30 W charging limit. The 6 W reverse rating is power the phone sends to another compatible device.</p></details>
<details><summary>Will the moto g37 power get Android 17?</summary><p>The <a href="{launch}">India launch announcement</a> promises Android 17 and three years of security updates from the Android 16 launch. That is not proof that a particular device has received the upgrade or that Motorola has named a final patch date.</p></details>
<details><summary>Is it the same as the standard moto g37?</summary><p>No. The <a href="https://www.motorola.in/smartphones-moto-g37/p">standard moto g37</a> lists a 5,200 mAh battery and up to 20 W wired charging. Check that the retailer listing says “power” if you want the larger battery.</p></details></div>
<p id="sources"><a href="{maker}">Motorola India specifications</a> · <a href="{compare}#compare-{MOTO_G37_POWER}">Compare all {len(specs)} specifications</a></p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare Redmi 15 5G if you want the same listed battery capacity with a sharper screen. The iQOO Z10 Lite 5G is lighter at 202 g, with a smaller battery. Check exact checkout prices rather than treating any of these as a current under-₹15,000 deal.</p>
<div class="moto-power-table" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}redmi-15-5g/">Redmi 15 5G</a></th><th scope="col"><a href="{hub}iqoo-z10-lite-5g/">iQOO Z10 Lite 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check retailer price</a></td><td><a href="{hub}redmi-15-5g/#india-price-availability">Check retailer price</a></td><td><a href="{hub}iqoo-z10-lite-5g/#india-price-availability">Check retailer price</a></td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 6400</td><td>Snapdragon 6s Gen 3</td><td>Dimensity 6300</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main · 8 MP front</td><td>50 MP main · 8 MP front</td><td>50 MP main + 2 MP bokeh · 5 MP front</td></tr>
<tr><th scope="row">Battery</th><td>7,000 mAh typical</td><td>7,000 mAh typical</td><td>6,000 mAh typical</td></tr></tbody></table></div>
<p><a href="https://www.mi.com/in/product/redmi-15-5g/specs/">Xiaomi India specifications</a> · <a href="https://www.iqoo.com/in/products/param/z10-lite">iQOO India specifications</a></p></section>
<footer class="price-first-legal"><p>As an Amazon Associate I earn from qualifying purchases.</p></footer>"""


AI_NOVA_2 = "ai-plus-nova-2-5g"
AI_NOVA_2_TITLE = "Ai+ Nova 2 5G price in India: variants and dedicated microSD"
AI_NOVA_2_META = (
    "Check exact Ai+ Nova 2 5G India listings, the dedicated microSD slot, 6,000 mAh "
    "battery and the box charger. Compare two alternatives."
)


def ai_nova_2_detail(model, checked, hub, compare):
    """Expose the existing India evidence without relabeling the price or the charger."""
    name = escape(model["name"])
    specs, sources = model["specs"], model["spec_sources"]
    maker = escape(model["manufacturer"], quote=True)
    exact = escape(sources["Availability"], quote=True)
    hands_on = escape(sources["Charging"], quote=True)
    f64 = "https://www.flipkart.com/ai-nova-2-5g-blue-64-gb/p/itm20a7387042b2c"
    f128 = "https://www.flipkart.com/ai-nova-2-5g-blue-128-gb/p/itmb8204f6c4e198"
    amazon = "https://www.amazon.in/s?k=Ai%2B+Nova+2+5G"
    checked_date = date.fromisoformat(checked)
    market_day = f"{checked_date.day} {checked_date:%b %Y}"
    facts = "".join(
        f'<tr><th scope="row">{escape(label)}</th><td>{escape(value)} '
        f'<a href="{escape(sources[label], quote=True)}">Evidence</a></td></tr>'
        for label, value in specs.items()
    )
    return f"""
<style>
.u15 .nova2-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .nova2-table table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .nova2-table table{{min-width:33rem}}
.u15 .nova2-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #prices .u15-actions{{padding:.3rem .6rem .65rem}}
.u15 #prices .compare-button{{color:#fff}}
.u15 .nova2-prices-heading{{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}}
.nova2-history summary{{min-height:44px;display:inline-flex;align-items:center;gap:.25rem;cursor:pointer}}
.nova2-history-star{{font-size:1.2rem;font-weight:700}}
.nova2-print-note{{display:none}}
#source-linked-specs tbody th{{width:27%;padding-right:1rem;overflow-wrap:normal}}
#source-linked-specs tbody td{{overflow-wrap:anywhere}}
@media(max-width:430px){{
  #source-linked-specs tbody tr{{display:grid;row-gap:.2rem;border-bottom:1px solid #d8dfd6}}
  #source-linked-specs tbody :is(th,td){{width:auto;border:0;padding:.25rem .55rem}}
}}
@media print{{
  .u15 .nova2-table{{overflow:visible!important}}
  .u15 #buyer-comparison .nova2-table table{{min-width:0}}
  .nova2-history{{display:none}}
  .nova2-print-note{{display:block}}
  #source-linked-specs tr{{break-inside:avoid}}
}}
.u15 #specs summary{{padding:.55rem 0;cursor:pointer}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.42rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<section class="review-box" aria-labelledby="nova2-title"><h1 id="nova2-title">{name} price in India and variants</h1></section>
<section class="review-box" id="prices"><h2 class="nova2-prices-heading">Variant prices</h2>
<div id="india-price-availability" class="nova2-table" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>India variants: the Flipkart links open the Blue listings</caption>
<thead><tr><th scope="col">RAM + storage</th><th scope="col">Flipkart listing</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 64 GB</th><td><a href="{f64}">Check price on Flipkart · 4/64 GB</a></td></tr>
<tr><th scope="row">4 GB + 128 GB</th><td><a href="{f128}">Check price on Flipkart · 4/128 GB</a></td></tr>
<tr><th scope="row">6 GB + 128 GB</th><td><a href="{exact}">Check price on Flipkart · 6/128 GB</a></td></tr></tbody></table>
<div class="u15-actions"><a class="compare-button" href="{amazon}">Search on Amazon</a><a href="{maker}">View Ai+ India specifications</a></div></div>
<p id="buyer-variants">Match the physical RAM and internal storage in the listing. The reviewed Blue 6 GB / 128 GB pack is AIN268BLU5. Dynamic RAM uses storage; it does not give the phone more physical RAM.</p>
<details class="nova2-history"><summary><span>Earlier market reference: ₹{model["price_inr"]:,} · <time datetime="{checked_date}">{market_day}</time></span><span class="nova2-history-star" aria-label="price note">*</span></summary>
<p>* This is not today’s checkout price. Check the exact variant on Flipkart for today’s price.</p></details>
<p class="nova2-print-note">Earlier market reference: ₹{model["price_inr"]:,} · <time datetime="{checked_date}">{market_day}</time>*<br>* This is not today’s checkout price. Check the exact variant on Flipkart for today’s price.</p>
</section>
<section class="review-box" id="bank-offers"><h2>Bank offers and coupons</h2>
<p>Check the retailer listing for bank offers or coupons. Count a discount only if it appears in the order summary for your card and variant.</p>
<p id="before-you-pay">Match “Nova 2 5G”, not Power, Pro, Neo or Ultra. Confirm your PIN, seller and final price. The checked box already lists a charger; only add another if you need it. <a href="{hub}#budget-cost">Check your checkout total</a>.</p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul>
<li><strong>Useful for:</strong> You want both your personal and work SIMs in the phone while keeping photos or offline video on a separate microSD card. Ai+ lists up to 1 TB.</li>
<li>You use wired earphones and want a 3.5 mm jack.</li>
<li>You want a charger, case and screen-protector film listed in the reviewed pack.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul>
<li>You want a sharper Full HD+ screen for small text. The Nova 2 5G has an HD+ display.</li>
<li>You want faster plug-in top-ups with the included charger or a longer update schedule confirmed by the maker. The adapter is rated 10 W, and Ai+ did not specify a model-specific update period in the sources checked.</li></ul></article></div></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model specifications with source notes</caption><tbody>
<tr id="nova2-screen"><th scope="row">Display</th><td>{escape(specs["Display"])}</td></tr>
<tr><th scope="row">Processor</th><td>{escape(specs["Chipset"])}</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main · 8 MP front. Ai+ lists Full HD rear video; a <a href="{hands_on}">hands-on report</a> describes 4K on its own unit.</td></tr>
<tr><th scope="row">Battery and charging</th><td>{escape(specs["Battery"])} {escape(specs["Charging"])}</td></tr>
<tr><th scope="row">5G bands and OS</th><td>{escape(specs["Network"])} {escape(specs["OS"])}</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td>The <a href="{exact}">Blue 6/128 GB pack</a> lists the 10 W adapter, USB-C cable, case, protector film and SIM tool with the handset. IP64 covers dust and splashes, not immersion.</td></tr>
</tbody></table>
<details id="source-linked-specs"><summary>Source-linked India specifications (all {len(specs)} fields)</summary>
<div class="nova2-table" tabindex="0" role="region" aria-label="All sourced {name} specifications"><table><tbody>{facts}</tbody></table></div>
<p>India launch: {escape(model["launch_date"])}. {escape(model["evidence"])} <a href="{escape(model["source"], quote=True)}">Ai+ India product community page</a>.</p></details>
<div id="buyer-faq"><h3>Buyer FAQ</h3>
<details><summary>Can I use two SIMs and a microSD card together?</summary><p>Yes. <a href="{maker}">Ai+ India</a> lists dual nano-SIM and a dedicated microSD slot for cards up to 1 TB. The microSD card adds file storage, not physical RAM.</p></details>
<details><summary>Does the Ai+ Nova 2 5G include an 18 W charger?</summary><p>No. The <a href="{exact}">checked Flipkart pack</a> lists a 10 W charger. <a href="{hands_on}">FoneArena's India hands-on</a> reports up to 18 W input with compatible equipment.</p></details>
<details><summary>How long do Android and security updates last?</summary><p>It launched on Android 16. <a href="{escape(sources["Support"], quote=True)}">91mobiles</a> reports one year of OS updates and two years of security updates. Ai+ did not give a model-specific term or cutoff in the sources checked.</p></details></div>
<p id="sources"><a href="{maker}">Ai+ India model specifications</a> · <a href="{compare}#compare-{AI_NOVA_2}">Compare all {len(specs)} specifications</a></p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>If you need 8 GB + 128 GB (physical RAM and internal storage), compare the realme 14x 5G for faster listed wired charging or the Mivi One 5G for its stated Android upgrade path. Check the tray separately if keeping both SIMs with a microSD card is a must.</p>
<div class="nova2-table" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}realme-14x-5g/">realme 14x 5G</a></th><th scope="col"><a href="{hub}mivi-one-5g/">Mivi One 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#prices">Check today’s price at retailers</a></td><td><a href="{hub}realme-14x-5g/#prices">Check today’s price at retailers</a></td><td><a href="{hub}mivi-one-5g/#prices">Check today’s price at retailers</a></td></tr>
<tr><th scope="row">Processor</th><td>UNISOC T8200</td><td>Dimensity 6300</td><td>Snapdragon 4 Gen 2</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main · 8 MP front</td><td>50 MP main · 8 MP front</td><td>50 MP main · 8 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh listed</td><td>6,000 mAh typical</td><td>6,000 mAh listed</td></tr></tbody></table></div>
<p><a href="https://www.realme.com/in/realme-14x-5g/specs">realme India specifications</a> · <a href="https://www.mivi.in/mivi-one">Mivi India specifications</a></p></section>"""


REDMI_A7_PRO = "redmi-a7-pro-5g"
REDMI_A7_PRO_TITLE = "Redmi A7 Pro 5G price in India: variants and six years of security"
REDMI_A7_PRO_META = (
    "Compare Redmi A7 Pro 5G India variants, the dated Xiaomi and retailer references, "
    "six years of security updates and the included 15 W charger."
)


def redmi_a7_pro_detail(model, checked, hub, compare):
    """Keep the Xiaomi screenshot and market research as separate dated evidence."""
    name = escape(model["name"])
    specs, sources = model["specs"], model["spec_sources"]
    maker = escape(model["manufacturer"], quote=True)
    faq = escape(sources["Audio"], quote=True)
    store = escape(sources["Availability"], quote=True)
    flipkart = "https://www.flipkart.com/redmi-a7-pro-5g-sunset-orange-64-gb/p/itm2b8887bb48157"
    checked_date = date.fromisoformat(checked)
    market_day = f"{checked_date.day} {checked_date:%b %Y}"
    extras = model.get("spec_source_extras", {})
    facts = "".join(
        f'<tr><th scope="row">{escape(label)}</th><td>{escape(value)} '
        f'<a href="{escape(sources[label], quote=True)}">Evidence</a>'
        + "".join(f' · <a href="{escape(url, quote=True)}">Retailer specification</a>' for url in extras.get(label, ()))
        + '</td></tr>' for label, value in specs.items()
    )
    return f"""
<style>
.u15 .redmi-a7-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .redmi-a7-table table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .redmi-a7-table table{{min-width:33rem}}
.u15 .redmi-a7-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #prices .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #specs summary{{padding:.55rem 0;cursor:pointer}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.42rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<section class="review-box" aria-labelledby="redmi-a7-title"><h1 id="redmi-a7-title">{name} price in India and variants</h1>
<p>Start with the exact India variant. Xiaomi lists six years of security updates, but check the store total before counting this as a phone under ₹15,000.</p></section>
<section class="review-box" id="prices"><h2>{name} price and India variants</h2>
<div id="india-price-availability" class="redmi-a7-table" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>India memory pairs; check the current price for the same colour and storage</caption>
<thead><tr><th scope="col">Variant</th><th scope="col">Flipkart listing</th><th scope="col">Amazon listing</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 64 GB</th><td><a href="{flipkart}">Sunset Orange listing</a></td><td>Not verified</td></tr>
<tr><th scope="row">4 GB + 128 GB</th><td>Exact listing not verified here</td><td>Not verified</td></tr>
<tr><th scope="row">6 GB + 128 GB</th><td>Exact listing not verified here</td><td>Not verified</td></tr></tbody></table></div>
<p class="price-first-ctas"><a class="compare-button" href="{flipkart}">Check price on Flipkart (4/64 GB)</a> · <a href="{store}">Choose a variant at Xiaomi India</a></p>
<p id="buyer-variants">Both 128 GB versions have the same storage; the 6 GB one adds physical RAM. Xiaomi lists LPDDR4X and UFS 2.2. Virtual RAM uses storage. The reviewed Flipkart listing identifies model 26020RN1AI. Match the colour and memory on the actual store page.</p>
<details id="redmi-store-price"><summary>Earlier store and market records ★</summary><p>Xiaomi India's Black 4 GB / 64 GB listing showed ₹15,999, above the ₹15,000 budget, on <time datetime="2026-12-12">12 Dec 2026</time>. This is not the current checkout price.</p><p>₹{model["price_inr"]:,} on <time datetime="{checked_date}">{market_day}</time>. Older market reference only. It is not a quote for a specific store or variant today.</p></details></section>
<section class="review-box" id="bank-offers"><h2>Lowest price with bank offers and coupons</h2>
<p>No instant card discount or coupon is confirmed for the checked listings. Compare the base price, then count a discount only when it appears in the store's order summary.</p>

<p id="before-you-pay">Confirm seller, warranty, stock, delivery PIN and final amount. Make sure the name says 5G: the <a href="https://www.mi.com/in/product/redmi-a7-pro/specs/">4G namesake</a> also lists 6,300 mAh typical, so the battery figure alone cannot distinguish them. <a href="{hub}#budget-cost">Check your checkout total</a>.</p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul>
<li><strong>Useful for:</strong> You want a budget 5G model with a published update commitment. Xiaomi lists four years of Android updates and six years of security updates.</li>
<li>You like a large screen for messaging and browsing.</li>
<li>You want to keep wired earphones and have a charger included.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul>
<li>₹15,000 is a hard limit and your exact checkout price goes over it.</li>
<li>You prefer a sharper Full HD+ screen or quicker top-ups. This is HD+ and charges at up to 15 W.</li></ul></article></div></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India 5G model specifications</caption><tbody>
<tr id="redmi-a7-screen"><th scope="row">Display</th><td>6.9-inch HD+, up to 120 Hz and 800 nits peak per Xiaomi India. The <a href="{flipkart}">checked retailer specification</a> gives 720 × 1600 pixels; 120 Hz does not make it Full HD+.</td></tr>
<tr><th scope="row">Processor</th><td>{escape(specs["Chipset"])} {escape(specs["GPU"])}</td></tr>
<tr><th scope="row">Camera</th><td>32 MP main · 8 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>{escape(specs["Battery"])} {escape(specs["Charging"])}</td></tr>
<tr><th scope="row">5G bands and OS</th><td>Eight listed NR bands: n1/n3/n5/n8/n28/n40/n41/n78. Android 16 with HyperOS 3.0 at launch.</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td>{escape(specs["Box contents"])} {escape(specs["Durability"])}</td></tr>
</tbody></table>
<details id="source-linked-specs"><summary>Source-linked India specifications (all {len(specs)} fields)</summary>
<div class="redmi-a7-table" tabindex="0" role="region" aria-label="All sourced {name} specifications"><table><tbody>{facts}</tbody></table></div>
<p>{escape(model["evidence"])}</p></details>
<div id="buyer-faq"><h3>Buyer FAQ</h3>
<details><summary>How long does the Redmi A7 Pro 5G get updates?</summary><p><a href="{faq}">Xiaomi India</a> lists four years of Android updates and six years of security updates. It does not give an exact final patch date or patch schedule for this model.</p></details>
<details><summary>Is the charger included, and what does 7.5 W mean?</summary><p><a href="{maker}">Xiaomi India</a> lists a 15 W adapter in the box and a 15 W phone charging limit. Up to 7.5 W wired reverse charging is power the phone sends to a compatible device, not its own charging speed.</p></details>
<details><summary>Can I use two SIMs and a microSD card at once?</summary><p>The <a href="{maker}">India spec sheet</a> lists dual 5G SIM support and microSD expansion up to 2 TB, but does not specify the tray layout. If you need all three at once, ask to see the exact tray before buying.</p></details>
<details><summary>Does it have stereo speakers?</summary><p>The <a href="{faq}">India FAQ</a> says the speaker is mono. Use that model-specific answer rather than the stereo heading in the spec table.</p></details></div>
<p id="sources"><a href="{maker}">Xiaomi India specifications</a> · <a href="{compare}#compare-{REDMI_A7_PRO}">Compare all {len(specs)} specifications</a></p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare OPPO A6x 5G for faster listed wired charging, or Boltt ACE 5G if you want another model with a published security commitment. Match the variant and check what you would pay today.</p>
<div class="redmi-a7-table" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}oppo-a6x-5g/">OPPO A6x 5G</a></th><th scope="col"><a href="{hub}boltt-ace-5g/">Boltt ACE 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#prices">Check today’s store price</a></td><td><a href="{hub}oppo-a6x-5g/#prices">Check today’s store price</a></td><td><a href="{hub}boltt-ace-5g/#prices">Check today’s store price</a></td></tr>
<tr><th scope="row">Processor</th><td>UNISOC T8300 5G</td><td>Dimensity 6300</td><td>UNISOC T8200</td></tr>
<tr><th scope="row">Camera</th><td>32 MP main · 8 MP front</td><td>13 MP main · 5 MP front</td><td>64 MP main · 8 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,300 mAh typical</td><td>6,500 mAh typical</td><td>6,000 mAh listed</td></tr></tbody></table></div>
<p><a href="https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/">OPPO India specifications</a> · <a href="https://boltt.com/products/ace-5g">Boltt India specifications</a></p></section>"""


VIRAT_PRO_TITLE = "Lava Virat V1 Pro 5G price in India: 6/128 GB and charger in box"
VIRAT_PRO_META = (
    "Check the Lava Virat V1 Pro 5G 6 GB / 128 GB India variant, dated Flipkart price, "
    "included charger, key specs and two alternatives."
)


def virat_pro_detail(model, hub, compare):
    """One India handset, two colours; preserve historical evidence and the pack distinction."""
    from python.phone_buyer_rollout import VIRAT_PRO_SKU

    name = escape(model["name"])
    specs, sources = model["specs"], model["spec_sources"]
    extras = model.get("spec_source_extras", {})
    midnight = "https://www.flipkart.com/lava-virat-v1-pro-5g-sikkim-midnight-128-gb/p/itmbb34c4f1a7a89"
    unboxing = escape(sources["Rear camera"], quote=True)
    maker = "https://www.lavamobiles.com/smartphones/virat-v1-pro-5g"
    bands = "n1/n3/n5/n8/n28/n40/n41/n77/n78"
    launch = "https://www.youtube.com/watch?v=itsFg2L-MhA"
    launch_day = "https://www.youtube.com/watch?v=xjT9E62UYyU"
    facts = []
    for label, value in specs.items():
        rendered = escape(value)
        if label == "Availability":
            rendered = '<a href="#india-price-availability">See the dated Spiti Frost listing above</a>. Current checkout and stock are not confirmed.'
        elif label == "Network":
            rendered = f"LXX527 lists 5G, 4G LTE/VoLTE, 3G and 2G. Lava lists 5G bands {bands} for the Pro 5G."
        elif label == "Box contents":
            rendered = ('The reviewed Spiti Frost listing includes the handset, USB-C cable, charger, SIM ejector and back cover. '
                        'Lava India lists an 18 W adapter for the Pro 5G, also seen in a Sikkim Midnight unboxing. The exact Spiti Frost retailer listing does not state adapter wattage.')
        if label == "Support":
            rendered += " Reported at launch; no exact last patch date confirmed."
        links = [f'<a href="{escape(sources[label], quote=True)}">Evidence</a>'] + [
            f'<a href="{escape(url, quote=True)}">Additional evidence</a>' for url in extras.get(label, ())
        ]
        if label in {"Network", "Box contents"}:
            links.append(f'<a href="{maker}">Lava India specifications</a>')
        facts.append(f'<tr><th scope="row">{escape(label)}</th><td>{rendered} {" · ".join(links)}</td></tr>')
    return f"""
<style>
.u15 .virat-pro-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .virat-pro-table table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .virat-pro-table table{{min-width:32rem}}
.u15 .virat-pro-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-retailers .compare-button,.u15 #prices .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff;margin:.3rem 0}}
.u15 #specifications summary{{padding:.55rem 0;cursor:pointer}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<section class="review-box" aria-labelledby="virat-pro-title"><h1 id="virat-pro-title">{name} price in India and variants</h1>
</section>
<section class="review-box" id="prices"><h2>{name} price and India variants</h2>
<div id="india-price-availability" class="virat-pro-table" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>India 6 GB / 128 GB variants by colour</caption>
<thead><tr><th scope="col">India variant</th><th scope="col">Where to check today’s price</th></tr></thead>
<tbody><tr><th scope="row">6 GB + 128 GB · Spiti Frost</th><td><a class="compare-button" href="{VIRAT_PRO_SKU}">Check Spiti Frost on Flipkart</a></td></tr>
<tr><th scope="row">6 GB + 128 GB · Sikkim Midnight</th><td><a class="compare-button" href="{midnight}">Check Sikkim Midnight on Flipkart</a></td></tr></tbody></table></div>
<p><strong>Earlier Flipkart listing:</strong> Spiti Frost 6 GB / 128 GB was ₹{model["price_inr"]:,} (Truenet Commerce, <time datetime="2026-12-12">12 December 2026</time>). This is not today’s checkout price.</p>
<p id="buyer-variants">Both exact Flipkart listings identify LXX527. Both colours have 6 GB physical RAM and 128 GB storage. The extra virtual RAM uses that storage. The <a href="{launch_day}">Lava Mobiles launch announcement</a> dated the India launch to 24 August 2026; sales started 31 August.</p>
<details><summary>★ Historical launch offer (not a current price)</summary><p><a href="{launch}">Lava Mobiles advertised ₹13,999 at launch</a> with offer terms. That is not the base price or an active discount today.</p></details></section>
<section class="review-box" id="buyer-retailers"><h2>Lowest price with bank offers and coupons</h2>
<p>No active bank discount or coupon is confirmed for the checked variant. Use the retailer’s base price and deduct a discount only if it appears in your order summary.</p>
<p><a class="compare-button" href="{VIRAT_PRO_SKU}">Check latest price on Flipkart</a></p>
<p id="before-you-pay">Match the Pro 5G name and colour, then check the seller, warranty, PIN delivery and final payable amount. <a href="{hub}#budget-cost">Check your checkout total</a>.</p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want a 6,000 mAh battery without budgeting for a separate charger. The Spiti Frost listing includes one; capacity alone does not tell you runtime.</li>
<li>You want 128 GB and 6 GB of physical RAM with a Unisoc T8200.</li>
<li>You want 120 Hz scrolling and a 3.5 mm jack for wired earphones.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>You want sharper text or quicker top-ups. The screen is HD+, not Full HD+, and the phone takes up to 18 W.</li>
<li>You want a longer update promise. India launch material lists one Android upgrade and two years of security updates.</li></ul></article></div></section>
<section class="review-box" id="specifications"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model LXX527</caption><tbody>
<tr><th scope="row">Display</th><td>6.75-inch HD+ LCD, 720 × 1600 pixels, up to 120 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>UNISOC T8200 · {escape(specs["GPU"])} <a href="{UNISOC}">Chipmaker specifications</a></td></tr>
<tr><th scope="row">Camera</th><td>50 MP main · 8 MP front. A dedicated ultrawide is not listed in the reviewed India variant.</td></tr>
<tr><th scope="row">Battery and charging</th><td>6,000 mAh listed. USB-C wired input up to 18 W.</td></tr>
<tr><th scope="row">5G bands and OS</th><td><a href="{maker}">Lava India</a> lists 5G bands {bands}. Android 16 at launch.</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td><a href="{VIRAT_PRO_SKU}">Spiti Frost listing</a>: handset, charger, USB-C cable, SIM pin and back cover. <a href="{maker}">Lava India</a> lists an 18 W adapter in the Pro 5G box. A <a href="{unboxing}">Sikkim Midnight unboxing</a> also showed one. The Spiti Frost listing does not state its adapter wattage. IP64 splash protection, not for immersion.</td></tr>
</tbody></table>
<details id="source-linked-specs"><summary>Source-linked India specifications (all {len(specs)} fields)</summary>
<div class="virat-pro-table" tabindex="0" role="region" aria-label="All sourced {name} specifications"><table><tbody>{"".join(facts)}</tbody></table></div>
<p>{escape(model["evidence"])}</p></details>
<div id="buyer-faq"><h3>Buyer FAQ</h3>
<details><summary>Does the Lava Virat V1 Pro 5G include a charger?</summary><p>Yes, the exact Spiti Frost listing includes a charger. It does not give its wattage. FoneArena saw an 18 W charger in a Sikkim Midnight box; 18 W is also the phone’s listed charging limit.</p></details>
<details><summary>Can I use two SIMs and a microSD card together?</summary><p><a href="{maker}">Lava India</a> lists a hybrid tray: two nano-SIMs or one nano-SIM and a microSD card. Flipkart uses both hybrid and dedicated to describe the tray; do not count on using all three together.</p></details>
<details><summary>Is it the same as the Lava Virat V1 5G?</summary><p>No. This is the Pro 5G, LXX527, with 6 GB physical RAM and a 50 MP main camera. The <a href="{hub}lava-virat-v1-5g/">standard Virat V1 5G</a> reviewed here has 4 GB physical RAM and a 13 MP main camera.</p></details></div>
<p><a href="{compare}#compare-lava-virat-v1-pro-5g">Compare all {len(specs)} specifications</a>. Coupon World did not lab-test this phone. Being in the guide does not confirm it currently costs under ₹15,000.</p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Check the standard Virat V1 if you can give up some RAM. Check Ai+ Nova 2 if you need a maker-listed separate memory-card slot.</p>
<div class="virat-pro-table" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}lava-virat-v1-5g/">Lava Virat V1 5G</a></th><th scope="col"><a href="{hub}ai-plus-nova-2-5g/">Ai+ Nova 2 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="{VIRAT_PRO_SKU}">Check today’s price on Flipkart</a></td><td><a href="{hub}lava-virat-v1-5g/#india-price-availability">Check retailer options</a></td><td><a href="{hub}ai-plus-nova-2-5g/#prices">Check retailer options</a></td></tr>
<tr><th scope="row">Processor</th><td>UNISOC T8200</td><td>UNISOC T8200</td><td>UNISOC T8200</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main · 8 MP front</td><td>13 MP main · 5 MP front</td><td>50 MP main · 8 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh listed</td><td>6,000 mAh listed</td><td>6,000 mAh listed</td></tr></tbody></table></div></section>"""


def smart20_detail(model, hub, compare, artwork_caption):
    """India X6840 only: distinguish the manufacturer listing from checkout and the box adapter from input."""
    name = escape(model["name"])
    specs, sources = model["specs"], model["spec_sources"]
    maker = escape(model["manufacturer"], quote=True)
    by_variant = {url.rsplit("=", 1)[-1]: (price, escape(url, quote=True)) for _, _, price, _, url in model["offers"]}
    orange64, orange64_url = by_variant["52573777232148"]
    orange128, orange128_url = by_variant["52573777264916"]
    black64, black64_url = by_variant["52573777297684"]
    flip = "https://www.flipkart.com/infinix-smart-20-polaris-titanium-128-gb/p/itmf761cd49f9162"
    flip64 = "https://www.flipkart.com/infinix-smart-20-sunlike-orange-64-gb/p/itmf761cd49f9162?pid=MOBHNMEEHHA6JFGF"
    facts = []
    for label, raw in specs.items():
        value = escape(raw)
        if label == "Availability":
            value = '<a href="#smart20-listing">See the dated Infinix India listing above</a>. No checkout total confirmed.'
        elif label == "Front camera":
            value += f' The <a href="{flip}">Polaris Titanium 4/128 retailer listing</a> says fixed focus, so front autofocus on that retailer pack is not confirmed.'
        if label == "Box contents":
            value += f' The <a href="{maker}">maker lists the 10 W adapter</a> independently of that review.'
        facts.append(f'<tr><th scope="row">{escape(label)}</th><td>{value} <a href="{escape(sources[label], quote=True)}">Evidence</a></td></tr>')
    return f"""
<style>
.u15 .smart20-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .smart20-table table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .smart20-table table{{min-width:33rem}}
.u15 .smart20-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #prices .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #prices .compare-button{{white-space:normal;padding:.2rem .6rem}}
.u15 .smart20-launch > summary{{cursor:pointer;padding:.4rem 0}}
.u15 .smart20-launch > summary::marker{{font-size:0}}
@media print{{.u15 .smart20-table{{overflow:visible}}.u15 #buyer-comparison .smart20-table table{{min-width:0}}.u15 .smart20-launch::details-content{{content-visibility:visible}}}}
.u15 #specs summary{{padding:.55rem 0;cursor:pointer}}
.u15 .review-hero h1{{color:#fff}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<section class="review-hero"><div><h1>{name} price in India and variants</h1>
<p>India model X6840: 4G only, with a 6.78-inch 120 Hz screen in a 7.7 mm body.</p></div>
<figure><img src="/assets/phone-illustrations/india-budget-audit-3d.webp" width="640" height="480" decoding="async" alt="Generic 3D smartphone illustration"></figure></section>
<section class="review-box" id="prices"><h2>{name} price and India variants</h2>
<div class="smart20-table" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>India variants and retailer links</caption>
<thead><tr><th scope="col">RAM and storage</th><th scope="col">Retailer listing</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 64 GB · Sunlike Orange</th><td><a class="compare-button" href="{flip64}">Check 4/64 GB on Flipkart</a></td></tr>
<tr><th scope="row">4 GB + 128 GB · Polaris Titanium</th><td><a class="compare-button" href="{flip}">Check 4/128 GB on Flipkart</a></td></tr></tbody></table></div>
<p id="buyer-variants">Both have 4 GB physical RAM. Choose 128 GB if you need more space for downloads. Both use eMMC and have a dedicated microSD slot for up to 2 TB. Match X6840, not Smart 20 HD.</p>
<div id="smart20-listing">
<p><strong>Infinix India records · <time datetime="2026-12-12">12 Dec 2026 IST</time> · out of stock (Notify me)</strong></p>
<ul><li><a href="{orange64_url}">Sunlike Orange 4/64 · ₹{orange64:,}</a></li><li><a href="{black64_url}">Shadow Black 4/64 · ₹{black64:,}</a></li><li><a href="{orange128_url}">Sunlike Orange 4/128 · ₹{orange128:,}</a></li></ul>
<p>No retailer checkout or delivery PIN was verified.</p></div>
<details class="smart20-launch"><summary>★ Historical launch price (not a current offer)</summary>
<p><a href="{escape(model["launch_source"], quote=True)}">India launch coverage</a>: {escape(model["launch_date"])}; first sale {escape(model["sale_date"])}. {escape(model["launch_price"])}</p></details></section>
<section class="review-box" id="bank-offers"><h2>Bank offers and coupons</h2>
<p>Check your exact listing for an eligible card discount or coupon. A no-cost EMI offer is not an instant discount; compare the final total and fees.</p>
<p id="before-you-pay">Verify the colour and memory on the product page, then enter your PIN and check stock, seller, warranty and the payable total. <a href="{hub}#budget-cost">Check your checkout total</a>.</p></section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want a large 6.78-inch screen with up to 120 Hz for scrolling, but a body only 7.7 mm thick.</li>
<li>You use calls, messaging and browsing on 4G and do not need a 5G connection.</li>
<li>You want room for a memory card without giving up either nano-SIM slot.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>You want 5G or sharper Full HD+ text; this model is 4G only with an HD+ screen.</li>
<li>You want rapid top-ups from the supplied adapter or a published Android update commitment. The box adapter is 10 W; Infinix India does not state a model-specific update term.</li></ul></article></div></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>Infinix India model X6840</caption><tbody>
<tr><th scope="row">Display</th><td>6.78-inch HD+ IPS LCD, 720 × 1576, up to 120 Hz and 700 nits HBM.</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Helio G81 Ultimate · Mali-G52.</td></tr>
<tr><th scope="row">Camera</th><td>8 MP rear with autofocus · 8 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>5,200 mAh typical; up to 15 W wired input and up to 5 W reverse wired charging.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>None: 4G/3G/2G mobile only. Android 16 with XOS 16.</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td><a href="{maker}">Infinix India</a> confirms the 10 W charger. An India review listed a case and USB-A to USB-C cable in its unit; verify your exact pack. IP64 covers lab splash and dust tests, not immersion.</td></tr>
</tbody></table>
<details id="source-linked-specs"><summary>Source-linked India specifications (all {len(specs)} fields)</summary>
<div class="smart20-table" tabindex="0" role="region" aria-label="All sourced {name} specifications"><table><tbody>{"".join(facts)}</tbody></table></div><p>{escape(model["evidence"])}</p></details>
<div id="buyer-faq"><h3>Buyer FAQ</h3>
<details><summary>Does the Infinix Smart 20 include a charger?</summary><p>Yes. The included adapter is 10 W. The phone can take up to 15 W with compatible equipment. The 5 W reverse figure describes charging an accessory from the phone.</p></details>
<details><summary>Does the Smart 20 support 5G?</summary><p>No. The X6840 India spec sheet lists 4G/3G/2G. A router’s 5 GHz Wi-Fi band is separate from mobile 5G.</p></details>
<details><summary>Does 120 Hz mean Full HD+?</summary><p>No. The display is 720 × 1576 (HD+). Refresh rate can make scrolling look smoother but does not increase resolution or promise a particular game frame rate.</p></details>
<details><summary>What is UltraLink offline contact?</summary><p>Infinix advertises up to 1 km for the feature. That is a maker maximum, not a guaranteed range or a replacement for calls on your mobile network.</p></details></div>
<p id="sources"><a href="{maker}">Infinix India X6840 specifications</a> · <a href="{escape(model["stock_evidence"], quote=True)}">Infinix India variant record</a> · <a href="{compare}#compare-infinix-smart-20-4g">Compare all {len(specs)} specifications</a>.</p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Check Karbonn Rebel 4G for a larger listed battery, or Infinix Note 50X 5G for mobile 5G and a higher listed charging limit. Battery capacity alone does not establish runtime.</p>
<div class="smart20-table" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}karbonn-rebel-4g/">Karbonn Rebel 4G</a></th><th scope="col"><a href="{hub}infinix-note-50x-5g/">Infinix Note 50X 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#prices">Check retailer options</a></td><td><a href="{hub}karbonn-rebel-4g/#prices">Check retailer options</a></td><td><a href="{hub}infinix-note-50x-5g/#india-price-availability">Check retailer options</a></td></tr>
<tr><th scope="row">Processor</th><td>Helio G81 Ultimate</td><td>Helio G81</td><td>Dimensity 7300 Ultimate</td></tr>
<tr><th scope="row">Camera</th><td>8 MP rear · 8 MP front</td><td>50 MP main · 5 MP front</td><td>50 MP main · 8 MP front</td></tr>
<tr><th scope="row">Battery</th><td>5,200 mAh typical</td><td>7,000 mAh listed</td><td>5,500 mAh typical</td></tr></tbody></table></div></section>
<p class="muted">{escape(artwork_caption)} Coupon World did not lab-test the phone.</p>"""


def bold_n2_5g_detail(model, checked, hub, compare, artwork_caption):
    """Keep the original India evidence; never present a listing as a checked price."""
    from python.phone_box_protection import DATA as box_path
    import json

    name = escape(model["name"])
    specs, sources = model["specs"], model["spec_sources"]
    launch = escape(model["source"], quote=True)
    launch_video = escape(model["launch_source"], quote=True)
    sale = "https://techarcinsights.com/industry-updates/lava-bold-n2-5g-goes-live-on-amazon-on-june-9-at-inr-11999/"
    pack = json.loads(box_path.read_text(encoding="utf-8"))["exact|lava-bold-n2-5g"]
    pack_source = escape(pack["source"], quote=True)
    flip = "https://www.flipkart.com/lava-bold-n2-5g-billionaire-blue-64-gb/p/itm8645d1f65952e"
    amazon = escape(next(row[4] for row in model["offers"] if row[0].startswith("Amazon India") and row[1] == "4 GB / 128 GB"), quote=True)
    amazon64 = "https://www.amazon.in/dp/B0GZQDHYMD"
    rows = "".join(
        f'<tr><th scope="row">{escape(label)}</th><td>{escape(value)} '
        f'<a href="{escape(sources[label], quote=True)}">Evidence</a></td></tr>'
        for label, value in specs.items()
    )
    return f"""
<style>
.u15 .bold-n2-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .bold-n2-table table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 #buyer-comparison .bold-n2-table table{{min-width:32rem}}
.u15 .bold-n2-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #prices .bold-n2-link{{display:inline-flex;align-items:center;min-height:44px}}
.u15 .bold-n2-history > summary{{cursor:pointer;padding:.55rem 0}}
.u15 .bold-n2-history > summary::marker{{font-size:0}}
.u15 .bold-n2-history > summary:focus-visible{{outline:2px solid currentColor;outline-offset:3px}}
@media print{{.u15 .bold-n2-history::details-content{{content-visibility:visible}}.u15 #buyer-comparison .bold-n2-table table{{min-width:0}}}}
.u15 #specs summary{{padding:.55rem 0;cursor:pointer}}
@media(max-width:520px){{.u15 #prices :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<section class="review-hero"><div><h1>{name} price in India and variants</h1>
<p>The India launch model pairs 5G with a listed 6,000 mAh battery. This is the 5G model, not the Bold N2 4G or Bold N2 Lite.</p></div>
<figure><img src="/assets/phone-illustrations/india-budget-audit-3d.webp" width="640" height="480" decoding="async" alt="Generic 3D smartphone illustration"></figure></section>
<section class="review-box" id="prices"><h2>{name} price and India variants</h2>
<div class="bold-n2-table" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>Billionaire Blue · retailer price checks</caption>
<thead><tr><th scope="col">Variant</th><th scope="col">Flipkart</th><th scope="col">Amazon</th></tr></thead>
<tbody><tr><th scope="row">4 GB / 64 GB</th><td><a class="bold-n2-link" href="{flip}">Check price on Flipkart</a></td><td><a class="bold-n2-link" href="{amazon64}" rel="sponsored nofollow">Check price on Amazon (64 GB)</a></td></tr>
<tr><th scope="row">4 GB / 128 GB</th><td>No matching listing verified</td><td><a class="bold-n2-link" href="{amazon}" rel="sponsored nofollow">Check price on Amazon (128 GB)</a></td></tr></tbody></table></div>
<p id="buyer-variants"><strong>No verified current price.</strong> The 64 GB launch pack and the separate 128 GB Amazon listing both identify 4 GB of physical RAM. Check the selected storage and box contents before ordering. Flipkart’s chipset fields conflict, so use the Lava source below for the processor.</p>
<details id="bold-n2-launch-price" class="bold-n2-history"><summary>★ Historical launch prices</summary>
<p><a href="{launch_video}">Lava Mobiles official launch video</a>: {escape(model["launch_date"])}. First sale: {escape(model["sale_date"])}. {escape(model["launch_price"])}</p>
<p>{escape(model["stock_note"])}</p>
<p>Previous review: <time datetime="{escape(checked)}">{escape(checked)}</time> IST. No price, stock or delivery PIN was verified at checkout.</p></details></section>
<section class="review-box" id="bank-offers"><h2>Bank offers and coupons</h2>
<p>No instant card discount or coupon is confirmed for either exact variant. Check the base price and final payable total before counting any discount.</p>
<p>As an Amazon Associate I earn from qualifying purchases. <a href="/guides/about-coupon-world/#privacy">About, affiliate disclosure and privacy</a>.</p>
</section>
<section class="review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="review-grid"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want 5G with a listed 6,000 mAh battery for everyday use.</li>
<li>You want a large 6.75-inch screen with up to 120 Hz for scrolling.</li>
<li>You want to choose between the original 64 GB pack and a separately listed 128 GB variant. Both are listed with 4 GB of physical RAM.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>You want sharper Full HD+ text; this display is HD+.</li>
<li>You need quick top-ups from the supplied adapter or a documented Android upgrade promise. The launch box has 10 W, and the upgrade term was not stated.</li></ul></article></div></section>
<section class="review-box" id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>Reviewed India model; short list</caption><tbody>
<tr><th scope="row">Display</th><td>6.75-inch HD+ notch display, up to 120 Hz. Exact pixel count not stated by Lava in the reviewed release.</td></tr>
<tr><th scope="row">Processor</th><td>UNISOC T8200 · Arm Mali-G57 MC2 @ 850 MHz (<a href="{UNISOC}">chipmaker specification</a>).</td></tr>
<tr><th scope="row">Camera</th><td>13 MP rear · 5 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>6,000 mAh listed; up to 18 W wired input.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>Mobile 5G and Android 16 at launch. Exact India band list not verified from the release.</td></tr>
<tr id="box-and-protection"><th scope="row">In the box</th><td>The <a href="{pack_source}">published India launch note</a> lists a 10 W wall adapter, USB-C cable and protective cover for the 4/64 GB pack. The 4/128 GB seller box was not verified. IP64 is for dust and splash tests, not immersion.</td></tr>
</tbody></table>
<details id="source-linked-specs"><summary>Source-linked India specifications (all {len(specs)} fields)</summary>
<div class="bold-n2-table" tabindex="0" role="region" aria-label="All sourced {name} specifications"><table><tbody>{rows}</tbody></table></div><p>{escape(model["evidence"])}</p></details>
<p id="before-you-pay">Match “Bold N2 5G”, storage and colour, then check the seller, warranty and delivery to your PIN. <a href="{hub}#budget-cost">Check your checkout total</a>.</p>
<div id="buyer-faq"><h3>Buyer FAQ</h3>
<details><summary>Does the Lava Bold N2 5G include an 18 W charger?</summary><p>No for the documented 4/64 GB launch pack: it lists a 10 W adapter. The 18 W input is the phone’s wired limit. Do not assume the 128 GB seller pack is identical.</p></details>
<details><summary>Is this the same as the Bold N2 or Bold N2 Lite?</summary><p>No. Match the full “Bold N2 5G” name and storage at checkout.</p></details>
<details><summary>Does 120 Hz mean Full HD+?</summary><p>No. Refresh rate affects scrolling; the reviewed display is HD+, and 120 Hz does not establish a game frame rate.</p></details></div>
<p id="sources"><a href="{launch}">Lava launch release (published copy)</a> · <a href="{sale}">India sale coverage</a> · <a href="{compare}#compare-lava-bold-n2-5g">Compare all {len(specs)} fields</a> · <a href="/?q=top%203%20phones%20under%2015000#mobileResearchSearch">Check Top 3</a>.</p></section>
<section class="review-box" id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare Shark 2 5G for another documented 4/64 GB pack, or Virat V1 5G for a reviewed 4/128 GB option. The battery capacities are not runtime measurements.</p>
<div class="bold-n2-table" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}lava-shark-2-5g/">Lava Shark 2 5G</a></th><th scope="col"><a href="{hub}lava-virat-v1-5g/">Lava Virat V1 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#prices">Check retailer prices</a></td><td><a href="{hub}lava-shark-2-5g/#prices">Check retailer prices</a></td><td><a href="{hub}lava-virat-v1-5g/#india-price-availability">Check retailer prices</a></td></tr>
<tr><th scope="row">Processor</th><td>UNISOC T8200</td><td>UNISOC T8200</td><td>UNISOC T8200</td></tr>
<tr><th scope="row">Camera</th><td>13 MP rear · 5 MP front</td><td>13 MP rear · 5 MP front</td><td>13 MP main · 5 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh listed</td><td>6,000 mAh listed</td><td>6,000 mAh listed</td></tr></tbody></table></div></section>
<p class="muted">{escape(artwork_caption)} Coupon World did not lab-test this phone.</p>"""

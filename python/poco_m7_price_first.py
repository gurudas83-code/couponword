"""The unlocked POCO M7 5G India buying guide, separate from M7 Pro and Airtel."""
from html import escape

TITLE = "POCO M7 5G price in India: unlocked 6 GB and 8 GB variants"
META = "Compare unlocked POCO M7 5G India variants, dated Flipkart prices, the 33 W box charger and what to check before buying."


def detail(model, checked, hub, sheet, sources, *, observation, image, alt, caption):
    variant, amount, observed_on, retailer = observation
    flip6, flip8 = map(escape, (model["listing"], model["secondary_listing"]))
    if retailer != model["listing"] or variant != "6 GB / 128 GB · Satin Black":
        raise ValueError("POCO M7 5G reference requires the exact reviewed unlocked listing")
    maker = "https://www.poco.in/product-details/M75G"
    locked = "https://www.flipkart.com/poco-m7-5g-satin-black-128-gb/p/itm413f09c80c1c9"
    name = escape(model["name"])
    return f"""
<style>
.u15 .m7-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .m7-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .m7-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #unlocked-retailer-options a{{display:inline-flex;align-items:center;min-height:44px}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .m7-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
<p>Start with the two unlocked listings below. The Airtel prepaid-locked version can have the same colour and storage, so check the listing title before comparing prices.</p></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div id="unlocked-retailer-options" class="m7-scroll" tabindex="0" role="region" aria-label="{name} unlocked India retailer listings"><table>
<caption>Open the exact unlocked Satin Black variant</caption>
<thead><tr><th scope="col">Variant</th><th scope="col">Retailer listing</th></tr></thead>
<tbody><tr><th scope="row">6 GB + 128 GB</th><td><a href="{flip6}">Check Flipkart (6/128 GB)</a></td></tr>
<tr><th scope="row">8 GB + 128 GB</th><td><a href="{flip8}">Check Flipkart (8/128 GB)</a></td></tr></tbody></table></div>
<p>These older Flipkart prices are not current checkout prices or stock checks:</p>
<ul id="m7-dated-prices">
<li>6 GB + 128 GB · Satin Black: <strong>₹{amount:,}</strong> · <time datetime="{escape(observed_on)}">{escape(observed_on)}</time> IST.</li>
<li>8 GB + 128 GB · Satin Black: <strong>₹13,499</strong> · <time datetime="{escape(checked)}">{escape(checked)}</time> IST.</li>
</ul>
<p id="buyer-variants">Both options have 128 GB storage. Choose 8 GB physical RAM if you often switch between apps; it does not add storage. These listings were not verified at checkout. Check the delivered total for your PIN.</p>
<details><summary>Historical launch prices <span aria-hidden="true">★</span></summary><p>India launch {escape(model["launch_date"])} · first sale {escape(model["sale_date"])}. Historical launch price: {escape(model["historical_launch_price"])} These are launch references, not current prices. <a href="#unlocked-retailer-options">Check today’s retailer prices</a>.</p></details></section>
<section id="bank-offers"><h2>Bank offers and coupons</h2>
<p>No current instant bank discount or coupon is verified for either unlocked variant. Compare the base price and final payable amount on the same listing.</p>
</section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="m7-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want a large 6.88-inch HD+ screen with up to 120 Hz scrolling for calls, chats and everyday browsing.</li>
<li>You need 128 GB built in and want to choose how much physical RAM you pay for.</li>
<li>You want wired headphones; the reviewed India model lists a 3.5 mm jack.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>You prefer sharper Full HD+ text or an AMOLED screen.</li><li>You prefer a lighter phone; the listing is about 205.39 g.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>Unlocked India model at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.88-inch HD+ LCD, 1640 × 720, up to 120 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>Snapdragon 4 Gen 2.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP Sony IMX852 main camera and auxiliary sensor; 8 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>5,160 mAh; up to 18 W wired input.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>5G SA/NSA; exact bands are on the <a href="{flip6}">reviewed unlocked India listing</a>. Android 14 / HyperOS at launch.</td></tr>
<tr><th scope="row">In the box</th><td>33 W charger listed; it does not raise the phone’s 18 W input limit.</td></tr></tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}<li><a href="{maker}">POCO India product reference</a></li></ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Open the retailer title, not just the price. The <a href="{locked}">Airtel prepaid-locked Satin Black 6/128 GB example</a> has the same colour and memory as the unlocked model. If you need another carrier, check the title and seller terms before adding it to your cart. Then set your delivery PIN and <a href="{hub}#budget-cost">calculate the total</a>.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Does the supplied 33 W adapter make the phone charge at 33 W?</summary><p>No. The adapter is rated 33 W; the POCO M7 5G accepts up to 18 W. The charger figure is not the phone’s charging speed.</p></details>
<details><summary>Can I add a memory card?</summary><p>The reviewed <a href="{flip6}">unlocked India listing</a> lists up to 1 TB expansion. It lists a dedicated microSD slot; confirm the selected SKU if you need both SIMs.</p></details>
<details><summary>How much software support was announced?</summary><p>Launch coverage reported two Android OS upgrades and four years of security updates. That is not four years from purchase or an independently verified end date.</p></details></div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare the M7 Pro for a sharper AMOLED and main-camera OIS, or the Moto G45 for stereo speakers. Match the unlocked variant and delivered price first.</p>
<div class="m7-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}poco-m7-pro-5g/">POCO M7 Pro 5G</a></th><th scope="col"><a href="{hub}moto-g45-5g/">Moto G45 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#unlocked-retailer-options">Check retailer listings</a></td><td><a href="{hub}poco-m7-pro-5g/#india-price-availability">Check retailer listings</a></td><td><a href="{hub}moto-g45-5g/#india-price-availability">Check retailer listings</a></td></tr>
<tr><th scope="row">Processor</th><td>Snapdragon 4 Gen 2</td><td>Dimensity 7025-Ultra</td><td>Snapdragon 6s Gen 3</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main · 8 MP front</td><td>50 MP main with OIS · 20 MP front</td><td>50 MP main · 16 MP front</td></tr>
<tr><th scope="row">Battery</th><td>5,160 mAh</td><td>5,110 mAh</td><td>5,000 mAh</td></tr></tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

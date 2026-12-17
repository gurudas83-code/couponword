"""Price-first buyer layout for the existing Samsung Galaxy M36 5G India audit."""
from datetime import date
from html import escape

TITLE = "Samsung Galaxy M36 5G price in India: variants and charger"
META = "Check the dated Galaxy M36 5G India price, memory options, six-generation update promise, 25 W charger sold separately and alternatives."
GREEN_256 = "https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m36-5g-serene-green-256gb-sm-m366blggins/"
FLIPKART_BLACK_6 = "https://www.flipkart.com/samsung-m36-5g-velvet-black-black-128-gb/p/itm1e7be51802033"
LISTING = "https://www.reliancedigital.in/product/samsung-m36-5g-128-gb-8-gb-ram-light-green-mobile-phone-mpqw4w-10129084"


def supports(model, checked):
    return (checked == "2026-12-05" and model.get("exact_variant") == "8/128 Light Green"
            and model.get("observed_inr") == 23_999 and model.get("listing") == LISTING)


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    amount = model["observed_inr"]
    day = escape(checked)
    observed = date.fromisoformat(checked)
    readable = f"{observed.day} {observed:%b %Y}"
    retailer = escape(model["listing"])
    alternate = escape(model["secondary_listing"])
    maker = escape(model["manufacturer"])
    launch = escape(model["launch_source"])
    name = escape(model["name"])
    return f"""
<style>
.u15 .m36-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .m36-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .m36-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #india-price-availability .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .m36-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
<p>Check the exact India variant before comparing prices. Samsung announced six Android generations and six years of security updates at launch; the 25 W wall adapter is sold separately.</p></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="m36-scroll" tabindex="0" role="region" aria-label="{name} variants and store links"><table>
<caption>Exact India variants and where to check prices</caption>
<thead><tr><th scope="col">Variant</th><th scope="col">Store link</th></tr></thead>
<tbody><tr><th scope="row">6 GB + 128 GB · Velvet Black</th><td><a href="{FLIPKART_BLACK_6}">Check price on Flipkart</a></td></tr>
<tr><th scope="row">6 GB + 128 GB · Serene Green</th><td><a href="{alternate}">Check price on Amazon</a></td></tr>
<tr><th scope="row">8 GB + 128 GB · Light Green</th><td><a class="compare-button" href="{retailer}">Check price on Reliance Digital</a></td></tr>
<tr><th scope="row">8 GB + 256 GB · Serene Green</th><td><a href="{GREEN_256}buy/">Check Samsung India</a></td></tr></tbody></table></div>
<p id="buyer-variants">The two 128 GB memory options differ in physical RAM. Choose <a href="{GREEN_256}">8 GB / 256 GB</a> if you need more space without giving up a SIM slot to microSD.</p>
<details id="m36-saved-store-price"><summary>Earlier Reliance Digital record ★</summary><p>Light Green 8 GB / 128 GB: <a href="{retailer}">₹{amount:,}</a> on <time datetime="{day}">{readable} IST</time>. That was above ₹15,000. No checkout PIN was verified. This is an older reference, not today's price or a checkout quote.</p></details>
<details id="m36-launch-prices"><summary>Historical launch prices ★</summary><p><a href="{launch}">India launch {escape(model["launch_date"])}</a> · first sale {escape(model["sale_date"])}. Historical launch price: {escape(model["historical_launch_price"])} Those launch discounts are not current offers.</p></details></section>
<section id="bank-offers"><h2>Lowest price with bank offers and coupons</h2>
<p>No current instant bank discount or coupon is verified for this exact SKU. Compare the final amount after delivery and add a wall charger only if you need to buy one.</p>
</section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="m36-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You plan to keep the phone for several years. <a href="{launch}">Samsung promised six Android generations and six years of security updates at launch</a>, not six years from your purchase.</li>
<li>You want a 197 g phone with a 120 Hz Full HD+ AMOLED screen.</li>
<li>You want stabilization on the main camera to help reduce blur from hand shake.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>₹15,000 is a hard cap and you cannot verify this exact variant below it.</li><li>You want a larger listed battery or need the wall charger included. The M36 lists 5,000 mAh typical and Samsung sells the 25 W adapter separately.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.7-inch Full HD+ Super AMOLED, 2340 × 1080, up to 120 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>Samsung Exynos 1380.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main with OIS, 8 MP ultrawide, 2 MP macro; 13 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>5,000 mAh typical; 4,905 mAh rated. Up to 25 W wired.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>n1/n3/n5/n8/n28/n40/n41/n78 in the India audit. Android 15 / One UI 7 at launch.</td></tr>
<tr><th scope="row">In the box</th><td><a href="{maker}">Samsung India</a> says the 25 W wall adapter is sold separately. Other contents of the exact seller pack were not verified.</td></tr></tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}</ul>
<p>As an Amazon Associate I earn from qualifying purchases.</p>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<details id="box-and-protection"><summary>Box contents and protection</summary><p><a href="{maker}">Samsung India</a> sells the wall adapter separately. Check the exact listing for cable, case and screen protector. A seller bundle is separate from the original sealed box. No exact IP rating is verified here; don't assume protection from water. The 120 Hz panel can make supported scrolling smoother; it does not guarantee game FPS.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Match the RAM, storage, colour and model code. Check whether the unit is sealed and covered by the seller’s return policy and Samsung India warranty. <a href="{hub}#budget-cost">Calculate the final total</a> with delivery and any charger you actually need.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>When do Galaxy M36 5G security updates end?</summary><p><a href="{maker}">Samsung India’s reviewed 8 GB / 128 GB sheet</a> lists 31 December 2031. The six years announced at launch do not start again when you buy the phone.</p></details>
<details><summary>Can I use two SIMs and a microSD card together?</summary><p>No. The <a href="{maker}">hybrid tray</a> uses the same position for SIM 2 or microSD (up to 2 TB).</p></details>
<details><summary>Does the Galaxy M36 5G include a 25 W charger?</summary><p><a href="{maker}">Samsung India</a> says it sells the matching wall adapter separately. Check the retailer if it advertises a bundle.</p></details></div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>The Galaxy M35 5G weighs 222 g versus 197 g for the M36. Choose between the lighter phone and a larger listed battery, not assumed runtime. Compare the POCO separately if ₹15,000 is your cap; verify the exact current price first.</p>
<div class="m36-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}samsung-galaxy-m35-5g/">Samsung Galaxy M35 5G</a></th><th scope="col"><a href="{hub}poco-m7-pro-5g/">POCO M7 Pro 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check store price</a></td><td><a href="{hub}samsung-galaxy-m35-5g/#india-price-availability">Check store price</a></td><td><a href="{hub}poco-m7-pro-5g/#india-price-availability">Check store price</a></td></tr>
<tr><th scope="row">Processor</th><td>Exynos 1380</td><td>Exynos 1380</td><td>Dimensity 7025-Ultra</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main with OIS · 13 MP front</td><td>50 MP main with OIS · 13 MP front</td><td>50 MP main with OIS · 20 MP front</td></tr>
<tr><th scope="row">Battery</th><td>5,000 mAh typical</td><td>6,000 mAh typical</td><td>5,110 mAh</td></tr></tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

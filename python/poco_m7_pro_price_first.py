"""Price-first buying guide for the exact India POCO M7 Pro 5G."""
from datetime import date
from html import escape

TITLE = "POCO M7 Pro 5G price in India: 6/128 GB and 8/256 GB variants"
META = "Compare POCO M7 Pro 5G India variants, dated Flipkart prices, the 45 W box charger and what OIS does for photos."


_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _date_label(iso):
    day = date.fromisoformat(iso)
    return f"{day.day:02d} {_MONTHS[day.month - 1]} {day.year}"


def detail(model, checked, hub, sheet, sources, *, observation, image, alt, caption):
    variant, amount, observed_on, retailer = observation
    if retailer != model["listing"] or variant != "6 GB / 128 GB · Lunar Dust":
        raise ValueError("POCO M7 Pro 5G reference requires the reviewed Lunar Dust listing")
    flip6 = escape(retailer)
    flip8 = "https://www.flipkart.com/poco-m7-pro-5g-lunar-dust-256-gb/p/itmf2e9e7e09f237"
    maker = escape(model["manufacturer"])
    name = escape(model["name"])
    room = 15000 - amount
    budget_note = (f" That left ₹{room:,} below ₹15,000 before delivery and fees."
                   if room > 0 else " This recorded price was not below ₹15,000.")
    return f"""
<style>
.u15 .m7pro-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .m7pro-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .m7pro-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #india-price-availability .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #india-price-availability details>summary{{cursor:pointer;padding:.55rem 0}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .m7pro-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="m7pro-scroll" tabindex="0" role="region" aria-label="{name} variant listings"><table>
<caption>Exact India listings on Flipkart</caption>
<thead><tr><th scope="col">Variant</th><th scope="col">Where to check today’s price</th></tr></thead>
<tbody><tr><th scope="row">6 GB + 128 GB · Lunar Dust</th><td><a class="compare-button" href="{flip6}">Check 6/128 GB on Flipkart</a></td></tr>
<tr><th scope="row">8 GB + 256 GB · Lunar Dust</th><td><a class="compare-button" href="{flip8}">Check 8/256 GB on Flipkart</a></td></tr></tbody></table></div>
<p id="buyer-variants">The 8/256 GB version gives you more room for photos and offline videos.</p>
<details id="m7pro-recorded-prices"><summary>Recorded prices, not live offers</summary>
<ul><li>Flipkart 6/128 GB: ₹{amount:,} · <time datetime="{escape(observed_on)}">{_date_label(observed_on)}</time> IST.{budget_note}</li>
<li>Flipkart 8/256 GB: ₹16,999 · <time datetime="{escape(checked)}">{_date_label(checked)}</time> IST. Older variant-selector reference; above budget.</li></ul>
<p>Stock, delivery and final prices were not verified at checkout.</p></details>
<details id="m7pro-launch-prices"><summary>Historical launch prices <span aria-hidden="true">★</span></summary>
<p>India launch {_date_label(model["launch_date"])} · first sale {_date_label(model["sale_date"])}. Historical launch price: {escape(model["historical_launch_price"])} These are not current prices.</p></details></section>
<section id="bank-offers"><h2>Lowest price with bank offers and coupons</h2>
<p>Open the exact Flipkart listing above to check bank offers or coupons for your card and delivery PIN. No current discount is verified here.</p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="m7pro-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You take handheld photos of things that stay still. OIS on the 50 MP main camera helps reduce hand shake; it will not freeze a moving child or pet.</li>
<li>You want a sharper Full HD+ 120 Hz AMOLED screen rather than the regular M7’s HD+ LCD.</li>
<li>You use wired earphones or want stereo speakers; the India listing documents both.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>You need 4K video or an ultrawide lens for group shots in tight spaces.</li><li>You need two SIMs plus microSD at once. The reviewed India listing gives conflicting tray details.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>Reviewed India model at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.67-inch Full HD+ AMOLED, 2400 × 1080, up to 120 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 7025-Ultra.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main with OIS + 2 MP secondary camera; 20 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>5,110 mAh typical; up to 45 W wired input.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>India SA n1/n3/n5/n8/n28/n40/n78; NSA n1/n3/n8/n40/n78. Android 14 / HyperOS at launch.</td></tr>
<tr><th scope="row">In the box</th><td>The <a href="{flip6}">reviewed Lunar Dust 6/128 GB listing</a> names a 45 W charger, cable and case. Check the exact seller pack.</td></tr></tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<p>Manufacturer claims are not independent tests. The global POCO sheet is used for shared hardware only.</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}<li><a href="https://www.po.co/global/product/poco-m7-pro-5g/specs/">POCO hardware specifications</a></li></ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Set your delivery PIN, then check the seller, sealed-box contents, warranty and final total. If you have a hard ₹15,000 cap, use the <a href="{hub}#budget-cost">total cost calculator</a> before ordering.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Does OIS give the M7 Pro 4K recording?</summary><p>No. The <a href="{flip6}">reviewed India listing</a> lists rear main video up to 1080p at 30 fps. OIS reduces hand shake; it does not change that video limit.</p></details>
<details><summary>Can I use two SIMs and a microSD card together?</summary><p>Do not count on it. The <a href="{maker}">global POCO sheet</a> says the second slot is shared, but fields in the <a href="{flip6}">reviewed Lunar Dust listing</a> disagree. Confirm the tray for the exact India pack.</p></details>
<details><summary>Does the India box include a 45 W charger?</summary><p>The <a href="{flip6}">Lunar Dust 6/128 GB listing</a> says yes. The adapter’s 45 W rating is separate from the phone’s 45 W input limit.</p></details>
<details><summary>How many updates were announced?</summary><p><a href="{escape(model["reporting"])}">India launch coverage</a> reported two Android upgrades and four years of security updates. That is not four years from purchase or a check of how much time remains.</p></details></div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>The regular M7 trades the AMOLED screen and documented OIS for a lower recorded price. Compare the realme P1 for Full HD+ AMOLED if main-camera OIS is not a must.</p>
<div class="m7pro-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}poco-m7-5g/">POCO M7 5G</a></th><th scope="col"><a href="{hub}realme-p1-5g/">realme P1 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check retailer prices</a></td><td><a href="{hub}poco-m7-5g/#india-price-availability">Check retailer prices</a></td><td><a href="{hub}realme-p1-5g/#india-price-availability">Check retailer prices</a></td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 7025-Ultra</td><td>Snapdragon 4 Gen 2</td><td>Dimensity 7050</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main with OIS · 20 MP front</td><td>50 MP main · 8 MP front</td><td>50 MP main · 16 MP front</td></tr>
<tr><th scope="row">Battery</th><td>5,110 mAh</td><td>5,160 mAh</td><td>5,000 mAh</td></tr></tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

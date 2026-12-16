"""Price-first buyer guide for the existing exact India realme P1 5G audit."""
from html import escape

TITLE = "realme P1 5G price in India: variants and 45 W charging"
META = "Check the dated realme P1 5G Flipkart price, India variants, 120 Hz AMOLED, charging and box contents before buying."
SPECS = "https://www.realme.com/in/realme-p1-5g/specs"
OVERVIEW = "https://www.realme.com/in/realme-p1-5g"
LISTING = "https://www.flipkart.com/realme-p1-5g-feather-blue-128-gb/p/itmae4447062b5b5"
RED_256 = "https://www.flipkart.com/realme-p1-5g-phoenix-red-256-gb/p/itm855b3041eb227"
AMAZON_SEARCH = "https://www.amazon.in/s?k=realme+P1+5G+RMX3870"
VARIANT = "6 GB / 128 GB · Feather Blue"
OTHER = "https://www.realme.com/in/realme-14x-5g/specs"
PRO = "https://www.realme.com/in/realme-p1-pro-5g/specs"
SPEED = "https://www.realme.com/in/realme-p1-speed-5g/specs"


def supports(model, observation):
    return (model.get("model_key") == "realme|p1 5g"
            and model.get("listing") == LISTING
            and model.get("exact_variant") == "6/128 Feather Blue (RMX3870)"
            and observation == (VARIANT, 13999, "2026-12-12", LISTING))


def detail(model, hub, sheet, sources, *, observation, image, alt, caption):
    _, amount, day, listing = observation
    name = escape(model["name"])
    return f"""
<style>
.u15 .p1-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .p1-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .p1-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #india-price-availability summary{{cursor:pointer;padding:.55rem 0}}
.u15 .p1-history-note{{margin:.2rem 0 .75rem}}
@media print{{.u15 #india-price-availability details:not([open]) > *:not(summary){{display:block!important}}
.u15 #india-price-availability details::details-content{{content-visibility:visible!important}}}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #bank-offers .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .p1-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
<p>Compare the India RMX3870 variants below. Open an exact store listing to check today’s price for your delivery PIN.</p></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="p1-scroll" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>India variants and store links</caption><thead><tr><th scope="col">Variant</th><th scope="col">Flipkart</th><th scope="col">Amazon</th></tr></thead>
<tbody><tr><th scope="row">6 GB + 128 GB · Feather Blue</th><td><a href="{listing}">Check price on Flipkart</a></td><td rowspan="3"><a href="{AMAZON_SEARCH}">Search on Amazon</a><br>Match RMX3870 and the exact variant.</td></tr>
<tr><th scope="row">8 GB + 128 GB</th><td>No exact listing verified</td></tr>
<tr><th scope="row">8 GB + 256 GB · Phoenix Red</th><td><a href="{RED_256}">Check price on Flipkart</a></td></tr></tbody></table></div>
<p>6 GB / 128 GB and 8 GB / 256 GB were announced at launch; 8 GB / 128 GB was also listed. Pick 256 GB for more room for videos, or 8 GB for more physical memory if you keep several apps open.</p>
<details id="recorded-price"><summary>Earlier Flipkart listing: ₹{amount:,} · <time datetime="{day}">{day} IST</time></summary><p class="p1-history-note">Feather Blue 6 GB / 128 GB only, before bank or exchange discounts. This is not the current price. Stock, delivery and final price were not verified at checkout. <a href="{listing}">Open the exact listing</a>.</p></details>
<details id="launch-price"><summary>Historical launch prices *</summary><p class="p1-history-note"><a href="{escape(model['launch_source'])}">India launch {escape(model['launch_date'])}</a> · first full sale {escape(model['sale_date'])}. Historical launch price: {escape(model['historical_launch_price'])} This is not the current price, and the introductory coupon isn’t a current offer.</p></details></section>
<section id="bank-offers"><h2>Lowest price with bank offers and coupons</h2>
<p>Check the exact retailer listing for any instant bank discount or coupon. Compare the final payable amount after entering your delivery PIN.</p>
<p><a class="compare-button" href="{listing}">Check latest price on Flipkart: Feather Blue 6/128 GB</a></p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="p1-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want a flat FHD+ 120 Hz AMOLED screen for reading and video. The resolution helps fine text; up to 120 Hz can make supported scrolling smoother, not guarantee game FPS.</li>
<li>You still use wired earphones and want a 3.5 mm jack.</li>
<li>You want up to 45 W wired charging and the standard India pack lists an adapter.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul>
<li>You need a dedicated ultrawide or confirmed main-camera OIS. realme India does not specify OIS here.</li>
<li>You need a verified security-update end date or guaranteed use of two SIMs and a memory card at once.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India P1 RMX3870 at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.67-inch 2400 × 1080 Full HD+ AMOLED, up to 120 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Dimensity 7050 with Arm Mali-G68 MC4.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main + 2 MP monochrome; 16 MP front. No dedicated ultrawide listed.</td></tr>
<tr><th scope="row">Battery and charging</th><td>5,000 mAh typical, 4,880 mAh rated; up to 45 W SUPERVOOC by USB-C.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>India SA n1/n3/n5/n8/n28A/n40/n41/n77/n78. Android 14 / realme UI 5.0 at launch.</td></tr>
<tr><th scope="row">In the box</th><td><a href="{SPECS}">realme India</a> lists a power adapter, USB-C cable, case and screen film. The packing list does not state the adapter's wattage.</td></tr>
</tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<p>Manufacturer claims are not independent tests. Retailer observations and checkout prices are separate.</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}</ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<details id="box-and-protection"><summary>Box contents and protection</summary>
<p>The standard India packing list also includes the SIM tool and documentation with warranty information. Flipkart names an adapter for the Feather Blue 6/128 GB pack but does not specify its wattage there. Ask the seller about the exact sealed pack.</p>
<p><a href="{OVERVIEW}">realme India</a> lists IP54 under lab conditions. It is dust and splash protection, not a waterproof guarantee. <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP tests mean</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Match the standard P1 RMX3870, RAM, colour and storage. Check seller, sealed-box contents, warranty and final price for your delivery PIN. <a href="{hub}#budget-cost">Calculate your total cost</a>.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Does Dynamic RAM add physical RAM?</summary><p>No. Dynamic RAM uses storage. The base Feather Blue variant has 6 GB physical RAM; compare the 8 GB options if multitasking is the reason to upgrade.</p></details>
<details><summary>Does the P1 5G take a microSD card?</summary><p>realme India lists two nano-SIM positions but does not specify expansion. The <a href="{listing}">exact Feather Blue retailer listing</a> describes a shared tray and up to 2 TB expansion. If you need two active SIMs, don't buy it assuming there's a separate card slot.</p></details>
<details><summary>Does the 45 W rating tell me the wattage of the box adapter?</summary><p>No. 45 W is the handset's stated input; the India packing list lists an adapter without naming its rating. Confirm the sealed box if that matters to you.</p></details>
<details><summary>Is this the P1 Pro or P1 Speed?</summary><p>No. This is the flat-screen Dimensity 7050 P1 5G. <a href="{PRO}">P1 Pro</a> and <a href="{SPEED}">P1 Speed</a> are different models with separate India spec sheets.</p></details>
</div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare the 14x if a higher rated battery capacity matters more than a sharper screen. Compare the POCO M7 Pro if documented OIS on the main camera is more useful. Compare exact variants and final prices; battery capacity is not a runtime test.</p>
<div class="p1-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}realme-14x-5g/">realme 14x 5G</a></th><th scope="col"><a href="{hub}poco-m7-pro-5g/">POCO M7 Pro 5G</a></th></tr></thead><tbody>
<tr><th scope="row">Price</th><td><a href="#india-price-availability">Check today’s price at retailers</a></td><td><a href="{hub}realme-14x-5g/#prices">Check today’s price at retailers</a></td><td><a href="{hub}poco-m7-pro-5g/#india-price-availability">Check today’s price at retailers</a></td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 7050</td><td>Dimensity 6300</td><td>Dimensity 7025-Ultra</td></tr>
<tr><th scope="row">Camera</th><td>50 + 2 MP rear · 16 MP front</td><td>50 MP main · 8 MP front</td><td>50 MP OIS main + 2 MP · 20 MP front</td></tr>
<tr><th scope="row">Battery</th><td>5,000 mAh typical</td><td>6,000 mAh typical</td><td>5,110 mAh</td></tr></tbody></table></div>
<p><a href="{OTHER}">realme India 14x specifications</a></p></section>
<p class="muted">{escape(caption)}</p>"""

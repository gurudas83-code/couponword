"""Price-first view of the existing Redmi 15 5G India evidence."""
from html import escape as e
from urllib.parse import urlsplit

TITLE = "Redmi 15 5G price in India: variants, 7,000 mAh battery and charger"
META = "Compare Redmi 15 5G India variants and dated Flipkart amounts. See the included 33 W charger, 18 W reverse charging, specifications and alternatives."

RELIANCE_6_128 = "https://www.reliancedigital.in/product/redmi-15-5g-128-gb-6-gb-ram-frosted-white-mobile-phone-mev4jf-9347780"
RELIANCE_8_256 = "https://www.reliancedigital.in/product/redmi-15-5g-256-gb-8-gb-ram-frosted-white-mobile-phone-mev4pr-9347782"
AMAZON_SEARCH = "https://www.amazon.in/s?k=Redmi+15+5G"


def supports(model, checked):
    """Bind the paired dated amounts to the exact audited listing record."""
    return (checked == "2026-12-05"
            and model.get("exact_variant") == "6/128 Frosted White"
            and model.get("observed_inr") == 21_995
            and urlsplit(model.get("listing") or "").path.endswith("/itmd7bced8727891"))


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    n, d, amount = e(model["name"]), e(checked), model["observed_inr"]
    maker, listing = e(model["manufacturer"]), e(model["listing"], quote=True)
    links = "".join(f"<li>{x}</li>" for x in sources if x)
    return f"""
<style>
.u15 .r15-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .r15-table table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .r15-table caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 .r15-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
.u15 #bank-offers .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{n}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail"><div><h1>{n} price in India and variants</h1>
<p>Flipkart showed ₹{amount:,} for Frosted White 6 GB / 128 GB on <time datetime="{d}">{d} (IST)</time>, above ₹15,000. It is an older reference, not a current offer. This is Redmi 15 5G, not Redmi 15C 5G.</p></div>
<figure class="audit-phone-illustration"><img src="{e(image)}" alt="{e(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{n} price and India variants</h2>
<div class="r15-table" role="region" aria-label="{n} variant prices" tabindex="0"><table>
<caption>India variants and retailer pages</caption>
<thead><tr><th scope="col">Variant</th><th scope="col">Exact retailer page</th></tr></thead><tbody>
<tr><th scope="row">6 GB + 128 GB · Frosted White</th><td><a href="{RELIANCE_6_128}">View on Reliance Digital</a> (listed as unavailable online when checked)</td></tr>
<tr><th scope="row">8 GB + 256 GB · Frosted White</th><td><a href="{RELIANCE_8_256}">Check price on Reliance Digital</a></td></tr>
</tbody></table></div>
<p><a href="{listing}">Open the Flipkart variant selector</a> · <a href="{AMAZON_SEARCH}">Search on Amazon</a>. These links do not guarantee the selected variant. Match the colour, RAM and storage before using any displayed price.</p>
<p id="buyer-variants"><a href="{maker}">Xiaomi India’s sheet</a> lists 6 GB + 128 GB and 8 GB + 256 GB. 8 GB / 128 GB was reported at launch, but is not in the reviewed OEM variant list.</p>
<details id="recorded-price"><summary>Earlier Flipkart prices · <time datetime="{d}">{d} IST</time></summary><ul>
<li>₹{amount:,} for 6 GB / 128 GB · Frosted White.</li>
<li>₹26,441 for 8 GB / 256 GB (retailer selector observation).</li></ul>
<p>These are not current prices. No checkout PIN was verified. Flipkart may reopen on a different variant.</p></details>
<details><summary>Historical launch prices</summary><p><a href="{e(model["launch_source"])}">India launch {e(model["launch_date"])}</a> · first sale {e(model["sale_date"])}. Historical launch price: {e(model["historical_launch_price"])} This is not current pricing.</p></details></section>
<section id="bank-offers"><h2>Bank offers and coupons</h2><p>No current instant bank discount or coupon was verified. Neither dated Flipkart price is below ₹15,000. Check the exact variant before comparing card offers or exchange.</p>
<p><a class="compare-button" href="{listing}">Open the Flipkart variant selector</a></p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="r15-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want a 7,000 mAh typical battery in a phone that can also lend up to 18 W of power to a compatible wired device.</li>
<li>You want a 6.9-inch Full HD+ screen for more detailed text instead of the 15C’s HD+ display.</li>
<li>You want a 256 GB India option for more local downloads and are comfortable checking its separate price.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>Your hard budget is ₹15,000 and you cannot confirm an exact listing within it.</li>
<li>You want something compact and light. Xiaomi lists 217 g and an 80.45 mm-wide body, before a case.</li></ul></article></div></section>
<section id="specs"><h2>{n} key specifications</h2>
<table id="price-first-specs"><caption>Reviewed India 5G hardware</caption><tbody>
<tr><th scope="row">Display</th><td>6.9-inch LCD, 2340 × 1080 Full HD+, up to 144 Hz in supported apps.</td></tr>
<tr><th scope="row">Processor</th><td>Snapdragon 6s Gen 3, up to 2.3 GHz.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main in a dual rear setup · 8 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>7,000 mAh typical; up to 33 W charging in. 18 W refers to reverse charging out to another device.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>SA: n1/n3/n5/n8/n28/n40/n78; NSA: n1/n3/n40/n78/n8. Android 15 with HyperOS 2 at launch; Xiaomi lists two OS upgrades and four years of security updates.</td></tr>
<tr><th scope="row">In the box</th><td><a href="{maker}">Xiaomi India</a> lists a 33 W in-box charger. The exact seller pack was not independently verified.</td></tr>
</tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>{sheet}
<p><strong>Maker and India distribution:</strong> {e(model["maker_and_distribution"])}</p><p>Manufacturer ratings are not independent runtime or charging-time tests.</p>
<ul>{links}</ul><p><a href="{hub}#india-eighteen-audit">See other audited India phones</a>.</p></details>
<details id="box-and-protection"><summary>Box contents and protection · IP64</summary>
<p>The <a href="{maker}">Xiaomi India pack list</a> shows the phone, 33 W adapter, USB-C cable, SIM tool and documents. It does not list a case. Check the exact seller pack. IP64 covers dust and splash tests, not immersion. <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP tests mean</a>.</p></details>
<h3 id="before-you-pay">Before you pay</h3><p>Confirm Frosted White and 6 GB / 128 GB if you are comparing to the dated price above. Check warranty and local stock with your delivery PIN and use the <a href="{hub}#budget-cost">checkout calculator</a> before counting discounts.</p>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Does 18 W refer to charging the phone?</summary><p>No. <a href="https://www.mi.com/in/product/redmi-15-5g/faq/">Xiaomi India lists 33 W in</a>. Up to 18 W wired reverse is power going out to a compatible device.</p></details>
<details><summary>Is every app displayed at 144 Hz?</summary><p>No. Xiaomi describes up to 144 Hz with limited app support; the display rate does not promise any game frame rate.</p></details>
<details><summary>Why did the Flipkart link open 256 GB?</summary><p>It can change the selected option. Match 6 GB / 128 GB before comparing it to the older Frosted White price.</p></details>
</div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p><a href="https://www.mi.com/in/product/redmi-15c-5g/specs/">Redmi 15C 5G</a> has a 6,000 mAh typical battery and an HD+ screen; both Redmis list a 33 W adapter, but the 15C lists 10 W reverse. <a href="https://www.motorola.in/smartphones-moto-g37-power/p">moto g37 power</a> is another listed 7,000 mAh phone. Compare exact variants and current payable amounts; capacities are not runtime measurements.</p>
<div class="r15-table" role="region" aria-label="{n} compared with two alternatives" tabindex="0"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{n}</th><th scope="col"><a href="{hub}redmi-15c-5g/">Redmi 15C 5G</a></th><th scope="col"><a href="{hub}moto-g37-power/">moto g37 power</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check retailer pages</a></td><td><a href="{hub}redmi-15c-5g/#india-price-availability">Check retailer pages</a></td><td><a href="{hub}moto-g37-power/#prices">Check retailer pages</a></td></tr>
<tr><th scope="row">Processor</th><td>Snapdragon 6s Gen 3</td><td>Dimensity 6300</td><td>Dimensity 6400</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main · 8 MP front</td><td>50 MP main · 8 MP front</td><td>50 MP main · 8 MP front</td></tr>
<tr><th scope="row">Battery</th><td>7,000 mAh typical</td><td>6,000 mAh typical</td><td>7,000 mAh listed</td></tr></tbody></table></div></section>
<p class="muted">{e(caption)}</p>"""

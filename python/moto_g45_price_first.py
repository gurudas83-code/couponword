"""Price and use-case layout for the existing Moto G45 5G India audit."""
from datetime import date as calendar_date
from html import escape

TITLE = "Moto G45 5G price in India: variants and box charger"
META = "Check the dated Moto G45 5G Flipkart price, 4 GB and 8 GB India variants, 20 W box charger, Smart Connect and alternatives."
LISTING = "https://www.flipkart.com/motorola-g45-5g-brilliant-green-128-gb/p/itm4f3bbebe58a57"
VARIANT = "8 GB / 128 GB · Brilliant Green"
LAUNCH = "https://bwi-api-react.businesswireindia.com/Uploads/news-multimedia/documents/8f34a50f-1154-439f-ad69-e73368e2e02a.pdf"
SUPPORT = "https://en-in.support.motorola.com/app/answers/detail/a_id/187379"
G34 = "https://www.flipkart.com/motorola-g34-5g-charcoal-black-128-gb/p/itmcf3922f5c94b2"


def supports(model, observation):
    return (model.get("model_key") == "motorola|moto g45 5g"
            and model.get("listing") == LISTING
            and bool(observation) and len(observation) == 4
            and observation[0] == VARIANT and observation[3] == LISTING
            and isinstance(observation[1], int) and observation[1] > 0)


def detail(model, hub, sheet, sources, *, observation, image, alt, caption):
    variant, amount, date, url = observation
    name, day, retailer = escape(model["name"]), escape(date), escape(url)
    observed = calendar_date.fromisoformat(date)
    readable = f"{observed.day} {observed:%b %Y}"
    maker, other = escape(model["manufacturer"]), escape(model["secondary_listing"])
    return f"""
<style>
.u15 .g45-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .g45-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .g45-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #india-price-availability .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .g45-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
<p>Both India memory options have 128 GB of storage. Match the RAM and colour on the retailer page. The Moto G45 5G also has stereo speakers and a 3.5 mm headphone jack.</p></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="g45-scroll" tabindex="0" role="region" aria-label="{name} variants and store links"><table>
<caption>Exact India variants and where to check prices</caption><thead><tr><th scope="col">Variant</th><th scope="col">Store link</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 128 GB · Viva Magenta</th><td><a href="{other}">Check price on Flipkart</a></td></tr>
<tr><th scope="row">8 GB + 128 GB · Brilliant Green</th><td><a class="compare-button" href="{retailer}">Check price on Flipkart</a></td></tr></tbody></table></div>
<p id="buyer-variants">Choose 8 GB if you switch between apps often or want Smart Connect, which Motorola <a href="{LAUNCH}">listed for the 8 GB variant at launch</a>. <a href="{maker}">See Motorola India specifications</a>.</p>
<details id="g45-saved-store-price"><summary>Earlier Flipkart price ★</summary><p>{escape(variant)}: <a href="{retailer}">₹{amount:,}</a> on <time datetime="{day}">{readable} IST</time>, before bank or exchange discounts. This is a dated record, not today’s price or a checkout quote. Stock, delivery and the payable price were not verified at checkout.</p></details>
<details id="g45-launch-prices"><summary>Historical launch prices ★</summary><p><a href="{escape(model["launch_source"])}">India launch {escape(model["launch_date"])}</a> · first sale {escape(model["sale_date"])}. Historical launch price: {escape(model["historical_launch_price"])} Those are not current offers.</p></details></section>
<section id="bank-offers"><h2>Bank offers and coupons</h2>
<p>No current instant bank discount or coupon is verified for this exact variant. Compare the final amount before applying optional exchange or card benefits.</p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="g45-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You use wired earphones but still want stereo speakers for videos. <a href="{maker}">Motorola India</a> lists both stereo speakers and a 3.5 mm jack.</li>
<li>You want smoother scrolling on a 120 Hz display and are comfortable with HD+ resolution.</li>
<li>You want a charger in the normal India box and the reviewed seller lists one.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>You want a sharper Full HD+ display or a dedicated ultrawide lens.</li>
<li>You plan to keep a phone for several years and need more than the single Android upgrade and three years of security updates promised at launch.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.5-inch 1600 × 720 HD+ LCD, up to 120 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>Snapdragon 6s Gen 3. Exact listing and chipset brief attribution for the GPU are below.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main + 2 MP macro; 16 MP front. No dedicated ultrawide.</td></tr>
<tr><th scope="row">Battery and charging</th><td>5,000 mAh. Up to 18 W QC / USB Power Delivery input on the reviewed India listing.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>n1/n3/n5/n7/n8/n20/n28/n38/n40/n41/n77/n78 in the India audit. Android 14 at launch.</td></tr>
<tr><th scope="row">In the box</th><td><a href="{maker}">Motorola India</a> lists a 20 W charger, USB cable, guides and SIM tool; the reviewed Flipkart pack also names the 20 W charger.</td></tr></tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<p>Manufacturer claims are not independent tests. Retailer observations and checkout prices are separate.</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}</ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<details id="box-and-protection"><summary>Box contents and protection</summary><p>Motorola lists the 20 W adapter in the India pack. Check the exact seller if it advertises a case, screen protector or other bundle. <a href="{SUPPORT}">Motorola support</a> lists IP52, which covers dust protection and tilted dripping water under lab conditions, not splashes, rain or immersion. <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP tests mean</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Match {escape(model["exact_variant"])} and check seller, sealed-box contents, warranty and delivery PIN. <a href="{hub}#budget-cost">Calculate your total cost</a>.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Does the 4 GB variant get Smart Connect?</summary><p>The <a href="{LAUNCH}#page=6">Motorola India launch footnote</a> specifies Smart Connect for 8 GB only. Don't buy the 4 GB version on the assumption it has it.</p></details>
<details><summary>Can I use a microSD card with two SIMs?</summary><p>No. The card uses the second SIM position in the hybrid tray; both variants have 128 GB of internal storage.</p></details>
<details><summary>Does the 20 W charger make the phone charge at 20 W?</summary><p>The exact listing names a 20 W box adapter and up to 18 W phone input. The adapter rating is not a charging-time test.</p></details>
<details><summary>How many Android upgrades were announced?</summary><p>Motorola promised one Android upgrade (Android 15) and three years of security updates from launch. This does not establish the software installed on a unit you buy today.</p></details></div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>The G34 is another HD+ 120 Hz-class phone with stereo speakers. Do not declare a speed winner from processor names. Compare the P1 if you prefer a sharper AMOLED panel; verify the final price and exact variant for both alternatives.</p>
<div class="g45-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}moto-g34-5g/">Moto G34 5G</a></th><th scope="col"><a href="{hub}realme-p1-5g/">realme P1 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check store prices</a></td><td><a href="{hub}moto-g34-5g/">Check store prices</a></td><td><a href="{hub}realme-p1-5g/#india-price-availability">Check store prices</a></td></tr>
<tr><th scope="row">Processor</th><td>Snapdragon 6s Gen 3</td><td>Snapdragon 695</td><td>Dimensity 7050</td></tr>
<tr><th scope="row">Camera</th><td>50 + 2 MP rear · 16 MP front</td><td>50 + 2 MP rear · 16 MP front</td><td>50 + 2 MP rear · 16 MP front</td></tr>
<tr><th scope="row">Battery</th><td>5,000 mAh</td><td>5,000 mAh</td><td>5,000 mAh typical</td></tr></tbody></table></div>
<p><a href="{G34}">Exact India Moto G34 listing</a></p></section>
<p class="muted">{escape(caption)}</p>"""

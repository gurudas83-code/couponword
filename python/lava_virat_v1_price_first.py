"""Price-first presentation of the existing India Lava Virat V1 5G audit."""
from html import escape

TITLE = "Lava Virat V1 5G price in India: 64 GB and 128 GB variants"
META = "Compare India Lava Virat V1 5G variants, dated Flipkart prices, the 6,000 mAh battery and what the exact seller listing says is in the box."
SONAR64 = "https://www.flipkart.com/lava-virat-v1-5g-sonar-gold-64-gb/p/itm3ccc431ccf8aa?BU=Mobile"
BLUE128 = "https://www.flipkart.com/lava-virat-v1-5g-arya-blue-128-gb/p/itm11c9a497c9644?BU=Mobile&param=22213"
PRO128 = "https://www.flipkart.com/lava-virat-v1-pro-5g-spiti-frost-128-gb/p/itmd2711f16b802e"
CHIP = "https://www.unisoc.com/en/product/SmartPhoneUS/T8200"


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    if model["exact_variant"] != "4/64 (selector)":
        raise ValueError("Lava Virat V1 5G older price requires the reviewed 4/64 GB selector record")
    date = escape(checked)
    amount = model["observed_inr"]
    old_listing = escape(model["listing"])
    flip64 = escape(SONAR64)
    flip128 = escape(BLUE128)
    pro = escape(PRO128)
    name = escape(model["name"])
    return f"""
<style>
.u15 .virat-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .virat-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .virat-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #bank-offers .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .virat-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
<p>On <time datetime="{date}">{date} (IST)</time>, Flipkart’s variant selector showed ₹{amount:,} for 4 GB + 64 GB and ₹13,999 for 4 GB + 128 GB. These are dated references, not confirmed checkout prices. This is the base Virat V1 5G (LXX528), not the Virat V1 4G or Virat V1 Pro 5G.</p></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="virat-scroll" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>Dated India price references (not checkout quotes)</caption>
<thead><tr><th scope="col">Variant</th><th scope="col">Flipkart price</th><th scope="col">Amazon price</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 64 GB</th><td>₹{amount:,} · {date} IST<br><a href="{flip64}">Check Sonar Gold listing</a></td><td>No exact price verified</td></tr>
<tr><th scope="row">4 GB + 128 GB</th><td>₹13,999 · {date} IST<br><a href="{flip128}">Check Arya Blue listing</a></td><td>No exact price verified</td></tr></tbody></table></div>
<p id="buyer-variants">Both have 4 GB of physical RAM. Pick 128 GB if you keep more photos or downloads. The <a href="{old_listing}">older selector</a> could show a different selected storage option from the URL. The past delivery message applied to the displayed 128 GB option, not the 64 GB listing. No checkout PIN was verified.</p>
<details><summary>Historical launch prices</summary><p><a href="{escape(model["launch_source"])}">India launch {escape(model["launch_date"])}</a> · first sale {escape(model["sale_date"])}. Historical launch price: {escape(model["historical_launch_price"])} Day-one pricing is not a current offer.</p></details></section>
<section id="bank-offers"><h2>Lowest price with bank offers and coupons</h2>
<p>No current instant bank discount or coupon is verified for these exact variants. Check the payable total for the storage, colour and seller you select.</p>
<p><a class="compare-button" href="{flip128}">Check the 4/128 GB Arya Blue listing on Flipkart</a></p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="virat-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want 5G and a listed 6,000 mAh battery, but don't want to give up the option of 128 GB internal storage.</li>
<li>You want a large screen for reading and scrolling and are comfortable with HD+ resolution.</li>
<li>You want the listed 198 g Arya Blue 128 GB pack; the 64 GB model's reported weight differs.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>You want Full HD+ or a dedicated ultrawide camera.</li><li>You need more than 4 GB of physical RAM or a clearly stated Android update policy.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.75-inch HD+ IPS LCD, 1600 × 720, up to 120 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>UNISOC T8200 as reported for the India model. The <a href="{CHIP}">chipmaker lists up to 2.3 GHz</a>; the retailer entry gives 2.6 GHz without an identified exact chip. Do not treat 2.6 GHz as a verified T8200 speed.</td></tr>
<tr><th scope="row">Camera</th><td>13 MP dual rear setup; 5 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>6,000 mAh listed; up to 18 W handset input is reported, not confirmed by the reviewed Flipkart box list.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>5G and Android 16 at launch; exact India band list not independently verified.</td></tr>
<tr><th scope="row">In the box</th><td><a href="{flip128}">Flipkart’s 4/128 GB Arya Blue listing</a> names a charger, USB-C cable, back cover and SIM eject tool. A 10 W adapter is reported in launch coverage; the seller listing does not give the wattage.</td></tr></tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<p>Manufacturer and launch claims are not independent tests. The original source fields above distinguish the records checked for each variant.</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}</ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Match model LXX528, physical RAM, storage, colour, seller and warranty. Check the actual pack and delivery PIN before you <a href="{hub}#budget-cost">calculate the final total</a>.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Is the supplied charger definitely 18 W?</summary><p>No such rating is verified for the reviewed exact pack. The audit records up to 18 W reported for the phone and a separate 10 W launch adapter report. <a href="{flip128}">The exact retailer listing</a> says a charger is included but gives no wattage.</p></details>
<details><summary>Does choosing 128 GB also raise the RAM?</summary><p>No. Both India options list 4 GB physical RAM. The 128 GB option doubles internal storage, not RAM.</p></details>
<details><summary>Is the Virat V1 Pro 5G the same phone?</summary><p>No. The <a href="{pro}">reviewed Pro listing</a> is Spiti Frost 6 GB + 128 GB. Specifications and prices for that Pro SKU do not apply to the base 4 GB model.</p></details></div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare Bold N2 5G if the price and box fit better at the same memory, or Virat V1 Pro 5G if you want more physical RAM. Check costs for matching new units and exact storage.</p>
<div class="virat-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}lava-bold-n2-5g/">Lava Bold N2 5G</a></th><th scope="col"><a href="{hub}lava-virat-v1-pro-5g/">Lava Virat V1 Pro 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td>See dated references above</td><td>Check exact listing on its page</td><td>See dated price on its page</td></tr>
<tr><th scope="row">Processor</th><td>UNISOC T8200</td><td>UNISOC T8200</td><td>UNISOC T8200</td></tr>
<tr><th scope="row">Camera</th><td>13 MP main · 5 MP front</td><td>13 MP main · 5 MP front</td><td>50 MP main · 8 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh listed</td><td>6,000 mAh listed</td><td>6,000 mAh listed</td></tr></tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

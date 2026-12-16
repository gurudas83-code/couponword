"""Price-first presentation of the existing India Lava Virat V1 5G audit."""
from datetime import date as iso_date
from html import escape

TITLE = "Lava Virat V1 5G price in India: 64 GB and 128 GB variants"
META = "Compare India Lava Virat V1 5G variants, dated Flipkart prices, the 6,000 mAh battery and what the exact seller listing says is in the box."
SONAR64 = "https://www.flipkart.com/lava-virat-v1-arya-blue-64-gb/p/itm371b7f48b3eb1"
BLUE128 = "https://www.flipkart.com/lava-virat-v1-5g-arya-blue-128-gb/p/itm11c9a497c9644?BU=Mobile&param=22213"
PRO128 = "https://www.flipkart.com/lava-virat-v1-pro-5g-spiti-frost-128-gb/p/itmd2711f16b802e"
LAVA64 = "https://www.lavamobiles.com/smartphones/virat-v1-5g"
CHIP = "https://www.unisoc.com/en/product/SmartPhoneUS/T8200"


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    if model["exact_variant"] != "4/64 (selector)":
        raise ValueError("Lava Virat V1 5G older price requires the reviewed 4/64 GB selector record")
    date = escape(checked)
    formatted_date = escape(iso_date.fromisoformat(checked).strftime("%d %b %Y"))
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
.u15 #india-price-availability .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #bank-offers article{{border:1px solid #cbded8;border-radius:.7rem;padding:.8rem}}
.u15 #bank-offers article h3{{margin-top:0}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 #india-phone-evidence-audit :is(li,div)>:is(span,strong)+:is(span,strong){{margin-inline-start:.3rem}}
@media print{{.u15 #virat-v1-launch::details-content{{content-visibility:visible}}.u15 #buyer-comparison table{{min-width:0}}}}
.u15 .virat-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
</div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="virat-scroll" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>Dated India price references (not checkout quotes)</caption>
<thead><tr><th scope="col">India variant</th><th scope="col">Saved Flipkart selector price</th><th scope="col">Check retailer</th></tr></thead>
<tbody><tr><th scope="row">4 GB + 64 GB</th><td>₹{amount:,} · <time datetime="{date}">{formatted_date}</time> IST</td><td><a class="compare-button" href="{flip64}">Check Sonar Gold on Flipkart</a></td></tr>
<tr><th scope="row">4 GB + 128 GB</th><td>₹13,999 · <time datetime="{date}">{formatted_date}</time> IST</td><td><a class="compare-button" href="{flip128}">Check Arya Blue on Flipkart</a></td></tr></tbody></table></div>
<p id="buyer-variants">Both have 4 GB of physical RAM. Pick 128 GB if you keep more photos or downloads. These are not confirmed checkout prices and were not recorded by colour. The delivery message on the <a href="{old_listing}">older selector</a> applied to the displayed 128 GB option, not 64 GB. No checkout PIN was verified. No exact Amazon price was verified.</p>
<details id="virat-v1-launch"><summary>★ Historical launch prices</summary><p><a href="{escape(model["launch_source"])}">India launch {escape(model["launch_date"])}</a> · first sale {escape(model["sale_date"])}. {escape(model["historical_launch_price"])} These are not current prices.</p></details></section>
<section id="bank-offers"><h2>Where to check today’s price, offers and ratings</h2>
<div class="virat-choices">
<article><h3>Flipkart</h3><p>Open the exact listing to see its current price, customer ratings and any eligible offer for your delivery PIN.</p>
<ul><li><a href="{flip64}">Sonar Gold · 4 GB / 64 GB</a></li><li><a href="{flip128}">Arya Blue · 4 GB / 128 GB</a></li></ul></article>
<article><h3>Amazon India</h3><p>No exact match verified here. Check for model LXX528 and the RAM/storage before relying on a result.</p>
<p><a href="https://www.amazon.in/s?k=Lava+Virat+V1+5G+LXX528">Search Amazon India for LXX528</a> (paid link)</p></article>
</div><p>Compare what you actually pay after delivery fees. A bank or exchange offer may not apply to your order.</p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="virat-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want 5G and a listed 6,000 mAh battery, but don't want to give up the option of 128 GB internal storage.</li>
<li>You mainly read, scroll and use everyday apps. A 120 Hz screen can make scrolling smoother, but it does not promise 120 fps in games.</li>
<li>You want the listed 198 g Arya Blue 128 GB pack; the 64 GB model's reported weight differs.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>You want Full HD+ or a dedicated ultrawide camera.</li><li>You need more than 4 GB of physical RAM or a clearly stated Android update policy.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.75-inch HD+ IPS LCD, 1600 × 720, up to 120 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>UNISOC T8200 as reported for the India model. The <a href="{CHIP}">chipmaker lists up to 2.3 GHz</a>; the retailer entry gives 2.6 GHz without an identified exact chip. Do not treat 2.6 GHz as a verified T8200 speed.</td></tr>
<tr><th scope="row">Camera</th><td>13 MP dual rear setup; 5 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>6,000 mAh. <a href="{LAVA64}">Lava India lists up to 18 W phone charging and a 10 W in-box adapter for 4/64 GB</a>. The reviewed 4/128 GB listing does not state the adapter wattage.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>Android 16 at launch. <a href="{LAVA64}">Lava India’s 4/64 GB sheet</a> lists dual nano-SIM and bands n1/n3/n5/n8/n28/n40/n77/n78. The reviewed 128 GB listing does not provide the same band detail.</td></tr>
<tr><th scope="row">In the box</th><td><a href="{flip128}">Flipkart’s 4/128 GB Arya Blue listing</a> names a charger, USB-C cable, back cover and SIM eject tool. Lava lists a 10 W adapter for 4/64 GB; that does not establish the 128 GB pack’s wattage.</td></tr></tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"].replace("No standalone OEM spec sheet found; listed fields cross-checked against launch and seller sources.", "Lava India’s 4/64 GB product sheet is linked above; the retailer lists the exact 128 GB pack separately."))}</p>
<p>Manufacturer and launch claims are not independent tests. The original source fields above distinguish the records checked for each variant.</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}</ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Match model LXX528, not the Virat V1 4G or Virat V1 Pro 5G. Check RAM, storage, colour, seller and warranty. Check the actual pack and delivery PIN before you <a href="{hub}#budget-cost">calculate the final total</a>.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Is the supplied charger definitely 18 W?</summary><p><a href="{LAVA64}">Lava’s 4/64 GB sheet</a> lists a 10 W adapter even though the phone supports up to 18 W. <a href="{flip128}">Flipkart’s 4/128 GB listing</a> includes a charger but does not state its wattage.</p></details>
<details><summary>Should I get 64 GB or 128 GB? Can I add a microSD card?</summary><p>Both have 4 GB physical RAM. Pick 128 GB if you keep lots of photos, videos or offline downloads. The reviewed <a href="{flip64}">64 GB</a> and <a href="{flip128}">128 GB</a> Flipkart listings describe a dedicated memory-card slot. A card adds file storage, not RAM.</p></details>
<details><summary>Which Android version and how many years of updates?</summary><p>The <a href="{flip128}">India 128 GB listing</a> states Android 16. We couldn’t confirm a model-specific commitment for Android upgrades or security patches.</p></details>
<details><summary>Is the Virat V1 5G waterproof, and will it work with my 5G network?</summary><p>IP64 means dust-tight and resistant to splashes under test conditions, not immersion. <a href="{LAVA64}">Lava lists n1/n3/n5/n8/n28/n40/n77/n78 for its India 4/64 GB model</a>. Check with your operator for local coverage and the exact variant you plan to buy.</p>
<p><a href="/guides/smartphone-buying-guide/#spec-glossary">What IP ratings and mobile network specs mean</a></p></details>
<details><summary>What warranty comes with the India model?</summary><p>The reviewed <a href="{flip64}">64 GB</a> and <a href="{flip128}">128 GB</a> listings state one year of manufacturer warranty for the phone and six months for in-box accessories. Check the warranty terms on the variant you buy.</p></details>
<details><summary>How long does the battery last? Is it good for BGMI?</summary><p><a href="https://www.91mobiles.com/reviews/lava-virat-v1-5g-review/">91mobiles measured 13 hours 14 minutes</a> in its PCMark test from 100% to 20%. That is a benchmark, not a promise for a full day of gaming. For competitive BGMI, don't choose it based on the 120 Hz screen alone: screen refresh rate and game frame rate are different.</p></details>
<details><summary>Is the Virat V1 Pro 5G the same phone?</summary><p>No. The <a href="{pro}">reviewed Pro listing</a> is Spiti Frost 6 GB + 128 GB. Specifications and prices for that Pro SKU do not apply to the base 4 GB model.</p></details></div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare Bold N2 5G if the price and box fit better at the same memory, or Virat V1 Pro 5G if you want more physical RAM. Check costs for matching new units and exact storage.</p>
<div class="virat-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}lava-bold-n2-5g/">Lava Bold N2 5G</a></th><th scope="col"><a href="{hub}lava-virat-v1-pro-5g/">Lava Virat V1 Pro 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check retailer prices</a></td><td><a href="{hub}lava-bold-n2-5g/#prices">Check retailer prices</a></td><td><a href="{hub}lava-virat-v1-pro-5g/#prices">Check retailer prices</a></td></tr>
<tr><th scope="row">Processor</th><td>UNISOC T8200</td><td>UNISOC T8200</td><td>UNISOC T8200</td></tr>
<tr><th scope="row">Camera</th><td>13 MP main · 5 MP front</td><td>13 MP main · 5 MP front</td><td>50 MP main · 8 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh listed</td><td>6,000 mAh listed</td><td>6,000 mAh listed</td></tr></tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

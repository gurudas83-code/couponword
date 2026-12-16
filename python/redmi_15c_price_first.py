"""Scoped Redmi 15C 5G buying guide, preserving dated India evidence."""
from html import escape as e

TITLE = "Redmi 15C 5G price in India: variants, charger and specifications"
META = "Compare Redmi 15C 5G India variants, dated Flipkart prices, the 33 W box charger, dual SIM and microSD, and two Redmi alternatives."


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    if model["exact_variant"] != "4/128 Dusk Purple":
        raise ValueError("Redmi 15C requires the original 4/128 Dusk Purple observation")
    n, d = e(model["name"]), e(checked)
    product = e(model["reporting"], quote=True)
    amount = model["observed_inr"]
    listing, maker = e(model["listing"], quote=True), e(model["manufacturer"], quote=True)
    links = "".join(f"<li>{x}</li>" for x in sources if x)
    return f"""
<style>
.r15c-table{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.r15c-table table,#price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.r15c-table caption{{text-align:left;padding:.6rem;font-weight:700}}
#buyer-comparison table{{min-width:32rem}}
.r15c-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
#bank-offers .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
#specs summary{{cursor:pointer;padding:.5rem 0}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{n}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail"><div><h1>{n} price in India and variants</h1>
<p>All three India versions have 128 GB of storage. Choose how much physical RAM you need, and check the exact 5G variant before paying.</p></div>
<figure class="audit-phone-illustration"><img src="{e(image)}" alt="{e(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{n} price and India variants</h2>
<div class="r15c-table" role="region" aria-label="{n} variant prices" tabindex="0"><table>
<caption>India configurations: physical RAM and storage</caption>
<thead><tr><th scope="col">Physical RAM</th><th scope="col">Storage</th></tr></thead>
<tbody><tr><th scope="row">4 GB</th><td>128 GB</td></tr>
<tr><th scope="row">6 GB</th><td>128 GB</td></tr>
<tr><th scope="row">8 GB</th><td>128 GB</td></tr></tbody></table></div>
<p id="buyer-variants">Xiaomi lists 4 GB, 6 GB and 8 GB of physical RAM, and three colours: Dusk Purple, Midnight Black and Moonlight Blue. More RAM does not mean more storage. The Flipkart link opens the model's variant selector; confirm the displayed RAM and colour. <a href="{product}">View Redmi 15C 5G on Xiaomi India</a>.</p>
<details id="redmi-15c-saved-prices"><summary>Earlier Flipkart records: <time datetime="{d}">{d} (IST)</time></summary>
<ul><li>4 GB / 128 GB · Dusk Purple: ₹{amount:,}</li>
<li>6 GB / 128 GB · Midnight Black: ₹20,185</li>
<li>6 GB / 128 GB · Moonlight Blue: ₹20,334</li></ul>
<p>These saved amounts were above ₹15,000. They are not current checkout prices. No checkout PIN was verified.</p></details>
<details id="redmi-15c-launch-prices"><summary>Historical launch prices *</summary><p><a href="{e(model["launch_source"])}">India launch {e(model["launch_date"])}</a> · first sale {e(model["sale_date"])}. {e(model["historical_launch_price"])} Launch prices are not current offers.</p></details></section>
<section id="bank-offers"><h2>Bank offers and coupons</h2><p>Check the retailer for today's payable price, card offers or coupons for your variant and delivery PIN.</p>
<p><a class="compare-button" href="{listing}">Check price on Flipkart</a></p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="r15c-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want to keep both SIMs in use and add a microSD card for more photos and downloads.</li><li>You want bigger controls and are happy with a 6.9-inch HD+ display.</li><li>You want a 6,000 mAh typical battery and a 33 W adapter in the standard India box.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>₹15,000 is a hard cap and the exact checkout price is higher.</li><li>You need sharper Full HD+ text or a lighter phone. Xiaomi lists this one at 211 g.</li></ul></article></div></section>
<section id="specs"><h2>{n} key specifications</h2>
<table id="price-first-specs"><caption>Reviewed India 5G hardware</caption><tbody>
<tr><th scope="row">Display</th><td>6.9-inch LCD, 1600 × 720 HD+; up to 120 Hz in supported apps.</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Dimensity 6300 · Mali-G57 MC2.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main plus auxiliary · 8 MP front; up to 1080p at 30 fps.</td></tr>
<tr><th scope="row">Battery and charging</th><td>6,000 mAh typical; up to 33 W wired input and 10 W reverse output.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>SA: n1/n3/n5/n8/n28/n40/n78; NSA: n1/n3/n40/n78/n8. Android 15 with HyperOS 2 at launch; two OS upgrades and four years of security updates listed.</td></tr>
<tr><th scope="row">In the box</th><td><a href="{maker}">Xiaomi India</a> lists a 33 W adapter. The exact seller pack was not independently verified.</td></tr>
</tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>{sheet}
<p><strong>Maker and India distribution:</strong> {e(model["maker_and_distribution"])}</p>
<p>Manufacturer ratings are not independent tests. Source links distinguish the India model from retailer observations.</p>
<ul>{links}</ul><p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<details id="box-and-protection"><summary>Box contents and protection · IP64</summary>
<p>The <a href="{maker}">standard India pack</a> lists a 33 W adapter, USB-C cable, SIM tool, case and documents. Check the exact seller pack. IP64 is dust-tight and splash protection in lab tests, not an immersion rating. <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP tests mean</a>.</p></details>
<h3 id="before-you-pay">Before you pay</h3><p>Match the 5G model, RAM, colour, seller and delivery PIN. Use the <a href="{hub}#budget-cost">checkout calculator</a>; don't add an adapter cost if the included charger meets your needs.</p>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Can both SIMs stay in use with a microSD card?</summary><p><a href="{maker}">Xiaomi India lists dual SIM plus microSD</a>, with expansion up to 1 TB. The card is sold separately.</p></details>
<details><summary>Is a 33 W charger included?</summary><p>Yes, in the <a href="https://www.mi.com/in/product/redmi-15c-5g/faq/">standard India box</a>. The separate 10 W reverse rating is power sent out to a compatible device.</p></details>
<details><summary>Does the 8 GB version also have more storage?</summary><p>No. It has more physical RAM, but all three configurations list 128 GB. Memory extension uses storage and is not physical RAM.</p></details>
</div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>The <a href="https://www.mi.com/in/product/redmi-17c-5g/specs/">17C</a> starts on Android 16 versus Android 15 for the 15C, but tops out at 6 GB physical RAM. Both list 6,000 mAh typical capacity, a 33 W in-box charger and 10 W wired reverse charging. The <a href="https://www.mi.com/in/product/redmi-15-5g/specs/">Redmi 15 5G</a> has a sharper Full HD+ display and a larger listed battery. Check prices for the exact India variants.</p>
<div class="r15c-table" role="region" aria-label="{n} compared with two alternatives" tabindex="0"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{n}</th><th scope="col"><a href="/phones/new-india-mobiles/redmi-17c-5g/">Redmi 17C 5G</a></th><th scope="col"><a href="{hub}redmi-15-5g/">Redmi 15 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="{listing}">Check price on Flipkart</a></td><td><a href="https://www.mi.com/in/product/redmi-17c-5g/">View on Xiaomi India</a></td><td><a href="https://www.mi.com/in/product/redmi-15-5g/">View on Xiaomi India</a></td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 6300</td><td>Dimensity 6300</td><td>Snapdragon 6s Gen 3</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main · 8 MP front</td><td>50 MP main · 8 MP front</td><td>50 MP main · 8 MP front</td></tr>
<tr><th scope="row">Battery</th><td>6,000 mAh typical</td><td>6,000 mAh typical</td><td>7,000 mAh typical</td></tr></tbody></table></div></section>
<p class="muted">{e(caption)}</p>"""

"""Price-first buyer guide for the existing India POCO X6 Neo 5G audit."""
from html import escape

TITLE = "POCO X6 Neo 5G price in India: variants and charger in the box"
META = "Check the dated POCO X6 Neo 5G Flipkart price, 8/128 and 12/256 GB variants, 120 Hz AMOLED screen and included 33 W charger."
LISTING = "https://www.flipkart.com/poco-x6-neo-5g-astral-black-128-gb/p/itm62ea93415afb4"
LISTING_256 = "https://www.flipkart.com/poco-x6-neo-5g-astral-black-256-gb/p/itm92b6e8a77371b"
LAUNCH = "https://www.prnewswire.com/in/news-releases/poco-x6-neo-debuts-in-india-segment-best-amoled-bezel-less-display-sleek-design-302088451.html"
CHIP = "https://www.mediatek.com/products/smartphones/mediatek-dimensity-6080"
VARIANT = "8/128 Astral Black (2312FRAFDI)"


def supports(model, checked):
    return (model.get("model_key") == "poco|x6 neo 5g" and model.get("listing") == LISTING
            and model.get("exact_variant") == VARIANT
            and model.get("observed_inr") == 13880 and checked == "2026-12-05"
            and model.get("availability") == "Out of stock" and model.get("checkout_pin_verified") is False)


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    name, amount = escape(model["name"]), model["observed_inr"]
    return f"""
<style>
.u15 .x6-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .x6-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .x6-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #india-price-availability a.compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #india-price-availability details>summary{{cursor:pointer;padding:.55rem 0}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .x6-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="x6-scroll" tabindex="0" role="region" aria-label="{name} variant listings"><table>
<caption>Exact India listings on Flipkart</caption>
<thead><tr><th scope="col">Variant</th><th scope="col">Where to check today’s price</th></tr></thead>
<tbody><tr><th scope="row">8 GB + 128 GB · Astral Black</th><td><a class="compare-button" href="{LISTING}">Check 8/128 GB on Flipkart</a></td></tr>
<tr><th scope="row">12 GB + 256 GB · Astral Black</th><td><a class="compare-button" href="{LISTING_256}">Check 12/256 GB on Flipkart</a></td></tr></tbody></table></div>
<details id="x6neo-recorded-prices"><summary>Recorded prices, not live offers</summary>
<p><time datetime="{escape(checked)}">5 Dec 2026</time> (IST): Flipkart seller festivedealss listed the 8 GB / 128 GB Astral Black (2312FRAFDI) pack at ₹{amount:,}. Both Astral Black variants were out of stock at that check. There is no saved 12/256 GB price from this check. No checkout PIN was verified. No current under-₹15,000 offer is verified.</p></details>
<details id="x6neo-launch-prices"><summary>Historical launch prices <span aria-hidden="true">★</span></summary><p><a href="{LAUNCH}">India launch {escape(model['launch_date'])}</a> · first sale {escape(model['sale_date'])}. {escape(model['historical_launch_price'])} These are not active offers.</p></details></section>
<section id="bank-offers"><h2>Lowest price with bank offers and coupons</h2>
<p>Check the exact Flipkart listing above for any card discount or coupon and the final total for your PIN. No current same-variant instant discount or coupon is verified here.</p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="x6-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want a lighter phone without moving to an HD+ screen. POCO India lists a 175 g handset with a 120 Hz Full HD+ AMOLED panel; 120 Hz does not guarantee a game's frame rate.</li>
<li>You want a 3.5 mm jack for wired earphones.</li>
<li>You need more room for offline video: compare the 12 GB / 256 GB version, if the final price still fits your budget.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul>
<li>You need 4K rear video or documented OIS. The reviewed India pack lists up to 1080p at 30 fps for rear video; compare M7 Pro for OIS, not for 4K.</li>
<li>You must use two SIMs and a memory card together. The reviewed 8 GB / 128 GB pack lists a hybrid slot, shared with microSD.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India POCO X6 Neo 5G at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.67-inch Full HD+ 120 Hz AMOLED; Gorilla Glass 5.</td></tr>
<tr><th scope="row">Processor</th><td><a href="{CHIP}">MediaTek Dimensity 6080</a>, 6 nm.</td></tr>
<tr><th scope="row">Camera</th><td>108 MP main + 2 MP depth; 16 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>5,000 mAh; up to 33 W wired charging.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>5G; India bands are listed under Operating Frequency on <a href="{LISTING}">the exact retailer page</a>. Android 13 / MIUI 14 at launch. POCO announced 2 OS upgrades and 4 years of security updates, not 4 more years from purchase.</td></tr>
<tr><th scope="row">In the box</th><td>The reviewed Astral Black 8/128 GB listing names a 33 W charger, USB-C cable and protective case.</td></tr>
</tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<p>Manufacturer claims are not independent tests. Retailer observations, launch offers and checkout prices are separate.</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}</ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<details id="box-and-protection"><summary>Box contents and protection</summary>
<p><a href="{LISTING}">Flipkart's exact Astral Black 8 GB / 128 GB pack</a> also lists the SIM pin and documentation. The 33 W box adapter and 33 W supported handset input are separate facts. Check the original sealed pack; retailer bundles can differ.</p>
<p><a href="{LAUNCH}">POCO India</a> gives IP54, a lab-tested dust and splash rating, not waterproofing. <a href="https://www.fonearena.com/blog/419075/poco-x6-neo-price-india-specifications.html">India model cross-check</a> · <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP tests mean</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Match the full X6 Neo 5G name, 2312FRAFDI India model code and physical RAM/storage. Check seller, sealed-box contents and final price for your PIN. <a href="{hub}#budget-cost">Calculate your total cost</a>.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Which pack lists a charger?</summary><p>The exact reviewed Astral Black 8/128 GB Flipkart pack names a 33 W adapter. Do not treat that list as a promise for a different seller bundle.</p></details>
<details><summary>Can you use a memory card with two SIMs?</summary><p>Not in the reviewed 8/128 GB pack: microSD uses the second SIM position. Compare the 256 GB variant if you want more built-in room without removing a SIM.</p></details>
<details><summary>Does the 108 MP label mean 4K or optical zoom?</summary><p>No. The exact retailer lists rear video up to 1080p at 30 fps. It describes 3× in-sensor zoom, not a separate optical zoom lens.</p></details>
</div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare POCO M7 Pro if you need main-camera OIS, or realme P1 if a flat AMOLED and up to 45 W handset charging suit you. Check each exact listing, since dated prices do not promise availability and battery size does not tell you actual runtime.</p>
<div class="x6-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}poco-m7-pro-5g/">POCO M7 Pro 5G</a></th><th scope="col"><a href="{hub}realme-p1-5g/">realme P1 5G</a></th></tr></thead><tbody>
<tr><th scope="row">Price</th><td><a href="#india-price-availability">Check retailer prices</a></td><td><a href="{hub}poco-m7-pro-5g/#india-price-availability">Check retailer prices</a></td><td><a href="{hub}realme-p1-5g/#india-price-availability">Check retailer prices</a></td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 6080</td><td>Dimensity 7025-Ultra</td><td>Dimensity 7050</td></tr>
<tr><th scope="row">Camera</th><td>108 + 2 MP rear · 16 MP front</td><td>50 MP OIS main + 2 MP · 20 MP front</td><td>50 + 2 MP rear · 16 MP front</td></tr>
<tr><th scope="row">Battery</th><td>5,000 mAh</td><td>5,110 mAh</td><td>5,000 mAh typical</td></tr></tbody></table></div>
</section>
<p class="muted">{escape(caption)}</p>"""

"""Buyer layout for the existing TECNO POVA Curve 5G India detail only."""
from datetime import date
from html import escape

TITLE = "TECNO POVA Curve 5G price in India: variants and curved display"
META = "Check TECNO POVA Curve 5G India variants, the Flipkart selector, 144 Hz curved AMOLED, 45 W charging and alternatives before buying."
LISTING = "https://www.flipkart.com/tecno-pova-curve-5g-neon-cyan-128-gb/p/itma403c7d655267"
VARIANT = "6/128 Neon Cyan (checked); selector could change SKU"
CHECKED = "2026-12-05"
AMAZON_SILVER_128 = "https://www.amazon.in/Slimmest-5500mAh-Segments-Languages-Assistant/dp/B0F79ZX5XG"
FLIPKART_SILVER_256 = "https://www.flipkart.com/tecno-pova-curve-5g-magic-silver-256-gb/p/itma403c7d655267"


def supports(model, checked):
    return (model.get("model_key") == "tecno|pova curve 5g"
            and checked == CHECKED and model.get("exact_variant") == VARIANT
            and model.get("listing") == LISTING and "observed_inr" in model
            and model["observed_inr"] is None)


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    name = escape(model["name"])
    day = escape(checked)
    checked_day = date.fromisoformat(checked)
    readable = f"{checked_day.day} {checked_day:%b %Y}"
    retailer = escape(model["listing"])
    maker = escape(model["manufacturer"])
    model_specs = escape(model["secondary_listing"])
    launch = escape(model["launch_source"])
    return f"""
<style>
.u15 .pova-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .pova-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .pova-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #india-price-availability .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .pova-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
<p>This is the original POVA Curve 5G with a curved 144 Hz AMOLED. Choose your India memory variant first. No current checkout price under ₹15,000 is verified.</p></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="pova-scroll" tabindex="0" role="region" aria-label="{name} variants and store links"><table>
<caption>India memory variants and where to check prices</caption>
<thead><tr><th scope="col">Variant</th><th scope="col">Store link</th></tr></thead>
<tbody><tr><th scope="row">6 GB + 128 GB · Neon Cyan</th><td><a class="compare-button" href="{retailer}">Choose variant on Flipkart</a></td></tr>
<tr><th scope="row">8 GB + 128 GB · Magic Silver</th><td><a href="{AMAZON_SILVER_128}">Check price on Amazon</a></td></tr>
<tr><th scope="row">8 GB + 256 GB · Magic Silver</th><td><a href="{FLIPKART_SILVER_256}">Check selection on Flipkart</a></td></tr></tbody></table></div>
<p id="buyer-variants">Flipkart uses one selector. It can open <strong>Magic Silver, 8 GB / 256 GB</strong> even from a Neon Cyan 6 GB / 128 GB link. Confirm RAM, storage and colour before using the price. <a href="{maker}">See TECNO India specifications</a>.</p>
<details id="pova-saved-store"><summary>Earlier Flipkart listing check ★</summary><p>No payable price or stock was verified for Neon Cyan 6 GB / 128 GB on <time datetime="{day}">{readable} IST</time>. No checkout PIN was verified. This is a dated record, not today’s price or stock.</p></details>
<details id="pova-launch-prices"><summary>Historical launch prices ★</summary><p><a href="{launch}">India launch {escape(model["launch_date"])}</a> · first sale {escape(model["sale_date"])}. Historical launch prices: {escape(model["historical_launch_price"])} These are not current offers. Check today’s price on the retailer site.</p></details></section>
<section id="bank-offers"><h2>Bank offers and coupons</h2>
<p>No current instant bank discount or coupon is verified for the reviewed variant. Check the retailer’s terms and compare the final payable amount for the same variant.</p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="pova-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You specifically want a curved 144 Hz AMOLED in a slim phone. <a href="{model_specs}">TECNO's model page</a> lists 177 g and 7.45 mm; the screen edges feel different from a flat panel.</li>
<li>A listed 5,500 mAh battery and up to 45 W wired charging suit how you top up.</li>
<li>You want more room for videos and games and can verify the 256 GB variant at a price you are happy with.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>₹15,000 is a hard cap and the exact variant does not come in below it at checkout.</li><li>You prefer a flat screen or want optical stabilization on the main camera; compare the POCO M7 Pro 5G.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.78-inch curved AMOLED, up to 144 Hz. Sources differ on exact pixel count and protective glass; see the full evidence.</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Dimensity 7300 Ultimate.</td></tr>
<tr><th scope="row">Camera</th><td>64 MP Sony IMX682 main + 2 MP portrait; 13 MP front.</td></tr>
<tr><th scope="row">Battery and charging</th><td>5,500 mAh; up to 45 W wired.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>Dual nano-SIM and 5G. Exact India bands not confirmed here. Android 15 / HiOS 15 at launch.</td></tr>
<tr><th scope="row">In the box</th><td>Charger not confirmed for Neon Cyan 6 GB / 128 GB. The separate Magic Silver 8 GB / 256 GB selection lists a 45 W adapter.</td></tr></tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<p>Manufacturer claims are not independent tests. Retailer observations, launch offers, bank benefits and checkout prices are separate.</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}</ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<details id="box-and-protection"><summary>Box contents and protection</summary><p>The <a href="{FLIPKART_SILVER_256}">Magic Silver 8 GB / 256 GB selection</a> lists a 45 W adapter, USB-C cable, SIM tool, case and paperwork; this does not confirm the Neon Cyan 6 GB / 128 GB pack. Seller bundles and sealed-box contents can differ. <a href="{maker}">TECNO India</a> lists IP64 dust and splash resistance. This is a lab rating, not a waterproof guarantee. Avoid deliberate immersion, seawater and showers. <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP tests mean</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Recheck the selected variant, return terms and final payable amount after entering your PIN. If you already own a case or screen protector, check that it is for this curved model. <a href="{hub}#budget-cost">Calculate your total cost</a>.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Will the 144 Hz AMOLED screen run games at 144 FPS?</summary><p>Not necessarily. 144 Hz describes the screen. Check the FPS setting offered on this exact phone in your game and whether it stays smooth in a longer session.</p></details>
<details><summary>Does the 6 GB / 128 GB variant come with a 45 W charger?</summary><p>Not confirmed for the reviewed Neon Cyan pack. The 45 W charging spec is for the phone; the adapter is listed for the separate Magic Silver 8 GB / 256 GB selection.</p></details>
<details><summary>Is this the POVA Curve 2?</summary><p>No. This is the original POVA Curve 5G. Don't use Curve 2 specifications or buy a Curve 2 case for it.</p></details></div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare the POCO if main-camera stabilization matters more than curved edges, or the iQOO if you want a larger listed battery and prefer a flat LCD. Check each exact variant's current cost before deciding.</p>
<div class="pova-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}poco-m7-pro-5g/">POCO M7 Pro 5G</a></th><th scope="col"><a href="{hub}iqoo-z10x-5g/">iQOO Z10x 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check store prices</a></td><td><a href="{hub}poco-m7-pro-5g/#india-price-availability">Check store prices</a></td><td><a href="{hub}iqoo-z10x-5g/#india-price-availability">Check store prices</a></td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 7300 Ultimate</td><td>Dimensity 7025-Ultra</td><td>Dimensity 7300</td></tr>
<tr><th scope="row">Camera</th><td>64 + 2 MP rear · 13 MP front</td><td>50 MP main with OIS · 20 MP front</td><td>50 + 2 MP rear · 8 MP front</td></tr>
<tr><th scope="row">Battery</th><td>5,500 mAh</td><td>5,110 mAh</td><td>6,500 mAh typical</td></tr></tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

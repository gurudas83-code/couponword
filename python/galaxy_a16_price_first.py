"""Buyer view of the existing India Galaxy A16 5G audit, with dated evidence."""
from datetime import date
from html import escape

TITLE = "Samsung Galaxy A16 5G price in India: variants and updates"
META = "See the older Galaxy A16 5G India price, check the exact variant's security end date, and compare the separately sold 25 W charger and alternatives."
LISTING = "https://www.flipkart.com/samsung-galaxy-a16-5g-light-green-128-gb/p/itm8026353efa9d5"
GREEN_6 = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a16-5g-light-green-128gb-sm-a166plgbins/"
GREEN_8 = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a16-5g-light-green-128gb-sm-a166plghins/"
GOLD_256 = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a16-5g-gold-256gb-sm-a166pzdiins/"
CHARGER = "https://www.samsung.com/in/multistore/in_1001/feature.SM-A166PZKIINS-R/"
MODEL_6 = "https://www.samsung.com/in/multistore/in_family/feature.SM-A166PZKBINS-R/"


def supports(model, checked):
    return (model.get("model_key") == "samsung|galaxy a16 5g"
            and checked == "2026-12-05" and model.get("observed_inr") == 13047
            and model.get("listing") == LISTING and model.get("exact_variant") == "6/128 Light Green"
            and model.get("availability") == "Out of stock" and not model.get("checkout_pin_verified"))


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    name, day = escape(model["name"]), escape(checked)
    retailer, launch = escape(model["listing"]), escape(model["launch_source"])
    checked_date = date.fromisoformat(checked)
    readable_day = f"{checked_date.day} {checked_date:%b %Y}"
    price = f"₹{model['observed_inr']:,}"
    return f"""
<style>
.u15 .a16-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .a16-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .a16-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #india-price-availability .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .a16-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
<p>Check the exact India variant before comparing prices. Samsung lists six years of security maintenance, and the 25 W wall charger is sold separately.</p></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="a16-scroll" tabindex="0" role="region" aria-label="{name} variant and store links"><table>
<caption>Exact India variants and where to check prices</caption>
<thead><tr><th scope="col">Variant</th><th scope="col">Store link</th></tr></thead>
<tbody><tr><th scope="row">6 GB + 128 GB · Light Green</th><td><a class="compare-button" href="{retailer}">Check price on Flipkart</a></td></tr>
<tr><th scope="row">8 GB + 128 GB · Light Green</th><td><a href="{GREEN_8}buy/">Check Samsung India</a></td></tr>
<tr><th scope="row">8 GB + 256 GB · Gold</th><td><a href="{GOLD_256}buy/">Check Samsung India</a></td></tr></tbody></table></div>
<p>No exact Amazon listing was verified for these variants.</p>
<p id="buyer-variants">Match RAM and storage before you compare prices. The <a href="{GOLD_256}">8 GB / 256 GB India model</a> gives you more storage without using the second SIM position for microSD. No checkout PIN was verified.</p>
<details id="a16-saved-store-price"><summary>Earlier Flipkart record ★</summary><p>Light Green 6 GB / 128 GB: <a href="{retailer}">{price}</a> on <time datetime="{day}">{readable_day} IST</time> (out of stock when checked). Not a current offer.</p></details>
<details id="a16-launch-prices"><summary>Historical launch prices ★</summary><p>Samsung’s India SKU record is dated {escape(model["launch_date"])}; <a href="{launch}">{escape(model["sale_date"])}</a>. Historical prices for the original variants: {escape(model["historical_launch_price"])} They are not current prices.</p></details></section>
<section id="bank-offers"><h2>Lowest price with bank offers and coupons</h2>
<p>No current instant bank discount or coupon is verified for this exact variant. Check stock and the final amount for your PIN, including a charger only if you need one.</p>
</section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="a16-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want to keep a phone for several years. <a href="{MODEL_6}">Samsung India states up to six generations of OS upgrades and six years of security maintenance</a>. That window does not start again on the day you buy it.</li>
<li>You want a 6.7-inch Full HD+ Super AMOLED screen for reading and video.</li>
<li>You want an ultrawide for group pictures and can live without main-camera OIS.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul><li>₹15,000 is a hard cap and the exact variant is not in stock at that price, or you need a 25 W wall charger included.</li><li>You prefer a 120 Hz screen or need stabilization on the main camera; compare the M35 5G or M36 5G.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India model at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.7-inch Full HD+ Super AMOLED, 2340 × 1080, up to 90 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Dimensity 6300 on the reviewed India model.</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main, 5 MP ultrawide, 2 MP macro; 13 MP front. No main-camera OIS.</td></tr>
<tr><th scope="row">Battery and charging</th><td>5,000 mAh typical, 4,860 mAh rated for Light Green 6/128 GB; up to 25 W wired.</td></tr>
<tr><th scope="row">5G bands and OS</th><td><a href="{GREEN_6}">Samsung India Light Green 6/128 sheet</a>: n1/n3/n5/n7/n8/n26/n28/n66/n40/n41/n77/n78. Android 14 / One UI 6.1 at launch.</td></tr>
<tr><th scope="row">In the box</th><td><a href="{CHARGER}">Samsung India says the 25 W wall charger is sold separately</a>. Other items or seller bundles were not verified for the reviewed pack.</td></tr></tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<p>Manufacturer claims are not independent tests. Retailer observations, launch offers, bank benefits and checkout prices are separate.</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}</ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<details id="box-and-protection"><summary>Box contents and protection</summary><p>The 25 W wall charger is sold separately. Ask the seller if the selected bundle includes any extras. IP54 covers dust and splashes in lab tests, not immersion. <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP tests mean</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Check your PIN, return terms, RAM/storage and model code. If you use two SIMs already, decide whether 128 GB is enough without microSD. <a href="{hub}#budget-cost">Calculate the final total</a>, including a compatible charger only if you need one.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>When do Galaxy A16 5G security updates end?</summary><p>Samsung India lists 31 October 2030 for the <a href="{GREEN_6}">Light Green 6 GB / 128 GB</a> and 30 September 2030 for the <a href="{GREEN_8}">Light Green 8 GB / 128 GB</a>. Check the page for the exact SKU you are buying.</p></details>
<details><summary>Can I use two SIMs and microSD together?</summary><p>Not in the reviewed India hybrid tray. The memory card uses the second SIM position.</p></details>
<details><summary>Does the A16 5G come with a 25 W wall charger?</summary><p>No standard 25 W wall charger is included according to Samsung India. If a seller advertises a bundle, check exactly what it contains.</p></details></div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare M35 5G if you want a larger listed battery and main-camera OIS, or M36 5G if you want OIS and a newer launch OS without the M35's extra weight. Check each exact price rather than assuming that all three are under ₹15,000.</p>
<div class="a16-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}samsung-galaxy-m35-5g/">Samsung Galaxy M35 5G</a></th><th scope="col"><a href="{hub}samsung-galaxy-m36-5g/">Samsung Galaxy M36 5G</a></th></tr></thead>
<tbody><tr><th scope="row">Price</th><td><a href="#india-price-availability">Check today’s store price</a></td><td><a href="{hub}samsung-galaxy-m35-5g/#india-price-availability">Check today’s store price</a></td><td><a href="{hub}samsung-galaxy-m36-5g/#india-price-availability">Check today’s store price</a></td></tr>
<tr><th scope="row">Processor</th><td>Dimensity 6300</td><td>Exynos 1380</td><td>Exynos 1380</td></tr>
<tr><th scope="row">Camera</th><td>50 MP main · 13 MP front</td><td>50 MP main with OIS · 13 MP front</td><td>50 MP main with OIS · 13 MP front</td></tr>
<tr><th scope="row">Battery</th><td>5,000 mAh typical</td><td>6,000 mAh typical</td><td>5,000 mAh typical</td></tr></tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

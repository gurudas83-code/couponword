"""Buyer-first presentation for the existing exact India X6838 detail only."""
from html import escape

TITLE = "Infinix Note 40X 5G price in India: 256 GB variants and charger"
META = "Compare Infinix Note 40X 5G India variants, dated store prices, 18 W charging, box contents and differences from the Note 40 5G."
OEM_8 = "https://infinixmobiles.in/products/note-40x-5g?variant=50171769291028"
OEM_12 = "https://infinixmobiles.in/products/note-40x-5g?variant=50171769520404"
LISTING = "https://www.flipkart.com/infinix-note-40x-5g/p/itm9c39960257804"
LEGACY_VARIANT_LINK = "https://www.flipkart.com/infinix-note-40x-5g-starlit-black-256-gb/p/itm9c39960257804"
PACK = "https://www.flipkart.com/as/infinix-note-40x-5g-starlit-black-256-gb/p/itm9c39960257804?ov_redirect=true"
NOTE_40 = "https://infinixmobiles.in/pages/note-40-5g-specs"


def supports(model, checked):
    return (model.get("model_key") == "infinix|note 40x 5g"
            and model.get("listing") == OEM_8
            and model.get("observed_inr") == 12999
            and model.get("exact_variant") == "8/256 Starlit Black (X6838)"
            and model.get("availability") == "Notify me / out of stock"
            and "₹13,749 (12/256)" in model.get("listing_notes", "")
            and model.get("checkout_pin_verified") is False
            and checked == "2026-12-05")


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    name = escape(model["name"])
    maker = escape(model["manufacturer"])
    rows = (
        ("Price", "See dated records above", "See dated price on its page", "See dated price on its page"),
        ("Processor", "Dimensity 6300", "Dimensity 7020", "Dimensity 7300 Ultimate"),
        ("Camera", "108 MP main · 8 MP front", "108 MP main · 32 MP front", "50 MP main · 8 MP front"),
        ("Battery", "5,000 mAh", "5,000 mAh", "5,500 mAh typical"),
    )
    comparison = "".join(f'<tr><th scope="row">{label}</th><td>{one}</td><td>{two}</td><td>{three}</td></tr>'
                         for label, one, two, three in rows)
    source_links = "".join(f"<li>{link}</li>" for link in sources if link)
    return f"""
<style>
.u15 .x6838-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .x6838-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .x6838-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #bank-offers .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .x6838-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
<p>Infinix India showed <strong>₹12,999</strong> for <strong>8 GB / 256 GB · Starlit Black (X6838)</strong> on <time datetime="{checked}">5 Dec 2026 IST</time>, with “Notify me”. That is an old listing record, not a price you can check out at today.</p></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="x6838-scroll" tabindex="0" role="region" aria-label="{name} variant prices"><table>
<caption>India variant records, not current offers</caption><thead><tr><th scope="col">Variant</th><th scope="col">Flipkart price</th><th scope="col">Amazon price</th></tr></thead><tbody>
<tr><th scope="row">8 GB + 256 GB · Starlit Black</th><td>No exact price verified</td><td>No exact price verified</td></tr>
<tr><th scope="row">12 GB + 256 GB · Lime Green</th><td><a href="{LISTING}">Check the selected variant</a>; no exact checkout price verified</td><td>No exact price verified</td></tr></tbody></table></div>
<p>On 5 Dec 2026 IST, the Infinix India store showed <a href="{OEM_8}">₹12,999 for Starlit Black 8/256 GB</a> and <a href="{OEM_12}">₹13,749 for Lime Green 12/256 GB</a>, both with “Notify me”. Flipkart variants were marked out of stock in that check. No checkout PIN was verified.</p>
<details><summary>Historical launch prices</summary><p><a href="{escape(model['launch_source'])}">India launch {escape(model['launch_date'])}</a> · first sale {escape(model['sale_date'])}. {escape(model['historical_launch_price'])} That introductory offer is not current.</p></details></section>
<section id="bank-offers"><h2>Lowest price with bank offers and coupons</h2>
<p>No current instant card discount or coupon was verified for either variant. Check the RAM and colour selected by the store; the name in the link may differ from the selection shown.</p>
<p><a class="compare-button" href="{LISTING}">Check latest price on Flipkart</a></p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="x6838-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You save lots of offline videos or apps. Both India RAM options have 256 GB of UFS 2.2 storage, so you don't need to pay extra for 12 GB just to get 256 GB.</li>
<li>You want a sharp 120 Hz Full HD+ LCD for reading and scrolling.</li>
<li>You want stereo sound for videos from the phone speakers.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul>
<li>You want quick top-ups or verified wireless charging; the India X6838 listing specifies 18 W USB-C charging.</li>
<li>You need a confirmed OIS camera or a documented security-update end date. The OIS sources conflict and that update date is not verified.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India X6838 at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.78-inch Full HD+ IPS LCD, 2460 × 1080, up to 120 Hz.</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Dimensity 6300; Arm Mali-G57 MC2.</td></tr>
<tr><th scope="row">Camera</th><td>108 MP main + 2 MP + AI lens; 8 MP front, per the India X6838 listing. OIS not verified.</td></tr>
<tr><th scope="row">Battery and charging</th><td>5,000 mAh; 18 W USB-C charging.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>n1/n3/n5/n8/n28/n38/n40/n41/n77/n78; Android 14 / XOS 14 at launch.</td></tr>
<tr><th scope="row">In the box</th><td><a href="{PACK.replace('&', '&amp;')}">Flipkart's selected Lime Green 12/256 GB listing</a> names an adapter but doesn't state its wattage. The Starlit Black 8/256 GB pack is not confirmed.</td></tr>
</tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<ul>{source_links}<li><a href="{LEGACY_VARIANT_LINK}">Previously recorded Flipkart URL</a>; the variant shown can differ from the URL.</li></ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<details id="box-and-protection"><summary>Box contents and protection</summary>
<p>The reviewed Lime Green 12/256 GB seller listing names an adapter, USB-C cable, TPU case, stickers, SIM tool and documentation. Recheck its selected variant at purchase. This isn't confirmation of every India pack or seller bundle.</p>
<p>IP52 is dust protection and protection against dripping water in the tilted lab test. It does not establish splash, rain or immersion protection. <a href="{LISTING}">Model rating</a> · <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP tests mean</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Match X6838 and the RAM, colour, written warranty and sealed-box contents. Check final price and availability for your PIN. <a href="{hub}#budget-cost">Calculate your total cost</a>.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Does the Note 40X 5G have wireless charging?</summary><p>Wireless charging is not verified for X6838. The separate <a href="{NOTE_40}">India Note 40 5G (X6852)</a> lists 15 W wireless charging. Don't assume that applies to the 40X.</p></details>
<details><summary>Do I need the 12 GB variant for more storage?</summary><p>No. Both offer 256 GB built-in storage. The extra physical RAM is for keeping more apps open, not for storing more files. Extended RAM is not extra physical memory.</p></details>
<details><summary>Does an 18 W phone rating prove an 18 W charger is in the box?</summary><p>No. 18 W is the handset's documented wired charging rating. The reviewed 12/256 GB listing names an adapter without a wattage. Ask the seller to confirm your pack.</p></details>
</div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Choose the Note 40 5G if you want AMOLED and documented wireless charging. Compare the Note 50X 5G if faster wired charging or rear 4K video is more useful; its screen is HD+, not Full HD+. These are different India models and may not cost the same.</p>
<div class="x6838-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}infinix-note-40-5g/">Infinix Note 40 5G</a></th><th scope="col"><a href="{hub}infinix-note-50x-5g/">Infinix Note 50X 5G</a></th></tr></thead><tbody>{comparison}</tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

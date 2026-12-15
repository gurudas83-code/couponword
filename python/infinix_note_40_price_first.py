"""Price and wireless-charging guidance for the existing India X6852 detail."""
from html import escape

TITLE = "Infinix Note 40 5G price in India: 8/256 GB and wireless charging"
META = "See dated Infinix Note 40 5G India prices, the 8/256 GB variant, 33 W wired and 15 W wireless charging, and what the seller lists in the box."
OEM = "https://infinixmobiles.in/products/note-40-5g"
BLACK = OEM + "?variant=50170650165524"
GOLD = OEM + "?variant=50170650231060"
SPECS = "https://infinixmobiles.in/pages/note-40-5g-specs"
FLIPKART = "https://www.flipkart.com/infinix-note-40-5g/p/itm72c4c7b7d8834"
GOLD_BOX = "https://www.flipkart.com/hi/infinix-note-40-5g/p/itm72c4c7b7d8834"
NOTE_40X = "https://infinixmobiles.in/pages/note-40x-5g-specs"


def supports(model, checked):
    return (model.get("model_key") == "infinix|note 40 5g"
            and model.get("listing") == OEM and model.get("secondary_listing") == FLIPKART
            and model.get("observed_inr") == 17999
            and model.get("exact_variant") == "8/256 Obsidian Black (X6852)"
            and model.get("availability") == "Notify me"
            and "Flipkart/Flashstar Commerce listed ₹19,999" in model.get("listing_notes", "")
            and model.get("checkout_pin_verified") is False and checked == "2026-12-05")


def detail(model, checked, hub, sheet, sources, *, image, alt, caption):
    name = escape(model["name"])
    rows = (
        ("Price", "See dated records above", "See dated price on its page", "See dated price on its page"),
        ("Processor", "Dimensity 7020", "Dimensity 6300", "Dimensity 7300 Ultimate"),
        ("Camera", "108 MP main · 32 MP front", "108 MP main · 8 MP front", "50 MP main · 8 MP front"),
        ("Battery", "5,000 mAh typical", "5,000 mAh", "5,500 mAh typical"),
    )
    compare_rows = "".join(f'<tr><th scope="row">{key}</th><td>{a}</td><td>{b}</td><td>{c}</td></tr>'
                           for key, a, b, c in rows)
    return f"""
<style>
.u15 .x6852-scroll{{overflow:auto;border:1px solid #cbded8;border-radius:.7rem}}
.u15 .x6852-scroll table,.u15 #price-first-specs{{min-width:0;overflow-wrap:anywhere}}
.u15 .x6852-scroll caption{{text-align:left;padding:.6rem;font-weight:700}}
.u15 #buyer-comparison table{{min-width:32rem}}
.u15 #bank-offers .compare-button{{display:inline-flex;align-items:center;min-height:44px;color:#fff}}
.u15 #specs summary{{cursor:pointer;padding:.55rem 0}}
.u15 .x6852-choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.6rem}}
@media(max-width:520px){{.u15 #india-price-availability :is(td,th){{padding:.4rem}}}}
</style>
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{hub}">Phones under ₹15,000</a> / <span aria-current="page">{name}</span></nav>
<div class="audit-phone-name-row audit-phone-name-detail">
<div><h1>{name} price in India and variants</h1>
<p>Infinix India showed <strong>₹17,999</strong> for <strong>8 GB / 256 GB · Obsidian Black (X6852)</strong> on <time datetime="{checked}">5 Dec 2026 IST</time>, with “Notify me”. That is an older record. This audit did not verify a checkout price under ₹15,000.</p></div>
<figure class="audit-phone-illustration"><img src="{escape(image)}" alt="{escape(alt)}" width="128" height="96" loading="eager" decoding="async"></figure></div>
<section id="india-price-availability"><h2>{name} price and India variants</h2>
<div class="x6852-scroll" tabindex="0" role="region" aria-label="{name} variant price records"><table>
<caption>India 8/256 GB listing evidence, not current offers</caption><thead><tr><th scope="col">Variant</th><th scope="col">Flipkart price</th><th scope="col">Amazon price</th></tr></thead><tbody>
<tr><th scope="row">8 GB + 256 GB · Obsidian Black or Titan Gold</th><td><a href="{FLIPKART}">₹19,999</a> · Flashstar Commerce, 5 Dec 2026 IST. The saved price record does not specify colour.</td><td>No exact price verified</td></tr>
</tbody></table></div>
<p>The <a href="{BLACK}">₹17,999 “Notify me” reference</a> was for Obsidian Black on the Infinix India store, not Flipkart. Infinix lists <a href="{GOLD}">Titan Gold</a> with the same 8 GB physical RAM and 256 GB storage. No checkout PIN was verified. Both recorded prices were above ₹15,000.</p>
<details><summary>Historical launch price</summary><p><a href="{escape(model['launch_source'])}">India launch {escape(model['launch_date'])}</a> · first sale {escape(model['sale_date'])}. {escape(model['historical_launch_price'])} The launch price is not a current offer.</p></details></section>
<section id="bank-offers"><h2>Lowest price with bank offers and coupons</h2>
<p>No current instant bank discount or coupon was verified for this exact model. If wireless charging is your reason to buy, compare the delivered phone price and any separate pad cost before counting a discount.</p>
<p><a class="compare-button" href="{FLIPKART}">Check latest price on Flipkart</a></p></section>
<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="x6852-choices"><article><h3>Buy if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You want to put the phone down to charge at your desk. <a href="{SPECS}">Infinix India</a> lists up to 15 W wireless charging for X6852 with compatible equipment.</li>
<li>You prefer a Full HD+ AMOLED screen with up to 120 Hz.</li>
<li>You want 256 GB built in without moving to a higher RAM variant.</li></ul></article>
<article><h3>Skip or compare first if</h3><ul>
<li>₹15,000 is a hard limit. Neither saved listing was within that budget, and the Infinix listing said “Notify me”.</li>
<li>You want faster wired top-ups or need a wireless pad supplied. The phone is rated up to 33 W wired and the reviewed seller box does not list a wireless pad.</li></ul></article></div></section>
<section id="specs"><h2>{name} key specifications</h2>
<table id="price-first-specs"><caption>India X6852 at a glance</caption><tbody>
<tr><th scope="row">Display</th><td>6.78-inch Full HD+ AMOLED, up to 120 Hz. Infinix lists 2436 × 1080; the selected Flipkart listing reports 2400 × 1080.</td></tr>
<tr><th scope="row">Processor</th><td>MediaTek Dimensity 7020; IMG BXM-8-256 GPU.</td></tr>
<tr><th scope="row">Camera</th><td>108 MP main with autofocus, 32 MP front. Infinix's India product highlight lists main-camera OIS; see the detailed evidence below.</td></tr>
<tr><th scope="row">Battery and charging</th><td>5,000 mAh typical; up to 33 W wired and 15 W wireless.</td></tr>
<tr><th scope="row">5G bands and OS</th><td>The reviewed Flipkart X6852 lists n1/n3/n5/n7/n8/n12/n20/n28/n38/n40/n41/n66/n77/n78. Android 14 / XOS 14 at launch.</td></tr>
<tr><th scope="row">In the box</th><td><a href="{GOLD_BOX}">Flipkart’s Titan Gold 8/256 GB pack</a> lists a wired adapter, USB-C cable and magnetic TPU case. Adapter wattage is not listed; a wireless charging pad is not listed either.</td></tr>
</tbody></table>
<details id="india-phone-evidence-audit"><summary>Full India evidence and specifications</summary>
{sheet}
<p><strong>Maker and India distribution:</strong> {escape(model["maker_and_distribution"])}</p>
<ul>{''.join('<li>'+link+'</li>' for link in sources if link)}</ul>
<p><a href="{hub}#india-eighteen-audit">See the other audited India models</a>.</p></details>
<details id="box-and-protection"><summary>Box contents and protection</summary>
<p>The documented Titan Gold seller pack also lists stickers, the SIM tool and documentation. A magnetic case is not a charger. For Obsidian Black or a seller bundle, confirm the exact box contents on the listing.</p>
<p>IP53 is dust protection and water spray protection at specified angles in the lab, not a waterproof guarantee. <a href="{OEM}">Model rating</a> · <a href="https://eur-lex.europa.eu/eli/C/2025/214/oj/eng">What IP tests mean</a>.</p></details>
<section id="before-you-pay"><h3>Before you pay</h3><p>Match X6852 and your colour. Check the PIN-specific total and the screen protector, charger or pad only if the exact seller promises one. <a href="{hub}#budget-cost">Calculate your total cost</a>.</p></section>
<div id="buyer-faqs"><h3>Buyer FAQ</h3>
<details><summary>Do I get a wireless charging pad in the box?</summary><p>The reviewed Titan Gold Flipkart box list includes a magnetic TPU case and a wired adapter, not a wireless charging pad. Confirm any separate pad or promotion before paying.</p></details>
<details><summary>Is the Note 40X 5G the same as this Note 40 5G?</summary><p>No. The Note 40 5G is X6852. The <a href="{NOTE_40X}">Note 40X (X6838) overview</a> lists 18 W wired charging; don't assume the Note 40’s 15 W wireless charging carries over.</p></details>
<details><summary>How much software support did Infinix advertise?</summary><p>Infinix advertised two years of Android updates and 36 months of security patches. That is the original promise, not a guarantee of a fresh 36 months after purchase or an exact security end date.</p></details>
</div></section>
<section id="buyer-comparison"><h2>Top alternatives and comparison</h2>
<p>Compare the Note 40X if you want 256 GB and don't need AMOLED or verified wireless charging. Compare the Note 50X if you prefer faster wired charging or rear 4K video and can accept HD+. Confirm the exact variant price before treating either as a saving.</p>
<div class="x6852-scroll" tabindex="0" role="region" aria-label="{name} compared with two alternatives"><table>
<thead><tr><th scope="col">What to compare</th><th scope="col">{name}</th><th scope="col"><a href="{hub}infinix-note-40x-5g/">Infinix Note 40X 5G</a></th><th scope="col"><a href="{hub}infinix-note-50x-5g/">Infinix Note 50X 5G</a></th></tr></thead><tbody>{compare_rows}</tbody></table></div></section>
<p class="muted">{escape(caption)}</p>"""

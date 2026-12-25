"""Buyer-facing exact-variant decision panel for the existing India budget guide."""
from html import escape

# Price and listing dates are explicit; these are not checkout or bank-offer promises.
# The retailer URLs refer to the indicated India options, not generic store searches.
ROWS = (
    ("moto-g45-5g", "Moto G45 5G", "8 GB / 128 GB · Brilliant Green", 11999, "2026-12-20",
     "Price checked on Flipkart; stock and delivery PIN not verified", "More physical RAM for less",
     "Snapdragon 6s Gen 3", "6.5-inch HD+ IPS LCD · 120 Hz", "Comparable HBM not stated",
     "5,000 mAh · up to 18 W", "Charger included: 20 W adapter and cable listed; case not confirmed",
     "50 MP main + 2 MP macro · 16 MP selfie", "1 Android upgrade + 3 years of security at launch", "IP52",
     "Consider it for 8 GB RAM and stereo speakers. The 120 Hz screen is still HD+, and this Motorola has a shorter published update commitment than many newer models.",
     "https://www.motorola.in/smartphones-moto-g-45-5g/p?skuId=536",
     "https://www.flipkart.com/motorola-g45-5g-brilliant-green-128-gb/p/itm4f3bbebe58a57"),
    ("realme-p1-5g", "realme P1 5G", "6 GB / 128 GB · Feather Blue", 13999, "2026-12-20",
     "Price checked on Flipkart; stock and delivery PIN not verified", "AMOLED without using the full budget",
     "Dimensity 7050", "6.67-inch FHD+ AMOLED · up to 120 Hz", "2,000 nits local peak (realme); HBM not stated",
     "5,000 mAh typical · 45 W", "Charger included: 45 W adapter, cable, case and screen film listed",
     "50 MP main + 2 MP monochrome · 16 MP selfie", "Android 14 at launch; remaining support not verified here", "IP54",
     "Consider it for sharper small text and the included 45 W charger. It lacks an ultrawide; confirm the remaining software support before buying older stock.",
     "https://www.realme.com/in/realme-p1-5g/specs",
     "https://www.flipkart.com/realme-p1-5g-feather-blue-128-gb/p/itmae4447062b5b5"),
    ("poco-m7-pro-5g", "POCO M7 Pro 5G", "6 GB / 128 GB · Lunar Dust", 14999, "2026-12-25",
     "Price checked on Flipkart; stock and delivery PIN not verified", "OIS main camera and an AMOLED screen",
     "Dimensity 7025-Ultra", "6.67-inch FHD+ AMOLED · up to 120 Hz", "1,200 nits HBM; 2,100 peak (POCO global spec)",
     "5,110 mAh · up to 45 W", "Charger included: 45 W adapter, cable and case listed",
     "50 MP main with OIS + 2 MP secondary camera · 20 MP selfie", "2 Android upgrades + 4 years of security reported at launch", "IP64",
     "Consider it if OIS and an AMOLED screen matter more than keeping money aside. The ₹14,999 reference is only ₹1 below the ceiling, before delivery or accessories; recheck checkout first.",
     "https://www.mi.com/global/product/poco-m7-pro-5g/specs/",
     "https://www.flipkart.com/x/p/itm59a079d57519a"),
    ("poco-m7-5g", "POCO M7 5G", "6 GB / 128 GB · Satin Black", 12499, "2026-12-20",
     "Price checked on Flipkart; stock and delivery PIN not verified", "Large screen at a lower reference price",
     "Snapdragon 4 Gen 2", "6.88-inch HD+ LCD · up to 120 Hz", "Up to 600 nits listed; HBM not identified",
     "5,160 mAh · up to 18 W", "Charger included: 33 W adapter listed; phone charges at up to 18 W",
     "50 MP main · 8 MP selfie", "2 Android upgrades + 4 years of security reported at launch", "IP52",
     "Consider it for a large display and 128 GB. Its HD+ panel is less sharp on paper than the two FHD+ choices, and the supplied adapter wattage is not the phone’s charging rate.",
     "https://www.youtube.com/watch?v=PeXbxexNcF8",
     "https://www.flipkart.com/poco-m7-5g-satin-black-128-gb/p/itm6bd5e3075275f"),
)

def listing_observation(slug):
    """Use the same exact-variant retailer observation on the guide and detail."""
    for row in ROWS:
        if row[0] == slug:
            return row[2], row[3], row[4], row[-1]
    return None


def e(value):
    return escape(str(value), quote=True)

def fmt(price):
    return f"₹{price:,}"

def card_spec_summary(specs, *, audit_record=False):
    core = ("Network", "RAM/storage", "Display", "Chipset", "Battery", "Charging")
    if audit_record:
        core = ("RAM/storage", "Display", "Chipset", "Battery & charging")
    labels = {"RAM/storage": "Physical RAM / storage options", "Charging": "Wired charging"}
    fields = [(labels.get(key, key), key) for key in (*core, *(k for k in specs if k not in core))]
    # Different records carry different verified facts; absent values are not
    # represented as unsupported hardware or as a confirmed absence.
    items = "".join(f"<div><dt>{e(label)}</dt><dd>{e(specs.get(key) or 'Not verified in the reviewed sources')}</dd></div>"
                    for label, key in fields)
    return f'<dl class="cw-u15-card-facts">{items}</dl>'

def render():
    jump = '<nav aria-label="On this page" class="cw-u15-jump"><a href="#compare-india-variants">Compare phones</a><a href="#budget-cost">Calculate total cost</a><a href="#u15-catalogue">Research catalogue</a><a href="#u15-buying-faqs">Buying FAQs</a></nav>'
    options = ['<option value="">No example selected</option>']
    table = []
    choices, notes = [], []
    for i, (slug,name,variant,price,checked,status,need,chip,screen,bright,battery,box,camera,updates,ip,note,maker,store) in enumerate(ROWS):
        href=f"/phones/under-15000/{slug}/"
        options.append(f'<option value="{price}">{e(name)} · {e(variant)} · {fmt(price)} ({checked})</option>')
        if i < 4:
            choices.append(f'<article><h3>{e(need)}</h3><p><a href="#buyer-{slug}">{e(name)}</a></p><p>{e(note)}</p></article>')
        table.append(
          f'<tr id="buyer-{slug}"><th scope="row"><a href="{href}">{e(name)}</a><span>{e(variant)}</span></th>'
          f'<td>{e(screen)}<span>{e(bright)}</span></td><td>{e(chip)}<span>{e(camera)}</span></td>'
          f'<td>{e(battery)}<span>{e(box)}</span></td><td>{e(updates)}<span>{e(ip)}</span></td>'
          f'<td><strong>{fmt(price)}</strong> · <time datetime="{checked}">{checked}</time><span>{e(status)}</span>'
          f'<a class="cw-u15-store" href="{e(store)}" rel="nofollow noopener">Check price at Flipkart ↗</a></td></tr>')
        notes.append(f'<li><strong>{e(name)}:</strong> {e(note)} <a href="{e(maker)}" rel="noopener">Maker source ↗</a> · <a href="{href}">Full India specifications</a></li>')
    calculator = f"""<section class="cw-u15-cost" id="budget-cost" aria-labelledby="budget-cost-heading">
<h2 id="budget-cost-heading">What will you actually pay?</h2>
<p id="budget-cost-help">Open the exact phone listing in the <a href="#compare-india-variants">comparison above</a>. Set your delivery PIN, then copy the final amount payable from the store’s order summary. You don’t need to place the order.</p>
<form id="u15-cost-form" data-checkout-first="true" aria-describedby="budget-cost-help">
<label for="u15-mode">How do you want to calculate?
<select id="u15-mode"><option value="checkout">I have the store’s final total</option><option value="estimate">I only have the phone price</option></select></label>
<div id="u15-checkout-fields" class="cw-u15-cost-inputs">
<label for="u15-checkout"><span>Store’s final payable amount (₹) · required</span><input id="u15-checkout" aria-describedby="u15-checkout-help" type="number" min="0" max="1000000" step="0.01" inputmode="decimal" required><small id="u15-checkout-help">Use the amount after delivery fees and any discounts already applied. Don’t enter an EMI instalment or subtract future cashback.</small></label>
</div>
<fieldset id="u15-estimate-fields" hidden disabled>
<legend>Build an estimate</legend>
<label for="u15-preset">Load a dated Flipkart price (optional)<select id="u15-preset">{''.join(options)}</select></label>
<div class="cw-u15-cost-inputs">
<label for="u15-price">Phone price before discounts (₹) · required<input id="u15-price" aria-describedby="u15-price-help" type="number" min="1" max="1000000" step="0.01" inputmode="decimal" required><small id="u15-price-help">Use the exact variant’s price before the discounts you enter below.</small></label>
<label for="u15-fees">Delivery or other fees (₹) · optional<input id="u15-fees" aria-describedby="u15-fees-help" type="number" min="0" max="1000000" step="0.01" inputmode="decimal"><small id="u15-fees-help">Set your PIN on the store. Copy extra fees from the order summary. Enter 0 if the store shows no fees; leave blank if unknown.</small></label>
<label for="u15-bank">Instant bank discount (₹) · optional<input id="u15-bank" aria-describedby="u15-bank-help" type="number" min="0" max="1000000" step="0.01" inputmode="decimal"><small id="u15-bank-help">Select the eligible card on the store. Enter only the reduction actually shown, not “up to” or cashback credited later.</small></label>
<label for="u15-exchange">Exchange credit (₹) · optional<input id="u15-exchange" aria-describedby="u15-exchange-help" type="number" min="0" max="1000000" step="0.01" inputmode="decimal"><small id="u15-exchange-help">Use the store’s exchange option for your old phone’s model and condition. Enter only the credit applied to this order; pickup inspection can change it.</small></label>
</div></fieldset>
<p id="u15-charger-estimate-help"><strong>Galaxy F06 5G / A06 5G:</strong> Charger sold separately. If you need one, budget about ₹1,200. Already have a compatible charger or paid for one in this order? Skip it. <a href="https://www.zepto.com/pn/samsung-original-25w-single-port-type-c-fast-charger-black-cable-not-included/pvid/fa163d39-5ab0-46c5-bdb0-77012b2d8850">Source: ₹1,199 listing, 11 Dec</a>.</p>
<div class="cw-u15-form-actions"><button type="button" id="u15-add-charger-estimate" data-amount="1200" aria-describedby="u15-charger-estimate-help">Add ₹1,200 charger estimate</button></div>
<label class="cw-u15-extra-toggle" for="u15-add-extras"><input id="u15-add-extras" type="checkbox" aria-controls="u15-extra-fields"> Add a separately bought charger, case or other accessory</label>
<fieldset id="u15-extra-fields" hidden disabled>
<legend>Only add items that aren’t already in your store total</legend>
<div class="cw-u15-cost-inputs">
<label for="u15-adapter">Extra charger (₹) · optional<input id="u15-adapter" aria-describedby="u15-adapter-help" type="number" min="0" max="1000000" step="0.01" inputmode="decimal"><small id="u15-adapter-help">Already have a compatible charger, or one comes in the box? Leave blank. Otherwise use the charger’s price from the store.</small></label>
<label for="u15-accessories">Other separate accessories (₹) · optional<input id="u15-accessories" aria-describedby="u15-accessories-help" type="number" min="0" max="1000000" step="0.01" inputmode="decimal"><small id="u15-accessories-help">Add a case, screen protector or other items only if you need them. Include any fee for the separate purchase once.</small></label>
</div></fieldset>
<div class="cw-u15-form-actions"><button type="submit">Calculate total</button><button type="reset">Reset</button></div>
<output id="u15-cost-result" aria-live="polite"></output></form>
<details id="u15-charger-box"><summary>Which phones include a charger?</summary>
<p><strong>Charger included:</strong> Moto G45 5G, realme P1 5G, POCO M7 Pro 5G and POCO M7 5G, for the <a href="#compare-india-variants">exact listings above</a>. No extra charger cost unless you choose to buy another.</p>
<p><strong>Charger sold separately:</strong> <a href="https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f06-bahama-blue-64gb-sm-e066bzbdins/">Galaxy F06 5G</a> and <a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-black-128gb-sm-a066bzkgins/">Galaxy A06 5G</a>. If you already own a compatible USB-C PD/PPS charger, you don’t have to buy another. A retailer bundle may differ; check its box contents.</p>
<p><strong>Optional charger example:</strong> <a href="https://www.samsung.com/in/mobile-accessories/25w-power-adapter-black-ep-t2510nbngin/">Samsung 25 W USB-C adapter, no cable (EP-T2510NBNGIN)</a>. <a href="https://www.zepto.com/pn/samsung-original-25w-single-port-type-c-fast-charger-black-cable-not-included/pvid/fa163d39-5ab0-46c5-bdb0-77012b2d8850">₹1,199 listed by Zepto</a> on <time datetime="2026-12-11">11 Dec 2026</time>; PIN, stock and fees not verified. <a href="https://www.amazon.in/dp/B0D2R26HFV" rel="nofollow noopener">Check Amazon</a> or <a href="https://www.flipkart.com/search?q=EP-T2510NBNGIN" rel="nofollow noopener">search this model on Flipkart</a>. No price is added automatically. The calculator shortcut rounds this listed price to ₹1,200.</p>
<p class="muted">As an Amazon Associate I earn from qualifying purchases.</p>
</details>
<details><summary>Where do I find these amounts?</summary><ol>
<li><strong>Delivery:</strong> Enter your PIN on Amazon or Flipkart. Use the delivery and other fees shown in the order summary, not a fee for a different address.</li>
<li><strong>Charger and accessories:</strong> Check the exact phone’s box contents above. If you need something separately, use that accessory’s store price. If Amazon or Flipkart already included it in the final total, don’t add it again.</li>
<li><strong>Bank discount:</strong> Open the store’s offers and check your card type. Use only the instant discount reflected in the amount payable.</li>
<li><strong>Exchange:</strong> Select the store’s exchange option, if offered. The amount depends on your old phone’s model and condition. If bank and exchange offers don’t combine, use only what the order summary applies.</li>
</ol></details>
<noscript><p>Add the store’s final payable amount and any separate accessory order. If you only know the listing price, add fees and extras, then subtract only discounts applied by the store.</p></noscript>
<p class="muted">This calculator doesn’t retrieve your store fees or offers. It never asks for card details or your address.</p>
</section>"""
    return f"""<div id="u15-buyer-guide" class="cw-u15-buyer">
<p>Compare exact Indian variants, what comes in the box and what you may pay in total. Pick by screen, camera, battery or memory—not by the number of specifications listed. These four are the editorial comparison set for this guide.</p>{jump}
<section aria-labelledby="u15-needs"><h2 id="u15-needs">Our four editorial picks — which one suits you?</h2><div class="cw-u15-choices">{''.join(choices)}</div></section>
<section id="compare-india-variants" aria-labelledby="u15-compare-heading">
<h2 id="u15-compare-heading">Compare four exact India variants</h2>
<p>These phone-only prices exclude bank offers and exchange. All four exact variants were checked directly on Flipkart on 12 December 2026. These are dated listing prices, not live API quotes. No PIN checkout was completed. Check delivery and total before paying.</p>
<div class="cw-u15-table" role="region" aria-label="India phone comparison, scroll horizontally for all fields" tabindex="0">
<table><caption>All four support 5G. Storage shown is internal; RAM is physical.</caption><thead><tr>
<th scope="col">Exact phone and variant</th><th scope="col">Display and brightness</th><th scope="col">Chipset and cameras</th>
<th scope="col">Battery, charging and box</th><th scope="col">Software support and protection</th><th scope="col">Dated Flipkart listing</th>
</tr></thead><tbody>{''.join(table)}</tbody></table></div>
<details><summary>Trade-offs and sources for each model</summary><ul>{''.join(notes)}</ul></details>
</section>{calculator}
<section id="u15-buying-faqs"><h2>Before you buy: common questions</h2>
<details><summary>Which brightness number matters outdoors?</summary><p>Compare HBM (high brightness mode) with HBM only. A small-area peak can be much higher than the brightness across the whole screen. These are published specs, not sunlight tests.</p></details>
<details><summary>Does a 120 Hz phone run games at 120 FPS?</summary><p>No. Refresh rate is the screen’s limit, not measured game performance. FPS depends on the game version, the exact phone and its settings and temperature. There is no game-specific FPS claim in this shortlist.</p></details>
<details><summary>What do IP52, IP54 and IP64 mean here?</summary><p>IP52 indicates limited dust and dripping-water protection. IP54 and IP64 are splash ratings; IP64 also indicates a dust-tight enclosure. None of these ratings means the phone can be submerged. Follow the maker’s conditions.</p></details>
<details><summary>What should I check at checkout?</summary><p>Match RAM, storage, seller and warranty; enter your delivery PIN; confirm the listed box contents and whether the bank offer and exchange can be combined. Do not count a card discount you cannot use.</p></details>
</section></div>"""

"""Buyer-facing exact-variant decision panel for the existing India budget guide."""
from html import escape

# Price and listing dates are explicit; these are not checkout or bank-offer promises.
# The retailer URLs refer to the indicated India options, not generic store searches.
ROWS = (
    ("moto-g45-5g", "Moto G45 5G", "8 GB / 128 GB · Brilliant Green", 11999, "2026-12-11",
     "Listing showed delivery; PIN not set", "More physical RAM for less",
     "Snapdragon 6s Gen 3", "6.5-inch HD+ IPS LCD · 120 Hz", "Comparable HBM not stated",
     "5,000 mAh · up to 18 W", "20 W adapter and cable listed; case not confirmed",
     "50 MP main + 2 MP macro · 16 MP selfie", "1 Android upgrade + 3 years of security at launch", "IP52",
     "Consider it for 8 GB RAM and stereo speakers. The 120 Hz screen is still HD+, and this Motorola has a shorter published update commitment than many newer models.",
     "https://www.motorola.in/smartphones-moto-g-45-5g/p?skuId=536",
     "https://www.flipkart.com/motorola-g45-5g-brilliant-green-128-gb/p/itm4f3bbebe58a57"),
    ("realme-p1-5g", "realme P1 5G", "6 GB / 128 GB · Feather Blue", 13999, "2026-12-11",
     "Retailer showed a low-stock notice; PIN not set", "AMOLED without using the full budget",
     "Dimensity 7050", "6.67-inch FHD+ AMOLED · up to 120 Hz", "2,000 nits local peak (realme); HBM not stated",
     "5,000 mAh typical · 45 W", "45 W adapter, cable, case and screen film listed",
     "50 MP main + 2 MP monochrome · 16 MP selfie", "Android 14 at launch; remaining support not verified here", "IP54",
     "Consider it for sharper small text and the included 45 W charger. It lacks an ultrawide; confirm the remaining software support before buying older stock.",
     "https://www.realme.com/in/realme-p1-5g/specs",
     "https://www.flipkart.com/realme-p1-5g-feather-blue-128-gb/p/itmae4447062b5b5"),
    ("poco-m7-pro-5g", "POCO M7 Pro 5G", "6 GB / 128 GB · Lunar Dust", 14999, "2026-12-05",
     "Saved listing; current price and PIN stock not verified", "OIS main camera and an AMOLED screen",
     "Dimensity 7025-Ultra", "6.67-inch FHD+ AMOLED · up to 120 Hz", "1,200 nits HBM; 2,100 peak (POCO global spec)",
     "5,110 mAh · up to 45 W", "45 W adapter, cable and case listed",
     "50 MP main with OIS + 2 MP depth · 20 MP selfie", "2 Android upgrades + 4 years of security reported at launch", "IP64",
     "Consider it if OIS and an AMOLED screen matter more than keeping money aside. The ₹14,999 reference is only ₹1 below the ceiling, before delivery or accessories; recheck checkout first.",
     "https://www.mi.com/global/product/poco-m7-pro-5g/specs/",
     "https://www.flipkart.com/x/p/itm59a079d57519a"),
    ("poco-m7-5g", "POCO M7 5G", "6 GB / 128 GB · Satin Black", 12499, "2026-12-05",
     "Saved listing; current price and PIN stock not verified", "Large screen at a lower reference price",
     "Snapdragon 4 Gen 2", "6.88-inch HD+ LCD · up to 120 Hz", "Up to 600 nits listed; HBM not identified",
     "5,160 mAh · up to 18 W", "33 W adapter listed; phone still charges at up to 18 W",
     "50 MP main · 8 MP selfie", "2 Android upgrades + 4 years of security reported at launch", "IP52",
     "Consider it for a large display and 128 GB. Its HD+ panel is less sharp on paper than the two FHD+ choices, and the supplied adapter wattage is not the phone’s charging rate.",
     "https://www.youtube.com/watch?v=PeXbxexNcF8",
     "https://www.flipkart.com/poco-m7-5g-satin-black-128-gb/p/itm6bd5e3075275f"),
)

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
    options = ['<option value="">Enter a checkout price</option>']
    table = []
    choices, notes = [], []
    for i, (slug,name,variant,price,checked,status,need,chip,screen,bright,battery,box,camera,updates,ip,note,maker,store) in enumerate(ROWS):
        href=f"/phones/under-15000/{slug}/"
        options.append(f'<option value="{price}">{e(name)} · {e(variant)} · {fmt(price)} ({checked})</option>')
        if i < 3:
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
<p id="budget-cost-help">Enter the phone price before any discounts you plan to enter below. Only the phone price is required. Leave the other boxes blank if they don’t apply or the amount is already included.</p>
<form id="u15-cost-form" aria-describedby="budget-cost-help">
<label class="cw-u15-wide" for="u15-preset">Optional dated example <select id="u15-preset">{''.join(options)}</select></label>
<div class="cw-u15-cost-inputs">
<label for="u15-price"><span id="u15-price-label">Phone price (₹)</span><input id="u15-price" aria-labelledby="u15-price-label" aria-describedby="u15-price-help" type="number" min="1" max="1000000" step="0.01" inputmode="decimal" required><small id="u15-price-help">Amazon or Flipkart order summary, before discounts entered below.</small></label>
<label for="u15-adapter"><span id="u15-adapter-label">Charger or accessories (₹)</span><input id="u15-adapter" aria-labelledby="u15-adapter-label" aria-describedby="u15-adapter-help" type="number" min="0" max="1000000" step="0.01" inputmode="decimal"><small id="u15-adapter-help">Use the price of any compatible charger or accessory you still need.</small></label>
<label for="u15-fees"><span id="u15-fees-label">Delivery or other fees (₹)</span><input id="u15-fees" aria-labelledby="u15-fees-label" aria-describedby="u15-fees-help" type="number" min="0" max="1000000" step="0.01" inputmode="decimal"><small id="u15-fees-help">Enter your PIN and use the fees shown in the order summary.</small></label>
<label for="u15-bank"><span id="u15-bank-label">Instant bank discount (₹)</span><input id="u15-bank" aria-labelledby="u15-bank-label" aria-describedby="u15-bank-help" type="number" min="0" max="1000000" step="0.01" inputmode="decimal"><small id="u15-bank-help">Use only the discount applied after selecting your eligible card.</small></label>
<label for="u15-exchange"><span id="u15-exchange-label">Exchange credit (₹)</span><input id="u15-exchange" aria-labelledby="u15-exchange-label" aria-describedby="u15-exchange-help" type="number" min="0" max="1000000" step="0.01" inputmode="decimal"><small id="u15-exchange-help">Use only the exchange amount accepted for your old phone at checkout.</small></label>
</div>
<div class="cw-u15-form-actions"><button type="submit">Calculate total</button><button type="reset">Reset</button></div>
<output id="u15-cost-result" aria-live="polite"></output></form>
<noscript><p>Add the phone price, charger and delivery. Subtract only eligible instant discounts and exchange credit confirmed at checkout.</p></noscript>
<p class="muted">An estimate, not a deal or EMI quote. Check card eligibility, whether discounts stack, and any separate EMI fees at checkout. Check your phone maker’s compatible adapter if the box does not include one.</p>
</section>"""
    return f"""<div id="u15-buyer-guide" class="cw-u15-buyer">
<p>Compare exact Indian variants, what comes in the box and what you may pay in total. Pick by screen, camera or memory, not by the number of specifications listed.</p>{jump}
<section aria-labelledby="u15-needs"><h2 id="u15-needs">Which one suits you?</h2><div class="cw-u15-choices">{''.join(choices)}</div></section>
<section id="compare-india-variants" aria-labelledby="u15-compare-heading">
<h2 id="u15-compare-heading">Compare four exact India variants</h2>
<p>These phone-only prices exclude bank offers and exchange. 11 December figures were rechecked on the listing; 5 December figures are saved references. No PIN checkout was completed. Check delivery and total before paying.</p>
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

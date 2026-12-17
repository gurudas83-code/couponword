"""First regular-batch model prototype. Keep the existing route, anchors and store URLs."""
import re
from html.parser import HTMLParser
from html import escape
from pathlib import Path

OEM = "https://en-in.support.motorola.com/app/answers/detail/a_id/187379"
RETAIL = "https://www.flipkart.com/motorola-g45-5g-brilliant-green-128-gb/p/itm4f3bbebe58a57"
REALME = "https://www.realme.com/in/realme-p1-5g/specs"
G34 = "https://www.flipkart.com/motorola-g34-5g-charcoal-black-128-gb/p/itmcf3922f5c94b2"
LAUNCH = "https://bwi-api-react.businesswireindia.com/Uploads/news-multimedia/documents/8f34a50f-1154-439f-ad69-e73368e2e02a.pdf"
JIO = "https://www.jio.com/help/faq/mobile/jio-true-5g/about-5g/what-are-the-bands-on-which-jio-5g-is-available.html"
AIRTEL = "https://www.airtel.in/blog/prepaid/how-to-connect-airtel-5g-to-smartphones/"
CSS = '<link rel="stylesheet" href="/assets/cw-final-phone.css?v=1">'

def grab(pattern, s):
    m = re.search(pattern, s, re.S)
    if not m:
        raise ValueError(f"Moto G45 source markup changed: {pattern}")
    return m.group()

def section(markup, identifier):
    return grab(r'<section\b[^>]*\bid="' + re.escape(identifier) + r'"[^>]*>.*?</section>', markup)

def replace_once(markup, old, new):
    if markup.count(old) != 1:
        raise ValueError(f"Moto G45 source mismatch: {old[:100]}")
    return markup.replace(old, new, 1)

def sourced(label, url):
    return '<a href="' + escape(url, quote=True) + '">' + escape(label) + '</a>'

def highlights(facts):
    return '<dl class="cw-final-highlights">' + ''.join(f'<div><dt>{escape(a)}</dt><dd>{escape(b)}</dd></div>' for a,b in facts) + '</dl>'

def transform(markup):
    if 'cw-final-g45' in markup:
        raise ValueError("Attempt to apply the Moto G45 pilot twice")
    start = markup.index('<div class="audit-phone-name-row audit-phone-name-detail">')
    first = markup.index('<section id="india-price-availability">', start)
    original_hero = markup[start:first]
    title = grab(r'<h1\b[^>]*>.*?</h1>', original_hero)
    if original_hero.count('<img ') != 1 or '/assets/phone-illustrations/india-budget-audit-3d.webp' not in original_hero:
        raise ValueError("Never remove a genuine image")
    overview = f'''<section class="cw-final-overview cw-final-section cw-final-g45">{title}
<p class="cw-final-identity"><strong>India · 5G</strong> · {sourced("Brilliant Green 8 GB / 128 GB model codes PB3W0009IN / PB3W0002IN", RETAIL)}</p>
<p><strong>Verdict:</strong> Pick it for stereo speakers and a 3.5 mm jack, not for sharp small text or long software support.</p>
{highlights((("Display","6.5-inch HD+ LCD, up to 120 Hz"),("Battery","5,000 mAh"),("Cameras","50 MP main + 2 MP macro · 16 MP front"),("Processor","Snapdragon 6s Gen 3"),("Protection","IP52: dust and tilted drips, not rain")))}
<p>{sourced("Motorola India specs", OEM)} · {sourced("Camera and India box listing", RETAIL)}</p></section>'''
    old_buyer = section(markup,"buyer-verdict")
    buyer = '''<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="g45-choices cw-final-decisions"><article><h3>Buy it if</h3><ul>
<li id="standout"><strong>Useful for:</strong> You use a wired headset for calls and want stereo speakers when you unplug it to watch a video.</li>
<li>You switch apps often or need Smart Connect. Choose the 8 GB / 128 GB version; the 4 GB model is not the one Motorola lists for that feature.</li></ul></article>
<article><h3>Skip it if</h3><ul><li>You read small text for long stretches and would rather have a sharper Full HD+ display.</li>
<li>You plan to keep the phone for years and want a longer update commitment than Motorola announced at launch.</li></ul></article></div></section>'''
    prices = section(markup,"india-price-availability")
    revised_prices = replace_once(prices,'<td><a href="https://www.flipkart.com/motorola-g45-5g-viva-magenta-128-gb/p/itma7339032613f8">','<td><a class="compare-button" href="https://www.flipkart.com/motorola-g45-5g-viva-magenta-128-gb/p/itma7339032613f8">')
    revised_prices = replace_once(revised_prices,'<p id="buyer-variants">','<div class="cw-final-store-links"><a class="compare-button" href="https://www.amazon.in/s?k=Moto+G45+5G+128GB">Search Amazon for Moto G45 5G</a></div><p id="buyer-variants">')
    revised_prices = revised_prices.replace('Earlier Flipkart price ★','Earlier Flipkart store price ★').replace(' ₹9,999 was conditional.','')
    revised_prices = revised_prices.replace('Stock, delivery and the payable price were not verified at checkout.','Check the seller for delivery and the final total.')
    bank = section(markup,"bank-offers")
    revised_bank = bank.replace('No current instant bank discount or coupon is verified for this exact variant. Compare the final amount before applying optional exchange or card benefits.','Count a card or exchange discount only if it appears in your checkout total.')
    spec_first = markup.index('<section id="specs">')
    spec_end = markup.index('<section id="buyer-comparison">',spec_first)
    old_spec = markup[spec_first:spec_end]
    box = grab(r'<details id="box-and-protection">.*?</details>',old_spec)
    prepay = section(old_spec,'before-you-pay')
    prepay = prepay.replace('8/128 Brilliant Green (XT2363-8)','8 GB / 128 GB Brilliant Green (PB3W0009IN or PB3W0002IN on the checked listing)')
    faq = grab(r'<div id="buyer-faqs">.*?</div>',old_spec)
    faq = faq.replace('both variants have 128 GB of internal storage.</p>',f'both variants have 128 GB of internal storage. {sourced("Motorola India tray specifications", OEM)}</p>')
    faq = faq.replace('The adapter rating is not a charging-time test.',f'The phone takes up to 18 W, even with the supplied adapter. {sourced("Exact Flipkart box list", RETAIL)} · {sourced("Motorola India charging specifications", OEM)}.')
    faq = faq.replace('This does not establish the software installed on a unit you buy today.',f'Check the installed version before you order. {sourced("Motorola India launch note", LAUNCH + "#page=6")}.')
    faq = faq[:-6] + f'''<details><summary>Will its 5G bands work with Jio and Airtel?</summary><p>Motorola lists n78, which both operators list. Jio also lists n28, and Airtel lists n1, n3 and n8, all present in Motorola's table. Matching bands doesn't guarantee coverage at your address. {sourced("Motorola", OEM)} · {sourced("Jio", JIO)} · {sourced("Airtel", AIRTEL)}.</p></details></div>'''
    new_specs = old_spec.replace(box,'').replace(section(old_spec,'before-you-pay'),'').replace(grab(r'<div id="buyer-faqs">.*?</div>',old_spec),'')
    new_specs = new_specs.replace('Full India evidence and specifications','Full India specifications and sources').replace('Primary model/specification evidence','Motorola India model specifications')
    new_specs = new_specs.replace('<p>Manufacturer claims are not independent tests. Retailer observations and checkout prices are separate.</p>','')
    # The overview already carries a concise fact card; keep one source-linked
    # occurrence of the detailed facts and retain both incoming spec anchors.
    old_summary = grab(r'<table id="price-first-specs">.*?</table>', new_specs)
    new_specs = replace_once(new_specs, old_summary, '<div id="price-first-specs">')
    new_specs = replace_once(new_specs, '</p></details>', '</p></details></div>')
    tiles_start = new_specs.index('<div class="spec-tiles spec-tiles-balanced">')
    tiles_end = new_specs.index('<div class="spec-sheet">', tiles_start)
    new_specs = new_specs[:tiles_start] + new_specs[tiles_end:]
    comparison_old = section(markup,'buyer-comparison')
    comparison = f'''<section id="buyer-comparison"><h2>Compare two alternatives</h2><ul>
<li><a href="/phones/under-15000/moto-g34-5g/">Moto G34 5G</a>: A similar choice if you want stereo sound and are happy with HD+ resolution. Its Snapdragon 695 is a different chip; compare real performance if gaming matters. {sourced("Exact India Moto G34 listing", G34)}.</li>
<li><a href="/phones/under-15000/realme-p1-5g/#india-price-availability">realme P1 5G</a>: Consider its Full HD+ AMOLED screen for smaller text, or if you want faster wired charging. {sourced("realme India specifications", REALME)}.</li>
</ul><p><a href="#india-price-availability">Back to Moto G45 store links</a></p></section>'''
    practical = f'''<section class="cw-final-section" id="g45-ownership"><h2>In the box, updates and protection</h2>
{box}<p>Motorola announced one Android version upgrade and three years of security updates at launch, not from your purchase. {sourced("Motorola India launch note", LAUNCH)}.</p>
{prepay}{faq}</section>'''
    a = markup.index(prices)
    b = markup.index(comparison_old) + len(comparison_old)
    if not all(piece in markup[a:b] for piece in (bank,old_buyer,old_spec)):
        raise ValueError("Unexpected relative order")
    revised = markup[:start] + overview + buyer + revised_prices + revised_bank + new_specs + comparison + practical + markup[b:]
    revised = replace_once(revised,'<p class="muted">Illustration · not a photo of this model</p>','')
    return revised

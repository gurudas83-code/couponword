"""Phone final-ledger pilot: the existing India OPPO A6x 5G model route."""
import re

SPECS = "https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/"
OPPO = "https://www.oppo.com/in/smartphones/series-a/a6x-5g/"
JIO = "https://www.jio.com/help/faq/mobile/jio-true-5g/about-5g/what-are-the-bands-on-which-jio-5g-is-available.html"
AIRTEL = "https://www.airtel.in/blog/prepaid/how-to-connect-airtel-5g-to-smartphones/"

def _section(html, section_id):
    match = re.search(r'<section\b[^>]*\bid="' + re.escape(section_id) + r'"[^>]*>.*?</section>', html, re.S)
    if match is None:
        raise ValueError(f"OPPO A6x pilot expected section #{section_id}")
    return match.group()

def _part(html, pattern):
    match = re.search(pattern, html, re.S)
    if match is None:
        raise ValueError(f"OPPO A6x pilot baseline changed: {pattern}")
    return match.group()

def transform(html: str) -> str:
    if 'class="review-box cw-final-overview"' in html:
        return html
    prices = _section(html, "prices")
    bank = _section(html, "bank-offers")
    decisions = _section(html, "buyer-verdict")
    specs = _section(html, "specs")
    comparison = _section(html, "buyer-comparison")
    title = _part(prices, r'<h1\b[^>]*>.*?</h1>')
    rank = _part(prices, r'<p\b[^>]* id="india-sales-rank"[^>]*>.*?</p>')
    overview = f'''
<section class="review-box cw-final-overview" aria-labelledby="oppo-a6x-title">
{title}
<p class="cw-final-identity">India model <strong>CPH2823</strong> · <strong>5G</strong> · <a href="{SPECS}">OPPO India specifications</a></p>
<p><strong>Verdict:</strong> Pick it for a big battery and a charger and case in the box, not for sharp small text on the HD+ screen.</p>
<dl class="cw-final-highlights">
<div><dt>Display</dt><dd>6.75-inch HD+ LCD, up to 120 Hz</dd></div>
<div><dt>Battery</dt><dd>6,500 mAh typical</dd></div>
<div><dt>Camera</dt><dd>13 MP rear · 5 MP front</dd></div>
<div><dt>Processor</dt><dd>MediaTek Dimensity 6300</dd></div>
<div><dt>Protection</dt><dd><a href="{OPPO}">IP64 dust and splash resistance</a></dd></div>
</dl>
{rank}
</section>'''
    decisions_new = '''
<section class="review-box cw-final-section" id="buyer-verdict"><h2>Should you buy the OPPO A6x 5G?</h2>
<div class="review-grid cw-final-decisions">
<article><h3>Buy it if</h3><ul>
<li>You top up in short breaks: the A6x supports up to 45 W SUPERVOOC and OPPO lists a charger in the India box.</li>
<li>You want smoother video of children or pets and can pick the 6 GB / 128 GB version. Only that version records rear 1080p at 60 frames per second.</li>
</ul></article>
<article><h3>Skip it if</h3><ul>
<li>You read a lot of small text on your phone and would rather have a sharper Full HD+ screen.</li>
<li>You use your phone one-handed for long stretches and want something lighter. The A6x weighs about 212 g.</li>
</ul></article></div></section>'''
    # Preserve the exact seller/affiliate hrefs and the dated same-variant Amazon records.
    prices_new = prices.replace(title, "").replace(rank, "").replace(
        'aria-labelledby="oppo-a6x-title"', 'aria-labelledby="oppo-a6x-store-title"'
    ).replace('<h2>RAM, storage and store links</h2>', '<h2 id="oppo-a6x-store-title">India variants and store links</h2>'
    ).replace('class="a6x-store-list"', 'class="a6x-store-list cw-final-store-links"'
    ).replace('<p class="a6x-budget-note">', '<p class="a6x-budget-note cw-final-price-note">'
    ).replace('Recorded Amazon prices, not current checkout prices:', 'Dated Amazon store prices, not current checkout prices:'
    ).replace('<p>At 128 GB you can choose 4 GB or 6 GB of physical RAM; choose the 6 GB version if you need rear 1080p at 60 fps.</p>', ''
    ).replace('<p class="a6x-budget-note cw-final-price-note">', '''
<div class="cw-final-store-links"><a class="compare-button" href="https://www.flipkart.com/search?q=OPPO%20A6x%205G%20CPH2823">Search Flipkart for OPPO A6x 5G</a></div>
<p class="a6x-budget-note cw-final-price-note">''')
    # No store or exact configuration for the earlier market reference.
    # Leave its underlying saved record untouched; don't display it as a price.
    prices_new = re.sub(
        r'<details><summary>Earlier market reference</summary>.*?</details>',
        '', prices_new, count=1, flags=re.S,
    )
    details = _part(specs, r'<details id="source-linked-specs">.*?</details>')
    rows = dict(re.findall(r'<tr><th scope="row">(.*?)</th><td>(.*?)</td></tr>', details, re.S))
    if len(rows) != 22:
        raise ValueError("OPPO A6x pilot expected 22 baseline spec rows")
    for key, val in rows.items():
        rows[key] = val.replace('>Evidence</a>', '>Source</a>')
    rows["Display"] = rows["Display"].replace(
        "700 nits typical, not a stated HBM rating",
        "700 nits typical in normal mode; 1,125 nits typical in high brightness mode",
    )
    rows["Charging"] = rows["Charging"].replace(". Charger included ", " ")
    rows["Dimensions/weight"] = rows["Dimensions/weight"].replace("; weight listed separately", "")
    rows["RAM/storage"] = rows["RAM/storage"].replace(
        "4 GB / 64 GB, 4 GB / 128 GB or 6 GB / 128 GB; ", ""
    )
    rows["Security/connectivity"] = rows["Security/connectivity"].replace(
        "Side fingerprint reader", "Fingerprint reader"
    )
    rows["Touch sampling"] = f'Up to 240 Hz; 120 Hz by default <a href="{SPECS}">Source</a>'
    rows["Screen-to-body ratio"] = f'90.6% as listed by OPPO India <a href="{SPECS}">Source</a>'
    labels = {"Dimensions/weight": "Dimensions", "Security/connectivity": "Unlocking",
              "Connectivity/security": "Sensors and positioning", "RAM/storage": "Memory and storage"}
    ids = {"Display": ' id="oppo-a6x-screen"', "Dimensions/weight": ' id="oppo-a6x-body"'}
    groups = (
        ("Display and speed", ("Display", "Touch sampling", "Screen-to-body ratio", "Chipset", "GPU", "RAM/storage")),
        ("Cameras and power", ("Rear camera", "Front camera", "Battery", "Charging")),
        ("Connections and audio", ("Network", "Connectivity", "Audio", "Security/connectivity", "Connectivity/security")),
        ("Software and build", ("OS", "Weight", "Dimensions/weight", "Colours")),
    )
    grouped = []
    for heading, keys in groups:
        items = "".join(f'<div{ids.get(k, "")}><dt>{labels.get(k, k)}</dt><dd>{rows[k]}</dd></div>' for k in keys)
        grouped.append(f'<details><summary>{heading}</summary><dl class="cw-final-spec-list">{items}</dl></details>')
    compare_specs = _part(specs, r'<p><a href="/phones/under-15000/compare/#compare-oppo-a6x-5g">.*?</p>')
    specs_new = f'''
<section class="review-box cw-final-section" id="specs"><h2>OPPO A6x 5G key specifications</h2>
<div id="price-first-specs"><p><a href="{SPECS}">Read the specifications from OPPO India</a>.</p></div>
<div id="source-linked-specs">{''.join(grouped)}</div>
{compare_specs}</section>'''
    practical = f'''
<section class="review-box cw-final-section" id="box-and-protection">
<h2>In the box, updates and protection</h2>
<dl class="cw-final-spec-list">
<div><dt>Box contents</dt><dd>{rows['Box contents']}</dd></div>
<div><dt>Software updates</dt><dd>OPPO India does not state a minimum Android or security-update period on the model page. The 48-month fluency claim is a laboratory fluency test for versions with at least 128 GB, not an update promise. <a href="{OPPO}">OPPO India</a></dd></div>
<div><dt>Dust and water</dt><dd>IP64 keeps out dust and resists splashes in a lab test. Don't submerge the phone. <a href="{OPPO}">OPPO India</a></dd></div>
</dl></section>
<section class="review-box cw-final-section" id="buyer-faq"><h2>Buyer questions</h2>
<details><summary>Are the charger and case in the box?</summary><p>Yes, OPPO lists both for the India pack. Check the seller's box list if you're buying an open-box or refurbished phone. <a href="{SPECS}">OPPO India box list</a></p></details>
<details><summary>Do its 5G bands match Jio and Airtel?</summary><p>Yes, both list n78, which the phone supports. Airtel also lists n1, n3 and n8, all on OPPO's India band list. Matching bands doesn't guarantee service at your address. <a href="{SPECS}">OPPO India</a> · <a href="{JIO}">Jio bands</a> · <a href="{AIRTEL}">Airtel bands</a></p></details>
<details><summary>Does it have OIS, an ultrawide camera or 4K video?</summary><p>OPPO India doesn't list any of the three. The 6 GB version supports rear 1080p at up to 60 fps; the 4 GB versions top out at 30 fps at that resolution. <a href="{SPECS}">Camera and video specifications</a></p></details>
<details><summary>Can I use the phone underwater?</summary><p>No. IP64 is for splashes, not immersion. Take a waterproof pouch if you're going out on the water. <a href="{OPPO}">OPPO India IP64 notes</a></p></details>
</section>'''
    # Explain the choice without repeating the spec sheet or the rivals' saved prices.
    comparison_new = '''
<section class="review-box cw-final-section" id="buyer-comparison">
<h2>Compare two alternatives</h2>
<ul>
<li><a href="/phones/under-15000/realme-14x-5g/">realme 14x 5G</a>: At about 197 g, it's easier to hold one-handed. It also has a stronger lab-tested water-resistance rating. <a href="https://www.realme.com/in/realme-14x-5g/specs">realme India specifications</a> · <a href="https://www.realme.com/in/realme-14x-5g">realme India IP ratings</a></li>
<li><a href="/phones/under-15000/moto-g45-5g/">Moto G45 5G</a>: Its stereo speakers are the reason to compare it if you watch videos without headphones. <a href="https://www.motorola.in/smartphones-moto-g-45-5g/p?skuId=492">Motorola India</a></li>
</ul>
</section>'''
    start, stop = html.index(prices), html.index(comparison) + len(comparison)
    for section in (bank, decisions, specs):
        if section not in html[start:stop]:
            raise ValueError("OPPO A6x pilot encountered unexpected section order")
    return html[:start] + overview + decisions_new + prices_new + bank + specs_new + comparison_new + practical + html[stop:]

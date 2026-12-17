"""Apply buyer-first content to selected existing India budget model pages."""
import re

from python.phone_final_g45 import grab, highlights, replace_once, section, sourced

OEM = "https://aiplusstore.com/products/ai-nova-2-5g"
PACK = "https://www.flipkart.com/ai-nova-2-5g-blue-128-gb/p/itm149ae9e602599"


def faq(question, answer):
    return f"<details><summary>{question}</summary><p>{answer}</p></details>"


def group(title, rows, src=OEM):
    items = "".join(f"<div><dt>{k}</dt><dd>{v} {sourced('Source', src)}</dd></div>" for k, v in rows)
    return f'<details><summary>{title}</summary><dl class="cw-final-spec-list">{items}</dl></details>'


def nova2(markup):
    before = section(markup, "buyer-verdict")
    h = grab(r'<section class="review-box" aria-labelledby="nova2-title">.*?</section>', markup)
    if "<img " in h or "<figure" in h:
        raise ValueError("Do not replace an existing model image")
    h1 = grab(r'<h1\b[^>]*>.*?</h1>', h)
    hero = f'<section class="cw-final-section cw-final-overview">{h1}<p class="cw-final-identity"><strong>India · 5G · Blue 6 GB / 128 GB model AIN268BLU5</strong> · {sourced("India model listing", PACK)}</p><p><strong>Verdict:</strong> A practical choice if you use a work SIM, a personal SIM and a memory card, but check which charger ships with your variant.</p>' + highlights([
        ("Display", "6.745-inch HD+ LCD, 120 Hz"),
        ("Battery", "6,000 mAh"),
        ("Cameras", "50 MP main · 8 MP front"),
        ("Processor", "UNISOC T8200"),
        ("Protection", "IP64: dust and splashes, not immersion"),
    ]) + "</section>"
    verdict = '<section class="cw-final-section review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2><div class="cw-final-decisions"><article><h3>Buy it if</h3><ul><li><strong>Useful for:</strong> You want both SIMs active without giving up a card slot for offline videos or photos.</li><li>You want to keep using wired headphones without a USB-C adapter.</li></ul></article><article><h3>Skip it if</h3><ul><li>You want Full HD+ text sharpness for long reading sessions; this is an HD+ panel.</li><li>You depend on quick top-ups and the seller cannot confirm which adapter is in your selected pack.</li></ul></article></div></section>'
    s = replace_once(markup, h, hero + verdict)
    s = replace_once(s, before, "")
    p = section(s, "prices")
    newp = re.sub(r'<details class="nova2-history">.*?</details>|<p class="nova2-print-note">.*?</p>', "", p, flags=re.S)
    newp = re.sub(r'<p id="buyer-variants">.*?</p>', '<p id="buyer-variants">The 128 GB choices give you the same storage; 6 GB gives you more physical RAM. Dynamic RAM uses existing storage.</p>', newp, flags=re.S)
    newp = re.sub(r'<td>(<a [^>]*>[^<]*</a>)</td>', r'<td><div class="cw-final-store-links">\1</div></td>', newp).replace('class="u15-actions"', 'class="u15-actions cw-final-store-links"')
    s = replace_once(s, p, newp)
    oldspec = section(s, "specs")
    groups = [
        group("Performance and storage", [
            ("Processor", "UNISOC T8200, 6 nm, 2 × A76 up to 2.3 GHz and 6 × A55 up to 2.1 GHz."),
            ("Memory and storage", "4/64 GB, 4/128 GB or 6/128 GB; separate microSD slot, up to 1 TB.")]),
        group("Display and cameras", [
            ("Display", "6.745-inch LCD, 720 × 1600, 120 Hz and 600 nits in high-brightness mode."),
            ("Rear camera", "50 MP main with auxiliary sensor and LED flash, up to 4K at 30 fps."),
            ("Front camera", "8 MP, up to 1080p at 30 fps.")]),
        group("Battery and software", [
            ("Battery", "6,000 mAh Li-polymer; up to 18 W wired input."),
            ("Software at launch", "Android 16 with nxtQ v1.0.")]),
        group("Connections, sound and design", [
            ("5G", "n1, n3, n5, n8, n28, n40, n77, n78."),
            ("SIM", "Two nano-SIM slots plus a dedicated microSD slot."),
            ("Connections", "Wi-Fi 5 on 2.4 and 5 GHz, Bluetooth 5.0, USB-C 2.0 and USB OTG."),
            ("Audio", "Single speaker, 3.5 mm headphone jack and wired FM."),
            ("Sensors and navigation", "Side fingerprint reader, accelerometer, proximity and light sensors; GPS, A-GPS, Galileo, GLONASS and BeiDou."),
            ("Build", "205 g, 8.7 mm thick; IP64 under lab conditions."),
            ("Colours", "Pink, Green, Purple, Blue and Black."),
            ("Warranty", "One year for handset, six months for in-box accessories under Ai+ India terms.")]),
    ]
    specs = '<section class="cw-final-section review-box" id="specs"><h2>Full India specifications</h2><div id="price-first-specs"><span id="nova2-screen"></span><div id="source-linked-specs">' + "".join(groups) + '</div></div><p id="sources">' + sourced("Ai+ India specifications", OEM) + ' · <a href="/phones/under-15000/compare/#compare-ai-plus-nova-2-5g">Compare India specifications</a></p></section>'
    s = replace_once(s, oldspec, specs)
    rivals = '<section class="cw-final-section review-box" id="buyer-comparison"><h2>Compare two alternatives</h2><p>If you need 8 GB + 128 GB, look at both alternatives instead of counting the Nova’s dynamic RAM as physical memory.</p><ul><li><a href="/phones/under-15000/realme-14x-5g/">realme 14x 5G</a> if quicker wired charging matters more than a separate memory-card slot. ' + sourced("realme India", "https://www.realme.com/in/realme-14x-5g/specs") + '.</li><li><a href="/phones/under-15000/mivi-one-5g/">Mivi One 5G</a> if you value a stated Android upgrade policy and can use a shared SIM/card slot. ' + sourced("Mivi India", "https://www.mivi.in/mivi-one") + '.</li></ul></section>'
    ownership = '<section class="cw-final-section review-box"><h2>In the box, updates and protection</h2><p id="box-and-protection">Ai+ lists a cable, clear case, screen film and SIM tool along with the adapter. Adapter wattage can differ by pack. IP64 is tested protection from dust and splashes, not immersion. ' + sourced("Ai+ India box and protection details", OEM) + '.</p><div id="buyer-faq"><h3>Buyer FAQ</h3>'
    ownership += faq("Which charger comes with the phone?", f'Ai+ lists 10 W with 64 GB and 18 W with 128 GB. The {sourced("Blue 6/128 GB Flipkart listing", PACK)} says 10 W instead. Confirm that pack before ordering if faster top-ups matter.')
    ownership += faq("Can I use two SIMs and a microSD card together?", f'Yes. {sourced("Ai+ India", OEM)} lists three separate positions, so you don’t have to swap out the second SIM.')
    ownership += faq("Can both cameras record 4K video?", f'No. {sourced("Ai+ India", OEM)} lists rear recording up to 4K at 30 fps, but the front tops out at 1080p at 30 fps.')
    ownership += "</div></section>"
    return replace_once(s, section(s, "buyer-comparison"), rivals + ownership)


TRANSFORMS = {"ai-plus-nova-2-5g": nova2}

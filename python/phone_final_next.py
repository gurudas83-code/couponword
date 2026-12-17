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


def group_existing(sheet):
    full = grab(r'<details id="source-linked-specs">.*?</details>', sheet)
    table = grab(r'<table>.*?</table>', full)
    rows = dict(re.findall(r'<tr><th scope="row">([^<]+)</th><td>(.*?)</td></tr>', table, re.S))
    groups = (
        ("Performance and storage", ("Chipset", "GPU", "RAM/storage")),
        ("Display and cameras", ("Display", "Rear camera", "Front camera")),
        ("Battery and software", ("Battery", "Charging", "OS", "Support")),
        ("SIM, networks and audio", ("Network", "Connectivity", "Audio", "Security/connectivity", "Connectivity/security")),
        ("Build, box and warranty", ("Durability", "Dimensions/weight", "Weight", "Colours", "Box contents", "Warranty", "Availability")),
    )
    assert len(rows) == sum(map(lambda g:len(g[1]), groups))
    labels = {"Security/connectivity": "Unlocking and sensors", "Connectivity/security": "SIM and card support", "Availability": "Variant reference"}
    parts = []
    for title, keys in groups:
        entries = "".join(f'<div><dt>{labels.get(k,k)}</dt><dd>{rows[k]}</dd></div>' for k in keys)
        parts.append(f'<details><summary>{title}</summary><dl class="cw-final-spec-list">{entries}</dl></details>')
    tail = full[full.index('</table>')+8:].removeprefix("</div>").removesuffix("</details>")
    return replace_once(sheet, full, '<div id="source-linked-specs">'+"".join(parts)+tail+"</div>")


def redmi_a7(markup):
    oem = "https://www.mi.com/in/product/redmi-a7-pro-5g/specs/"
    exact = "https://www.flipkart.com/redmi-a7-pro-5g-sunset-orange-64-gb/p/itm2b8887bb48157"
    hero = grab(r'<section class="review-box" aria-labelledby="redmi-a7-title">.*?</section>', markup)
    if "<img " in hero or "<figure" in hero:
        raise ValueError("Do not replace an existing model image")
    h1 = grab(r'<h1\b[^>]*>.*?</h1>', hero)
    overview = f'<section class="cw-final-section cw-final-overview">{h1}<p class="cw-final-identity"><strong>India model 26020RN1AI · 5G</strong> · {sourced("Exact India listing", exact)}</p><p><strong>Verdict:</strong> Pick it for a large display and a published update policy if you can live with slower top-ups and HD+ text.</p>' + highlights([
        ("Display", "6.9-inch HD+, up to 120 Hz"),
        ("Battery", "6,300 mAh typical"),
        ("Cameras", "32 MP main · 8 MP front"),
        ("Processor", "UNISOC T8300"),
        ("Protection", "IP52: limited dust and drip protection"),
    ]) + "</section>"
    verdict = '<section class="cw-final-section review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2><div class="cw-final-decisions"><article><h3>Buy it if</h3><ul><li><strong>Useful for:</strong> You want to keep the phone for years and value Xiaomi’s published Android and security schedule.</li><li>You want to move from 64 GB to 128 GB without changing RAM, or pay for more physical RAM without changing storage.</li></ul></article><article><h3>Skip it if</h3><ul><li>You want a sharper screen for dense text on a large display; compare a Full HD+ phone.</li><li>You often charge in short breaks or watch videos without headphones and want stereo sound.</li></ul></article></div></section>'
    s = replace_once(markup, hero, overview + verdict)
    s = replace_once(s, section(markup, "buyer-verdict"), "")
    old_price = section(s, "prices")
    price = old_price.replace('<th scope="col">Amazon listing</th>', '').replace('<td>Not verified</td>', '')
    price = price.replace('Exact listing not verified here', 'Use the store search below')
    price = price.replace('class="price-first-ctas"', 'class="price-first-ctas cw-final-store-links"')
    price = price.replace('Choose a variant at Xiaomi India</a></p>', 'Choose a variant at Xiaomi India</a> <a href="https://www.amazon.in/s?k=Redmi+A7+Pro+5G+26020RN1AI">Search on Amazon</a> <a href="https://www.flipkart.com/search?q=Redmi+A7+Pro+5G+128GB">Search 128 GB on Flipkart</a></p>')
    price = price.replace('Earlier store and market records ★', 'Dated Xiaomi India store price')
    price = re.sub(r'<p>₹14,670 on .*?</p>', '', price, flags=re.S)
    s = replace_once(s, old_price, price)
    old_specs = section(s, "specs")
    compact = grab(r'<table id="price-first-specs">.*?</table>', old_specs)
    box_row = grab(r'<tr id="box-and-protection"[^>]*>.*?</tr>', compact)
    box = box_row.split("<td>", 1)[1].split("</td>", 1)[0]
    retained = "".join(f'<span id="{i}"></span>' for i in re.findall(r' id="([^"]+)"', compact) if i not in {"price-first-specs", "box-and-protection"})
    faq_html = grab(r'<div id="buyer-faq">.*?</div>', old_specs)
    spec = replace_once(old_specs, compact, '<div id="price-first-specs">' + retained + '</div>')
    spec = replace_once(spec, faq_html, '')
    spec = spec.replace("Source-linked India specifications (all 22 fields)", "Full India specifications and sources")
    spec = spec.replace(">Evidence</a>", ">Source</a>")
    spec = re.sub(r'Xiaomi India store, 12 Dec 2026: Black 4 GB / 64 GB listed at ₹15,999.*?Reviewed retailer model ID: 26020RN1AI\.', 'Check Xiaomi India for the selected memory and colour.', spec, flags=re.S)
    s = replace_once(s, old_specs, group_existing(spec))
    alternatives = '<section class="cw-final-section review-box" id="buyer-comparison"><h2>Compare two alternatives</h2><ul><li><a href="/phones/under-15000/oppo-a6x-5g/">OPPO A6x 5G</a> if you care more about shorter charging breaks. ' + sourced('OPPO India specifications', 'https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/') + '.</li><li><a href="/phones/under-15000/boltt-ace-5g/">Boltt ACE 5G</a> for another explicitly stated security update policy, if you are happy to carry more weight. ' + sourced('Boltt India specifications', 'https://boltt.com/products/ace-5g') + '.</li></ul></section>'
    ownership = '<section class="cw-final-section review-box"><h2>In the box, updates and protection</h2><p id="box-and-protection">' + box + f' {sourced("Xiaomi India box contents", oem)}.</p>' + faq_html + '</section>'
    return replace_once(s, section(s, "buyer-comparison"), alternatives + ownership)


TRANSFORMS["redmi-a7-pro-5g"] = redmi_a7


def structure(markup, *, identity, src, verdict, facts, buy, skip, specid, alternatives, heading, amazon, edit_price=lambda x: x, edit_spec=lambda x: x, edit_box=lambda x: x, edit_faq=lambda x: x):
    """Restructure named, existing editorial sections; preserved links checked by caller."""
    match = re.search(r'<h1\b[^>]*>.*?</h1>', markup, re.S)
    a = markup.rfind("<section", 0, match.start())
    b = markup.index("</section>", match.end()) + len("</section>")
    h = markup[a:b]
    if a < 0 or ('<img ' in h and (h.count('<img ') != 1 or '/assets/phone-illustrations/india-budget-audit-3d.webp' not in h)):
        raise ValueError("Unknown hero or genuine photo")
    hero = f'<section class="cw-final-section cw-final-overview">{match.group()}<p class="cw-final-identity"><strong>{identity}</strong> · {sourced("India source", src)}</p><p><strong>Verdict:</strong> {verdict}</p>' + highlights(facts) + '</section>'
    decision = f'<section class="cw-final-section review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2><div class="cw-final-decisions"><article><h3>Buy it if</h3><ul><li><strong>Useful for:</strong> {buy[0]}</li><li>{buy[1]}</li></ul></article><article><h3>Skip it if</h3><ul><li>{skip[0]}</li><li>{skip[1]}</li></ul></article></div></section>'
    old = section(markup, "buyer-verdict")
    s = replace_once(markup[:a]+hero+decision+markup[b:], old, "")
    if 'id="standout"' in markup and 'id="standout"' not in s:
        s = s.replace('class="cw-final-section cw-final-overview"', 'class="cw-final-section cw-final-overview" id="standout"', 1)
    if '<img ' in h:
        s = re.sub(r'<p\b[^>]*>[^<]*(?:not a photo of this model|NOT an actual model photo)[^<]*</p>', '', s, flags=re.I)
    price = section(s, "prices")
    newer = edit_price(price)
    if amazon:
        j = newer.index("</table>") + len("</table>")
        if newer[j:j+6] == "</div>":
            j += 6
        newer = newer[:j]+f'<div class="cw-final-store-links">{sourced("Search on Amazon", amazon)}</div>'+newer[j:]
    newer = re.sub(r'<td>(<a class="compare-button" [^>]*>[^<]*</a>)</td>', r'<td><div class="cw-final-store-links">\1</div></td>', newer)
    s = replace_once(s, price, newer)
    oldsp = section(s, specid)
    compact = grab(r'<table id="price-first-specs">.*?</table>', oldsp)
    row = grab(r'<tr id="box-and-protection">.*?</tr>', compact)
    box = edit_box(row.split("<td>",1)[1].split("</td>",1)[0])
    keep = "".join(f'<span id="{i}"></span>' for i in re.findall(r' id="([^"]+)"', compact) if i not in {"price-first-specs", "box-and-protection"})
    oldfaq = grab(r'<div id="buyer-faq">.*?</div>', oldsp)
    sp = replace_once(replace_once(oldsp, compact, '<div id="price-first-specs">'+keep+'</div>'), oldfaq, '')
    sp = sp.replace("Source-linked India specifications (all 22 fields)", "Full India specifications and sources").replace(">Evidence</a>", ">Source</a>")
    s = replace_once(s, oldsp, group_existing(edit_spec(sp)))
    rivals = '<section class="cw-final-section review-box" id="buyer-comparison"><h2>Compare two alternatives</h2><ul>'
    for path,label,why,link in alternatives:
        rivals += f'<li>{sourced(label,path)}: {why} {sourced("Specifications",link)}.</li>'
    rivals += '</ul></section>'
    ownership = f'<section class="cw-final-section review-box"><h2>{heading}</h2><p id="box-and-protection">{box}</p>{edit_faq(oldfaq)}</section>'
    return replace_once(s, section(s, "buyer-comparison"), rivals+ownership)


def virat_pro(s):
    exact = "https://www.flipkart.com/lava-virat-v1-pro-5g-sikkim-midnight-128-gb/p/itmbb34c4f1a7a89"
    spiti = "https://www.flipkart.com/lava-virat-v1-pro-5g-spiti-frost-128-gb/p/itmd2711f16b802e"
    def fix_faq(q):
        return re.sub(r'<details><summary>Does the Lava Virat V1 Pro 5G include a charger\?</summary>.*?</details>',
            faq("What comes with the charger?", f'Both checked packs include a charger, USB-C cable, case and SIM tool. Their listings do not state the adapter wattage. {sourced("Sikkim Midnight",exact)} · {sourced("Spiti Frost",spiti)}.'),q,flags=re.S)
    return structure(s,identity="India model LXX527 · 5G",src=exact,
        verdict="The Pro makes more sense than the standard Virat V1 if you want 6 GB physical RAM and a higher-resolution main camera without changing to a much larger phone.",
        facts=[("Display","6.75-inch HD+ LCD, up to 120 Hz"),("Battery","6,000 mAh"),("Cameras","50 MP main · 8 MP front"),("Processor","UNISOC T8200"),("Protection","IP64: dust and splashes, not immersion")],
        buy=("You want 6 GB physical RAM with 128 GB without counting virtual RAM.", "You use a wired headset and want a case supplied with the checked India packs."),
        skip=("You want a sharper Full HD+ display or faster charging than the Pro’s 18 W input.", "You rely on two SIMs and a card together; the maker lists a shared slot."),
        specid="specifications",alternatives=[("/phones/under-15000/lava-virat-v1-5g/","Lava Virat V1 5G","Consider it if you are fine with less physical RAM and do not need the Pro’s camera","https://www.lavamobiles.com/smartphones/virat-v1-5g"),("/phones/under-15000/ai-plus-nova-2-5g/","Ai+ Nova 2 5G","Choose it if a separate microSD slot matters more","https://aiplusstore.com/products/ai-nova-2-5g")],
        heading="Box contents, updates and protection",amazon="https://www.amazon.in/s?k=Lava+Virat+V1+Pro+5G+LXX527",
        edit_price=lambda p:p.replace("Earlier Flipkart listing:", "Dated Flipkart store price:").replace('Lava Mobiles advertised ₹13,999 at launch</a> with offer terms.', 'Lava Mobiles advertised ₹13,999 at launch</a> on 24 August 2026 for the 6 GB / 128 GB variant, subject to offer terms.'),
        edit_box=lambda _:f'{sourced("Exact Spiti Frost listing",spiti)} lists a charger, USB-C cable, case and SIM tool. The listing does not name the adapter wattage. IP64 describes dust and splash testing, not immersion.',
        edit_faq=fix_faq)


def smart20(s):
    oem="https://infinixmobiles.in/collections/smartphones/products/smart-20"
    return structure(s,identity="India model X6840 · 4G",src=oem,
        verdict="A slim 4G option if you want to use both SIMs and a memory card. Look elsewhere for 5G or faster charging.",
        facts=[("Display","6.78-inch HD+ IPS LCD, up to 120 Hz"),("Battery","5,200 mAh typical"),("Cameras","8 MP rear autofocus · 8 MP front"),("Processor","MediaTek Helio G81 Ultimate"),("Protection","IP64: dust and splashes, not immersion")],
        buy=("You want a large viewing area and a 7.7 mm body.", "You keep two numbers active and store photos or downloads on a separate memory card."),
        skip=("You want mobile 5G rather than just 5 GHz Wi-Fi.", "You often need quick charging breaks; the supplied adapter is below the phone’s charging limit."),
        specid="specs",alternatives=[("/phones/under-15000/karbonn-rebel-4g/","Karbonn Rebel 4G","Consider it for its larger listed battery if 4G is enough","https://karbonnr-bel.com/"),("/phones/under-15000/infinix-note-50x-5g/","Infinix Note 50X 5G","Compare if you want mobile 5G and a higher wired charging limit","https://infinixmobiles.in/pages/note-50x-5g-specs")],
        heading="Box contents, updates and protection",amazon="https://www.amazon.in/s?k=Infinix+Smart+20+4G+X6840",
        edit_price=lambda p:re.sub(r'<details class="smart20-launch">.*?</details>', '', p.replace('Infinix India records ·','Dated Infinix India store prices ·'),flags=re.S),
        edit_box=lambda _:f'{sourced("Infinix India",oem)} confirms an included 10 W charger. Match the exact pack for other accessories. IP64 is dust and splash resistance under lab tests, not permission to submerge it.')


TRANSFORMS.update({"lava-virat-v1-pro-5g":virat_pro,"infinix-smart-20-4g":smart20})


def bold_n2(s):
    launch = "https://expressnews.asia/2026/06/lava-launches-bold-n2-5g-at-inr-11999-on-amazon/"
    return structure(s,identity="India · 5G",src="https://www.youtube.com/watch?v=zXj4viEuvDU",
        verdict="A basic large-screen 5G phone if you want a choice of storage. The launch pack’s charger is slower than the phone’s input limit.",
        facts=[("Display","6.75-inch HD+, up to 120 Hz"),("Battery","6,000 mAh"),("Cameras","13 MP rear · 5 MP front"),("Processor","UNISOC T8200"),("Protection","IP64: dust and splashes, not immersion")],
        buy=("You want the 128 GB option for more downloads without changing from the model’s 4 GB physical RAM.", "You prefer a large display for scrolling and watching clips rather than a sharper screen for reading fine text."),
        skip=("You want quick top-ups with the supplied launch-pack adapter.", "You need the kind of model-specific Android upgrade commitment Lava does not state in the launch material."),
        specid="specs",alternatives=[("/phones/under-15000/lava-shark-2-5g/","Lava Shark 2 5G","Compare the exact 4/64 GB pack and included cover before buying","https://1.www.flipkart.com/lava-shark2-5g-sonar-gold-64-gb/p/itm79ae91cbd2170?ov_redirect=true"),("/phones/under-15000/lava-virat-v1-5g/","Lava Virat V1 5G","Compare the confirmed 4/128 GB listings if you need extra storage","https://www.lavamobiles.com/smartphones/virat-v1-5g")],
        heading="Box contents, updates and protection",amazon=None,
        edit_price=lambda p:re.sub(r'<p>₹13,999 appeared on trackers.*?</p>', '', p.replace('class="bold-n2-link"', 'class="compare-button"'), flags=re.S),
        edit_faq=lambda q:q.replace("Match the full “Bold N2 5G” name and storage at checkout.", "Match the full “Bold N2 5G” name and storage, not Bold N2 4G or Bold N2 Lite."),
        edit_box=lambda _:f'A 10 W wall adapter, USB-C cable and cover are listed for the 4/64 GB launch pack. Confirm the 128 GB package with the seller. IP64 covers dust and splashes under testing, not immersion. {sourced("Lava launch release (published copy)",launch)}.')


TRANSFORMS["lava-bold-n2-5g"] = bold_n2

"""Scoped EN/HI phone-page pilot for the Samsung Galaxy A06 5G."""
import re

SAMSUNG = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-black-128gb-sm-a066bzkgins/"
LAUNCH = "https://news.samsung.com/in/samsung-india-launches-galaxy-a06-5g-kaam-ka-5g-with-superfast-connectivity-powerful-performance-at-an-affordable-price"
JIO = "https://www.jio.com/help/faq/mobile/jio-true-5g/about-5g/what-are-the-bands-on-which-jio-5g-is-available.html"
AIRTEL = "https://www.airtel.in/blog/prepaid/how-to-connect-airtel-5g-to-smartphones/"
MOTO = "https://www.motorola.in/smartphones-moto-g-45-5g/p?skuId=450"
VARIANTS = (
    ("4 GB + 64 GB", "10,499", "https://www.flipkart.com/samsung-galaxy-a06-5g-black-64-gb/p/itmd3ff74e3e476c"),
    ("4 GB + 128 GB", "11,499", "https://www.flipkart.com/samsung-galaxy-a06-5g-black-128-gb/p/itm2bf1cd87d2bf7"),
    ("6 GB + 128 GB", "12,999", "https://www.flipkart.com/samsung-galaxy-a06-5g-black-128-gb/p/itm94e861540654d"),
)

def _faq(hi):
    bands = '<a href="' + JIO + '">Jio</a> / <a href="' + AIRTEL + '">Airtel</a>'
    pairs = ([
        ('क्या दो SIM के साथ मेमोरी कार्ड लगा सकते हैं?', 'नहीं। दूसरी जगह पर या तो nano-SIM लगेगी या microSD कार्ड। अगर दोनों SIM चलानी हैं, तो उसी स्टोरेज वाला वेरिएंट लें जिसमें आपके ऐप और फ़ोटो आ जाएँ।'),
        ('क्या Jio और Airtel के 5G बैंड मिलते हैं?', f'{bands} की लिस्ट से मिलाएँ तो Jio के n28 और n78, और Airtel के n1, n3, n8 और n78 मिलते हैं। फ़ोन में n258 नहीं है। बैंड मिलने का मतलब यह नहीं कि आपके इलाके में 5G ज़रूर मिलेगा।'),
        ('क्या कैमरे में OIS, अल्ट्रावाइड या 4K वीडियो है?', 'नहीं। दूसरा रियर कैमरा डेप्थ के लिए है, बड़े ग्रुप को फ्रेम में लेने वाला अल्ट्रावाइड नहीं। रियर वीडियो Full HD में 30 fps तक रिकॉर्ड होता है।'),
    ] if hi else [
        ('Can I use two SIMs and a memory card together?', 'No. The second slot takes either a nano-SIM or a microSD card. If you need both SIMs, choose enough built-in storage for your apps and photos.'),
        ('Does it match Jio and Airtel’s 5G bands?', f'It matches n28 and n78 on Jio’s list, and n1, n3, n8 and n78 on Airtel’s. The phone does not list n258. See {bands}; matching bands do not guarantee local coverage.'),
        ('Does the camera have OIS, an ultrawide lens or 4K video?', 'No. The second rear camera is for depth, not a wider group shot. Rear video recording tops out at Full HD at 30 fps.'),
    ])
    source = 'मूल स्रोत: Samsung India' if hi else 'Original source: Samsung India'
    return '<section class="cw-final-section"><h2>' + ('खरीदने से पहले आम सवाल' if hi else 'Frequently asked questions') + '</h2>' + ''.join(
        f'<details><summary>{q}</summary><p>{a} <a href="{SAMSUNG}">{source}</a>.</p></details>' for q, a in pairs) + '</section>'

def transform(html: str, hi: bool) -> str:
    start = html.index('<p class="lead">', html.index('<h1>Samsung Galaxy A06 5G'))
    end = html.index('<section id="specifications">', start)
    old = html[start:end]
    choice = lambda en, hindi: hindi if hi else en
    found = re.search(r'<figure>.*?</figure>', old, re.S)
    figure = found.group(0) if found else ''
    stamp = re.search(r'<p class="(?:mobile-fact-small|byline)">.*?</p>', old, re.S).group(0)
    original_links = re.findall(r'<p><a href="https://news.samsung.com/in/[^\n]+?</p>', old)[0]
    box_sources = re.search(r'<p class="cw-box-source">.*?</p>', old, re.S).group(0)
    store_pattern = r'<section><h2>' + choice('Check retailer listings', 'विक्रेता पर देखें') + r'</h2><p[^>]*>(.*?)</p></section>'
    store_match = re.search(store_pattern, html, re.S)
    searches = re.findall(r'<a [^>]+>[^<]+</a>', store_match.group(1))
    assert len(searches) == 3

    verdict = choice('A budget Samsung for buyers who value a clear update policy more than an AMOLED screen.',
                     'कम बजट में Samsung चाहिए और AMOLED से ज़्यादा अपडेट मायने रखते हैं, तो इसे देखें।')
    top = [
        (choice('Display', 'डिस्प्ले'), '6.7″ HD+ PLS LCD · 90 Hz'),
        (choice('Battery', 'बैटरी'), choice('5,000 mAh typical', '5,000 mAh (सामान्य क्षमता)')),
        (choice('Camera', 'कैमरा'), choice('50 MP main · 8 MP front', '50 MP मेन · 8 MP फ्रंट')),
        (choice('Processor', 'प्रोसेसर'), 'MediaTek Dimensity 6300'),
    ]
    if not figure:
        top.append((choice('Protection', 'बचाव'), choice('IP54 · dust and splashes', 'IP54 · धूल और छींटों से बचाव')))
    highlights = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in top)
    overview = f'<div class="cw-final-overview"><p><a href="{SAMSUNG}">SM-A066BZKGINS</a> · 5G · {choice("India 4 GB / 128 GB Black", "भारत · 4 GB / 128 GB · Black")}</p><p class="lead">{verdict}</p><dl class="cw-final-highlights">{highlights}</dl>{stamp}</div>{figure}'
    buy = choice(
        ('You want to keep this Galaxy for years and prefer a published security-update end date.',
         'You’re stepping up from 64 GB and want more room for apps and photos without paying for the higher-RAM A06.'),
        ('इस Galaxy को कई साल रखना है और जानना चाहते हैं कि सुरक्षा अपडेट कब तक मिलेंगे।',
         '64 GB भर जाता है और ऐप व फ़ोटो के लिए ज़्यादा जगह चाहिए, लेकिन 6 GB RAM वाले A06 पर अतिरिक्त खर्च नहीं करना।'))
    skip = choice(
        ('You use two SIMs and a microSD card together; the shared second slot cannot take both.',
         'You read a lot of small text on your phone. The A06’s HD+ screen is less sharp than the Galaxy A16 5G’s Full HD+ display.'),
        ('दो SIM और मेमोरी कार्ड साथ चलाने हैं; इस फ़ोन में दूसरी जगह दोनों के लिए साझा है।',
         'फ़ोन पर बारीक अक्षर खूब पढ़ते हैं। A06 की HD+ स्क्रीन, Galaxy A16 5G की Full HD+ स्क्रीन जितनी साफ़ नहीं है।'))
    decisions = ''.join(f'<article><h3>{label}</h3><ul>' + ''.join(f'<li>{x}</li>' for x in points) + '</ul></article>' for label, points in (
        (choice('Buy it if', 'खरीदें अगर'), buy), (choice('Skip it if', 'छोड़ें अगर'), skip)))
    buyer = f'<section class="cw-decision-lens" id="buyer-verdict"><h2>{choice("Who should buy the Galaxy A06 5G?", "Galaxy A06 5G किसके लिए है?")}</h2><div class="cw-final-decisions">{decisions}</div></section>'

    direct = ''.join(f'<a href="{u}" rel="nofollow sponsored noopener noreferrer">Flipkart · {v} · Black</a>' for v, _, u in VARIANTS)
    rows = ''.join(f'<li>{v} · ₹{p}</li>' for v, p, _ in VARIANTS)
    pick = choice(
        'Pick the 4 GB + 128 GB version for more room than 64 GB. The 6 GB version adds RAM, not storage. Check that the listing says Galaxy A06 5G: the A06 LTE is a different phone.',
        '4 GB + 128 GB में 64 GB से ज़्यादा जगह मिलती है। 6 GB वाले में RAM बढ़ती है, स्टोरेज नहीं। दुकान की लिस्टिंग में Galaxy A06 5G देखें: A06 LTE अलग फ़ोन है।')
    prices = choice('Samsung India launch prices, announced', 'Samsung India के लॉन्च दाम, घोषणा')
    date = choice('19 February 2025', '19 फ़रवरी 2025')
    variant = f'<section class="cw-final-section"><h2>{choice("India variants and store links", "भारत के वेरिएंट और दुकान के लिंक")}</h2><p>{pick}</p><div class="cw-final-store-links">{direct}{"".join(searches)}</div><div class="cw-final-price-note" id="india-launch-price"><p><a href="{LAUNCH}">{prices} <time datetime="2025-02-19">{date}</time></a>. {choice("These are not today’s checkout prices.", "ये आज के दाम नहीं हैं।")}</p><ul>{rows}</ul></div></section>'

    html = html[:start] + overview + buyer + variant + html[end:]
    html, n = re.subn(store_pattern, '', html, count=1, flags=re.S)
    assert n == 1
    html, n = re.subn(r'<div class="spec-tiles">.*?(?=<div class="spec-sheet">)', '', html, count=1, flags=re.S)
    assert n == 1
    html = re.sub(r'<section id="specifications"><h2>(.*?)</h2>(?:\s*<p>17 specs.*?</p>)?', r'<section id="specifications" class="cw-final-section"><h2>\1</h2>', html, count=1, flags=re.S)
    groups = {'performance', 'display', 'camera', 'battery', 'software', 'connectivity', 'build', 'other', 'sources'}
    html = re.sub(r'<section class="spec-group spec-group-([a-z]+)"><h3 class="spec-group-title">(.*?)</h3>(.*?)</section>',
        lambda m: f'<details class="spec-group spec-group-{m[1]}"><summary class="spec-group-title">{m[2]}</summary>{m[3]}</details>' if m[1] in groups else m[0], html, flags=re.S)
    def add_spec(group, label, value, source=SAMSUNG):
        nonlocal html
        boundary = re.search(fr'<details class="spec-group spec-group-{group}">.*?</ul>', html, re.S)
        pos = boundary.end() - len('</ul>')
        link = f'<a class="spec-source-mark" href="{source}" rel="noopener noreferrer" aria-label="{label}: Samsung India">↗</a>'
        html = html[:pos] + f'<li><span>{label}</span><strong>{value} {link}</strong></li>' + html[pos:]

    add_spec('connectivity', choice('India 5G bands', 'भारत के 5G बैंड'),
             'n1, n3, n5, n7, n8, n26, n28, n66, n40, n41, n77, n78')
    if hi:
        add_spec('software', 'Android अपग्रेड', 'लॉन्च के समय चार Android अपग्रेड की घोषणा', LAUNCH)
        # Localize values in the existing source-linked sheet, without touching the head.
        first = html.index('<div class="spec-sheet">')
        last = html.index('</section>', first)
        sheet = html[first:last]
        terms = {
            '4 GB physical on the Black SM-A066BZKGINS SKU.': 'Black SM-A066BZKGINS में 4 GB RAM',
            '128 GB on this Black SKU.': 'इस Black मॉडल में 128 GB',
            '6.7-inch HD+ PLS LCD display with up to 90 Hz refresh rate': '6.7 इंच HD+ PLS LCD, 90 Hz तक',
            '6.7 inch': '6.7 इंच',
            '50 MP and 2 MP rear cameras': '50 MP मेन और 2 MP डेप्थ कैमरा',
            'No dedicated rear ultrawide; 50 MP main and 2 MP depth camera in the India 5G model': 'अलग अल्ट्रावाइड लेंस नहीं है',
            'Android 15 with One UI 7': 'Android 15 के साथ One UI 7',
            'Samsung India lists 31 March 2030 for this SKU.': 'इस मॉडल के लिए 31 मार्च 2030 तक',
            'Nano-SIM plus hybrid SIM/microSD; supports up to 1.5 TB microSD': 'एक nano-SIM और दूसरी जगह nano-SIM या 1.5 TB तक का microSD',
            'Not supported': 'नहीं',
            'Dual-band Wi-Fi 5 and Wi-Fi Direct': 'डुअल-बैंड Wi-Fi 5 और Wi-Fi Direct',
            'Up to 1080p at 30 fps': '1080p में 30 fps तक',
            'Hybrid microSD support up to 1.5 TB.': 'साझा स्लॉट में 1.5 TB तक का microSD',
            'GPS, GLONASS, BeiDou, Galileo and QZSS on the reviewed India SKU SM-A066BZKGINS.': 'GPS, GLONASS, BeiDou, Galileo और QZSS',
            '3.5 mm headphone connector.': '3.5 mm हेडफ़ोन जैक',
            'Samsung lists no stereo speaker support.': 'Samsung की लिस्ट में स्टीरियो स्पीकर नहीं हैं',
            'Accelerometer, fingerprint, gyro, geomagnetic, light and proximity sensors.': 'एक्सेलेरोमीटर, फ़िंगरप्रिंट, जाइरो, कंपास, रोशनी और प्रॉक्सिमिटी सेंसर',
        }
        for before, after in terms.items():
            sheet = sheet.replace(before, after)
        html = html[:first] + sheet + html[last:]
    # Keep the glossary links functional as native anchors, without a transient notice.
    html = re.sub(r'<script>\(\(\)=>\{const group=document.getElementById\("cw-spec-guide"\);.*?</script>', '', html, count=1, flags=re.S)
    html = re.sub(r'<p class="cw-spec-guide-notice"[^>]*></p>', '', html, count=1)
    html, n = re.subn(r'<section><h2>' + choice('Unknowns', 'अपूर्ण जानकारी') + r'</h2>.*?</section>', '', html, count=1, flags=re.S)
    assert n == 1

    a16 = '/phones/under-15000/samsung-galaxy-a16-5g/'
    moto = '/phones/under-15000/moto-g45-5g/'
    rival1 = choice('Its Full HD+ Super AMOLED display is worth comparing if you read small text or watch video often.', 'छोटे अक्षर पढ़ते हैं या अक्सर वीडियो देखते हैं, तो इसकी Full HD+ Super AMOLED स्क्रीन से तुलना करें।')
    rival2 = choice('Consider it if smoother scrolling matters. Motorola lists up to 120 Hz, but the display is still HD+.', 'ज़्यादा स्मूद स्क्रॉलिंग चाहिए तो इसे देखें। Motorola 120 Hz तक बताता है, लेकिन स्क्रीन HD+ ही है।')
    rivals = f'<section class="cw-final-section" id="buyer-comparison"><h2>{choice("Compare two alternatives", "दो दूसरे फ़ोन से तुलना करें")}</h2><ul><li><a href="{a16}">Samsung Galaxy A16 5G{choice("", " (अंग्रेज़ी)")}</a>: {rival1}</li><li><a href="{moto}">Moto G45 5G{choice("", " (अंग्रेज़ी)")}</a>: {rival2} <a href="{MOTO}">Motorola India</a>.</li></ul>{original_links}</section>'
    box_copy = choice(
        'For the Black 4 GB / 128 GB pack, Flipkart lists the phone, a USB-C to USB-C cable, a SIM pin and a quick-start guide, not a case. Samsung sells the 25 W wall charger separately.',
        'Black 4 GB / 128 GB वाले पैक में Flipkart ने फ़ोन, USB-C से USB-C केबल, SIM पिन और छोटी गाइड लिखी है। केस लिस्ट में नहीं है। Samsung 25 W वाला चार्जर अलग बेचता है।')
    updates = choice(
        'Samsung announced four Android upgrades and four years of security updates at launch. It lists security updates through 31 March 2030 for this Black 4 GB / 128 GB model, not four years from your purchase.',
        'लॉन्च के वक्त Samsung ने चार Android अपग्रेड और चार साल के सुरक्षा अपडेट बताए थे। इस Black 4 GB / 128 GB मॉडल के लिए 31 मार्च 2030 तक की तारीख़ दी है। खरीद की तारीख़ से चार नए साल नहीं जुड़ते।')
    ip = choice('IP54 means dust and splash resistance under test conditions. Do not submerge the phone.', 'IP54 का मतलब है कि टेस्ट की शर्तों में धूल और छींटों से बचाव है। फ़ोन को पानी में न डुबोएँ।')
    box = f'<section id="box-and-protection" class="cw-final-section"><h2>{choice("In the box, updates and protection", "बॉक्स का सामान, अपडेट और बचाव")}</h2><p>{box_copy} <a href="{VARIANTS[1][2]}">Flipkart</a> · <a href="{SAMSUNG}">Samsung India</a></p><p>{updates} <a href="{SAMSUNG}">Samsung India</a></p><p>{ip}</p>{box_sources}</section>'
    after = html.index('<section><h2>' + choice('Compare this phone with others', 'इस मॉडल की तुलना करें') + '</h2>')
    html = html[:after] + rivals + box + _faq(hi) + html[after:]
    return html

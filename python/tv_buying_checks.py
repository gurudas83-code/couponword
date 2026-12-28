"""Room checks for the existing Indian TV pages. Static evidence stays readable without JS."""
from html import escape

# Keep the India SKU, the seller listing and the lab sample distinct.
TCL = "https://www.tcl.com/in/en/tvs/55c6k"
TCL_TEST = "https://www.techradar.com/televisions/tcl-c6k-review"
TCL_OWNER = "https://www.reddit.com/r/GadgetsIndia/comments/1odusms/"
TCL_VIDEO = "https://www.youtube.com/watch?v=5ksVR_ZHJM8"
UNIFORMITY = "https://www.rtings.com/tv/tests/picture-quality/gray-uniformity-dirty-screen-effect-dse"
SONY = "https://www.sony.co.in/electronics/support/televisions-projectors-oled-tvs-android-/k-55xr80m2-in/specifications"
LG42 = "https://www.lg.com/in/tv-soundbars/oled-evo/oled42c6pla/"
LG48 = "https://www.lg.com/in/tv-soundbars/oled-evo/oled48c6pla/"
LG75 = "https://www.lg.com/in/tv-soundbars/nanocell/75nu885bpla/"
LG_OLED = "https://www.lg.com/in/tvs/oled-tvs/oled-reliability/"
LG_SETUP = "https://www.lg.com/in/support/product-support/troubleshoot/help-library/cs-CT52006584-20154752579254/"
LG_TEST = "https://www.whathifi.com/tv-home-cinema/televisions/lg-c6-42-inch-oled42c6"
MI_S = "https://www.mi.com/in/product/xiaomi-tv-s-mini-led-series/specs/"
MI_X = "https://www.mi.com/in/product/xiaomi-x-pro-qled-tv/specs/"
MI_RETAIL = "https://www.reliancedigital.in/product/xiaomi-1905-cm-75-inch-ultra-hd4k-x-pro-series-qled-google-tv-l75mb-apin-msr65b-10409332"
TCL_RETAIL = "https://www.croma.com/tcl-v6b-190-cm-75-inch-4k-ultra-hd-led-smart-google-tv-with-dolby-audio-2024-model-/p/308010"
DIGIT = "https://www.digit.in/reviews/tvs/xiaomi-s-mini-led-75-2026-review-big-screen-cinematic-tv-under-rs-1-lakh-but-with-some-compromises.html/amp/"
GADGETS = "https://www.gadgets360.com/tv/reviews/xiaomi-tv-s-mini-led-75-2026-review-11387123"
REPORT = "https://www.newindianexpress.com/states/kerala/2024/Jun/25/toddler-meets-tragic-end-after-television-set-falls-on-him-in-keralas-muvattupuzha"
ANCHOR = "https://www.cpsc.gov/Newsroom/News-Releases/2026/CPSC-Urges-Fans-Anchor-TVs-and-Furniture-Before-Super-Bowl-LX"
DELIVERY = "https://stories.flipkart.com/open-box-delivery-flipkart-customer-trust"
BEE = "https://beeindia.gov.in/sites/default/files/UHD_TV_Schedule.pdf"
SAMSUNG = "https://www.samsung.com/in/tvs/tv-buying-guide/what-size-tv-should-i-get/"


def assets(markup, interactive=True):
    tags = '<link rel="stylesheet" href="/assets/tv-room.css?v=20261224">'
    if interactive:
        tags += '<script defer src="/assets/tv-room.js?v=20261224"></script>'
    return markup.replace("</head>", tags + "</head>", 1)


def source(url, label):
    return f'<a href="{escape(url)}" rel="noopener noreferrer">{escape(label)}</a>'


def heading(topic, title, hi=False):
    date = "24 दिसंबर 2026" if hi else "24 Dec 2026"
    return (f'<div class="tr-top"><span>{topic}</span><time datetime="2026-12-24">{date}</time></div>'
            f'<h2>{title}</h2>')


def number(name, label, value="", maximum=1000, minimum=0.1):
    return (f'<label>{escape(label)}<input type="number" name="{name}" min="{minimum}" max="{maximum}" '
            f'step="any" inputmode="decimal" value="{value}" required></label>')


def hub(hi):
    """Offer a decision before asking the reader to browse 64 individual cards."""
    def t(en, hindi):
        return hindi if hi else en

    home = "/hi/tvs/" if hi else "/tvs/"
    options = [
        (t("Cricket & DTH", "क्रिकेट और DTH"),
         t("Watch one full over before choosing.", "एक पूरा ओवर देखकर चुनें।"),
         t(f'On the same HD feed, follow the ball, then the grass as the camera pans. A patch that stays in one place on the screen can be a sign of uneven brightness. Try another channel before judging the screen. {source(UNIFORMITY, "RTINGS explains the test")}.',
           f'एक ही HD चैनल पर पहले गेंद देखें, फिर कैमरा घूमते समय घास। कोई धब्बा हर बार स्क्रीन पर एक ही जगह दिखे तो दूसरे चैनल पर भी देखें। वजह स्क्रीन की असमान रोशनी हो सकती है। {source(UNIFORMITY, "RTINGS की जाँच")}।'),
         t(f'A {source(TCL_OWNER, "cricket viewer in r/GadgetsIndia")} reported jerky ball movement on a C6K. One report is a reason to try your feed, not a failure rate.',
           f'{source(TCL_OWNER, "एक दर्शक ने r/GadgetsIndia पर")} C6K में गेंद रुक-रुक कर दिखने की बात कही। एक अनुभव से सभी सेटों का फ़ैसला नहीं होता। अपने चैनल पर मोशन सेटिंग बदलकर देखें।'),
         "tcl-55c6k/", t("TCL 55C6K details", "TCL 55C6K की जानकारी")),
        (t("Films at night", "रात में फ़िल्में"),
         t("Play a dark scene with subtitles.", "अँधेरे सीन में सबटाइटल चलाएँ।"),
         t("Watch the black bars when white words appear. Compare the glow around the letters from the centre and the side seat. If it draws your eye, try an OLED beside the Mini LED.",
           "सफ़ेद अक्षर आते ही उनके आसपास रोशनी फैलती है या नहीं, बीच और किनारे की सीट से देखें। अगर ध्यान बार-बार उस चमक पर जाए तो उसी सीन को OLED पर भी देखें।"),
         t(f'For a 75-inch example, {source(GADGETS, "Gadgets 360")} saw little distracting glow on the Xiaomi S. Check with your own subtitle size.',
           f'{source(GADGETS, "Gadgets 360")} को 75 इंच Xiaomi S पर अक्षरों के पास परेशान करने वाली चमक नहीं दिखी। अपने पसंदीदा फ़ॉन्ट साइज़ पर जाँचें।'),
         "75-inch/", t("Compare four 75-inch TVs", "75 इंच के चार TV मिलाएँ")),
        (t("Bright room", "दिन की रोशनी"),
         t("Take the corner seat too.", "सोफ़े के कोने से भी देखें।"),
         t(f'{source(TCL_TEST, "TechRadar")} measured the same overseas 55-inch C6K at <strong>705 nits in Filmmaker and 984 in Standard</strong> using a 10% white HDR window. These are small highlights on one sample, not full-screen brightness for India.',
           f'{source(TCL_TEST, "TechRadar")} ने विदेश में 55 इंच C6K की स्क्रीन के 10% हिस्से में सफ़ेद HDR पैच पर <strong>Filmmaker में 705 और Standard में 984 निट्स</strong> मापे। ये एक यूनिट के आँकड़े हैं। पूरे पर्दे की चमक अलग हो सकती है।'),
         t("Match picture modes first. From the side, check if a dark jacket turns grey or a window obscures faces.",
           "दोनों TV पर एक जैसा पिक्चर मोड लगवाएँ। किनारे से देखें कि काली जैकेट फीकी तो नहीं लगती या चेहरे पर खिड़की का अक्स तो नहीं पड़ता।"),
         "55-inch/", t("Compare 55-inch models", "55 इंच के मॉडल मिलाएँ")),
        (t("Console & PC", "कंसोल और PC"),
         t("Check the input with the soundbar connected.", "साउंडबार लगाकर गेम वाला पोर्ट जाँचें।"),
         t(f'{source(TCL, "TCL India")} lists 4K at 144 Hz on the 55C6K. {source(SONY, "Sony India")} lists 4K at 120 Hz on the K-55XR80M2. Both require a compatible source and game.',
           f'{source(TCL, "TCL India")} के अनुसार 55C6K में 4K पर 144 Hz और {source(SONY, "Sony India")} के अनुसार K-55XR80M2 में 4K पर 120 Hz का इनपुट मिलता है। डिवाइस और गेम में भी इसका सपोर्ट चाहिए।'),
         t("Leave eARC connected, run a supported game and read the actual resolution and refresh rate on the input screen. A motion label alone cannot confirm 4K120.",
           "eARC लगा रहने दें। सपोर्ट वाला गेम चलाकर इनपुट की जानकारी में रिज़ॉल्यूशन और Hz साथ देखें। सिर्फ़ मोशन लेबल से 4K120 तय नहीं होता।"),
         "?size=55&amp;compare=tcl-55c6k,sony-k-55xr80m2#tv-compare", t("Compare both gaming TVs", "दोनों गेमिंग TV मिलाएँ")),
    ]
    rows = "".join(f'<details name="tv-room-use"{" open" if i == 0 else ""}><summary>{label}</summary>'
                   f'<div class="tr-story"><h3>{lead}</h3><p>{test}</p><p>{review}</p>'
                   f'<a class="tr-link" href="{home}{route}">{link} →</a></div></details>'
                   for i, (label, lead, test, review, route, link) in enumerate(options))
    title = heading(t("In the showroom", "दुकान में जाँच"), t("What do you watch most?", "आप सबसे ज़्यादा क्या देखते हैं?"), hi)
    return f"""<section class="tv-room" id="tv-watch">{title}
<div class="tr-folds">{rows}</div>
<div class="tr-foot"><a href="{home}42-inch/">{t("42-inch desk fit", "42 इंच और मेज़ का नाप")}</a>
<a href="{home}75-inch/#tv-lift">{t("Will the carton fit the lift?", "डिब्बा लिफ़्ट में जाएगा?")}</a>
<a href="/tvs/how-to-choose/#tv-bill">{t("Compare installed costs", "कुल खर्च मिलाएँ (English)")}</a></div></section>"""


def desk():
    """Physical envelope and foot contact are separate questions."""
    return f"""<section id="tv-desk" class="tv-room">
{heading("42 vs 48 inches", "Which LG C6 fits your furniture?")}
<p>With a 100 cm opening, the 42 leaves <strong>6.8 cm total</strong> before ventilation. The 48 is <strong>7.1 cm too wide</strong>. On an open desk, the smaller TV actually has the wider base.</p>
<div class="tr-pair">
<div class="tr-set"><div class="tr-profile" aria-hidden="true" style="--body:87%;--base:77%"><b>42″</b></div>
<h3>{source(LG42, "LG OLED42C6PLA")}</h3><p>With stand <strong>93.2 × 57.7 × 17 cm</strong><br>Base <strong>71.8 × 17 cm</strong></p></div>
<div class="tr-set"><div class="tr-profile" aria-hidden="true" style="--body:100%;--base:44%"><b>48″</b></div>
<h3>{source(LG48, "LG OLED48C6PLA")}</h3><p>With stand <strong>107.1 × 67.5 × 23 cm</strong><br>Base <strong>47 × 23 cm</strong></p></div>
</div>
<p class="tr-small">LG India, width × height × depth. Mint lines show base span. The pictures compare proportions.</p>
<form data-room="desk" class="tr-tool">
<div class="tr-fields"><label>Furniture<select name="kind"><option value="cabinet">Cabinet opening</option><option value="desk">Open desk</option></select></label>
{number("width","Clear width (cm)",100)}{number("depth","Usable depth (cm)",40)}{number("height","Clear height (cm)",80)}</div>
<button type="submit" disabled>Check both sizes</button>
<output role="status" aria-live="polite">Enter the clear measurements in centimetres.</output></form>
<p class="tr-small">The cabinet check allows 10 cm on each side and above, following {source(LG_SETUP, "LG India’s general stand guidance")}. The desk check compares just the base. Check the exact manual, rear clearance, load limit and support for the whole set. Secure both the TV and furniture.</p>
<p id="c6-soundbar"><strong>Do you need a soundbar?</strong> Play the same quiet conversation on both TVs at your usual volume. If you can follow every word from your seat, try the TV on its own first. LG India lists {source(LG42, "20 W and 2.0 channels for the 42-inch C6")} and {source(LG48, "40 W and 2.2 channels for the 48-inch C6")}. Wattage alone cannot tell you how clear voices will sound.</p>
<details><summary>Monitor, films or gaming?</summary><div class="tr-story">
<p>{source(LG_TEST, "What Hi-Fi? tested a 42-inch C6 overseas")} and liked its contrast and detail but found the sound less convincing. If you add a soundbar, check that it clears the bottom of the picture. In daylight, check for window reflections from your seat.</p>
<p>For a full workday, open a spreadsheet at your normal scaling and read the far corners without leaning. Repeated static toolbars can leave a trace on OLED. Use screen sleep and keep the {source(LG_OLED, "LG OLED protection features")} enabled. For long, static work sessions, also compare a dedicated LCD monitor.</p>
<p>For a console, verify 4K120 on the port you plan to use. LG lists 120 Hz native and up to 165 Hz VRR for these C6 models. The higher figure needs a compatible source.</p></div></details>
<div class="tr-foot"><a href="/tvs/lg-oled42c6pla/">42-inch C6 details</a><a href="/tvs/43-inch/">43-inch alternatives</a><a href="/tvs/how-to-choose/#tv-demo">Picture checks</a></div>
</section>"""


TCL_LISTING = "https://www.flipkart.com/tcl-v6b-189-cm-75-inch-ultra-hd-4k-led-smart-google-tv-2024-24w-dolby-audio-metallic-bezel-less/p/itmb13105ebaeb5e"


def safety(hi):
    if hi:
        return f"""<details><summary>घर में छोटे बच्चे हों तो क्या बदलें?</summary><div class="tr-story">
<p>जून 2024 में केरल के मुवाट्टुपुझा में एक पुराना CRT टीवी और उसका स्टैंड एक बच्चे पर गिर गए। {source(REPORT, "द न्यू इंडियन एक्सप्रेस की रिपोर्ट")} पुराने सेट की थी। इसका यहाँ दिखाए गए मॉडलों से संबंध नहीं है।</p>
<p>इंस्टॉलर से TV और फ़र्नीचर दोनों को दीवार से सुरक्षित बँधवाएँ। दीवार और मॉडल के मुताबिक़ सही फ़िटिंग की जाँच कराएँ। तार बच्चों की पहुँच से दूर रखें और रिमोट या खिलौने ऐसी जगह रखें जहाँ उन्हें उठाने के लिए चढ़ना न पड़े। {source(ANCHOR, "CPSC की सलाह")}।</p></div></details>"""
    return f"""<details><summary>How can I reduce the risk of a TV tipping over?</summary><div class="tr-story">
<p>In June 2024, {source(REPORT, "The New Indian Express")} reported a fatal accident involving a child, an older CRT television and its stand in Muvattupuzha, Kerala. None of the models on this page was involved.</p>
<p>Ask a qualified installer to secure <strong>both the TV and its furniture</strong> to the wall using fittings suitable for the wall and model. Keep cords out of reach. Put remotes and toys where children can reach them without climbing. {source(ANCHOR, "US CPSC prevention guidance")}.</p></div></details>"""


def large_tv(hi):
    def t(en, hindi):
        return hindi if hi else en

    pre = "/hi" if hi else ""
    title = heading(t("India models", "भारत में बिकने वाले मॉडल"),
                    t("Four 75-inch TVs, four things to check", "75 इंच के चार TV में क्या फ़र्क़ है?"), hi)
    if hi:
        models = f"""
<div><h3><a href="/hi/tvs/xiaomi-l75mc-in/">Xiaomi S Mini LED · L75MC-IN</a></h3>
<p>रात में फ़िल्में देखते हैं तो सबटाइटल वाला सीन चलाएँ। {source(MI_S, "Xiaomi India")} के अनुसार इस साइज़ में 512 डिमिंग ज़ोन हैं। पैनल 60 Hz का है और DLG 120 Hz अलग मोड है।</p></div>
<div><h3><a href="/hi/tvs/xiaomi-l75mb-apin/">Xiaomi X Pro · L75MB-APIN</a></h3>
<p>{source(MI_RETAIL, "Reliance Digital")} पर इस कोड वाला QLED देखें। {source(MI_X, "Xiaomi India")} के अनुसार स्टैंड के साथ गहराई 39.1 सेमी है। S सीरीज़ के 512 ज़ोन इस पर लागू नहीं होते।</p></div>
<div><h3><a href="/hi/tvs/lg-75nu885/">LG NanoCell · 75NU885BPLA</a></h3>
<p>मेज़ छोटी है तो पहले पैर नापें। {source(LG75, "LG India")} के अनुसार स्टैंड 129.9 × 36.1 सेमी, पूरी चौड़ाई 166.9 सेमी और स्टैंड सहित वज़न 22.5 किलो है।</p></div>
<div><h3><a href="/hi/tvs/tcl-75v6b/">TCL · 75V6B</a></h3>
<p>{source(TCL_RETAIL, "Croma")} पर तीन HDMI और 60 Hz दिए हैं। आवाज़ के लिए Croma पर 30 W और {source(TCL_LISTING, "Flipkart")} पर 24 W लिखा है। बॉक्स का कोड मिलाएँ और बातचीत वाला सीन सुनकर तय करें।</p></div>"""
        test = f"""<strong>दो अलग कमियाँ कैसे पहचानें?</strong> Xiaomi S 75 पर {source(GADGETS, "Gadgets 360")} को सफ़ेद सबटाइटल के आसपास ख़ास चमक नहीं दिखी। {source(DIGIT, "Digit")} को रेगिस्तान के बदलते रंगों में पट्टियाँ दिखीं। दुकान में एक रात का सीन और एक साफ़ आसमान का सीन चलाएँ। फ़र्क़ दिखे तो दूसरी अच्छी क्वालिटी वाली क्लिप पर भी जाँचें।"""
    else:
        models = f"""
<div><h3><a href="/tvs/xiaomi-l75mc-in/">Xiaomi S Mini LED · L75MC-IN</a></h3>
<p>For films in the dark, try subtitles. {source(MI_S, "Xiaomi India")} lists 512 dimming zones on the 75. The panel runs at 60 Hz. DLG 120 Hz is a separate mode.</p></div>
<div><h3><a href="/tvs/xiaomi-l75mb-apin/">Xiaomi X Pro · L75MB-APIN</a></h3>
<p>{source(MI_RETAIL, "Reliance Digital")} identifies this as the X Pro QLED. {source(MI_X, "Xiaomi India")} lists a depth of 39.1 cm on its stand. The S series zone count does not apply.</p></div>
<div><h3><a href="/tvs/lg-75nu885/">LG NanoCell · 75NU885BPLA</a></h3>
<p>Narrow console? {source(LG75, "LG India")} lists a 129.9 × 36.1 cm stand, 166.9 cm body width and 22.5 kg with the stand. Check the whole top and load limit.</p></div>
<div><h3><a href="/tvs/tcl-75v6b/">TCL · 75V6B</a></h3>
<p>{source(TCL_RETAIL, "Croma")} lists three HDMI ports, 60 Hz and 30 W speakers. {source(TCL_LISTING, "Flipkart")} advertises 24 W. Check the exact box and listen to speech before adding a soundbar.</p></div>"""
        test = f"""<strong>Two different picture tests.</strong> On the Xiaomi S 75, {source(GADGETS, "Gadgets 360")} saw little glow around white subtitles. {source(DIGIT, "Digit")} noticed bands where desert colours should blend. Try a night scene for halos and a sky for stepped shades. Repeat on a second high-quality source before blaming the screen."""
    pack = t(f'On the {source(LG75, "LG 75NU885BPLA")}, the carton is <strong>182 × 108.5 × 16.2 cm</strong> and weighs 30.1 kg. The unpacked TV is 15.1 cm narrower. For the Xiaomi S, 166.7 cm is the TV width. Ask the seller for the sealed carton dimensions.',
             f'{source(LG75, "LG 75NU885BPLA")} का डिब्बा <strong>182 × 108.5 × 16.2 सेमी</strong> और पैक वज़न 30.1 किलो है। डिब्बा TV से 15.1 सेमी ज़्यादा चौड़ा है। Xiaomi S के 166.7 सेमी सिर्फ़ TV की चौड़ाई हैं। विक्रेता से बंद डिब्बे का नाप लें।')
    measure = t("Measure the narrowest clear opening and the inside of the lift. This checks one straight route with the carton upright and its narrow end entering first.",
                "रास्ते में सबसे छोटी खुली चौड़ाई और ऊँचाई नापें। फिर लिफ़्ट के अंदर का नाप लें। यहाँ डिब्बे को सीधा खड़ा रखकर उसके पतले सिरे को पहले ले जाने का हिसाब है।")
    fields = [("door", "Narrowest opening", "सबसे कम खुली चौड़ाई"), ("doorH", "Lowest opening", "सबसे कम खुली ऊँचाई"),
              ("cabin", "Lift width", "लिफ़्ट की चौड़ाई"), ("depth", "Lift depth", "लिफ़्ट की गहराई"), ("ceiling", "Lift height", "लिफ़्ट की ऊँचाई")]
    caution = t(f'{source(LG_SETUP,"LG India")} advises 5–10 cm of handling clearance. Have the crew check corners, stairs, the lift load and space for handlers. Never lift a large set alone or press on its screen.',
                f'{source(LG_SETUP,"LG India")} डिब्बे और रास्ते के बीच 5–10 सेमी खाली जगह की सलाह देता है। मोड़, सीढ़ी, लिफ़्ट की भार सीमा और कर्मचारियों की जगह टीम से जँचवाएँ। बड़े TV को अकेले न उठाएँ और स्क्रीन पर दबाव न डालें।')
    return f"""<section class="tv-room" id="tv-75-choices">{title}
<div class="tr-pair">{models}</div><p class="tr-note">{test}</p>
<h3 id="tv-lift">{t("Will the box go into your lift?", "क्या डिब्बा आपकी लिफ़्ट में जाएगा?")}</h3>
<p>{pack}</p>
<p>{measure}</p>
<form class="tr-tool" data-room="lift" data-carton="182,108.5,16.2">
<label>{t("Packed dimensions in cm", "बंद डिब्बे का नाप, सेमी में")}<select name="carton"><option value="lg">LG 75NU885BPLA</option><option value="other">{t("Other TV · enter seller’s carton size", "दूसरा TV · विक्रेता से मिला नाप डालें")}</option></select></label>
<div class="tr-fields" data-box hidden>{number("length",t("Box length","डिब्बे की लंबाई"))}{number("high",t("Box height","डिब्बे की ऊँचाई"))}{number("thick",t("Box thickness","डिब्बे की मोटाई"))}</div>
<fieldset><legend>{t("Clear space in centimetres","खाली जगह, सेमी में")}</legend>
<div class="tr-fields">{''.join(number(name, t(en, hindi), maximum=2000) for name, en, hindi in fields)}</div></fieldset>
<button type="submit" disabled>{t("Check this route","रास्ता जाँचें")}</button>
<output role="status" aria-live="polite">{t("A 175 cm deep lift is 7 cm short for this LG before handling clearance.", "175 सेमी गहरी लिफ़्ट में इस LG के लिए 7 सेमी कम पड़ेंगे। उठाने की जगह अलग चाहिए।")}</output></form>
<p class="tr-small">{caution}</p>
{safety(hi)}
<div class="tr-foot"><a href="{pre}/tvs/65-inch/">{t("Compare 65 inches","65 इंच भी देखें")}</a>
<a href="{pre}/tvs/xiaomi-l75mc-in/#tv-delivery-slot">{t("Plan a delivery slot","डिलीवरी की तैयारी")}</a>
<a href="/tvs/how-to-choose/#tv-bill">{t("Installation costs","इंस्टॉलेशन का खर्च (English)")}</a></div></section>"""


def demo():
    checks = (
        ("HD cricket", "Follow the ball through a pan. Then look at the grass. If a patch stays put on the screen, try a different feed."),
        ("Dark scene", "Turn on subtitles. Check for a glow around text, then look for detail in a black jacket."),
        ("Side seat", "Move to the angle of your widest seat. Check skin tones, contrast and window reflections."),
        ("Low volume", "Try a quiet conversation with the fan running. Compare the speech setting before budgeting for a soundbar."),
        ("Your devices", "Switch between your set-top box and usual app. Try a restart. If you game, check the input signal with eARC in use."),
    )
    rows = ''.join(f'<label><input type="checkbox"><span><b>{topic}</b> {step}</span></label>' for topic, step in checks)
    return f"""<section class="tv-room" id="tv-demo">
{heading("Showroom checklist", "Try the same five tests on both TVs")}
<p>Ask for home mode on both sets. Match the picture presets, the clip and your seating distance. Tick a test once you have compared it on both.</p>
<form class="tr-tool tr-check" data-room="demo">{rows}
<div class="tr-count"><progress value="0" max="5" aria-label="Tests completed"></progress><output aria-live="polite">0 of 5 checked</output><button type="reset">Start again</button></div></form>
<p class="tr-small">Each tick records one comparison. {source(UNIFORMITY, "RTINGS explains uneven screens")}. A {source(TCL_VIDEO, "one-year C6K owner video")} covers motion settings and start-up. One owner’s experience can suggest a test but cannot establish a failure rate.</p>
<details><summary>What should I check at delivery?</summary><div class="tr-story"><p>Check who is allowed to open the box before the visit. For an eligible {source(DELIVERY,"Flipkart Open Box Delivery")}, have the delivery agent open it in front of you. Match the complete model code, accessories and visible condition before accepting. Report a mismatch or damage to the agent immediately.</p>
<p>Keep the invoice and serial number. Get panel coverage, labour, any visit charge and the damage reporting window in writing. During installation, try your actual HDMI inputs and listen for audio dropouts.</p></div></details>
{safety(False)}
<div class="tr-foot"><a href="/tvs/42-inch/#tv-desk">Desk or cabinet</a><a href="/tvs/75-inch/#tv-lift">Lift and doorway</a><a href="#tv-bill">Calculate total cost</a></div></section>"""


def bill():
    def quote(key):
        return (f'<fieldset><legend>TV {key}</legend>'
                + number(key+"price", "Payable price (₹)", maximum=10000000, minimum=1)
                + number(key+"extra", "Delivery, mount & fitting (₹)", maximum=1000000, minimum=0)
                + number(key+"units", "Energy label (kWh/year)", maximum=10000)
                + "</fieldset>")

    return f"""<section id="tv-bill" class="tv-room">
{heading("Two written quotes", "Which TV costs less over five years?")}
<p>Use the same PIN code and warranty terms. Enter the price you would actually pay. Add only charges outside that price. Enter zero for included installation and delivery.</p>
<form data-room="bill" class="tr-tool">
<div class="tr-pair">{quote("A")}{quote("B")}</div>
{number("tariff", "Your electricity rate (₹ per kWh)", maximum=1000, minimum=0)}
<button type="submit" disabled>Compare five-year costs</button>
<output role="status" aria-live="polite">Use annual units from the energy label. The wattage on the back of the TV is a different measurement.</output></form>
<p class="tr-small">Installed price plus five times annual kWh × your rate. Based on {source(BEE, "BEE annual energy consumption")}. Usage and tariffs can change. Excludes repairs, financing, subscriptions and fixed electricity charges.</p></section>"""


def hindi_size():
    return f"""<section class="tv-room" id="tv-angle">
{heading("अपनी सीट से देखें", "55, 65 या 75 इंच में तस्वीर कितनी बड़ी दिखेगी?", True)}
<p>ऊपर बैठने की दूरी बदलें। हर कार्ड में आपके सामने स्क्रीन का क्षैतिज कोण और 16:9 स्क्रीन की चौड़ाई दिखेगी। बड़ा कोण यानी आपकी नज़र में तस्वीर ज़्यादा जगह घेरेगी।</p>
<div class="tr-angles">
{''.join(f'<div><a href="/hi/tvs/{size}-inch/">{size} इंच →</a><b data-angle="{size}">{angle}°</b><span>{width} सेमी चौड़ी</span><small></small></div>' for size, angle, width in [(55,28,122),(65,33,144),(75,38,166)])}
</div>
<p>8 फ़ुट पर 55 इंच से शुरुआत करें। फ़िल्मों में बड़ा पर्दा पसंद है तो उसी सीट से 65 और 75 इंच भी देखें। {source(SAMSUNG, "Samsung India")} सिनेमा जैसा अनुभव पाने के लिए करीब 40° बताता है। यह पसंद का सवाल है। DTH पर स्कोर और छोटे अक्षर भी पढ़कर देखें।</p>
<p class="tr-small">स्क्रीन की चौड़ाई और बैठने की दूरी से कोण निकाला है। TV की बॉडी, स्टैंड और पैकिंग का नाप अलग होगा। <a href="/hi/tvs/75-inch/#tv-lift">लिफ़्ट में डिब्बे की जगह जाँचें</a> या <a href="/hi/tvs/#tv-watch">क्रिकेट और फ़िल्म की जाँच देखें</a>।</p></section>"""

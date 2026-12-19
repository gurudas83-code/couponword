"""Visible buyer-first guidance for the Sony BRAVIA 3 II 55 India pilot."""

from html import escape

MODEL = "K-55XR35M2"
SPEC = "https://www.sony.co.in/bravia/products/bravia-3m2-xr35m2/spec"
MANUAL = "https://www.sony.com/electronics/support/res/manuals/5073/420908efb299fc9bf0de52e7b0e01693/50732071M.pdf"
STORE = "https://shop.vijaydigital.in/p/1134/sony-k-55xr35m2-55-inch-4k-uhd-smart-tv"

# Each alternative upgrades a named requirement; it is not a blanket ranking.
ALTERNATIVES = (
    ("55C6K", "Mini LED and a compatible 144 Hz PC",
     "TCL C6K 55 adds a QD Mini LED backlight and documented native 144 Hz. Confirm the input you will use.",
     "Mini LED और 144 Hz वाला PC",
     "TCL C6K 55 में QD Mini LED बैकलाइट और नेटिव 144 Hz है। अपना HDMI इनपुट मिलाएँ।",
     "https://www.tcl.com/in/en/tvs/55c6k"),
    ("K-55XR80M2", "Deeper blacks for dark-room films",
     "Sony BRAVIA 8 II 55 uses OLED instead of a Direct LED backlight. For gaming, Sony lists VRR on HDMI 3 and 4.",
     "कम रोशनी में फ़िल्मों के लिए गहरे काले रंग",
     "Sony BRAVIA 8 II 55 में Direct LED की जगह OLED है। गेमिंग के लिए Sony HDMI 3 और 4 पर VRR बताता है।",
     "https://www.sony.co.in/electronics/support/televisions-projectors-oled-tvs-android-/k-55xr80m2-in/specifications"),
    ("K-55S25M2", "DTH and streaming without 120 Hz",
     "Compare the Sony BRAVIA 2 II 55 if its delivered price is meaningfully lower. It accepts 4K up to 60 Hz, not 4K120.",
     "DTH और स्ट्रीमिंग, बिना 120 Hz की ज़रूरत",
     "अगर डिलीवरी सहित दाम काफ़ी कम हो तो Sony BRAVIA 2 II 55 देखें। इसका 4K इनपुट 60 Hz तक है, 4K120 नहीं।",
     "https://www.sony.co.in/electronics/support/televisions-projectors-lcd-tvs-android-/k-55s25m2/specifications"),
)
SECTIONS = (
    ("Console and PC gaming",
     "Native 120 Hz plus 4K120, VRR and ALLM on HDMI 1–4. The source and game must support that mode. Motionflow XR 480 is not a 480 Hz panel; this model is not a 4K144 choice.",
     "कंसोल और PC गेमिंग",
     "नेटिव 120 Hz है। HDMI 1–4 पर 4K120, VRR और ALLM हैं। गेम और डिवाइस को भी चुना हुआ मोड सपोर्ट करना होगा। Motionflow XR 480 का मतलब 480 Hz पैनल नहीं है। 4K144 के लिए दूसरा TV देखें।"),
    ("Cricket, daytime viewing and films",
     "This is a Direct LED LCD with frame dimming, not Mini LED or OLED. It supports Dolby Vision, HDR10 and HLG. Sony does not list a glare rating or peak brightness for this size; check reflections from your seat if the screen faces a window. A 120 Hz panel does not turn a lower-frame-rate broadcast into a 120 fps feed.",
     "क्रिकेट, दिन की रोशनी और फ़िल्में",
     "यह फ़्रेम डिमिंग वाला Direct LED LCD है, Mini LED या OLED नहीं। Dolby Vision, HDR10 और HLG हैं। Sony इस साइज़ की चमक या रिफ़्लेक्शन का माप नहीं देता। सामने खिड़की है तो अपनी सीट से स्क्रीन देखें। 120 Hz पैनल से प्रसारण 120 fps का नहीं हो जाता।"),
    ("DTH, OTT and casting",
     "Use HDMI for a DTH box. Sony lists no composite AV input, so confirm how an older red-white-yellow box would connect before buying. Google TV, Chromecast built-in, Apple AirPlay, Wi-Fi 6 and Ethernet are listed; check your specific app and subscription.",
     "DTH, OTT और फ़ोन से कास्टिंग",
     "DTH बॉक्स HDMI से लगाएँ। लाल-सफ़ेद-पीली केबल वाले पुराने बॉक्स के लिए पहले कनेक्शन पूछें; Sony कंपोज़िट AV इनपुट नहीं बताता। Google TV, बिल्ट-इन Chromecast, Apple AirPlay, Wi-Fi 6 और Ethernet हैं। अपना ऐप और सब्सक्रिप्शन अलग से जाँचें।"),
    ("Soundbar and built-in audio",
     "The two built-in speakers total 20 W. Use HDMI 3 for an eARC soundbar and another HDMI for the console or set-top box. Dolby Atmos support does not tell you how much bass or room-filling sound to expect.",
     "साउंडबार और TV की आवाज़",
     "दो बिल्ट-इन स्पीकर की कुल क्षमता 20 W है। eARC साउंडबार HDMI 3 पर लगाएँ और कंसोल या सेट-टॉप बॉक्स अलग HDMI पर। Dolby Atmos से बास या कमरे में आवाज़ कैसी लगेगी, यह तय नहीं होता।"),
    ("Room fit, stand and installation",
     "The TV is about 122.5 cm wide and 70 mm deep without a stand. VESA is 300 × 300 mm; the TV weighs 13.3 kg without the stand. Check the delivery path against the 134.6 × 84.7 × 16 cm carton. Sony's 55-inch box list does not name a table stand; the reference guide treats the wall bracket as optional. Confirm the exact bundle, fitting charge and warranty in writing.",
     "कमरे में जगह, स्टैंड और इंस्टॉलेशन",
     "बिना स्टैंड TV करीब 122.5 सेमी चौड़ा, 70 मिमी गहरा और 13.3 किलो है। VESA 300 × 300 मिमी है। दरवाज़ा और लिफ्ट 134.6 × 84.7 × 16 सेमी के बॉक्स से मिलाएँ। Sony की 55 इंच वाली सूची में टेबल स्टैंड नहीं लिखा और मैनुअल में वॉल ब्रैकेट अलग विकल्प है। दुकान से बॉक्स, फिटिंग का खर्च और वारंटी लिखित में लें।"),
)

def buyer_pilot(lang, routes):
    """Render model-specific buyer advice with validated local destinations."""
    def t(en, hi):
        return hi if lang == "hi" else en

    def tr(title, content):
        return f"<h3>{escape(title)}</h3><p>{escape(content)}</p>"

    sections = "".join(tr(t(en, hi), t(a, b)) for en, a, hi, b in SECTIONS)
    alternates = "".join(
        f'<li><strong>{escape(t(en, hi))}:</strong> {escape(t(a, b))} '
        f'<a href="{escape(routes[code])}">{escape(t("See model", "मॉडल देखें"))}: {escape(code)}</a> · '
        f'<a href="{escape(source)}">{t("Maker specs", "कंपनी की स्पेक्स")}</a></li>'
        for code, en, a, hi, b, source in ALTERNATIVES if code in routes
    )
    verdict = t(
        "Shortlist it for a 55-inch Google TV with native 120 Hz and multiple game inputs. Look elsewhere if you need 4K144, a Mini LED backlight, OLED blacks or a confirmed table stand in the box.",
        "55 इंच Google TV, नेटिव 120 Hz और कई गेमिंग HDMI चाहिए तो इसे देखें। 4K144, Mini LED, OLED या बॉक्स में पक्का टेबल स्टैंड चाहिए तो नीचे दिए विकल्प देखें।",
    )
    price = t(
        "Vijaydigital listed ₹73,899 for this exact model on 19 Dec 2026. This is a dated listing, not a checkout quote. Confirm delivery, bracket or stand, installation, and warranty before paying.",
        "Vijaydigital पर 19 दिसंबर 2026 को इसी मॉडल का दाम ₹73,899 दर्ज था। यह आज का पक्का चेकआउट दाम नहीं है। डिलीवरी, स्टैंड या ब्रैकेट, इंस्टॉलेशन और वारंटी पहले पूछें।",
    )
    return (
        f'<section class="panel" id="tv-buyer-answers" aria-labelledby="tv-buyer-fit-title">'
        f'<h2 id="tv-buyer-fit-title">{t("Where this TV fits", "यह TV किस काम के लिए ठीक है")}</h2><p>{escape(verdict)}</p>'
        f'<p><a href="#tv-feature-alternatives">{t("Jump to alternatives by feature", "फ़ीचर के हिसाब से दूसरे TV")}</a> · '
        f'<a href="#tv-buyer-cost">{t("Price and fitting", "कीमत और फिटिंग")}</a></p>'
        f'{sections}<h3 id="tv-buyer-cost">{t("Recorded price and total fit cost", "दर्ज कीमत और फिटिंग का कुल खर्च")}</h3>'
        f'<p>{escape(price)} <a href="{STORE}">{t("Open the exact store listing", "दुकान पर यही मॉडल देखें")}</a></p>'
        f'<h3 id="tv-feature-alternatives">{t("Choose a different TV for these needs", "इन ज़रूरतों के लिए दूसरे TV देखें")}</h3><ul>{alternates}</ul>'
        f'<p><a href="{SPEC}">{t("Sony India: exact 55-inch specification column", "Sony India: 55 इंच मॉडल की स्पेक्स")}</a> · '
        f'<a href="{MANUAL}">{t("Sony reference guide", "Sony मैनुअल")}</a></p></section>'
    )

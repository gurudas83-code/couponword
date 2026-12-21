"""Battery-first choices for the Hindi ₹20k buyer answer."""
from html import escape

REVIEWED = "2026-12-21"
META = ("₹20,000 से कम में बैटरी पहले, कैमरा भी ठीक: vivo T4x 5G, realme P3 5G और NARZO 100 Lite 5G की बैटरी, "
        "कैमरा, वज़न और तारीख़ वाले दाम।")
LEAD = ("बैटरी सबसे ज़रूरी है, पर फ़ोटो भी काम की आनी चाहिए? नीचे तीन फ़ोन हैं। "
        "हर एक में कुछ मिलता है और कुछ छोड़ना पड़ता है।")
DIRECT = ("पहले vivo T4x 5G देखें: 6,500 mAh बैटरी और 50 MP मुख्य कैमरा। "
          "सबसे बड़ी बैटरी चाहिए तो realme NARZO 100 Lite 5G (7,000 mAh) देखें, पर उसका मुख्य कैमरा 13 MP है। "
          "16 MP सेल्फ़ी कैमरा, कम वज़न या पीछे के कैमरे से 4K/30 fps वीडियो चाहिए तो realme P3 5G देखें। "
          "यह चुनाव कंपनी के स्पेक्स से है; हमने इन फ़ोन की बैटरी या कैमरा खुद टेस्ट नहीं किया।")

NARZO_SOURCE = "https://www.realme.com/in/realme-narzo-100-lite-5g/specs"
T4X_SOURCE = "https://www.vivo.com/in/products/param/t4x-5g"
P3_SOURCE = "https://www.realme.com/in/realme-p3-5g/specs"
SOURCES = (
    ("vivo India: T4x 5G के स्पेक्स", T4X_SOURCE),
    ("realme India: NARZO 100 Lite 5G के स्पेक्स", NARZO_SOURCE),
    ("realme India: P3 5G के स्पेक्स", P3_SOURCE),
)
PICKS = (
    ("vivo T4x 5G", T4X_SOURCE, "6,500 mAh · 44 W · 204–208 g",
     "मुख्य 50 MP (ऑटोफ़ोकस), फ्रंट 8 MP। बैटरी और कैमरे के बीच का रास्ता।"),
    ("realme NARZO 100 Lite 5G", NARZO_SOURCE, "7,000 mAh · 15 W · करीब 212 g",
     "मुख्य 13 MP (ऑटोफ़ोकस), फ्रंट 5 MP। वीडियो 1080p तक। चार्जिंग सबसे कम वॉट की है।"),
    ("realme P3 5G", P3_SOURCE, "6,000 mAh · 45 W · करीब 194 g",
     "मुख्य 50 MP, फ्रंट 16 MP। पीछे के कैमरे से 4K/30 fps वीडियो। तीनों में बैटरी सबसे छोटी है।"),
)

# Maker values that the older budget records did not carry as a main-camera field.
MAIN_CAMERA = {
    "realme|p3": (50, P3_SOURCE),
    "lava|virat v1 5g": (13, "https://www.lavamobiles.com/smartphones/virat-v1-5g"),
    "lava|virat v1": (13, "https://www.lavamobiles.com/smartphones/virat-v1"),
    "lava|bold n2": (13, "https://www.lavamobiles.com/smartphones/bold-n2"),
    "samsung|galaxy f16 5g": (50, "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f16-5g-blue-128gb-sm-e166pzbgins/"),
}
NO_OIS = {"samsung|galaxy f16 5g": MAIN_CAMERA["samsung|galaxy f16 5g"][1]}

# These makers do not list OIS. "No" comes from the named spec sheet or review,
# so it is shown only in this table, never as a manufacturer-sourced value.
OIS_CHECKED = (
    (("oneplus|n6 lite",), "OnePlus N6 Lite", "Techorz", "https://techorz.in/mobile-phone/oneplus-n6-lite/"),
    (("realme|narzo 100 lite 5g frost", "realme|narzo 100 lite 5g thunder"), "realme NARZO 100 Lite 5G", "Beebom",
     "https://gadgets.beebom.com/mobile/realme-narzo-100-lite-4gb-128gb"),
    (("iqoo|z11 lite 5g",), "iQOO Z11 Lite 5G", "91mobiles", "https://www.91mobiles.com/iqoo-z11-lite-price-in-india"),
    (("oppo|k14x 5g",), "OPPO K14x 5G", "Beebom", "https://gadgets.beebom.com/mobile/oppo-k14x-5g-6gb-128gb"),
    (("vivo|t4x", "vivo|t4x 5g"), "vivo T4x 5G", "91mobiles", "https://www.91mobiles.com/vivo-t4x-8gb-ram-price-in-india"),
    (("lava|virat v1 5g",), "Lava Virat V1 5G", "Beebom रिव्यू", "https://gadgets.beebom.com/reviews/lava-virat-v1-5g-review"),
    (("oppo|a5 5g",), "OPPO A5 5G", "Beebom", "https://gadgets.beebom.com/mobile/oppo-a5-5g-8gb-128gb"),
    (("realme|p3",), "realme P3 5G", "91mobiles रिव्यू", "https://www.91mobiles.com/hub/realme-p3-review/"),
    (("cmf|phone 1",), "CMF Phone 1", "GSMArena रिव्यू", "https://m.gsmarena.com/nothing_cmf_phone_1-review-2719p6.php"),
    (("lava|bold n2",), "Lava Bold N2", "Beebom", "https://gadgets.beebom.com/mobile/lava-bold-n2"),
    (("lava|virat v1",), "Lava Virat V1", "Beebom, सिर्फ़ EIS", "https://gadgets.beebom.com/mobile/lava-virat-v1"),
)


def _field(value, label, source, unit=""):
    return {"value": value, "label": label, "unit": unit, "source_url": source,
            "checked_at": REVIEWED, "applicability": "MODEL_SHARED",
            "evidence_status": "WORKBOOK_MANUFACTURER_REVIEW"}


def with_verified_camera(card):
    key, specs = card.get("model_key"), dict(card.get("specifications") or {})
    if key in MAIN_CAMERA and not specs.get("rear_main_mp"):
        value, source = MAIN_CAMERA[key]
        specs["rear_main_mp"] = _field(value, "Main camera", source, "MP")
    if key in NO_OIS and not specs.get("ois"):
        specs["ois"] = _field("NO", "OIS", NO_OIS[key])
    return dict(card, specifications=specs)


def table_spec(spec):
    """Maker value first; the separately sourced OIS answer only in this table."""
    checked = {key for keys, *_ in OIS_CHECKED for key in keys}

    def read(card, *keys):
        value = spec(card, *keys)
        return "NO" if value is None and "ois" in keys and card.get("model_key") in checked else value
    return read


def cell(metric, value, hi=True):
    if metric == "ois":
        return {"YES": "हाँ", "NO": "नहीं"}.get(str(value).strip().upper(), "जानकारी नहीं मिली")
    from python.answer_editorial import fmt
    return fmt(metric, value, hi) if value is not None else "जानकारी नहीं मिली"


# Keep the camera column on screen on phones instead of behind a sideways scroll.
MOBILE_STYLE = """<style>
@media(max-width:700px){
#answer-compare .answer-glance{table-layout:fixed;width:100%;min-width:0}
#answer-compare .answer-glance :is(th,td){padding:.55rem .3rem;min-width:0;white-space:normal;overflow-wrap:break-word}
#answer-compare .answer-glance th:first-child{width:30%}
}
</style>"""


def compare(section_id, history):
    rows = "".join(
        f'<tr><th scope="row"><a href="{escape(url, quote=True)}">{escape(name)}</a></th>'
        f'<td>{escape(battery)}</td><td>{escape(camera)}</td></tr>'
        for name, url, battery, camera in PICKS
    )
    checked = "".join(f'<li><a href="{escape(url, quote=True)}">{escape(name)}</a> ({escape(site)})</li>'
                      for _, name, site, url in OIS_CHECKED)
    return (
        MOBILE_STYLE +
        f'<section class="answer-numbers" id="{escape(section_id, quote=True)}">'
        '<h2>तीन फ़ोन: बैटरी और कैमरे में क्या मिलेगा</h2>'
        '<p>mAh से बैटरी का साइज़ पता चलता है, चलने के घंटे नहीं। इसी तरह ज़्यादा MP से फ़ोटो अपने आप अच्छी नहीं आती। '
        'दाम मिलाते समय ध्यान रखें: ऊपर NARZO का दाम 4/64 GB का है, बाकी दोनों का 8/128 GB का।</p>'
        '<div class="table-wrap" role="region" tabindex="0" aria-label="बैटरी और कैमरे की तुलना">'
        '<table class="answer-glance" data-battery-camera-picks>'
        '<caption>कंपनी की भारत वाली वेबसाइट से लिए स्पेक्स</caption>'
        '<thead><tr><th scope="col">फ़ोन</th><th scope="col">बैटरी, चार्जिंग, वज़न</th>'
        f'<th scope="col">कैमरा</th></tr></thead><tbody>{rows}</tbody></table></div>'
        '<details class="answer-price-archive" id="battery-camera-more"><summary>इस बजट के सभी फ़ोन देखें</summary>'
        '<p>इस सूची के किसी फ़ोन के मुख्य कैमरे में OIS नहीं मिला।</p>'
        f'{history}<h3>OIS कहाँ से जाँचा</h3>'
        '<p>Samsung के फ़ोन में “नहीं” Samsung India के स्पेक्स से है। बाकी कंपनियाँ OIS के बारे में कुछ नहीं लिखतीं, '
        'इसलिए उनके लिए इन स्पेक और रिव्यू पेज से जाँचा (21 दिसंबर 2026):</p>'
        f'<ul>{checked}</ul></details></section>'
    )


BUDGET = (
    '<section class="answer-step"><h2>₹20,000 से ऊपर कब जाएँ?</h2>'
    '<p>तब, जब OIS वाला मुख्य कैमरा ज़रूरी हो, क्योंकि ऊपर के किसी फ़ोन में OIS नहीं है। पहले '
    '<a href="/hi/answers/ois-camera-phone-under-25000/">₹25,000 तक OIS वाले फ़ोन</a> देख लें। '
    'OIS हाथ हिलने का असर कम करता है, दौड़ते बच्चे की फ़ोटो साफ़ आने की गारंटी नहीं देता। '
    'सिर्फ़ ज़्यादा MP के लिए बजट न बढ़ाएँ।</p></section>'
)

METHOD = (
    '<section id="answer-method"><h2>दुकान पर दो मिनट की जाँच</h2><ol>'
    '<li><strong>एक ज़रूरी फ़ोटो लें।</strong> रसीद, क्लास के नोट्स या घर के लोग: जो सबसे ज़्यादा खींचते हैं, '
    'वही चीज़ दोनों फ़ोन के सामान्य 1× कैमरे से खींचें। दूरी और रोशनी एक जैसी रखें, फिर ज़ूम करके लिखावट या चेहरा देखें।</li>'
    '<li><strong>फ़ोन हाथ और जेब में रखकर देखें।</strong> NARZO 100 Lite, P3 से करीब 18 ग्राम भारी है।</li>'
    '<li><strong>बैटरी का सही टेस्ट ढूँढें।</strong> बाहर मोबाइल डेटा और Maps चलाते हैं, तो वैसा ही टेस्ट देखें। '
    'घर के Wi-Fi पर चले वीडियो टेस्ट से इसका जवाब नहीं मिलता।</li>'
    '</ol><p>दोनों की फ़ोटो आपके काम की है, तो ज़्यादा चलने वाला फ़ोन लें। '
    'एक की फ़ोटो ठीक नहीं लगी, तो सिर्फ़ बड़े mAh के लिए उसे न लें।</p></section>'
)

FAQ = (
    '<section class="answer-faq"><h2>लोग ये भी पूछते हैं</h2>'
    '<details><summary>क्या 7,000 mAh वाला फ़ोन 6,500 mAh वाले से ज़्यादा चलेगा?</summary>'
    '<p>ज़रूरी नहीं। स्क्रीन, नेटवर्क और ऐप भी बैटरी खाते हैं। एक जैसे इस्तेमाल वाला टेस्ट देखकर ही मिलाएँ।</p></details>'
    '<details><summary>क्या 13 MP कैमरा ख़राब होता है?</summary>'
    '<p>सिर्फ़ MP से नहीं कह सकते। दिन की फ़ोटो या WhatsApp के लिए वह काफ़ी हो सकता है। '
    'अपनी रोज़ वाली फ़ोटो खींचकर तय करें।</p></details>'
    '<details><summary>क्या realme P3 5G में OIS है?</summary>'
    '<p>नहीं। <a href="https://www.91mobiles.com/hub/realme-p3-review/">91mobiles के रिव्यू</a> में OIS न होना इसकी कमी बताया गया है। '
    'realme 1080p/60 fps वीडियो के लिए EIS लिखता है, जो सॉफ़्टवेयर से हिलना कम करता है। EIS और OIS एक चीज़ नहीं हैं।</p></details>'
    '<details><summary>क्या तीनों के साथ चार्जर मिलता है?</summary>'
    '<p>तीनों कंपनियों की बॉक्स वाली सूची में चार्जर लिखा है। फिर भी बिल बनने से पहले उसी वेरिएंट के डिब्बे पर देख लें।</p></details>'
    '</section>'
)

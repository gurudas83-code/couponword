"""India BRAVIA 8 II 55: a dialogue-first and soundbar placement decision."""
from html import escape

SPECS = "https://www.sony.co.in/electronics/support/televisions-projectors-oled-tvs-android-/k-55xr80m2-in/specifications"
PRODUCT = "https://www.sony.co.in/bravia/products/bravia-8m2-xr80m2"
GLARE = "https://www.samsung.com/in/tvs/qled-tv/qn90f-55-inch-neo-qled-4k-mini-led-smart-tv-qa55qn90faulxl/"
TCL = "https://www.tcl.com/in/en/tvs/55c6k"


def blocks(lang, routes):
    def t(en, hi):
        return hi if lang == "hi" else en

    def neighbour(code, label, note, source):
        return f'<li><a href="{escape(routes[code], quote=True)}">{label}</a>: {note} <a href="{source}">{t("Maker source", "कंपनी का स्रोत")}</a></li>'

    style = """<style>.sony8-layout{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.sony8-layout article{min-width:0;background:#fff;border:1px solid #96adb9;border-radius:12px;padding:12px;color:#132b3b}.sony8-layout strong{color:#132b3b;display:block}.sony8-shape{height:78px;display:grid;align-content:end;justify-items:center;border-bottom:3px solid #527086;margin:8px 0}.sony8-shape:before{content:"";width:75%;height:48px;background:#173047;border-radius:4px 4px 1px 1px}.sony8-shape:after{content:"";background:#527086;width:62%;height:5px}.sony8-shape--lift:after{height:14px;border:3px solid #527086;border-top:0;background:linear-gradient(to right,white 24%,#173047 24%,#173047 76%,white 76%);box-sizing:border-box}.sony8-setup a{overflow-wrap:anywhere}@media(max-width:460px){.sony8-layout{grid-template-columns:1fr}}</style>"""
    lead = (
        f'<section class="hero sony8-setup" id="sony8-soundbar"><h1>Sony BRAVIA 8 II 55: '
        f'{t("hear the scene before buying a soundbar", "साउंडबार लेने से पहले TV पर संवाद सुनें")}</h1>'
        f'<p><strong>K-55XR80M2 · {t("India · 55-inch QD-OLED", "भारत · 55 इंच QD-OLED")}</strong></p>'
        f'<p>{t("Shortlist it for films in a dim room and try the screen-based speakers first. If you already own a soundbar, measure the shelf and compare the two stand positions before ordering.", "कम रोशनी में फ़िल्में देखते हैं तो इसे देखें और पहले स्क्रीन से आने वाली आवाज़ सुनें। साउंडबार पहले से है तो ऑर्डर से पहले शेल्फ नापें और स्टैंड की दोनों स्थितियाँ मिलाएँ।")}</p>'
        f'<div class="sony8-layout">'
        f'<article><strong>{t("Standard stand position", "स्टैंड की सामान्य स्थिति")}</strong><div class="sony8-shape" aria-hidden="true"></div><b>122.4 × 72.2 × 27.5 cm</b><br>{t("Overall TV width × height × depth", "स्टैंड के साथ कुल चौड़ाई × ऊँचाई × गहराई")}</article>'
        f'<article><strong>{t("Raised soundbar position", "साउंडबार के लिए ऊँची स्थिति")}</strong><div class="sony8-shape sony8-shape--lift" aria-hidden="true"></div><b>122.4 × 78.3 × 27.5 cm</b><br>{t("Overall TV width × height × depth", "स्टैंड के साथ कुल चौड़ाई × ऊँचाई × गहराई")}</article></div>'
        f'<p>{t("Illustration, not to scale. The 6.1 cm increase is in overall height, not a promise that a 6.1 cm bar fits.", "चित्र माप के अनुपात में नहीं है। TV की कुल ऊँचाई 6.1 सेमी बढ़ती है; इसका मतलब 6.1 सेमी ऊँचा साउंडबार फिट होगा, ऐसा नहीं।")}</p></section>'
    )
    options = [
        neighbour("QA55QN90FAULXL", "Samsung QN90F 55", t("compare this Neo QLED if window reflections dominate; Samsung labels it Glare Free. Check the same seat and scene instead of expecting zero reflections.", "अगर खिड़की का अक्स मुख्य दिक्कत है तो यह Neo QLED देखें। Samsung इसे Glare Free बताता है; अक्स बिल्कुल नहीं दिखेगा, ऐसा मानने के बजाय उसी सीट से देखें।"), GLARE),
        neighbour("55C6K", "TCL C6K 55", t("for a compatible 4K144 PC. TCL lists native 144 Hz; it is Mini LED instead of QD-OLED. Verify the input used for 4K144.", "4K144 वाले PC के लिए। TCL नेटिव 144 Hz बताता है; यह QD-OLED के बजाय Mini LED है। 4K144 वाला इनपुट पक्का करें।"), TCL),
        neighbour("K-55XR35M2", "Sony BRAVIA 3 II 55", t("if two high-refresh consoles and an eARC bar matter more. It has 4K120 on four inputs, but uses frame-dimmed LCD and the India box list does not name the stand.", "दो हाई-रिफ्रेश कंसोल और eARC साउंडबार पहले आते हैं तो इसे देखें। चार इनपुट पर 4K120 मिलता है, लेकिन स्क्रीन फ़्रेम डिमिंग वाली LCD है और भारत की बॉक्स सूची में स्टैंड नहीं है।"), "https://www.sony.co.in/bravia/products/bravia-3m2-xr35m2/spec"),
    ]
    content = (
        f'<section class="panel sony8-setup" id="sony8-dialogue"><h2>{t("Compare dialogue, then measure the bar", "पहले संवाद सुनें, फिर साउंडबार नापें")}</h2>'
        f'<p>{t("Sony specifies Acoustic Surface Audio+ with two screen actuators and two subwoofers (50 W total rated output), plus Voice Zoom 3. At your normal volume, replay a quiet dialogue scene with the TV speakers first. Add the same bar only if speech or bass still falls short. These specs are not a listening-test result.", "Sony Acoustic Surface Audio+ में दो स्क्रीन एक्ट्यूएटर और दो सबवूफ़र (कुल 50 W रेटेड आउटपुट), साथ में Voice Zoom 3 बताता है। अपनी सामान्य आवाज़ पर पहले TV के स्पीकर से धीमे संवाद वाला दृश्य सुनें। संवाद या बास कम लगे तभी साउंडबार जोड़कर वही दृश्य चलाएँ। यह सुनकर किया गया हमारा टेस्ट नहीं है।")}</p>'
        f'<p>{t("Check the bar’s actual width, height and depth against the gap between the mounted feet, the lower screen edge, the remote sensor and cable bends. Sony lists approximately 122.3 cm outside stand width. Its India box list does not name the feet even though Sony describes two positions, so confirm the exact seller pack and hardware. For high-refresh gaming, Sony specifies VRR only on HDMI 3/4.", "लगे हुए पैरों के बीच की असली जगह, स्क्रीन का निचला किनारा, रिमोट सेंसर और केबल का मोड़ ध्यान में रखकर साउंडबार की चौड़ाई, ऊँचाई और गहराई मिलाएँ। Sony पैरों की बाहरी चौड़ाई करीब 122.3 सेमी बताता है। दो स्थितियाँ बताई गई हैं, लेकिन भारत की बॉक्स सूची में पैर अलग से नहीं लिखे हैं; दुकान से इसी पैक का सामान पक्का करें। गेमिंग के लिए Sony VRR सिर्फ़ HDMI 3/4 पर बताता है।")}</p>'
        f'<h3>{t("When another TV makes more sense", "कब दूसरा TV बेहतर बैठेगा")}</h3><ul>{"".join(options)}</ul>'
        f'<p><a href="{SPECS}">{t("Sony India: exact SKU specifications and box list", "Sony India: इसी मॉडल की स्पेक्स और बॉक्स सूची")}</a> · <a href="{PRODUCT}">{t("Sony India: stand positions and audio", "Sony India: स्टैंड की स्थितियाँ और आवाज़")}</a></p></section>'
    )
    return style + lead, content

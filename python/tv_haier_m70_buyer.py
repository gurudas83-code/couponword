"""Haier India 55M70UHMINI: shallow shelf and one-box sound decision."""
from html import escape

STORE = "https://www.haierindia.com/tvs/mini-led-tvs/haier-new-m70-series-miniled-139-cm-55-ai-smart-google-tv-with-gemini-hdr10-2-1-ch-with-subwoofer-gaming-120hz/55m70uhmini-led"
XIAOMI = "https://www.mi.com/in/product/xiaomi-tv-s-mini-led-series/specs/"
TCL = "https://www.tcl.com/in/en/tvs/55c6k"
SONY = "https://www.sony.co.in/electronics/support/televisions-projectors-oled-tvs-android-/k-55xr80m2-in/specifications"


def blocks(lang, routes):
    def t(en, hi):
        return hi if lang == "hi" else en

    def other(code, name, caveat, link):
        return f'<li><a href="{escape(routes[code], quote=True)}">{name}</a>: {caveat} <a href="{link}">{t("India specs", "भारत की स्पेक्स")}</a></li>'

    a, b = "24.0", "31.2"
    unit = t("cm", "सेमी")
    style = """<style>.m70-shelf{background:#fffbef;color:#222834;border:1px solid #bba475;padding:clamp(14px,3vw,26px);border-radius:14px;margin:16px 0}.m70-shelf h1{color:#222834}.m70-gauge{background:#fff;border:1px solid #bba475;border-radius:10px;padding:12px;margin:0;max-width:560px}.m70-gauge dt{font-weight:700;margin-top:6px}.m70-gauge dd{margin:4px 0 12px;height:14px;background:#644a25;border-radius:4px;width:76.923%}.m70-gauge dd:last-child{width:100%;background:#403a5e}.m70-checks li{margin-bottom:10px}</style>"""
    lead = (f'{style}<section class="m70-shelf" id="m70-shelf"><h1>{t("Haier M70 55: a shallower shelf, no separate bass box?", "Haier M70 55: कम गहरी शेल्फ पर बिना अलग बास बॉक्स के?")}</h1>'
            f'<p><strong>55M70UHMINI · {t("India · 55 inches", "भारत · 55 इंच")}</strong></p>'
            f'<p>{t("Shortlist it if your TV shelf is shallow and you want to hear the built-in subwoofer before adding a soundbar. Measure from the shelf’s front edge to the first obstruction behind it.", "शेल्फ कम गहरी है और साउंडबार से पहले TV का अपना सबवूफ़र सुनना है तो इसे देखें। शेल्फ के सामने वाले किनारे से पीछे की पहली रुकावट तक नापें।")}</p>'
            f'<dl class="m70-gauge" aria-label="{t("TV depth with stand", "स्टैंड समेत TV की गहराई")}">'
            f'<dt>Haier M70 55 · {a} {unit}</dt><dd aria-hidden="true"></dd>'
            f'<dt>Xiaomi S Mini LED 55 · {b} {unit}</dt><dd aria-hidden="true"></dd></dl>'
            f'<p>{t("Relative depth only, not a stand template. The Haier is 7.2 cm shallower on paper; cable clearance, full foot support and ventilation still matter.", "पट्टियाँ सिर्फ़ गहराई की तुलना दिखाती हैं, पैरों की जगह नहीं। कागज़ पर Haier 7.2 सेमी कम गहरा है; फिर भी केबल, पैरों का पूरा सहारा और हवा की जगह जाँचें।")}</p></section>')
    options = [
        other("L55MC-IN", "Xiaomi S Mini LED 55", t("for an old AV-only set-top box; check the connector lead and allow the deeper shelf.", "पुराने AV वाले सेट-टॉप बॉक्स के लिए। सही केबल और गहरी शेल्फ की जगह जाँचें।"), XIAOMI),
        other("55C6K", "TCL C6K 55", t("for native 144 Hz on a compatible PC setup. Confirm the input and check shelf depth separately.", "संगत PC के साथ नेटिव 144 Hz के लिए। सही इनपुट और शेल्फ की गहराई अलग से जाँचें।"), TCL),
        other("K-55XR80M2", "Sony BRAVIA 8 II 55", t("to compare screen-based dialogue and OLED for films in a dim room; measure for the wider stand placement.", "कम रोशनी में OLED फ़िल्में और स्क्रीन से आने वाले संवाद सुनने के लिए। स्टैंड के पैरों की जगह नापें।"), SONY),
    ]
    content = (f'<section class="panel m70-checks" id="m70-sound"><h2>{t("Measure first, then listen at your normal volume", "पहले नापें, फिर अपनी सामान्य आवाज़ पर सुनें")}</h2><ol>'
               f'<li>{t("The with-stand TV is 122.7 cm wide. Confirm that both feet have full support and that you can plug in cables and leave the maker’s required clearance.", "स्टैंड के साथ TV 122.7 सेमी चौड़ा है। देखें कि दोनों पैर पूरी तरह टिकें, केबल लग सके और कंपनी के बताए हिसाब से हवा की जगह बचे।")}</li>'
               f'<li>{t("Haier lists 50 W, 2.1-channel sound with a built-in subwoofer. At the volume you use at home, try one dialogue-heavy scene and one bass-heavy clip before buying an external speaker. The wattage is rated output, not a listening result.", "Haier 50 W, 2.1 चैनल और अंदर लगा सबवूफ़र बताता है। अलग स्पीकर लेने से पहले घर में जितनी आवाज़ रखते हैं, उसी पर एक संवाद और एक बास वाला क्लिप सुनें। 50 W रेटिंग है, हमारा सुनकर किया गया टेस्ट नहीं।")}</li></ol>'
               f'<p>{t("Skip this for native 4K120. Haier’s exact 55-inch spec table lists 60 Hz, separately from the 120 Hz Gaming headline, and says no local dimming. It lists the set as Mini LED; don’t use that label as proof of independently dimmed zones.", "नेटिव 4K120 चाहिए तो इसे छोड़ें। Haier की इसी 55 इंच वाली स्पेक्स में 60 Hz है, जबकि हेडलाइन में 120 Hz Gaming लिखा है। स्पेक्स में लोकल डिमिंग नहीं है। सिर्फ़ Mini LED नाम से अलग-अलग डिमिंग ज़ोन न मानें।")}</p>'
               f'<ul>{"".join(options)}</ul><p><a href="{STORE}">{t("Haier India: exact 55-inch specifications", "Haier India: इसी 55 इंच मॉडल की स्पेक्स")}</a> · '
               f'<a href="{XIAOMI}">{t("Xiaomi India: stand depths by size", "Xiaomi India: साइज़ के हिसाब से स्टैंड की गहराई")}</a> · {t("Checked", "जाँच")}: <time datetime="2026-12-19">19 Dec 2026</time></p></section>')
    return lead, content

"""Xiaomi L55MC-IN India: decide by the existing DTH box's actual output."""
from html import escape

SPECS = "https://www.mi.com/in/product/xiaomi-tv-s-mini-led-series/specs/"
PRODUCT = "https://www.mi.com/in/product/xiaomi-tv-s-mini-led-series/"
SONY = "https://www.sony.co.in/bravia/products/bravia-3m2-xr35m2/spec"
TCL = "https://www.tcl.com/in/en/tvs/55c6k"
FX = "https://www.mi.com/in/product/xiaomi-tv-fx-mini-led-series/specs/"


def blocks(lang, routes):
    def t(en, hi):
        return hi if lang == "hi" else en

    def link(code, name, note, source):
        return (f'<li><a href="{escape(routes[code], quote=True)}">{name}</a>: {note} '
                f'<a href="{source}">{t("India specs", "भारत की स्पेक्स")}</a></li>')

    choices = (
        ("hdmi", "HDMI OUT", "HDMI OUT", "Start with HDMI", "पहले HDMI लगाएँ",
         "If your box has HDMI OUT, connect it to a regular HDMI input on the TV and select that input. Keep the eARC-labelled port free if you use an HDMI soundbar.",
         "बॉक्स पर HDMI OUT है तो उसे TV के किसी सामान्य HDMI इनपुट में लगाकर वही इनपुट चुनें। HDMI साउंडबार है तो eARC लिखा पोर्ट उसके लिए छोड़ें।"),
        ("av", "Red, white & yellow", "लाल, सफ़ेद और पीली केबल", "Confirm the AV lead before paying", "पैसे देने से पहले AV केबल पक्की करें",
         "Xiaomi India lists one AV input, unlike the Sony BRAVIA 3 II 55, whose India specifications do not list a composite input. The Xiaomi listing does not show the connector type or confirm an adapter in the box. Show the seller a photo of your box’s outputs and ask them to confirm or demonstrate the matching lead on L55MC-IN. An old SD feed will still be SD.",
         "Xiaomi India एक AV इनपुट बताता है। वहीं Sony BRAVIA 3 II 55 की भारत वाली स्पेक्स में कंपोज़िट इनपुट नहीं लिखा है। Xiaomi यह नहीं बताता कि AV सॉकेट कैसा है या अडैप्टर बॉक्स में है। दुकान को अपने बॉक्स के पीछे की फ़ोटो दिखाएँ और इसी L55MC-IN पर सही केबल लगवाकर देखें या लिखित पुष्टि लें। पुराने SD चैनल का सिग्नल SD ही रहेगा।"),
        ("unsure", "Not sure / dish cable only", "पता नहीं / सिर्फ़ डिश की केबल", "Read the box label first", "पहले बॉक्स का लेबल देखें",
         "Look for HDMI OUT or yellow VIDEO OUT on the set-top box, not the cable arriving from the dish. Photograph the ports, or ask your DTH provider whether the existing box supports HDMI. Don’t assume the dish cable can replace the provider’s box.",
         "डिश से आने वाली केबल नहीं, सेट-टॉप बॉक्स पर HDMI OUT या पीला VIDEO OUT ढूँढें। पोर्ट की फ़ोटो लें या DTH कंपनी से पूछें कि इसी बॉक्स में HDMI है या नहीं। सीधे डिश की केबल लगाने से बॉक्स का काम हो जाएगा, ऐसा न मानें।"),
    )
    style = """<style>.xia-dth{background:#f3faf7;color:#18362e;border:1px solid #87a99a;border-radius:14px;padding:clamp(14px,3vw,26px);margin:16px 0}.xia-dth h1,.xia-dth strong{color:#18362e}.xia-dth nav{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.xia-dth nav a{display:inline-flex;align-items:center;gap:8px;min-height:44px;max-width:100%;box-sizing:border-box;padding:6px 13px;border:1px solid #557b6a;border-radius:6px;background:#fff;color:#173f31;font-weight:bold}.xia-dth .xia-plug{display:inline-flex;gap:3px;align-items:center;flex:none}.xia-plug i{display:block;width:9px;height:9px;box-sizing:border-box;border:1px solid #504238;border-radius:50%;background:#ffe28b}.xia-plug i:first-child{background:#cd4a41}.xia-plug i:nth-child(2){background:#fff}.xia-dth-paths{padding:0;list-style:none}.xia-dth-paths li{padding:10px 12px;border-left:4px solid #679582;scroll-margin-top:16px}.xia-dth-paths li:target{border-left-color:#146044;background:#e9f7ef;color:#173f31}.xia-dth-paths h3{margin:0}.xia-dth-paths li:target h3{color:#173f31}</style>"""
    cue = '<span aria-hidden="true" class="xia-plug"><i></i><i></i><i></i></span>'
    jump = "".join(f'<a href="#xia-dth-{key}">{cue if key == "av" else ""}{t(en, hi)}</a>'
                   for key, en, hi, *_ in choices)
    lead = (f'{style}<section class="xia-dth" id="xia-dth"><h1>{t("Xiaomi S Mini LED 55: keep your old DTH box?", "Xiaomi S Mini LED 55: क्या पुराना DTH बॉक्स चलेगा?")}</h1>'
            f'<p><strong>L55MC-IN · {t("India · 55-inch QD Mini LED", "भारत · 55 इंच QD Mini LED")}</strong></p>'
            f'<p>{t("Shortlist it if you want to keep your old set-top box and add streaming. If the box has only the three-colour cable, check the AV lead before you pay.", "पुराना सेट-टॉप बॉक्स रखना है और नए TV पर OTT भी देखना है तो इसे देखें। बॉक्स में सिर्फ़ तीन रंग की केबल है तो TV खरीदने से पहले सही AV केबल पक्की करें।")}</p>'
            f'<p><strong>{t("What is on the back of your set-top box?", "आपके सेट-टॉप बॉक्स के पीछे क्या है?")}</strong></p>'
            f'<nav aria-label="{t("Choose your current connection", "अपना मौजूदा कनेक्शन चुनें")}">{jump}</nav></section>')
    paths = "".join(f'<li id="xia-dth-{key}"><h3>{t(title, title_hi)}</h3><p>{t(body, body_hi)}</p></li>'
                    for key, _, _, title, title_hi, body, body_hi in choices)
    alternatives = [
        link("55C6K", "TCL C6K 55", t("Choose this for native 144 Hz rather than the Xiaomi’s 60 Hz panel. Confirm the India input for 4K144 and check your DTH box separately.", "नेटिव 144 Hz चाहिए तो इसे देखें। Xiaomi का पैनल 60 Hz है। TCL पर 4K144 वाला पोर्ट और अपने DTH बॉक्स का कनेक्शन अलग से जाँचें।"), TCL),
        link("K-55XR35M2", "Sony BRAVIA 3 II 55", t("A better fit for 4K120 HDMI consoles, not a direct replacement for a composite-only set-top box. Sony does not list the tabletop stand in the India box.", "4K120 वाले HDMI कंसोल के लिए बेहतर विकल्प। सिर्फ़ कंपोज़िट आउटपुट वाले DTH बॉक्स के लिए सीधा विकल्प नहीं। Sony की भारत वाली बॉक्स सूची में टेबल स्टैंड नहीं है।"), SONY),
        link("L55MC-FSMIN", "Xiaomi FX Mini LED Fire TV 55", t("Compare this if your household prefers Fire TV. It is not the PatchWall/Google TV version; confirm your apps and old box on the exact unit.", "घर में Fire TV पसंद है तो इसे देखें। यह PatchWall/Google TV वाला मॉडल नहीं है। अपने ऐप और पुराने बॉक्स का कनेक्शन इसी मॉडल पर पक्का करें।"), FX),
    ]
    content = (f'<section class="panel" aria-label="{t("DTH connection outcomes", "DTH कनेक्शन की जाँच")}"><ol class="xia-dth-paths">{paths}</ol>'
               f'<p><a href="{SPECS}">{t("Xiaomi India: ports and stand dimensions", "Xiaomi India: पोर्ट और स्टैंड के साथ माप")}</a> · '
               f'<a href="{PRODUCT}">{t("Xiaomi India: AV and PatchWall", "Xiaomi India: AV और PatchWall")}</a> · '
               f'{t("Checked", "जाँच")}: <time datetime="2026-12-19">19 Dec 2026</time></p></section>'
               f'<section class="panel" id="xia-dth-shelf"><h2>{t("Now check the shelf and streaming apps", "अब शेल्फ और OTT ऐप जाँचें")}</h2>'
               f'<p>{t("With its stand the TV is 122.6 cm wide and 31.2 cm deep. Measure usable shelf depth, including space for rear cables and the manufacturer’s ventilation guidance. Google TV and PatchWall give you a way to watch streaming alongside DTH; check the apps and subscriptions you use.", "स्टैंड के साथ TV 122.6 सेमी चौड़ा और 31.2 सेमी गहरा है। पीछे मुड़ती केबल और कंपनी के बताए हवा के लिए खाली हिस्से को ध्यान में रखकर शेल्फ नापें। Google TV और PatchWall से DTH के साथ OTT भी देख सकते हैं; अपने ऐप और सब्सक्रिप्शन पहले जाँचें।")}</p>'
               f'<h3>{t("Skip it for native 120 Hz gaming", "नेटिव 120 Hz गेमिंग चाहिए तो इसे छोड़ें")}</h3>'
               f'<p>{t("Xiaomi specifies native 60 Hz and a separate DLG 120 Hz mode, not native 4K120.", "Xiaomi नेटिव 60 Hz और अलग DLG 120 Hz मोड बताता है। इसे नेटिव 4K120 न समझें।")}</p>'
               f'<ul>{"".join(alternatives)}</ul></section>')
    return lead, content

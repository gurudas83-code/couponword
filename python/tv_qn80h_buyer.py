"""Review the exact India QN80H from the seats where people watch cricket."""
from html import escape

OFFICIAL = "https://www.samsung.com/in/tvs/qled-tv/qn80h-55-inch-neo-qled-4k-mini-led-smart-tv-qa55qn80haulxl/"
SPORTS = "https://www.samsung.com/in/tvs/tv-buying-guide/sports-tv-buying-guide/"
QN90 = "https://www.samsung.com/in/tvs/qled-tv/qn90f-55-inch-neo-qled-4k-mini-led-smart-tv-qa55qn90faulxl/"


def blocks(lang, routes):
    def t(en, hi):
        return hi if lang == "hi" else en

    def link(code, name):
        return f'<a href="{escape(routes[code], quote=True)}">{name}</a>'

    style = """<style>.qn80-seats{background:#eef6fa;border:1px solid #8db0c6;border-radius:.65rem;padding:clamp(.8rem,3vw,1.4rem);color:#153647}.qn80-seats figcaption{font-weight:750;color:#153647}.qn80-seats ul{list-style:none;margin:.75rem 0;padding:0;display:grid;gap:.55rem}.qn80-seats li{padding:.6rem;border-left:4px solid #256482;background:#fff;color:#153647}.qn80-seats strong{display:block}.qn80-seats p{margin:0}.qn80-caption{font-size:.9rem}.qn80-buyer a{overflow-wrap:anywhere}</style>"""
    title = t("Samsung QN80H 55: check the side seat before you buy", "Samsung QN80H 55: खरीदने से पहले साइड वाली सीट से देखें")
    verdict = t("Shortlist it for daytime sports on a Mini LED screen if you can control direct reflections. If a window faces the TV, compare the QN90F from your actual seat before paying the difference.",
                "दिन में क्रिकेट के लिए Mini LED देख रहे हैं और सीधे पड़ने वाले अक्स को कम कर सकते हैं, तो इसे देखें। खिड़की TV के सामने है तो ज़्यादा खर्च करने से पहले उसी सीट से QN90F भी देखें।")
    seat = [
        t("Centre seat|Play the same HD cricket feed; check the grass when the camera pans.", "सामने की सीट|वही HD क्रिकेट फ़ीड चलाएँ। कैमरा घूमे तो मैदान की घास पर ध्यान दें।"),
        t("Side seat|Keep the same picture mode and see whether a pale patch hides the score or ball.", "साइड की सीट|वही पिक्चर मोड रखें। देखें खिड़की का अक्स स्कोर या गेंद को ढकता है या नहीं।"),
        t("Window-facing seat|Repeat with the curtain open and closed. If only the closed curtain helps, your room setup matters more than the Mini LED label.", "खिड़की के सामने वाली सीट|परदा खोलकर और बंद करके देखें। बंद करने पर ही साफ़ दिखे तो कमरे की व्यवस्था ज़्यादा मायने रखती है।"),
    ]
    detail = "".join(f'<li><strong>{escape(step.split("|",1)[0])}</strong>{escape(step.split("|",1)[1])}</li>' for step in seat)
    hero = (style + f'<section class="hero qn80-buyer"><h1>{title}</h1><p><strong>QA55QN80HAULXL · {t("India","भारत")}</strong></p><p>{verdict}</p>'
            f'<figure class="qn80-seats"><figcaption>{t("A three-seat daylight check","दिन की रोशनी में तीन सीटों की जाँच")}</figcaption><ul>{detail}</ul>'
            f'<p class="qn80-caption">{t("Showroom check, not measured reflection or viewing-angle results.","यह दुकान में करने की जाँच है, रिफ़्लेक्शन या व्यूइंग एंगल का टेस्ट रिज़ल्ट नहीं।")}</p></figure></section>')
    alternatives = [
        link("QA55QN90FAULXL", "Samsung QN90F 55") + t(": Samsung labels this model Glare Free. Compare its dated price and reflections in the same conditions; the label does not guarantee zero reflections.", ": Samsung इसे Glare Free बताता है। समान रोशनी में अक्स और तारीख वाला दाम मिलाएँ; नाम का मतलब अक्स बिल्कुल नहीं दिखेगा, ऐसा नहीं है।"),
        link("55C6K", "TCL C6K 55") + t(": choose if confirmed native 144 Hz matters; verify the input you will use instead of assuming all four do 4K144.", ": नेटिव 144 Hz पक्का चाहिए तो देखें; चारों इनपुट पर 4K144 मानने के बजाय अपना पोर्ट पूछें।"),
        link("K-55XR80M2", "Sony BRAVIA 8 II 55") + t(": compare for dark-room OLED films; Sony lists VRR on HDMI 3/4 rather than all four.", ": अँधेरे कमरे में OLED पर फ़िल्में प्राथमिकता हैं तो देखें; Sony VRR सिर्फ़ HDMI 3/4 पर बताता है।"),
    ]
    section = (f'<section class="panel qn80-buyer" id="qn80h-daylight"><h2>{t("Check the light. Then check the cabinet.","पहले रोशनी जाँचें। फिर कैबिनेट।")}</h2>'
               f'<p>{t("Samsung lists Wide Viewing Angle and HDR Brightness Optimizer, but does not mark QN80H as Glare Free in its India comparison. The feet span 103 × 21.8 cm; the panel is roughly 122 cm wide. Leave space for the whole TV, cables and airflow, not only the feet.", "Samsung Wide Viewing Angle और HDR Brightness Optimizer बताता है, लेकिन भारत की तुलना में QN80H को Glare Free नहीं कहता। स्टैंड की जगह 103 × 21.8 सेमी है और TV करीब 122 सेमी चौड़ा है। पूरा TV, केबल और हवा की जगह नापें, सिर्फ़ पैर नहीं।")}</p>'
               f'<ul>{"".join(f"<li>{item}</li>" for item in alternatives)}</ul>'
               f'<p><a href="{OFFICIAL}">Samsung India: QN80H</a> · <a href="{SPORTS}">{t("India sports guide","भारत की स्पोर्ट्स TV गाइड")}</a> · <a href="{QN90}">Samsung India: QN90F</a></p></section>')
    return hero, section

"""Specific decisions for the exact India TCL 55C6K, not the C6K family."""
from html import escape

OFFICIAL = "https://www.tcl.com/in/en/tvs/55c6k"
SONY_3 = "https://www.sony.co.in/bravia/products/bravia-3m2-xr35m2/spec"
SONY_8 = "https://www.sony.co.in/electronics/support/televisions-projectors-oled-tvs-android-/k-55xr80m2-in/specifications"
XIAOMI = "https://www.mi.com/in/product/xiaomi-tv-s-mini-led-series/specs/"

CSS = """
.c6k-hero{padding:clamp(16px,3vw,32px);border:1px solid #cab8dc;border-radius:18px;
background:#f3edf9;color:#2b1741;margin:1rem 0}
.c6k-hero h1,.c6k-hero h2,.c6k-hero strong{color:#2b1741}
.c6k-hero .c6k-tag{font-weight:750;letter-spacing:.035em;color:#573777}
.c6k-jump{display:flex;flex-wrap:wrap;gap:.5rem}
.c6k-jump a{display:inline-flex;align-items:center;min-height:44px;padding:0 .7rem;border:1px solid #775695;
border-radius:8px;color:#35204a;background:#fff}
.c6k-demo{margin:1rem 0}.c6k-example{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.65rem}
.c6k-scene{min-width:0;border:1px solid #d1c8e1;border-radius:10px;background:white;overflow:hidden}
.c6k-scene span{display:grid;place-items:center;min-height:62px;background:#211c2b;color:white;font-weight:750}
.c6k-scene:first-child span{background:radial-gradient(ellipse at center,#725879 0%,#514052 34%,#211c2b 78%)}
.c6k-scene small{display:block;padding:.55rem;color:#34214b}
.c6k-note{font-size:.9rem;color:#4c3561}
"""


def blocks(lang, routes):
    """Return the picture-first lead and supporting decisions for India."""
    def t(en, hi):
        return hi if lang == "hi" else en

    def link(code, name):
        return f'<a href="{escape(routes[code], quote=True)}">{escape(name)}</a>' if code in routes else escape(name)

    def source(url, name):
        return f'<a href="{url}">{escape(name)}</a>'

    tag = t("55C6K · INDIA · 55 INCH", "55C6K · भारत · 55 इंच")
    title = t("TCL C6K 55: judge the dark scenes first", "TCL C6K 55: पहले अँधेरे दृश्य देखकर तय करें")
    verdict = t(
        "Shortlist it if you want zoned Mini LED for films and also have a PC capable of 4K144. Don’t choose it on a zone count or the assumption that every input does 144 Hz.",
        "फ़िल्मों के लिए अलग हिस्सों में रोशनी सँभालने वाला Mini LED चाहिए और आपका PC 4K144 दे सकता है, तो इसे देखें। सिर्फ़ ज़ोन की गिनती या सभी पोर्ट पर 144 Hz मानकर न लें।",
    )
    intro = t(
        "Play the same dark scene with white subtitles on both TVs. Start straight on, then check from the side. Notice whether light spreads around the text and obscures detail nearby.",
        "दोनों TV पर वही अँधेरा दृश्य और सफ़ेद सबटाइटल चलाएँ। पहले सामने और फिर साइड से देखें। अक्षरों के आसपास रोशनी फैलकर पास की बारीकियाँ छुपाती है या नहीं, यही देखें।",
    )
    schematic = t("Illustration of what to look for; neither panel is a photograph or a test result.", "बस समझाने के लिए चित्र है। किसी TV की फ़ोटो या टेस्ट का नतीजा नहीं।")
    cards = [
        (t("White subtitle", "सफ़ेद सबटाइटल"), t("Look for a halo around the letters", "अक्षरों के आसपास रोशनी का घेरा देखें")),
        (t("White subtitle", "सफ़ेद सबटाइटल"), t("Check whether nearby dark detail stays visible", "देखें कि पास की बारीकियाँ साफ़ बचती हैं या नहीं")),
    ]
    chart = "".join(f'<div class="c6k-scene"><span>{escape(a)}</span><small>{escape(b)}</small></div>' for a, b in cards)
    park = t("4K144 readiness", "4K144 की जाँच")
    compare = t("Alternatives by need", "ज़रूरत के हिसाब से विकल्प")
    lead = (
        f'<style>{CSS}</style><section class="c6k-hero" id="tv-c6k-picture">'
        f'<p class="c6k-tag">{tag}</p><h1>{title}</h1><p>{escape(verdict)}</p>'
        f'<h2>{t("The subtitle check", "सबटाइटल से तस्वीर जाँचें")}</h2><p>{escape(intro)}</p>'
        f'<figure class="c6k-demo"><div class="c6k-example">{chart}</div><figcaption class="c6k-note">{schematic}</figcaption></figure>'
        f'<nav class="c6k-jump" aria-label="{t("Buying topics", "खरीद के मुद्दे")}">'
        f'<a href="#c6k-pc">{park}</a><a href="#c6k-alternatives">{compare}</a></nav></section>'
    )
    checks = t(
        "TCL India lists a native 144 Hz panel and up to 4K144 with VRR. That is an input capability, not a promise about console frame rate. Check three things: the PC can output 3840 × 2160 at 144 Hz, the selected input is rated for it, and the operating system or game actually shows the desired mode. TCL's India page does not number the relevant ports; ask the seller to show the markings or manual for this unit.",
        "TCL India नेटिव 144 Hz पैनल और VRR के साथ 4K144 तक बताता है। इसका मतलब किसी कंसोल पर 144 fps की गारंटी नहीं। तीन बातें जाँचें: PC 3840 × 2160 पर 144 Hz भेज सके, चुना HDMI इनपुट उसे ले सके, और PC या गेम की सेटिंग में वह मोड दिखे। TCL की भारत वाली सूची बताती नहीं कि कौन-सा पोर्ट है; दुकान से उसी यूनिट का लेबल या मैनुअल दिखाने को कहें।",
    )
    sound = t(
        "The maker lists ONKYO 2.1 audio. Listen to dialogue on the built-in speakers before paying for a bar. If using a bar, verify the actual eARC marking and clearance in front of the screen; ask for the exact stand and installation inclusions in writing.",
        "कंपनी ONKYO 2.1 साउंड बताती है। अलग साउंडबार लेने से पहले TV पर संवाद सुनें। साउंडबार लगाएँ तो eARC का असली लेबल और स्क्रीन के सामने की जगह जाँचें। स्टैंड और इंस्टॉलेशन में क्या मिलेगा, लिखित में लें।",
    )
    items = [
        (link("K-55XR35M2", "Sony BRAVIA 3 II 55"), t("if you have two consoles and a soundbar. Sony documents four 4K120-capable inputs; you give up 4K144 and zoned Mini LED.", "अगर दो कंसोल और एक साउंडबार हैं। Sony चार 4K120 वाले पोर्ट पक्का बताता है; 4K144 और अलग बैकलाइट ज़ोन नहीं मिलेंगे।"), SONY_3),
        (link("K-55XR80M2", "Sony BRAVIA 8 II 55"), t("if dark-room black levels are more important than 144 Hz. It is OLED; Sony lists VRR on HDMI 3 and 4.", "अगर अँधेरे कमरे में गहरा काला रंग 144 Hz से ज़्यादा ज़रूरी है। यह OLED है; Sony HDMI 3 और 4 पर VRR बताता है।"), SONY_8),
        (link("L55MC-IN", "Xiaomi S Mini LED 55"), t("if streaming comes first and true high-refresh gaming is not essential. Its panel is native 60 Hz; DLG 120 is not native 120.", "अगर स्ट्रीमिंग पहले है और गेमिंग के लिए ऊँचा नेटिव रेट ज़रूरी नहीं। इसका पैनल नेटिव 60 Hz है; DLG 120 नेटिव 120 नहीं।"), XIAOMI),
    ]
    choices = "".join(f"<li>{a}: {escape(b)} {source(c, t('Maker specs', 'कंपनी की स्पेक्स'))}</li>" for a,b,c in items)
    guidance = (
        f'<section class="panel" id="c6k-pc"><h2>{park}</h2><p>{escape(checks)}</p>'
        f'<p>{source(OFFICIAL, t("TCL India: exact 55C6K", "TCL India: सही 55C6K मॉडल"))}</p>'
        f'<h3>{t("Audio and setup before paying", "पैसे देने से पहले आवाज़ और फिटिंग")}</h3>'
        f'<p>{escape(sound)}</p></section>'
        f'<section class="panel" id="c6k-alternatives"><h2>{compare}</h2><ul>{choices}</ul></section>'
    )
    return lead, guidance

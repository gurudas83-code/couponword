"""Hisense India 55E75Q: a native-app and fallback audit before checkout."""
from html import escape

LISTING = "https://www.flipkart.com/hisense-55e75q-139-cm-55-inch-qled-ultra-hd-4k-smart-vidaa-tv-4-speakers-48w-powerful-speakers-dolby-vision-atmos-cricket-mode/p/itm9d2a6c891ca7b"
VIDAA = "https://www.hisense-india.com/blogs/what-is-vidaa-operating-system"


def blocks(lang, routes):
    def t(en, hi):
        return hi if lang == "hi" else en

    def tv(code, name, copy):
        return f'<li><a href="{escape(routes[code], quote=True)}">{name}</a>: {copy}</li>'

    checks = (
        ("Names, not logos", "लोगो नहीं, अपने ऐप के नाम", "Search VIDAA on the exact India TV for each app you use. The Flipkart listing names JioHotstar, Netflix, Prime Video, Sony LIV, ZEE5 and YouTube; the listing is not a current app-store or playback test.", "इसी भारत वाले TV के VIDAA स्टोर में अपने ऐप खोजें। Flipkart पर JioHotstar, Netflix, Prime Video, Sony LIV, ZEE5 और YouTube लिखे हैं। यह आज ऐप स्टोर की उपलब्धता या प्लेबैक का टेस्ट नहीं है।"),
        ("Play something you pay for", "जिसका पैसा देते हैं, वही चलाकर देखें", "At the demo, use the provider’s India TV device support and your plan details. Check whether your live sport, regional language audio or subtitles work on this TV, not just whether the app opens.", "डेमो में ऐप कंपनी की भारत वाली TV सपोर्ट सूची और अपना प्लान देखें। सिर्फ़ ऐप खोलकर न रुकें। अपना लाइव मैच, भाषा की ऑडियो या सबटाइटल चलाकर देखें।"),
        ("Use a known fallback, or skip", "दूसरा रास्ता पक्का करें, नहीं तो छोड़ें", "If an essential app is missing, price a compatible HDMI streamer that already supports it in India, or choose a TV that plays it directly. Don’t assume a Google Play app installs on VIDAA.", "ज़रूरी ऐप नहीं मिले तो भारत में उसे चलाने वाले HDMI स्ट्रीमिंग डिवाइस का खर्च जोड़ें, या वह ऐप सीधे चलाने वाला TV लें। Google Play का ऐप VIDAA पर लग जाएगा, ऐसा न मानें।"),
    )
    style = """<style>.e75-audit{color:#152d46;border-top:6px solid #294aa0;background:#f1f5ff;border-radius:6px;padding:clamp(14px,3vw,26px);margin:16px 0}.e75-audit h1,.e75-audit h2{color:#152d46}.e75-audit fieldset{border:1px solid #94a8d3;border-radius:8px;margin:0;padding:8px 14px;min-width:0}.e75-audit legend{font-weight:700}.e75-audit label{display:flex;align-items:flex-start;gap:10px;min-height:44px;padding:8px 0;box-sizing:border-box;cursor:pointer}.e75-audit input{flex:none;width:20px;height:20px;margin:2px 2px 0 0;accent-color:#294aa0}.e75-audit label:has(input:checked){font-weight:700}.e75-playback dt{font-weight:700;margin-top:12px}.e75-playback dd{margin-left:0}</style>"""
    tick = "".join(f'<label><input type="checkbox" autocomplete="off"><span>{t(en, hi)}</span></label>' for en, hi in (
        ("I found every app my household needs on the exact TV.", "इसी TV पर घर के सारे ज़रूरी ऐप मिल गए।"),
        ("I checked the plan and playback I actually need.", "अपना प्लान और जिस चीज़ को देखना है, उसका प्लेबैक जाँच लिया।"),
        ("If an app is missing, I know what a compatible streamer will add to the bill.", "ऐप न मिले तो संगत स्ट्रीमिंग डिवाइस का अतिरिक्त खर्च पता है।"),
    ))
    lead = (f'{style}<section class="e75-audit" id="e75-app-check"><h1>{t("Hisense 55E75Q: will your apps move with you?", "Hisense 55E75Q: क्या आपके ऐप इस TV पर चलेंगे?")}</h1>'
            f'<p><strong>55E75Q · {t("India · 55-inch QLED · VIDAA", "भारत · 55 इंच QLED · VIDAA")}</strong></p>'
            f'<p>{t("The exact India listing is for VIDAA, not Google TV. Shortlist it if your must-have apps play directly or you already have a compatible streamer.", "इसी भारत वाले मॉडल की लिस्टिंग VIDAA की है, Google TV की नहीं। ज़रूरी ऐप सीधे चलते हैं या आपके पास संगत स्ट्रीमिंग डिवाइस है, तभी इसे शॉर्टलिस्ट करें।")}</p>'
            f'<fieldset><legend>{t("Tick as you verify", "जाँचते जाएँ और टिक करें")}</legend>{tick}</fieldset>'
            f'<p><small>{t("The checklist does not send anything or save your choices on the site.", "यह चेकलिस्ट आपकी पसंद साइट पर भेजती या सेव नहीं करती।")}</small></p></section>')
    notes = "".join(f'<dt>{t(en, hi)}</dt><dd>{t(copy, copy_hi)}</dd>' for en, hi, copy, copy_hi in checks)
    alternatives = [
        tv("L55MC-IN", "Xiaomi S Mini LED 55", t("for Google TV and PatchWall; the panel is still native 60 Hz and the stand is 31.2 cm deep.", "Google TV और PatchWall के लिए। इसका पैनल भी नेटिव 60 Hz है और स्टैंड के साथ गहराई 31.2 सेमी है।")),
        tv("L55MC-FSMIN", "Xiaomi FX Mini LED Fire TV 55", t("if your household prefers Fire TV; validate the same app and subscription rather than assuming it transfers.", "घर में Fire TV पसंद है तो इसे देखें; यहाँ भी वही ऐप और प्लान जाँचें।")),
        tv("55C6K", "TCL C6K 55", t("if local PC gaming at high refresh is the priority. TCL lists native 144 Hz; that is not a promise about apps or all ports.", "अगर PC पर हाई-रिफ्रेश गेमिंग पहले आती है। TCL नेटिव 144 Hz बताता है; ऐप या हर पोर्ट की गारंटी नहीं।")),
    ]
    content = (f'<section class="panel" id="e75-app-proof"><h2>{t("What to ask the shop to show", "दुकान पर क्या चलवाकर देखें")}</h2><dl class="e75-playback">{notes}</dl>'
               f'<p>{t("The exact listing reports 60 Hz and 48 W rated audio. Skip it for a confirmed 4K120 setup; we found no manufacturer proof for that input on this SKU.", "इसी मॉडल की दुकान की लिस्टिंग 60 Hz और 48 W रेटेड आवाज़ बताती है। पक्का 4K120 चाहिए तो इसे छोड़ें; इसी मॉडल पर उस इनपुट की कंपनी से पुष्टि नहीं मिली।")}</p>'
               f'<ul>{"".join(alternatives)}</ul><p><a href="{LISTING}">{t("Flipkart: exact model and app list", "Flipkart: इसी मॉडल की ऐप सूची")}</a> · '
               f'<a href="{VIDAA}">{t("Hisense India: how VIDAA works", "Hisense India: VIDAA कैसे काम करता है")}</a> · {t("Checked", "जाँच")}: <time datetime="2026-12-19">19 Dec 2026</time></p></section>')
    return lead, content

"""Problems people post on phone and TV forums, answered on the four pages we want read most.

Read on 31 December 2026: Team-BHP, HiFiVision and Hard Forum for TVs; Samsung Members
India, Nothing Community, Apple Community and TechEnclave for phones. The questions are
theirs in our words. An owner's post shows that a problem exists; it is never used as
proof of how often it happens or of a fix. Each answer is (question, answer) in English, Hindi.
"""
from __future__ import annotations

from html import escape


def out(url: str, words: str) -> str:
    return f'<a href="{escape(url, quote=True)}" rel="nofollow noopener noreferrer">{escape(words)}</a>'


BHP = "https://www.team-bhp.com/forum/gadgets-computers-software/19585-tv-thread-models-tips-advice-703.html"
PICTURE = "https://www.lg.com/in/support/product-support/troubleshoot/help-library/cs-CT52006584-20155614838399/"
EYES = "https://aao.org/eye-health/ask-ophthalmologist-q/can-close-tv-viewing-damage-eyes"
NEW = "https://www.samsung.com/in/support/mobile-devices/what-to-do-when-your-samsung-galaxy-device-battery-drains-faster/"
N4A, N3A = "https://nothing.community/d/54488-phone-4a-battery-life-discussion", "https://nothing.community/d/29103-phone-3a-series-battery-life-discussion?page=42"
SAFE = "https://r2.community.samsung.com/t5/Galaxy-S/About-the-charging-issue/td-p/21685896"
GHOST = "https://r2.community.samsung.com/t5/Galaxy-S/Ghost-touch-issue-while-on-charging/td-p/17443719/page/3"
GREEN = "https://androidauthority.com/galaxy-s21-green-line-issue-3435115"
STUDENT = "https://www.samsung.com/in/students-offers"

TV = (
    (("I sit 10 ft away. Is 65 inches too big?", f"No. Owners on {out(BHP, 'Team-BHP')} disagree: some are happy with 65 at 10 ft, one says 55. The difference is what you watch. Take 65 for 4K films and cricket, 55 if it is mostly DTH and news."),
     ("10 फ़ुट दूर बैठते हैं, 65 इंच बहुत बड़ा तो नहीं?", f"नहीं। {out(BHP, 'Team-BHP')} पर लोगों की राय बँटी है: कुछ 10 फ़ुट पर 65 से ख़ुश हैं, एक ने 55 कहा। फ़र्क़ इससे पड़ता है कि आप देखते क्या हैं। 4K फ़िल्म और क्रिकेट के लिए 65, ज़्यादातर DTH और समाचार के लिए 55 लें।")),
    (("I watch from bed, 7 to 8 ft away. 55 or 65?", "50 inches at 7 ft, 55 at 8 ft. Take 65 only for films in the dark, and mount it so that you do not have to lift your chin."),
     ("बिस्तर से 7–8 फ़ुट दूर देखते हैं, 55 लें या 65?", "7 फ़ुट पर 50 इंच, 8 फ़ुट पर 55 इंच। 65 तभी लें जब अँधेरे में फ़िल्में देखनी हों, और इतना ऊँचा न लगाएँ कि गर्दन उठानी पड़े।")),
    (("How do I avoid regretting the size?", "Cut newspaper or cardboard to the screen size and tape it to the wall for a day: 122 × 68 cm for 55 inches, 144 × 81 cm for 65. Sit in your usual place and look. It costs nothing."),
     ("साइज़ लेकर बाद में पछताना न पड़े, इसके लिए क्या करें?", "अख़बार या गत्ता TV के नाप का काटकर एक दिन दीवार पर चिपकाएँ: 55 इंच के लिए 122 × 68 सेमी, 65 के लिए 144 × 81 सेमी। अपनी जगह बैठकर देखें। इसमें कोई ख़र्च नहीं है।")),
    (("Why do DTH channels look blurred on my new 4K TV?", f"Open the TV menu and compare two channels. If the menu looks clear and only one channel looks soft, check the broadcast quality first. If all set-top box channels look soft, check its output settings and HDMI connection before replacing the TV. {out(PICTURE, 'LG India picture checks')}"),
     ("नए 4K TV पर DTH के चैनल धुँधले क्यों दिखते हैं?", f"TV का मेन्यू खोलें और दो चैनल मिलाएँ। मेन्यू साफ़ हो और एक ही चैनल धुँधला दिखे तो पहले प्रसारण की क्वालिटी जाँचें। सेट-टॉप बॉक्स के सभी चैनल धुँधले हों तो TV बदलने से पहले बॉक्स की आउटपुट सेटिंग और HDMI कनेक्शन जाँचें। {out(PICTURE, 'LG India के जाँच के तरीके')}")),
    (("Does a big TV up close harm the eyes?", f"No. It does not damage them, says the {out(EYES, 'American Academy of Ophthalmology')}, but it can tire them. Sit further back, keep a light on, and take breaks. If a child always goes close, have their eyes checked."),
     ("पास से बड़ा TV देखने से आँखें ख़राब होती हैं?", f"नहीं। {out(EYES, 'American Academy of Ophthalmology')} के मुताबिक इससे नुक़सान नहीं होता, पर आँखें थक सकती हैं। थोड़ा पीछे बैठें, कमरे में हल्की रोशनी रखें और बीच में आराम दें। बच्चा हमेशा पास जाकर देखता है तो आँखें जँचवा लें।")),
    (("What if the panel fails after the warranty?", f"Repair can cost nearly as much as the TV; one owner on {out(BHP, 'Team-BHP')} was quoted about ₹30,000 for a 55-inch panel. Before paying, ask how many years the panel is covered, separately from the TV, and get it on the bill."),
     ("वारंटी के बाद पैनल ख़राब हो जाए तो?", f"मरम्मत TV के दाम के क़रीब पहुँच सकती है; {out(BHP, 'Team-BHP')} पर एक व्यक्ति को 55 इंच के पैनल के करीब ₹30,000 बताए गए। ख़रीदने से पहले पूछें कि पैनल की वारंटी अलग से कितने साल की है, और बिल पर लिखवाएँ।")),
)

BATTERY = (
    (("My phone is new. Why does the battery drain so fast?", f"The first few days are often worse while the phone sets up apps, says {out(NEW, 'Samsung India')}. Use it normally for a week. If it still drains, check which app is on top in Settings → Battery, then visit the service centre while your return or warranty period is open."),
     ("फ़ोन नया है, फिर भी बैटरी जल्दी क्यों उतरती है?", f"शुरू के कुछ दिन ऐसा होता है, क्योंकि फ़ोन पीछे ऐप सेट कर रहा होता है, {out(NEW, 'Samsung India')} के मुताबिक। एक हफ़्ता आम तरह चलाएँ। फिर भी उतरे तो Settings → Battery में देखें कौन सा ऐप सबसे ऊपर है, और वापसी या वारंटी का समय रहते सर्विस सेंटर जाएँ।")),
    (("I get only 5 or 6 hours of screen time from 5000 mAh. Is it faulty?", f"Probably not. Owners report very different figures: {out(N4A, '4 to 6.5 hours')} on one Nothing phone and {out(N3A, 'over 9 hours')} on another, both with batteries of about this size. Mobile data, brightness and Instagram reels cut it. Our advice: worry if you get under 4 hours without games or navigation."),
     ("5000 mAh में स्क्रीन सिर्फ़ 5–6 घंटे चलती है, क्या बैटरी ख़राब है?", f"शायद नहीं। लोगों के आँकड़े बहुत अलग हैं: एक Nothing फ़ोन पर {out(N4A, '4 से 6.5 घंटे')}, दूसरे पर {out(N3A, '9 घंटे से ज़्यादा')}, जबकि बैटरी लगभग इतनी ही है। मोबाइल डेटा, तेज़ रोशनी और रील्स से समय घटता है। हमारी सलाह: गेम और Maps के बिना भी 4 घंटे से कम मिले तब जाँच कराएँ।")),
    (("The battery drops even when I am not using the phone. Is that normal?", "A little is. As a rough guide, up to 1% an hour with the screen off is nothing to chase. Losing 5% or more an hour points to an app or a weak signal. Test it: airplane mode for one night. If the drop stops, it was the network or an app, not the battery."),
     ("फ़ोन पड़ा-पड़ा भी बैटरी घटती है, क्या यह ठीक है?", "थोड़ी घटना आम है। मोटा हिसाब: स्क्रीन बंद हो और घंटे में 1% तक घटे तो चिंता न करें। घंटे में 5% या ज़्यादा घटे तो वजह कोई ऐप या कमज़ोर सिग्नल है। जाँचें: एक रात airplane mode लगाएँ। घटना रुक जाए तो वजह नेटवर्क या ऐप था, बैटरी नहीं।")),
    (("Battery life got worse after an update. What now?", "Give it three or four days, update every app, and restart once. Still bad? Report it from the maker’s support app and check the battery’s health there. A factory reset is the last step, after a backup."),
     ("अपडेट के बाद बैटरी जल्दी उतरने लगी, क्या करें?", "तीन-चार दिन रुकें, सारे ऐप अपडेट करें और एक बार रीस्टार्ट करें। फिर भी न सुधरे तो कंपनी के सपोर्ट ऐप से शिकायत करें और वहीं बैटरी की सेहत देखें। Factory reset सबसे आख़िर में, बैकअप लेने के बाद।")),
    (("Do Instagram and Facebook eat battery in the background?", "They can. Open the app’s battery setting and choose Restricted. Messages from that app may then arrive late, so do not do this to WhatsApp."),
     ("क्या Instagram और Facebook पीछे चलकर बैटरी खाते हैं?", "खा सकते हैं। उस ऐप की बैटरी सेटिंग में Restricted चुनें। तब उसके नोटिफ़िकेशन देर से आ सकते हैं, इसलिए WhatsApp पर यह न लगाएँ।")),
)

CHARGER = (
    (("Can I use a 65 W or 100 W charger on a 25 W phone?", f"Yes, if it is a good USB-C PD charger. The phone takes only what it can use, so it charges at its own speed, not faster. {out(SAFE, 'Samsung’s support team')} says slow and fast charging are both safe. Avoid chargers with no brand or no rating printed."),
     ("25 W वाले फ़ोन में 65 या 100 W का चार्जर लगा सकते हैं?", f"हाँ, अगर अच्छा USB-C PD चार्जर है। फ़ोन उतनी ही बिजली लेता है जितनी ले सकता है, इसलिए अपनी ही रफ़्तार से चार्ज होगा, ज़्यादा तेज़ नहीं। {out(SAFE, 'Samsung की सपोर्ट टीम')} के मुताबिक धीमी और तेज़, दोनों चार्जिंग सुरक्षित हैं। बिना ब्रांड या बिना वॉट लिखा चार्जर न लें।")),
    (("My phone takes 45 W but I have a 25 W charger. Will it harm the battery?", "No. It only takes longer."),
     ("फ़ोन 45 W का है और चार्जर 25 W का, बैटरी ख़राब होगी?", "नहीं। बस चार्ज होने में ज़्यादा समय लगेगा।")),
    (("Can I charge my phone with a laptop charger?", "Yes, with a USB-C one from a known brand. It may charge slowly: Samsung’s faster modes need PPS, and OnePlus, realme, OPPO and vivo reach their top speed only on their own charger."),
     ("लैपटॉप के चार्जर से फ़ोन चार्ज कर सकते हैं?", "हाँ, अगर अच्छे ब्रांड का USB-C चार्जर है। रफ़्तार कम हो सकती है: Samsung की तेज़ चार्जिंग के लिए PPS चाहिए, और OnePlus, realme, OPPO व vivo की पूरी रफ़्तार उनके अपने चार्जर से ही मिलती है।")),
    (("The touch screen jumps or lags while charging. Why?", f"Suspect the charger, cable or socket first. {out(GHOST, 'Samsung’s forum team')} says a damaged charger can cause it. Unplug: if touch is normal again, try another charger, then another cable and socket. If every charger does it, go to the service centre."),
     ("चार्जिंग के समय टच अपने आप चलता है या अटकता है, क्यों?", f"पहले चार्जर, केबल और सॉकेट जाँचें। {out(GHOST, 'Samsung की फ़ोरम टीम')} के मुताबिक ख़राब चार्जर से ऐसा हो सकता है। चार्जर निकालें: टच ठीक हो जाए तो दूसरा चार्जर, फिर दूसरी केबल और सॉकेट आज़माएँ। हर चार्जर पर हो तो सर्विस सेंटर जाएँ।")),
    (("I bought a 45 W charger but the phone still charges slowly. Why?", "Check three things: the cable must be rated 5 A, the charger must list PPS for a Samsung, and fast charging must be on in the battery settings. A hot phone, or one above 80%, also slows down by design."),
     ("45 W का चार्जर लिया, फिर भी फ़ोन धीरे चार्ज होता है, क्यों?", "तीन बातें देखें: केबल 5 A की हो, Samsung के लिए चार्जर पर PPS लिखा हो, और बैटरी सेटिंग में fast charging चालू हो। फ़ोन गर्म हो या 80% से ऊपर हो तो भी वह ख़ुद रफ़्तार घटा देता है।")),
    (("The phone gets hot while charging. Is it dangerous?", "Warm is normal. Take the cover off, keep it off the bed and out of the sun, and do not play games on it. If it is too hot to hold, or the back is lifting, unplug it and take it to the service centre."),
     ("चार्ज करते समय फ़ोन गर्म होता है, ख़तरा है?", "हल्का गर्म होना आम है। कवर निकाल दें, बिस्तर और धूप से दूर रखें और उस समय गेम न खेलें। इतना गर्म हो कि पकड़ा न जाए, या पीछे का कवर उठने लगे, तो चार्जर निकालकर सर्विस सेंटर ले जाएँ।")),
)

COLLEGE = (
    (("Will a phone under ₹25,000 last four to six years?", "Check the security-support end month against your own course end date. Nothing Phone (3a) has the longest listed support of these four (about March 2031); the others end in 2028 or 2029. Support is not a promise of hardware life. Budget for a battery replacement if condition and service advice warrant it."),
     ("₹25,000 तक का फ़ोन 4 से 6 साल चलेगा?", "अपने कोर्स के खत्म होने की तारीख़ से सिक्योरिटी अपडेट के आखिरी महीने को मिलाएँ। चारों में Nothing Phone (3a) के अपडेट सबसे लंबे (करीब मार्च 2031 तक) हैं; बाकी के 2028 या 2029 में खत्म होते हैं। अपडेट मिलना फ़ोन के चलने की गारंटी नहीं है। बैटरी की हालत और सर्विस की सलाह के अनुसार बदलने का खर्च रखें।")),
    (("Why do phones start hanging after a year, and how do I avoid it?", "Usually the storage is full or too many apps run in the background. Buy 256 GB if you save lectures, keep about a fifth of the storage empty, delete apps you do not use, and restart once a week."),
     ("एक साल बाद फ़ोन हैंग क्यों होने लगता है? कैसे बचें?", "अक्सर स्टोरेज भर जाती है या बहुत ऐप पीछे चलते रहते हैं। लेक्चर सेव करते हैं तो 256 GB लें, करीब पाँचवाँ हिस्सा खाली रखें, बेकार ऐप हटाएँ और हफ़्ते में एक बार रीस्टार्ट करें।")),
    (("I am scared of the green line on the screen. Which phone is safe?", f"No brand can be called safe. The line is reported on OLED and AMOLED screens, often after an update, and {out(GREEN, 'the exact cause is unclear')}. Of our four picks, the vivo T4x has an LCD screen. If a line appears, do not pay at once: ask the maker’s own service centre about a free replacement and carry the bill."),
     ("स्क्रीन पर ग्रीन लाइन का डर है, कौन सा फ़ोन सुरक्षित है?", f"किसी ब्रांड को पूरी तरह सुरक्षित नहीं कह सकते। यह लाइन OLED और AMOLED स्क्रीन पर, अक्सर अपडेट के बाद, देखी गई है और {out(GREEN, 'इसकी पक्की वजह साफ़ नहीं')}। हमारे चार में vivo T4x की स्क्रीन LCD है। लाइन आ जाए तो तुरंत पैसे न दें: बिल लेकर कंपनी के सर्विस सेंटर में मुफ़्त बदलने के बारे में पूछें।")),
    (("Is there a student discount?", f"Sometimes. {out(STUDENT, 'Samsung India')} offers up to 10% for students of selected institutes, checked with a college email or student ID. Compare that final price with the ordinary sale price; the sale can be lower."),
     ("स्टूडेंट को छूट मिलती है?", f"कभी-कभी। {out(STUDENT, 'Samsung India')} चुने हुए कॉलेजों के छात्रों को 10% तक छूट देता है, जो कॉलेज के ईमेल या ID से जाँची जाती है। उस आख़िरी दाम को सेल के दाम से मिलाएँ; कई बार सेल सस्ती होती है।")),
    (("Should I buy a refurbished phone instead?", "Only with a bill, a warranty of at least six months and a return period. You may get a better camera for the money, but the battery is used and fewer years of updates are left. Check the IMEI on the government’s Sanchar Saathi site before paying."),
     ("क्या पुराना refurbished फ़ोन लेना ठीक है?", "तभी जब बिल, कम से कम छह महीने की वारंटी और वापसी का समय मिले। उतने पैसे में कैमरा बेहतर मिल सकता है, पर बैटरी इस्तेमाल की हुई होगी और अपडेट के साल कम बचेंगे। पैसे देने से पहले सरकार की Sanchar Saathi साइट पर IMEI जाँच लें।")),
)

TITLES = {"tv": ("TV problems people post on forums, answered", "TV फ़ोरम पर लोग जो दिक्कतें पूछते हैं, उनके जवाब"),
          "battery": ("Battery problems people post on forums, answered", "बैटरी की जो दिक्कतें लोग फ़ोरम पर पूछते हैं, उनके जवाब"),
          "charger": ("Charging problems people post on forums, answered", "चार्जिंग की जो दिक्कतें लोग फ़ोरम पर पूछते हैं, उनके जवाब"),
          "college": ("Worries students and parents post on forums, answered", "छात्र और माता-पिता फ़ोरम पर क्या पूछते हैं, उनके जवाब")}
SETS = {"tv": TV, "battery": BATTERY, "charger": CHARGER, "college": COLLEGE}


def forum(topic: str):
    """A builder for query_sections: tap a question, read a short answer."""
    def build(pg):
        n = int(pg.hi)
        items = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in (pair[n] for pair in SETS[topic]))
        note = pg.t("Questions read on public forums on 31 December 2026, in our words. Owners’ posts are their own experience, not a test.",
                    "ये सवाल 31 दिसंबर 2026 को खुले फ़ोरम पर पढ़े गए और हमारे शब्दों में हैं। लोगों की पोस्ट उनका अपना अनुभव है, टेस्ट नहीं।")
        return "cwq-forum", TITLES[topic][n], f'<div class="cwq-ask">{items}</div><p><small>{note}</small></p>'
    return build

"""Question-specific editorial layer for the /answers/ pages.

Each reviewed question gets its own opening, its own sort order (by one
documented manufacturer spec that matters for that question), its own
"what the numbers say" notes computed from the matching records, and its own
short FAQ. Nothing here invents a spec, a test result or a price: computed
lines only restate maker-sourced values already in the catalogue, and the
hand-written copy stays general (how to decide), never phone-specific claims.
"""
from __future__ import annotations
import functools
import json
from pathlib import Path

import html
import re
from urllib.parse import urlencode, urlsplit

_MAKER_HOSTS = {
    "samsung.com", "news.samsung.com", "oneplus.in", "oneplus.com",
    "mi.com", "po.co", "vivo.com", "vivonewsroom.in", "motorola.in",
    "motorola.com", "nothing.tech", "in.nothing.tech", "realme.com",
    "oppo.com", "iqoo.com", "google.com", "store.google.com", "lava.in",
    "lavamobiles.com", "infinixmobility.com", "tecno-mobile.com",
}

def _maker_source(url):
    try:
        parsed = urlsplit(str(url or ""))
        host = (parsed.hostname or "").casefold().removeprefix("www.")
        return parsed.scheme == "https" and any(host == h or host.endswith("." + h) for h in _MAKER_HOSTS)
    except ValueError:
        return False

# metric id -> (spec key, English label, Hindi label, kind)
METRICS = {
    "battery": ("battery_mah_typical", "Battery", "बैटरी", "mAh"),
    "charging": ("wired_charging_max_w", "Wired charging", "वायर्ड चार्जिंग", "W"),
    "refresh": ("display_refresh_max_hz", "Refresh rate", "रिफ्रेश रेट", "Hz"),
    "screen": ("display_inches", "Screen size", "स्क्रीन साइज़", "inch"),
    "panel": ("display_type", "Display type", "डिस्प्ले टाइप", "text"),
    "main_cam": ("rear_main_mp", "Main camera", "मुख्य कैमरा", "MP"),
    "ois": ("ois", "OIS", "OIS", "flag"),
    "front": ("front_mp", "Front camera", "फ्रंट कैमरा", "MP"),
    "chip": ("chipset", "Chipset", "चिपसेट", "text"),
    "security": ("security_support_years", "Security updates", "सिक्योरिटी अपडेट", "years"),
    "ip": ("ip_rating", "IP rating", "IP रेटिंग", "text"),
}

# What each sort means in a sentence ("sorted by ...").
SORT_PHRASE = {
    "battery": ("documented battery capacity (largest first)", "निर्माता की बताई बैटरी क्षमता (बड़ी पहले)"),
    "charging": ("documented wired charging watts (highest first)", "निर्माता के बताए चार्जिंग वॉट (ज़्यादा पहले)"),
    "tier": ("our chip class (stronger first), then refresh rate", "हमारे चिप वर्ग (तेज़ पहले), फिर Hz"),
    "refresh": ("documented refresh rate (highest first)", "निर्माता का बताया रिफ्रेश रेट (ज़्यादा पहले)"),
    "screen_asc": ("screen size (smallest first)", "स्क्रीन साइज़ (छोटी पहले)"),
    "screen": ("screen size (largest first)", "स्क्रीन साइज़ (बड़ी पहले)"),
    "main_cam": ("main camera megapixels (highest first)", "मुख्य कैमरा मेगापिक्सल (ज़्यादा पहले)"),
    "ois": ("OIS on the main camera first", "मुख्य कैमरे में OIS वाले पहले"),
    "security": ("promised years of security updates (longest first)", "वादा किए गए सिक्योरिटी अपडेट के साल (ज़्यादा पहले)"),
    "brand": ("your preferred brands first", "आपकी पसंद के ब्रांड पहले"),
}

def _f(lead_en, lead_hi, sort, cols, notes, faq):
    return dict(lead=(lead_en, lead_hi), sort=sort, cols=cols, notes=notes, faq=faq)

# Keyed by the normalised question (lowercase, alphanumerics and single spaces).
FOCUS = {
 "long software updates phone under 18000 parents ke liye": _f(
  "For a parent who plans to keep the phone for several years, start with the security support that is still left. Then try the call volume, text size and grip. A bigger screen can be easier to read but harder to hold.",
  "मम्मी-पापा के लिए फोन ले रहे हैं तो फोन कई साल सुरक्षित और ठीक चलना चाहिए, क्योंकि वे हर साल फोन नहीं बदलते। इसलिए यहाँ पहले अपडेट का वादा देखा गया है, फिर बैटरी; गेमिंग को छोड़ दिया गया है।",
  ["security", "battery"], ["security", "battery", "screen", "panel"], ["security", "battery", "screen"],
  [("Do security updates matter for a phone that's only used for calls and WhatsApp?",
    "Yes. Patches fix known software vulnerabilities even if you mostly call or message. They don’t stop phishing or fraudulent payment requests. If the phone is used for UPI or banking, check its current patch and the maker’s support policy.",
    "सिर्फ़ कॉल और WhatsApp वाले फोन के लिए सिक्योरिटी अपडेट ज़रूरी हैं?",
    "हाँ। UPI, बैंकिंग और WhatsApp उसी फोन पर चलते हैं, और सिक्योरिटी पैच उन कमज़ोरियों को बंद करते हैं जिनका फायदा धोखेबाज़ उठाते हैं। पैच बंद होने पर फोन चलता रहता है, पर हर साल जोखिम बढ़ता है।"),
   ("Why do some phones here show no update promise?",
    "A dash means the maker source we checked did not state the update promise. It does not mean zero updates. Check the India support page for the exact model before buying.",
    "यहाँ कुछ फोन में अपडेट का वादा क्यों नहीं दिखता?",
    "क्योंकि जिस निर्माता पेज को हमने देखा, उसमें यह नहीं लिखा है। हम अंदाज़ा नहीं लगाते, खाली छोड़ते हैं। खरीदने से पहले दुकान से पूछें या ब्रांड का India support पेज देखें।")]),
 "25000 tak 8gb ram mobile college use": _f(
  "For college, 8 GB of real RAM keeps notes, PDFs, the browser and WhatsApp open together without reloading. Every phone below is matched on 8 GB physical RAM, not 'RAM expansion', and then sorted by battery because a college day is long.",
  "कॉलेज में नोट्स, PDF, ब्राउज़र और WhatsApp एक साथ खुले रहें, इसके लिए 8 GB असली RAM काम आती है। नीचे हर फोन 8 GB फिज़िकल RAM पर मिलाया गया है, 'RAM expansion' पर नहीं, और फिर बैटरी से क्रम में रखा गया है क्योंकि कॉलेज का दिन लंबा होता है।",
  ["battery", "charging"], ["battery", "charging", "refresh", "chip"], ["battery", "charging", "refresh"],
  [("Is '8 GB + 8 GB virtual RAM' the same as 16 GB?",
    "No. Virtual RAM borrows space from storage, which is much slower. Count only the physical RAM printed on the box or the maker's spec page.",
    "क्या '8 GB + 8 GB वर्चुअल RAM' और 16 GB एक ही बात है?",
    "नहीं। वर्चुअल RAM स्टोरेज से जगह उधार लेती है, जो बहुत धीमी होती है। सिर्फ़ बॉक्स या निर्माता पेज पर लिखी फिज़िकल RAM गिनें।"),
   ("Is 128 GB storage enough for college?",
    "For most students, yes, if you keep lecture videos in the cloud. If you shoot a lot of video or keep offline courses, look at the 256 GB variant of the same phone.",
    "कॉलेज के लिए 128 GB स्टोरेज काफ़ी है?",
    "ज़्यादातर स्टूडेंट्स के लिए हाँ, अगर लेक्चर वीडियो क्लाउड पर रखते हैं। बहुत वीडियो बनाते हैं या ऑफ़लाइन कोर्स रखते हैं तो उसी फोन का 256 GB वेरिएंट देखें।")]),
 "camera sabse acha under 30k": _f(
  "Nobody can honestly name the single best camera under ₹30,000 from spec sheets alone. What we can do is show which phones have the hardware that usually helps: OIS on the main camera first, then the sensor's megapixels. Then check real photo samples of the two or three you like.",
  "सिर्फ़ स्पेक शीट देखकर कोई ईमानदारी से ₹30,000 का सबसे अच्छा कैमरा नहीं बता सकता। हम यह दिखा सकते हैं कि किन फोन में वह हार्डवेयर है जो आमतौर पर मदद करता है: पहले मुख्य कैमरे में OIS, फिर सेंसर के मेगापिक्सल। फिर जो दो-तीन पसंद आएँ, उनकी असली फोटो देखें।",
  ["ois", "main_cam"], ["ois", "main_cam", "front", "chip"], ["ois", "main_cam", "front"],
  [("Is a 200 MP camera better than a 50 MP one?",
    "Not by itself. Megapixels mostly decide how big the photo file is. Sensor size, OIS and processing matter more for low light and moving subjects.",
    "क्या 200 MP कैमरा 50 MP से बेहतर है?",
    "अपने आप नहीं। मेगापिक्सल से ज़्यादातर फोटो का साइज़ तय होता है। कम रोशनी और चलती चीज़ों की फोटो में सेंसर का आकार, OIS और प्रोसेसिंग ज़्यादा मायने रखते हैं।"),
   ("What should I check in the shop?",
    "Take a photo indoors under tube light, one of a moving child or pet, and a short video while walking. Compare them on the phone's own screen and on your current phone.",
    "दुकान में क्या जाँचें?",
    "ट्यूबलाइट में अंदर की एक फोटो, किसी चलते बच्चे या पालतू की एक फोटो, और चलते हुए छोटा वीडियो लें। उन्हें उसी फोन और अपने अभी के फोन पर मिलाएँ।")]),
 "40000 tak compact phone mobile daily use": _f(
  "Small phones are rare in India, and most phones here are 6.5 inches or more. So instead of guessing which one 'feels compact', this page simply puts the smallest screens first. Width and weight still matter, so hold it before you buy.",
  "भारत में छोटे फोन कम हैं, और यहाँ ज़्यादातर फोन 6.5 इंच या उससे बड़े हैं। इसलिए कौन-सा फोन 'छोटा लगता है' यह अंदाज़ा लगाने के बजाय यह पेज सबसे छोटी स्क्रीन वाले फोन पहले रखता है। चौड़ाई और वज़न भी मायने रखते हैं, इसलिए खरीदने से पहले हाथ में लेकर देखें।",
  ["screen_asc", "battery"], ["screen", "panel", "battery", "chip"], ["screen_asc", "battery", "panel"],
  [("Does a smaller screen mean a smaller battery?",
    "Often, yes, because there is less room inside. That's why battery is shown right next to screen size here, so you can see the trade-off.",
    "क्या छोटी स्क्रीन का मतलब छोटी बैटरी है?",
    "अक्सर हाँ, क्योंकि अंदर जगह कम होती है। इसीलिए यहाँ स्क्रीन साइज़ के ठीक बगल में बैटरी दिखाई गई है, ताकि आप फ़र्क देख सकें।"),
   ("Is screen size the same as phone size?",
    "No. Two 6.1-inch phones can differ in width, thickness and weight. The screen number is a quick filter, not the final answer.",
    "क्या स्क्रीन साइज़ और फोन का साइज़ एक ही है?",
    "नहीं। दो 6.1 इंच वाले फोन चौड़ाई, मोटाई और वज़न में अलग हो सकते हैं। स्क्रीन का नंबर एक जल्दी वाला फ़िल्टर है, आख़िरी जवाब नहीं।")]),
 "phone with long updates under 40000": _f(
  "If you plan to keep the phone four or five years, the update promise matters more than an extra few MP or Hz. This page sorts by the years of security updates the maker has written down, and shows blanks where the maker hasn't.",
  "अगर फोन चार-पाँच साल चलाना है, तो अपडेट का वादा कुछ ज़्यादा MP या Hz से ज़्यादा मायने रखता है। यह पेज निर्माता के लिखे सिक्योरिटी अपडेट के सालों से क्रम बनाता है, और जहाँ निर्माता ने नहीं लिखा वहाँ खाली दिखाता है।",
  ["security"], ["security", "chip", "battery", "panel"], ["security", "battery"],
  [("If a phone promises 6 years, do I get 6 years from today?",
    "Usually not. The count normally starts from the phone's launch, so a phone launched a year ago has about five years left. Check the launch date before you pay.",
    "अगर फोन 6 साल का वादा करता है, तो क्या आज से 6 साल मिलेंगे?",
    "आमतौर पर नहीं। गिनती अक्सर लॉन्च से शुरू होती है, इसलिए एक साल पुराने फोन में लगभग पाँच साल बचे होते हैं। पैसे देने से पहले लॉन्च की तारीख़ देखें।"),
   ("Are OS upgrades and security updates the same?",
    "No. OS upgrades bring a new Android version; security updates are smaller monthly or quarterly patches. Makers often promise more years of security updates than OS upgrades.",
    "क्या OS अपग्रेड और सिक्योरिटी अपडेट एक ही हैं?",
    "नहीं। OS अपग्रेड नया Android वर्ज़न लाता है; सिक्योरिटी अपडेट छोटे मासिक या तिमाही पैच होते हैं। कंपनियाँ अक्सर OS अपग्रेड से ज़्यादा साल सिक्योरिटी अपडेट का वादा करती हैं।")]),
 "samsung phone under 25000": _f(
  "Samsung's appeal at this price is usually the long update promise and service network, not the fastest chip. This page lists the Samsung phones in our records under ₹25,000 and sorts them by that update promise.",
  "इस दाम पर Samsung की ख़ूबी आमतौर पर लंबे अपडेट का वादा और सर्विस नेटवर्क है, सबसे तेज़ चिप नहीं। यह पेज ₹25,000 से कम के हमारे रिकॉर्ड वाले Samsung फोन दिखाता है और उन्हें इसी अपडेट वादे से क्रम में रखता है।",
  ["security", "battery"], ["security", "chip", "battery", "ois"], ["security", "battery", "ois"],
  [("What's the difference between Galaxy A, M and F phones?",
    "Roughly: A series is sold widely online and in shops, M series mostly on Amazon, F series mostly on Flipkart. Specs can overlap a lot, so compare the actual model, not the letter.",
    "Galaxy A, M और F फोन में क्या फ़र्क है?",
    "मोटे तौर पर: A सीरीज़ ऑनलाइन और दुकानों दोनों में बिकती है, M सीरीज़ ज़्यादातर Amazon पर, F सीरीज़ ज़्यादातर Flipkart पर। स्पेक्स काफ़ी मिलते-जुलते हो सकते हैं, इसलिए अक्षर नहीं, असली मॉडल मिलाएँ।"),
   ("Does the charger come in the box?",
    "With many recent Samsung phones it doesn't. Check the 'in the box' list on the product page and budget for a charger if needed.",
    "क्या बॉक्स में चार्जर आता है?",
    "कई नए Samsung फोन में नहीं आता। प्रोडक्ट पेज पर 'बॉक्स में क्या है' देखें और ज़रूरत हो तो चार्जर का खर्च जोड़ें।")]),
 "samsung only phone under 30000": _f(
  "Only Samsung, up to ₹30,000. Here the camera hardware leads: phones with OIS on the main camera come first, then by megapixels. The update promise is shown alongside so you don't lose sight of it.",
  "सिर्फ़ Samsung, ₹30,000 तक। यहाँ कैमरा हार्डवेयर आगे है: मुख्य कैमरे में OIS वाले फोन पहले, फिर मेगापिक्सल से। अपडेट का वादा साथ में दिखाया गया है ताकि वह भी नज़र में रहे।",
  ["ois", "main_cam"], ["ois", "main_cam", "security", "battery"], ["ois", "security", "battery"],
  [("Is the extra ₹5,000 over a ₹25,000 Samsung worth it?",
    "Sometimes it buys OIS or a better display, sometimes only a newer name. Compare the two specific models side by side on our compare page before deciding.",
    "₹25,000 वाले Samsung से ₹5,000 ज़्यादा देना फ़ायदेमंद है?",
    "कभी इससे OIS या बेहतर डिस्प्ले मिलता है, कभी सिर्फ़ नया नाम। फ़ैसले से पहले दोनों मॉडल हमारे तुलना पेज पर साथ-साथ देखें।"),
   ("Why is my favourite Samsung model missing?",
    "Either its dated price reference is above ₹30,000, or the maker's page didn't give us enough specs to list it. We don't add phones without sources.",
    "मेरा पसंदीदा Samsung मॉडल यहाँ क्यों नहीं है?",
    "या तो उसकी तारीख़ वाली कीमत ₹30,000 से ऊपर है, या निर्माता पेज पर इतनी जानकारी नहीं थी कि उसे जोड़ा जाए। हम बिना स्रोत फोन नहीं जोड़ते।")]),
 "samsung ya oneplus phone under 30000": _f(
  "You're weighing Samsung against OnePlus. Samsung and OnePlus phones are listed first here, and other brands that fit the budget follow for reference. Samsung tends to lead on update years, OnePlus on charging speed. The table lets you check that for each model.",
  "आप Samsung और OnePlus के बीच सोच रहे हैं। यहाँ Samsung और OnePlus फोन पहले हैं, और बजट में आने वाले दूसरे ब्रांड तुलना के लिए बाद में। आमतौर पर Samsung अपडेट के सालों में आगे रहता है, OnePlus चार्जिंग स्पीड में। टेबल में हर मॉडल के लिए यह जाँच सकते हैं।",
  ["brand", "charging"], ["charging", "security", "battery", "chip"], ["charging", "security", "battery"],
  [("Which one has better software?",
    "That is taste. Samsung's One UI has more features; OnePlus's OxygenOS is usually called lighter. Try both in a shop for five minutes before choosing.",
    "किसका सॉफ़्टवेयर बेहतर है?",
    "यह पसंद की बात है। Samsung के One UI में फ़ीचर ज़्यादा हैं; OnePlus का OxygenOS आमतौर पर हल्का कहा जाता है। चुनने से पहले दुकान में दोनों पाँच मिनट चलाकर देखें।"),
   ("Why are other brands listed too?",
    "Only as a reference for what the same budget buys elsewhere. Samsung and OnePlus models always come first.",
    "दूसरे ब्रांड भी क्यों दिखाए गए?",
    "सिर्फ़ यह दिखाने के लिए कि इसी बजट में दूसरी जगह क्या मिलता है। Samsung और OnePlus हमेशा पहले रहते हैं।")]),
 "samsung nahi chahiye phone under 20000": _f(
  "No Samsung, under ₹20,000. With Samsung out, this page puts the biggest documented batteries first. The 'what you give up' line below shows how much the exclusion shrinks your choice.",
  "Samsung नहीं चाहिए, ₹20,000 से कम। Samsung हटाकर यह पेज सबसे बड़ी बताई गई बैटरी वाले फोन पहले रखता है। नीचे 'क्या छूटता है' वाली लाइन बताती है कि Samsung हटाने से विकल्प कितने कम होते हैं।",
  ["battery", "charging"], ["battery", "charging", "refresh", "chip"], ["battery", "charging", "refresh"],
  [("What do I usually lose by skipping Samsung here?",
    "Mostly the longer update promise that Samsung gives some budget phones. Check the 'Security updates' column; blanks mean the maker didn't state it.",
    "यहाँ Samsung छोड़ने से आमतौर पर क्या छूटता है?",
    "ज़्यादातर वह लंबा अपडेट वादा जो Samsung कुछ बजट फोन पर देता है। 'सिक्योरिटी अपडेट' कॉलम देखें; खाली का मतलब निर्माता ने नहीं लिखा।"),
   ("Are these phones sold in shops or only online?",
    "Our records don't track that. Some models are online-only. Search the exact name on the retailer before planning a shop visit.",
    "ये फोन दुकान में मिलते हैं या सिर्फ़ ऑनलाइन?",
    "हमारे रिकॉर्ड यह नहीं बताते। कुछ मॉडल सिर्फ़ ऑनलाइन होते हैं। दुकान जाने से पहले रिटेलर पर सटीक नाम खोजें।")]),
 "redmi nahi chahiye 20k ke andar": _f(
  "No Redmi, under ₹20,000. People who skip Redmi often say they want a cleaner, smoother screen experience, so this page leads with refresh rate and display type instead of battery.",
  "Redmi नहीं चाहिए, ₹20,000 के अंदर। Redmi छोड़ने वाले अक्सर साफ़ और स्मूद स्क्रीन अनुभव चाहते हैं, इसलिए यह पेज बैटरी की जगह रिफ्रेश रेट और डिस्प्ले टाइप से शुरू करता है।",
  ["refresh", "battery"], ["refresh", "panel", "battery", "chip"], ["refresh", "panel", "battery"],
  [("Does excluding Redmi also exclude POCO and Xiaomi?",
    "Not here. This answer removes only the Redmi brand. POCO and Xiaomi are separate brands in our records; skip them yourself if you want.",
    "क्या Redmi हटाने से POCO और Xiaomi भी हट जाते हैं?",
    "यहाँ नहीं। यह जवाब सिर्फ़ Redmi ब्रांड हटाता है। हमारे रिकॉर्ड में POCO और Xiaomi अलग ब्रांड हैं; चाहें तो उन्हें खुद छोड़ दें।"),
   ("Is 120 Hz worth it under ₹20,000?",
    "It makes scrolling look smoother and many phones at this price have it. It can use a little more battery, so check the battery column too.",
    "₹20,000 से कम में 120 Hz फ़ायदेमंद है?",
    "इससे स्क्रॉलिंग ज़्यादा स्मूद लगती है और इस दाम के कई फोन में यह है। यह थोड़ी ज़्यादा बैटरी ले सकता है, इसलिए बैटरी कॉलम भी देखें।")]),
 "ois camera phone under 25000": _f(
  "OIS (optical image stabilisation) physically steadies the camera, which helps with night shots and video while walking. Every phone here has OIS listed on the maker's own page; they are sorted by main-camera megapixels.",
  "OIS (ऑप्टिकल इमेज स्टेबलाइज़ेशन) कैमरे को अंदर से स्थिर रखता है, जिससे रात की फोटो और चलते हुए वीडियो में मदद मिलती है। यहाँ हर फोन के निर्माता पेज पर OIS लिखा है; इन्हें मुख्य कैमरे के मेगापिक्सल से क्रम में रखा गया है।",
  ["main_cam", "battery"], ["main_cam", "ois", "front", "battery"], ["main_cam", "front", "battery"],
  [("Is EIS the same as OIS?",
    "No. EIS is software that crops and steadies the video; OIS moves the lens or sensor. Many phones have EIS only. This list counts OIS only.",
    "क्या EIS और OIS एक ही हैं?",
    "नहीं। EIS सॉफ़्टवेयर है जो वीडियो काटकर स्थिर करता है; OIS लेंस या सेंसर को हिलाता है। कई फोन में सिर्फ़ EIS होता है। इस सूची में सिर्फ़ OIS गिना गया है।"),
   ("Why are so few phones listed?",
    "Because OIS is still uncommon under ₹25,000, and we only count it when the maker states it. A retailer listing alone is not enough.",
    "इतने कम फोन क्यों हैं?",
    "क्योंकि ₹25,000 से कम में OIS अभी कम मिलता है, और हम इसे तभी गिनते हैं जब निर्माता लिखे। सिर्फ़ रिटेलर की लिस्टिंग काफ़ी नहीं।")]),
 "camera mast hona chahiye 20k tak": _f(
  "You want a really good camera and you have up to ₹20,000. At this price, OIS is the biggest hardware jump, so phones that list it come first, then by megapixels. Don't buy on the megapixel number alone.",
  "आपको मस्त कैमरा चाहिए और बजट ₹20,000 तक है। इस दाम पर OIS सबसे बड़ा हार्डवेयर फ़र्क है, इसलिए जिनमें यह लिखा है वे पहले हैं, फिर मेगापिक्सल से। सिर्फ़ मेगापिक्सल देखकर न खरीदें।",
  ["ois", "main_cam"], ["ois", "main_cam", "front", "panel"], ["ois", "main_cam", "front"],
  [("Is the front camera important for video calls?",
    "Yes, if you take a lot of calls or selfies. The front-camera column is shown for that. Megapixels help less than good lighting, though.",
    "वीडियो कॉल के लिए फ्रंट कैमरा ज़रूरी है?",
    "हाँ, अगर आप बहुत कॉल या सेल्फ़ी लेते हैं। इसीलिए फ्रंट कैमरा कॉलम दिया है। हालाँकि अच्छी रोशनी मेगापिक्सल से ज़्यादा मदद करती है।"),
   ("Should I stretch to ₹25,000 for a better camera?",
    "Look at the 'what ₹5,000 more adds' section below. If it adds phones with OIS that aren't here, the stretch may be worth it for you.",
    "बेहतर कैमरे के लिए ₹25,000 तक जाऊँ?",
    "नीचे '₹5,000 ज़्यादा में क्या जुड़ता है' वाला हिस्सा देखें। अगर उसमें ऐसे OIS वाले फोन जुड़ते हैं जो यहाँ नहीं हैं, तो बढ़ाना आपके लिए ठीक हो सकता है।")]),
 "fast charging phone under 20000": _f(
  "Fast charging is easy to compare on paper: the maker's maximum wired watts. This page sorts by that number and shows battery size next to it, because a bigger battery takes longer to fill even at the same watts.",
  "फ़ास्ट चार्जिंग काग़ज़ पर मिलाना आसान है: निर्माता के बताए अधिकतम वायर्ड वॉट। यह पेज इसी नंबर से क्रम बनाता है और बगल में बैटरी साइज़ दिखाता है, क्योंकि बड़ी बैटरी उतने ही वॉट पर भी ज़्यादा समय लेती है।",
  ["charging", "battery"], ["charging", "battery", "chip", "panel"], ["charging", "battery"],
  [("Will any fast charger work?",
    "Not always at full speed. Many brands need their own charger and cable for the top wattage. Check whether the right charger is in the box.",
    "क्या कोई भी फ़ास्ट चार्जर चलेगा?",
    "हमेशा पूरी स्पीड पर नहीं। कई ब्रांड को सबसे ज़्यादा वॉट के लिए अपना चार्जर और केबल चाहिए। देखें कि सही चार्जर बॉक्स में है या नहीं।"),
   ("Does fast charging damage the battery?",
    "Phones manage heat and slow down near full. Avoid charging while gaming in a hot room and the difference is small for most people.",
    "क्या फ़ास्ट चार्जिंग से बैटरी ख़राब होती है?",
    "फोन गर्मी संभालते हैं और भरने के पास स्पीड कम कर देते हैं। गर्म कमरे में गेम खेलते हुए चार्ज करने से बचें; ज़्यादातर लोगों के लिए फ़र्क छोटा है।")]),
 "gaming phone under 30000": _f(
  "For gaming up to ₹30,000, the chipset matters most, but chip names don't sort neatly, so this page groups them into classes of our own, stronger first, with refresh rate and charging beside them. Use the chipset names to look up sustained-performance tests before you buy.",
  "₹30,000 तक गेमिंग के लिए चिपसेट सबसे अहम है, पर चिप के नाम सीधे क्रम में नहीं आते, इसलिए यह पेज डिस्प्ले के रिफ्रेश रेट से, फिर मैचों के बीच जल्दी चार्ज के लिए चार्जिंग स्पीड से शुरू करता है, और बगल में चिपसेट दिखाता है। खरीदने से पहले चिपसेट के नाम से लंबे गेमिंग टेस्ट देखें।",
  ["tier", "refresh"], ["chip", "refresh", "charging", "panel"], ["refresh", "charging", "panel"],
  [("Does a 144 Hz screen mean 144 FPS in games?",
    "No. The game itself decides the frame-rate options a phone gets. The screen only sets the upper limit.",
    "क्या 144 Hz स्क्रीन का मतलब गेम में 144 FPS है?",
    "नहीं। फोन को कौन-से फ्रेम-रेट विकल्प मिलेंगे, यह गेम खुद तय करता है। स्क्रीन सिर्फ़ ऊपरी सीमा तय करती है।"),
   ("What about heating?",
    "Spec sheets can't tell you. Look for a 30-minute gaming test of the exact chipset from an independent reviewer.",
    "गर्म होने का क्या?",
    "स्पेक शीट यह नहीं बता सकती। उसी चिपसेट का किसी स्वतंत्र रिव्यूअर का 30 मिनट का गेमिंग टेस्ट देखें।")]),
 "gaming phone under 20k": _f(
  "Under ₹20,000 the chip decides more than the screen: a 144 Hz panel on a basic 5G chip still plays like a basic phone. So stronger chips come first here, with refresh rate and battery beside them.",
  "₹20,000 से कम में स्क्रीन से ज़्यादा चिप मायने रखती है: साधारण चिप के साथ 144 Hz स्क्रीन भी गेम तेज़ नहीं कर देती। इसलिए यहाँ तेज़ चिप वाले फोन पहले हैं, और साथ में Hz व बैटरी।",
  ["tier", "refresh"], ["refresh", "chip", "battery", "charging"], ["refresh", "battery", "charging"],
  [("Can a ₹20,000 phone run BGMI or Free Fire?",
    "Most can run them; the question is at what settings and for how long before it heats up. Check a long-session test for the chipset.",
    "क्या ₹20,000 का फोन BGMI या Free Fire चला सकता है?",
    "ज़्यादातर चला लेते हैं; सवाल यह है कि किस सेटिंग पर और गर्म होने से पहले कितनी देर। चिपसेट का लंबा टेस्ट देखें।"),
   ("Is more RAM better for gaming?",
    "Up to a point. 6 to 8 GB of physical RAM is enough for most games; the chipset matters more after that.",
    "क्या गेमिंग के लिए ज़्यादा RAM बेहतर है?",
    "एक हद तक। ज़्यादातर गेम के लिए 6 से 8 GB फिज़िकल RAM काफ़ी है; उसके बाद चिपसेट ज़्यादा मायने रखता है।")]),
 "phone for bgmi under 25000": _f(
  "BGMI decides which graphics and frame-rate options each phone gets, and that list changes with game updates, so no spec sheet can promise 90 or 120 FPS. This page puts phones with stronger chips first, shows the refresh rate and battery beside them, and leaves the in-game check to you.",
  "हर फोन को कौन-से ग्राफ़िक्स और फ्रेम-रेट विकल्प मिलेंगे, यह BGMI खुद तय करता है, और गेम अपडेट के साथ यह बदलता है। इसलिए कोई स्पेक शीट 90 या 120 FPS का वादा नहीं कर सकती। यह पेज तेज़ चिप वाले फोन पहले रखता है, साथ में Hz और बैटरी दिखाता है, और गेम के अंदर की जाँच आप पर छोड़ता है।",
  ["tier", "refresh"], ["chip", "refresh", "battery", "charging"], ["refresh", "battery", "charging"],
  [("How do I check the FPS options before buying?",
    "Ask a friend or the shop to open BGMI on the exact model and look at the frame-rate setting. Online videos of the same model and game version also help.",
    "ख़रीदने से पहले FPS विकल्प कैसे जाँचें?",
    "किसी दोस्त या दुकान से उसी मॉडल पर BGMI खोलकर फ्रेम-रेट सेटिंग देखने को कहें। उसी मॉडल और गेम वर्ज़न के ऑनलाइन वीडियो भी मदद करते हैं।"),
   ("Is a cooling fan or case needed?",
    "Not usually. If a phone heats a lot in tests, a lighter graphics setting helps more than an accessory.",
    "क्या कूलिंग फ़ैन या केस चाहिए?",
    "आमतौर पर नहीं। अगर टेस्ट में फोन बहुत गर्म होता है, तो हल्की ग्राफ़िक्स सेटिंग किसी एक्सेसरी से ज़्यादा मदद करती है।")]),
 "120hz amoled phone under 25000": _f(
  "Start with an AMOLED panel rated for at least 120 Hz and an exact India variant with a dated price below ₹25,000. Then compare outdoor readability, charging and battery capacity.",
  "पहले कम से कम 120 Hz वाला AMOLED और ₹25,000 से कम का तारीख़ सहित दर्ज India वेरिएंट देखें। फिर धूप में स्क्रीन, चार्जिंग और बैटरी की तुलना करें।",
  ["battery", "charging"], ["panel", "screen", "refresh", "chip", "battery", "charging"], ["battery", "charging", "screen"],
  [("Is AMOLED better than LCD?",
    "For most people, yes: deeper blacks and better contrast. Good LCDs can be fine, and outdoor brightness varies by model either way.",
    "क्या AMOLED, LCD से बेहतर है?",
    "ज़्यादातर लोगों के लिए हाँ: गहरा काला और बेहतर कंट्रास्ट। अच्छे LCD भी ठीक हो सकते हैं, और धूप में चमक दोनों में मॉडल के हिसाब से बदलती है।"),
   ("What's 'Super AMOLED' or 'pOLED'?",
    "Brand names for the same family of OLED screens. Treat them as AMOLED for this question.",
    "'Super AMOLED' या 'pOLED' क्या है?",
    "एक ही तरह की OLED स्क्रीन के ब्रांड नाम। इस सवाल के लिए इन्हें AMOLED ही मानें।")]),
 "phone for student under 18000": _f(
  "A student phone has to last the day and survive a few years. Battery comes first here, then the update promise. Gaming and camera can come later if the budget allows.",
  "स्टूडेंट का फोन पूरा दिन चले और कुछ साल टिके, यह ज़रूरी है। यहाँ पहले बैटरी, फिर अपडेट का वादा। बजट बचे तो गेमिंग और कैमरा बाद में।",
  ["battery", "security"], ["battery", "security", "charging", "panel"], ["battery", "security", "charging"],
  [("Is a refurbished phone a good idea for a student?",
    "It can be, from a seller with a proper warranty. Check the remaining update years, because older models may already be near the end.",
    "क्या स्टूडेंट के लिए रिफ़र्बिश्ड फोन ठीक है?",
    "हो सकता है, अगर विक्रेता पक्की वारंटी दे। बचे हुए अपडेट साल देखें, क्योंकि पुराने मॉडल पहले से ही आख़िर के पास हो सकते हैं।"),
   ("Do I need 5G?",
    "Nice to have if you'll keep the phone for 3+ years. Check the network column on the full spec page.",
    "क्या 5G चाहिए?",
    "अगर फोन 3 साल से ज़्यादा रखना है तो अच्छा है। पूरे स्पेक पेज पर नेटवर्क देखें।")]),
 "phone for office use under 20000": _f(
  "For office use, the phone has to be trusted by your company's apps and last a full workday of calls and mail. That's why this page sorts by the security-update promise first and battery second.",
  "ऑफ़िस के लिए फोन पर कंपनी के ऐप भरोसा करें और कॉल-मेल वाला पूरा दिन चले, यह ज़रूरी है। इसीलिए यह पेज पहले सिक्योरिटी अपडेट के वादे से और फिर बैटरी से क्रम बनाता है।",
  ["security", "battery"], ["security", "battery", "charging", "chip"], ["security", "battery"],
  [("Why would my company care about my phone's updates?",
    "Many work apps and device policies block phones that stop getting security patches. A longer promise keeps you allowed for longer.",
    "मेरी कंपनी को मेरे फोन के अपडेट से क्या मतलब?",
    "कई ऑफ़िस ऐप और डिवाइस नीतियाँ उन फोन को रोक देती हैं जिनमें सिक्योरिटी पैच आने बंद हो जाते हैं। लंबा वादा मतलब ज़्यादा समय तक इजाज़त।"),
   ("Is dual SIM useful for office?",
    "Yes, if you keep a work number and a personal number. Most phones here support two SIMs; confirm eSIM support separately if you need it.",
    "ऑफ़िस के लिए डुअल सिम काम का है?",
    "हाँ, अगर आप ऑफ़िस और पर्सनल नंबर अलग रखते हैं। यहाँ ज़्यादातर फोन दो सिम लेते हैं; eSIM चाहिए तो अलग से जाँचें।")]),
 "simple phone with good battery for parents": _f(
  "For parents, simple means big readable text, loud calls and a battery that doesn't need charging twice a day. This page has no budget cap, so it lists the biggest documented batteries first and shows screen size next to them.",
  "माता-पिता के लिए सरल का मतलब है बड़े पढ़ने लायक अक्षर, तेज़ आवाज़ वाली कॉल और ऐसी बैटरी जिसे दिन में दो बार चार्ज न करना पड़े। इस पेज पर कोई बजट सीमा नहीं है, इसलिए यह सबसे बड़ी बताई गई बैटरी पहले दिखाता है और बगल में स्क्रीन साइज़।",
  ["battery", "screen"], ["battery", "screen", "panel", "security"], ["battery", "screen", "security"],
  [("How do I make text bigger on their phone?",
    "Android has two settings: font size and display size (under Accessibility or Display). Turn both up a step and check WhatsApp and the dialer.",
    "उनके फोन पर अक्षर बड़े कैसे करें?",
    "Android में दो सेटिंग हैं: फ़ॉन्ट साइज़ और डिस्प्ले साइज़ (Accessibility या Display में)। दोनों को एक कदम बढ़ाएँ और WhatsApp व डायलर में जाँचें।"),
   ("Is a bigger phone always easier for them?",
    "Not always. Big screens are easier to read but heavier to hold. Let them hold it in a shop if you can.",
    "क्या बड़ा फोन उनके लिए हमेशा आसान है?",
    "हमेशा नहीं। बड़ी स्क्रीन पढ़ने में आसान है पर पकड़ने में भारी। हो सके तो दुकान में उन्हें हाथ में लेकर देखने दें।")]),
 "phone with clean ui under 25000": _f(
  "'Clean UI' means fewer pre-installed apps and ads, and no spec sheet measures that. What the sheet can show is how long the maker promises updates, which usually goes hand in hand with better software care. So that's the sort here.",
  "'साफ़ UI' का मतलब है कम पहले से डले ऐप और कम विज्ञापन, और कोई स्पेक शीट इसे नहीं मापती। शीट यह दिखा सकती है कि निर्माता कितने साल अपडेट का वादा करता है, जो आमतौर पर बेहतर सॉफ़्टवेयर देखभाल के साथ चलता है। इसलिए यहाँ यही क्रम है।",
  ["security", "battery"], ["security", "chip", "panel", "battery"], ["security", "panel"],
  [("Can I remove the extra apps?",
    "Most can be uninstalled or disabled from Settings. A few system apps can't. Spend two minutes in the app drawer of a demo phone to see how many there are.",
    "क्या फ़ालतू ऐप हटा सकते हैं?",
    "ज़्यादातर सेटिंग से हटाए या बंद किए जा सकते हैं। कुछ सिस्टम ऐप नहीं हटते। डेमो फोन के ऐप ड्रॉअर में दो मिनट देखें कि कितने हैं।"),
   ("Do ads show up in the system?",
    "On some brands, in some apps, yes, and they can often be turned off in settings. Search '<brand> disable ads' for the exact steps.",
    "क्या सिस्टम में विज्ञापन आते हैं?",
    "कुछ ब्रांड के कुछ ऐप में हाँ, और अक्सर इन्हें सेटिंग से बंद किया जा सकता है। सही तरीके के लिए '<ब्रांड> disable ads' खोजें।")]),
 "phone under 20k camera achha but battery more important": _f(
  "Battery first, but you'd like a decent camera too. So the order here is by battery capacity, and the OIS and main-camera columns sit right next to it, so you can spot a phone that does both.",
  "पहले बैटरी, पर कैमरा भी ठीक चाहिए। इसलिए यहाँ क्रम बैटरी क्षमता से है, और ठीक बगल में OIS और मुख्य कैमरा कॉलम हैं, ताकि दोनों काम करने वाला फोन दिख जाए।",
  ["battery", "ois"], ["battery", "ois", "main_cam", "charging"], ["battery", "ois", "main_cam"],
  [("Does a 6000 mAh phone last twice as long as a 3000 mAh one?",
    "No. Screen, chipset and software change a lot. Capacity is a good first filter, not a promise of hours.",
    "क्या 6000 mAh वाला फोन 3000 mAh से दोगुना चलता है?",
    "नहीं। स्क्रीन, चिपसेट और सॉफ़्टवेयर बहुत फ़र्क डालते हैं। क्षमता पहला अच्छा फ़िल्टर है, घंटों का वादा नहीं।"),
   ("Big battery phones are heavy, right?",
    "Often a bit. If weight matters, check it on the maker's page; we show the battery size so you know what to expect.",
    "बड़ी बैटरी वाले फोन भारी होते हैं न?",
    "अक्सर थोड़े। वज़न मायने रखता है तो निर्माता पेज पर देखें; हम बैटरी साइज़ दिखाते हैं ताकि अंदाज़ा रहे।")]),
 "samsung preferred but battery more important under 25k": _f(
  "You lean towards Samsung, but battery wins if there's a clash. So Samsung phones are listed first, all sorted by battery size, and other brands with bigger batteries follow, so you can see what you'd trade.",
  "आपका झुकाव Samsung की तरफ़ है, पर टकराव हो तो बैटरी जीतेगी। इसलिए Samsung फोन पहले हैं, सब बैटरी साइज़ से क्रम में, और उसके बाद बड़ी बैटरी वाले दूसरे ब्रांड, ताकि दिखे कि आप क्या छोड़ रहे हैं।",
  ["brand", "battery"], ["battery", "charging", "security", "chip"], ["battery", "security"],
  [("Is Samsung's battery life better than its mAh suggests?",
    "We can't say from spec sheets. Compare independent battery tests of the exact two models you're choosing between.",
    "क्या Samsung की बैटरी उसकी mAh से बेहतर चलती है?",
    "स्पेक शीट से यह नहीं कहा जा सकता। जिन दो मॉडल के बीच चुन रहे हैं, उनके स्वतंत्र बैटरी टेस्ट मिलाएँ।"),
   ("Why do non-Samsung phones appear?",
    "Because you said battery matters more. They're shown after Samsung so you can see if the battery gain is worth switching.",
    "Samsung के अलावा फोन क्यों दिख रहे हैं?",
    "क्योंकि आपने कहा बैटरी ज़्यादा ज़रूरी है। ये Samsung के बाद दिखाए गए हैं ताकि आप देख सकें कि बैटरी का फ़ायदा ब्रांड बदलने लायक है या नहीं।")]),
 "5g mobile under 30000": _f(
  "Nearly every phone at this price says 5G now, so the label alone won't help you choose. This page ranks them on eight checked specs, including how many years the maker promises security updates. We read the maker's page first, then sites such as 91mobiles where the maker is silent. A promise we could not find scores zero.",
  "इस budget में लगभग हर फोन 5G है, इसलिए सिर्फ़ 5G लिखा देखकर चुनना ठीक नहीं। यह पेज आठ जाँचे गए specs पर रैंक करता है, जिनमें कंपनी के security updates के साल भी हैं। पहले कंपनी का पेज देखा, और जहाँ वह चुप है वहाँ 91mobiles जैसी साइट। जो वादा कहीं नहीं मिला, उसे शून्य अंक मिलते हैं।",
  ["charging", "security", "battery"], ["security", "chip", "battery", "charging", "panel"], ["security", "battery"],
  [("Will 5G work on Jio and Airtel?",
    "Most recent phones support the main Indian 5G bands, but check the exact India model's band list on the maker's page if you travel or use a smaller operator.",
    "क्या 5G Jio और Airtel पर चलेगा?",
    "Jio और Airtel पर चलना सिर्फ़ 5G label से तय नहीं होता। अपने exact India model के bands को operator की list से मिलाएँ; छोटा operator या अलग शहर हो तो यह check और ज़रूरी है।"),
   ("Does 5G drain the battery faster?",
    "It can, especially in weak-signal areas. You can switch to 4G in settings when you don't need the speed.",
    "क्या 5G से बैटरी जल्दी ख़त्म होती है?",
    "हो सकता है, ख़ासकर कमज़ोर सिग्नल में। जब स्पीड न चाहिए तब सेटिंग से 4G कर सकते हैं।")]),
 "best camera phone under 40000": _f(
  "Up to ₹40,000 you start seeing better sensors and sometimes telephoto lenses. We still can't crown one 'best camera' without our own photo tests, so this page leads with the highest-resolution main sensors, then OIS, with the front camera alongside.",
  "₹40,000 तक बेहतर सेंसर और कभी-कभी टेलीफ़ोटो लेंस दिखने लगते हैं। अपने फोटो टेस्ट के बिना हम फिर भी एक 'सबसे अच्छा कैमरा' नहीं चुन सकते, इसलिए यह पेज सबसे ज़्यादा रिज़ॉल्यूशन वाले मुख्य सेंसर से शुरू करता है, फिर OIS, और साथ में फ्रंट कैमरा।",
  ["main_cam", "ois"], ["main_cam", "ois", "front", "chip"], ["main_cam", "ois", "front"],
  [("Do I need a telephoto lens?",
    "Only if you often zoom, for example at events or for portraits from a distance. For daily photos the main camera matters most.",
    "क्या टेलीफ़ोटो लेंस चाहिए?",
    "तभी, जब आप अक्सर ज़ूम करते हैं, जैसे फ़ंक्शन में या दूर से पोर्ट्रेट। रोज़ की फोटो में मुख्य कैमरा सबसे ज़्यादा मायने रखता है।"),
   ("Are camera scores on other sites reliable?",
    "Each site uses its own method, so scores from different sites can't be added together. Compare sample photos taken in similar light.",
    "दूसरी साइट के कैमरा स्कोर भरोसेमंद हैं?",
    "हर साइट का अपना तरीका है, इसलिए अलग-अलग साइट के स्कोर जोड़े नहीं जा सकते। एक जैसी रोशनी में ली गई फोटो मिलाएँ।")]),
 "samsung phone with good camera and battery": _f(
  "Samsung, with both camera and battery in mind and no budget limit. Phones with OIS are listed first, then by main-camera megapixels, and the battery column helps you find the ones that do both.",
  "Samsung, कैमरा और बैटरी दोनों को ध्यान में रखकर, बिना बजट सीमा के। OIS वाले फोन पहले, फिर मुख्य कैमरे के मेगापिक्सल से, और बैटरी कॉलम से दोनों वाले फोन ढूँढने में मदद मिलती है।",
  ["ois", "battery"], ["ois", "main_cam", "battery", "security"], ["ois", "battery", "main_cam"],
  [("Is the Galaxy S series worth it over the A series for camera?",
    "S-series phones usually have bigger sensors and extra lenses, but cost much more. If you mostly shoot in daylight, an A-series phone with OIS may be enough.",
    "कैमरे के लिए Galaxy S सीरीज़, A सीरीज़ से बेहतर है?",
    "S सीरीज़ में आमतौर पर बड़े सेंसर और ज़्यादा लेंस होते हैं, पर दाम बहुत ज़्यादा। अगर ज़्यादातर दिन की रोशनी में फोटो लेते हैं, तो OIS वाला A सीरीज़ फोन काफ़ी हो सकता है।"),
   ("Why is there no price limit here?",
    "Because the question didn't set one. Use the budget pages if you have a fixed amount.",
    "यहाँ कीमत की सीमा क्यों नहीं है?",
    "क्योंकि सवाल में सीमा नहीं थी। तय बजट है तो बजट वाले पेज देखें।")]),
 "phone under 25000 with amoled ois and 8gb ram": _f(
  "Three hard conditions together: AMOLED screen, OIS camera and 8 GB physical RAM, all under ₹25,000. Very few phones in our records pass all three, so every match is shown with its full sourced specs.",
  "तीन पक्की शर्तें एक साथ: AMOLED स्क्रीन, OIS कैमरा और 8 GB फिज़िकल RAM, सब ₹25,000 से कम में। हमारे रिकॉर्ड में बहुत कम फोन तीनों पूरी करते हैं, इसलिए हर मेल पूरी स्रोत वाली स्पेक्स के साथ दिखाया गया है।",
  ["battery", "main_cam"], ["panel", "ois", "main_cam", "battery"], ["battery", "main_cam", "charging"],
  [("Why so few results?",
    "Each extra must-have cuts the list. If one condition is flexible for you, try the OIS-only or AMOLED-only answers linked from our questions page.",
    "इतने कम नतीजे क्यों?",
    "हर नई ज़रूरी शर्त सूची छोटी करती है। अगर कोई एक शर्त ढीली हो सकती है, तो हमारे सवालों वाले पेज से सिर्फ़ OIS या सिर्फ़ AMOLED वाले जवाब देखें।"),
   ("Is the 8 GB variant always the one in the dated price?",
    "Yes, for this page we only count a phone when the dated price we saw was for an 8 GB RAM variant.",
    "क्या तारीख़ वाली कीमत हमेशा 8 GB वेरिएंट की है?",
    "हाँ, इस पेज के लिए फोन तभी गिना गया जब देखी गई तारीख़ वाली कीमत 8 GB RAM वेरिएंट की थी।")]),
 "best battery phone under 35000": _f(
  "If battery is the one thing you care about, start here: phones up to ₹35,000, biggest documented battery first, with charging watts next to it so you also know how long a refill takes.",
  "अगर आपको सिर्फ़ बैटरी की परवाह है, तो यहीं से शुरू करें: ₹35,000 तक के फोन, सबसे बड़ी बताई गई बैटरी पहले, और बगल में चार्जिंग वॉट ताकि यह भी पता रहे कि दोबारा भरने में कितना समय लगेगा।",
  ["battery", "charging"], ["battery", "charging", "panel", "chip"], ["battery", "charging", "panel"],
  [("Why do some phones show two battery numbers elsewhere?",
    "Makers sometimes quote 'rated' and 'typical' capacity. We show the typical figure from the maker's India page where available.",
    "कहीं-कहीं बैटरी के दो नंबर क्यों दिखते हैं?",
    "निर्माता कभी 'rated' और 'typical' क्षमता दोनों बताते हैं। जहाँ उपलब्ध है, हम निर्माता के India पेज का typical आँकड़ा दिखाते हैं।"),
   ("Can the same phone have a different battery outside India?",
    "Yes, it happens. That's why we prefer the India page; for example Xiaomi notes a different India battery for POCO X7 Pro.",
    "क्या भारत के बाहर उसी फोन की बैटरी अलग हो सकती है?",
    "हाँ, ऐसा होता है। इसीलिए हम India पेज को प्राथमिकता देते हैं; जैसे Xiaomi ने POCO X7 Pro के लिए भारत में अलग बैटरी बताई है।")]),
 "best battery phone under 50000": _f(
  "Up to ₹50,000, big batteries now come with flagship chips too. This page sorts by documented battery capacity and adds the screen type, because a power-hungry high-resolution screen can eat into a big battery.",
  "₹50,000 तक अब बड़ी बैटरी के साथ फ़्लैगशिप चिप भी मिलते हैं। यह पेज बताई गई बैटरी क्षमता से क्रम बनाता है और स्क्रीन टाइप जोड़ता है, क्योंकि ज़्यादा बिजली खाने वाली हाई-रिज़ॉल्यूशन स्क्रीन बड़ी बैटरी भी जल्दी ख़त्म कर सकती है।",
  ["battery", "charging"], ["battery", "panel", "chip", "charging"], ["battery", "charging", "panel"],
  [("Is it worth paying ₹50,000 just for battery?",
    "Usually not. Check the ₹35,000 battery answer first; if the same capacities appear there, the extra money is buying other things.",
    "सिर्फ़ बैटरी के लिए ₹50,000 देना ठीक है?",
    "आमतौर पर नहीं। पहले ₹35,000 वाला बैटरी जवाब देखें; अगर वहाँ भी वैसी ही क्षमता है, तो ज़्यादा पैसा दूसरी चीज़ों के लिए जा रहा है।"),
   ("Do silicon-carbon batteries change anything?",
    "They pack more mAh into the same space. The mAh figure already reflects that, so compare the numbers as shown.",
    "क्या सिलिकॉन-कार्बन बैटरी से कुछ बदलता है?",
    "इनमें उसी जगह में ज़्यादा mAh आ जाता है। mAh का आँकड़ा यह पहले ही दिखाता है, इसलिए नंबर वैसे ही मिलाएँ।")]),
 "galaxy a36 vs galaxy a56": _f(
  "Two Samsung siblings that look alike. The lines below go spec by spec and say where they differ and where they match, and the table puts their maker-sourced values side by side, so you can see whether the A56's extra cost buys something you'll use.",
  "Samsung के दो मिलते-जुलते फोन। नीचे की लाइनें हर स्पेक पर बताती हैं कि कहाँ फ़र्क है और कहाँ दोनों एक जैसे हैं, और टेबल दोनों की निर्माता-स्रोत वाली स्पेक्स साथ रखती है, ताकि आप देख सकें कि A56 का ज़्यादा दाम किसी काम की चीज़ दिलाता है या नहीं।",
  ["battery"], ["chip", "panel", "main_cam", "ois", "battery", "charging", "security"], ["diff"],
  [("Do both get the same number of updates?",
    "Check the 'Security updates' row in the table; both values come straight from Samsung India's pages.",
    "क्या दोनों को उतने ही अपडेट मिलेंगे?",
    "टेबल में 'सिक्योरिटी अपडेट' वाली लाइन देखें; दोनों मान सीधे Samsung India के पेज से हैं।"),
   ("Which should I buy?",
    "If the differences listed don't matter to you, the cheaper one is the sensible pick. If one of them does, that's your answer.",
    "कौन-सा ख़रीदूँ?",
    "अगर बताए गए फ़र्क आपके काम के नहीं, तो सस्ता वाला समझदारी है। अगर उनमें से कोई फ़र्क ज़रूरी है, तो वही आपका जवाब है।")]),
 "ois camera phone under 30000": _f(
  "OIS steadies the main camera, which usually helps most in low light and with moving kids or pets. This page lists phones under ₹30,000 whose maker states OIS on the main camera first, then by megapixels. It's a hardware filter, not proof of the best photos — check real samples of your shortlist.",
  "OIS मुख्य कैमरे को स्थिर रखता है, जिससे कम रोशनी और चलते बच्चों या पालतू की फोटो में सबसे ज़्यादा मदद मिलती है। यह पेज ₹30,000 से कम के वे फोन पहले दिखाता है जिनके निर्माता ने मुख्य कैमरे में OIS बताया है, फिर मेगापिक्सल से। यह हार्डवेयर फ़िल्टर है, सबसे अच्छी फोटो का प्रमाण नहीं — अपनी शॉर्टलिस्ट की असली फोटो देखें।",
  ["ois", "main_cam"], ["ois", "main_cam", "front", "chip"], ["ois", "main_cam"],
  [("Does OIS matter more than megapixels?",
    "For low light and moving subjects, usually yes. OIS reduces blur from shaky hands; extra megapixels mostly make the file bigger. Both are shown so you can weigh them.",
    "क्या OIS मेगापिक्सल से ज़्यादा मायने रखता है?",
    "कम रोशनी और चलती चीज़ों के लिए आमतौर पर हाँ। OIS हाथ हिलने से आने वाला धुंधलापन कम करता है; ज़्यादा मेगापिक्सल से ज़्यादातर फाइल बड़ी होती है। दोनों दिखाए गए हैं ताकि आप तौल सकें।"),
   ("Why does a phone I like show no OIS?",
    "Because the maker's page we checked doesn't list it. We leave it blank instead of guessing; many good cameras use software stabilization instead.",
    "मेरा पसंदीदा फोन OIS क्यों नहीं दिखाता?",
    "क्योंकि जिस निर्माता पेज को हमने देखा उसमें नहीं लिखा। हम अंदाज़ा नहीं लगाते, खाली छोड़ते हैं; कई अच्छे कैमरे सॉफ़्टवेयर स्थिरीकरण इस्तेमाल करते हैं।")]),
 "5000mah battery phone under 20000": _f(
  "Compare India variants with at least 5,000 mAh and a dated retailer price below ₹20,000. Long days away from a charger favour capacity. Short top-ups depend on charging speed and the compatible charger.",
  "कम से कम 5,000 mAh वाले India वेरिएंट की तुलना करें जिनकी दर्ज कीमत ₹20,000 से कम थी। चार्जर से दूर लंबे दिन के लिए क्षमता देखें। छोटे ब्रेक में चार्जिंग के लिए स्पीड और सही चार्जर देखें।",
  ["battery", "charging"], ["battery", "charging", "refresh", "chip"], ["battery", "charging"],
  [("Does a bigger mAh number always mean longer battery life?",
    "No. A 6000 mAh phone with a power-hungry screen can last less than a 5000 mAh one. Capacity is a starting filter; compare measured runtime for the two or three you like.",
    "क्या बड़ा mAh नंबर हमेशा ज़्यादा बैटरी लाइफ़ देता है?",
    "नहीं। ज़्यादा बिजली खाने वाली स्क्रीन वाला 6000 mAh फोन 5000 mAh वाले से कम चल सकता है। क्षमता शुरुआती फ़िल्टर है; जो दो-तीन पसंद आएँ उनका मापा रनटाइम मिलाएँ।"),
   ("Will any USB-C charger give the advertised speed?",
    "Check the manufacturer's supported charging protocol, adapter and cable. A USB-C plug alone does not tell you which charging speed the phone and adapter can negotiate.",
    "क्या किसी भी USB-C चार्जर से पूरी स्पीड मिलेगी?",
    "निर्माता का चार्जिंग प्रोटोकॉल और सुझाए गए अडैप्टर व केबल जाँचें। सिर्फ़ USB-C पोर्ट देखकर चार्जिंग स्पीड तय नहीं की जा सकती।")]),
 "5g mobile under 20000": _f(
  "5G under ₹20,000 is common now, but a 5G label doesn't guarantee speed or coverage at your address. This page lists documented India 5G models by battery, then chipset, and the key check is the supported 5G bands for your operator.",
  "₹20,000 से कम में 5G अब आम है, पर 5G लिखा होना आपके पते पर गति या कवरेज की गारंटी नहीं। यह पेज दस्तावेज़ी भारतीय 5G मॉडल बैटरी, फिर चिपसेट से दिखाता है, और असली जाँच है आपके ऑपरेटर के लिए समर्थित 5G बैंड।",
  ["battery", "chip"], ["battery", "refresh", "chip", "security"], ["battery", "chip"],
  [("Will any 5G phone get 5G everywhere in India?",
    "No. 5G depends on your operator's rollout and the bands the phone supports. Check your operator's 5G bands against the phone's supported bands before buying.",
    "क्या कोई भी 5G फोन भारत में हर जगह 5G देगा?",
    "नहीं। 5G आपके ऑपरेटर की रोलआउट और फोन के समर्थित बैंड पर निर्भर है। खरीदने से पहले अपने ऑपरेटर के 5G बैंड को फोन के बैंड से मिलाएँ।"),
   ("Is a 4G phone still worth buying under ₹20,000?",
    "If your area has weak 5G, a 4G phone can give a better screen or battery for the same price. Decide by what's available where you actually use the phone.",
    "क्या ₹20,000 से कम में 4G फोन अब भी लेना ठीक है?",
    "अगर आपके इलाके में 5G कमज़ोर है, तो उसी दाम में 4G फोन बेहतर स्क्रीन या बैटरी दे सकता है। जहाँ फोन चलाते हैं वहाँ क्या उपलब्ध है, उससे तय करें।")]),
 "5g mobile under 25000": _f(
  "Around ₹25,000, 5G phones add a better chip or display over the ₹20,000 tier. This page lists documented India 5G models by battery, then chipset; the real test is still the 5G bands your operator uses at your address.",
  "₹25,000 के आसपास 5G फोन ₹20,000 वाले से बेहतर चिप या डिस्प्ले जोड़ते हैं। यह पेज दस्तावेज़ी भारतीय 5G मॉडल बैटरी, फिर चिपसेट से दिखाता है; असली परख अब भी आपके पते पर ऑपरेटर के 5G बैंड हैं।",
  ["battery", "chip"], ["battery", "refresh", "chip", "security"], ["battery", "chip"],
  [("What's the real gain going from a ₹20,000 to a ₹25,000 5G phone?",
    "Usually a faster chip, a better panel or more update years, not the 5G itself. Compare the two specific models side by side rather than the price alone.",
    "₹20,000 से ₹25,000 के 5G फोन में असली फ़ायदा क्या है?",
    "आमतौर पर तेज़ चिप, बेहतर पैनल या ज़्यादा अपडेट साल — 5G खुद नहीं। दाम के बजाय दोनों मॉडल साथ-साथ मिलाएँ।"),
   ("Do all these phones support my operator's 5G?",
    "Check each phone's supported 5G bands against your operator's bands. A phone can be '5G' and still miss a band your network relies on locally.",
    "क्या ये सभी फोन मेरे ऑपरेटर का 5G सपोर्ट करते हैं?",
    "हर फोन के समर्थित 5G बैंड को अपने ऑपरेटर के बैंड से मिलाएँ। कोई फोन '5G' होकर भी आपके नेटवर्क का ज़रूरी बैंड छोड़ सकता है।")]),
 "120hz display phone under 20000": _f(
  "A 120 Hz screen makes scrolling and animations look smoother. Under ₹20,000 it's increasingly common, so this page lists phones by documented refresh rate, then panel type (AMOLED vs LCD), because both decide how the screen actually looks.",
  "120 Hz स्क्रीन स्क्रॉल और एनिमेशन को ज़्यादा स्मूद दिखाती है। ₹20,000 से कम में यह अब आम है, इसलिए यह पेज फोन को निर्माता के बताए रिफ्रेश रेट, फिर पैनल टाइप (AMOLED बनाम LCD) से दिखाता है, क्योंकि दोनों तय करते हैं कि स्क्रीन असल में कैसी दिखती है।",
  ["refresh", "panel"], ["refresh", "panel", "screen", "battery"], ["refresh", "panel"],
  [("Is 120 Hz always better than 90 Hz?",
    "It's smoother, but the difference past 90 Hz is small for most people and uses more battery. Many phones let you cap the rate to save power.",
    "क्या 120 Hz हमेशा 90 Hz से बेहतर है?",
    "यह ज़्यादा स्मूद है, पर 90 Hz के बाद का फ़र्क ज़्यादातर लोगों के लिए छोटा है और बैटरी ज़्यादा खाता है। कई फोन में रेट घटाकर बिजली बचाई जा सकती है।"),
   ("AMOLED or LCD at this price?",
    "AMOLED gives deeper blacks and richer colour; a good LCD can be bright and accurate too. The panel-type column shows what each phone actually uses.",
    "इस दाम पर AMOLED या LCD?",
    "AMOLED गहरे काले और चटख रंग देता है; अच्छा LCD भी चमकदार और सटीक हो सकता है। पैनल-टाइप कॉलम दिखाता है कि हर फोन असल में क्या इस्तेमाल करता है।")]),
 "120hz amoled phone under 30000": _f(
  "This page wants both at once: a 120 Hz refresh rate and an AMOLED panel, under ₹30,000. Phones are listed by refresh rate, then panel type, so you can confirm a model truly has both before paying.",
  "यह पेज एक साथ दोनों चाहता है: 120 Hz रिफ्रेश रेट और AMOLED पैनल, ₹30,000 से कम में। फोन रिफ्रेश रेट, फिर पैनल टाइप से दिखाए गए हैं, ताकि पैसे देने से पहले पक्का कर सकें कि मॉडल में सच में दोनों हैं।",
  ["refresh", "panel"], ["refresh", "panel", "battery", "chip"], ["refresh", "panel"],
  [("Does 'AMOLED' always mean 120 Hz too?",
    "No. Some AMOLED phones run at 90 Hz, and some LCD phones reach 120 Hz. Check both the panel-type and refresh-rate columns for the same model.",
    "क्या 'AMOLED' का मतलब 120 Hz भी है?",
    "नहीं। कुछ AMOLED फोन 90 Hz पर चलते हैं, और कुछ LCD फोन 120 Hz तक जाते हैं। एक ही मॉडल के लिए पैनल-टाइप और रिफ्रेश-रेट दोनों कॉलम देखें।"),
   ("Is a 120 Hz AMOLED worth the extra money here?",
    "If you scroll and watch a lot, the smoother, richer screen is noticeable daily. If battery matters more, a 90 Hz AMOLED can last longer for less.",
    "क्या यहाँ 120 Hz AMOLED का ज़्यादा दाम सही है?",
    "अगर बहुत स्क्रॉल और वीडियो देखते हैं, तो स्मूद और चटख स्क्रीन रोज़ महसूस होती है। बैटरी ज़्यादा ज़रूरी हो, तो 90 Hz AMOLED कम दाम में ज़्यादा चल सकता है।")]),
 "gaming phone under 40000": _f(
  "What does ₹30,000 to ₹40,000 add for gaming? In our records, mainly a stronger chip such as the OnePlus 12R's Snapdragon 8 Gen 2. Phones are grouped by chip class here, not by screen Hz. A stronger chip still does not prove 120 FPS in BGMI, so watch a full-length test before paying more.",
  "₹30,000 से ₹40,000 जाने पर गेमिंग में क्या बढ़ता है? हमारे रिकॉर्ड में मुख्य फ़र्क चिप का है, जैसे OnePlus 12R में Snapdragon 8 Gen 2। यहाँ फोन स्क्रीन के Hz से नहीं, चिप के वर्ग से लगे हैं। तेज़ चिप से भी BGMI में 120 FPS पक्का नहीं होता, इसलिए लंबा टेस्ट देखें।",
  ["tier", "refresh"], ["chip", "refresh", "battery", "charging"], ["refresh", "battery"],
  [("Does a 120 Hz screen mean 120 FPS in BGMI?",
    "No. The game, its graphics preset and the phone's thermal limits decide the real frame rate. A 120 Hz panel is necessary for 120 FPS but doesn't guarantee it.",
    "क्या 120 Hz स्क्रीन का मतलब BGMI में 120 FPS है?",
    "नहीं। असली फ्रेम रेट गेम, उसकी ग्राफिक्स सेटिंग और फोन की गर्मी-सीमा तय करते हैं। 120 FPS के लिए 120 Hz पैनल ज़रूरी है पर गारंटी नहीं।"),
   ("Chip or cooling — which matters more for long games?",
    "Both. A strong chip sets the ceiling; cooling decides how long it holds before throttling. Look for a sustained-session test, not just a peak benchmark.",
    "लंबे गेम के लिए चिप या कूलिंग — क्या ज़्यादा ज़रूरी?",
    "दोनों। मज़बूत चिप ऊपरी सीमा तय करता है; कूलिंग तय करती है कि throttle से पहले कितनी देर टिकता है। सिर्फ़ पीक बेंचमार्क नहीं, लंबे सत्र का टेस्ट देखें।")]),
 "phone for bgmi under 30000": _f(
  "For BGMI, do not pick a phone by its 144 Hz sticker. Several 144 Hz phones under ₹30,000 use the basic Dimensity 6300, while phones listed at 120 Hz have far stronger chips. This page puts the stronger chips first. BGMI itself decides which FPS options each model gets, so check its graphics menu.",
  "BGMI के लिए सिर्फ़ 144 Hz देखकर फोन न चुनें। ₹30,000 से कम के कई 144 Hz फोन में साधारण Dimensity 6300 है, जबकि 120 Hz वाले कुछ फोन की चिप कहीं तेज़ है। यहाँ तेज़ चिप वाले फोन पहले हैं। कौन-सा FPS मिलेगा, यह BGMI तय करता है, इसलिए उसका ग्राफ़िक्स मेनू देखें।",
  ["tier", "refresh"], ["chip", "refresh", "battery", "charging"], ["refresh", "battery"],
  [("Which BGMI setting should I check in the shop?",
    "Open BGMI's graphics menu and see the highest FPS option the phone unlocks (Smooth+Extreme, HDR+Ultra, etc.). The unlocked options tell you more than the spec sheet.",
    "दुकान में BGMI की कौन-सी सेटिंग देखूँ?",
    "BGMI का ग्राफिक्स मेनू खोलें और देखें फोन कौन-सा सबसे ऊँचा FPS विकल्प खोलता है (Smooth+Extreme, HDR+Ultra आदि)। खुले विकल्प स्पेक शीट से ज़्यादा बताते हैं।"),
   ("Will the phone heat up during long matches?",
    "Most phones warm up; the question is whether they throttle and drop frames. A sustained 20–30 minute match is the real test, not a two-minute run.",
    "क्या लंबे मैच में फोन गरम होगा?",
    "ज़्यादातर फोन गरम होते हैं; सवाल यह है कि throttle होकर फ्रेम गिराते हैं या नहीं। असली परख 20–30 मिनट का लगातार मैच है, दो मिनट का नहीं।")]),
 "fast charging phone under 25000": _f(
  "Fast charging is about real 0–50% and 0–100% times under the same conditions, not just the advertised watts. This page lists phones under ₹25,000 by documented wired charging watts, then battery — and whether the charger is in the box is worth checking separately.",
  "फ़ास्ट चार्जिंग का मतलब समान परिस्थितियों में असली 0–50% और 0–100% समय है, सिर्फ़ घोषित वॉट नहीं। यह पेज ₹25,000 से कम के फोन निर्माता के बताए वायर्ड चार्जिंग वॉट, फिर बैटरी से दिखाता है — और बॉक्स में चार्जर है या नहीं, यह अलग से जाँचने लायक है।",
  ["charging", "battery"], ["charging", "battery", "refresh", "chip"], ["charging", "battery"],
  [("Do higher watts always mean faster charging?",
    "Not across brands. Charging speed depends on the protocol and battery, so compare measured 0–100% times, not just the watt number.",
    "क्या ज़्यादा वॉट हमेशा तेज़ चार्जिंग है?",
    "अलग ब्रांड में नहीं। चार्जिंग स्पीड प्रोटोकॉल और बैटरी पर निर्भर है, इसलिए सिर्फ़ वॉट नहीं, मापा 0–100% समय मिलाएँ।"),
   ("Is the charger included in the box?",
    "Not always at this price. Check the 'in the box' list on the product page; a compatible charger may be an extra cost.",
    "क्या बॉक्स में चार्जर आता है?",
    "इस दाम पर हमेशा नहीं। प्रोडक्ट पेज पर 'बॉक्स में क्या है' देखें; सही चार्जर अतिरिक्त खर्च हो सकता है।")]),
 "fast charging phone under 30000": _f(
  "Start with the maker's wired charging rating and the India variant's dated price. Compare measured top-up times and check which charger you need before you pay.",
  "निर्माता के बताए वायर्ड चार्जिंग वॉट और India वेरिएंट की दर्ज कीमत से शुरुआत करें। खरीदने से पहले टॉप-अप का मापा समय और सही चार्जर जाँचें।",
  ["charging", "battery"], ["charging", "battery", "refresh", "chip"], ["charging", "battery"],
  [("Does fast charging reduce battery lifespan?",
    "Battery wear depends on heat, charging patterns and the phone's battery management. Follow the maker's recommendations and compare long-term evidence where available.",
    "क्या फ़ास्ट चार्जिंग बैटरी की उम्र घटाती है?",
    "बैटरी की उम्र तापमान, चार्जिंग की आदतों और फ़ोन के बैटरी मैनेजमेंट पर निर्भर है। निर्माता की सलाह और लंबे समय के टेस्ट देखें।"),
   ("Will my old charger charge it fast?",
    "Only if it supports the phone's protocol and watts. A lower-watt or different-protocol charger will charge, just slower.",
    "क्या मेरा पुराना चार्जर इसे तेज़ चार्ज करेगा?",
    "तभी जब वह फोन का प्रोटोकॉल और वॉट सपोर्ट करे। कम वॉट या अलग प्रोटोकॉल वाला चार्जर करेगा, बस धीमा।")]),
 "clean ui phone under 20000": _f(
  "A 'clean' interface is partly taste, so specs can't rank it. What we can show is long software support, which keeps a phone usable and safe for years. This page lists phones under ₹20,000 by promised security-update years; try the software yourself for bloatware and ads.",
  "'साफ़' इंटरफ़ेस कुछ हद तक पसंद की बात है, इसलिए स्पेक इसे रैंक नहीं कर सकते। हम जो दिखा सकते हैं वह है लंबा सॉफ़्टवेयर सपोर्ट, जो फोन को कई साल उपयोगी और सुरक्षित रखता है। यह पेज ₹20,000 से कम के फोन वादा किए सिक्योरिटी-अपडेट सालों से दिखाता है; bloatware और विज्ञापन के लिए सॉफ़्टवेयर खुद चलाकर देखें।",
  ["security"], ["security", "chip", "battery", "panel"], ["security", "battery"],
  [("Can a spec sheet tell me if the UI is clean?",
    "Not really. Pre-installed apps and ads vary by model and region, and change with updates. Spend five minutes in the phone's own software before buying.",
    "क्या स्पेक शीट बता सकती है कि UI साफ़ है?",
    "असल में नहीं। पहले से डले ऐप और विज्ञापन मॉडल और इलाके से बदलते हैं, और अपडेट से भी। खरीदने से पहले फोन के सॉफ़्टवेयर में पाँच मिनट बिताएँ।"),
   ("Why sort by update years for a 'clean UI' question?",
    "Because it's the closest documented, honest measure of software quality. A phone kept patched for years stays clean of security holes even if its look is a matter of taste.",
    "'साफ़ UI' के सवाल पर अपडेट सालों से क्रम क्यों?",
    "क्योंकि यही सॉफ़्टवेयर गुणवत्ता का सबसे करीबी, ईमानदार दस्तावेज़ी माप है। सालों पैच होता फोन सुरक्षा छेदों से साफ़ रहता है, भले दिखावट पसंद की बात हो।")]),
 "phone for office use under 25000": _f(
  "For office use, reliability beats peak speed: long security support, dependable battery and good call handling. This page lists phones under ₹25,000 by update years, then battery; check your company's device or authentication-app policy separately.",
  "ऑफिस के लिए टिकाऊपन पीक स्पीड से आगे है: लंबा सिक्योरिटी सपोर्ट, भरोसेमंद बैटरी और अच्छी कॉल। यह पेज ₹25,000 से कम के फोन अपडेट सालों, फिर बैटरी से दिखाता है; कंपनी की डिवाइस या प्रमाणन-ऐप नीति अलग से जाँचें।",
  ["security", "battery"], ["security", "battery", "chip", "ip"], ["security", "battery"],
  [("What should I check for work apps?",
    "Confirm your company's required authentication or MDM apps run on the phone, and whether a work profile is allowed. Ask IT before buying if you're unsure.",
    "वर्क ऐप के लिए क्या जाँचूँ?",
    "पक्का करें कि कंपनी के ज़रूरी प्रमाणन या MDM ऐप फोन पर चलते हैं, और work profile की अनुमति है या नहीं। संदेह हो तो खरीदने से पहले IT से पूछें।"),
   ("Is an IP rating important for office use?",
    "It helps against spills and dust but isn't essential. The IP column shows what each maker states; treat it as protection under stated conditions, not drop-proofing.",
    "ऑफिस उपयोग के लिए IP रेटिंग ज़रूरी है?",
    "यह गिरे पानी और धूल से मदद करती है पर ज़रूरी नहीं। IP कॉलम दिखाता है हर निर्माता क्या बताता है; इसे बताई परिस्थितियों में सुरक्षा समझें, गिरने से बचाव नहीं।")]),
 "phone for student under 25000": _f(
  "A student's day is long and the phone gets heavy mixed use, so battery and charging lead here, with the screen and update years alongside. This page lists phones under ₹25,000 by battery, then charging; confirm the storage you need for notes, videos and offline files.",
  "स्टूडेंट का दिन लंबा होता है और फोन मिला-जुला भारी इस्तेमाल झेलता है, इसलिए यहाँ बैटरी और चार्जिंग आगे हैं, साथ में स्क्रीन और अपडेट साल। यह पेज ₹25,000 से कम के फोन बैटरी, फिर चार्जिंग से दिखाता है; नोट्स, वीडियो और ऑफ़लाइन फाइलों के लिए ज़रूरी स्टोरेज पक्का करें।",
  ["battery", "charging"], ["battery", "charging", "refresh", "security"], ["battery", "charging"],
  [("How much storage does a student need?",
    "128 GB suits most if you keep lecture videos in the cloud. For lots of offline video or courses, pick the 256 GB variant of the same phone.",
    "स्टूडेंट को कितनी स्टोरेज चाहिए?",
    "अगर लेक्चर वीडियो क्लाउड पर रखते हैं तो 128 GB ज़्यादातर के लिए ठीक है। बहुत ऑफ़लाइन वीडियो या कोर्स हों तो उसी फोन का 256 GB वेरिएंट लें।"),
   ("Is a gaming phone a good student phone?",
    "Only after the essentials — battery, storage, update support. A strong gaming chip is a bonus, not a reason to compromise on a long-day battery.",
    "क्या गेमिंग फोन अच्छा स्टूडेंट फोन है?",
    "ज़रूरी चीज़ों के बाद ही — बैटरी, स्टोरेज, अपडेट सपोर्ट। मज़बूत गेमिंग चिप बोनस है, लंबे दिन की बैटरी से समझौते की वजह नहीं।")]),
}

# 2026-12-01 fourth batch (owner request). Only the maker-stated IP rating and
# battery capacity decide who is listed; drop and scratch protection are
# answered as general advice because makers do not document them in a
# comparable, checkable way.
_IP_FAQ_WATER = (
    "Is an IP68 phone safe to take into the pool or the sea?",
    "Not something to rely on. IP tests use fresh water under the maker's stated depth and time. Chlorine, salt, soap, hot water and steam are not part of the test, and most brands do not cover liquid damage under warranty. Rinse and dry the phone if it gets wet.",
    "क्या IP68 फोन स्विमिंग पूल या समुद्र में ले जा सकते हैं?",
    "इस पर भरोसा न करें। IP टेस्ट साफ़ पानी में, कंपनी की बताई गहराई और समय तक होता है। क्लोरीन, नमक, साबुन, गरम पानी और भाप उस टेस्ट में शामिल नहीं हैं, और ज़्यादातर ब्रांड पानी से हुए नुकसान को वारंटी में कवर नहीं करते। फोन भीग जाए तो साफ़ पानी से धोकर सुखा लें।")
_IP_FAQ_MEANING = (
    "What do IP64, IP68 and IP69 actually mean?",
    "The first digit is dust (6 means dust-tight). The second is water: 4 is splashes from any direction, 7 and 8 are being under water for a set depth and time, and 9 is hot, high-pressure jets. IP68 is the one to look for if the phone might fall into a bucket or a toilet.",
    "IP64, IP68 और IP69 का असल मतलब क्या है?",
    "पहला अंक धूल का है (6 मतलब धूल अंदर नहीं जाती)। दूसरा पानी का: 4 मतलब हर तरफ़ से छींटे, 7 और 8 मतलब तय गहराई और समय तक पानी में डूबा रहना, और 9 मतलब गरम, तेज़ धार वाला पानी। फोन बाल्टी या टॉयलेट में गिर सकता है तो IP68 देखें।")
FOCUS.update({
 "bachon wale ghar ke liye mazboot phone under 25000": _f(
  "With small children around, a phone gets grabbed, dropped, scratched and sometimes dunked. No maker publishes a drop or scratch rating we can check like for like, so this page lists phones on the one protection makers do state, an IP rating of IP64 or higher against dust and water, and puts the biggest battery first. For drops and scratches, a case and a screen guard do more than any spec; the questions below explain what to buy.",
  "छोटे बच्चे हों तो फोन छीना जाता है, गिरता है, उस पर खरोंच आती है और कभी पानी में भी चला जाता है। कोई कंपनी गिरने या खरोंच की ऐसी रेटिंग नहीं देती जिसे हम सब फोन में बराबरी से जाँच सकें। इसलिए यह पेज वही सुरक्षा देखता है जो कंपनी लिखकर देती है: धूल और पानी के लिए IP64 या उससे ऊपर की IP रेटिंग, और सबसे बड़ी बैटरी वाले फोन पहले रखता है। गिरने और खरोंच से बचाने में कवर और स्क्रीन गार्ड किसी भी स्पेक से ज़्यादा काम आते हैं; नीचे के सवालों में बताया है कि क्या लें।",
  ["battery"], ["ip", "battery", "screen", "chip"], ["ip", "battery"],
  [("Which phone survives being dropped by children?",
    "No spec sheet can promise that. Most screens crack when the phone lands on a corner, so a case with raised edges and thick corners helps most. Some makers mention 'MIL-STD-810H' or an 'armour' body; those are the maker's own test claims, not a guarantee, and we do not list phones on them.",
    "बच्चों के बार-बार गिराने से कौन-सा फोन बचेगा?",
    "कोई स्पेक शीट इसका वादा नहीं कर सकती। ज़्यादातर स्क्रीन तब टूटती है जब फोन कोने के बल गिरता है, इसलिए उभरे किनारों और मोटे कोनों वाला कवर सबसे ज़्यादा मदद करता है। कुछ कंपनियाँ 'MIL-STD-810H' या 'आर्मर बॉडी' लिखती हैं; ये कंपनी के अपने टेस्ट के दावे हैं, गारंटी नहीं, और हम इनके आधार पर फोन नहीं चुनते।"),
   ("How do I stop scratches on the screen?",
    "Put on a tempered-glass screen guard on day one; it is cheap and is the part that gets scratched instead of the screen. Toughened cover glass such as Gorilla Glass resists scratches better, but sand and keys can still mark it.",
    "स्क्रीन पर खरोंच कैसे रोकें?",
    "पहले दिन ही टेम्पर्ड-ग्लास स्क्रीन गार्ड लगा दें; यह सस्ता है और खरोंच स्क्रीन की जगह इसी पर आती है। Gorilla Glass जैसे मज़बूत कवर ग्लास पर खरोंच कम आती है, पर रेत और चाबी से फिर भी निशान पड़ सकते हैं।"),
   _IP_FAQ_MEANING,
   ("Is there anything else worth buying?",
    "A screen-damage or accidental-damage plan from the brand or the store can cost less than one screen replacement. Read what it covers and how many claims it allows. Turning on Google Family Link or the phone's kids mode also stops children from buying apps or changing settings.",
    "और क्या लेना फ़ायदेमंद है?",
    "ब्रांड या स्टोर का स्क्रीन-डैमेज या एक्सीडेंटल-डैमेज प्लान एक बार स्क्रीन बदलवाने से सस्ता पड़ सकता है। देखें कि उसमें क्या कवर है और कितनी बार क्लेम कर सकते हैं। Google Family Link या फोन का किड्स मोड चालू करने से बच्चे ऐप ख़रीद या सेटिंग नहीं बदल पाते।")]),
 "paani se bachne wala phone under 30000": _f(
  "If the phone keeps getting splashed, rained on or knocked into water, the rating to check is the IP code the maker states. This page lists phones under ₹30,000 whose maker states IP64 or higher, and shows the exact rating so you can see who goes up to IP68.",
  "अगर फोन पर बार-बार पानी गिरता है, बारिश में भीगता है या पानी में चला जाता है, तो कंपनी की बताई IP रेटिंग देखें। यह पेज ₹30,000 से कम के वे फोन दिखाता है जिनकी कंपनी IP64 या उससे ऊपर लिखती है, और हर फोन की सटीक रेटिंग दिखाता है ताकि दिखे कि कौन IP68 तक जाता है।",
  ["battery"], ["ip", "battery", "chip", "panel"], ["ip", "battery"],
  [_IP_FAQ_MEANING, _IP_FAQ_WATER,
   ("Does the rating last for the life of the phone?",
    "Not necessarily. Seals can wear with age, and a drop or a repair that opens the phone can weaken them. Treat the rating as protection for accidents, not as a reason to use the phone under water.",
    "क्या यह रेटिंग फोन की पूरी उम्र रहती है?",
    "ज़रूरी नहीं। उम्र के साथ सील घिस सकती है, और गिरने या फोन खोलकर हुई मरम्मत से कमज़ोर हो सकती है। रेटिंग को दुर्घटना से बचाव समझें, फोन को पानी में चलाने की वजह नहीं।")]),
 "ip68 phone under 50000": _f(
  "IP68 is the rating that covers a phone falling into a bucket, a sink or a toilet, not just a splash. This page lists phones under ₹50,000 whose maker states IP68 (some also state IP69), with the biggest battery first.",
  "IP68 वह रेटिंग है जो फोन के बाल्टी, सिंक या टॉयलेट में गिरने तक को कवर करती है, सिर्फ़ छींटों को नहीं। यह पेज ₹50,000 से कम के वे फोन दिखाता है जिनकी कंपनी IP68 लिखती है (कुछ IP69 भी), सबसे बड़ी बैटरी वाले पहले।",
  ["battery"], ["ip", "battery", "chip", "panel"], ["ip", "battery"],
  [_IP_FAQ_MEANING, _IP_FAQ_WATER,
   ("Is IP69 better than IP68?",
    "They test different things. IP68 is about staying under water; IP69 is about hot, high-pressure water jets. A phone that states both has been tested for both. One with only IP69 has not necessarily been tested for being under water.",
    "क्या IP69, IP68 से बेहतर है?",
    "दोनों अलग चीज़ें जाँचते हैं। IP68 पानी में डूबे रहने के बारे में है; IP69 गरम, तेज़ धार वाले पानी के बारे में। जिस फोन पर दोनों लिखे हैं, उसकी दोनों जाँच हुई है। सिर्फ़ IP69 वाले फोन की पानी में डुबोने की जाँच ज़रूरी नहीं कि हुई हो।")]),
 "6000mah battery phone under 20000": _f(
  "These phones have a maker-listed battery of at least 6,000 mAh and a saved India price below ₹20,000. Battery capacity helps narrow the list; it does not tell you how many hours a phone lasts or how long a top-up takes.",
  "₹20,000 से कम में अब 6000 mAh या उससे बड़ी बैटरी आम है, और आमतौर पर इससे भारी इस्तेमाल में भी पूरा दिन निकल जाता है। यह पेज हमारे रिकॉर्ड के वे फोन दिखाता है जिनकी कंपनी कम से कम 6000 mAh लिखती है, सबसे बड़ी पहले, और साथ में चार्जिंग स्पीड भी ताकि दिखे कि दोबारा भरने में कितना समय लगेगा।",
  ["battery", "charging"], ["battery", "charging", "screen", "chip"], ["battery", "charging"],
  [("Does a bigger battery always last longer?",
    "Not always. Screen size, refresh rate, the chip and your network signal all change how fast it drains. A 6000 mAh phone with an efficient chip can outlast a bigger one.",
    "क्या बड़ी बैटरी हमेशा ज़्यादा चलती है?",
    "हमेशा नहीं। स्क्रीन का आकार, रिफ्रेश रेट, चिप और नेटवर्क सिग्नल, सब बैटरी ख़र्च बदलते हैं। अच्छी चिप वाला 6000 mAh फोन बड़ी बैटरी वाले से ज़्यादा चल सकता है।"),
   ("Are big-battery phones heavier?",
    "Usually a little. Check the weight on the maker's page if the phone is for someone who holds it for long calls.",
    "क्या बड़ी बैटरी वाले फोन भारी होते हैं?",
    "आमतौर पर थोड़ा। अगर फोन किसी ऐसे के लिए है जो लंबी कॉल पर हाथ में पकड़ते हैं, तो कंपनी के पेज पर वज़न देख लें।")]),
 "7000mah battery phone under 30000": _f(
  "Compare phones with at least 7,000 mAh and a saved India price below ₹30,000. The table puts capacity first and shows the maker’s rated charging power separately. Neither number is a measured runtime or refill time.",
  "7000 mAh और उससे ऊपर बड़ी बैटरी की नई श्रेणी है, और ₹30,000 से कम के कई फोन अब इसे लिखते हैं। यह पेज उन्हें सबसे बड़ी बैटरी से क्रम में दिखाता है, और साथ में चार्जिंग स्पीड भी, क्योंकि बड़ी बैटरी भरने में ज़्यादा समय लेती है। देखें कि इनमें चार्जिंग वॉट कितने अलग हैं।",
  ["battery", "charging"], ["battery", "charging", "screen", "chip"], ["battery", "charging"],
  [("Why is a 7000 mAh phone I know missing?",
    "We only list a phone when its maker's India page states the battery and we have a dated price reference below ₹30,000. Other 7000 mAh phones may exist; they are not in our checked records yet.",
    "मेरा जाना-पहचाना 7000 mAh फोन यहाँ क्यों नहीं है?",
    "हम फोन तभी दिखाते हैं जब कंपनी के India पेज पर बैटरी लिखी हो और ₹30,000 से कम की तारीख़ वाली कीमत हमारे पास हो। 7000 mAh वाले और फोन भी हो सकते हैं; वे अभी हमारे जाँचे रिकॉर्ड में नहीं हैं।"),
   ("Is it safe to charge a big battery overnight?",
    "Follow the phone maker’s charging instructions. Use compatible equipment and charge on a firm, ventilated surface, not under a pillow or blanket.",
    "क्या बड़ी बैटरी रात भर चार्ज करना ठीक है?",
    "फोन भर जाने पर चार्जिंग रोक देता है। फोन के साथ आया या कंपनी का सुझाया चार्जर इस्तेमाल करें, और तकिये के नीचे चार्ज न करें, वहाँ गर्मी बढ़ती है।")]),
})

FAQ_HEADING = ("Questions people ask about this", "इस बारे में लोग ये भी पूछते हैं")
NUMBERS_HEADING = ("What the numbers say", "आँकड़े क्या कहते हैं")
GLANCE_CAPTION = ("All matching phones, sorted by {sort}. Maker-sourced values; a dash means the maker's page we checked doesn't state it.",
                  "सभी मेल खाते फोन, {sort} के क्रम में। मान निर्माता स्रोत से हैं; डैश का मतलब जिस निर्माता पेज को देखा उसमें यह नहीं लिखा।")


def esc(value):
    return html.escape(str(value if value is not None else ""), quote=True)


def focus_for(query_norm):
    return FOCUS.get(query_norm)


def _num(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*", str(value or ""))
    return float(m.group(1)) if m else None


def _flag(value):
    return str(value or "").strip().casefold() in {"yes", "true", "supported"}


@functools.lru_cache(maxsize=1)
def _completeness_reviews():
    path = Path(__file__).resolve().parents[1] / "data" / "phone_spec_completeness_reviews.json"
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("models", {})
    except (OSError, ValueError):
        return {}


def _maker_refresh(card):
    """Refresh rate from a maker page already reviewed for this exact model."""
    entry = _completeness_reviews().get(card.get("model_key") or "") or {}
    if entry.get("source_kind") != "phone_manufacturer" or not _maker_source(entry.get("source_url")):
        return None
    item = (entry.get("fields") or {}).get("comparison_refresh_note") or {}
    match = re.search(r"(\d{2,3})\s*Hz", str(item.get("value") or ""), re.I)
    return float(match.group(1)) if match else None


def metric_value(card, metric, spec):
    key = METRICS[metric][0]
    value = spec(card, key)
    if value is not None:
        return value
    # Cells already checked against the maker's own India page or launch
    # release (fiveg_30000_evidence.VERIFIED_CELLS), so one phone shows the
    # same fact on every answer page.
    from python.fiveg_30000_evidence import VERIFIED_CELLS
    verified = VERIFIED_CELLS.get((card.get("model_key"), metric))
    if verified and metric != "panel":
        return verified[0]
    # Reuse descriptive manufacturer fields only when their source is an
    # approved maker URL; never infer from an unattributed retailer card.
    if metric == "refresh":
        return _maker_refresh(card)
    if metric not in {"battery", "screen"}:
        return None
    fields = card.get("specifications") or {}
    keys = ("battery_and_charging", "battery_capacity_description") if metric == "battery" else ("display_size_description",)
    for fallback_key in keys:
        item = fields.get(fallback_key) or {}
        if not _maker_source(item.get("source_url")):
            continue
        text = str(item.get("value") or "")
        match = (re.search(r"(\d{3,5})\s*mAh", text, re.I)
                 if metric == "battery" else
                 re.search(r"(\d+(?:\.\d+)?)\s*[- ]?(?:inch|inches|\")", text, re.I))
        if match:
            return float(match.group(1))
    return None


def fmt(metric, value, hi=False):
    if value is None:
        return "–"
    kind = METRICS[metric][3]
    if kind == "flag":
        return ("हाँ" if hi else "Yes") if _flag(value) else ("नहीं लिखा" if hi else "Not stated")
    if kind == "text":
        # Same display style as the per-phone spec tables ("2.4GHz" -> "2.4 GHz",
        # "6.79 inch LCD" -> "LCD" in a display-type column, "... Chipset" suffix
        # dropped); the recorded words and numbers stay as they are.
        from python.phone_research_pages import specification_value
        key = METRICS[metric][0]
        text = specification_value(key, {"value": value})
        if key == "display_type":
            lower = text.casefold()
            if "curved" in lower or "two curved edges" in lower:
                return "Curved AMOLED" if "amoled" in lower else "Curved display"
            if "flexible" in lower or "dt-star" in lower:
                return "Flexible AMOLED" if "amoled" in lower else "Flexible display"
            if "lcd" in lower:
                return "LCD"
            if "amoled" in lower:
                return "AMOLED"
        if key == "chipset":
            text = re.sub(r"\s+Mobile Platform\b", "", text, flags=re.I).strip()
        if key == "chipset" and re.search(r"ghz", text, re.I) and not re.search(
                r"snapdragon|exynos|dimensity|helio|bionic|tensor|mediatek|unisoc|\bA\d{2}\b", text, re.I):
            # Some maker pages give only CPU clock speeds; don't present them as a chip name.
            return f"CPU क्लॉक {text} (चिप का नाम दर्ज नहीं)" if hi else f"CPU clock {text} (chip name not stated)"
        return text
    n = _num(value)
    if n is None:
        return str(value)
    shown = f"{n:g}"
    if kind == "years":
        return f"{shown} साल" if hi else f"{shown} years"
    return f"{shown} {kind}"


# Our grouping of chips for gaming pages. It is not a benchmark or an FPS claim.
# A chip that is not listed here sorts last rather than being guessed.
CHIP_CLASSES = (
    (r"8 gen 2|8s gen [34]|8 gen 3|8 elite", 7),
    (r"\b84[05]0", 6),
    (r"\b8[23]\d0\b", 5),
    (r"\b7500|(?<!\d)7 gen 4", 4),
    (r"\b7400|7s gen 3|tensor g2", 3),
    (r"\b7[23]00|6 gen 4", 2),
    (r"\b7100|6 gen 3|exynos 1330", 1),
    (r"\b63[06]0", 0),
)


def chip_class(chip):
    text = str(chip or "").casefold()
    return next((rank for pattern, rank in CHIP_CLASSES if re.search(pattern, text)), None)


def sort_rows(rows, sort, spec, model_title, preferred_brands=()):
    """Order rows by documented values for this question. Missing values go last."""
    brands = {b.casefold() for b in preferred_brands}

    def key(card):
        parts = []
        for metric in sort:
            if metric == "brand":
                parts.append(0 if str(card.get("brand", "")).casefold() in brands else 1)
                continue
            if metric == "tier":
                rank = chip_class(metric_value(card, "chip", spec))
                parts.append(float("inf") if rank is None else -rank)
                continue
            asc = metric.endswith("_asc")
            name = metric.removesuffix("_asc")
            value = metric_value(card, name, spec)
            if METRICS[name][3] == "flag":
                parts.append(0 if _flag(value) else 1)
                continue
            n = _num(value)
            if n is None:
                parts.append(float("inf"))
            else:
                parts.append(n if asc else -n)
        parts.append(model_title(card).casefold())
        return tuple(parts)

    return sorted(rows, key=key)


def sort_phrase(sort, hi=False):
    first = sort[0]
    if first == "brand" and len(sort) > 1:
        tail = SORT_PHRASE.get(sort[1], SORT_PHRASE["battery"])[int(hi)]
        return SORT_PHRASE["brand"][int(hi)] + (", फिर " if hi else ", then ") + tail
    return SORT_PHRASE.get(first, SORT_PHRASE["battery"])[int(hi)]


def glance_table(rows, cols, spec, model_title, link_for, sort, hi=False, limit=15, max_cols=3, name_for=None, format_cell=fmt):
    # Keep the default overview narrow enough to read on a phone. Specialist
    # pages may opt into a wider, still horizontal comparison table.
    cols = list(cols)[:max_cols]
    from python.phone_research_pages import clean_title
    raw_name_for = name_for or model_title
    name_for = lambda card: clean_title(raw_name_for(card))
    head = "".join(f"<th scope=\"col\">{esc(METRICS[c][2] if hi else METRICS[c][1])}</th>" for c in cols)
    # Memory variants of one phone share these maker specs, so the table
    # shows each phone once (the first in sort order) instead of twin rows.
    seen, unique = set(), []
    for card in rows:
        shown = name_for(card).casefold()
        if shown not in seen:
            seen.add(shown)
            unique.append(card)
    rows = unique
    body = []
    for card in rows[:limit]:
        name = name_for(card)
        url = link_for(card)
        cell_url = url or ('/?' + urlencode({'q': name}) + '#mobileResearchSearch')
        cell = f'<a href="{esc(cell_url)}">{esc(name)}</a>'
        if card.get("_above_cap"):
            cell += (f'<br><small>13 दिसंबर को ₹{card["_above_cap"]:,}: इस बजट से ऊपर</small>' if hi
                     else f'<br><small>₹{card["_above_cap"]:,} on 13 Dec: above this budget</small>')
        tds = "".join(f"<td>{esc(format_cell(c, metric_value(card, c, spec), hi))}</td>" for c in cols)
        body.append(f"<tr><th scope=\"row\">{cell}</th>{tds}</tr>")
    more = ""
    if len(rows) > limit:
        more = (f"<p>{len(rows) - limit} और फोन भी शर्तें पूरी करते हैं; पूरी सूची सवालों की कवरेज पेज पर है।</p>" if hi
                else f"<p>{len(rows) - limit} more phones also match; they are counted on the question coverage page.</p>")
    caption = GLANCE_CAPTION[int(hi)].format(sort=sort_phrase(sort, hi))
    if len(rows) == 2 and "diff" in sort:
        caption = ("दोनों फोन साथ-साथ। मान निर्माता स्रोत से हैं।" if hi else "Both phones side by side. Maker-sourced values.")
    return ('<div class="table-wrap"><table class="answer-glance"><caption>' + esc(caption) + "</caption><thead><tr>"
            + ("<th scope=\"col\">फोन</th>" if hi else "<th scope=\"col\">Phone</th>")
            + head + "</tr></thead><tbody>" + "".join(body) + "</tbody></table></div>" + more)


SUPERLATIVE = {
    "battery": ("Largest battery", "सबसे बड़ी बैटरी"),
    "charging": ("Fastest wired charging", "सबसे तेज़ वायर्ड चार्जिंग"),
    "refresh": ("Highest refresh rate", "सबसे ज़्यादा रिफ्रेश रेट"),
    "screen": ("Largest screen", "सबसे बड़ी स्क्रीन"),
    "main_cam": ("Highest-resolution main camera", "सबसे ज़्यादा मेगापिक्सल वाला मुख्य कैमरा"),
    "front": ("Highest-resolution front camera", "सबसे ज़्यादा मेगापिक्सल वाला फ्रंट कैमरा"),
    "security": ("Longest security-update promise", "सबसे लंबा सिक्योरिटी अपडेट वादा"),
}


def _norm_name(text):
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").casefold()).strip()


def dedupe_rows(rows, spec, model_title):
    """Hide listing duplicates of one phone (suffix or colour-name records).

    Two rows count as the same phone only when the brand matches, every
    documented metric value is identical, and one name is the other plus extra
    trailing words (e.g. "P4R 5G" / "P4R 5G Smartphone", "T4x" / "T4x 5G") or
    the two differ only in a final colour word. The data records themselves
    are untouched; this only avoids listing one phone twice on a page.
    """
    kept = []
    for card in rows:
        sig = tuple(str(metric_value(card, m, spec)) for m in METRICS if m != "chip")
        chip = _norm_name(metric_value(card, "chip", spec))
        name = _norm_name(card.get("model"))
        dup = None
        for i, other in enumerate(kept):
            if str(other.get("brand", "")).casefold() != str(card.get("brand", "")).casefold():
                continue
            if tuple(str(metric_value(other, m, spec)) for m in METRICS if m != "chip") != sig:
                continue
            ochip = _norm_name(metric_value(other, "chip", spec))
            if not (ochip.startswith(chip) or chip.startswith(ochip)):
                continue
            oname = _norm_name(other.get("model"))
            a, b = sorted((name, oname), key=len)
            same_stem = a.rsplit(" ", 1)[0] == b.rsplit(" ", 1)[0] and " " in a and " " in b
            if b.startswith(a + " ") or same_stem:
                dup = i
                break
        if dup is None:
            kept.append(card)
            continue
        other = kept[dup]
        better = (card.get("status") == "OFFICIAL_VERIFIED" and other.get("status") != "OFFICIAL_VERIFIED") or (
            card.get("status") == other.get("status") and len(_norm_name(card.get("model"))) < len(_norm_name(other.get("model"))))
        if better:
            kept[dup] = card
    return kept


def number_notes(rows, notes, spec, model_title, hi=False, *, remaining=False):
    n = len(rows)
    out = []
    if not rows:
        return out
    for metric in notes:
        if metric == "diff":
            continue
        asc = metric.endswith("_asc")
        name = metric.removesuffix("_asc")
        key_label = METRICS[name][2] if hi else METRICS[name][1]
        values = [(c, metric_value(c, name, spec)) for c in rows]
        known = [(c, v) for c, v in values if v is not None]
        kind = METRICS[name][3]
        if kind == "flag":
            k = sum(1 for _, v in known if _flag(v))
            out.append(f"{n} में से {k} फोन के निर्माता पेज पर मुख्य कैमरे में OIS लिखा है।" if hi
                       else f"{k} of {n} phones have OIS listed for the main camera on the maker's page.")
            continue
        if kind == "text":
            if name == "ip":
                top = sum(1 for _, v in known if re.search(r"IP6[89]", str(v)))
                mid = sum(1 for _, v in known if re.search(r"IP6[4-7]", str(v)) and not re.search(r"IP6[89]", str(v)))
                parts = [(top, "IP68/IP69 तक", "go up to IP68/IP69"), (mid, "IP64–IP67", "are IP64–IP67"),
                         (n - len(known), "में रेटिंग नहीं लिखी", "have no rating stated")]
                parts = [(k, h, e) for k, h, e in parts if k]
                if parts:
                    out.append(("IP रेटिंग: " + ", ".join(f"{k} फोन {h}" for k, h, _ in parts) + "।") if hi
                               else ("IP ratings: " + ", ".join(f"{k} {e}" for k, _, e in parts) + "."))
                continue
            if name == "panel":
                oled = sum(1 for _, v in known if "oled" in str(v).casefold())
                lcd = sum(1 for _, v in known if "lcd" in str(v).casefold())
                out.append(f"स्क्रीन: {oled} फोन OLED/AMOLED, {lcd} फोन LCD, {n - len(known)} में टाइप नहीं लिखा।" if hi
                           else f"Screens: {oled} OLED/AMOLED, {lcd} LCD, {n - len(known)} with no type stated.")
            continue
        nums = [(c, _num(v)) for c, v in known if _num(v) is not None]
        if not nums:
            out.append(f"किसी भी फोन के निर्माता पेज पर {key_label} नहीं लिखा मिला।" if hi
                       else f"None of these phones has {key_label.lower()} stated on the maker page we checked.")
            continue
        pick = min(nums, key=lambda x: x[1]) if asc else max(nums, key=lambda x: x[1])
        low = min(x[1] for x in nums)
        high = max(x[1] for x in nums)
        val = fmt(name, pick[1], hi)
        if asc:
            line = (f"सबसे छोटी स्क्रीन: {model_title(pick[0])} ({val})। यहाँ स्क्रीन {low:g} से {high:g} इंच तक है।" if hi
                    else f"Smallest screen here: {model_title(pick[0])} at {val}. Screens range from {low:g} to {high:g} inches.")
        else:
            span = f"{fmt(name, low, hi)} – {fmt(name, high, hi)}"
            sup = SUPERLATIVE.get(name, (f"Highest {key_label.lower()}", f"सबसे ज़्यादा {key_label}"))[int(hi)]
            line = (f"{sup}: {model_title(pick[0])} ({val})। इन फोन में दायरा {span}।" if hi
                    else f"{sup}: {model_title(pick[0])} at {val}. Range across these phones: {span}.")
        missing = n - len(nums)
        if missing and remaining:
            line += (f" बाकी {missing} {'फ़ोन' if missing == 1 else 'फ़ोनों'} में यह जानकारी निर्माता पेज पर दर्ज नहीं मिली।" if hi
                     else f" The remaining {missing} {'phone has' if missing == 1 else 'phones have'} no maker-stated figure.")
        elif missing:
            line += (f" {missing} फोन में यह जानकारी निर्माता पेज पर नहीं मिली।" if hi
                     else f" {missing} {'phone has' if missing == 1 else 'phones have'} no maker-stated figure.")
        out.append(line)
    return out


def diff_notes(rows, cols, spec, model_title, hi=False):
    if len(rows) != 2:
        return []
    a, b = rows
    out = []
    for c in cols:
        va, vb = metric_value(a, c, spec), metric_value(b, c, spec)
        if va is None or vb is None:
            continue
        if str(va).strip().casefold() == str(vb).strip().casefold():
            out.append(f"{METRICS[c][2]}: दोनों में एक जैसा ({fmt(c, va, hi)})।" if hi
                       else f"{METRICS[c][1]}: the same on both ({fmt(c, va, hi)}).")
        else:
            out.append(f"{METRICS[c][2]}: {model_title(a)} में {fmt(c, va, hi)}, {model_title(b)} में {fmt(c, vb, hi)}।" if hi
                       else f"{METRICS[c][1]}: {fmt(c, va, hi)} on the {model_title(a)} vs {fmt(c, vb, hi)} on the {model_title(b)}.")
    # Differences first, sameness after.
    return sorted(out, key=lambda s: ("एक जैसा" in s) or ("the same" in s))


def faq_html(focus, hi=False):
    items = "".join(
        f"<details><summary>{esc(q_hi if hi else q_en)}</summary><p>{esc(a_hi if hi else a_en)}</p></details>"
        for q_en, a_en, q_hi, a_hi in focus["faq"])
    return f'<section class="answer-faq"><h2>{esc(FAQ_HEADING[int(hi)])}</h2>{items}</section>'

"""/guides/smartphone-buying-guide/: a step-by-step guide with a working phone checker.

The guide explains each spec in plain words with simple 'good for most people'
levels, then applies the same checks to real phones from the site's feeds
(data/phone_chooser.json). Recorded facts only: an unrecorded fact is shown
as "not recorded", never guessed, and results are filters, not a ranking.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from python.phone_chooser import publish_chooser_data
from python.phone_spec_glossary import guide_markup

SITE = "https://coupon-world.in"
ROUTE = "/guides/smartphone-buying-guide/"
UPDATED = "2026-12-08"

# The checks the guide teaches; the browser checker (assets/cw-phone-chooser.js) uses the same ids.
CHECKS = [
    ("five_g", "5G", "Supports 5G"),
    ("amoled", "AMOLED/OLED", "AMOLED or OLED screen"),
    ("hz120", "120 Hz", "Screen refresh 120 Hz or more"),
    ("battery", "5,000 mAh+", "Battery 5,000 mAh or more"),
    ("charging", "33 W+", "Charging 33 W or faster"),
    ("ois", "OIS", "OIS on the main camera"),
    ("ip", "IP rating", "Dust/water rating IP54 or better"),
    ("updates", "4+ yrs updates", "4 or more years of security updates"),
]
EXAMPLES = (
    ("Redmi 13 5G", "/products/redmi-13-5g-hawaiian-blue-8gb-ram-128gb-storage-b0f1n8b7z4/"),
    ("Redmi Note 13 5G", "/products/redmi-note-13-5g-69/"),
    ("Redmi Note 15 5G", "/products/redmi-note-15-5g-glacier-blue-8gb-ram-128gb-storage-b0g5g7lcjq/"),
    ("Samsung Galaxy M16 5G", "/products/samsung-galaxy-m16-5g-38/"),
    ("Samsung Galaxy A56 5G", None),
    ("Apple iPhone 17e", "/products/apple-iphone-17e-256-gb-black-15-40-cm-6-1-super-retina-xdr-display-a1-b0gqvl6stn/"),
)
SPEC_TABLE = [
    ("Processor (chipset)", "The phone's brain. It decides how fast apps open and how well games run.",
     "A recent mid-range chip (for example Dimensity 7000-series or Snapdragon 6/7-series) for daily use",
     "Gaming: a higher-tier chip plus good cooling", "A very old or unnamed chip on the spec sheet"),
    ("RAM (physical)", "Short-term memory for open apps. 'Virtual RAM' borrows storage and is much slower.",
     "6 GB; 8 GB if you keep many apps open", "Heavy gaming or multitasking: 8–12 GB",
     "4 GB or less on a new phone; ads that add virtual RAM to the headline number"),
    ("Storage", "Space for apps, photos, videos and WhatsApp media.",
     "128 GB", "Lots of photos/video: 256 GB, or check for a microSD slot", "64 GB on a new phone"),
    ("Display type", "AMOLED/OLED shows deeper blacks and is easier to read outdoors than LCD.",
     "AMOLED or OLED", "Movies and outdoor use: higher peak brightness (nits)", "LCD in a phone above ₹20,000"),
    ("Refresh rate", "How many times per second the screen updates. Higher feels smoother when you scroll.",
     "90–120 Hz", "Gaming: 120–144 Hz", "60 Hz on a new phone"),
    ("Battery", "Capacity in mAh. Real battery life also depends on the chip, screen and software.",
     "5,000 mAh or more for Android", "Heavy use: 6,000 mAh+", "Below 4,500 mAh on an Android phone"),
    ("Charging", "Wired charging speed in watts (W). Check whether a charger is in the box.",
     "33 W or more", "Little time to charge: 45 W+", "Charger not included and no fast charging"),
    ("Main camera", "Megapixels alone don't decide photo quality. OIS (optical image stabilisation) keeps night photos and video steadier.",
     "OIS on the main camera", "Zoom photos: a real telephoto lens; group shots: an ultrawide", "A big MP number with no OIS and only 'depth' or 'macro' extra cameras"),
    ("5G and network", "In India, Jio 5G uses bands n28, n78 and n258; Airtel 5G uses n78 among others.",
     "5G with bands n28 and n78", "Check your operator's bands on the maker's page", "5G phone without n78"),
    ("Software updates", "How long the maker promises Android and security updates. Longer means safer for longer.",
     "4 years of security updates", "Keeping the phone 4–5+ years: 6–7 years", "No published update promise"),
    ("Water and dust (IP)", "IP54 covers splashes; IP67/IP68 describe immersion under specific test conditions.",
     "IP54 or better", "If immersion matters, check the maker’s exact test conditions", "No IP rating at all on a costly phone"),
]
USES = [
    ("Everyday use (calls, UPI, WhatsApp, YouTube)", "Battery, 6 GB RAM, 128 GB storage, updates", "everyday"),
    ("Camera", "OIS on the main camera, AMOLED screen, ultrawide", "camera"),
    ("Gaming", "Higher-tier chip, 120 Hz+, 8 GB RAM, fast charging", "gaming"),
    ("Long battery life", "5,000 mAh+ (6,000+ for heavy use), 33 W+ charging", "battery"),
    ("Keep it 4–5 years", "4+ years of security updates, IP rating, 8 GB RAM, 256 GB", "longterm"),
]
CHECKLIST = [
    "Exact variant: colour, RAM and storage match what you chose",
    "Physical RAM (not 'virtual RAM') and storage on the listing",
    "5G bands include n28 and n78 (for Jio/Airtel)",
    "Charger in the box, or the price of a compatible charger",
    "Update promise on the maker's website",
    "Warranty: brand warranty, not only seller warranty",
    "Return or replacement window and who handles it",
    "Seller rating and that it ships from a known store",
    "Today's final price after bank offers and exchange",
    "Nearest service centre for the brand in your city",
]
FAQ = [
    ("How much RAM is enough in 2026?", "For most people 6 GB of physical RAM is enough; choose 8 GB if you keep many apps open or play games. Ignore 'virtual RAM' in the headline: it uses storage and is much slower."),
    ("Is 128 GB storage enough?", "128 GB is fine for most buyers. If you shoot a lot of video or keep years of WhatsApp media, choose 256 GB or a phone with a microSD slot."),
    ("Is more megapixels a better camera?", "No. Processing, sensor size and OIS matter more. A 50 MP main camera with OIS is usually more useful than a 108 MP camera without it."),
    ("Which 5G bands do I need in India?", "Jio 5G uses n28, n78 and n258, and Airtel 5G uses n78 among other bands, so look for n28 and n78 on the maker's specification page."),
    ("How long should a phone get updates?", "Look for at least 4 years of security updates. Some makers now promise 6–7 years; the promise is on the maker's website, not always on the box."),
    ("Does a 5,000 mAh battery always last a day?", "Usually on Android, but real battery life depends on the chip, screen, network and how you use the phone. Treat mAh as a starting point."),
]
SOURCES = [
    ("Jio: bands on which Jio 5G is available (n28, n78, n258)", "https://www.jio.com/help/faq/mobile/jio-true-5g/about-5g/what-are-the-bands-on-which-jio-5g-is-available.html"),
    ("Business Insider India: 5G bands used by Airtel and Jio", "https://www.businessinsider.in/business/telecom/news/these-are-the-5g-bands-supported-by-airtel-and-jio/articleshow/94814497.cms"),
    ("Coupon World: how we collect and check specifications", "/seo/phone-research-evidence-method.html"),
]

HI_ROUTE = "/hi/guides/smartphone-buying-guide/"
VIDEO = ("/assets/phone-videos/phone-guide-needs.mp4", "/assets/phone-videos/phone-guide-needs.webp")

# Hindi version: same structure and same facts, in the order of the English lists above.
HI_CHECKS = {
    "five_g": ("5G", "5G सपोर्ट"),
    "amoled": ("AMOLED/OLED", "AMOLED या OLED स्क्रीन"),
    "hz120": ("120 Hz", "स्क्रीन रिफ्रेश 120 Hz या ज़्यादा"),
    "battery": ("5,000 mAh+", "बैटरी 5,000 mAh या ज़्यादा"),
    "charging": ("33 W+", "चार्जिंग 33 W या तेज़"),
    "ois": ("OIS", "मेन कैमरे में OIS"),
    "ip": ("IP रेटिंग", "धूल/पानी से बचाव IP54 या बेहतर"),
    "updates": ("4+ साल अपडेट", "4 या ज़्यादा साल के सिक्योरिटी अपडेट"),
}
HI_SPEC_TABLE = [
    ("प्रोसेसर (चिपसेट)", "फोन का दिमाग़। ऐप कितनी जल्दी खुलेंगे और गेम कैसे चलेंगे, यही तय करता है।",
     "रोज़ के काम के लिए नया मिड-रेंज चिप (जैसे Dimensity 7000-सीरीज़ या Snapdragon 6/7-सीरीज़)",
     "गेमिंग: ऊँचे दर्जे का चिप और अच्छी कूलिंग", "स्पेसिफिकेशन में बहुत पुराना या बिना नाम का चिप"),
    ("RAM (असली/फिज़िकल)", "खुले ऐप्स की तुरंत वाली मेमोरी। 'वर्चुअल RAM' स्टोरेज से उधार लेती है और काफ़ी धीमी होती है।",
     "6 GB; बहुत सारे ऐप खुले रखते हैं तो 8 GB", "भारी गेमिंग या मल्टीटास्किंग: 8–12 GB",
     "नए फोन में 4 GB या कम; विज्ञापन जो वर्चुअल RAM जोड़कर बड़ा नंबर दिखाएँ"),
    ("स्टोरेज", "ऐप, फोटो, वीडियो और WhatsApp मीडिया की जगह।",
     "128 GB", "ज़्यादा फोटो/वीडियो: 256 GB, या microSD स्लॉट देखें", "नए फोन में 64 GB"),
    ("डिस्प्ले टाइप", "AMOLED/OLED में काला रंग गहरा दिखता है और धूप में LCD से आसानी से पढ़ा जाता है।",
     "AMOLED या OLED", "फ़िल्में और बाहर इस्तेमाल: ज़्यादा पीक ब्राइटनेस (nits)", "₹20,000 से ऊपर के फोन में LCD"),
    ("रिफ्रेश रेट", "स्क्रीन एक सेकंड में कितनी बार अपडेट होती है। ज़्यादा हो तो स्क्रॉल स्मूद लगता है।",
     "90–120 Hz", "गेमिंग: 120–144 Hz", "नए फोन में 60 Hz"),
    ("बैटरी", "क्षमता mAh में। असली बैटरी लाइफ़ चिप, स्क्रीन और सॉफ़्टवेयर पर भी निर्भर है।",
     "Android के लिए 5,000 mAh या ज़्यादा", "भारी इस्तेमाल: 6,000 mAh+", "Android फोन में 4,500 mAh से कम"),
    ("चार्जिंग", "तार वाली चार्जिंग की स्पीड वॉट (W) में। देखें कि बॉक्स में चार्जर है या नहीं।",
     "33 W या ज़्यादा", "चार्ज करने का कम समय: 45 W+", "बॉक्स में चार्जर नहीं और फ़ास्ट चार्जिंग भी नहीं"),
    ("मेन कैमरा", "सिर्फ़ मेगापिक्सल से फोटो अच्छी नहीं होती। OIS (ऑप्टिकल इमेज स्टेबिलाइज़ेशन) रात की फोटो और वीडियो को स्थिर रखता है।",
     "मेन कैमरे में OIS", "ज़ूम फोटो: असली टेलीफ़ोटो लेंस; ग्रुप फोटो: अल्ट्रावाइड", "बड़ा MP नंबर, OIS नहीं, और बाक़ी कैमरे सिर्फ़ 'डेप्थ' या 'मैक्रो'"),
    ("5G और नेटवर्क", "भारत में Jio 5G बैंड n28, n78 और n258 पर चलता है; Airtel 5G दूसरे बैंड के साथ n78 पर।",
     "5G, बैंड n28 और n78 के साथ", "अपने ऑपरेटर के बैंड कंपनी के पेज पर मिलाएँ", "5G फोन जिसमें n78 न हो"),
    ("सॉफ़्टवेयर अपडेट", "कंपनी कितने साल Android और सिक्योरिटी अपडेट देने का वादा करती है। ज़्यादा साल = ज़्यादा समय तक सुरक्षित।",
     "4 साल के सिक्योरिटी अपडेट", "फोन 4–5+ साल चलाना है: 6–7 साल", "अपडेट का कोई लिखित वादा नहीं"),
    ("पानी और धूल (IP)", "IP54 छींटों की जाँच है; IP67/IP68 डुबोने की तय टेस्ट शर्तों से जुड़े हैं।",
     "IP54 या बेहतर", "डुबोने का जोखिम हो तो कंपनी की सटीक टेस्ट शर्तें देखें", "महँगे फोन में कोई IP रेटिंग नहीं"),
]
HI_USES = [
    ("रोज़ का इस्तेमाल (कॉल, UPI, WhatsApp, YouTube)", "बैटरी, 6 GB RAM, 128 GB स्टोरेज, अपडेट", "everyday"),
    ("कैमरा", "मेन कैमरे में OIS, AMOLED स्क्रीन, अल्ट्रावाइड", "camera"),
    ("गेमिंग", "ऊँचे दर्जे का चिप, 120 Hz+, 8 GB RAM, फ़ास्ट चार्जिंग", "gaming"),
    ("लंबी बैटरी", "5,000 mAh+ (भारी इस्तेमाल में 6,000+), 33 W+ चार्जिंग", "battery"),
    ("4–5 साल चलाना है", "4+ साल के सिक्योरिटी अपडेट, IP रेटिंग, 8 GB RAM, 256 GB", "longterm"),
]
HI_CHECKLIST = [
    "सही वेरिएंट: रंग, RAM और स्टोरेज वही है जो आपने चुना",
    "लिस्टिंग में असली (फिज़िकल) RAM लिखी है, 'वर्चुअल RAM' नहीं",
    "5G बैंड में n28 और n78 हैं (Jio/Airtel के लिए)",
    "बॉक्स में चार्जर है, या सही चार्जर की क़ीमत जोड़ ली",
    "कंपनी की वेबसाइट पर अपडेट का वादा",
    "वारंटी: ब्रांड वारंटी, सिर्फ़ सेलर वारंटी नहीं",
    "रिटर्न या रिप्लेसमेंट कितने दिन का है और कौन संभालेगा",
    "सेलर की रेटिंग, और सामान किसी जाने-माने स्टोर से आ रहा है",
    "बैंक ऑफ़र और एक्सचेंज के बाद आज की आख़िरी क़ीमत",
    "आपके शहर में ब्रांड का नज़दीकी सर्विस सेंटर",
]
HI_FAQ = [
    ("2026 में कितनी RAM काफ़ी है?", "ज़्यादातर लोगों के लिए 6 GB असली RAM काफ़ी है; बहुत ऐप खुले रखते हैं या गेम खेलते हैं तो 8 GB लें। बड़े नंबर में जुड़ी 'वर्चुअल RAM' को न गिनें: वह स्टोरेज इस्तेमाल करती है और काफ़ी धीमी है।"),
    ("क्या 128 GB स्टोरेज काफ़ी है?", "ज़्यादातर ख़रीदारों के लिए 128 GB ठीक है। बहुत वीडियो बनाते हैं या सालों का WhatsApp मीडिया रखते हैं तो 256 GB या microSD स्लॉट वाला फोन लें।"),
    ("क्या ज़्यादा मेगापिक्सल मतलब बेहतर कैमरा?", "नहीं। प्रोसेसिंग, सेंसर का साइज़ और OIS ज़्यादा मायने रखते हैं। OIS वाला 50 MP कैमरा आम तौर पर बिना OIS वाले 108 MP कैमरे से ज़्यादा काम का होता है।"),
    ("भारत में कौन-से 5G बैंड चाहिए?", "Jio 5G n28, n78 और n258 पर, और Airtel 5G दूसरे बैंड के साथ n78 पर चलता है, इसलिए कंपनी के स्पेसिफिकेशन पेज पर n28 और n78 ज़रूर देखें।"),
    ("फोन को कितने साल अपडेट मिलने चाहिए?", "कम से कम 4 साल के सिक्योरिटी अपडेट देखें। कुछ कंपनियाँ अब 6–7 साल का वादा करती हैं; यह वादा कंपनी की वेबसाइट पर होता है, हमेशा बॉक्स पर नहीं।"),
    ("क्या 5,000 mAh बैटरी हमेशा पूरा दिन चलती है?", "Android पर आम तौर पर हाँ, पर असली बैटरी लाइफ़ चिप, स्क्रीन, नेटवर्क और आपके इस्तेमाल पर निर्भर है। mAh को शुरुआती पैमाना मानें।"),
    ("₹25,000 में सबसे अच्छा फोन कैसे चुनें?", "ऊपर के चेकर में बजट ₹25k और अपना मुख्य इस्तेमाल चुनें। वह दिखाता है कि हमारी रिसर्च के कौन-से फोन आपकी ज़रूरी शर्तें पूरी करते हैं, तारीख़ वाली क़ीमत के साथ। यह रैंकिंग नहीं है; ख़रीदने से पहले स्टोर पर आज की क़ीमत और वेरिएंट देखें।"),
]


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def check_result(check: str, facts: dict):
    """True / False / None (not recorded) for one guide check on one phone."""
    if check == "five_g":
        return facts.get("five_g")
    if check == "amoled":
        return facts.get("amoled")
    if check == "hz120":
        return None if facts.get("refresh_hz") is None else facts["refresh_hz"] >= 120
    if check == "battery":
        return None if facts.get("battery_mah") is None else facts["battery_mah"] >= 5000
    if check == "charging":
        return None if facts.get("charging_w") is None else facts["charging_w"] >= 33
    if check == "ois":
        return facts.get("ois")
    if check == "ip":
        ip = facts.get("ip")
        if not ip:
            return None
        digits = ip[2:]
        return digits.isdigit() and int(digits[0]) >= 5 and int(digits[1]) >= 4
    if check == "updates":
        return None if facts.get("security_years") is None else facts["security_years"] >= 4
    return None


CHECK_FACT = {"five_g": "five_g", "amoled": "amoled", "hz120": "refresh_hz", "battery": "battery_mah",
              "charging": "charging_w", "ois": "ois", "ip": "ip", "updates": "security_years"}


def score_line(met: int, failed: int, unknown: int, hi: bool = False) -> str:
    """One count against the same eight checks; unconfirmed facts are named, not counted."""
    total = len(CHECKS)
    if hi:
        parts = [f"<strong>{total} में से {met} चेक पास</strong>"]
        if failed:
            parts.append(f"{failed} फेल")
        if unknown:
            parts.append(f"{unknown} की जानकारी दर्ज नहीं (गिनी नहीं गई)")
    else:
        parts = [f"<strong>{met} of {total} checks pass</strong>"]
        if failed:
            parts.append(f"{failed} {'fails' if failed == 1 else 'fail'}")
        if unknown:
            parts.append(f"{unknown} not recorded yet (not counted)")
    return " · ".join(parts)


def example_cards(phones: list[dict], destination: Path, hi: bool = False) -> str:
    by_name = {p["name"].casefold(): p for p in phones}
    cards = []
    for name, product in EXAMPLES:
        phone = by_name.get(name.casefold())
        if not phone:
            continue
        rows = []
        f = phone["facts"]
        results = [check_result(cid, f) for cid, _, _ in CHECKS]
        for (cid, short, _), result in zip(CHECKS, results):
            short = HI_CHECKS[cid][0] if hi else short
            words = ("हाँ", "नहीं", "दर्ज नहीं") if hi else ("Yes", "No", "Not recorded")
            mark, cls, word = (("✓", "yes", words[0]) if result else ("✕", "no", words[1])) if result is not None else ("?", "unk", words[2])
            reason = (phone.get("unpublished") or {}).get(CHECK_FACT[cid])
            if result is None and reason:
                word = "कंपनी यह नहीं बताती" if hi else "maker doesn't publish"
            title = f' title="{esc(reason)}"' if result is None and reason else ""
            rows.append(f'<li class="ck-{cls}"{title}><span aria-hidden="true">{mark}</span> {esc(short)} <small>{word}</small></li>')
        facts = " · ".join(x for x in (f.get("chipset"), f"{f['battery_mah']:,} mAh" if f.get("battery_mah") else None,
                                        f"{f['refresh_hz']} Hz" if f.get("refresh_hz") else None) if x)
        links = []
        if phone.get("url"):
            links.append(f'<a href="{esc(phone["url"])}">{"पूरी स्पेसिफिकेशन" if hi else "Full specifications"}</a>')
        if product and (destination / product.strip("/") / "index.html").is_file():
            links.append(f'<a href="{esc(product)}">{"प्रोडक्ट पेज" if hi else "Product page"}</a>')
        go = "पर जाएँ" if hi else "Go to"
        stores = "".join(
            f'<a class="bg-store" href="{esc(r["url"])}" target="_blank" rel="nofollow sponsored noopener noreferrer">'
            f'{esc((r["retailer"] + " " + go) if (hi and r["direct"]) else (("Go to " if r["direct"] else "") + r["retailer"]))} ↗</a>'
            for r in phone.get("retail") or [])
        met = results.count(True)
        failed = results.count(False)
        unknown = sum(1 for r in results if r is None)
        cards.append(f'<article class="bg-example"><h3>{esc(phone["name"])}</h3><p class="bg-example-facts">{esc(facts)}</p>'
                     f'<p class="bg-example-score">{score_line(met, failed, unknown, hi)}</p>'
                     f'<ul class="bg-checks">{"".join(rows)}</ul><p class="bg-example-links">{" · ".join(links)}</p>'
                     f'<p class="bg-stores">{stores}</p></article>')
    return "".join(cards)


PRESETS = {"everyday": ["five_g", "battery"], "camera": ["ois", "amoled"], "gaming": ["hz120", "charging", "amoled"],
           "battery": ["battery", "charging"], "longterm": ["updates", "ip"]}
CHIP_LABEL = {"five_g": "5G", "amoled": "AMOLED/OLED", "hz120": "120 Hz+", "battery": "5,000 mAh+",
              "charging": ("33 W+ charging", "33 W+ चार्जिंग"), "ois": "OIS", "ip": "IP54+",
              "updates": ("4+ yrs updates", "4+ साल अपडेट")}


def inr(n: int) -> str:
    """Indian grouping, like toLocaleString("en-IN"): 125000 -> ₹1,25,000."""
    s = str(int(n))
    head, tail = s[:-3], s[-3:]
    groups = []
    while len(head) > 2:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return "₹" + ",".join(([head] if head else []) + groups + [tail])


def shortlist(phones: list[dict], budget: int | None, must: list[str]) -> tuple[list[dict], int]:
    """Same filter and order as the browser checker: no failed must-have; most confirmed, fewest unknown, then price."""
    scored, failed = [], 0
    for p in phones:
        if budget is not None and (p.get("price") is None or p["price"] > budget):
            continue
        res = [check_result(c, p["facts"]) for c in must]
        if False in res:
            failed += 1
            continue
        scored.append((p, res.count(True), sum(1 for r in res if r is None)))
    scored.sort(key=lambda x: (-x[1], x[2], x[0].get("price") or 9e9, x[0]["name"].casefold()))
    return [p for p, _, _ in scored], failed


def result_card(p: dict, must: list[str], hi: bool) -> str:
    rows = []
    for c in must:
        r = check_result(c, p["facts"])
        cls, mark = ("yes", "✓") if r is True else ("no", "✕") if r is False else ("unk", "?")
        label = CHIP_LABEL[c] if isinstance(CHIP_LABEL[c], str) else CHIP_LABEL[c][1 if hi else 0]
        note = ""
        if r is None:
            note = " <small>" + (("कंपनी यह नहीं बताती" if hi else "maker doesn't publish")
                                 if (p.get("unpublished") or {}).get(CHECK_FACT[c]) else ("दर्ज नहीं" if hi else "not recorded")) + "</small>"
        rows.append(f'<li class="ck-{cls}"><span aria-hidden="true">{mark}</span> {esc(label)}{note}</li>')
    if p.get("price"):
        when = p.get("price_checked")
        store = esc(p.get("retailer") or ("किसी स्टोर" if hi else "a store"))
        small = (f"{store} पर{(' ' + esc(when) + ' को') if when else ''} देखी गई · तारीख़ वाली क़ीमत, आज की नहीं" if hi
                 else f"seen at {store}{(' on ' + esc(when)) if when else ''} · dated, not today's price")
        price = f'<p class="bg-r-price">{inr(p["price"])} <small>{small}</small></p>'
    else:
        price = f'<p class="bg-r-price bg-muted">{"तारीख़ वाली क़ीमत दर्ज नहीं · स्टोर पर देखें" if hi else "No dated price recorded · check the store"}</p>'
    link = (f'<a href="{esc(p["url"])}">{"पूरी स्पेसिफिकेशन →" if hi else "Full specifications →"}</a>' if p.get("url") else
            f'<a href="/?q={esc(p["name"]).replace(" ", "%20")}#mobileResearchSearch">{"फोन सर्च में खोलें →" if hi else "Open in phone search →"}</a>')
    stores = "".join(f'<a class="bg-store" href="{esc(r["url"])}" target="_blank" rel="nofollow sponsored noopener noreferrer">'
                     f'{esc((r["retailer"] + " पर जाएँ") if (hi and r["direct"]) else (("Go to " if r["direct"] else "") + r["retailer"]))} ↗</a>'
                     for r in p.get("retail") or [])
    chip = f'<p class="bg-r-chip">{esc(p["facts"]["chipset"])}</p>' if p["facts"].get("chipset") else ""
    return (f'<article class="bg-r"><h4>{esc(p["name"])}</h4>{chip}{price}<ul class="bg-checks">{"".join(rows)}</ul>{link}'
            + (f'<p class="bg-stores">{stores}</p>' if stores else "") + "</article>")


def prerendered(phones: list[dict], hi: bool) -> tuple[str, str]:
    """Default view (₹25k, everyday) in the HTML, so the list shows before or without JavaScript."""
    must = PRESETS["everyday"]
    found, failed = shortlist(phones, 25000, must)
    if hi:
        status = (f"{len(found)} फोन (₹25,000 तक की तारीख़ वाली क़ीमत) आपकी टिक की हुई हर ज़रूरी शर्त पूरी करते हैं"
                  + (f" (इस बजट के {failed} दूसरे फोन कम से कम एक शर्त में फेल)" if failed else "") + "। क्रम: पक्के चेक, फिर क़ीमत। यह रैंकिंग नहीं है।")
    else:
        status = (f"{len(found)} phones with a dated price up to ₹25,000 pass every must-have you ticked"
                  + (f" ({failed} others in this budget fail at least one)" if failed else "") + ". Sorted by checks confirmed, then price. Not a ranking.")
    cards = "".join(result_card(p, must, hi) for p in found[:12])
    return status, f'<div class="bg-r-grid">{cards}</div>'


def visuals(hi: bool) -> str:
    T = (lambda en, h: h) if hi else (lambda en, h: en)
    ticks = lambda n, y, color: "".join(f'<rect x="{12 + i * (216 / n):.1f}" y="{y}" width="{max(216 / n - 3, 2):.1f}" height="16" rx="3" fill="{color}"/>' for i in range(n))
    hz = (f'<svg viewBox="0 0 240 92" role="img" aria-label="{T("60 Hz shows 6 frames where 120 Hz shows 12", "जितने समय में 60 Hz 6 फ़्रेम दिखाता है, 120 Hz 12 दिखाता है")}">'
          f'<text x="12" y="16" font-size="11" fill="#4b5b6b">60 Hz</text>{ticks(6, 22, "#c8d4df")}'
          f'<text x="12" y="62" font-size="11" fill="#4b5b6b">120 Hz</text>{ticks(12, 68, "#1b7f5b")}</svg>')
    ois = (f'<svg viewBox="0 0 240 92" role="img" aria-label="{T("Without OIS a shaky hand blurs a night photo; with OIS the light stays sharp", "OIS के बिना हाथ हिलने से रात की फोटो धुंधली; OIS के साथ साफ़")}">'
           '<defs><filter id="bgblur"><feGaussianBlur stdDeviation="4"/></filter></defs>'
           '<rect x="8" y="8" width="104" height="70" rx="10" fill="#0f1f2e"/><g filter="url(#bgblur)"><circle cx="50" cy="40" r="10" fill="#ffd35c"/><circle cx="66" cy="44" r="10" fill="#ffd35c" opacity=".7"/></g>'
           '<rect x="128" y="8" width="104" height="70" rx="10" fill="#0f1f2e"/><circle cx="180" cy="42" r="10" fill="#ffd35c"/>'
           f'<text x="60" y="90" font-size="10" text-anchor="middle" fill="#4b5b6b">{T("No OIS", "OIS नहीं")}</text>'
           f'<text x="180" y="90" font-size="10" text-anchor="middle" fill="#4b5b6b">OIS</text></svg>')
    ip = (f'<svg viewBox="0 0 240 92" role="img" aria-label="{T("IP54 covers splashes; immersion is a different test", "IP54 छींटों की जाँच है; डुबोने की जाँच अलग है")}">'
          '<rect x="44" y="20" width="26" height="46" rx="5" fill="#123b63"/>'
          '<path d="M24 14q4 8 0 12q-4-4 0-12zM88 26q4 8 0 12q-4-4 0-12zM30 44q4 8 0 12q-4-4 0-12z" fill="#4aa3df"/>'
          '<rect x="128" y="30" width="104" height="48" rx="8" fill="#cfe8f7"/><rect x="167" y="40" width="26" height="30" rx="5" fill="#123b63"/>'
          '<path d="M128 34q13-6 26 0t26 0t26 0t26 0" stroke="#4aa3df" stroke-width="3" fill="none"/>'
          f'<text x="57" y="88" font-size="10" text-anchor="middle" fill="#4b5b6b">IP54: {T("splashes", "छींटे")}</text>'
          f'<text x="180" y="88" font-size="10" text-anchor="middle" fill="#4b5b6b">IP67/68: {T("immersion test", "डुबोने की जाँच")}</text></svg>')
    items = ((T("Refresh rate: 60 Hz vs 120 Hz", "रिफ्रेश रेट: 60 Hz बनाम 120 Hz"), hz,
              T("In the same moment, a 120 Hz screen draws twice as many frames, so scrolling looks smoother.", "उतने ही समय में 120 Hz स्क्रीन दोगुने फ़्रेम दिखाती है, इसलिए स्क्रॉल स्मूद लगता है।")),
             ("OIS", ois, T("OIS moves the lens or sensor to offset small hand movements. It can reduce blur in a handheld photo of a still subject.", "OIS लेंस या सेंसर को थोड़ा हिलाकर हाथ की कंपन की भरपाई करता है। इससे स्थिर चीज़ की फ़ोटो में धुंधलापन घट सकता है।")),
             (T("Water and dust: IP54 vs IP67/IP68", "पानी और धूल: IP54 बनाम IP67/IP68"), ip,
              T("IP54 covers splashes under test conditions. IP67 and IP68 specify immersion tests; check the exact maker conditions. Liquid damage is often excluded from warranty, so check the maker's terms.",
                "IP54 छींटों की जाँच है। IP67 और IP68 में डुबोने की जाँच होती है; अपने मॉडल की टेस्ट शर्तें देखें। पानी से नुक़सान अक्सर वारंटी में शामिल नहीं होता, कंपनी की शर्तें देखें।")))
    cards = "".join(f'<figure class="bg-vis">{svg}<figcaption><strong>{esc(h)}</strong> {esc(c)}</figcaption></figure>' for h, svg, c in items)
    return f'<section id="see-the-difference"><h2>{T("See the difference", "फ़र्क़ देखें")}</h2><div class="bg-vis-grid">{cards}</div></section>'


def video_block(hi: bool) -> str:
    mp4, poster = VIDEO
    caption = ("1 मिनट का वीडियो: पहले बजट, फिर ज़रूरत, फिर सही स्पेसिफिकेशन। पढ़ना नहीं है तो यह देखें।" if hi else
               "Prefer to watch? A 1-minute video in Hindi: budget first, then your needs, then the specs that matter.")
    return (f'<figure class="bg-video"><video controls preload="none" playsinline width="960" height="540" poster="{poster}">'
            f'<source src="{mp4}" type="video/mp4"></video><figcaption>{esc(caption)}</figcaption></figure>')


# The ₹21,000 example is a dated record: these exact Flipkart listings were checked on
# 2026-12-10 (realme specs re-checked 2026-12-14). It is shown as that older record even
# after the ₹25k guide's prices move on; it is hidden, never guessed, if the listing goes.
EXAMPLE_DATE = "2026-12-10"
EXAMPLE = {
    "p3": {"name": "realme P3 5G", "ram": 8, "storage": 128, "variant": "Space Silver", "price": 16999,
           "url": "https://www.flipkart.com/realme-p3-5g-space-silver-128-gb/p/itm69060f73d27e8",
           "maker": "https://www.realme.com/in/realme-p3-5g/specs", "battery": 6000, "charge": 45},
    "p3pro": {"name": "realme P3 Pro 5G", "ram": 8, "storage": 128, "variant": "Nebula Glow", "price": 20999,
              "url": "https://www.flipkart.com/realme-p3-pro-5g-nebula-glow-128-gb/p/itme2d563c696f88",
              "maker": "https://www.realme.com/in/realme-p3-pro/specs", "battery": 6000, "charge": 80},
}
_IDENTITY = ("name", "ram", "storage", "variant", "url")


def example_records(items: dict | None = None) -> tuple[dict, dict] | None:
    """The pinned dated records, or None when the guide's records no longer carry the same listing."""
    if items is None:
        try:
            from python.curated_answer_guides import ITEMS as items
        except Exception:
            return None
    found = []
    for key, pinned in EXAMPLE.items():
        current = items.get(key) if isinstance(items, dict) else None
        if not isinstance(current, dict) or any(current.get(f) != pinned[f] for f in _IDENTITY):
            return None
        found.append(pinned)
    p3, pro = found
    if not (p3["price"] < pro["price"] <= 21000):
        return None
    return p3, pro


def budget_example(hi: bool = False, items: dict | None = None) -> str:
    """Worked ₹21,000 example from a dated record; empty (hidden) when that record is not found."""
    try:
        from python.curated_answer_guides import link
    except Exception:
        return ""

    def T(en: str, hin: str) -> str:
        return hin if hi else en

    records = example_records(items)
    if not records:
        return ""
    p3, pro = records
    gap = pro["price"] - p3["price"]

    def cell(x: dict) -> str:
        return (link(x["maker"], esc(x["name"]))
                + f'<span>{x["ram"]} GB / {x["storage"]} GB · {esc(x["variant"])}</span>')

    def price(x: dict) -> str:
        return (link(x["url"], f'₹{x["price"]:,}', retail=True) + ' · Flipkart · '
                f'<time datetime="{EXAMPLE_DATE}">{EXAMPLE_DATE}</time>')

    rows = [
        (T("Exact India variant", "सही भारतीय वेरिएंट"), cell(p3), cell(pro)),
        (T(f"Price recorded on {EXAMPLE_DATE} (older record, not today&#39;s price)",
           f"{EXAMPLE_DATE} को दर्ज कीमत (पुराना रिकॉर्ड, आज की कीमत नहीं)"), price(p3), price(pro)),
        (T("Main-camera OIS", "मुख्य कैमरे पर OIS"), T("Not listed by realme", "realme ने सूचीबद्ध नहीं किया"),
         T("Yes (50 MP Sony IMX896 OIS)", "हाँ (50 MP Sony IMX896 OIS)")),
        (T("Screen", "स्क्रीन"), "6.67″ · 2400 × 1080 · 120 Hz AMOLED",
         T("6.83″ · 2800 × 1272 · 120 Hz, quad-curved", "6.83″ · 2800 × 1272 · 120 Hz, चारों तरफ़ कर्व्ड")),
        (T("Battery · charging", "बैटरी · चार्जिंग"), f'{p3["battery"]:,} mAh · {p3["charge"]} W', f'{pro["battery"]:,} mAh · {pro["charge"]} W'),
        (T("Ultrawide lens", "अल्ट्रावाइड लेंस"), T("Not listed by realme", "realme ने सूचीबद्ध नहीं किया"),
         T("Not listed by realme (second lens is 2 MP)", "realme ने सूचीबद्ध नहीं किया (दूसरा लेंस 2 MP का)")),
    ]
    body = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows)
    lead = T("Budget up to ₹21,000. Main use: photos, mostly of family at home. Must-haves: AMOLED screen, 120 Hz, 5,000 mAh or more. "
             "These two realme phones fit, and they differ mainly on one camera feature.",
             "बजट ₹21,000 तक। मुख्य इस्तेमाल: फ़ोटो, ज़्यादातर घर में परिवार की। ज़रूरी: AMOLED स्क्रीन, 120 Hz, 5,000 mAh या ज़्यादा। "
             "ये दो realme फ़ोन फ़िट होते हैं, और इनमें मुख्य फ़र्क़ एक कैमरा फ़ीचर का है।")
    decide = T(f"<strong>What the ₹{gap:,} buys:</strong> the Pro adds OIS on the main camera, a sharper curved screen and 80 W charging. "
               "OIS reduces blur from your own hand shake, which helps most indoors and in video. It does not freeze a moving subject: "
               "a running child can still come out blurred on either phone. If steadier handheld shots matter to you, consider the Pro; "
               "if not, the P3 gives the same 6,000 mAh battery and a 120 Hz AMOLED screen for less. realme lists no ultrawide on "
               "either, so plan for limited group shots in tight rooms.",
               f"<strong>₹{gap:,} ज़्यादा में क्या मिलता है:</strong> Pro में मुख्य कैमरे पर OIS, ज़्यादा शार्प कर्व्ड स्क्रीन और 80 W चार्जिंग है। "
               "OIS आपके हाथ हिलने से होने वाला धुंधलापन घटाता है, जो घर के अंदर और वीडियो में सबसे ज़्यादा काम आता है। यह चलती चीज़ को नहीं रोकता: "
               "दौड़ते बच्चे की फ़ोटो दोनों फ़ोन पर धुंधली आ सकती है। हाथ में पकड़कर स्थिर फ़ोटो आपके लिए ज़रूरी है तो Pro देखें; "
               "नहीं तो P3 उसी 6,000 mAh बैटरी और 120 Hz AMOLED स्क्रीन के साथ कम दाम में है। realme ने किसी में भी अल्ट्रावाइड "
               "सूचीबद्ध नहीं किया, इसलिए कम जगह में ग्रुप फ़ोटो के लिए यह ध्यान रखें।")
    note = T(f"Specs from realme India&#39;s spec pages, checked 14 Dec 2026. Prices are the exact Flipkart listings recorded on "
             f"{EXAMPLE_DATE}; confirm the variant and today&#39;s price on the store page before paying. This is an example of using "
             "the checks, not a ranking.",
             f"स्पेक्स realme India के स्पेक पेज से, 14 दिसंबर 2026 को जाँचे गए। कीमतें {EXAMPLE_DATE} को दर्ज सही Flipkart लिस्टिंग की हैं; "
             "पैसे देने से पहले स्टोर पेज पर वेरिएंट और आज की कीमत देखें। यह चेक इस्तेमाल करने का उदाहरण है, रैंकिंग नहीं।")
    title = T("₹21,000 budget: P3 or P3 Pro, which to choose?", "₹21,000 का बजट: P3 और P3 Pro में किसे चुनें?")
    head = T("Check", "जाँच")
    return (f'<section id="budget-example" class="bg-example" aria-labelledby="budget-example-title">'
            f'<h2 id="budget-example-title">{title}</h2><p>{lead}</p>'
            f'<div class="bg-table-wrap"><table class="bg-table"><thead><tr><th scope="col">{head}</th>'
            f'<th scope="col">{esc(p3["name"])}</th><th scope="col">{esc(pro["name"])}</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div><p>{decide}</p><p class="bg-muted">{note}</p></section>')

def page(phones: list[dict], destination: Path, hi: bool = False) -> str:
    T = (lambda en, h: h) if hi else (lambda en, h: en)
    route = HI_ROUTE if hi else ROUTE
    checks = [(cid, HI_CHECKS[cid][0], HI_CHECKS[cid][1]) for cid, _, _ in CHECKS] if hi else CHECKS
    spec_table = HI_SPEC_TABLE if hi else SPEC_TABLE
    uses = HI_USES if hi else USES
    checklist_items = HI_CHECKLIST if hi else CHECKLIST
    faq_items = HI_FAQ if hi else FAQ
    steps_data = ((("बजट तय करें।", "सबसे ज़्यादा कितना देंगे, चार्जर या कवर मिलाकर, पहले तय कर लें।"),
                   ("मुख्य इस्तेमाल चुनें।", "कैमरा, गेमिंग, बैटरी या बस रोज़ का काम। इसी से तय होता है कि कौन-सी स्पेसिफिकेशन मायने रखती है।"),
                   ("ज़रूरी चीज़ें टिक करें।", "5G, AMOLED, 120 Hz, OIS, IP रेटिंग, फ़ास्ट चार्जिंग या लंबे अपडेट।"),
                   ("शॉर्टलिस्ट देखें।", "नीचे का चेकर इस्तेमाल करें: हर फोन दिखाता है कि वह कौन-से चेक पूरे करता है।"),
                   ("पैसे देने से पहले मिलाएँ।", "स्टोर पेज पर सही वेरिएंट, वारंटी, रिटर्न और आज की क़ीमत।"))
                  if hi else
                  (("Fix your budget.", "Decide the most you will pay, including any charger or case."),
                   ("Pick your main use.", "Camera, gaming, battery or simply everyday use. This decides which specs matter."),
                   ("Tick your must-haves.", "5G, AMOLED, 120 Hz, OIS, IP rating, fast charging or long updates."),
                   ("Check the shortlist.", "Use the checker below: every phone shows which checks it meets."),
                   ("Verify before you pay.", "Exact variant, warranty, return window and today's price on the store page.")))
    steps = "".join(f'<li><strong>{esc(t)}</strong> {esc(d)}</li>' for t, d in steps_data)
    budget_chips = "".join(f'<button type="button" data-budget="{v}" aria-pressed="{"true" if v == "25000" else "false"}">{esc(l)}</button>'
                           for v, l in (("10000", T("Up to ₹10k", "₹10k तक")), ("15000", "₹15k"), ("20000", "₹20k"), ("25000", "₹25k"),
                                        ("30000", "₹30k"), ("40000", "₹40k"), ("60000", "₹60k"), ("", T("Any budget", "कोई भी बजट"))))
    use_chips = "".join(f'<button type="button" data-use="{u}" aria-pressed="{"true" if u == "everyday" else "false"}">{esc(l.split(" (")[0])}</button>'
                        for l, _, u in uses)
    must = "".join(f'<label><input type="checkbox" value="{cid}"> {esc(label)}</label>' for cid, _, label in checks)
    counting = T('Every phone is judged on the same 8 checks. If we could not confirm a fact, it shows "?" and is simply not counted: '
                 'it neither passes nor fails the phone. So "5 of 8 checks pass · 1 fails · 2 not recorded yet" means 5 passed, '
                 '1 failed and 2 are still unconfirmed. This is not a ranking.',
                 'हर फोन को एक जैसे 8 चेक पर परखा गया है। जो बात हम पक्की नहीं कर पाए, वहाँ "?" दिखता है और उसे गिना ही नहीं जाता: '
                 'न पास, न फेल। यानी "8 में से 5 चेक पास · 1 फेल · 2 की जानकारी दर्ज नहीं" का मतलब है 5 पास, 1 फेल और 2 अभी पक्के नहीं। '
                 'यह रैंकिंग नहीं है।')
    pre_status, pre_cards = prerendered(phones, hi)
    chooser = (
        f'<section class="bg-chooser" id="chooser" data-lang="{"hi" if hi else "en"}" aria-labelledby="chooser-title">'
        f'<h2 id="chooser-title">{T("Find phones that match: 3 quick steps", "अपने लिए फोन ढूँढें: 3 आसान स्टेप")}</h2>'
        f'<p class="bg-muted">{T("Answer three questions. We apply this guide&#39;s checks to the phones in our research and show what each one meets.", "तीन सवालों के जवाब दें। हम इस गाइड के चेक अपनी रिसर्च के फोन पर लगाकर दिखाते हैं कि हर फोन क्या-क्या पूरा करता है।")}</p>'
        f'<div class="bg-step"><h3><span>1</span> {T("Your budget", "आपका बजट")}</h3><div class="bg-chips" data-group="budget">{budget_chips}</div></div>'
        f'<div class="bg-step"><h3><span>2</span> {T("Main use", "मुख्य इस्तेमाल")}</h3><div class="bg-chips" data-group="use">{use_chips}</div></div>'
        f'<div class="bg-step"><h3><span>3</span> {T("Must-haves", "ज़रूरी चीज़ें")} <small>{T("(your main use ticks a few; change them freely)", "(मुख्य इस्तेमाल से कुछ अपने-आप टिक होती हैं; आप बदल सकते हैं)")}</small></h3><div class="bg-must">{must}</div></div>'
        f'<p class="bg-status" id="bg-status" aria-live="polite">{esc(pre_status)}</p>'
        f'<div class="bg-results" id="bg-results">{pre_cards}</div>'
        f'<noscript><p>{T("Showing the ₹25k everyday-use shortlist. Changing budget or must-haves needs JavaScript.", "₹25k रोज़ के इस्तेमाल वाली शॉर्टलिस्ट दिख रही है। बजट या शर्तें बदलने के लिए JavaScript चाहिए।")} <a href="{T("/phones/", "/hi/phones/")}">{T("Phone specifications", "फोन स्पेसिफिकेशन")}</a></p></noscript>'
        '</section>')
    spec_heads = (T("Spec", "स्पेसिफिकेशन"), T("What it means", "मतलब"), T("Good for most people", "ज़्यादातर लोगों के लिए काफ़ी"),
                  T("Choose more if", "इससे ज़्यादा लें अगर"), T("Red flag", "सावधान"))
    spec_rows = "".join(f'<tr><th scope="row">{esc(a)}</th><td data-label="{esc(spec_heads[1])}">{esc(b)}</td>'
                        f'<td data-label="{esc(spec_heads[2])}">{esc(c)}</td><td data-label="{esc(spec_heads[3])}">{esc(d)}</td>'
                        f'<td class="bg-red" data-label="{esc(spec_heads[4])}">{esc(e)}</td></tr>'
                        for a, b, c, d, e in spec_table)
    use_rows = "".join(f'<tr><th scope="row">{esc(l)}</th><td data-label="{T("Focus on", "इन पर ध्यान दें")}">{esc(m)}</td>'
                       f'<td><a href="#chooser" data-preset="{u}">{T("Use this in the checker", "चेकर में यही चुनें")}</a></td></tr>' for l, m, u in uses)
    checklist = "".join(f'<li><label><input type="checkbox"> {esc(x)}</label></li>' for x in checklist_items)
    faq = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq_items)
    sources = "".join(f'<li><a href="{esc(u)}"{" target=_blank rel=\"noopener noreferrer\"" if u.startswith("http") else ""}>{esc(l)}</a></li>'
                      for l, u in SOURCES)
    other = ROUTE if hi else HI_ROUTE
    h1 = T("Smartphone buying guide: choose the right phone in 5 steps", "स्मार्टफोन कैसे चुनें: 5 आसान स्टेप में सही फोन")
    body = f'''<nav class="crumbs" aria-label="Breadcrumb"><a href="/">{T("Home", "होम")}</a> / <a href="{T("/guides/", "/hi/guides/phone-budget-guides/")}">{T("Buying guides", "ख़रीदारी गाइड")}</a> / {T("Smartphone buying guide", "स्मार्टफोन ख़रीदारी गाइड")}</nav>
<article class="bg">
<p class="bg-eyebrow">{T("BUYING GUIDE · INDIA · UPDATED", "ख़रीदारी गाइड · भारत · अपडेट")} {esc(UPDATED)} · <a href="{other}" lang="{T("hi", "en")}" hreflang="{T("hi-IN", "en-IN")}">{T("हिंदी में पढ़ें", "Read in English")}</a></p>
<h1>{esc(h1)}</h1>
<p class="bg-byline">{T("By Coupon World editorial research · Specs from makers&#39; pages, gaps checked by hand with sources ·", "Coupon World संपादकीय रिसर्च · स्पेसिफिकेशन कंपनी के पेज से, कमी हाथ से स्रोत सहित जाँची ·")} <a href="{T("/seo/phone-research-evidence-method.html", "/hi/seo/phone-research-evidence-method.html")}">{T("How we check", "हम कैसे जाँचते हैं")}</a></p>
<p class="bg-lead">{T("Start with your budget and how you use your phone, then check a few specs that actually matter. This guide tells you what each spec means, what level is enough, and lets you apply the checks to real phones.", "पहले अपना बजट और फोन का इस्तेमाल तय करें, फिर वही कुछ स्पेसिफिकेशन देखें जो सच में मायने रखती हैं। यह गाइड बताती है कि हर स्पेसिफिकेशन का मतलब क्या है, कितना काफ़ी है, और इन चेक को असली फोन पर लगाकर दिखाती है।")}</p>
{video_block(hi)}
<nav class="bg-jump" aria-label="{T("On this page", "इस पेज पर")}"><a href="#steps">{T("5 steps", "5 स्टेप")}</a><a href="#chooser">{T("Phone checker", "फोन चेकर")}</a><a href="#specs">{T("What each spec means", "हर स्पेसिफिकेशन का मतलब")}</a><a href="#see-the-difference">{T("See the difference", "फ़र्क़ देखें")}</a><a href="#uses">{T("By use", "इस्तेमाल के हिसाब से")}</a><a href="#before-you-pay">{T("Before you pay", "पैसे देने से पहले")}</a><a href="#examples">{T("Examples", "उदाहरण")}</a><a href="#faq">{T("FAQ", "सवाल-जवाब")}</a></nav>
<section id="steps" class="bg-steps"><h2>{T("The 5 steps", "5 स्टेप")}</h2><ol>{steps}</ol></section>
{chooser}
{budget_example(hi)}
<section id="specs"><h2>{T("What each spec means, and how much is enough", "हर स्पेसिफिकेशन का मतलब, और कितना काफ़ी है")}</h2>
<p class="bg-muted">{T('"Good for most people" is our editorial guide, not a test result. Always confirm the exact figure on the maker&#39;s page.', '"ज़्यादातर लोगों के लिए काफ़ी" हमारी संपादकीय सलाह है, टेस्ट का नतीजा नहीं। सही आँकड़ा हमेशा कंपनी के पेज पर मिलाएँ।')}</p>
<div class="bg-table-wrap"><table class="bg-table bg-spec-table"><thead><tr>{"".join(f'<th scope="col">{esc(h)}</th>' for h in spec_heads)}</tr></thead><tbody>{spec_rows}</tbody></table></div>{guide_markup(hi)}</section>
{visuals(hi)}
<section id="uses"><h2>{T("Match the phone to your use", "इस्तेमाल के हिसाब से फोन चुनें")}</h2><div class="bg-table-wrap"><table class="bg-table bg-use-table"><thead><tr><th scope="col">{T("If you mainly want", "अगर आपको मुख्य रूप से चाहिए")}</th><th scope="col">{T("Focus on", "इन पर ध्यान दें")}</th><th scope="col"></th></tr></thead><tbody>{use_rows}</tbody></table></div></section>
<section id="before-you-pay" class="bg-before"><h2>{T("Before you pay: 10-point checklist", "पैसे देने से पहले: 10 बातों की चेकलिस्ट")}</h2><p class="bg-muted">{T("Tick each item on the store page. Print this page or keep it open while you shop.", "स्टोर पेज पर हर बात टिक करें। यह पेज प्रिंट कर लें या ख़रीदते समय खुला रखें।")}</p><ol class="bg-checklist" data-store="cw-bg-checklist-{T("en", "hi")}">{checklist}</ol><p class="bg-muted bg-saved" hidden>{T("Your ticks are saved on this device.", "आपके टिक इसी डिवाइस पर सेव हैं।")} <button type="button" class="bg-clear">{T("Clear", "हटाएँ")}</button></p></section>
<section id="examples"><h2>{T("The checks applied to six phones", "छह फोन पर ये चेक लगाकर देखें")}</h2>
<p class="bg-count-note">{esc(counting)}</p>
<div class="bg-examples">{example_cards(phones, destination, hi)}</div>
<p class="bg-muted">{T('Store links: "Go to" opens a product page we matched to this exact phone; the others open a search for the model on that store, so confirm the variant there. As an Amazon Associate we earn from qualifying purchases.', 'स्टोर लिंक: "पर जाएँ" वाला लिंक इसी फोन का मिलाया हुआ प्रोडक्ट पेज खोलता है; बाक़ी लिंक उस स्टोर पर मॉडल की सर्च खोलते हैं, इसलिए वहाँ वेरिएंट मिला लें। Amazon Associate के रूप में हम योग्य ख़रीद पर कमाई करते हैं।')}</p></section>
<section id="faq"><h2>{T("Frequently asked questions", "अक्सर पूछे जाने वाले सवाल")}</h2>{faq}</section>
<section><h2>{T("Sources", "स्रोत")}</h2><ul>{sources}</ul><p class="bg-muted">{T("Phone facts in the checker come from each phone&#39;s research record on Coupon World, where every specification links to the maker&#39;s page.", "चेकर में फोन की जानकारी Coupon World पर हर फोन के रिसर्च रिकॉर्ड से आती है, जहाँ हर स्पेसिफिकेशन कंपनी के पेज से जुड़ी है।")}</p></section>
</article>'''
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": h1, "url": SITE + route,
         "dateModified": UPDATED, "inLanguage": T("en-IN", "hi-IN"),
         "publisher": {"@type": "Organization", "name": "Coupon World", "url": SITE + "/"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": T("Home", "होम"), "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": T("Buying guides", "ख़रीदारी गाइड"), "item": SITE + T("/guides/", "/hi/guides/phone-budget-guides/")},
            {"@type": "ListItem", "position": 3, "name": T("Smartphone buying guide", "स्मार्टफोन ख़रीदारी गाइड"), "item": SITE + route}]},
        {"@type": "ItemList", "name": T("Phones the guide's checks are applied to", "जिन फोन पर गाइड के चेक लगाए गए"),
         "itemListElement": [{"@type": "ListItem", "position": i, "name": p["name"], **({"url": SITE + p["url"]} if p.get("url") else {})}
                             for i, p in enumerate((x for x in (next((q for q in phones if q["name"].casefold() == n.casefold()), None) for n, _ in EXAMPLES) if x), 1)]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq_items]},
    ]}
    title = T("Smartphone buying guide India: choose in 5 steps", "स्मार्टफोन कैसे चुनें: 5 स्टेप गाइड, ₹25,000 तक के फोन के साथ")
    description = T("How to choose a smartphone in India: what RAM, storage, battery, display, camera, 5G bands and updates "
                    "you need, a 10-point checklist, and a checker that applies it to real phones.",
                    "भारत में सही स्मार्टफोन कैसे चुनें: कितनी RAM, स्टोरेज, बैटरी, डिस्प्ले, कैमरा, 5G बैंड और अपडेट चाहिए, "
                    "10 बातों की चेकलिस्ट, और असली फोन पर लगने वाला चेकर।")
    alternates = (f'<link rel="alternate" hreflang="en-IN" href="{SITE + ROUTE}"><link rel="alternate" hreflang="hi-IN" href="{SITE + HI_ROUTE}">'
                  f'<link rel="alternate" hreflang="x-default" href="{SITE + ROUTE}">')
    return f'''<!doctype html><html lang="{T("en-IN", "hi-IN")}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | Coupon World</title><meta name="description" content="{esc(description)}">
<link rel="canonical" href="{SITE + route}">{alternates}<meta name="robots" content="index,follow,max-snippet:-1">
<meta property="og:type" content="article"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{SITE + route}">
<link rel="stylesheet" href="/assets/phone-guides.css?v=compact-catalogue-20261205"><link rel="stylesheet" href="/assets/cw-buying-guide.css?v=20261208-wc">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False).replace("<", "\\u003c")}</script>
<script defer src="/assets/pilot-analytics.js?v=site-20261206" data-cw-ga-id="G-921WL91ZGW"></script>
<script defer src="/assets/cw-phone-chooser.js?v=20261208-wc"></script></head>
<body><header><nav aria-label="{T("Main navigation", "मुख्य नेविगेशन")}"><a href="/">Coupon World</a><a href="{T("/phones/", "/hi/phones/")}">{T("Phone specifications", "फोन स्पेसिफिकेशन")}</a><a href="{T("/guides/", "/hi/guides/phone-budget-guides/")}">{T("Buying guides", "ख़रीदारी गाइड")}</a><a href="/compare/">{T("Compare", "तुलना")}</a><a href="{other}" lang="{T("hi", "en")}">{T("हिंदी", "English")}</a></nav></header>
<main id="main" class="bg-main">{body}</main>
<footer><p>{T("Editorial guide based on manufacturer specifications. No hands-on testing or live price is claimed.", "कंपनी की स्पेसिफिकेशन पर आधारित संपादकीय गाइड। हाथ से टेस्ट या लाइव क़ीमत का दावा नहीं है।")} As an Amazon Associate I earn from qualifying purchases. <a href="/guides/about-coupon-world/">{T("About and privacy", "हमारे बारे में और प्राइवेसी")}</a></p></footer></body></html>'''


def homepage_block() -> str:
    """The same checker, opened from the homepage."""
    return ('<section class="container bg-home" id="phone-checker"><h2>Not sure which phone to buy?</h2>'
            '<p>Answer 3 quick questions — budget, main use and must-haves — and see which phones meet each check, '
            'using what the makers have published.</p>'
            '<p><a class="bg-home-cta" href="/guides/smartphone-buying-guide/#chooser">Start the 3-step phone checker →</a> '
            '<a href="/guides/smartphone-buying-guide/#specs">What each spec means</a> '
            '<a href="/hi/guides/smartphone-buying-guide/" lang="hi">हिंदी में गाइड</a></p></section>')


def publish_buying_guide(destination: Path) -> None:
    phones = publish_chooser_data(destination)
    target = destination / ROUTE.strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page(phones, destination), encoding="utf-8")
    hi_target = destination / HI_ROUTE.strip("/") / "index.html"
    hi_target.parent.mkdir(parents=True, exist_ok=True)
    hi_target.write_text(page(phones, destination, hi=True), encoding="utf-8")
    sitemap = destination / "sitemap.xml"
    if sitemap.is_file():
        xml = sitemap.read_text(encoding="utf-8")
        loc = f"<loc>{SITE + HI_ROUTE}</loc>"
        if loc not in xml and "</urlset>" in xml:
            sitemap.write_text(xml.replace("</urlset>", f"<url>{loc}<lastmod>{UPDATED}</lastmod></url></urlset>", 1), encoding="utf-8")
    home = destination / "index.html"
    text = home.read_text(encoding="utf-8")
    if 'id="phone-checker"' not in text and "</main>" in text:
        home.write_text(text.replace("</main>", homepage_block() + "</main>", 1), encoding="utf-8")
    print(f"Smartphone buying guide rebuilt with checker over {len(phones)} phones")

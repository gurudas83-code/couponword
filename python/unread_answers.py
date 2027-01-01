"""Rewrites answers Google has found but not opened, one buyer decision at a time.

Phone questions and accessories, the first twenty rows of the "Discovered - currently
not indexed" export of 24 Dec 2026. Price sites list every phone that matches a
filter. These pages name a few, say who should skip each, and add the one thing
the lists leave out: hours from a single lab, body width, or what a charger does
with the phone you own. Figures in the picks are compared with the recorded
specifications by test_unread_answers.py.
"""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

from python import budget_picks as bp
from python.focus_pages import LINK, _file, esc, retitle
from python.front_price_photo import photo
from python.phone_fact_pages import day
from python.under_30k_picks import CSS as PICK_CSS
from python import unread_answers_design as design

REVIEWED = "2026-12-24"
# Picks changed after the first review: three phones were sold out or far above budget.
REVISED = dict.fromkeys(("/answers/5000mah-battery-phone-under-20000/", "/answers/6000mah-battery-phone-under-20000/",
                         "/answers/7000mah-battery-phone-under-30000/", "/answers/camera-mast-hona-chahiye-20k-tak/"), "2026-12-25")
# Redmi Note 15 rose above the budget; the OnePlus Nord CE4, Redmi Note 13 Pro and Edge 60 Fusion were sold out.
REVISED |= dict.fromkeys(("/answers/camera-mast-hona-chahiye-20k-tak/", "/answers/camera-sabse-acha-under-30k/"), "2026-12-28")
CSS = """<style>.cw-ua{margin:24px 0}.cw-ua table{width:100%;min-width:0;table-layout:fixed;border-collapse:collapse;background:#fff;color:#10283a}
.cw-ua th,.cw-ua td{padding:.55rem .5rem;border:1px solid #d6e4e1;text-align:left;vertical-align:top;white-space:normal;overflow-wrap:anywhere;font-size:.95rem}
.cw-ua thead th{background:#e8f3f0;color:#10283a}.cw-ua caption{text-align:left;padding:0 0 .5rem;font-size:.9rem}
.cw-ua-all{margin:20px 0}.cw-ua-all summary{cursor:pointer;font-weight:700;padding:.6rem 0}</style>"""

KEYS = {**bp.PHONES, "OnePlus N6 Lite": "oneplus|n6 lite",
        "Motorola Edge 60 Fusion": "motorola|edge 60 fusion", "OPPO K13 Turbo 5G": "oppo|k13 turbo 5g", "Samsung Galaxy A36 5G": "samsung|galaxy a36 5g",
        "realme 16 5G": "realme|16 5g", "Redmi Note 13 5G": "redmi|note 13 5g", "vivo T5x 5G": "vivo|t5x 5g", "realme 14x 5G": "page|realme-14x-5g",
        "realme P4s 5G": "realme|p4s 5g", "POCO X8 5G": "poco|x8 5g", "vivo T5 Pro 5G": "vivo|t5 pro 5g", "OnePlus Nord 5": "oneplus|nord 5",
        "Samsung Galaxy A56 5G": "samsung|galaxy a56 5g", "OnePlus Nord CE4": "oneplus|nord ce4",
        "Redmi Note 13 Pro 5G": "redmi|note 13 pro 5g", "CMF Phone 1": "cmf|phone 1", "Moto G45 5G": "motorola|moto g45 5g", "POCO F6 5G": "poco|f6 5g",
        "Infinix Note 40 5G": "infinix|note 40 5g", "Samsung Galaxy F70 5G": "samsung|galaxy f70 5g"}

NINE1 = "https://www.91mobiles.com/"
LAB = {  # 91mobiles' own PCMark run, 100% to 20%, read 24 Dec 2026: minutes, page
    "realme P3": (6000, "12 h 44 min", NINE1 + "realme-p3-price-in-india?ty=benchmark-scores"),
    "vivo T4x 5G": (6500, "14 h 11 min", NINE1 + "vivo-t4x-price-in-india?ty=benchmark-scores"),
    "iQOO Z10x 5G": (6500, "14 h 21 min", NINE1 + "iqoo-z10x-price-in-india?ty=benchmark-scores"),
    "Redmi 15 5G": (7000, "14 h 54 min", NINE1 + "reviews/redmi-15-5g-review/"),
    "Samsung Galaxy F70e 5G": (6000, "12 h 51 min", NINE1 + "samsung-galaxy-f70e-price-in-india?ty=benchmark-scores"),  # read 25 Dec 2026
    "realme P4x": (7000, "17 h 38 min", NINE1 + "realme-p4x-price-in-india?ty=benchmark-scores"),
    "realme P4R 5G": (8000, "15 h 55 min", NINE1 + "reviews/top-5-battery-life-phones-under-rs-30000-november-2026/"),
    "OnePlus N6 5G": (8000, "18 h 17 min", NINE1 + "oneplus-n6-5g-price-in-india?ty=benchmark-scores"),
    "realme P4s 5G": (8000, "20 h 30 min", NINE1 + "compare/vivo/T5+Pro/vs/realme/P4s+5G.html"),
    "vivo T5 Pro 5G": (9020, "18 h 39 min", NINE1 + "vivo-t5-pro-price-in-india?ty=benchmark-scores"),
    "POCO X8 5G": (9000, "18 h 27 min", NINE1 + "poco-x8-5g-price-in-india"),
    "OPPO K13 Turbo 5G": (7000, "12.4 h", NINE1 + "reviews/oppo-k13-turbo-5g-review/"),
    "OnePlus Nord 5": (6800, "11 h 50 min", NINE1 + "oneplus-nord-5-price-in-india?ty=benchmark-scores"),
    "POCO X7 Pro 5G": (6550, "14 h 53 min", NINE1 + "poco-x7-pro-price-in-india"),
}

# Looked for in the same lab's own pages and shown there as "N/A". A page may say
# "we found no result" only for a phone listed here, with the day and place we looked.
NOT_TESTED = {
    "vivo T5x 5G": ("2026-12-24", NINE1 + "compare/vivo/T5x/vs/OnePlus/N6+5G.html"),
    "Samsung Galaxy M17e 5G": ("2026-12-24", NINE1 + "compare/Samsung/Galaxy+M17/vs/Samsung/Galaxy+M17e+5G.html"),
}

# Reused picks: the same phone gets the same words only where the need is the same.
P3 = ("realme P3", ("AMOLED with a big battery", "बड़ी बैटरी के साथ AMOLED"),
      ("AMOLED 120 Hz screen, Snapdragon 6 Gen 4 chip and a 6000 mAh battery with 45 W charging.",
       "AMOLED 120 Hz स्क्रीन, Snapdragon 6 Gen 4 चिप और 45 W चार्जिंग वाली 6000 mAh बैटरी।"),
      ("you want an ultrawide camera; it does not have one.", "आपको अल्ट्रावाइड कैमरा चाहिए; इसमें नहीं है।"))
M7 = ("POCO M7 Pro 5G", ("Least money, steadier photos", "सबसे कम पैसे, हाथ हिलने पर भी साफ़ फ़ोटो"),
      ("AMOLED 120 Hz screen, OIS on the main camera and 45 W charging.", "AMOLED 120 Hz स्क्रीन, मुख्य कैमरे में OIS और 45 W चार्जिंग।"),
      ("you are out from morning to night; 5110 mAh is the smallest battery on this page.", "आप सुबह से रात तक बाहर रहते हैं; 5110 mAh इस पेज की सबसे छोटी बैटरी है।"))
X7 = ("POCO X7 Pro 5G", ("Fastest for games", "गेम के लिए सबसे तेज़"),
      ("The strongest chip on this page (Dimensity 8400-Ultra), a 6550 mAh battery and 90 W charging.",
       "इस पेज की सबसे ताक़तवर चिप (Dimensity 8400-Ultra), 6550 mAh बैटरी और 90 W चार्जिंग।"),
      ("you will keep the phone five years or more; it was launched with 4 years of security updates.", "आप फ़ोन पाँच साल या ज़्यादा चलाएँगे; इसमें लॉन्च से 4 साल के security update हैं।"))
N3 = ("Nothing Phone (3a)", ("Longest updates for less money", "कम पैसे में लंबे अपडेट"),
      ("6 years of security updates from launch, OIS and 50 W charging. Its screen flickers at 2,160 Hz when dimmed, which is fast for this price.",
       "लॉन्च से 6 साल के security update, OIS और 50 W चार्जिंग। मद्धम करने पर इसकी स्क्रीन 2,160 Hz पर झपकती है, जो इस दाम में तेज़ है।"),
      ("you play heavy games; the POCO’s chip is much faster.", "आप भारी गेम खेलते हैं; POCO की चिप काफ़ी तेज़ है।"))
EDGE = ("Motorola Edge 60 Fusion", ("Light in the hand, rated against water", "हाथ में हल्का, पानी से बचाव की रेटिंग"),
        ("IP68 and IP69 rated, 180 g, OIS and 68 W charging. The version we checked has 256 GB of storage.",
         "IP68 और IP69 रेटिंग, 180 ग्राम वज़न, OIS और 68 W चार्जिंग। हमारे देखे वेरिएंट में 256 GB जगह है।"),
        ("you are away from a charger all day; it ran 11 h 2 min in 91mobiles’ test, which is short.", "आप दिन भर चार्जर से दूर रहते हैं; 91mobiles के टेस्ट में यह 11 घंटे 2 मिनट चला, जो कम है।"))
K13 = ("OPPO K13 Turbo 5G", ("Long gaming sessions", "देर तक गेमिंग"),
       ("A built-in cooling fan, the quick Dimensity 8450 chip and an AMOLED screen, with a 7000 mAh battery and 80 W charging.",
        "अंदर ही ठंडा करने वाला पंखा, तेज़ Dimensity 8450 चिप और AMOLED स्क्रीन, साथ में 7000 mAh बैटरी और 80 W चार्जिंग।"),
       ("you are buying for battery hours; it ran only 12.4 hours in 91mobiles’ test, short for a battery this big.", "आप बैटरी के घंटों के लिए ले रहे हैं; 91mobiles के टेस्ट में यह सिर्फ़ 12.4 घंटे चला, जो इतनी बड़ी बैटरी के लिए कम है।"))
T4X = ("vivo T4x 5G", ("Best balance of speed and hours", "तेज़ी और बैटरी का सबसे अच्छा मेल"),
       ("6500 mAh battery, 44 W charging and a Dimensity 7300 chip. The version we checked has 8 GB of RAM.",
        "6500 mAh बैटरी, 44 W चार्जिंग और Dimensity 7300 चिप। हमारे देखे वेरिएंट में 8 GB RAM है।"),
       ("you want an AMOLED screen; this one is LCD.", "आपको AMOLED स्क्रीन चाहिए; इसमें LCD है।"))
M17E = ("Samsung Galaxy M17e 5G", ("For parents who keep a phone for years", "माता-पिता के लिए, जो फ़ोन सालों चलाते हैं"),
        ("6000 mAh battery and 6 years of security updates from launch.", "6000 mAh बैटरी और लॉन्च से 6 साल के security update।"),
        ("you want speed; the version we checked has 4 GB of RAM and it charges at 25 W.", "आपको तेज़ी चाहिए; हमारे देखे वेरिएंट में 4 GB RAM है और चार्जिंग 25 W की है।"))
N6L = ("OnePlus N6 Lite", ("Most battery for calls and WhatsApp", "कॉल और WhatsApp के लिए सबसे बड़ी बैटरी"),
       ("7000 mAh battery, the largest on this page, and a separate slot for a memory card.", "7000 mAh बैटरी, जो इस पेज पर सबसे बड़ी है, और मेमोरी कार्ड के लिए अलग जगह।"),
       ("you want 5G or quick charging; it is a 4G phone, charges at 15 W, and the version we checked has 64 GB.", "आपको 5G या तेज़ चार्जिंग चाहिए; यह 4G फ़ोन है, चार्जिंग 15 W की है और हमारे देखे वेरिएंट में 64 GB जगह है।"))
M7S = (M7[0], ("Lighter, with steadier photos", "हल्का, हाथ हिलने पर भी साफ़ फ़ोटो"), M7[2], M7[3])
P4X = ("realme P4x", ("Best mix of hours and speed", "बैटरी और तेज़ी का सबसे अच्छा मेल"),
       ("7000 mAh battery, 45 W charging and a Dimensity 7400 Ultra chip. It ran within an hour of the 8000 mAh OnePlus in the test below.",
        "7000 mAh बैटरी, 45 W चार्जिंग और Dimensity 7400 Ultra चिप। नीचे के टेस्ट में यह 8000 mAh वाले OnePlus से एक घंटे से भी कम पीछे रहा।"),
       ("you want an AMOLED screen; this one is LCD.", "आपको AMOLED स्क्रीन चाहिए; इसमें LCD है।"))
N6 = ("OnePlus N6 5G", ("Longest measured runtime here", "यहाँ मापा गया सबसे लंबा समय"),
      ("8000 mAh battery with 45 W charging and an IP65 rating.", "45 W चार्जिंग वाली 8000 mAh बैटरी और IP65 रेटिंग।"),
      ("you keep many apps open; the version we checked has 4 GB of RAM.", "आप कई ऐप साथ चलाते हैं; हमारे देखे वेरिएंट में 4 GB RAM है।"))
T5X = ("vivo T5x 5G", ("Rough work, dust and water", "धूल, पानी और मेहनत वाला काम"),
       ("IP68 and IP69 rated, with a 7200 mAh battery and 44 W charging.", "IP68 और IP69 रेटिंग, 7200 mAh बैटरी और 44 W चार्जिंग।"),
       ("you want AMOLED or OIS; it has neither.", "आपको AMOLED या OIS चाहिए; इसमें दोनों नहीं हैं।"))
A36 = ("Samsung Galaxy A36 5G", ("Samsung service and six years", "Samsung की सर्विस और छह साल"),
       ("6 years of security updates from launch, IP67, OIS and a Super AMOLED screen.", "लॉन्च से 6 साल के security update, IP67, OIS और Super AMOLED स्क्रीन।"),
       ("you want speed for the money; cheaper phones on this page have faster chips.", "आपको पैसे के हिसाब से तेज़ी चाहिए; इसी पेज के सस्ते फ़ोन की चिप तेज़ है।"))
R16 = ("realme 16 5G", ("Smallest screen here, big battery", "यहाँ सबसे छोटी स्क्रीन, बैटरी बड़ी"),
       ("A 6.57-inch screen and 183 g, yet it holds a 7000 mAh battery with 60 W charging.",
        "6.57 इंच स्क्रीन और 183 ग्राम, फिर भी 60 W चार्जिंग वाली 7000 mAh बैटरी।"),
       ("you play heavy games; its Dimensity 6400 Turbo chip is a basic one for this price.", "आप भारी गेम खेलते हैं; इस दाम में इसकी Dimensity 6400 Turbo चिप साधारण है।"))
RN13 = ("Redmi Note 13 5G", ("Lightest, for the least money", "सबसे हल्का, सबसे कम दाम"),
        ("174 g and under 75 mm wide, with an AMOLED screen and 33 W charging.", "174 ग्राम और 75 mm से कम चौड़ा, AMOLED स्क्रीन और 33 W चार्जिंग।"),
        ("you want years of updates; it is a 2024 phone, so ask how long support still runs.", "आपको कई साल अपडेट चाहिए; यह 2024 का फ़ोन है, इसलिए पूछ लें कि अपडेट कब तक हैं।"))
X7C = ("POCO X7 Pro 5G", ("Real power without the bulk", "ताक़तवर, पर बहुत भारी नहीं"),
       ("195 g with the Dimensity 8400-Ultra chip and a 6550 mAh battery. Phones this powerful are often heavier.",
        "195 ग्राम में Dimensity 8400-Ultra चिप और 6550 mAh बैटरी। इतने ताक़तवर फ़ोन अक्सर इससे भारी होते हैं।"),
       ("weight tires your hand; the Redmi here is 21 g lighter.", "भारी फ़ोन से हाथ थकता है; यहाँ वाला Redmi 21 ग्राम हल्का है।"))
EDGEC = ("Motorola Edge 60 Fusion", ("Light, with water protection", "हल्का और पानी से बचाव वाला"), EDGE[2],
         ("you watch the width; we have no recorded width for it, so hold one first.", "आपके लिए चौड़ाई ज़रूरी है; इसकी चौड़ाई हमारे पास दर्ज नहीं, पहले हाथ में लेकर देखें।"))


def table(head, rows, caption: str) -> str:
    top = "".join(f'<th scope="col">{h}</th>' for h in head)
    body = "".join(f'<tr><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in rows)
    return f"<table><caption>{caption}</caption><thead><tr>{top}</tr></thead><tbody>{body}</tbody></table>"


def lab_table(names, hi: bool) -> str:
    rows = [(esc(n), f"{LAB[n][0]:,} mAh", LINK(LAB[n][2], LAB[n][1])) for n in names]
    head = ("फ़ोन", "बैटरी", "टेस्ट में कितना चला") if hi else ("Phone", "Battery", "Ran in the test")
    cap = ("91mobiles का एक ही तरह का PCMark टेस्ट, 100% से 20% तक। घंटे छूने पर उनका पेज खुलेगा। यह तुलना के लिए है, आपके दिन की गारंटी नहीं।" if hi else
           "One lab, one test: 91mobiles’ PCMark run from 100% down to 20%. Each time links to their page. Use it to compare phones, not to predict your day.")
    return table(head, rows, cap)


def flicker(hi: bool) -> str:
    aa = "https://www.androidauthority.com/pixel-10-pwm-display-explained-3572946/"
    if hi:
        return ('<h2>रात में आँखें थकती हैं? यह बात स्पेसिफिकेशन लिस्ट नहीं बताती</h2>'
                '<p>AMOLED स्क्रीन कम रोशनी पर बहुत तेज़ी से जलती-बुझती है। ज़्यादातर लोगों को फ़र्क नहीं पड़ता, पर कुछ लोगों को सिरदर्द या आँखों में थकान होती है। 120 Hz अलग चीज़ है, उससे इसका पता नहीं चलता।</p>'
                f'<p>इसे PWM कहते हैं और ज़्यादा संख्या बेहतर मानी जाती है। {LINK(aa, "Android Authority")} के मुताबिक Nothing Phone (3a) में यह 2,160 Hz है।</p>'
                '<p><strong>दुकान पर 1 मिनट का टेस्ट:</strong> फ़ोन की ब्राइटनेस सबसे कम करें, सफ़ेद पेज खोलें और दो-तीन मिनट पढ़ें। आँखों पर ज़ोर लगे तो वह फ़ोन आपके लिए नहीं है, चाहे स्पेसिफिकेशन कितनी भी अच्छी हो।</p>')
    return ('<h2>Do your eyes tire at night? Spec lists skip this</h2>'
            '<p>An AMOLED screen switches on and off very fast when you dim it. Most people never notice. Some get headaches or tired eyes. The 120 Hz figure is a different thing and tells you nothing about it.</p>'
            f'<p>The term to look for is PWM, and a higher number is generally easier on the eyes. {LINK(aa, "Android Authority")} puts the Nothing Phone (3a) at 2,160 Hz.</p>'
            '<p><strong>Test it in the shop:</strong> drop the brightness to the lowest level, open a white page and read for two or three minutes. If your eyes strain, that phone is wrong for you, however good its specifications are.</p>')


def amoled25(hi: bool) -> str:
    cmp_ = NINE1 + "compare/POCO/X7+Pro/vs/Nothing/Phone+3a.html"
    if hi:
        return flicker(hi) + ('<h2>POCO या Nothing: असली फ़र्क क्या है?</h2>'
            f'<p>{LINK(cmp_, "91mobiles")} के Geekbench मल्टी-कोर टेस्ट में POCO X7 Pro को 6,304 और Nothing Phone (3a) को 3,265 अंक मिले। यानी गेम और भारी ऐप में POCO बहुत आगे है। WhatsApp, YouTube और UPI में यह फ़र्क कम दिखेगा; वहाँ Nothing के दो साल ज़्यादा के अपडेट ज़्यादा काम आएँगे।</p>'
            '<p>₹30,000 तक जा सकते हैं? <a href="/hi/answers/120hz-amoled-phone-under-30000/">देखें कि ज़्यादा पैसे में क्या मिलता है</a>।</p>')
    return flicker(hi) + ('<h2>POCO or Nothing: what is the real difference?</h2>'
        f'<p>In {LINK(cmp_, "91mobiles’ Geekbench multi-core comparison")} the POCO X7 Pro scored 6,304 and the Nothing Phone (3a) 3,265. For games and heavy apps the POCO is far ahead. On WhatsApp, YouTube and UPI you will hardly see it, and the Nothing’s two extra years of updates matter more.</p>'
        '<p>Can you go up to ₹30,000? <a href="/answers/120hz-amoled-phone-under-30000/">See what the extra money buys</a>.</p>')


def amoled30(hi: bool) -> str:
    if hi:
        rows = (("गेम", "POCO X7 Pro", "नहीं। ₹25,000 से कम वाला वेरिएंट काफ़ी है"), ("पानी से बचाव और हल्का वज़न", "Motorola Edge 60 Fusion", "हाँ"),
                ("लगातार घंटों गेमिंग", "OPPO K13 Turbo, पंखे की वजह से", "हाँ"), ("सबसे लंबे अपडेट", "Nothing Phone (3a)", "नहीं। Samsung A36 में भी छह साल ही हैं"))
        return ('<h2>₹25,000 की जगह ₹30,000 देना कब सही है?</h2>' + table(("आपको क्या चाहिए", "फ़ोन", "ज़्यादा पैसा दें?"), rows, "हमारी जाँच के दामों पर हमारी राय।")
                + '<p>बजट ₹25,000 पर रोकना है तो <a href="/hi/answers/120hz-amoled-phone-under-25000/">वहाँ की चार पसंद</a> देखें।</p>' + flicker(hi))
    rows = (("Games", "POCO X7 Pro", "No. The version under ₹25,000 is enough"), ("Water protection in a light body", "Motorola Edge 60 Fusion", "Yes"),
            ("Hours of gaming at a stretch", "OPPO K13 Turbo, for its fan", "Yes"), ("The longest updates", "Nothing Phone (3a)", "No. The Samsung A36 also gets six years"))
    return ('<h2>When is ₹30,000 better spent than ₹25,000?</h2>' + table(("You want", "Phone", "Pay more?"), rows, "Our view, at the prices we checked.")
            + '<p>Stopping at ₹25,000? See <a href="/answers/120hz-amoled-phone-under-25000/">our four picks there</a>.</p>' + flicker(hi))


WIDTHS = (("Samsung Galaxy S24", "6.2″", "70.6 mm", "167 g"), ("Google Pixel 7a", "6.1″", "72.9 mm", "193.5 g"), ("Google Pixel 10a", "6.3″", "73 mm", "183 g"),
          ("Redmi Note 13 5G", "6.67″", "75 mm", "174 g"), ("realme 16 5G", "6.57″", "75.1 mm", "183 g"), ("Samsung Galaxy A56 5G", "6.7″", "77.5 mm", "198 g"),
          ("Samsung Galaxy M47 5G", "6.7″", "78.2 mm", "206 g"))


def compact(hi: bool) -> str:
    if hi:
        return ('<h2>स्क्रीन नहीं, चौड़ाई देखें</h2><p>अंगूठा दूसरे किनारे तक पहुँचेगा या नहीं, यह फ़ोन की चौड़ाई से तय होता है। 6.67 इंच वाला Redmi Note 13, 6.57 इंच वाले realme 16 से ज़्यादा चौड़ा नहीं है।</p>'
                + table(("फ़ोन", "स्क्रीन", "चौड़ाई", "वज़न"), WIDTHS, "कंपनियों के बताए माप, कम से ज़्यादा चौड़ाई के क्रम में। Galaxy S24 और Pixel तुलना के लिए हैं; ये हमारी पसंद में नहीं हैं।")
                + '<p><strong>घर पर करें:</strong> अपने अभी के फ़ोन की चौड़ाई स्केल से नापें। वह ठीक लगता है तो उससे 2 mm से ज़्यादा चौड़ा फ़ोन न लें। कवर लगाने पर चौड़ाई और बढ़ती है।</p>'
                '<h2>सच में छोटा फ़ोन चाहिए तो?</h2><p>हमारी जाँच में ₹40,000 से कम में 6.3 इंच या उससे छोटा कोई नया Android फ़ोन ताज़ा दाम के साथ नहीं मिला। दो रास्ते हैं: सेल में <a href="/hi/phones/google-pixel-9a/">Pixel 9a</a> (6.3 इंच) का दाम देखें, या 6.1 इंच का <a href="/hi/phones/google-pixel-8a/">Pixel 8a</a> सीलबंद और बिल के साथ मिले तो सोचें। दोनों में Google ने लॉन्च से सात साल के अपडेट बताए हैं।</p>')
    return ('<h2>Check the width, not the screen size</h2><p>Whether your thumb reaches the far edge depends on how wide the body is. The 6.67-inch Redmi Note 13 is no wider than the 6.57-inch realme 16.</p>'
            + table(("Phone", "Screen", "Width", "Weight"), WIDTHS, "Maker figures, narrowest first. The Galaxy S24 and the Pixels are there for comparison; they are not our picks.")
            + '<p><strong>Try this at home:</strong> measure the width of the phone you use now. If it feels right, avoid anything more than 2 mm wider. A case adds to it.</p>'
            '<h2>What if you want a truly small phone?</h2><p>We found no new Android phone of 6.3 inches or less with a fresh price under ₹40,000. Two routes are left: watch sales for the <a href="/phones/google-pixel-9a/">Pixel 9a</a> (6.3 inches), or consider the 6.1-inch <a href="/phones/google-pixel-8a/">Pixel 8a</a> if you find it sealed and with a bill. Google promised both seven years of updates from launch.</p>')


def five(hi: bool) -> str:
    rows = [("POCO M7 Pro 5G", "5,110 mAh", "45 W", "190 g"), ("Samsung Galaxy M17e 5G", "6,000 mAh", "25 W", "199 g"),
            ("vivo T4x 5G", "6,500 mAh", "44 W", "204–208 g"), ("OnePlus N6 Lite", "7,000 mAh", "15 W", "215 g")]
    if hi:
        return ('<h2>क्या 5,000 mAh काफ़ी है?</h2><p>हाँ, अगर आप दिन में एक बार चार्ज कर लेते हैं। ₹20,000 से कम में अब लगभग हर फ़ोन में इतनी बैटरी है, इसलिए सिर्फ़ इसे देखकर फ़ोन न चुनें। गेम, हॉटस्पॉट, कमज़ोर नेटवर्क या दिन भर बाहर का काम हो तो 6,000 mAh या उससे ऊपर जाएँ।</p>'
                + table(("फ़ोन", "बैटरी", "चार्जिंग", "वज़न"), rows, "कंपनियों के बताए आँकड़े। बड़ी बैटरी के साथ वज़न भी बढ़ता है।")
                + '<p>POCO से OnePlus पर जाने में बैटरी 1,890 mAh बढ़ती है और वज़न 25 ग्राम। लंबी कॉल करने वाले को यह वज़न महसूस होगा।</p>'
                '<p>ज़्यादा बैटरी ही चाहिए? <a href="/hi/answers/6000mah-battery-phone-under-20000/">₹20,000 से कम के 6,000 mAh+ फ़ोन और उनके टेस्ट के घंटे</a> देखें।</p>')
    return ('<h2>Is 5,000 mAh enough?</h2><p>Yes, if you can charge once a day. Almost every phone under ₹20,000 has that much now, so it is no reason to choose one. Go to 6,000 mAh or more if you play games, share a hotspot, live with weak signal or work outdoors all day.</p>'
            + table(("Phone", "Battery", "Charging", "Weight"), rows, "Maker figures. A bigger battery also means a heavier phone.")
            + '<p>Going from the POCO to the OnePlus adds 1,890 mAh and 25 g. Anyone who makes long calls will feel that weight.</p>'
            '<p>Need more battery? See <a href="/answers/6000mah-battery-phone-under-20000/">phones with 6,000 mAh or more under ₹20,000, with test hours</a>.</p>')


def six(hi: bool) -> str:
    t = lab_table(("realme P3", "Samsung Galaxy F70e 5G", "vivo T4x 5G", "iQOO Z10x 5G", "Redmi 15 5G"), hi)
    if hi:
        return ('<h2>किसकी बैटरी सच में ज़्यादा चली?</h2>' + t +
                '<p><strong>इससे क्या समझें:</strong> Redmi में iQOO से 500 mAh ज़्यादा है, पर वह सिर्फ़ 33 मिनट ज़्यादा चला। realme P3 सबसे पहले 20% पर पहुँचा, पर इन पाँचों में AMOLED स्क्रीन उसी में है। इसलिए 6,000 mAh के बाद स्क्रीन, RAM और अपडेट देखकर चुनें।</p>'
                '<p>Samsung M17e का इसी टेस्ट का नतीजा हमें नहीं मिला। Galaxy F70e की चिप और बैटरी उसके जैसी ही है, इसलिए उसका समय एक अंदाज़ा देता है।</p>'
                '<p><strong>iQOO Z10x और Redmi 15 अब पसंद में क्यों नहीं?</strong> 25 दिसंबर 2026 को Flipkart पर Z10x (6/128 GB) और Redmi 15 (8/256 GB) स्टॉक में ₹26,999 के मिले, जो इस बजट से ऊपर है।</p><p>बजट बढ़ा सकते हैं? <a href="/hi/answers/7000mah-battery-phone-under-30000/">₹30,000 से कम के 7,000 mAh+ फ़ोन</a> देखें।</p>')
    return ('<h2>Which one really lasted longer?</h2>' + t +
            '<p><strong>What this tells you:</strong> the Redmi has 500 mAh more than the iQOO but ran only 33 minutes longer. The realme P3 reached 20% first, yet it is the only one of these five with an AMOLED screen. Past 6,000 mAh, choose by screen, RAM and updates.</p>'
            '<p>We found no result from this test for the Samsung M17e. The Galaxy F70e has the same chip and battery size, so its time is a rough guide.</p>'
            '<p><strong>Why are the iQOO Z10x and Redmi 15 no longer picks?</strong> On 25 December 2026 the Z10x (6/128 GB) and Redmi 15 (8/256 GB) in stock on Flipkart cost ₹26,999 each, above this budget.</p><p>Can you spend more? See <a href="/answers/7000mah-battery-phone-under-30000/">phones with 7,000 mAh or more under ₹30,000</a>.</p>')


def seven(hi: bool) -> str:
    t = lab_table(("OnePlus N6 5G", "realme P4x", "realme P4R 5G", "Redmi 15 5G", "OPPO K13 Turbo 5G"), hi)
    if hi:
        return ('<h2>8,000 mAh हमेशा 7,000 से ज़्यादा नहीं चलता</h2>' + t +
                '<p><strong>इससे क्या समझें:</strong> 8,000 mAh वाला realme P4R, 7,000 mAh वाले realme P4x से करीब पौने दो घंटे कम चला। OPPO K13 Turbo की बैटरी P4x जितनी ही है, फिर भी वह करीब पाँच घंटे कम चला, क्योंकि तेज़ चिप ज़्यादा बिजली लेती है। सिर्फ़ mAh देखकर फ़ोन लेंगे तो यही ग़लती होगी।</p>'
                '<p>vivo T5x का इसी टेस्ट का नतीजा हमें नहीं मिला, इसलिए उसके घंटे नहीं लिखे।</p>'
                '<h2>चार्जिंग का समय भी जोड़ें</h2><p>91mobiles के मुताबिक 20% से 100% तक जाने में realme P4x को 1 घंटा 25 मिनट लगे और realme P4R को 1 घंटा 54 मिनट। रात में चार्ज करते हैं तो फ़र्क नहीं पड़ेगा; सुबह जल्दी में करते हैं तो पड़ेगा।</p>'
                '<p>बजट कम है? <a href="/hi/answers/6000mah-battery-phone-under-20000/">₹20,000 से कम के 6,000 mAh+ फ़ोन</a> देखें।</p>')
    return ('<h2>8,000 mAh does not always outlast 7,000</h2>' + t +
            '<p><strong>What this tells you:</strong> the 8,000 mAh realme P4R stopped about an hour and three quarters before the 7,000 mAh realme P4x. The OPPO K13 Turbo has as much battery as the P4x and ran about five hours less; its fast chip uses more power. Buying by mAh alone leads to exactly that mistake.</p>'
            '<p>We found no result from this test for the vivo T5x, so we give no hours for it.</p>'
            '<h2>Add the charging time</h2><p>91mobiles timed 20% to 100% at 1 h 25 min on the realme P4x and 1 h 54 min on the realme P4R. If you charge overnight it makes no difference. If you charge while getting ready for work, it does.</p>'
            '<p>Smaller budget? See <a href="/answers/6000mah-battery-phone-under-20000/">phones with 6,000 mAh or more under ₹20,000</a>.</p>')


# route: cap, picks, extra, titles, descriptions, headings, short answers; texts as (English, Hindi)
PAGES = {
    "/answers/120hz-amoled-phone-under-25000/": (25000, (X7, N3, P3, M7), amoled25,
        ("120 Hz AMOLED phones under ₹25,000: 4 picks, 1 eye test", "₹25,000 से कम के 120 Hz AMOLED फ़ोन: 4 पसंद"),
        ("Four 120 Hz AMOLED phones under ₹25,000, who should skip each, and a two-minute shop test if screens tire your eyes at night.",
         "₹25,000 से कम के चार 120 Hz AMOLED फ़ोन, किसे कौन सा नहीं लेना चाहिए, और रात में आँखें थकती हों तो दुकान पर करने का आसान टेस्ट।"),
        ("Which 120 Hz AMOLED phone should you buy under ₹25,000?", "₹25,000 से कम में कौन सा 120 Hz AMOLED फ़ोन लें?"),
        ("Take the POCO X7 Pro for games, the Nothing Phone (3a) to keep for years, and the realme P3 to save money. All four picks have AMOLED screens that refresh at 120 times a second.", "गेम के लिए POCO X7 Pro, सालों चलाने के लिए Nothing Phone (3a), और पैसे बचाने के लिए realme P3 लें। चारों में 120 Hz वाली AMOLED स्क्रीन है।")),
    "/answers/120hz-amoled-phone-under-30000/": (30000, (EDGE, K13, X7, N3, A36), amoled30,
        ("120 Hz AMOLED phones under ₹30,000: 5 picks, and when to pay less", "₹30,000 से कम के 120 Hz AMOLED फ़ोन: 5 पसंद, और कब कम ख़र्च करें"),
        ("Five 120 Hz AMOLED phones under ₹30,000 for water, long gaming, speed and updates, and the needs where ₹25,000 is already enough.",
         "₹30,000 से कम के पाँच 120 Hz AMOLED फ़ोन: पानी, देर तक गेमिंग, तेज़ी और लंबे अपडेट के लिए। और किन ज़रूरतों में ₹25,000 ही काफ़ी है।"),
        ("Which 120 Hz AMOLED phone should you buy under ₹30,000?", "₹30,000 से कम में कौन सा 120 Hz AMOLED फ़ोन लें?"),
        ("Spend the extra money only for water protection (Motorola Edge 60 Fusion) or a cooling fan for long matches (OPPO K13 Turbo). For ordinary games or long updates, cheaper phones do the job.", "ज़्यादा पैसा तभी दें जब पानी से बचाव (Motorola Edge 60 Fusion) या लंबे मैच के लिए पंखा (OPPO K13 Turbo) चाहिए। आम गेम या लंबे अपडेट के लिए सस्ते फ़ोन काफ़ी हैं।")),
    "/answers/40000-tak-compact-phone-mobile-daily-use/": (40000, (RN13, EDGEC, R16, X7C), compact,
        ("Compact phones under ₹40,000: 4 easy to hold", "₹40,000 से कम के कॉम्पैक्ट फ़ोन: पकड़ने में आसान 4 पसंद"),
        ("Truly small phones are hard to find under ₹40,000. Four lighter ones, a width table, and how to measure what fits your hand.",
         "₹40,000 से कम में सच में छोटा फ़ोन मिलना मुश्किल है। चार हल्के फ़ोन, चौड़ाई की टेबल, और अपने हाथ के लिए सही माप कैसे निकालें।"),
        ("Which phone under ₹40,000 is easiest to hold?", "₹40,000 से कम में हाथ में सबसे आसान फ़ोन कौन सा है?"),
        ("No pick here is truly small; all have screens above 6.5 inches. The Redmi Note 13 5G is the lightest at 174 g. The realme 16 has the smallest screen.", "यहाँ कोई फ़ोन सच में छोटा नहीं है; सबकी स्क्रीन 6.5 इंच से बड़ी है। इनमें Redmi Note 13 5G सबसे हल्का है, 174 ग्राम। सबसे छोटी स्क्रीन realme 16 की है।")),
    "/answers/5000mah-battery-phone-under-20000/": (20000, (M17E, T4X, N6L, M7S), five,
        ("Is 5000 mAh enough? 4 battery phones under ₹20,000", "क्या 5000 mAh काफ़ी है? ₹20,000 से कम के 4 फ़ोन"),
        ("When 5000 mAh is enough, when to go bigger, and what the extra battery weighs. Four phones under ₹20,000 and who should skip each.",
         "5000 mAh कब काफ़ी है, कब बड़ी बैटरी लें, और उससे वज़न कितना बढ़ता है। ₹20,000 से कम के चार फ़ोन, और किसे कौन सा नहीं लेना चाहिए।"),
        ("Is a 5000 mAh phone enough under ₹20,000?", "₹20,000 से कम में 5000 mAh का फ़ोन काफ़ी है?"),
        ("For one charge a day, yes. But several phones in this budget now give you 6000 mAh or more. Pick the Samsung Galaxy M17e for long updates or the vivo T4x for speed.", "दिन में एक बार चार्ज करते हैं तो हाँ। पर इस बजट के कई फ़ोन अब 6000 mAh या उससे बड़ी बैटरी देते हैं। लंबे अपडेट के लिए Samsung Galaxy M17e और तेज़ी के लिए vivo T4x लें।")),
    "/answers/6000mah-battery-phone-under-20000/": (20000, (T4X, M17E, P3), six,
        ("6000 mAh phones under ₹20,000: 3 picks and tested hours", "₹20,000 से कम के 6000 mAh फ़ोन: 3 पसंद और टेस्ट के घंटे"),
        ("Three phones with 6000 mAh or more under ₹20,000, how long five big-battery phones ran in one lab’s test, and who should skip each pick.",
         "₹20,000 से कम के 6000 mAh या बड़ी बैटरी वाले तीन फ़ोन, एक ही लैब के टेस्ट में पाँच फ़ोन कितने घंटे चले, और किसे कौन सा नहीं लेना चाहिए।"),
        ("Which 6000 mAh phone should you buy under ₹20,000?", "₹20,000 से कम में कौन सा 6000 mAh फ़ोन लें?"),
        ("The vivo T4x suits most people. The Samsung Galaxy M17e costs less and gets updates for longer. Take the realme P3 if an AMOLED screen matters more than hours.", "ज़्यादातर लोगों के लिए vivo T4x ठीक है। Samsung Galaxy M17e सस्ता है और उसमें अपडेट ज़्यादा साल मिलते हैं। घंटों से ज़्यादा AMOLED स्क्रीन ज़रूरी है तो realme P3 लें।")),
    "/answers/7000mah-battery-phone-under-30000/": (30000, (P4X, N6, K13, T5X), seven,
        ("7000 mAh phones under ₹30,000: why 8000 mAh can last less", "₹30,000 से कम के 7000 mAh फ़ोन: 8000 mAh भी कम क्यों चल सकता है"),
        ("Four phones with 7000 mAh or more under ₹30,000. In one lab’s test an 8000 mAh phone stopped before a 7000 mAh one. See which, and who should skip each.",
         "₹30,000 से कम के 7000 mAh या बड़ी बैटरी वाले चार फ़ोन। एक लैब के टेस्ट में 8000 mAh वाला फ़ोन 7000 mAh वाले से पहले रुका। जानें कौन सा।"),
        ("Which 7000 mAh phone should you buy under ₹30,000?", "₹30,000 से कम में कौन सा 7000 mAh फ़ोन लें?"),
        ("The realme P4x is the best all-round choice. Take the OnePlus N6 for the longest runtime. The OPPO K13 Turbo has an AMOLED screen but ran the shortest.", "सबसे संतुलित realme P4x है। सबसे लंबी बैटरी के लिए OnePlus N6 लें। OPPO K13 Turbo में AMOLED स्क्रीन है, पर वह सबसे कम चला।")),
}

# --- second ten ---------------------------------------------------------------

P4S = ("realme P4s 5G", ("Longest runtime we found, with AMOLED", "हमें मिला सबसे लंबा समय, AMOLED के साथ"),
       ("8000 mAh battery, 80 W charging, AMOLED screen and OIS. Rated IP68 and IP69.", "8000 mAh बैटरी, 80 W चार्जिंग, AMOLED स्क्रीन और OIS। रेटिंग IP68 और IP69।"),
       ("you want security updates beyond four years.", "आपको चार साल से ज़्यादा सिक्योरिटी अपडेट चाहिए।"))
X8 = ("POCO X8 5G", ("Huge battery for simple use", "सीधे-सादे काम के लिए बहुत बड़ी बैटरी"),
      ("9000 mAh battery with 67 W charging, an AMOLED screen and OIS.", "67 W चार्जिंग वाली 9000 mAh बैटरी, AMOLED स्क्रीन और OIS।"),
      ("you play heavy games; its Snapdragon 6s Gen 4 chip is made for lighter use.", "आप भारी गेम खेलते हैं; इसकी Snapdragon 6s Gen 4 चिप हल्के काम के लिए है।"))
T5P = ("vivo T5 Pro 5G", ("Biggest battery with water protection", "सबसे बड़ी बैटरी, पानी से बचाव के साथ"),
       ("9020 mAh battery with 90 W charging, rated IP68 and IP69, and 5 years of security updates from launch.",
        "90 W चार्जिंग वाली 9020 mAh बैटरी, IP68 और IP69 रेटिंग, और लॉन्च से 5 साल के security update।"),
       ("you want an ultrawide camera; it has none.", "आपको अल्ट्रावाइड कैमरा चाहिए; इसमें नहीं है।"))
NORD5 = ("OnePlus Nord 5", ("Power and long updates", "ताक़त और लंबे अपडेट"),
         ("Snapdragon 8s Gen 3 chip, a 6800 mAh battery with 80 W charging and 6 years of security updates from launch.",
          "Snapdragon 8s Gen 3 चिप, 80 W चार्जिंग वाली 6800 mAh बैटरी और लॉन्च से 6 साल के security update।"),
         ("hours matter more than speed; it ran the shortest of these four in 91mobiles’ test.", "तेज़ी से ज़्यादा घंटे ज़रूरी हैं; 91mobiles के टेस्ट में इन चारों में यह सबसे कम चला।"))
P4XB = (P4X[0], ("Save money, lose little battery", "पैसे बचाएँ, बैटरी में थोड़ा ही फ़र्क"),
        ("7000 mAh battery, 45 W charging and a Dimensity 7400 Ultra chip.", "7000 mAh बैटरी, 45 W चार्जिंग और Dimensity 7400 Ultra चिप।"), P4X[3])
N6B = (N6[0], ("Long hours for less money", "कम पैसे में लंबे घंटे"), N6[2], N6[3])
K13B = (K13[0], ("Fast chip with a cooling fan", "तेज़ चिप, साथ में पंखा"), K13[2], K13[3])
A56 = ("Samsung Galaxy A56 5G", ("Group photos and long updates", "ग्रुप फ़ोटो और लंबे अपडेट"),
       ("A 12 MP ultrawide next to the 50 MP main camera with OIS, and 6 years of security updates from launch.",
        "OIS वाले 50 MP मुख्य कैमरे के साथ 12 MP अल्ट्रावाइड, और लॉन्च से 6 साल के security update।"),
       ("you want optical zoom; it has no telephoto camera.", "आपको ऑप्टिकल ज़ूम चाहिए; इसमें टेलीफ़ोटो कैमरा नहीं है।"))
N3C = ("Nothing Phone (3a)", ("Portraits and zoom", "पोर्ट्रेट और ज़ूम"),
       ("A separate 2× telephoto camera, which is rare at this price, plus OIS and an 8 MP ultrawide.",
        "अलग 2× टेलीफ़ोटो कैमरा, जो इस दाम में कम मिलता है, साथ में OIS और 8 MP अल्ट्रावाइड।"),
       ("you shoot 4K video at 60 frames a second; it stops at 30.", "आप 4K वीडियो 60 फ़्रेम पर बनाते हैं; यह 30 तक ही जाता है।"))
EDGECAM = ("Motorola Edge 60 Fusion", ("Travel and rainy days", "घूमना और बारिश के दिन"),
           ("A 13 MP ultrawide and a 32 MP front camera, OIS on the main one, and a body rated IP68 and IP69.",
            "13 MP अल्ट्रावाइड और 32 MP सेल्फ़ी कैमरा, मुख्य कैमरे में OIS, और IP68 व IP69 रेटिंग।"),
           ("you want a zoom lens; it has no telephoto camera.", "आपको ज़ूम लेंस चाहिए; इसमें टेलीफ़ोटो कैमरा नहीं है।"))
NORD5C = ("OnePlus Nord 5", ("Best all-round, and for selfies", "हर तरह की फ़ोटो और सेल्फ़ी"),
          ("A 50 MP front camera and a 50 MP main camera with OIS, on a quick Snapdragon 8s Gen 3 chip.",
           "50 MP सेल्फ़ी कैमरा और OIS वाला 50 MP मुख्य कैमरा, तेज़ Snapdragon 8s Gen 3 चिप पर।"),
          ("you want zoom; it has no telephoto camera.", "आपको ज़ूम चाहिए; इसमें टेलीफ़ोटो कैमरा नहीं है।"))
X7V = ("POCO X7 Pro 5G", ("Video first", "वीडियो पहले"),
       ("Records up to 4K/60 on the rear, not the front. The version we checked has 256 GB of storage.", "पीछे वाला कैमरा 4K/60 तक रिकॉर्ड करता है, सामने वाला नहीं। हमारे देखे वेरिएंट में 256 GB स्टोरेज है।"),
       ("you mostly zoom in for portraits; the Nothing has a real 2× camera.", "आप ज़्यादातर ज़ूम करके पोर्ट्रेट लेते हैं; Nothing में असली 2× कैमरा है।"))
A36C = ("Samsung Galaxy A36 5G", ("Groups, rain and long updates", "ग्रुप फ़ोटो, बारिश और लंबे अपडेट"),
        ("A 50 MP main camera with OIS next to an 8 MP ultrawide, an IP67 rating and 6 years of security updates from launch.",
         "OIS वाले 50 MP मुख्य कैमरे के साथ 8 MP अल्ट्रावाइड, IP67 रेटिंग और लॉन्च से 6 साल के security update।"),
        ("you want optical zoom; it has no telephoto camera.", "आपको ऑप्टिकल ज़ूम चाहिए; इसमें टेलीफ़ोटो कैमरा नहीं है।"))
F70C = ("Samsung Galaxy F70 5G", ("Steady shots and long updates", "हाथ हिले तब भी साफ़, और लंबे अपडेट"),
        ("A 50 MP main camera with OIS, and Samsung India lists security updates until 30 September 2031.",
         "OIS वाला 50 MP मुख्य कैमरा, और Samsung India ने 30 सितंबर 2031 तक security update बताए हैं।"),
        ("you shoot groups in small rooms; its ultrawide camera is only 5 MP.", "आप छोटे कमरे में ग्रुप फ़ोटो लेते हैं; इसका अल्ट्रावाइड कैमरा सिर्फ़ 5 MP है।"))
INF40 = ("Infinix Note 40 5G", ("Cropping in, and room for photos", "बाद में काटना, और फ़ोटो रखने की जगह"),
         ("A 108 MP main camera with OIS and a 32 MP front camera. The version we checked has 256 GB of storage.",
          "OIS वाला 108 MP मुख्य कैमरा और 32 MP सेल्फ़ी कैमरा। हमारे देखे वेरिएंट में 256 GB जगह है।"),
         ("you want an ultrawide camera or long support; its 36 months of security patches, counted from the June 2024 launch, end around June 2027.", "आपको अल्ट्रावाइड कैमरा या लंबा सपोर्ट चाहिए; जून 2024 के लॉन्च से गिनें तो इसके 36 महीने के सुरक्षा अपडेट करीब जून 2027 में ख़त्म होंगे।"))
CE4C = ("OnePlus Nord CE4", ("Steady shots and group photos", "हाथ हिले तब भी साफ़, और ग्रुप फ़ोटो"),
        ("A 50 MP camera with OIS and an 8 MP ultrawide, so a whole family fits in a small room.", "OIS वाला 50 MP कैमरा और 8 MP अल्ट्रावाइड, यानी छोटे कमरे में पूरा परिवार आ जाए।"),
        ("you want years of updates; it is a 2024 phone, so ask how long support still runs.", "आपको कई साल अपडेट चाहिए; यह 2024 का फ़ोन है, पूछ लें कि अपडेट कब तक हैं।"))
RN13P = ("Redmi Note 13 Pro 5G", ("Cropping in later", "बाद में काटकर बड़ा करना"),
         ("A 200 MP main camera with OIS, which leaves more to work with when you crop, and an 8 MP ultrawide.",
          "OIS वाला 200 MP मुख्य कैमरा, इसलिए फ़ोटो काटने पर भी बारीकी बचती है, और 8 MP अल्ट्रावाइड।"),
         ("you want a recent phone; it came out in January 2024.", "आपको नया फ़ोन चाहिए; यह जनवरी 2024 में आया था।"))
M7C = (M7[0], ("Good daylight photos for the least money", "सबसे कम पैसे में दिन की अच्छी फ़ोटो"), M7[2], ("you shoot mostly at night; 91mobiles found it struggles in low light even with OIS.", "आप ज़्यादातर रात में फ़ोटो लेते हैं; 91mobiles के मुताबिक OIS होने पर भी यह कम रोशनी में कमज़ोर है।"))
CMF1 = ("CMF Phone 1", ("Cleanest screen, quick enough", "सबसे साफ़ स्क्रीन, काम भर की तेज़ी"),
        ("Runs Nothing OS, with an AMOLED screen and a Dimensity 7300 chip.", "Nothing OS चलता है, साथ में AMOLED स्क्रीन और Dimensity 7300 चिप।"),
        ("you will keep it long; it is a 2024 phone launched with 3 years of security updates.", "आप लंबे समय चलाएँगे; यह 2024 का फ़ोन है और लॉन्च से 3 साल के security update थे।"))
G45 = ("Moto G45 5G", ("Simple phone, least money", "सीधा-सादा फ़ोन, सबसे कम दाम"),
       ("91mobiles called its software uncluttered, though it came with 45 apps. The version we checked has 8 GB of RAM and 128 GB of storage.",
        "91mobiles ने इसके सॉफ़्टवेयर को साफ़-सुथरा कहा, हालाँकि इसमें 45 ऐप पहले से थे। हमारे देखे वेरिएंट में 8 GB RAM और 128 GB जगह है।"),
       ("you read a lot; the screen is only HD+, so small text looks softer.", "आप बहुत पढ़ते हैं; स्क्रीन सिर्फ़ HD+ है, छोटे अक्षर कम साफ़ दिखते हैं।"))
F16 = ("Samsung Galaxy F16 5G", ("Some extra apps, but the longest support", "कुछ फ़ालतू ऐप, पर सबसे लंबे अपडेट"),
       ("6 years of security updates from launch and an AMOLED screen. Remove the extra apps once and you are done.",
        "लॉन्च से 6 साल के security update और AMOLED स्क्रीन। फ़ालतू ऐप एक बार हटा दें, काम ख़त्म।"),
       ("you keep many apps open; the version we checked has 4 GB of RAM.", "आप कई ऐप साथ चलाते हैं; हमारे देखे वेरिएंट में 4 GB RAM है।"))
X7F = (X7[0], ("Fast refill with a bigger battery", "तेज़ चार्जिंग, बैटरी भी बड़ी"),
       ("90 W charging on a 6550 mAh battery. 91mobiles timed 20% to 100% at 34 minutes.", "6550 mAh बैटरी पर 90 W चार्जिंग। 91mobiles ने 20% से 100% तक 34 मिनट मापे।"), X7[3])
CE4F = (CE4C[0], ("Same speed for less money", "कम पैसे में उतनी ही तेज़ी"),
        ("100 W charging on a 5500 mAh battery. 91mobiles timed 20% to 100% at 35 minutes.", "5500 mAh बैटरी पर 100 W चार्जिंग। 91mobiles ने 20% से 100% तक 35 मिनट मापे।"), CE4C[3])
RN13F = (RN13P[0], ("Fast charging and more storage", "तेज़ चार्जिंग और ज़्यादा जगह"),
         ("67 W charging, a 5100 mAh battery and 256 GB of storage in the version we checked.", "67 W चार्जिंग, 5100 mAh बैटरी और हमारे देखे वेरिएंट में 256 GB जगह।"), RN13P[3])
P3F = (P3[0], ("Cheapest, fast enough overnight", "सबसे सस्ता, रात की चार्जिंग के लिए काफ़ी"), P3[2],
       ("you charge in ten-minute breaks; 45 W is the slowest here.", "आप दस-दस मिनट में चार्ज करते हैं; यहाँ 45 W सबसे धीमी है।"))
F6 = ("POCO F6 5G", ("Shortest measured time here", "यहाँ मापा गया सबसे कम समय"),
      ("90 W charging on a 5000 mAh battery. 91mobiles timed 20% to 100% at 32 minutes.", "5000 mAh बैटरी पर 90 W चार्जिंग। 91mobiles ने 20% से 100% तक 32 मिनट मापे।"),
      ("you want long hours; it ran 11 h 42 min in 91mobiles’ battery test, about three hours less than the POCO X7 Pro.", "आपको लंबे घंटे चाहिए; 91mobiles के बैटरी टेस्ट में यह 11 घंटे 42 मिनट चला, POCO X7 Pro से करीब तीन घंटे कम।"))
EDGEF = (EDGE[0], ("Fast charging in a light body", "हल्के फ़ोन में तेज़ चार्जिंग"),
         ("68 W charging on a 5500 mAh battery, at 180 g, rated IP68 and IP69.", "5500 mAh बैटरी पर 68 W चार्जिंग, 180 ग्राम वज़न, IP68 और IP69 रेटिंग।"), ("you want updates beyond 4 years; its security updates stop there.", "आपको 4 साल से ज़्यादा अपडेट चाहिए; इसके security update वहीं तक हैं।"))
P3K = (P3[0], ("Spills, for less money", "पानी गिरने का डर, कम पैसे"),
       ("realme India lists IP66, IP68 and IP69 tests for it, the strongest water rating among the cheaper phones here.", "realme India ने इसके लिए IP66, IP68 और IP69 टेस्ट बताए हैं, यहाँ के सस्ते फ़ोन में सबसे मज़बूत।"),
       ("you expect it to survive a fall; those tests are about water and dust only.", "आप सोचते हैं कि गिरने पर बचेगा; ये टेस्ट सिर्फ़ पानी और धूल के हैं।"))
X7K = (X7[0], ("Spills, plus games for older kids", "पानी से बचाव, और बड़े बच्चों के गेम"),
       ("Rated IP68 and IP69, with a fast chip and 256 GB in the version we checked.", "IP68 और IP69 रेटिंग, तेज़ चिप और हमारे देखे वेरिएंट में 256 GB जगह।"),
       ("small hands will hold it; it is 195 g.", "छोटे हाथ इसे पकड़ेंगे; यह 195 ग्राम का है।"))
T4K = (T4X[0], ("Long video days", "दिन भर वीडियो"),
       ("6500 mAh battery and an IP64 rating, which covers splashes but not a bucket of water.", "6500 mAh बैटरी और IP64 रेटिंग, यानी छींटे ठीक हैं, बाल्टी का पानी नहीं।"),
       ("your child plays near the bathroom or a pool; choose IP68 instead.", "बच्चा बाथरूम या पूल के पास खेलता है; IP68 वाला लें।"))
M17K = (M17E[0], ("Easy to insure and repair", "बीमा और रिपेयर आसान"),
        ("Samsung sells its own screen and accident plans for many Galaxy phones; ask if this one is covered. It gets 6 years of security updates from launch.",
         "Samsung कई Galaxy फ़ोन के लिए अपने स्क्रीन और accident प्लान बेचता है; पूछ लें कि इस पर मिलेगा या नहीं। इसमें लॉन्च से 6 साल के security update हैं।"),
        ("water is the main worry; its rating is IP54.", "असली डर पानी का है; इसकी रेटिंग IP54 है।"))

# Facts a maker page states that the shared phone record does not hold yet.
MAKER_FACTS = {("realme P3", "ip"): ("IP66 / IP68 / IP69", "https://www.realme.com/in/realme-p3-5g/specs")}


def hours35(hi: bool) -> str:
    t = lab_table(("realme P4s 5G", "OnePlus N6 5G", "realme P4x", "POCO X7 Pro 5G"), hi)
    if hi:
        return ('<h2>₹35,000 तक पैसा लगाने से कितने घंटे बढ़ते हैं?</h2>' + t +
                '<p><strong>इससे क्या समझें:</strong> realme P4s, सस्ते realme P4x से करीब तीन घंटे ज़्यादा चला, और उसमें AMOLED स्क्रीन भी है। अगर दिन में एक बार चार्ज कर सकते हैं तो P4x लेकर पैसे बचाएँ।</p>'
                '<p>तेज़ चिप की क़ीमत बैटरी से चुकानी पड़ती है: POCO X7 Pro इनमें सबसे कम चला, पर गेम में सबसे तेज़ है।</p>'
                '<p>vivo T5x का इसी टेस्ट का नतीजा हमें नहीं मिला।</p>'
                '<p>₹50,000 तक सोच रहे हैं? पहले <a href="/hi/answers/best-battery-phone-under-50000/">यह देख लें</a>, हो सकता है ज़रूरत न हो।</p>')
    return ('<h2>How many hours does spending up to ₹35,000 add?</h2>' + t +
            '<p><strong>What this tells you:</strong> the realme P4s ran about three hours longer than the cheaper realme P4x, and it has an AMOLED screen. If you can charge once a day, take the P4x and keep the money.</p>'
            '<p>A fast chip costs you hours. The POCO X7 Pro ran the shortest of these four, but it is the quickest in games.</p>'
            '<p>We found no result from this test for the vivo T5x.</p>'
            '<p>Thinking of ₹50,000? <a href="/answers/best-battery-phone-under-50000/">Read this first</a>. You may not need to.</p>')


BESIDES = tuple(
    [("realme P4s", "Dimensity 7400 Ultra", w[0], w[1]), ("vivo T5 Pro", "Snapdragon 7s Gen 4", w[2], w[3]),
     ("POCO X8", "Snapdragon 6s Gen 4", w[4], w[6]), ("OnePlus Nord 5", "Snapdragon 8s Gen 3", w[5], w[6])]
    for w in (("50 MP, 8 MP ultrawide, 16 MP front", "4 years", "50 MP, 32 MP front", "5 years", "50 MP, 16 MP front", "50 MP, 8 MP ultrawide, 50 MP front", "6 years"),
              ("50 MP, 8 MP अल्ट्रावाइड, 16 MP सेल्फ़ी", "4 साल", "50 MP, 32 MP सेल्फ़ी", "5 साल", "50 MP, 16 MP सेल्फ़ी", "50 MP, 8 MP अल्ट्रावाइड, 50 MP सेल्फ़ी", "6 साल")))


def hours50(hi: bool) -> str:
    t = lab_table(("realme P4s 5G", "vivo T5 Pro 5G", "POCO X8 5G", "OnePlus Nord 5"), hi)
    if hi:
        return ('<h2>mAh ज़्यादा, फिर भी घंटे कम</h2>' + t +
                '<p><strong>इससे क्या समझें:</strong> vivo और POCO की बैटरी बड़ी है, फिर भी realme P4s सबसे लंबा चला। OnePlus उससे आठ घंटे से भी ज़्यादा पहले रुक गया। सिर्फ़ बैटरी के लिए ₹35,000 से ऊपर जाने की वजह हमें नहीं मिली।</p>'
                "<h2>बैटरी के अलावा क्या मिलता है?</h2>" + table(("फ़ोन और चिप", "कैमरे", "Security update"), [(f"{n}<br><small>{c}</small>", m, y) for n, c, m, y in BESIDES[1]], "कंपनियों के बताए आँकड़े, या जहाँ कंपनी चुप है वहाँ लॉन्च की खबर के। अपडेट लॉन्च से गिने हैं।")
                + '<p>यानी vivo में पक्के पाँच साल के अपडेट मिलते हैं, और OnePlus में तेज़ी और काग़ज़ पर बेहतर सेल्फ़ी कैमरा। बैटरी के घंटों में realme से आगे कोई नहीं है।</p>'
                '<p><a href="/hi/answers/best-battery-phone-under-35000/">₹35,000 से कम की पसंद देखें</a>।</p>')
    return ('<h2>More mAh, fewer hours</h2>' + t +
            '<p><strong>What this tells you:</strong> the realme P4s ran longest although the vivo and POCO have bigger batteries. The OnePlus stopped more than eight hours earlier. We found no reason to go past ₹35,000 for battery alone.</p>'
            "<h2>What do you get besides battery?</h2>" + table(("Phone and chip", "Cameras", "Security updates"), [(f"{n}<br><small>{c}</small>", m, y) for n, c, m, y in BESIDES[0]], "Maker figures, or launch reports where the maker is silent. Updates count from launch.")
            + '<p>So the vivo adds a promised five years of updates, one more than the realme, and the OnePlus adds speed and a better selfie camera on paper. Neither adds battery hours over the realme.</p>'
            '<p><a href="/answers/best-battery-phone-under-35000/">See our picks under ₹35,000</a>.</p>')


PHOTO_TEST = (
    '<h2>Three photos to take in the shop</h2><ol><li><strong>A moving hand, indoors.</strong> Take three rear-camera shots at 1× of someone moving, in the same indoor light on each phone. Compare how many faces look sharp. OIS reduces camera shake, not subject blur; night mode may still blur a moving face.</li>'
    '<li><strong>A face with a bright window behind.</strong> The face should stay clear and the window should not turn pure white.</li>'
    '<li><strong>A price tag from across the shop, at 2×.</strong> Check whether the numbers are readable. That tells you how useful 2× is in that light, not whether it uses a separate lens.</li></ol>'
    '<p>Look at all three on a bigger screen, or send them to your current phone. The shop phone’s own display makes every photo look good.</p>',
    '<h2>दुकान पर ये तीन फ़ोटो लें</h2><ol><li><strong>कमरे में हिलता हुआ हाथ।</strong> एक ही रोशनी में हर फ़ोन के पीछे वाले कैमरे से 1× पर चलते हुए व्यक्ति की तीन फ़ोटो लें। गिनें कि कितनी फ़ोटो में चेहरा साफ़ है। OIS आपके हाथ का कंपन कम करता है, सामने वाले की हरकत नहीं। नाइट मोड में भी चलता चेहरा धुंधला आ सकता है।</li>'
    '<li><strong>पीछे चमकती खिड़की और सामने चेहरा।</strong> चेहरा साफ़ दिखे और खिड़की पूरी सफ़ेद न हो।</li>'
    '<li><strong>दूर रखे दाम के टैग की फ़ोटो, 2× पर।</strong> देखें कि अंक पढ़े जाते हैं या नहीं। इससे उस रोशनी में 2× की उपयोगिता पता चलती है, अलग लेंस होना साबित नहीं होता।</li></ol>'
    '<p>तीनों फ़ोटो बड़ी स्क्रीन पर देखें या अपने फ़ोन पर भेज लें। दुकान वाले फ़ोन की अपनी स्क्रीन पर हर फ़ोटो अच्छी लगती है।</p>')
DCW = "https://www.digitalcameraworld.com/tech/android-phones/nothing-phone-3a-review"
NOTHING_3A_CAMERA = "https://in.nothing.tech/products/phone-3a"
POCO_X7_CAMERA = "https://www.mi.com/global/product/poco-x7-pro/specs/"
SAMSUNG_F70_CAMERA = "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70-5g-bold-black-128gb-sm-e176ezkains/"
CAM91 = NINE1 + "reviews/best-camera-phones-under-rs-30000/"


BLIND, A56G = NINE1 + "hub/oneplus-nord-5-blind-camera-comparison-winner-analysis/", "https://www.gsmarena.com/samsung_galaxy_a56-review-2812p5.php"
REVIEWS40 = (
    '<h2>What people chose when names were hidden</h2><ul>'
    f'<li>In {LINK(BLIND, "91mobiles’ blind comparison")} readers preferred the OnePlus Nord 5 in four of five scenes, against the Motorola Edge 60 Pro, realme 15 Pro and Nothing Phone (3a) Pro. The Nothing won the ultrawide scene.</li>'
    f'<li>{LINK(A56G, "GSMArena")} praised the Galaxy A56’s selfies but found its ultrawide photos far from ideal, so compare a group shot in the shop before paying extra for it.</li></ul>',
    '<h2>नाम छुपाकर दिखाया तो लोगों ने क्या चुना</h2><ul>'
    f'<li>{LINK(BLIND, "91mobiles की तुलना")} में पाठकों ने पाँच में से चार फ़ोटो में OnePlus Nord 5 को चुना। सामने Motorola Edge 60 Pro, realme 15 Pro और Nothing Phone (3a) Pro थे। अल्ट्रावाइड में Nothing जीता।</li>'
    f'<li>{LINK(A56G, "GSMArena")} को Galaxy A56 की सेल्फ़ी अच्छी लगी, पर अल्ट्रावाइड फ़ोटो कमज़ोर। इसलिए ज़्यादा पैसा देने से पहले दुकान पर ग्रुप फ़ोटो मिलाएँ।</li></ul>')


def cam40(hi: bool) -> str:
    if hi:
        return (REVIEWS40[1] + '<h2>₹30,000 या ₹40,000: कैमरे में क्या बढ़ता है?</h2>' + table(("फ़ोटो", "क्या देखें", "फ़ोन"), (
                ("दूर का मंच, पोर्ट्रेट", "अलग टेलीफ़ोटो", "Nothing Phone (3a)"), ("छोटे कमरे में ग्रुप", "अल्ट्रावाइड", "Galaxy A56 (12 MP), Edge 60 Fusion (13 MP)"), ("सेल्फ़ी, वीडियो कॉल", "सामने का कैमरा", "OnePlus Nord 5 (50 MP)")),
                "MP कंपनियों के बताए हैं। ज़्यादा MP का मतलब अच्छी फ़ोटो नहीं होता।") + '<p>यानी ज़ूम के लिए ₹30,000 से ऊपर जाने की ज़रूरत नहीं है। <a href="/hi/answers/camera-sabse-acha-under-30k/">₹30,000 से कम के कैमरा फ़ोन</a> देखें।</p>' + PHOTO_TEST[1])
    return (REVIEWS40[0] + '<h2>₹30,000 or ₹40,000: what improves?</h2>' + table(("Your photos", "Look for", "Phone"), (
            ("A distant stage, portraits", "A separate telephoto", "Nothing Phone (3a)"), ("Groups in a small room", "An ultrawide", "Galaxy A56 (12 MP), Edge 60 Fusion (13 MP)"), ("Selfies, video calls", "The front camera", "OnePlus Nord 5 (50 MP)")),
            "Megapixels are maker figures. More of them does not mean better photos.") + '<p>So you do not need to pass ₹30,000 for zoom. See <a href="/answers/camera-sabse-acha-under-30k/">camera phones under ₹30,000</a>.</p>' + PHOTO_TEST[0])


def cam30(hi: bool) -> str:
    if hi:
        return ('<h2>समीक्षा करने वालों ने क्या पाया</h2><ul>'
                f'<li>{LINK(DCW, "Digital Camera World")} को Nothing Phone (3a) का 2× कैमरा उपयोगी लगा। यह तीनों फ़ोन का बराबर परिस्थितियों में किया गया ज़ूम टेस्ट नहीं था। {LINK(NOTHING_3A_CAMERA, "Nothing India")} अलग 2× टेलीफ़ोटो की पुष्टि करता है।</li><li><strong>सेल्फ़ी Reels के लिए 4K/60 चाहिए?</strong> POCO X7 Pro में नहीं। {LINK(POCO_X7_CAMERA, "Xiaomi के स्पेक्स")} में पीछे 4K/60 और सामने अधिकतम 1080p/30 है। अगर सीधे Instagram में शूट करते हैं, वहीं एक छोटा क्लिप बनाकर चेहरा और आवाज़ जाँचें।</li>'
                f'<li>{LINK(CAM91, "91mobiles")} की दिसंबर की लिस्ट में रात की फ़ोटो के लिए iQOO Z11x है। हमारी पिछली जाँच में उसका 8/256 GB वेरिएंट ₹30,000 से ऊपर था, इसलिए वह यहाँ नहीं है।</li></ul>' + PHOTO_TEST[1]
                + '<p>बजट कम है? <a href="/hi/answers/camera-mast-hona-chahiye-20k-tak/">₹20,000 से कम के कैमरा फ़ोन</a> देखें।</p>')
    return ('<h2>What reviewers found</h2><ul>'
            f'<li>{LINK(DCW, "Digital Camera World")} found the Nothing Phone (3a)’s 2× camera useful. This was not a same-scene zoom test of all three phones. {LINK(NOTHING_3A_CAMERA, "Nothing India")} confirms the separate 2× telephoto.</li><li><strong>Need 4K/60 selfie Reels?</strong> Not on the POCO X7 Pro. {LINK(POCO_X7_CAMERA, "Xiaomi’s specs")} list 4K/60 on the rear and a maximum of 1080p/30 on the front. If you shoot inside Instagram, record a short clip in that app to check face exposure and speech.</li>'
            f'<li>{LINK(CAM91, "91mobiles")} picks the iQOO Z11x for night photos in its December list. Its 8/256 GB version was above ₹30,000 when we checked, so it is not on this page.</li></ul>' + PHOTO_TEST[0]
            + '<p>Smaller budget? See <a href="/answers/camera-mast-hona-chahiye-20k-tak/">camera phones under ₹20,000</a>.</p>')


def cam20(hi: bool) -> str:
    if hi:
        return ('<h2>50 MP लिखा है, पर OIS है या नहीं?</h2><p>₹20,000 से कम में लगभग हर डिब्बे पर 50 MP लिखा होता है। कम रोशनी में OIS मदद करता है: लेंस आपके हाथ के कंपन को सँभालता है। ऊपर के तीनों फ़ोन में मुख्य कैमरे में OIS है। पर इससे रात की फ़ोटो अच्छी आएगी, इसकी गारंटी नहीं, इसलिए नीचे वाली फ़ोटो ज़रूर लेकर देखें।</p>'
                '<p><strong>दुकान पर जाँचें:</strong> अपने मॉडल के निर्माता की स्पेक शीट में मुख्य कैमरे के सामने OIS देखें। 2× प्रीव्यू हिलाकर OIS की पुष्टि नहीं होती। EIS डिजिटल स्टेबलाइज़ेशन है, OIS का प्रमाण नहीं।</p>'
                f'<p><strong>Galaxy F70 5G में 4K रिकॉर्डिंग है?</strong> नहीं। {LINK(SAMSUNG_F70_CAMERA, "Samsung India")} के मुताबिक 4 GB / 128 GB मॉडल 1080p/30 तक रिकॉर्ड करता है। 4K वीडियो चला सकता है, लेकिन रिकॉर्ड नहीं करता।</p>' + PHOTO_TEST[1]
                + '<p>थोड़ा बजट बढ़ा सकते हैं? <a href="/hi/answers/camera-sabse-acha-under-30k/">₹30,000 से कम में असली ज़ूम वाला फ़ोन</a> भी मिलता है।</p>')
    return ('<h2>The box says 50 MP. Does it have OIS?</h2><p>Nearly every box under ₹20,000 says 50 MP. OIS helps in dim light: the lens moves to cancel your hand shake. All three picks above have it on the main camera. It is not a promise of good night photos, though, so take the test shots below.</p>'
            '<p><strong>Check in the shop:</strong> check the maker’s specs for OIS on the main camera of the exact model. Moving the 2× preview cannot confirm OIS. EIS is digital stabilisation, not proof of OIS.</p>'
            f'<p><strong>Does the Galaxy F70 5G record 4K?</strong> No. {LINK(SAMSUNG_F70_CAMERA, "Samsung India")} lists recording up to 1080p/30 on the 4 GB / 128 GB model. It can play 4K video, but it does not record it.</p>' + PHOTO_TEST[0]
            + '<p>Can you spend a little more? Under ₹30,000 you can get <a href="/answers/camera-sabse-acha-under-30k/">a phone with real zoom</a>.</p>')


def clean(hi: bool) -> str:
    msp = "https://www.mysmartprice.com/mobile/pricelist/best-budget-smartphones-price-list-in-india.html"
    if hi:
        return ('<h2>कोई भी फ़ोन 10 मिनट में साफ़ करें</h2><ol><li><strong>पहली बार चालू करते समय:</strong> "recommended apps", "personalised ads" और lock-screen magazine वाले निशान हटा दें। आधा काम यहीं हो जाता है।</li>'
                '<li><strong>Settings → Apps:</strong> जो ऐप आपने नहीं डाला, उसे Uninstall करें। Uninstall न मिले तो Disable करें।</li><li><strong>Settings → Notifications:</strong> ब्राउज़र, ऐप स्टोर और थीम ऐप की notification बंद करें। ज़्यादातर विज्ञापन यहीं से आते हैं।</li>'
                '<li><strong>होम स्क्रीन:</strong> "Hot Apps" या "Hot Games" वाला फ़ोल्डर हो तो उसे बंद करें।</li></ol>'
                f'<p>{LINK("https://www.gsmarena.com/nothing_cmf_phone_1-review-2719p4.php", "GSMArena")} को CMF Phone 1 में Google के ऐप के अलावा कोई फ़ालतू ऐप नहीं मिला, इसीलिए वह इस पेज पर सबसे ऊपर है।</p><p>फिर भी अच्छा फ़ोन सिर्फ़ फ़ालतू ऐप की वजह से न छोड़ें। {LINK(msp, "MySmartPrice")} ने realme P3 में फ़ालतू ऐप की शिकायत की है और साफ़ सॉफ़्टवेयर के लिए CMF Phone 1 बताया है, पर realme की बैटरी बड़ी है।</p>'
                '<p><strong>ध्यान रखें:</strong> सुरक्षा के अपडेट साफ़ स्क्रीन से ज़्यादा ज़रूरी हैं, ख़ासकर UPI और बैंक ऐप के लिए।</p>')
    return ('<h2>Clean up any phone in ten minutes</h2><ol><li><strong>At first start:</strong> untick “recommended apps”, “personalised ads” and the lock-screen magazine. That is half the job.</li>'
            '<li><strong>Settings → Apps:</strong> uninstall what you did not choose. If there is no Uninstall button, use Disable.</li><li><strong>Settings → Notifications:</strong> switch off the browser, app store and themes app. Many of the ads arrive that way.</li>'
            '<li><strong>Home screen:</strong> turn off any “Hot Apps” or “Hot Games” folder.</li></ol>'
            f'<p>{LINK("https://www.gsmarena.com/nothing_cmf_phone_1-review-2719p4.php", "GSMArena")} found no bloatware on the CMF Phone 1 beyond Google’s own apps, which is why it leads this page.</p><p>Still, do not reject a good phone over extra apps alone. {LINK(msp, "MySmartPrice")} complains about them on the realme P3 and suggests the CMF Phone 1 for cleaner software, but the realme has the bigger battery.</p>'
            '<p><strong>Keep in mind:</strong> security updates matter more than a tidy screen, above all for UPI and bank apps.</p>')


def _n(name, mah, watts, time, page):
    return name, (f"{mah:,} mAh", f"{watts} W", time, NINE1 + page)


MINUTES = dict((
    _n("POCO F6", 5000, 90, "32 min", "poco-f6-price-in-india"),
    _n("POCO X7 Pro", 6550, 90, "34 min", "poco-x7-pro-price-in-india"),
    _n("OnePlus Nord CE4", 5500, 100, "35 min", "oneplus-nord-ce-4-5g-price-in-india"),
    _n("realme P3 Pro", 6000, 80, "39 min", "bengali/list-of-fastest-charging-phones-under-rs-30000-in-bengali/"),
    _n("Motorola Edge 60 Fusion", 5500, 68, "44 min", "motorola-edge-60-fusion-price-in-india"),
    _n("OPPO K13 Turbo", 7000, 80, "60 min", "reviews/oppo-k13-turbo-5g-review/"),
    _n("realme P4x", 7000, 45, "85 min", "realme-p4x-price-in-india"),
))
F25, F30 = ("POCO X7 Pro", "OnePlus Nord CE4", "realme P3 Pro", "realme P4x"), ("POCO F6", "POCO X7 Pro", "Motorola Edge 60 Fusion", "OPPO K13 Turbo")
K13_SPECS = "https://www.oppo.com/in/smartphones/series-k/k13-turbo/specs/"


def minutes(names, hi: bool) -> str:
    rows = [(n, MINUTES[n][0], MINUTES[n][1], LINK(MINUTES[n][3], MINUTES[n][2])) for n in names]
    if hi:
        return table(("फ़ोन", "बैटरी", "वॉट", "20% से 100%"), rows, "91mobiles के मापे हुए समय। मिनट छूने पर उनका पेज खुलेगा।")
    return table(("Phone", "Battery", "Watts", "20% to 100%"), rows, "Times measured by 91mobiles. Each one links to its page.")


def fast25(hi: bool) -> str:
    if hi:
        return ('<h2>वॉट नहीं, मिनट देखें</h2>' + minutes(F25, True) + f'<p><strong>इससे क्या समझें:</strong> 100 W, 90 W से तेज़ नहीं निकला। 80 W से 100 W के बीच फ़र्क पाँच मिनट का है, पर 45 W पर समय दोगुने से ज़्यादा लगता है। Redmi Note 13 Pro को {LINK("https://www.gsmarena.com/xiaomi_redmi_note_13_pro_5g-review-2660p3.php", "GSMArena")} ने ख़ाली से फ़ुल 42 मिनट में मापा, वह अलग टेस्ट है।</p>'
                '<h2>किसे ज़्यादा पैसा देना चाहिए?</h2><p>रात में चार्ज करते हैं तो किसी को नहीं। सुबह तैयार होते-होते या दुकान पर ग्राहकों के बीच चार्ज करते हैं तो 67 W या उससे ऊपर लें।</p>'
                '<p><strong>गर्मी का ध्यान रखें:</strong> कवर उतारकर चार्ज करें और धूप या बिस्तर पर न रखें। फ़ोन गरम होगा तो अपने आप धीमा चार्ज करेगा।</p>')
    return ('<h2>Look at minutes, not watts</h2>' + minutes(F25, False) + f'<p><strong>What this tells you:</strong> 100 W was no faster than 90 W. Between 80 W and 100 W the gap is five minutes; at 45 W the wait more than doubles. For the Redmi Note 13 Pro, {LINK("https://www.gsmarena.com/xiaomi_redmi_note_13_pro_5g-review-2660p3.php", "GSMArena")} measured 42 minutes from empty to full, a different test.</p>'
            '<h2>Who should pay more?</h2><p>Nobody who charges overnight. If you charge while getting ready, or between customers in a shop, take 67 W or more.</p>'
            '<p><strong>Watch the heat:</strong> take the case off while charging and keep the phone away from sun and bedding. A hot phone slows its own charging.</p>')


def fast30(hi: bool) -> str:
    if hi:
        return ('<h2>पुराना 65 W चार्जर चलेगा?</h2><p>चलेगा, पर शायद धीमा। हर कंपनी की तेज़ चार्जिंग की अपनी भाषा होती है। '
                f'{LINK(K13_SPECS, "OPPO India")} के मुताबिक K13 Turbo अपने SUPERVOOC चार्जर से 80 W तक लेता है, PPS चार्जर से 33 W और साधारण USB PD चार्जर से सिर्फ़ 13.5 W।</p>'
                '<p>इसलिए घर में एक ही चार्जर से सब फ़ोन चलाने हैं तो डिब्बे वाला चार्जर सँभालकर रखें, और दूसरा लेना हो तो उसी कंपनी का लें। केबल भी डिब्बे वाली ही लगाएँ।</p>'
                '<h2>कितने मिनट लगते हैं?</h2>' + minutes(F30, True) + '<p>बड़ी बैटरी को ज़्यादा समय लगता है, चाहे वॉट ज़्यादा हों: OPPO को POCO F6 से करीब दोगुना समय लगा, पर वह 2,000 mAh ज़्यादा भी भरता है।</p>'
                '<p>बजट ₹25,000 है? <a href="/hi/answers/fast-charging-phone-under-25000/">वहाँ की पसंद देखें</a>।</p>')
    return ('<h2>Will your old 65 W charger work?</h2><p>Yes, but perhaps slowly. Each brand has its own fast-charging language. '
            f'{LINK(K13_SPECS, "OPPO India")} says the K13 Turbo takes up to 80 W from its SUPERVOOC charger, 33 W from a PPS one and only 13.5 W from a plain USB PD one.</p>'
            '<p>So if one charger serves the whole house, look after the one in the box. Buy a second from the same brand, and use the cable that came with the phone.</p>'
            '<h2>How many minutes does it take?</h2>' + minutes(F30, False) + '<p>A bigger battery takes longer even at high wattage: the OPPO needs almost twice as long as the POCO F6, but it also fills 2,000 mAh more.</p>'
            '<p>Is ₹25,000 your limit? <a href="/answers/fast-charging-phone-under-25000/">See our picks there</a>.</p>')


def kids(hi: bool) -> str:
    care = "https://www.samsung.com/in/support/mobile-devices/samsung-care-frequently-asked-questions/"
    plan = "https://www.samsung.com/in/offer/samsung-care-plus/standalone/"
    if hi:
        return ('<h2>घर में क्या होता है, और क्या काम आता है</h2>' + table(("क्या हुआ", "क्या बचाता है"), (
                ("दूध या पानी गिरा", "IP68 या IP69 वाला फ़ोन"), ("टाइल पर गिरा", "उठे हुए कोनों वाला कवर, IP नंबर नहीं"), ("चाबी या रेत से खरोंच", "टेम्पर्ड ग्लास, जो टूटने पर बदल जाए"),
                ("बच्चे ने ऐप ख़रीद लिया", "Play Store में हर ख़रीद पर पासवर्ड"), ("स्क्रीन फिर भी टूटी", "पहले से लिया स्क्रीन प्लान")), "IP रेटिंग पानी और धूल की जाँच है, गिरने की नहीं।")
                + f'<h2>प्लान जल्दी लेना पड़ता है</h2><p>{LINK(plan, "Samsung India")} के मुताबिक उसके स्क्रीन और accident प्लान फ़ोन ख़रीदने के 15 दिन के अंदर ही मिलते हैं, और {LINK(care, "साल में दो दावे")} तक किए जा सकते हैं। दूसरी कंपनियों की शर्तें अलग हैं, इसलिए बिल बनवाते समय ही पूछ लें।</p>'
                '<p><strong>बजट ऐसे बाँटें:</strong> पूरा ₹25,000 फ़ोन पर न लगाएँ। मज़बूत कवर, ग्लास और प्लान के पैसे पहले अलग रख लें।</p>')
    return ('<h2>What happens at home, and what helps</h2>' + table(("What happened", "What protects you"), (
            ("Milk or water spilled", "A phone rated IP68 or IP69"), ("It fell on tiles", "A case with raised corners, not an IP number"), ("Keys or sand scratched it", "Tempered glass you can replace"),
            ("Your child bought an app", "A password for every Play Store purchase"), ("The screen broke anyway", "A screen plan you already have")), "An IP rating tests water and dust. It says nothing about falls.")
            + f'<h2>Buy the plan early</h2><p>{LINK(plan, "Samsung India")} sells its screen and accident plans only within 15 days of buying the phone, and allows up to {LINK(care, "two claims a year")}. Other brands have other terms, so ask before the bill is made.</p>'
            '<p><strong>Split the budget:</strong> do not spend all ₹25,000 on the phone. Set aside money for a tough case, glass and a plan first.</p>')


def fan_test(hi: bool) -> str:
    sp = "https://www.smartprix.com/bytes/oppo-k13-turbo-performance-review-does-the-cooling-fan-make-a-difference/"
    if hi:
        rows = (("औसत FPS", "95.6", "114.6"), ("सबसे ज़्यादा तापमान", "40.5°C", "35.6°C"), ("बिजली की खपत", "4.67 W", "5.41 W"))
        return ('<h2>पंखे वाला फ़ोन सच में काम आता है?</h2>' + table(("BGMI में OPPO K13 Turbo", "पंखा बंद", "पंखा चालू"), rows, f'{LINK(sp, "Smartprix")} का टेस्ट।')
                + '<p>लंबे मैच खेलते हैं तो हाँ। पर हर गेम में नहीं: इसी टेस्ट के एक और गेम में FPS लगभग वही रहा, बस फ़ोन 1.5°C ठंडा रहा।</p>'
                f'<p><strong>इसकी क़ीमत:</strong> BGMI में पंखे से बिजली की खपत करीब 16% बढ़ी, यानी बैटरी जल्दी उतरेगी। {LINK(NINE1 + "reviews/oppo-k13-turbo-5g-review/", "91mobiles")} के टेस्ट में हर 30 मिनट में बैटरी करीब 5% घटी।</p>'
                '<p><strong>घर पर ध्यान रखें:</strong> खेलते समय कवर उतार दें और साथ में चार्ज न करें। दोनों से फ़ोन गरम होता है और गेम अटकने लगता है।</p>')
    rows = (("Average FPS", "95.6", "114.6"), ("Peak temperature", "40.5°C", "35.6°C"), ("Power used", "4.67 W", "5.41 W"))
    return ('<h2>Does a phone with a fan really help?</h2>' + table(("OPPO K13 Turbo in BGMI", "Fan off", "Fan on"), rows, f'Tested by {LINK(sp, "Smartprix")}.')
            + '<p>For long matches, yes. Not in every game, though: in another game in the same test the frame rate barely changed and the phone only ran 1.5°C cooler.</p>'
            f'<p><strong>The cost:</strong> the fan raised power use by about 16% in BGMI, so the battery empties sooner. {LINK(NINE1 + "reviews/oppo-k13-turbo-5g-review/", "91mobiles")} saw it drop about 5% every 30 minutes in its own test.</p>'
            '<p><strong>At home:</strong> take the case off while you play and do not charge at the same time. Both heat the phone, and heat is what makes games stutter.</p>')


PAGES.update({
    "/answers/bachon-wale-ghar-ke-liye-mazboot-phone-under-25000/": (25000, (P3K, X7K, T4K, M17K), kids,
        ("Tough phones for a home with kids under ₹25,000: 4 picks", "बच्चों वाले घर के लिए ₹25,000 से कम के मज़बूत फ़ोन: 4 पसंद"),
        ("Four phones under ₹25,000 for a home with small children, what protects against spills, falls and scratches, and why to buy a plan in time.",
         "छोटे बच्चों वाले घर के लिए ₹25,000 से कम के चार फ़ोन। पानी, गिरने और खरोंच से क्या बचाता है, और प्लान समय पर क्यों लें।"),
        ("Which phone suits a home with small children under ₹25,000?", "छोटे बच्चों वाले घर के लिए ₹25,000 से कम में कौन सा फ़ोन लें?"),
        ("If spills are the worry, take the realme P3. If falls are the worry, no phone here is safe by itself, so keep money for a tough case and a screen plan.", "पानी का डर है तो realme P3 लें। गिरने का डर है तो यहाँ कोई फ़ोन अपने आप सुरक्षित नहीं है, इसलिए मज़बूत कवर और स्क्रीन प्लान के पैसे बचाकर रखें।")),
    "/answers/best-battery-phone-under-35000/": (35000, (P4S, P4XB, N6B, T5X), hours35,
        ("Best battery phones under ₹35,000: 4 picks with tested hours", "₹35,000 से कम के बैटरी फ़ोन: 4 पसंद, टेस्ट के घंटों के साथ"),
        ("Four phones under ₹35,000 for long battery life, how many hours they ran in one lab’s test, and when the cheaper one is enough.",
         "₹35,000 से कम के लंबी बैटरी वाले चार फ़ोन, एक ही लैब के टेस्ट में कितने घंटे चले, और सस्ता फ़ोन कब काफ़ी है।"),
        ("Which phone under ₹35,000 has the best battery?", "₹35,000 से कम में सबसे अच्छी बैटरी किस फ़ोन की है?"),
        ("The realme P4s. It ran 20 h 30 min in 91mobiles’ battery test, longer than phones with bigger batteries. If one charge a day is fine, the cheaper realme P4x is enough.", "realme P4s की। 91mobiles के बैटरी टेस्ट में यह 20 घंटे 30 मिनट चला, बड़ी बैटरी वाले फ़ोन से भी ज़्यादा। दिन में एक बार चार्ज करना ठीक है तो सस्ता realme P4x काफ़ी है।")),
    "/answers/best-battery-phone-under-50000/": (50000, (P4S, T5P, X8, NORD5), hours50,
        ("Battery phones under ₹50,000: why ₹35,000 may be enough", "₹50,000 से कम के बैटरी फ़ोन: ₹35,000 क्यों काफ़ी हो सकता है"),
        ("Four battery phones under ₹50,000. In one lab’s test an 8,000 mAh phone outlasted 9,000 mAh ones. See what more money buys and who should skip each.",
         "₹50,000 से कम के चार बैटरी फ़ोन। एक लैब के टेस्ट में 8,000 mAh वाला फ़ोन 9,000 mAh वालों से लंबा चला। जानें कि ज़्यादा पैसे में क्या मिलता है।"),
        ("Which battery phone should you buy under ₹50,000?", "₹50,000 से कम में बैटरी के लिए कौन सा फ़ोन लें?"),
        ("For battery alone, stop at the realme P4s and keep the rest of your money. If speed and long updates matter more than hours, the OnePlus Nord 5 cost even less when we checked.", "सिर्फ़ बैटरी चाहिए तो realme P4s पर रुकें और बाकी पैसे बचाएँ। घंटों से ज़्यादा तेज़ी और लंबे अपडेट ज़रूरी हैं तो OnePlus Nord 5 देखें, जो हमारी जाँच में इससे भी सस्ता था।")),
    "/answers/best-camera-phone-under-40000/": (40000, (NORD5C, N3C, A56, EDGECAM), cam40,
        ("Camera phones under ₹40,000: 4 picks by the photos you take", "₹40,000 से कम के कैमरा फ़ोन: आपकी फ़ोटो के हिसाब से 4 पसंद"),
        ("Pick by the photos you take: portraits, groups, selfies or travel. Four phones under ₹40,000 and three test shots to try in the shop.",
         "अपनी फ़ोटो के हिसाब से चुनें: पोर्ट्रेट, ग्रुप, सेल्फ़ी या सफ़र। ₹40,000 से कम के चार फ़ोन और दुकान पर लेने वाली तीन फ़ोटो।"),
        ("Which camera phone should you buy under ₹40,000?", "₹40,000 से कम में कौन सा कैमरा फ़ोन लें?"),
        ("Start with the OnePlus Nord 5, which readers preferred in a blind photo comparison. For zoom and portraits take the Nothing Phone (3a), which cost less and has a real 2× camera.", "पहले OnePlus Nord 5 देखें, जिसे नाम छुपाकर हुई फ़ोटो तुलना में पाठकों ने ज़्यादा चुना। ज़ूम और पोर्ट्रेट के लिए Nothing Phone (3a) लें, जो सस्ता था और जिसमें असली 2× कैमरा है।")),
    "/answers/camera-mast-hona-chahiye-20k-tak/": (20000, (M7C, INF40, F70C), cam20,
        ("Camera phones under ₹20,000 with OIS: 3 picks", "₹20,000 से कम के OIS वाले कैमरा फ़ोन: 3 पसंद"),
        ("Three phones under ₹20,000 whose main camera has OIS, how to check OIS in the shop, and three photos to take before you pay.",
         "₹20,000 से कम के तीन फ़ोन जिनके मुख्य कैमरे में OIS है, दुकान पर OIS कैसे जाँचें, और पैसे देने से पहले कौन सी तीन फ़ोटो लें।"),
        ("Which phone under ₹20,000 takes good photos?", "₹20,000 से कम में अच्छी फ़ोटो किस फ़ोन से आती है?"),
        ("Among these picks, start with the POCO M7 Pro for a lower price or the Galaxy F70 for longer updates. Both have OIS to reduce blur from hand shake. Compare photos of the same scene before choosing.", "मेगापिक्सल नहीं, OIS देखें। सबसे कम दाम में यह POCO M7 Pro में मिलता है। Samsung Galaxy F70 महँगा है, पर उसमें सितंबर 2031 तक अपडेट बताए गए हैं।")),
    "/answers/camera-sabse-acha-under-30k/": (30000, (N3C, A36C, X7V), cam30,
        ("Best camera phones under ₹30,000: 3 picks for zoom, groups, video", "₹30,000 से कम के अच्छे कैमरा फ़ोन: ज़ूम, ग्रुप, वीडियो की 3 पसंद"),
        ("Three camera phones under ₹30,000 for zoom, group photos and video, what reviewers found, and three photos to take in the shop.",
         "₹30,000 से कम के तीन कैमरा फ़ोन: ज़ूम, ग्रुप फ़ोटो और वीडियो के लिए। समीक्षा में क्या निकला और दुकान पर कौन सी तीन फ़ोटो लें।"),
        ("Which phone has the best camera under ₹30,000?", "₹30,000 से कम में सबसे अच्छा कैमरा किस फ़ोन का है?"),
        ("For most people, the Nothing Phone (3a), because it has a real 2× zoom camera. For 4K/60 from the rear camera, consider the POCO X7 Pro. Its selfie camera stops at 1080p/30.", "ज़्यादातर लोगों के लिए Nothing Phone (3a), क्योंकि इसमें असली 2× ज़ूम कैमरा है। पीछे वाले कैमरे से 4K/60 चाहिए तो POCO X7 Pro देखें। इसका सेल्फ़ी कैमरा 1080p/30 तक है।")),
    "/answers/clean-ui-phone-under-20000/": (20000, (CMF1, G45, F16), clean,
        ("Clean phones under ₹20,000: 3 picks, and how to remove ads", "₹20,000 से कम के साफ़ फ़ोन, और विज्ञापन कैसे हटाएँ"),
        ("Three phones under ₹20,000 with little clutter or long updates, and a ten-minute way to remove extra apps and ads from any phone.",
         "₹20,000 से कम के तीन फ़ोन जिनमें फ़ालतू ऐप कम या अपडेट लंबे हैं, और किसी भी फ़ोन से 10 मिनट में विज्ञापन हटाने का तरीका।"),
        ("Which phone under ₹20,000 has clean software?", "₹20,000 से कम में साफ़ सॉफ़्टवेयर किस फ़ोन में है?"),
        ("The CMF Phone 1 is the cleanest pick. If you will keep the phone for years, take the Samsung Galaxy F16 and spend ten minutes removing its extra apps.", "सबसे साफ़ पसंद CMF Phone 1 है। फ़ोन कई साल चलाना है तो Samsung Galaxy F16 लें और दस मिनट लगाकर फ़ालतू ऐप हटा दें।")),
    "/answers/fast-charging-phone-under-25000/": (25000, (X7F, CE4F, RN13F, P3F), fast25,
        ("Fast-charging phones under ₹25,000: minutes, not watts", "₹25,000 से कम के फास्ट चार्जिंग फ़ोन: वॉट नहीं, मिनट देखें"),
        ("Four fast-charging phones under ₹25,000, measured minutes from 20% to 100%, and who does not need to pay for more watts.",
         "₹25,000 से कम के चार फास्ट चार्जिंग फ़ोन, 20% से 100% तक मापे गए मिनट, और किसे ज़्यादा वॉट पर पैसा नहीं लगाना चाहिए।"),
        ("Which phone charges fastest under ₹25,000?", "₹25,000 से कम में सबसे तेज़ कौन सा फ़ोन चार्ज होता है?"),
        ("The POCO X7 Pro and OnePlus Nord CE4 are level: 34 and 35 minutes from 20% to 100%. The OnePlus cost less when we checked. If you charge overnight, the realme P3 is enough.", "POCO X7 Pro और OnePlus Nord CE4 लगभग बराबर हैं: 20% से 100% तक 34 और 35 मिनट। हमारी जाँच में OnePlus सस्ता था। रात में चार्ज करते हैं तो realme P3 काफ़ी है।")),
    "/answers/fast-charging-phone-under-30000/": (30000, (X7F, K13B, EDGEF, F6), fast30,
        ("Fast-charging phones under ₹30,000, and will your charger work?", "₹30,000 से कम के फास्ट चार्जिंग फ़ोन, और पुराना चार्जर चलेगा?"),
        ("Four fast-charging phones under ₹30,000, how long a refill takes, and why your old 65 W charger may fill them slowly.",
         "₹30,000 से कम के चार फास्ट चार्जिंग फ़ोन, चार्ज होने में कितना समय लगता है, और पुराना 65 W चार्जर धीमा क्यों पड़ सकता है।"),
        ("Which fast-charging phone should you buy under ₹30,000?", "₹30,000 से कम में कौन सा फास्ट चार्जिंग फ़ोन लें?"),
        ("The POCO X7 Pro. The POCO F6 was two minutes quicker in 91mobiles’ test, but the X7 Pro has the bigger battery and cost less. If you want a lighter phone that is rated against water, take the Motorola Edge 60 Fusion.", "POCO X7 Pro। 91mobiles के टेस्ट में POCO F6 दो मिनट तेज़ था, पर X7 Pro की बैटरी बड़ी है और दाम कम था। हल्का और पानी से बचाव की रेटिंग वाला चाहिए तो Motorola Edge 60 Fusion लें। रात में चार्ज करते हैं तो सबसे तेज़ वाला लेना ज़रूरी नहीं।")),
})
SECOND = tuple(PAGES)[6:]

REALME_P3, REALME_14X = "https://www.realme.com/in/realme-p3-5g", "https://www.realme.com/in/realme-14x-5g"
P3W = (P3[0], ("Under ₹20,000", "₹20,000 से कम"),
       ("Rated IP66, IP68 and IP69, with an AMOLED screen and a 6000 mAh battery.", "IP66, IP68 और IP69 रेटिंग, साथ में AMOLED स्क्रीन और 6000 mAh बैटरी।"),
       ("you want an ultrawide camera; it has none.", "आपको अल्ट्रावाइड कैमरा चाहिए; इसमें नहीं है।"))
R14W = ("realme 14x 5G", ("Under ₹15,000", "₹15,000 से कम"),
        ("Rated IP68 and IP69, so it was tested under water too, at the lowest price of these four.", "IP68 और IP69 रेटिंग, यानी पानी में डुबोकर भी जाँचा गया। इन चारों में सबसे कम दाम।"),
        ("you read small text a lot; the screen is HD+ LCD.", "आप छोटे अक्षर बहुत पढ़ते हैं; स्क्रीन HD+ LCD है।"))
X7W = (X7[0], ("Under ₹25,000, and for games", "₹25,000 से कम, गेम के लिए भी"),
       ("Rated IP66, IP68 and IP69, with a fast chip and 256 GB in the version we checked.", "IP66, IP68 और IP69 रेटिंग, तेज़ चिप और हमारे देखे वेरिएंट में 256 GB जगह।"),
       ("you want a light phone; it is 195 g.", "हल्का फ़ोन चाहिए; यह 195 ग्राम का है।"))
T5W = (T5X[0], ("Under ₹30,000, with a big battery", "₹30,000 से कम, बड़ी बैटरी के साथ"),
       ("Rated IP68 and IP69, with a 7200 mAh battery.", "IP68 और IP69 रेटिंग, साथ में 7200 mAh बैटरी।"),
       ("water protection is all you need; the realme P3 costs much less.", "सिर्फ़ पानी से बचाव चाहिए; realme P3 काफ़ी सस्ता है।"))


def water(hi: bool) -> str:
    """What each rating covers, realme India's own test limits, and what to do with a wet phone. Pages read 29 December 2026."""
    iec = LINK("https://www.iec.ch/taxonomy/term/914", "IEC")
    p3, r14 = LINK(REALME_P3, "realme P3"), LINK(REALME_14X, "realme 14x")
    if hi:
        return ('<h2>छींटे या डूबना? कौन सी रेटिंग देखें</h2>' + table(("क्या हो सकता है", "कम से कम यह रेटिंग"), (
                    ("बारिश और छींटे", "IP64"), ("नल की धार", "IP65 या IP66"), ("बाल्टी या सिंक में गिरना", "IP68"), ("गरम पानी की तेज़ धार", "IP69")),
                    "हर नंबर अलग जाँच है। सिर्फ़ IP69 लिखा हो तो उससे IP68 साबित नहीं होता।")
                + f'<p>इन नंबरों का मतलब: {iec}।</p>'
                '<h2>कितना पानी, कितनी देर?</h2>' + table(("फ़ोन", "कंपनी की IP68 जाँच"), ((p3, "2.5 मीटर, 30 मिनट"), (r14, "2 मीटर, 30 मिनट")), "realme India के आँकड़े, 29 दिसंबर 2026 को पढ़े। जाँच ठहरे हुए साफ़ पानी में हुई थी।")
                + '<h2>क्या ये फ़ोन पूरे वाटरप्रूफ हैं?</h2><p>नहीं। अचानक भीगने पर बचने की उम्मीद ज़्यादा है, पर तैरते समय या समुद्र में इस्तेमाल न करें। realme इन दोनों फ़ोन के लिए लिखता है कि पानी में डूबने से हुई ख़राबी वारंटी में नहीं आती और यह बचाव समय के साथ घट सकता है।</p>'
                '<p><strong>फ़ोन भीग जाए तो:</strong> कपड़े से पोंछें और सूखने दें। गीले पोर्ट में चार्जर न लगाएँ।</p>')
    return ('<h2>Splashes or immersion? Which rating to look for</h2>' + table(("What may happen", "Lowest rating to accept"), (
                ("Rain and splashes", "IP64"), ("A running tap", "IP65 or IP66"), ("A fall into a bucket or sink", "IP68"), ("Hot, high-pressure jets", "IP69")),
                "Each number is a separate test, so an IP69 label alone does not establish IP68.")
            + f'<p>What the numbers mean: {iec}.</p>'
            '<h2>How deep, and for how long?</h2>' + table(("Phone", "The maker’s IP68 test"), ((p3, "2.5 metres, 30 minutes"), (r14, "2 metres, 30 minutes")), "realme India’s figures, read on 29 December 2026. The tests used still, clear water.")
            + '<h2>Are these phones fully waterproof?</h2><p>No. They have a better chance of surviving an accident, but do not swim with them or take them into the sea. For both realme phones, realme says damage from immersion is not covered by the warranty and the protection can weaken with wear.</p>'
            '<p><strong>If the phone gets wet:</strong> wipe it and let it dry. Do not plug a cable into a wet port.</p>')


PAGES["/answers/paani-se-bachne-wala-phone-under-30000/"] = (30000, (P3W, R14W, X7W, T5W), water,
    ("Waterproof phones under ₹15,000, ₹20,000 and ₹30,000: 4 picks", "₹15,000, ₹20,000 और ₹30,000 तक के वाटरप्रूफ फ़ोन: 4 पसंद"),
    ("Four IP68 phones under ₹30,000 by budget, how deep realme tested two of them, and why water damage is still outside the warranty.",
     "₹30,000 से कम के चार IP68 फ़ोन बजट के हिसाब से, realme ने दो फ़ोन कितने गहरे पानी में जाँचे, और पानी की ख़राबी वारंटी में क्यों नहीं आती।"),
    ("Which waterproof phone should you buy under ₹30,000?", "₹30,000 से कम में पानी से बचाव वाला कौन सा फ़ोन लें?"),
    ("Take the realme P3 if you can spend up to ₹20,000: realme rates it IP66, IP68 and IP69. Under ₹15,000, take the realme 14x. Both passed realme’s test under still, clear water, but no phone here is fully waterproof.",
     "₹20,000 तक का बजट है तो realme P3 लें: realme ने इसे IP66, IP68 और IP69 रेटिंग दी है। ₹15,000 से कम में realme 14x लें। realme की ठहरे साफ़ पानी वाली जाँच में दोनों पास हुए, पर यहाँ कोई फ़ोन पूरी तरह वाटरप्रूफ नहीं है।"))
REVISED["/answers/paani-se-bachne-wala-phone-under-30000/"] = "2026-12-29"


def gaming(root: Path) -> int:
    """The gaming page already names its picks and tests; it gains the one measured fan comparison."""
    for hi in (False, True):
        path = _file(root, ("/hi" if hi else "") + "/answers/gaming-phone-under-30000/")
        markup = path.read_text("utf-8")
        at = markup.index("</section>", markup.index('id="answer-quick"')) + len("</section>")
        markup = markup[:at] + f'<section class="cw-ua" id="answer-extra">{fan_test(hi)}</section>' + markup[at:]
        path.write_text(markup.replace("</head>", CSS + "</head>", 1), "utf-8")
    return 2

KEEP_LIST = {r for r in PAGES if "mah-battery" in r or "best-battery" in r}


def cards(root: Path, cap: int, picks, hi: bool) -> str:
    phones = {p["n"]: p for p in json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}
    n, out, gaps = int(hi), [], design.launch_gaps()
    for name, role, why, skip in picks:
        key, url = KEYS[name], phones[name]["u"]
        seen = bp.seen(key)
        if seen[0] >= cap:
            raise RuntimeError(f"{name} now costs {seen[0]}; it no longer fits under {cap}")
        if hi and "#" not in url and _file(root, "/hi" + url).is_file():
            url = "/hi" + url
        price, buy = design.price_row(name, seen, gaps, hi, key=KEYS[name])
        out.append(f'<article class="cw-pick" data-pick="{escape(name, quote=True)}">{photo(key, name, hindi=hi, root=root)}<p class="cw-role">{esc(role[n])}</p>'
                   f'<h3><a href="{escape(url, quote=True)}">{esc(name)}</a></h3>'
                   f'{price}'
                   f'<p>{esc(why[n])}</p><p><strong>{"न लें अगर" if hi else "Skip it if"}</strong> {esc(skip[n])}</p>{buy}</article>')
    head = f"हमारी {len(picks)} पसंद" if hi else f"Our {('three', 'four', 'five')[len(picks) - 3]} picks"
    return PICK_CSS + bp.MORE_CSS + f'<section id="top-picks"><h2>{head}</h2>{"".join(out)}</section>'


def before_paying(cap: int, hi: bool) -> str:
    if hi:
        return (f'<section id="answer-checks"><h2>पैसे देने से पहले</h2><ul><li>दुकान के पेज पर वही RAM, स्टोरेज और रंग चुनें जो यहाँ लिखा है। दाम ₹{cap:,} से ऊपर निकल गया हो तो रुकें।</li>'
                '<li>देखें कि डिब्बे में चार्जर है या नहीं: <a href="/hi/guides/charger-in-box/">कौन से फ़ोन के साथ चार्जर मिलता है</a>।</li>'
                '<li>इन फ़ोन को हमने ख़ुद चलाकर नहीं देखा। पसंद कंपनी की स्पेसिफिकेशन, नाम के साथ बताए गए टेस्ट और तारीख़ वाले दाम पर टिकी है।</li></ul></section>')
    return (f'<section id="answer-checks"><h2>Before you pay</h2><ul><li>On the store page, choose the same RAM, storage and colour shown here. If the price has gone above ₹{cap:,}, stop.</li>'
            '<li>See whether a charger comes in the box: <a href="/guides/charger-in-box/">which phones include one</a>.</li>'
            '<li>We have not used these phones ourselves. The picks rest on maker specifications, tests we name and link, and dated store prices.</li></ul></section>')


def answers(root: Path) -> int:
    done = 0
    for route, (cap, picks, extra, titles, descriptions, heads, short) in PAGES.items():
        for hi in (False, True):
            path, n = _file(root, ("/hi" if hi else "") + route), int(hi)
            reviewed = REVISED.get(route, REVIEWED)
            markup = retitle(path.read_text("utf-8"), titles[n], descriptions[n], heads[n])
            markup = re.sub(r"<title>.*?</title>", lambda m: f"<title>{esc(titles[n])}</title>", markup, count=1, flags=re.S)
            for prop, text in (("title", titles[n]), ("description", descriptions[n])):
                markup = re.sub(rf'(<meta (?:name|property)="(?:og:|twitter:)?{prop}" content=")[^"]*', lambda m, t=text: m.group(1) + esc(t), markup)
            start, end = markup.index("</h1>") + 5, markup.index('<aside class="answer-related"')
            by = (f'<p class="byline">Coupon World · <time datetime="{reviewed}">{day(reviewed, True)}</time> को जाँचा</p>' if hi else
                  f'<p class="byline">Coupon World · Reviewed <time datetime="{reviewed}">{day(reviewed, False)}</time></p>')
            old = markup[start:end]
            keep = ""
            if route in KEEP_LIST:  # the full list stays, folded, for readers who want every match
                listed = re.search(r'<section[^>]*id="(?:answer|battery)-compare"[^>]*>.*?</section>', old, re.S)
                if not listed:
                    raise RuntimeError(f"Comparison list missing: {route}")
                block = listed.group(0)
                if "best-battery" in route:  # the table is useful; the range arithmetic around it is not
                    rows = re.search(r"<table.*?</table>", block, re.S)
                    block = f'<section class="answer-numbers" id="answer-compare"><div class="table-wrap">{rows.group(0)}</div></section>'
                keep = f'<details class="cw-ua-all"><summary>{"इस शर्त पर खरे सभी दर्ज फ़ोन" if hi else "Every phone on file that matches"}</summary>{block}</details>'
                method = re.search(r'<section[^>]*id="answer-method"[^>]*>.*?</section>', old, re.S)
                if hi and method and re.search("[67]000mah", route):
                    keep = method.group(0) + keep  # charger cost and pocket-fit checks, written for Hindi readers
            here = re.search(r'id="((?:answer|battery)-compare)"', keep)
            jump = ""
            if here:
                links = [("top-picks", "हमारी पसंद" if hi else "Our picks"), ("answer-extra", "क्या काफ़ी है" if hi else "Is it enough?")] if "5000mah" in route else [
                    ("top-picks", "हमारी पसंद" if hi else "Our picks"), ("answer-extra", "टेस्ट के घंटे" if hi else "Tested hours")]
                if 'id="answer-method"' in keep:
                    links.append(("answer-method", "चार्जर जोड़कर बजट मिलाएँ" if "6000mah" in route else "जेब में रखने की छोटी जाँच"))
                links.append((here.group(1), "सभी फ़ोन" if hi else "All phones"))
                jump = f'<nav class="answer-toc" aria-label="{"इस पेज पर" if hi else "On this page"}">' + "".join(f'<a href="#{i}">{x}</a>' for i, x in links) + "</nav>"
            body = (by + f'<section id="answer-quick" class="quick-answer"><h2>{"सीधा जवाब" if hi else "Short answer"}</h2><p>{esc(short[n])}</p></section>' + jump
                    + cards(root, cap, picks, hi) + f'<section class="cw-ua" id="answer-extra">{extra(hi)}</section>' + keep + before_paying(cap, hi))
            markup = markup[:start] + body + markup[end:]
            markup = re.sub(r'("dateModified"\s*:\s*")[\d-]+', lambda m: m.group(1) + reviewed, markup)
            path.write_text(markup.replace("</head>", CSS + "</head>", 1), "utf-8")
            done += 1
    return done


# --- accessories -------------------------------------------------------------

APPLE_FAST = "https://support.apple.com/en-in/102574"
T2510 = "https://www.samsung.com/in/mobile-accessories/25w-power-adapter-white-ep-t2510nwngin/"
XIAOMI = "https://www.mi.com/in/product/xiaomi-power-bank-4i-20000mah-33w-sonic-charge/specs"
BUDS3 = "https://www.oneplus.in/oneplus-buds-3/specs"


def phone_links(root: Path, watts: int) -> str:
    rows = json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
    hit = [p for p in rows if p["n"].startswith("Samsung Galaxy") and p["s"].get("w") == watts and "#" not in p["u"]]
    return '<ul class="cw-phones">' + "".join(f'<li><a href="{p["u"]}">{esc(p["n"].removeprefix("Samsung "))}</a></li>' for p in hit) + "</ul>"


def apple(root: Path) -> tuple:
    manual = "https://support.apple.com/en-in/guide/iphone/iph301fc905/27/ios/27"
    store = "https://www.apple.com/in/shop/product/muvr3hn/a/20w-usb-c-power-adapter"
    speed = "https://support.apple.com/en-in/120619"
    warranty = "https://www.apple.com/in/legal/warranty/products/accessory-warranty-english.html"
    rows = (("iPhone 17e, iPhone Air", "Yes. Apple quotes around 30 minutes to 50% with 20 W or higher"),
            ("iPhone 15 and iPhone 16 models", "Yes. Use the USB-C cable supplied with the phone"),
            ("iPhone 8 to iPhone 14, SE (2nd/3rd gen)", "Yes, with a USB-C to Lightning cable"),
            ("iPhone 17, 17 Pro, 17 Pro Max", "It charges, but Apple’s 20-minute figure needs 40 W or more"),
            ("iPhone 18 Pro, 18 Pro Max, iPhone Duo", "It charges. Apple’s fastest target needs its 40 W Dynamic (60 W max) or comparable ≥60 W USB PD 3.2 with AVS"))
    return ("Apple 20W charger: which iPhones does it suit?", "Which iPhones charge fast on Apple’s 20W USB-C adapter, which need 40W or more, which cable to use, and who should buy a bigger one.",
            "Apple 20W USB-C adapter: is it right for your iPhone?",
            "enough for everyday charging on compatible iPhones from the 8 onwards. The 17e and Air have Apple’s 30-minute target with 20 W. For the 17, 17 Pro, 17 Pro Max and newer 18 Pro/Duo models, see the higher-power requirements below if speed matters.",
            '<h2>Find your iPhone</h2>' + table(("iPhone", "Is 20 W enough?"), rows, f'From {LINK(APPLE_FAST, "Apple’s fast-charging page")}. Times refer to 50% in the maker’s conditions, not a guarantee.')
            + '<h2>Electrical ratings to match on the adapter</h2>'
            + table(("Feature", "Maker lists"), (("Power input", "100–240 V AC, 50/60 Hz"), ("USB-C output", "5 V × 3 A (15 W) or 9 V × 2.2 A (about 20 W)"),
                                                  ("India store part", "MUVR3HN/A · white, Type D (India) plug"), ("Cable", "Separate; not supplied with the adapter")),
                    f'{LINK(manual, "Apple safety guide")} for the electrical ratings; {LINK(store, "India store product")} for the plug and contents. Match the seller’s actual label: earlier stock may have a different part number.')
            + '<h2>Keep your current charger or upgrade?</h2><ol>'
              '<li>Use an intact, compatible cable and a dedicated wall adapter rather than a USB hub or car socket. Put the phone at a similar starting percentage and room temperature for each comparison, with the screen off.</li>'
              '<li>On iOS 26 or later, open Settings → Battery and compare the estimated time to the same charging target for your current charger and the alternative. A similar estimate is a reason to keep the existing adapter.</li>'
              '<li>On iOS 18 or later, Slow Charger means faster charging may be possible, not that your charger is defective. An Incompatible Charger notification on iOS 26 means the phone has detected power connected but not charging.</li>'
              f'</ol><p>Games, video, accessories and heat can slow charging. This is your own check, not a lab result. {LINK(speed, "Apple’s charging-speed guidance")}.</p>'
              '<h2>Wired 20 W is not 20 W MagSafe</h2><p>For compatible older MagSafe iPhones (12–15), a 20 W adapter may support up to 15 W wirelessly; mini models have lower limits. For the 16, 17 and Air, Apple recommends a 30 W or higher adapter for faster MagSafe charging. For the 18 Pro models and Duo, Apple specifies 35 W or above with MagSafe for its roughly 30-minute-to-50% wireless target. Check the exact MagSafe model and phone limit.</p>'
              f'<p>{LINK(APPLE_FAST, "Apple’s wired and wireless charging requirements")} · {LINK("https://support.apple.com/en-in/105047", "MagSafe charger compatibility")}.</p>'
              '<h2>Before you order</h2><ul><li>The box has the adapter only. The cable is sold separately, so check your phone’s port first.</li>'
              '<li>Charging often slows as the battery fills. A stronger adapter may save time earlier in the charge.</li>'
              '<li>A compatible USB-C PD charger from another brand can also work. For Apple’s quoted times, match the phone, protocol and power requirements above; an 18 W charger is not a universal fast-charge guarantee.</li>'
              f'<li>Apple’s accessory warranty covers manufacturing defects for one year under its terms. Keep the purchase receipt and contact Apple if needed. {LINK(warranty, "Apple accessory warranty (India)")}.</li></ul>'
              '<p>Buying a phone too? Check <a href="/guides/charger-in-box/">which phones come with a charger in the box</a>.</p>')


def samsung(root: Path) -> tuple:
    return ("Samsung 25W charger EP-T2510: phones, price, original or fake", "Which Galaxy phones suit the Samsung EP-T2510 25W charger, 25W against 45W, the price we saw, how long a full charge takes and how to spot a fake.",
            "Samsung 25W charger (EP-T2510): is it right for your Galaxy?",
            "a good fit for a Galaxy that supports 25 W. A 45 W phone can use this adapter at up to 25 W. Check the model code. EP-T2510N comes without a cable. EP-T2510X includes a USB-C to USB-C cable.",
            f'<h2>Galaxy phones that top out at 25 W</h2><p>A 45 W adapter will not make these faster, so 25 W is all you need.</p>{phone_links(root, 25)}'
            f'<h2>Galaxy phones that take 45 W</h2><p>These charge on 25 W too, only slower at the start.</p>{phone_links(root, 45)}<p>The Galaxy S26 Ultra takes up to 60 W. This charger works with it, but well below its top speed.</p>'
            f'<p>How much slower? {LINK("https://www.sammobile.com/news/samsung-galaxy-a56-a36-45w-charging/", "Samsung’s figure for the A56 and A36")}, reported by SamMobile, is 68 minutes to full with 45 W. '
            f'{LINK("https://www.gsmarena.com/samsung_galaxy_a56-review-2812p3.php", "GSMArena")} timed the A56 at 73 minutes on a 45 W charger. We found no lab time for the A56 on this 25 W adapter. If you charge overnight, save the money.</p>'
            '<h2>Before you order</h2><ul><li>Add a USB-C to USB-C cable if you do not have one.</li><li>Not a Samsung owner? It uses the USB PD and PPS standards, so many other phones charge on it, but OnePlus, realme, OPPO, vivo and Xiaomi phones may not reach their own advertised speed.</li>'
            f'<li>Match the model number EP-T2510 with {LINK(T2510, "Samsung India’s page")} before paying.</li></ul><p>Choosing between the two? Read <a href="/answers/galaxy-a36-vs-galaxy-a56/">Galaxy A36 or A56</a>.</p>')


# 60 Wh out of 74 Wh is Xiaomi's rating for its cable-attached bank of the same cell size;
# phone cells are taken at 3.85 V and one tenth is lost inside the phone.
USABLE_WH, CELL_V, KEPT = 60, 3.85, 0.9


def refills(mah: int) -> str:
    return f"{USABLE_WH * KEPT / (mah / 1000 * CELL_V):.1f}"


def powerbank(root: Path) -> tuple:
    rows = [(name, f"{mah:,} mAh", f"About {refills(mah)}") for name, mah in (("iPhone 16", 3561), ("Phone with", 5000), ("Phone with", 6500), ("Phone with", 7000))]
    rows = [(rows[0][0], rows[0][1], rows[0][2])] + [("Any phone", r[1], r[2]) for r in rows[1:]]
    product = "https://www.mi.com/in/product/xiaomi-power-bank-4i-20000mah-33w-sonic-charge/"
    warranty = "https://www.mi.com/in/support/policy/warranty/"
    airindia = "https://www.airindia.com/in/en/travel-information/baggage-guidelines/restricted-baggage.html"
    indigo = "https://www.goindigo.in/information/baggage-policy.html"
    return ("Xiaomi Power Bank 4i 20000mAh: how many charges, and flight rules", "About how many times the Xiaomi 4i 20,000 mAh power bank fills your phone, how long it takes to refill, and whether you can fly with it in India.",
            "Xiaomi Power Bank 4i 20,000 mAh: how many charges will you get?",
            "expect close to three full charges of a 5,000 mAh phone as an estimate, not four. It is good for trips and power cuts, but at 440 g it is heavy for a pocket and takes several hours to refill.",
            '<h2>How many times will it fill your phone?</h2>' + table(("Phone", "Battery", "Full charges"), rows, "Our estimate, not a test. Heat, cable and phone use will change it.")
            + f'<p>Why not 20,000 ÷ 5,000 = 4? The cells and USB output use different voltages, and energy is lost in conversion. {LINK("https://www.mi.com/ng/product/xiaomi-33w-power-bank-20000mah-integrated-cable/specs/", "Xiaomi rates a similar 74 Wh bank")} at 12,000 mAh at 5 V. That different model is a proxy, not measured 4i output; the estimate assumes 60 Wh at USB output, phone cell voltage of 3.85 V and 90% transfer efficiency. The 4i’s India page gives no delivered-energy rating. The iPhone 16 battery example is from {LINK("https://www.apple.com/ie/iphone-16/specs/", "Apple’s declared 3,561 mAh for A3287")}, also listed by {LINK("https://www.apple.com/in/iphone-16/specs/", "Apple India")}.</p>'
              '<h2>What will fit in your bag?</h2>'
            + table(("Feature", "India PB2030IN"), (("Size", "150.6 × 72.2 × 26.3 mm"), ("Battery", "Lithium-ion, 74 Wh · two 10,000 mAh cells at 3.7 V"),
                                                ("Weight", "440 g"), ("Working temperature", "5–35 °C"), ("Colour options", "Nitro Green, Turbo Blue, Jet Black"),
                                                ("USB-C input", "5 V/3 A; 9 V/2.5 A; 12 V/2.5 A"),
                                                ("USB-C output", "5 V/3 A; 9 V/3 A; 11 V/3 A; 12 V/2.5 A; 15 V/2 A; 20 V/1.5 A"),
                                                ("USB-A output (one port)", "5 V/3 A; 9 V/2.23 A; 10 V/2.25 A; 12 V/1.67 A")),
                    f'{LINK(XIAOMI, "Xiaomi India specifications")}. Put a similarly sized object in your pocket or bag before buying.')
            + f'<p>Xiaomi also describes a PC+ABS case and support for USB Power Delivery and Quick Charge 3.0. {LINK(product, "Maker product details")}.</p><h2>Refilling it takes hours: check your existing adapter</h2><p>{LINK(XIAOMI, "Xiaomi India")} specifies about 6.9 hours with 9 V / 2 A (18 W) and about 10.5 hours with 5 V / 2 A (10 W), using the supplied cable. The bank accepts up to 30 W at 12 V / 2.5 A; a 33 W or 65 W charger label alone does not establish that output mode. No official 30 W refill time is given.</p>'
              '<p>Read the Output line printed on the wall charger. Match its voltage/current with the bank’s supported input, connect by USB-C and allow enough time before departure. Do not assume a proprietary phone charging mode works on this bank.</p>'
              '<h2>Can you take it on a flight in India?</h2><p>At 74 Wh it is below the usual 100 Wh limit. As an example, Air India says up to two eligible power banks per passenger in cabin baggage, contacts protected, not in the overhead bin or checked bag. Do not use or recharge the bank on board. Follow the operating airline’s instructions and security checks.</p>'
              f'<p>{LINK(airindia, "Air India restricted baggage")} · {LINK(indigo, "IndiGo baggage policy")}. A readable Wh label helps; this is not clearance for any particular flight.</p>'
              f'<h2>Will it fast-charge your phone?</h2><ul><li>33 W is the maximum from USB-C at 11 V / 3 A. Using two ports together shares 15 W (5 V / 3 A).</li><li>{LINK(XIAOMI, "Xiaomi’s list")} does not document PPS, so do not assume Samsung Galaxy Super Fast Charging at 25 or 45 W. {LINK("https://www.samsung.com/in/support/mobile-devices/enable-fast-charging-and-fast-wireless-charging-samsung-galaxy/", "Samsung’s charging guidance")}.</li>'
              f'<li>One USB-C and two USB-A ports are available. To charge a low-power accessory such as a watch or earbuds, Xiaomi describes a double press of the button for low-current mode. {LINK(product, "Xiaomi product guide")}.</li></ul>'
              f'<p><strong>Warranty:</strong> Xiaomi India lists one year on the power bank and six months for its supplied cable, subject to warranty conditions. For the original purchaser, this is carry-in service at an authorised centre. Keep the matching original invoice and model/serial information; damage from misuse is excluded. {LINK(warranty, "India warranty policy")}.</p>')


def buds3(root: Path) -> tuple:
    rows = (("OnePlus phone", "Hi-Res requires LHDC 4.0 or later; built-in earbud settings on supported OnePlus phones running Android 12 or later"), ("Other Android phone", "HeyMelody (Android 7 or later for Hi-Res); the phone must support LHDC 4.0 or later"),
            ("iPhone", "Noise cancelling and sound settings through HeyMelody. No Hi-Res"))
    toms = "https://www.tomsguide.com/reviews/oneplus-buds-3"
    _what, last, stock, _url, when = design.SEEN["/accessories/oneplus-buds-3/"]
    newer = json.loads((Path(__file__).resolve().parents[1] / "data/earbud_flipkart_price_rechecks.json").read_text("utf-8"))["EB05"]
    sold = "" if stock else f" They were sold out on Flipkart on {day(when, False)}, last listed at ₹{last:,}."
    instead = f" The newer Nord Buds 4 was ₹{newer['price_inr']:,} on {day(newer['checked_on'], False)} and advertises a higher peak ANC figure (52 dB vs 49 dB). That does not establish better noise reduction in your ears." if newer["price_inr"] < last else ""
    return ("OnePlus Buds 3 in India: still worth buying? Price, iPhone use", "Should you still buy the OnePlus Buds 3? Last price seen, newer options, use with an iPhone or any Android, battery, call quality and gaming delay.",
            "OnePlus Buds 3: still worth buying, and do you need a OnePlus phone?",
            f"not for most people now. This is a January 2024 model.{sold}{instead} You do not need a OnePlus phone: noise cancelling and Bluetooth audio do not require one; use a compatible phone and the supported HeyMelody app.",
            '<h2>Find your phone</h2>' + table(("Your phone", "What you get"), rows, f'From {LINK(BUDS3, "OnePlus India")} and {LINK(toms, "Tom’s Guide’s review")}.')
            + '<h2>How long will they play?</h2>' + table(("Use", "Earbuds", "With the case"), (("AAC, noise cancelling off", "10 h", "44 h"), ("AAC, noise cancelling on", "6.5 h", "28 h"), ("LHDC, noise cancelling off", "7 h", "30 h"), ("LHDC, noise cancelling on", "5.5 h", "24 h")), "OnePlus India ratings at 50% volume; case totals require charging breaks.")
            + f'<p>Turning on noise cancelling, LHDC and spatial audio together cuts playing time by about 2.5 hours, {LINK("https://www.tomsguide.com/reviews/oneplus-buds-3", "Tom’s Guide found")}. So plan on the noise-cancelling figure, not on 44 hours.</p>'
            + f'<p><strong>For six hours of classes or work:</strong> the maker rates a single charge for up to 6.5 h with AAC and ANC, 5.5 h with LHDC and ANC, but only up to 4 h for calls with ANC or transparency. Plan a charging break for continuous calls. {LINK(BUDS3, "OnePlus India specifications")} distinguishes a 10-minute top-up of the buds alone (up to 2 h of music) from the buds plus case (up to 7 h in total), both using AAC with ANC off.</p>'
            + f'<p>{LINK("https://www.gadgets360.com/audio/reviews/oneplus-buds-3-review-specifications-india-5150004", "Gadgets 360’s own review")} reported about six hours per charge on AAC with ANC and about five with LHDC. If long listening matters, try AAC before paying extra for Hi-Res. Actual runtime depends on fit, volume, age and calls.</p>'
              '<h2>Skip them if</h2><ul><li>you want wireless charging; the case has only USB-C.</li><li>you need a case that can get wet. IP55 is for the earbuds, not the case.</li><li>the store asks more than the ₹5,499 they launched at in January 2024, or nearly as much as the Pro pair. Compare <a href="/accessories/earbuds-20/eb12/">the OnePlus Buds Pro 3</a> first.</li></ul>')


ACCESSORIES = {"/accessories/apple-20w-usb-c-adapter/": apple, "/accessories/samsung-ep-t2510-25w/": samsung,
               "/accessories/xiaomi-power-bank-4i-20000-33w/": powerbank, "/accessories/oneplus-buds-3/": buds3}


def accessories(root: Path) -> int:
    for route, build in ACCESSORIES.items():
        path = _file(root, route)
        title, description, head, short, body = build(root)
        markup = path.read_text("utf-8")
        name = re.search(r"<h1[^>]*>(.*?)</h1>", markup, re.S).group(1)
        # The product name stays in the breadcrumb and schema; only the headline asks the question.
        markup = re.sub(r"<title>.*?</title>", lambda m: f"<title>{esc(title)}</title>", markup, count=1, flags=re.S)
        for prop, text in (("title", title), ("description", description)):
            markup = re.sub(rf'(<meta (?:name|property)="(?:og:|twitter:)?{prop}" content=")[^"]*', lambda m, t=text: m.group(1) + esc(t), markup)
        markup = re.sub(r"(<h1[^>]*>).*?</h1>", lambda m: m.group(1) + esc(head) + "</h1>", markup, count=1, flags=re.S)
        markup = re.sub(r'<p class="cr-answer">.*?</p>', lambda m: f'<p class="cr-answer"><strong>Short answer:</strong> {esc(short)}</p>', markup, count=1, flags=re.S)
        markup = re.sub(r'<p class="cr-lead">.*?</p>', "", markup, count=1, flags=re.S)
        # The generic "facts mean / before you buy / not verified" blocks give way to the real answer.
        facts = re.search(r'<h2>Specifications and evidence</h2>.*?</dl>\s*<p>.*?</p>', markup, re.S)
        meta = re.search(r'<div class="cr-meta">.*?</div>', markup, re.S)
        end = markup.index("<section><h2>Continue researching</h2>")
        seen = "2026-12-31" if route in {"/accessories/apple-20w-usb-c-adapter/", "/accessories/xiaomi-power-bank-4i-20000-33w/"} else ("2026-12-28" if route in design.SEEN else REVIEWED)
        by = f'<p>Reviewed <time datetime="{seen}">{day(seen, False)}</time>.</p>'
        block = f'<section class="cw-ua" id="fit">{body}</section>' + facts.group(0).replace("Specifications and evidence", f"{name}: maker specifications") + by
        markup = markup[:meta.start()] + block + markup[end:]
        markup = re.sub(r'(<figure class="cr-product-art"[^>]*><img\b[^>]*?) alt=""', lambda m: f'{m.group(1)} alt="Drawing of the product type, not a photo of the {esc(name)}"', markup, count=1)
        path.write_text(markup.replace("</head>", CSS + "</head>", 1), "utf-8")
    return len(ACCESSORIES)


def related(root: Path) -> int:
    """Links from pages about the same phone or budget, so readers and crawlers reach the answer."""
    def phones(pattern: str, pre: str) -> list[str]:
        return ["/" + p.relative_to(root).as_posix().removesuffix("index.html") for p in sorted(root.glob(pre + "phones/" + pattern + "/index.html"))]
    plans = [("/accessories/apple-20w-usb-c-adapter/", "Is Apple’s 20W charger enough for your iPhone?", phones("*iphone-*", ""), False),
             ("/accessories/samsung-ep-t2510-25w/", "Which Galaxy phones suit Samsung’s 25W charger?", phones("samsung-galaxy-[amf]*", ""), False),
             ("/accessories/oneplus-buds-3/", "OnePlus Buds 3: still worth buying?", ["/accessories/earbuds-20/eb12/", "/guides/earbuds-buying-guide/"], False),
             ("/accessories/xiaomi-power-bank-4i-20000-33w/", "How many charges does a 20,000 mAh power bank give?", phones("redmi-*", "") + ["/guides/charger-in-box/"], False)]
    for route, (_cap, picks, _extra, _t, _d, heads, _s) in PAGES.items():
        for hi in (False, True):
            pre = "/hi" if hi else ""
            slugs = [f"{pre}/answers/5g-mobile-under-{_cap}/"] if _cap in (20000, 25000, 30000) else []
            for name, *_ in picks:
                slugs += [f"{pre}/phones/{re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')}/"]
            plans.append((pre + route, heads[int(hi)], slugs, hi))
    added = 0
    for target, text, pages, hi in plans:
        for page in pages:
            path = _file(root, page)
            markup = path.read_text("utf-8") if path.is_file() else ""
            if page == target or f'href="{target}"' in markup or markup.count("</main>") != 1 or re.search(r'http-equiv=["\']?refresh|name="robots" content="noindex', markup, re.I):
                continue
            block = f'<p class="cw-related"><strong>{"आगे देखें" if hi else "Related"}:</strong> <a href="{target}">{esc(text)}</a></p>'
            path.write_text(markup.replace("</main>", block + "</main>", 1), "utf-8")
            added += 1
    return added


def publish(root: Path) -> dict:
    return {"answers": answers(root), "gaming": gaming(root), "accessories": accessories(root), "links added": related(root),
            "designed": design.publish(root, PAGES, ACCESSORIES)}

"""Rewrites answers Google has found but not opened, one buyer decision at a time.

Six questions and four accessories, first ten rows of the "Discovered - currently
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
from python.under_30k_picks import CSS as PICK_CSS, store_cell

REVIEWED = "2026-12-24"
CSS = """<style>.cw-ua{margin:24px 0}.cw-ua table{width:100%;min-width:0;table-layout:fixed;border-collapse:collapse;background:#fff;color:#10283a}
.cw-ua th,.cw-ua td{padding:.55rem .5rem;border:1px solid #d6e4e1;text-align:left;vertical-align:top;white-space:normal;overflow-wrap:anywhere;font-size:.95rem}
.cw-ua thead th{background:#e8f3f0;color:#10283a}.cw-ua caption{text-align:left;padding:0 0 .5rem;font-size:.9rem}
.cw-ua-all{margin:20px 0}.cw-ua-all summary{cursor:pointer;font-weight:700;padding:.6rem 0}</style>"""

KEYS = {**bp.PHONES, "Redmi 15 5G": "redmi|15 5g", "iQOO Z10x 5G": "iqoo|z10x 5g", "Samsung Galaxy A17 5G": "samsung|galaxy a17 5g",
        "Motorola Edge 60 Fusion": "motorola|edge 60 fusion", "OPPO K13 Turbo 5G": "oppo|k13 turbo 5g", "Samsung Galaxy A36 5G": "samsung|galaxy a36 5g",
        "realme 16 5G": "realme|16 5g", "Redmi Note 13 5G": "redmi|note 13 5g", "vivo T5x 5G": "vivo|t5x 5g"}

NINE1 = "https://www.91mobiles.com/"
LAB = {  # 91mobiles' own PCMark run, 100% to 20%, read 24 Dec 2026: minutes, page
    "realme P3": (6000, "12 h 44 min", NINE1 + "realme-p3-price-in-india?ty=benchmark-scores"),
    "vivo T4x 5G": (6500, "14 h 11 min", NINE1 + "vivo-t4x-price-in-india?ty=benchmark-scores"),
    "iQOO Z10x 5G": (6500, "14 h 21 min", NINE1 + "iqoo-z10x-price-in-india?ty=benchmark-scores"),
    "Redmi 15 5G": (7000, "14 h 54 min", NINE1 + "reviews/redmi-15-5g-review/"),
    "realme P4x": (7000, "17 h 38 min", NINE1 + "realme-p4x-price-in-india?ty=benchmark-scores"),
    "realme P4R 5G": (8000, "15 h 55 min", NINE1 + "reviews/top-5-battery-life-phones-under-rs-30000-november-2026/"),
    "OnePlus N6 5G": (8000, "18 h 17 min", NINE1 + "oneplus-n6-5g-price-in-india?ty=benchmark-scores"),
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
        ("you want the longest updates; it has 4 years of security updates against 6 on the Nothing.", "आपको सबसे लंबे अपडेट चाहिए; इसमें 4 साल के security update हैं, Nothing में 6।"))
K13 = ("OPPO K13 Turbo 5G", ("Biggest battery with AMOLED", "AMOLED के साथ सबसे बड़ी बैटरी"),
       ("7000 mAh battery with 80 W charging, an AMOLED screen and the quick Dimensity 8450 chip.",
        "80 W चार्जिंग वाली 7000 mAh बैटरी, AMOLED स्क्रीन और तेज़ Dimensity 8450 चिप।"),
       ("you want an ultrawide camera; the second camera is only a 2 MP monochrome.", "आपको अल्ट्रावाइड कैमरा चाहिए; दूसरा कैमरा सिर्फ़ 2 MP का मोनोक्रोम है।"))
T4X = ("vivo T4x 5G", ("Best balance of speed and hours", "तेज़ी और बैटरी का सबसे अच्छा मेल"),
       ("6500 mAh battery, 44 W charging and a Dimensity 7300 chip. The version we checked has 8 GB of RAM.",
        "6500 mAh बैटरी, 44 W चार्जिंग और Dimensity 7300 चिप। हमारे देखे वेरिएंट में 8 GB RAM है।"),
       ("you want an AMOLED screen; this one is LCD.", "आपको AMOLED स्क्रीन चाहिए; इसमें LCD है।"))
R15 = ("Redmi 15 5G", ("Biggest battery and most storage", "सबसे बड़ी बैटरी, सबसे ज़्यादा जगह"),
       ("7000 mAh battery and, in the version we checked, 8 GB of RAM with 256 GB of storage.",
        "7000 mAh बैटरी और हमारे देखे वेरिएंट में 8 GB RAM के साथ 256 GB जगह।"),
       ("you use the phone with one hand; it is 217 g with a 6.9-inch screen.", "आप एक हाथ से फ़ोन चलाते हैं; यह 217 ग्राम का है और स्क्रीन 6.9 इंच की।"))
M17E = ("Samsung Galaxy M17e 5G", ("For parents who keep a phone for years", "माता-पिता के लिए, जो फ़ोन सालों चलाते हैं"),
        ("6000 mAh battery and 6 years of security updates from launch.", "6000 mAh बैटरी और लॉन्च से 6 साल के security update।"),
        ("you want speed; the version we checked has 4 GB of RAM and it charges at 25 W.", "आपको तेज़ी चाहिए; हमारे देखे वेरिएंट में 4 GB RAM है और चार्जिंग 25 W की है।"))
Z10X = ("iQOO Z10x 5G", ("Most battery for the least money", "सबसे कम पैसे में ज़्यादा बैटरी"),
        ("6500 mAh battery, 44 W charging and the same Dimensity 7300 chip as the vivo T4x.",
         "6500 mAh बैटरी, 44 W चार्जिंग और वही Dimensity 7300 चिप जो vivo T4x में है।"),
        ("you will keep it past 3 years; its security updates run for 3 years from launch.", "आप इसे 3 साल से ज़्यादा चलाएँगे; इसके security update लॉन्च से 3 साल तक हैं।"))
A17 = ("Samsung Galaxy A17 5G", ("Slim, light and supported longest", "पतला, हल्का और सबसे लंबे अपडेट"),
       ("192 g and 7.5 mm thick, with OIS and 6 years of security updates from launch. Its battery is 5000 mAh.",
        "192 ग्राम और 7.5 mm पतला, साथ में OIS और लॉन्च से 6 साल के security update। बैटरी 5000 mAh की है।"),
       ("you top up in short breaks; it charges at 25 W.", "आप बीच-बीच में जल्दी चार्ज करते हैं; इसकी चार्जिंग 25 W की है।"))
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
                ("AMOLED के साथ बड़ी बैटरी", "OPPO K13 Turbo", "हाँ"), ("सबसे लंबे अपडेट", "Nothing Phone (3a)", "नहीं। Samsung A36 में भी छह साल ही हैं"))
        return ('<h2>₹25,000 की जगह ₹30,000 देना कब सही है?</h2>' + table(("आपको क्या चाहिए", "फ़ोन", "ज़्यादा पैसा दें?"), rows, "हमारी जाँच के दामों पर हमारी राय।")
                + '<p>बजट ₹25,000 पर रोकना है तो <a href="/hi/answers/120hz-amoled-phone-under-25000/">वहाँ की चार पसंद</a> देखें।</p>' + flicker(hi))
    rows = (("Games", "POCO X7 Pro", "No. The version under ₹25,000 is enough"), ("Water protection in a light body", "Motorola Edge 60 Fusion", "Yes"),
            ("A big battery with AMOLED", "OPPO K13 Turbo", "Yes"), ("The longest updates", "Nothing Phone (3a)", "No. The Samsung A36 also gets six years"))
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
    rows = [("POCO M7 Pro 5G", "5,110 mAh", "45 W", "190 g"), ("Samsung Galaxy A17 5G", "5,000 mAh", "25 W", "192 g"),
            ("vivo T4x 5G", "6,500 mAh", "44 W", "204–208 g"), ("Redmi 15 5G", "7,000 mAh", "33 W", "217 g")]
    if hi:
        return ('<h2>क्या 5,000 mAh काफ़ी है?</h2><p>हाँ, अगर आप दिन में एक बार चार्ज कर लेते हैं। ₹20,000 से कम में अब लगभग हर फ़ोन में इतनी बैटरी है, इसलिए सिर्फ़ इसे देखकर फ़ोन न चुनें। गेम, हॉटस्पॉट, कमज़ोर नेटवर्क या दिन भर बाहर का काम हो तो 6,000 mAh या उससे ऊपर जाएँ।</p>'
                + table(("फ़ोन", "बैटरी", "चार्जिंग", "वज़न"), rows, "कंपनियों के बताए आँकड़े। बड़ी बैटरी के साथ वज़न भी बढ़ता है।")
                + '<p>POCO से Redmi पर जाने में बैटरी 1,890 mAh बढ़ती है और वज़न 27 ग्राम। लंबी कॉल करने वाले को यह वज़न महसूस होगा।</p>'
                '<p>ज़्यादा बैटरी ही चाहिए? <a href="/hi/answers/6000mah-battery-phone-under-20000/">₹20,000 से कम के 6,000 mAh+ फ़ोन और उनके टेस्ट के घंटे</a> देखें।</p>')
    return ('<h2>Is 5,000 mAh enough?</h2><p>Yes, if you can charge once a day. Almost every phone under ₹20,000 has that much now, so it is no reason to choose one. Go to 6,000 mAh or more if you play games, share a hotspot, live with weak signal or work outdoors all day.</p>'
            + table(("Phone", "Battery", "Charging", "Weight"), rows, "Maker figures. A bigger battery also means a heavier phone.")
            + '<p>Going from the POCO to the Redmi adds 1,890 mAh and 27 g. Anyone who makes long calls will feel that weight.</p>'
            '<p>Need more battery? See <a href="/answers/6000mah-battery-phone-under-20000/">phones with 6,000 mAh or more under ₹20,000, with test hours</a>.</p>')


def six(hi: bool) -> str:
    t = lab_table(("realme P3", "vivo T4x 5G", "iQOO Z10x 5G", "Redmi 15 5G"), hi)
    if hi:
        return ('<h2>किसकी बैटरी सच में ज़्यादा चली?</h2>' + t +
                '<p><strong>इससे क्या समझें:</strong> Redmi में iQOO से 500 mAh ज़्यादा है, पर वह सिर्फ़ 33 मिनट ज़्यादा चला। realme P3 सबसे पहले 20% पर पहुँचा, पर इन चारों में AMOLED स्क्रीन उसी में है। इसलिए 6,000 mAh के बाद स्क्रीन, RAM और अपडेट देखकर चुनें।</p>'
                '<p>Samsung M17e का इसी टेस्ट का नतीजा हमें नहीं मिला।</p><p>बजट बढ़ा सकते हैं? <a href="/hi/answers/7000mah-battery-phone-under-30000/">₹30,000 से कम के 7,000 mAh+ फ़ोन</a> देखें।</p>')
    return ('<h2>Which one really lasted longer?</h2>' + t +
            '<p><strong>What this tells you:</strong> the Redmi has 500 mAh more than the iQOO but ran only 33 minutes longer. The realme P3 reached 20% first, yet it is the only one of these four with an AMOLED screen. Past 6,000 mAh, choose by screen, RAM and updates.</p>'
            '<p>We found no result from this test for the Samsung M17e.</p><p>Can you spend more? See <a href="/answers/7000mah-battery-phone-under-30000/">phones with 7,000 mAh or more under ₹30,000</a>.</p>')


def seven(hi: bool) -> str:
    t = lab_table(("OnePlus N6 5G", "realme P4x", "realme P4R 5G", "Redmi 15 5G"), hi)
    if hi:
        return ('<h2>8,000 mAh हमेशा 7,000 से ज़्यादा नहीं चलता</h2>' + t +
                '<p><strong>इससे क्या समझें:</strong> 8,000 mAh वाला realme P4R, 7,000 mAh वाले realme P4x से करीब पौने दो घंटे कम चला। सिर्फ़ mAh देखकर फ़ोन लेंगे तो यही ग़लती होगी।</p>'
                '<p>OPPO K13 Turbo और vivo T5x का इसी टेस्ट का नतीजा हमें नहीं मिला, इसलिए उनके घंटे नहीं लिखे।</p>'
                '<h2>चार्जिंग का समय भी जोड़ें</h2><p>91mobiles के मुताबिक 20% से 100% तक जाने में realme P4x को 1 घंटा 25 मिनट लगे और realme P4R को 1 घंटा 54 मिनट। रात में चार्ज करते हैं तो फ़र्क नहीं पड़ेगा; सुबह जल्दी में करते हैं तो पड़ेगा।</p>'
                '<p>बजट कम है? <a href="/hi/answers/6000mah-battery-phone-under-20000/">₹20,000 से कम के 6,000 mAh+ फ़ोन</a> देखें।</p>')
    return ('<h2>8,000 mAh does not always outlast 7,000</h2>' + t +
            '<p><strong>What this tells you:</strong> the 8,000 mAh realme P4R stopped about an hour and three quarters before the 7,000 mAh realme P4x. Buying by mAh alone leads to exactly that mistake.</p>'
            '<p>We found no result from this test for the OPPO K13 Turbo or vivo T5x, so we give no hours for them.</p>'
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
        ("Five 120 Hz AMOLED phones under ₹30,000 for water, battery, games and long updates, and the needs where ₹25,000 is already enough.",
         "₹30,000 से कम के पाँच 120 Hz AMOLED फ़ोन: पानी, बैटरी, गेम और लंबे अपडेट के लिए। और किन ज़रूरतों में ₹25,000 ही काफ़ी है।"),
        ("Which 120 Hz AMOLED phone should you buy under ₹30,000?", "₹30,000 से कम में कौन सा 120 Hz AMOLED फ़ोन लें?"),
        ("Spend the extra money only for water protection (Motorola Edge 60 Fusion) or a 7,000 mAh battery (OPPO K13 Turbo). For games or long updates, cheaper phones do the job.", "ज़्यादा पैसा तभी दें जब पानी से बचाव (Motorola Edge 60 Fusion) या 7,000 mAh बैटरी (OPPO K13 Turbo) चाहिए। गेम या लंबे अपडेट के लिए सस्ते फ़ोन काफ़ी हैं।")),
    "/answers/40000-tak-compact-phone-mobile-daily-use/": (40000, (RN13, EDGEC, R16, X7C), compact,
        ("Compact phones under ₹40,000: 4 easy to hold", "₹40,000 से कम के कॉम्पैक्ट फ़ोन: पकड़ने में आसान 4 पसंद"),
        ("Truly small phones are hard to find under ₹40,000. Four lighter ones, a width table, and how to measure what fits your hand.",
         "₹40,000 से कम में सच में छोटा फ़ोन मिलना मुश्किल है। चार हल्के फ़ोन, चौड़ाई की टेबल, और अपने हाथ के लिए सही माप कैसे निकालें।"),
        ("Which phone under ₹40,000 is easiest to hold?", "₹40,000 से कम में हाथ में सबसे आसान फ़ोन कौन सा है?"),
        ("No pick here is truly small; all have screens above 6.5 inches. The Redmi Note 13 5G is the lightest at 174 g. The realme 16 has the smallest screen.", "यहाँ कोई फ़ोन सच में छोटा नहीं है; सबकी स्क्रीन 6.5 इंच से बड़ी है। इनमें Redmi Note 13 5G सबसे हल्का है, 174 ग्राम। सबसे छोटी स्क्रीन realme 16 की है।")),
    "/answers/5000mah-battery-phone-under-20000/": (20000, (M7, A17, T4X, R15), five,
        ("Is 5000 mAh enough? 4 battery phones under ₹20,000", "क्या 5000 mAh काफ़ी है? ₹20,000 से कम के 4 फ़ोन"),
        ("When 5000 mAh is enough, when to go bigger, and what the extra battery weighs. Four phones under ₹20,000 and who should skip each.",
         "5000 mAh कब काफ़ी है, कब बड़ी बैटरी लें, और उससे वज़न कितना बढ़ता है। ₹20,000 से कम के चार फ़ोन, और किसे कौन सा नहीं लेना चाहिए।"),
        ("Is a 5000 mAh phone enough under ₹20,000?", "₹20,000 से कम में 5000 mAh का फ़ोन काफ़ी है?"),
        ("For one charge a day, yes. Pick the POCO M7 Pro for photos or the Galaxy A17 for long updates. If you are out all day, take the vivo T4x or Redmi 15.", "दिन में एक बार चार्ज करते हैं तो हाँ। फ़ोटो के लिए POCO M7 Pro, लंबे अपडेट के लिए Galaxy A17 लें। दिन भर बाहर रहते हैं तो vivo T4x या Redmi 15।")),
    "/answers/6000mah-battery-phone-under-20000/": (20000, (T4X, Z10X, R15, P3, M17E), six,
        ("6000 mAh phones under ₹20,000: 5 picks with tested hours", "₹20,000 से कम के 6000 mAh फ़ोन: 5 पसंद, टेस्ट के घंटों के साथ"),
        ("Five phones with 6000 mAh or more under ₹20,000, how long four of them ran in one lab’s test, and who should skip each.",
         "₹20,000 से कम के 6000 mAh या बड़ी बैटरी वाले पाँच फ़ोन, एक ही लैब के टेस्ट में चार फ़ोन कितने घंटे चले, और किसे कौन सा नहीं लेना चाहिए।"),
        ("Which 6000 mAh phone should you buy under ₹20,000?", "₹20,000 से कम में कौन सा 6000 mAh फ़ोन लें?"),
        ("The vivo T4x suits most people. The iQOO Z10x costs less and ran just as long in the same lab’s test. Take the realme P3 if an AMOLED screen matters more than hours.", "ज़्यादातर लोगों के लिए vivo T4x ठीक है। iQOO Z10x सस्ता है और उसी लैब के टेस्ट में उतना ही चला। घंटों से ज़्यादा AMOLED स्क्रीन ज़रूरी है तो realme P3 लें।")),
    "/answers/7000mah-battery-phone-under-30000/": (30000, (P4X, N6, K13, T5X, R15), seven,
        ("7000 mAh phones under ₹30,000: why 8000 mAh can last less", "₹30,000 से कम के 7000 mAh फ़ोन: 8000 mAh भी कम क्यों चल सकता है"),
        ("Five phones with 7000 mAh or more under ₹30,000. In one lab’s test an 8000 mAh phone stopped before a 7000 mAh one. See which, and who should skip each.",
         "₹30,000 से कम के 7000 mAh या बड़ी बैटरी वाले पाँच फ़ोन। एक लैब के टेस्ट में 8000 mAh वाला फ़ोन 7000 mAh वाले से पहले रुका। जानें कौन सा।"),
        ("Which 7000 mAh phone should you buy under ₹30,000?", "₹30,000 से कम में कौन सा 7000 mAh फ़ोन लें?"),
        ("The realme P4x is the best all-round choice. Take the OnePlus N6 for the longest runtime, or the OPPO K13 Turbo if you want AMOLED.", "सबसे संतुलित realme P4x है। सबसे लंबी बैटरी के लिए OnePlus N6 लें, AMOLED चाहिए तो OPPO K13 Turbo।")),
}

KEEP_LIST = {r for r in PAGES if "mah-battery" in r}


def cards(root: Path, cap: int, picks, hi: bool) -> str:
    phones = {p["n"]: p for p in json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}
    n, out = int(hi), []
    for name, role, why, skip in picks:
        key, url = KEYS[name], phones[name]["u"]
        seen = bp.seen(key)
        if seen[0] >= cap:
            raise RuntimeError(f"{name} now costs {seen[0]}; it no longer fits under {cap}")
        if hi and "#" not in url and _file(root, "/hi" + url).is_file():
            url = "/hi" + url
        out.append(f'<article class="cw-pick" data-pick="{escape(name, quote=True)}">{photo(key, name, hindi=hi, root=root)}<p class="cw-role">{esc(role[n])}</p>'
                   f'<h3><a href="{escape(url, quote=True)}">{esc(name)}</a></h3>'
                   f'<div class="cw-pick-price">{store_cell(seen, hi=hi)}<small>{seen[1]}/{seen[2]} GB</small></div>'
                   f'<p>{esc(why[n])}</p><p><strong>{"न लें अगर" if hi else "Skip it if"}</strong> {esc(skip[n])}</p></article>')
    head = f"हमारी {len(picks)} पसंद" if hi else f"Our {('four', 'five')[len(picks) - 4]} picks"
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
            markup = retitle(path.read_text("utf-8"), titles[n], descriptions[n], heads[n])
            markup = re.sub(r"<title>.*?</title>", lambda m: f"<title>{esc(titles[n])}</title>", markup, count=1, flags=re.S)
            for prop, text in (("title", titles[n]), ("description", descriptions[n])):
                markup = re.sub(rf'(<meta (?:name|property)="(?:og:|twitter:)?{prop}" content=")[^"]*', lambda m, t=text: m.group(1) + esc(t), markup)
            start, end = markup.index("</h1>") + 5, markup.index('<aside class="answer-related"')
            by = (f'<p class="byline">Coupon World · <time datetime="{REVIEWED}">{day(REVIEWED, True)}</time> को जाँचा</p>' if hi else
                  f'<p class="byline">Coupon World · Reviewed <time datetime="{REVIEWED}">{day(REVIEWED, False)}</time></p>')
            old = markup[start:end]
            keep = ""
            if route in KEEP_LIST:  # the full list stays, folded, for readers who want every match
                listed = re.search(r'<section[^>]*id="(?:answer|battery)-compare"[^>]*>.*?</section>', old, re.S)
                if not listed:
                    raise RuntimeError(f"Comparison list missing: {route}")
                keep = f'<details class="cw-ua-all"><summary>{"इस शर्त पर खरे सभी दर्ज फ़ोन" if hi else "Every phone on file that matches"}</summary>{listed.group(0)}</details>'
                method = re.search(r'<section[^>]*id="answer-method"[^>]*>.*?</section>', old, re.S)
                if hi and method and "5000mah" not in route:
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
            markup = re.sub(r'("dateModified"\s*:\s*")[\d-]+', lambda m: m.group(1) + REVIEWED, markup)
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
    return ", ".join(f'<a href="{p["u"]}">{esc(p["n"].removeprefix("Samsung "))}</a>' for p in hit)


def apple(root: Path) -> tuple:
    rows = (("iPhone 17e, iPhone Air", "Yes. About 30 minutes to 50%"), ("iPhone 15 and iPhone 16 models", "Yes. Use the USB-C cable from the phone’s box"),
            ("iPhone 8 to iPhone 14", "Yes, with a USB-C to Lightning cable"), ("iPhone 17, 17 Pro, 17 Pro Max", "It charges, but Apple’s 20-minute figure needs 40 W or more"),
            ("iPhone 18 Pro, 18 Pro Max", "It charges, but Apple’s 15-minute figure needs a 60 W adapter of a newer type"))
    return ("Apple 20W charger: which iPhones does it suit?", "Which iPhones charge fast on Apple’s 20W USB-C adapter, which need 40W or more, which cable to use, and who should buy a bigger one.",
            "Apple 20W USB-C adapter: is it right for your iPhone?",
            "enough for iPhones from the 8 to the 16, the 17e and the Air. For an iPhone 17, 17 Pro or 18 Pro, buy a 40 W or stronger adapter if you want the fastest charge.",
            '<h2>Find your iPhone</h2>' + table(("iPhone", "Is 20 W enough?"), rows, f'From {LINK(APPLE_FAST, "Apple’s fast-charging page")}. Times are to 50%, in Apple’s own test.')
            + '<h2>Before you order</h2><ul><li>The box has the adapter only. The cable is sold separately, so check your phone’s port first.</li>'
              '<li>The last stretch is always slow. A stronger adapter saves time mostly in the first half of the charge.</li>'
              '<li>Any USB-C adapter with USB Power Delivery and at least 18 W also fast-charges an iPhone, Apple says. You do not have to buy Apple’s.</li></ul>'
              '<p>Buying a phone too? Check <a href="/guides/charger-in-box/">which phones come with a charger in the box</a>.</p>')


def samsung(root: Path) -> tuple:
    return ("Samsung 25W charger (EP-T2510): which Galaxy phones suit it?", "Galaxy phones that charge at up to 25W and get full use of the EP-T2510, those that take 45W, and the cable you must add.",
            "Samsung 25W charger: is it right for your Galaxy?",
            "the right buy if your Galaxy charges at up to 25 W. If yours takes 45 W, this one works but charges slower. No cable comes in the box.",
            f'<h2>Galaxy phones that top out at 25 W</h2><p>A 45 W adapter will not make these faster, so 25 W is all you need: {phone_links(root, 25)}.</p>'
            f'<h2>Galaxy phones that take 45 W</h2><p>These charge on 25 W too, only slower at the start: {phone_links(root, 45)}.</p>'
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
    return ("Xiaomi Power Bank 4i 20000mAh: how many charges, and flight rules", "About how many times the Xiaomi 4i 20,000 mAh power bank fills your phone, how long it takes to refill, and whether you can fly with it in India.",
            "Xiaomi Power Bank 4i 20,000 mAh: how many charges will you get?",
            "expect close to three full charges of a 5,000 mAh phone, not four. It is good for trips and power cuts, but at 440 g it is heavy for a pocket and takes most of a night to refill.",
            '<h2>How many times will it fill your phone?</h2>' + table(("Phone", "Battery", "Full charges"), rows, "Our estimate, not a test. Heat, cable and phone use will change it.")
            + f'<p>Why not 20,000 ÷ 5,000 = 4? The 20,000 mAh is counted at the low voltage inside the cells, and some energy is lost on the way. {LINK("https://www.mi.com/ng/product/xiaomi-33w-power-bank-20000mah-integrated-cable/specs/", "Xiaomi rates a similar 74 Wh bank")} at 12,000 mAh of real output at 5 V. We used that figure because the 4i’s own page does not give one.</p>'
              f'<h2>Refilling it takes a night</h2><p>{LINK("https://www.mi.com/np/product/xiaomi-power-bank-4i-20000mah-33w-sonic-charge/specs/", "Xiaomi says")} about 6.9 hours on a 9 V/2 A (18 W) charger and about 10.5 hours on an old 5 V/2 A one. Do not leave it for the morning of a trip.</p>'
              '<h2>Can you take it on a flight in India?</h2><p>It is 74 Wh, which is under the usual 100 Wh limit. Carry it in your cabin bag, never in check-in luggage, and do not charge anything with it on board. '
              f'That is how {LINK("https://www.happyfares.in/news/power-bank-rules-flight-india-2026", "travel sites report")} the DGCA advice of November 2025. Rules have been changing, so check your airline’s page before you fly.</p>'
              f'<h2>Will it fast-charge your phone?</h2><ul><li>33 W is the most it gives, from the USB-C port. Using two ports together drops it to 5 V/3 A.</li><li>{LINK(XIAOMI, "Xiaomi’s list")} shows no PPS mode, which Samsung’s 25 W and 45 W charging use, so expect a slower charge on a Galaxy.</li>'
              '<li>It has one USB-C and two USB-A ports, enough for a family on a train.</li></ul>')


def buds3(root: Path) -> tuple:
    rows = (("OnePlus phone", "Settings are built into the phone. Hi-Res (LHDC) if the phone supports it"), ("Other Android phone", "Features through the HeyMelody app. Hi-Res only if the phone lists LHDC"),
            ("iPhone", "Noise cancelling and sound settings through HeyMelody. No Hi-Res"))
    toms = "https://www.tomsguide.com/reviews/oneplus-buds-3"
    return ("OnePlus Buds 3: do they work well with iPhone and any Android?", "What the OnePlus Buds 3 do with an iPhone, a OnePlus or another Android phone, how long they last with noise cancelling on, and who should skip them.",
            "OnePlus Buds 3: do you need a OnePlus phone?",
            "no. Noise cancelling and the app work on any Android phone or iPhone. Only Hi-Res sound depends on the phone.",
            '<h2>Find your phone</h2>' + table(("Your phone", "What you get"), rows, f'From {LINK(BUDS3, "OnePlus India")} and {LINK(toms, "Tom’s Guide’s review")}.')
            + '<h2>How long will they play?</h2>' + table(("Use", "Earbuds", "With the case"), (("Noise cancelling off", "10 h", "44 h"), ("Noise cancelling on", "6.5 h", "28 h")), "Rated by OnePlus, not measured by us.")
            + f'<p>Turning on noise cancelling, LHDC and spatial audio together cuts playing time by about 2.5 hours, {LINK("https://www.tomsguide.com/reviews/oneplus-buds-3", "Tom’s Guide found")}. So plan on the noise-cancelling figure, not on 44 hours.</p>'
              '<h2>Skip them if</h2><ul><li>you want wireless charging; the case has only USB-C.</li><li>you need a case that can get wet. IP55 is for the earbuds, not the case.</li><li>they cost nearly as much as the newer Pro pair. Compare <a href="/accessories/earbuds-20/eb12/">the OnePlus Buds Pro 3</a> first.</li></ul>')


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
        by = f'<p>We have not tested this product ourselves. No live price is shown; check price and warranty with the seller. Reviewed <time datetime="{REVIEWED}">{day(REVIEWED, False)}</time>.</p>'
        block = f'<section class="cw-ua" id="fit">{body}</section>' + facts.group(0).replace("Specifications and evidence", f"{name}: maker specifications") + by
        markup = markup[:meta.start()] + block + markup[end:]
        path.write_text(markup.replace("</head>", CSS + "</head>", 1), "utf-8")
    return len(ACCESSORIES)


def related(root: Path) -> int:
    """Links from pages about the same phone or budget, so readers and crawlers reach the answer."""
    def phones(pattern: str, pre: str) -> list[str]:
        return ["/" + p.relative_to(root).as_posix().removesuffix("index.html") for p in sorted(root.glob(pre + "phones/" + pattern + "/index.html"))]
    plans = [("/accessories/apple-20w-usb-c-adapter/", "Is Apple’s 20W charger enough for your iPhone?", phones("*iphone-*", ""), False),
             ("/accessories/samsung-ep-t2510-25w/", "Which Galaxy phones suit Samsung’s 25W charger?", phones("samsung-galaxy-[amf]*", ""), False),
             ("/accessories/oneplus-buds-3/", "OnePlus Buds 3: do you need a OnePlus phone?", ["/accessories/earbuds-20/eb12/", "/guides/earbuds-buying-guide/"], False),
             ("/accessories/xiaomi-power-bank-4i-20000-33w/", "How many charges does a 20,000 mAh power bank give?", phones("redmi-*", "") + ["/guides/charger-in-box/"], False)]
    for route, (_cap, picks, _extra, _t, _d, heads, _s) in PAGES.items():
        for hi in (False, True):
            pre = "/hi" if hi else ""
            slugs = [f"{pre}/answers/5g-mobile-under-{_cap}/"] if _cap != 40000 else []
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
    return {"answers": answers(root), "accessories": accessories(root), "links added": related(root)}

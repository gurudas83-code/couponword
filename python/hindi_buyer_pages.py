"""Four Hindi buyer pages: one for parents and three two-phone comparisons.

A Hindi search check on 23 Dec 2026 showed almost no current Hindi page for
"which of these two phones" or "a phone for my parents". The parents page used
to list phones by battery size, gaming phones first; it now names three phones
and what to try in the shop. The comparisons are written for Hindi readers and
have no English twin, so they carry no hreflang.

Specs are compared with the published phone records by
test_hindi_buyer_pages.py. Store prices come from the dated checks and drop
out of the text once they are older than the site's seven-day rule.
"""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

from python.budget_picks import MORE_CSS, seen
from python.focus_pages import LINK, STYLE, _file
from python.front_price_photo import photo
from python.index_focus import SITE, _table
from python.phone_fact_pages import CSS as FACT_CSS, day, rupees
from python.under_30k_picks import CSS as PICK_CSS, amount, store_cell

REVIEWED = "2026-12-23"
PARENTS = "/hi/answers/simple-phone-with-good-battery-for-parents/"
SHELL = "/hi/answers/galaxy-a36-vs-galaxy-a56/"
NBC = "https://www.notebookcheck.net/"
NOTHING_TEST = NBC + "The-elegant-all-rounder-presses-all-the-right-buttons-Nothing-Phone-3a-review.994680.0.html"
POCO_TEST = NBC + "Xiaomi-Poco-X7-Pro-Smartphone-Review-Dimensity-8400-Ultra-debut-with-software-updates-until-2029-for-under-EUR400.960243.0.html"
F16_SOURCE = "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f16-5g-green-128gb-sm-e166pzghins/"

PHONES = {  # short name: (name on the site, price key)
    "F16": ("Samsung Galaxy F16 5G", "samsung|galaxy f16 5g"),
    "M17e": ("Samsung Galaxy M17e 5G", "samsung|galaxy m17e 5g"),
    "A17": ("Samsung Galaxy A17 5G", "samsung|galaxy a17 5g"),
    "3a": ("Nothing Phone (3a)", "nothing|phone 3a"),
    "X7 Pro": ("POCO X7 Pro 5G", "poco|x7 pro"),
    "P3": ("realme P3", "realme|p3"),
    "T4x": ("vivo T4x 5G", "vivo|t4x 5g"),
}

# (short name, role, why, skip)
PARENT_PICKS = (
    ("F16", "सबसे कम खर्च में", "6.7 इंच की Full HD+ AMOLED स्क्रीन पर अक्षर साफ़ दिखते हैं। Samsung India इसके लिए 31 अक्टूबर 2030 तक सिक्योरिटी अपडेट लिखता है, और UPI चलाने वाले फ़ोन में यह काम की चीज़ है।",
     "वे दिन भर वीडियो देखते हैं या चार्ज करना भूल जाते हैं। 5000 mAh ठीक है, पर M17e की बैटरी इससे बड़ी है।"),
    ("M17e", "चार्ज करना भूल जाते हैं तो", "6000 mAh की बैटरी, और सिक्योरिटी अपडेट 31 जनवरी 2032 तक, यानी इन तीनों में सबसे देर तक। पुराने तार वाले ईयरफ़ोन भी सीधे लग जाते हैं।",
     "उनकी नज़र कमज़ोर है और वे छोटे अक्षर पढ़ते हैं। स्क्रीन बड़ी है पर 720p है, F16 जितनी साफ़ नहीं।"),
    ("A17", "नाती-पोतों की फ़ोटो खींचनी हो तो", "मुख्य कैमरे में OIS है, जो हाथ थोड़ा हिलने पर भी फ़ोटो संभाल लेता है। स्क्रीन AMOLED है और 192 ग्राम का वज़न M17e से थोड़ा कम है।",
     "काम सिर्फ़ कॉल, WhatsApp और UPI का है। तब F16 में ही काम हो जाएगा।"),
)


def _phones(root: Path) -> dict[str, dict]:
    rows = {p["n"]: p for p in json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}
    return {short: rows[name] for short, (name, _) in PHONES.items()}


def _url(root: Path, row: dict) -> str:
    return "/hi" + row["u"] if "#" not in row["u"] and _file(root, "/hi" + row["u"]).is_file() else row["u"]


def _section(heading: str, body: str, ident: str = "") -> str:
    return f'<section class="cw-topic"{f" id={chr(34)}{ident}{chr(34)}" if ident else ""}><h2>{heading}</h2>{body}</section>'


def _card(root: Path, row: dict, short: str, role: str, text: str, today=None) -> str:
    name, key = PHONES[short]
    observed = seen(key)
    return (f'<article class="cw-pick" data-pick="{escape(name, quote=True)}">{photo(key, name, hindi=True, root=root)}<p class="cw-role">{role}</p>'
            f'<h3><a href="{escape(_url(root, row), quote=True)}">{escape(name)}</a></h3>'
            f'<div class="cw-pick-price">{store_cell(observed, hi=True, today=today)}<small>{observed[1]}/{observed[2]} GB</small></div>{text}</article>')


def price_line(one: str, two: str, today=None) -> str:
    """The two newest checks side by side, only while both are fresh."""
    a, b = seen(PHONES[one][1]), seen(PHONES[two][1])
    if not (amount(a, today) and amount(b, today)):
        return "<p>दाम रोज़ बदलते हैं। ऊपर के लिंक से दोनों का आज का दाम एक ही RAM और स्टोरेज में मिलाएँ।</p>"
    line = f"{one} ({a[1]}/{a[2]} GB) {rupees(a[0])} का और {two} ({b[1]}/{b[2]} GB) {rupees(b[0])} का दिखा"
    if a[0] != b[0]:
        cheap, gap = (one if a[0] < b[0] else two), abs(a[0] - b[0])
        line += f", यानी {cheap} {rupees(gap)} सस्ता"
    note = "" if a[1:3] == b[1:3] else " ध्यान दें, दोनों की RAM या स्टोरेज अलग है।"
    return f"<p>{line} ({a[5] if a[5] == b[5] else a[5] + " और " + b[5]}, {day(max(a[4], b[4]), True)} तक देखे दाम)।{note} खरीदने से पहले आज का दाम देखें।</p>"


def _faq(rows) -> str:
    return ('<div class="answer-faq-wrap" id="answer-faq"><section class="answer-faq"><h2>लोग ये भी पूछते हैं</h2>'
            + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in rows) + "</section></div>")


def _sources(links) -> str:
    return _section("जानकारी कहाँ से ली", "<p>हमने ये फ़ोन ख़ुद चलाकर नहीं देखे। स्पेक्स कंपनी के पेज और दुकान की लिस्टिंग से हैं।</p><ul>"
                    + "".join(f"<li>{LINK(u, n) if u.startswith('http') else f'<a href={chr(34)}{u}{chr(34)}>{n}</a>'}</li>" for u, n in links) + "</ul>")


def _related(links) -> str:
    return ('<aside class="answer-related" aria-labelledby="related-heading"><h2 id="related-heading">इसके बाद ये देखें</h2><ul>'
            + "".join(f'<li><a href="{u}">{n}</a></li>' for u, n in links) + "</ul></aside>")


def parents_main(root: Path, phones: dict, today=None) -> str:
    cards = "".join(_card(root, phones[s], s, role, f"<p>{why}</p><p><strong>न लें अगर</strong> {skip}</p>", today) for s, role, why, skip in PARENT_PICKS)
    table = _table(["फ़ोन", "स्क्रीन", "बैटरी", "सिक्योरिटी अपडेट"],
                   [["Galaxy F16", "Full HD+ AMOLED", "5000 mAh", "31 अक्टूबर 2030 तक"], ["Galaxy M17e", "720p LCD", "<strong>6000 mAh</strong>", "<strong>31 जनवरी 2032 तक</strong>"],
                    ["Galaxy A17", "Full HD+ AMOLED", "5000 mAh", "लॉन्च से 6 साल"]], "तीनों फ़ोन की तुलना")
    return (
        _section("सीधी बात", "<p><strong>ज़्यादातर मम्मी-पापा के लिए Galaxy F16 5G काफ़ी है।</strong> स्क्रीन साफ़ है और सिक्योरिटी अपडेट 2030 तक हैं। वे चार्ज करना भूल जाते हैं तो बड़ी बैटरी वाला Galaxy M17e 5G लें।</p>"
                 "<p>यहाँ सबसे तेज़ फ़ोन नहीं ढूँढे गए। देखा यह गया कि अक्षर साफ़ दिखें, बैटरी दिन भर चले और फ़ोन कई साल सुरक्षित रहे।</p>", "answer-first")
        + f'<section id="top-picks"><h2>हमारी 3 पसंद</h2>{cards}</section>'
        + _section("तीनों एक साथ देखें", table)
        + _section("दुकान में मम्मी-पापा से ये 3 काम करवाएँ", "<ol><li><strong>एक मैसेज पढ़वाएँ।</strong> अक्षर बड़े करके WhatsApp खोलें और फ़ोन उनके हाथ में दें। वे बिना चश्मा ढूँढे पढ़ पाएँ तो स्क्रीन ठीक है।</li>"
                   "<li><strong>आपको कॉल लगवाएँ।</strong> कान पर आवाज़ साफ़ आ रही है या नहीं, यह स्पेक्स में नहीं लिखा होता।</li>"
                   "<li><strong>एक हाथ से पकड़वाएँ।</strong> ये तीनों 6.7 इंच के बड़े फ़ोन हैं। हाथ छोटा हो या काँपता हो तो पीछे पकड़ वाला कवर साथ लें।</li></ol>", "shop-checks")
        + _section("घर लाकर ये 5 सेटिंग कर दें", "<ul><li>सेटिंग में <a href=\"https://support.google.com/accessibility/answer/11183305\">अक्षर और स्क्रीन, दोनों का साइज़</a> बढ़ाएँ।</li><li>घर वालों के नंबर <a href=\"https://support.google.com/contacts/answer/7280886\">पसंदीदा में डालें</a> या होम स्क्रीन पर लगा दें।</li>"
                   "<li>उनसे पूछकर <a href=\"https://support.google.com/android/answer/9319337\">इमरजेंसी नंबर जोड़ें</a>, जो फ़ोन लॉक होने पर भी दिखे।</li><li>WhatsApp में फ़ोटो-वीडियो का अपने आप डाउनलोड बंद करें, ताकि फ़ोन जल्दी न भरे।</li>"
                   "<li>UPI ऐप में रोज़ की सीमा कम रखें और समझाएँ कि पैसे <em>पाने</em> के लिए PIN कभी नहीं डालना पड़ता।</li></ul><p>सेटिंग का नाम हर फ़ोन में थोड़ा अलग हो सकता है।</p>", "answer-method")
        + _faq((("क्या 4 GB RAM मम्मी-पापा के लिए काफ़ी है?", "कॉल, WhatsApp, YouTube और UPI के लिए आम तौर पर हाँ। कई ऐप साथ खुले रहते हैं या फ़ोन 4-5 साल चलाना है, तो दाम में थोड़ा फ़र्क होने पर 6 GB वाला लें।"),
                ("सिक्योरिटी अपडेट इतने ज़रूरी क्यों हैं?", "UPI और बैंक के ऐप इसी फ़ोन पर चलते हैं। अपडेट उन कमियों को बंद करते हैं जिनसे फ़ोन में सेंध लग सकती है। गिनती लॉन्च से होती है, आपके खरीदने के दिन से नहीं।"),
                ("₹10,000 से कम में कुछ मिलेगा?", 'कम ही फ़ोन बचे हैं। <a href="/hi/seo/phones-under-10000.html">₹10,000 से कम वाला पेज</a> देखें, वहाँ लिखा है कि थोड़ा बजट कब बढ़ाना चाहिए।'),
                ("क्या चार्जर अलग से लेना पड़ेगा?", 'कई नए फ़ोन के डिब्बे में चार्जर नहीं आता। <a href="/hi/guides/charger-in-box/">किस फ़ोन में चार्जर मिलता है, यहाँ देखें</a>।')))
        + _sources(((F16_SOURCE, "Samsung India: Galaxy F16 5G"), (_url(root, phones["M17e"]), "Galaxy M17e 5G के स्पेक्स और स्रोत"), (_url(root, phones["A17"]), "Galaxy A17 5G के स्पेक्स और स्रोत")))
        + _related((("/hi/compare/galaxy-f16-vs-galaxy-m17e/", "Galaxy F16 या M17e: दोनों की पूरी तुलना"), ("/hi/answers/long-software-updates-phone-under-18000-parents-ke-liye/", "₹18,000 तक लंबे अपडेट वाले फ़ोन"),
                    ("/hi/seo/battery-mah-vs-real-runtime.html", "5000 mAh बैटरी कितने घंटे चलती है?"))))


def f16_m17e(root: Path, phones: dict, today=None) -> str:
    return (
        _section("सीधी बात", "<p><strong>पढ़ना और वीडियो देखना ज़्यादा है तो F16 लें। बैटरी पहले है तो M17e।</strong> चिप दोनों में एक ही है, Dimensity 6300। इसलिए M17e पर ज़्यादा पैसे देने से फ़ोन तेज़ नहीं होगा।</p>", "answer-first")
        + '<section id="top-picks"><h2>किसे कौन सा लेना चाहिए</h2>'
        + _card(root, phones["F16"], "F16", "साफ़ स्क्रीन", "<ul><li>Full HD+ AMOLED स्क्रीन, M17e से साफ़</li><li>13 MP फ्रंट कैमरा, वीडियो कॉल के लिए M17e के 8 MP से ज़्यादा</li><li>5000 mAh बैटरी</li></ul>", today)
        + _card(root, phones["M17e"], "M17e", "बड़ी बैटरी", "<ul><li>6000 mAh, यानी F16 से 20% बड़ी बैटरी</li><li>सिक्योरिटी अपडेट F16 से 15 महीने बाद तक</li><li>स्क्रीन 720p LCD, पर 120 Hz</li></ul>", today) + "</section>"
        + _section("दाम का फ़र्क", price_line("F16", "M17e", today) + "<p>फ़र्क बड़ा लगे और साथ में पावर बैंक रखने में दिक्कत न हो, तो F16 और पावर बैंक भी एक रास्ता है। बार-बार चार्ज करना याद नहीं रहता तो M17e ही ठीक है।</p>")
        + _section("F16 और M17e में असली फ़र्क", _table(["क्या देखा", "F16", "M17e"], [["स्क्रीन", "<strong>6.7 इंच Full HD+ AMOLED</strong>", "6.7 इंच 720p LCD"], ["रिफ़्रेश रेट", "90 Hz", "<strong>120 Hz</strong>"], ["बैटरी", "5000 mAh", "<strong>6000 mAh</strong>"],
                   ["चार्जिंग", "25 W", "25 W"], ["चिप", "Dimensity 6300", "Dimensity 6300"], ["फ्रंट कैमरा", "<strong>13 MP</strong>", "8 MP"], ["सिक्योरिटी अपडेट", "31 अक्टूबर 2030 तक", "<strong>31 जनवरी 2032 तक</strong>"]], "F16 और M17e का फ़र्क"))
        + _faq((("मम्मी-पापा के लिए कौन सा ठीक है?", f'नज़र कमज़ोर है तो F16, चार्ज करना भूलते हैं तो M17e। <a href="{PARENTS}">मम्मी-पापा के लिए फ़ोन</a> वाले पेज पर दुकान में करने की 3 जाँच भी हैं।'),
                ("गेम के लिए कौन सा लें?", "दोनों की चिप एक ही है, इसलिए गेम में बड़ा फ़र्क मत मानिए। भारी गेम खेलने हैं तो ये दोनों सही फ़ोन नहीं हैं।"),
                ("M17e में दो SIM और मेमोरी कार्ड साथ लगेंगे?", "नहीं। दूसरा स्लॉट साझा है: उसमें या तो दूसरी SIM लगेगी या मेमोरी कार्ड।")))
        + _sources(((F16_SOURCE, "Samsung India: Galaxy F16 5G"), (_url(root, phones["F16"]), "F16 के स्पेक्स और स्रोत"), (_url(root, phones["M17e"]), "M17e के स्पेक्स और स्रोत")))
        + _related(((PARENTS, "मम्मी-पापा के लिए कौन सा फ़ोन लें?"), ("/hi/compare/realme-p3-vs-vivo-t4x/", "realme P3 या vivo T4x?"), ("/hi/answers/5g-mobile-under-20000/", "₹20,000 से कम के 5G फ़ोन"))))


def p3_t4x(root: Path, phones: dict, today=None) -> str:
    return (
        _section("सीधी बात", "<p><strong>वीडियो और फ़िल्में ज़्यादा देखते हैं तो realme P3 लें, क्योंकि इसमें AMOLED स्क्रीन है।</strong> चार्जर से दूर रहते हैं या फ़ोन में बहुत कुछ सेव रखते हैं तो vivo T4x देखें। उसमें 6500 mAh बैटरी है और 256 GB वाला वेरिएंट भी आता है।</p>", "answer-first")
        + _section("P3 और T4x आमने-सामने", _table(["क्या देखा", "realme P3", "vivo T4x"], [["स्क्रीन", "<strong>6.67 इंच AMOLED</strong>", "6.72 इंच LCD"], ["रिफ़्रेश रेट", "120 Hz", "120 Hz"], ["बैटरी", "6000 mAh", "<strong>6500 mAh</strong>"], ["चार्जिंग", "45 W", "44 W"],
                   ["चिप", "Snapdragon 6 Gen 4", "Dimensity 7300"], ["पीछे का मुख्य कैमरा", "50 MP", "50 MP"], ["फ्रंट कैमरा", "<strong>16 MP</strong>", "8 MP"], ["सिक्योरिटी अपडेट", "हमें पक्का नहीं मिला", "लॉन्च से 3 साल"]], "realme P3 और vivo T4x का फ़र्क")
                   + "<p>इन दोनों का एक जैसा बैटरी या गेम टेस्ट हमारे पास नहीं है। इसलिए हम यह नहीं कहेंगे कि कौन कितने घंटे चलेगा या किसमें गेम बेहतर चलेगा।</p>")
        + '<section id="top-picks"><h2>अपनी ज़रूरत से चुनें</h2>'
        + _card(root, phones["P3"], "P3", "स्क्रीन और सेल्फ़ी", "<p>AMOLED में काला रंग गहरा दिखता है, इसलिए रात में फ़िल्म देखना अच्छा लगता है। सेल्फ़ी कैमरा भी T4x से ज़्यादा MP का है।</p><p><strong>न लें अगर</strong> आपको अपडेट के साल पक्के लिखे हुए चाहिए।</p>", today)
        + _card(root, phones["T4x"], "T4x", "बैटरी और स्टोरेज", "<p>बैटरी P3 से 500 mAh बड़ी है। इसमें मेमोरी कार्ड नहीं लगता, इसलिए ज़्यादा जगह चाहिए तो शुरू में ही 256 GB वाला लें।</p><p><strong>न लें अगर</strong> AMOLED स्क्रीन चाहिए या ग्रुप फ़ोटो के लिए अल्ट्रावाइड कैमरा। इसमें दोनों नहीं हैं।</p>", today) + "</section>"
        + _section("कितने का फ़र्क है", price_line("P3", "T4x", today))
        + _faq((("500 mAh ज़्यादा होने से कितना फ़र्क पड़ेगा?", 'काग़ज़ पर बैटरी करीब 8% बड़ी है। असली घंटे चिप और स्क्रीन पर भी टिके होते हैं। <a href="/hi/seo/battery-mah-vs-real-runtime.html">mAh से घंटे कैसे निकलते हैं, यहाँ देखें</a>।'),
                ("3-4 साल चलाने के लिए कौन सा लें?", 'T4x में लॉन्च से 3 साल के सिक्योरिटी अपडेट हैं, और P3 के साल हमें पक्के नहीं मिले। ज़्यादा साल चलाना है तो <a href="/hi/compare/galaxy-f16-vs-galaxy-m17e/">Galaxy F16 या M17e</a> देखें।'),
                ("क्या T4x में NFC है?", "नहीं। vivo India के भारतीय मॉडल में NFC नहीं है।")))
        + _sources(((_url(root, phones["P3"]), "realme P3 के स्पेक्स और स्रोत"), (_url(root, phones["T4x"]), "vivo T4x 5G के स्पेक्स और स्रोत")))
        + _related((("/hi/compare/nothing-phone-3a-vs-poco-x7-pro/", "बजट ₹25,000 तक: Nothing 3a या POCO X7 Pro?"), ("/hi/answers/5g-mobile-under-20000/", "₹20,000 से कम के 5G फ़ोन"), ("/hi/guides/phone-price-now-or-wait/", "फ़ोन अभी लें या रुकें?"))))


def nothing_poco(root: Path, phones: dict, today=None) -> str:
    return (
        _section("सीधी बात", "<p><strong>गेम खेलते हैं या जल्दी चार्ज चाहिए तो POCO X7 Pro लें। फ़ोटो और लंबे अपडेट चाहिए तो Nothing Phone (3a)।</strong> बैटरी में 3a छोटी होकर भी लैब टेस्ट में पीछे नहीं रही।</p>", "answer-first")
        + _section("लैब टेस्ट में क्या निकला", _table(["टेस्ट", "Nothing 3a", "POCO X7 Pro"], [["Wi-Fi पर लगातार इंटरनेट", "<strong>20 घंटे 33 मिनट</strong>", "19 घंटे 43 मिनट"], ["Genshin Impact, सबसे ऊँची ग्राफ़िक्स", "41 fps", "<strong>59.5 fps</strong>"]], "Notebookcheck के टेस्ट")
                   + f"<p>दोनों टेस्ट Notebookcheck के हैं ({LINK(NOTHING_TEST, '3a')}, {LINK(POCO_TEST, 'X7 Pro')})। उनका POCO विदेशी मॉडल था, जिसमें 6000 mAh बैटरी है। भारत वाले में 6550 mAh है, इसलिए यहाँ वह ज़्यादा चल सकता है। दोनों टेस्ट यूनिट में 12 GB RAM थी।</p>")
        + '<section id="top-picks"><h2>किसे कौन सा जमेगा</h2>'
        + _card(root, phones["X7 Pro"], "X7 Pro", "गेम और तेज़ चार्जिंग", "<ul><li>टेस्ट में गेम का फ़्रेम रेट 3a से करीब 45% ज़्यादा</li><li>90 W चार्जिंग, 3a में 50 W</li><li>IP68, यानी पानी से बेहतर बचाव</li></ul><p><strong>न लें अगर</strong> दूर की चीज़ों या चेहरे की फ़ोटो के लिए ज़ूम कैमरा चाहिए।</p>", today)
        + _card(root, phones["3a"], "3a", "फ़ोटो और लंबे साल", "<ul><li>अलग 2x ज़ूम कैमरा, जो X7 Pro में नहीं है</li><li>32 MP फ्रंट कैमरा, X7 Pro में 20 MP</li><li>6 साल के सिक्योरिटी अपडेट, X7 Pro में 4 साल</li></ul><p><strong>न लें अगर</strong> फ़ोन पानी में गिरने का डर रहता है। IP64 सिर्फ़ छींटों के लिए है।</p>", today) + "</section>"
        + _section("दाम में कौन आगे", price_line("3a", "X7 Pro", today))
        + _section("बाकी स्पेक्स", _table(["क्या देखा", "Nothing 3a", "POCO X7 Pro"], [["स्क्रीन", "6.77 इंच AMOLED, 120 Hz", "6.67 इंच AMOLED, 120 Hz"], ["चिप", "Snapdragon 7s Gen 3", "<strong>Dimensity 8400-Ultra</strong>"], ["बैटरी (भारत)", "5000 mAh", "<strong>6550 mAh</strong>"], ["मुख्य कैमरा", "50 MP, OIS", "50 MP, OIS"], ["अल्ट्रावाइड", "8 MP", "8 MP"], ["वज़न", "201 ग्राम", "195 ग्राम"]], "3a और X7 Pro के स्पेक्स"))
        + _faq((("BGMI के लिए कौन सा लें?", "भारी गेम के टेस्ट में X7 Pro साफ़ आगे था, इसलिए गेम पहले है तो वही। यह टेस्ट Genshin Impact का है, BGMI का नहीं।"),
                ("क्या Nothing 3a में वायरलेस चार्जिंग है?", "नहीं। इसमें सिर्फ़ तार वाली 50 W तक की चार्जिंग है।"),
                ("कौन सा फ़ोन ज़्यादा साल सुरक्षित रहेगा?", "काग़ज़ पर Nothing 3a, क्योंकि उसमें लॉन्च से 6 साल के सिक्योरिटी अपडेट हैं। Android के नए वर्ज़न दोनों में 3 साल तक बताए गए हैं।")))
        + _sources(((_url(root, phones["3a"]), "Nothing Phone (3a) के स्पेक्स और स्रोत"), (_url(root, phones["X7 Pro"]), "POCO X7 Pro के स्पेक्स और स्रोत"), (NOTHING_TEST, "Notebookcheck: Phone (3a) टेस्ट"), (POCO_TEST, "Notebookcheck: X7 Pro टेस्ट")))
        + _related((("/hi/answers/5g-mobile-under-25000/", "₹25,000 से कम के 5G फ़ोन"), (SHELL, "Samsung A36 या A56: कौन सा लें?"), ("/hi/compare/realme-p3-vs-vivo-t4x/", "सस्ते में: realme P3 या vivo T4x?"))))


# route: (title, description, h1, phones whose pages link here, body)
PAGES = {
    PARENTS: ("मम्मी-पापा के लिए कौन सा फ़ोन लें? 3 पसंद और दुकान की जाँच", "साफ़ स्क्रीन, लंबी बैटरी और कई साल के अपडेट वाले 3 फ़ोन। साथ में दुकान में मम्मी-पापा से करवाने की 3 जाँच और घर पर करने की 5 सेटिंग।",
              "मम्मी-पापा के लिए कौन सा फ़ोन लें?", ("F16", "M17e"), parents_main),
    "/hi/compare/galaxy-f16-vs-galaxy-m17e/": ("Samsung F16 vs M17e: कौन सा लें? स्क्रीन या बैटरी", "F16 में साफ़ AMOLED स्क्रीन है, M17e में 6000 mAh बैटरी और 2032 तक अपडेट। चिप दोनों में एक ही है। जानें आपके लिए कौन सा सही है।",
                                              "Samsung Galaxy F16 या M17e: कौन सा लें?", ("F16", "M17e"), f16_m17e),
    "/hi/compare/realme-p3-vs-vivo-t4x/": ("realme P3 vs vivo T4x: AMOLED स्क्रीन लें या बड़ी बैटरी?", "realme P3 में AMOLED स्क्रीन और 16 MP सेल्फ़ी कैमरा है, vivo T4x में 6500 mAh बैटरी और 256 GB का विकल्प। दाम, फ़र्क और किसे कौन सा नहीं लेना चाहिए।",
                                          "realme P3 या vivo T4x: कौन सा फ़ोन लें?", ("P3", "T4x"), p3_t4x),
    "/hi/compare/nothing-phone-3a-vs-poco-x7-pro/": ("Nothing 3a vs POCO X7 Pro: गेम, कैमरा और बैटरी में कौन आगे", "लैब टेस्ट में POCO X7 Pro गेम में आगे रहा, Nothing 3a बैटरी में। कैमरा, अपडेट, चार्जिंग और दाम का फ़र्क आसान हिंदी में।",
                                                    "Nothing Phone (3a) या POCO X7 Pro: कौन सा लें?", ("3a", "X7 Pro"), nothing_poco),
}


def _schema(route: str, title: str, h1: str) -> str:
    url = SITE + route
    folder, label = ("/hi/compare/", "तुलना") if "/compare/" in route else ("/hi/answers/", "सवाल-जवाब")
    crumbs = (("होम", SITE + "/hi/"), (label, SITE + folder), (h1, url))
    org = {"@type": "Organization", "name": "Coupon World"}
    graph = [{"@type": "WebPage", "name": title, "url": url, "inLanguage": "hi-IN", "dateModified": REVIEWED, "isPartOf": {"@type": "WebSite", "name": "Coupon World", "url": SITE + "/"}},
             {"@type": "Article", "headline": title, "url": url, "inLanguage": "hi-IN", "dateModified": REVIEWED, "author": org, "publisher": org, "mainEntityOfPage": url},
             {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(crumbs, 1)]}]
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"


def page(shell: str, route: str, title: str, description: str, h1: str, body: str) -> str:
    """Put a new body in a finished Hindi page, so header, menu and footer stay the site's own."""
    old = SHELL if route != PARENTS else PARENTS
    new = route != PARENTS
    markup, n = re.subn(r"<title>.*?</title>", lambda _: f"<title>{escape(title)}</title>", shell, count=1, flags=re.S)
    markup = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)?title" content=")[^"]*', lambda m: m.group(1) + escape(title, quote=True), markup)
    markup = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)?description" content=")[^"]*', lambda m: m.group(1) + escape(description, quote=True), markup)
    markup, k = re.subn(r'<script type="application/ld\+json">.*?</script>', "", markup, flags=re.S)
    if new:
        markup = re.sub(r'<link rel="alternate" hreflang="[^"]*"[^>]*>', "", markup)
        markup = markup.replace(SITE + old, SITE + route).replace(f'href="{old.removeprefix("/hi")}" lang="en"', 'href="/compare/" lang="en"')
        markup = re.sub(r'<nav class="cwg-crumbs".*?</nav>', lambda _: f'<nav class="cwg-crumbs" aria-label="Breadcrumb"><a href="/hi/">होम</a> / <a href="/hi/compare/">तुलना</a> / <span aria-current="page">{escape(h1)}</span></nav>', markup, count=1, flags=re.S)
        markup = markup.replace('<a href="/hi/answers/" aria-current="true">', '<a href="/hi/answers/">').replace('<a href="/hi/compare/">तुलना</a><a href="/hi/tvs/">', '<a href="/hi/compare/" aria-current="true">तुलना</a><a href="/hi/tvs/">')
    else:
        markup = re.sub(r'(<nav class="cwg-crumbs".*?aria-current="page">)[^<]*', lambda m: m.group(1) + escape(h1), markup, count=1, flags=re.S)
    style = "".join(c for c in (FACT_CSS, STYLE, PICK_CSS + MORE_CSS) if c not in markup)
    # Same phone-width rule as #answer-first: the last column must be visible without scrolling.
    style += "<style>.cw-topic .pf-table{min-width:0;width:100%;table-layout:fixed}.cw-topic .pf-table :is(th,td){white-space:normal;overflow-wrap:anywhere}@media(max-width:600px){.cw-topic .pf-table{font-size:.86rem}.cw-topic .pf-table :is(th,td){padding:.5rem .35rem}}</style>"
    markup = markup.replace("</head>", style + _schema(route, title, h1) + "</head>", 1)
    byline = f'<p class="byline">Coupon World संपादकीय रिसर्च · समीक्षा <time datetime="{REVIEWED}">{day(REVIEWED, True)}</time></p>'
    markup, m = re.subn(r'(<main id="main">).*?</main>', lambda x: f'{x.group(1)}<h1>{escape(h1)}</h1>{byline}{body}</main>', markup, count=1, flags=re.S)
    if not (n and k and m):
        raise RuntimeError(f"Hindi page template changed; cannot build {route}")
    return markup


def _insert(path: Path, before: str, block: str) -> None:
    markup = path.read_text("utf-8")
    if before not in markup:
        raise RuntimeError(f"No place for Hindi comparison links in {path}")
    path.write_text(markup.replace(before, block + before, 1), "utf-8")


def publish(root: Path, today=None) -> list[str]:
    phones, shells = _phones(root), {r: _file(root, r).read_text("utf-8") for r in (SHELL, PARENTS)}
    for route, (title, description, h1, _, body) in PAGES.items():
        path = _file(root, route)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page(shells[PARENTS if route == PARENTS else SHELL], route, title, description, h1, body(root, phones, today)), "utf-8")
    items = lambda routes: "".join(f'<li><a href="{r}">{escape(PAGES[r][2])}</a></li>' for r in routes)
    compare = [r for r in PAGES if r != PARENTS]
    block = _section("दो फ़ोन में उलझे हैं?", f"<ul>{items(compare)}</ul>", "hindi-comparisons")
    _insert(_file(root, "/hi/compare/"), "<h2>एक वास्तविक उदाहरण", block)
    _insert(_file(root, "/hi/answers/"), '<aside class="answer-related"', block)
    home = _file(root, "/hi/")
    markup, n = re.subn(r'(id="home-questions">.*?<ul>)', lambda m: m.group(1) + items(PAGES), home.read_text("utf-8"), count=1, flags=re.S)
    if not n:
        raise RuntimeError("Hindi home question list not found")
    home.write_text(markup, "utf-8")
    for short, row in phones.items():
        routes = [r for r, p in PAGES.items() if short in p[3]]
        target = _file(root, "/hi" + row["u"])
        if routes and "#" not in row["u"] and target.is_file():
            _insert(target, "</main>", _section("फ़ैसला करने में मदद", f"<ul>{items(routes)}</ul>", "hindi-help"))
    sitemap = root / "sitemap.xml"
    xml = sitemap.read_text("utf-8")
    p = "ns0:" if "<ns0:url>" in xml else ""
    added = "".join(f"<{p}url><{p}loc>{SITE}{r}</{p}loc></{p}url>" for r in PAGES if f"{SITE}{r}<" not in xml)
    sitemap.write_text(xml.replace(f"</{p}urlset>", added + f"</{p}urlset>"), "utf-8")
    return list(PAGES)

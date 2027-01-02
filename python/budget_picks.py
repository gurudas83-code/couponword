"""Clear picks at the top of the budget pages Google already indexes.

The under-30,000 page got named picks, a "skip it if" line and the seven-day
price rule first. This gives the 10,000, 20,000, 25,000 and college pages the
same, each with its own phones and its own reasons. Every figure in a pick is
compared with the phone's recorded specifications by test_budget_picks.py.
"""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

from python.buyer_tools import budget_tools, price_note, manual_listing
from python.focus_pages import _file, after_h1, lower_prices, price_heading, retitle
from python.front_price_photo import photo
from python.phone_fact_pages import day
from python.phone_public_price_checks import CATALOGUE_CHECKS, CHECKS, SOLD_OUT, checked_on, sold_out_on
from python.under_30k_picks import CSS, checked, store_cell

REVIEWED = "2026-12-23"
MORE_CSS = """<style>#top-picks .cw-front-photo{float:right;width:6.5rem;margin:0 0 .4rem .8rem}#top-picks .cw-front-photo img{display:block;width:auto;height:auto;max-width:100%;max-height:7rem;border-radius:.45rem}
#top-picks .cw-pick{overflow:hidden}#top-picks>p,#top-picks .cw-pick p{color:#142d38}#top-picks .cw-pick .cw-role{color:#1d5a45}#top-picks .cw-pick a{color:#0b5f59}#top-picks .cw-front-photo figcaption{color:#42555c;font-size:.7rem}</style>"""

# Phone name on the site -> price key.
PHONES = {
    "realme P3": "realme|p3", "POCO M7 Pro 5G": "poco|m7 pro", "vivo T4x 5G": "vivo|t4x 5g", "Samsung Galaxy M17e 5G": "samsung|galaxy m17e 5g",
    "Samsung Galaxy F16 5G": "samsung|galaxy f16 5g", "Nothing Phone (3a)": "nothing|phone 3a", "POCO X7 Pro 5G": "poco|x7 pro", "realme P4x": "realme|p4x",
    "Infinix Hot 70 Pro 5G": "infinix|hot 70 pro 5g", "OnePlus N6 5G": "oneplus|n6 5g", "Lava Bold N2 Lite": "lava|bold n2 lite",
    "Samsung Galaxy F05": "samsung|galaxy f05", "Redmi A3x": "redmi|a3x",
}
# A recorded store price can outlive the stock. Every pick was still listed for
# sale on this day; check that again before adding a phone or moving the date.
ON_SALE = "2026-12-23"
TEN_DAY = "2027-01-02"  # the under-10,000 listings were all opened on this day

# (phone, role, why, skip), each text as (English, Hindi).
UNDER_20 = (
    ("realme P3", ("AMOLED screen and a big battery", "AMOLED स्क्रीन और बड़ी बैटरी"),
     ("AMOLED 120 Hz screen, Snapdragon 6 Gen 4 chip and a 6000 mAh battery with 45 W charging. The version we checked has 8 GB of RAM.",
      "AMOLED 120 Hz स्क्रीन, Snapdragon 6 Gen 4 चिप और 45 W चार्जिंग वाली 6000 mAh बैटरी। हमने जो वेरिएंट देखा उसमें 8 GB RAM है।"),
     ("you want security updates past about March 2029; its four years count from the March 2025 launch.", "आपको करीब मार्च 2029 के बाद भी अपडेट चाहिए; इसके चार साल मार्च 2025 के लॉन्च से गिने जाते हैं।")),
    ("POCO M7 Pro 5G", ("Photos in low light", "कम रोशनी में फ़ोटो"),
     ("The 50 MP camera has OIS, which steadies the shot when light is low. You also get an AMOLED screen and 45 W charging.",
      "50 MP कैमरे में OIS है, जो कम रोशनी में हाथ हिलने का असर घटाता है। AMOLED स्क्रीन और 45 W चार्जिंग भी है।"),
     ("you are away from a charger all day; 5110 mAh is the smaller side here.", "आप पूरे दिन चार्जर से दूर रहते हैं; 5110 mAh की बैटरी यहाँ छोटी तरफ़ है।")),
    ("vivo T4x 5G", ("Quick chip and long battery", "तेज़ चिप और लंबी बैटरी"),
     ("Dimensity 7300 chip, 6500 mAh battery and 44 W charging. Many phones at this price use the slower Dimensity 6300.",
      "Dimensity 7300 चिप, 6500 mAh बैटरी और 44 W चार्जिंग। इस दाम के कई फ़ोन में इससे धीमी Dimensity 6300 मिलती है।"),
     ("you want an AMOLED screen (this one is LCD) or security updates past about March 2028.", "आपको AMOLED स्क्रीन चाहिए (इसमें LCD है) या करीब मार्च 2028 के बाद भी security update चाहिए।")),
    ("Samsung Galaxy M17e 5G", ("Long updates with a bigger battery", "लंबे अपडेट, साथ में बड़ी बैटरी"),
     ("Launched with 6 years of security updates, and its 6000 mAh battery is larger than the F16’s below.",
      "लॉन्च से 6 साल के security update, और 6000 mAh की बैटरी नीचे वाले F16 से बड़ी है।"),
     ("you watch a lot of video; the screen is LCD and only 720p.", "आप वीडियो बहुत देखते हैं; स्क्रीन LCD है और सिर्फ़ 720p।")),
    ("Samsung Galaxy F16 5G", ("Six years of updates, AMOLED screen", "छह साल अपडेट, AMOLED स्क्रीन"),
     ("Six years of security updates from launch and an AMOLED screen, for less than the M17e.",
      "लॉन्च से छह साल के security update और AMOLED स्क्रीन, M17e से कम दाम में।"),
     ("you play heavy games or keep many apps open; the version we checked has 4 GB of RAM.", "आप भारी गेम खेलते हैं या कई ऐप साथ चलाते हैं; हमने जो वेरिएंट देखा उसमें 4 GB RAM है।")),
)
UNDER_25 = (
    ("Nothing Phone (3a)", ("Best all-rounder on paper", "काग़ज़ पर सबसे संतुलित"),
     ("AMOLED screen, OIS camera, 50 W charging and 6 years of security updates. In Notebookcheck’s Wi-Fi test its 5000 mAh battery ran 20 h 33 min (their 12/256 GB unit).",
      "AMOLED स्क्रीन, OIS कैमरा, 50 W चार्जिंग और 6 साल के security update। Notebookcheck के Wi-Fi टेस्ट में इसकी 5000 mAh बैटरी 20 घंटे 33 मिनट चली (उनका 12/256 GB यूनिट)।"),
     ("the phone may fall in water; IP64 covers splashes, not a dip.", "फ़ोन पानी में गिर सकता है; IP64 छींटों के लिए है, डूबने के लिए नहीं।")),
    ("POCO X7 Pro 5G", ("Games", "गेम"),
     ("Dimensity 8400-Ultra, the fastest chip on this page, with a 6550 mAh battery and 90 W charging.",
      "Dimensity 8400-Ultra, इस पेज की सबसे तेज़ चिप, साथ में 6550 mAh बैटरी और 90 W चार्जिंग।"),
     ("you want security updates past about January 2029.", "आपको करीब जनवरी 2029 के बाद भी security update चाहिए।")),
    ("Infinix Hot 70 Pro 5G", ("Safer around water", "पानी से ज़्यादा बचाव"),
     ("An IP68 rating for dips as well as rain, with a 6000 mAh battery and 45 W charging.",
      "IP68 रेटिंग, यानी पानी से अच्छा बचाव, साथ में 6000 mAh बैटरी और 45 W चार्जिंग।"),
     ("you want an AMOLED screen; this one is LCD. The POCO X7 Pro above has AMOLED and is rated IP68 too.", "आपको AMOLED स्क्रीन चाहिए; इसमें LCD है। ऊपर वाले POCO X7 Pro में AMOLED है और उसकी रेटिंग भी IP68 है।")),
    ("realme P4x", ("Big battery with a quick chip", "बड़ी बैटरी, तेज़ चिप"),
     ("7000 mAh battery, 45 W charging and a Dimensity 7400 Ultra chip with a 144 Hz screen.",
      "7000 mAh बैटरी, 45 W चार्जिंग और Dimensity 7400 Ultra चिप, साथ में 144 Hz स्क्रीन।"),
     ("you want an AMOLED screen, or more than the 6 GB of RAM in the version we checked.", "आपको AMOLED स्क्रीन चाहिए, या हमारे देखे वेरिएंट की 6 GB से ज़्यादा RAM।")),
    ("OnePlus N6 5G", ("Largest battery", "सबसे बड़ी बैटरी"),
     ("8000 mAh, the largest battery of these five, with 45 W charging and an IP65 rating.",
      "8000 mAh, इन पाँचों में सबसे बड़ी बैटरी, साथ में 45 W चार्जिंग और IP65 रेटिंग।"),
     ("you keep many apps open or want a sharp screen; the version we checked has 4 GB of RAM and an HD+ (720p) LCD.", "आप कई ऐप साथ चलाते हैं या साफ़ स्क्रीन चाहते हैं; हमारे देखे वेरिएंट में 4 GB RAM और HD+ (720p) LCD है।")),
)
COLLEGE = (
    ("Nothing Phone (3a)", ("Lasts the whole degree", "पूरी डिग्री तक चले"),
     ("A degree takes three or four years, and this one gets 6 years of security updates from launch. AMOLED screen and OIS camera for notes on the board.",
      "डिग्री तीन-चार साल की होती है, और इसमें लॉन्च से 6 साल के security update हैं। AMOLED स्क्रीन है, और बोर्ड की फ़ोटो के लिए OIS कैमरा।"),
     ("you have no fast USB-C charger at home. There is none in the box, and buying one can take the total past ₹25,000.", "घर में तेज़ USB-C चार्जर नहीं है। डिब्बे में चार्जर नहीं आता, और नया लेने पर कुल खर्च ₹25,000 पार हो सकता है।")),
    ("realme P3", ("Save money for other things", "बाकी खर्च के लिए पैसे बचें"),
     ("8 GB of RAM, an AMOLED screen that is easy to read, and a 6000 mAh battery, well under the budget.",
      "8 GB RAM, पढ़ने में आसान AMOLED स्क्रीन और 6000 mAh बैटरी, बजट से काफ़ी कम में।"),
     ("you save many lectures offline; the version we checked has 128 GB.", "आप बहुत से लेक्चर फ़ोन में रखते हैं; हमने जो वेरिएंट देखा उसमें 128 GB है।")),
    ("vivo T4x 5G", ("Long days away from a charger", "पूरे दिन चार्जर से दूर"),
     ("6500 mAh battery, a quicker Dimensity 7300 chip and 8 GB of RAM in the version we checked.",
      "6500 mAh बैटरी, तेज़ Dimensity 7300 चिप और हमारे देखे वेरिएंट में 8 GB RAM।"),
     ("your course runs past 2028; its security updates end around March 2028.", "आपका कोर्स 2028 के बाद भी चलेगा; इसके security update करीब मार्च 2028 में ख़त्म हो जाएँगे।")),
    ("POCO X7 Pro 5G", ("Study in the day, games at night", "दिन में पढ़ाई, रात में गेम"),
     ("The fastest chip here (Dimensity 8400-Ultra), 256 GB of storage in the version we checked and 90 W charging between classes.",
      "यहाँ सबसे तेज़ चिप (Dimensity 8400-Ultra), हमारे देखे वेरिएंट में 256 GB जगह और क्लास के बीच 90 W की चार्जिंग।"),
     ("you do not play games; the realme P3 costs much less.", "आप गेम नहीं खेलते; realme P3 काफ़ी सस्ता है।")),
)
UNDER_10 = (
    ("Samsung Galaxy F05", ("Up to 25 W with a compatible adapter", "सही अडैप्टर से 25 W तक"),
     ("4 GB of RAM and a 5000 mAh battery. The pack includes a USB-C cable. Add the cost of a wall adapter if you need one. Security updates run for 4 years from launch.",
      "4 GB RAM और 5000 mAh बैटरी। पैक में USB-C केबल है। अडैप्टर चाहिए तो उसका खर्च जोड़ें। लॉन्च से 4 साल के security update।"),
     ("you need 5G or a lot of space; it is a 4G phone and the version we checked has 64 GB.", "आपको 5G या ज़्यादा जगह चाहिए; यह 4G फ़ोन है और हमारे देखे वेरिएंट में 64 GB है।")),
    ("Redmi A3x", ("More room for photos and videos", "फ़ोटो और वीडियो के लिए ज़्यादा जगह"),
     ("128 GB of storage and 4 GB of RAM in the version we checked, with a 5000 mAh battery.",
      "हमारे देखे वेरिएंट में 128 GB जगह और 4 GB RAM, साथ में 5000 mAh बैटरी।"),
     ("photos matter to you or you need quick charging; it has an 8 MP camera and 10 W charging.", "आपको बेहतर कैमरा या तेज़ चार्जिंग चाहिए; इसमें 8 MP कैमरा और 10 W चार्जिंग है।")),
    ("Lava Bold N2 Lite", ("The newest Android of the three", "तीनों में सबसे नया Android"),
     ("Android 15 Go, the light version of Android, with a 5000 mAh battery and 64 GB of storage in the version we checked.",
      "Android 15 Go, यानी Android का हल्का रूप, साथ में 5000 mAh बैटरी और हमारे देखे वेरिएंट में 64 GB जगह।"),
     ("you use many apps or play games; it has 3 GB of RAM and charges at 10 W.", "आप कई ऐप या गेम चलाते हैं; इसमें 3 GB RAM है और चार्जिंग 10 W की है।")),
)

# route: (cap, picks, title, description, h1, place the price block moves to), texts as (English, Hindi)
PAGES = {
    "/answers/5g-mobile-under-20000/": (20000, UNDER_20,
        ("5G phones under ₹20,000: 5 picks and who should skip them", "₹20,000 से कम के 5G फ़ोन: 5 पसंद, और किसे नहीं लेना चाहिए"),
        ("Five 5G phones under ₹20,000 for five needs: AMOLED, low-light photos, speed, battery and long updates. Each says who should not buy it.",
         "पाँच ज़रूरतों के लिए पाँच 5G फ़ोन: AMOLED स्क्रीन, कम रोशनी की फ़ोटो, तेज़ चिप, बड़ी बैटरी और लंबे अपडेट। हर फ़ोन के साथ लिखा है कि किसे नहीं लेना चाहिए।"),
        ("Which 5G phone should you buy under ₹20,000?", "₹20,000 से कम में कौन सा 5G फ़ोन लें?"), r'<section id="answer-requirements"'),
    "/answers/5g-mobile-under-25000/": (25000, UNDER_25,
        ("Best 5G mobile phones under ₹25,000 in India: 5 picks compared", "₹25,000 से कम के 5G फ़ोन: 5 पसंद, और किसे नहीं लेना चाहिए"),
        ("Five 5G phones under ₹25,000: an all-rounder, one for games, one for water, one quick with a big battery, one with 8000 mAh. And who should skip each.",
         "₹25,000 से कम के पाँच 5G फ़ोन: सबसे संतुलित, गेम के लिए, पानी से बचाव, तेज़ चिप के साथ बड़ी बैटरी और 8000 mAh बैटरी। साथ में किसे कौन सा नहीं लेना चाहिए।"),
        ("Best 5G mobile phones under ₹25,000 in India", "₹25,000 से कम में कौन सा 5G फ़ोन लें?"), r'<section id="answer-requirements"'),
    "/answers/25000-tak-8gb-ram-mobile-college-use/": (25000, COLLEGE,
        ("Best 8 GB RAM phones for college students under ₹25,000", "कॉलेज के लिए ₹25,000 तक के 8 GB RAM फ़ोन: 4 पसंद"),
        ("Four 8 GB RAM phones for college under ₹25,000: one that outlasts the degree, one that saves money, one for long days and one for games.",
         "कॉलेज के लिए ₹25,000 तक के चार 8 GB RAM फ़ोन: जो पूरी डिग्री चले, जो पैसे बचाए, जिसकी बैटरी लंबी चले और जो गेम भी चलाए।"),
        ("Which 8 GB RAM phone is right for college under ₹25,000?", "कॉलेज के लिए ₹25,000 तक कौन सा 8 GB RAM फ़ोन लें?"), r'<section id="answer-checks"'),
    "/seo/phones-under-10000.html": (10000, UNDER_10,
        ("Phones under ₹10,000 in India: what is left, and when to stretch", "₹10,000 से कम में बेस्ट फ़ोन: दाम, तुलना और 5G का सच"),
        ("Can you buy the Galaxy F05, Redmi A3x or Lava Bold N2 Lite for less than ₹10,000 in India? Check stock, fees, charger and delivery for each pack.",
         "Samsung Galaxy F05, Redmi A3x और Lava Bold N2 Lite की तुलना: देखा गया दाम, RAM, चार्जर और किसे नहीं लेना चाहिए। साथ में ₹10,000 के आसपास के 5G फ़ोन।"),
        ("Which phone should you buy under ₹10,000?", "₹10,000 से कम में बेस्ट फ़ोन: कौन सा लें?"), r'<section class="decision-support"'),
}


def seen(key: str) -> tuple:
    """(price, RAM, storage, colour, date, store, link) from the newest check on file."""
    own = checked(key)
    price, ram, storage, colour, pid = (CHECKS.get(key) or CATALOGUE_CHECKS.get(key) or SOLD_OUT[key]) if not own else (None,) * 5
    return own or (price, ram, storage, colour.split(" · ")[0], sold_out_on(key) if key in SOLD_OUT else checked_on(key), "Flipkart", f"https://www.flipkart.com/-/p/-?pid={pid}")


def section(root: Path, cap: int, picks, *, hi: bool, today=None) -> str:
    phones = {p["n"]: p for p in json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}
    n, cards, newest, sold_on = int(hi), [], {}, []
    excluded = 0
    for name, role, why, skip in picks:
        key, url = PHONES[name], phones[name]["u"]
        observed = seen(key)
        listing_note = ""
        entry = None
        if cap == 10000:
            from python.hindi_under_ten import listing
            observed = (*observed[:-1], listing(observed[-1]))
            entry = manual_listing(name, observed, today)
            if entry:
                observed = (entry["amount"], *observed[1:4], entry["date"], *observed[5:])
                if entry["notify"]:
                    listing_note = ('<p><strong>सिर्फ़ Notify Me दिखा। नीचे वाला दाम पिछली लिस्टिंग का है।</strong></p>' if hi else
                                    '<p><strong>Notify Me only. The listed price does not confirm stock.</strong></p>')
        newest[name] = observed
        sold_on.append(observed[4])
        over = bool(entry and entry["amount"] + (entry["fee"] or 0) >= cap)
        if entry and (over or entry["notify"]):
            excluded += 1
        if over:
            # Retain the dated comparison, but never call it an in-budget offer.
            listing_note += ('<p><strong>सामान्य लिस्टिंग बजट से बाहर है। अपने PIN का कुल खर्च अलग जाँचें।</strong></p>' if hi else
                             '<p><strong>General listing over budget. Check the full cost for your PIN separately.</strong></p>')
        elif observed[0] >= cap:
            raise RuntimeError(f"{name} now costs {observed[0]}; it no longer fits under {cap}")
        if hi and "#" not in url and _file(root, "/hi" + url).is_file():
            url = "/hi" + url
        pack_note = price_note(name, hi) if cap == 10000 and hi else ""
        status = ' data-over-budget="true"' if over else ""
        if entry and entry["fee"] is not None and not entry["notify"]:
            fee, subtotal = entry["fee"], entry["amount"] + entry["fee"]
            pack_note = (f'<p>फ़ोन और ₹{fee} फ़ीस का जोड़ <strong>₹{subtotal:,}</strong> है। डिलीवरी और ज़रूरी अडैप्टर अलग जोड़ें।</p>' if hi else
                         f'<p>Phone plus ₹{fee} fee comes to <strong>₹{subtotal:,}</strong> before delivery and any separate adapter.</p>') + pack_note
        cards.append(
            f'<article class="cw-pick" data-pick="{escape(name, quote=True)}">{photo(key, name, hindi=hi, root=root)}<p class="cw-role">{escape(role[n])}</p>'
            f'<h3><a href="{escape(url, quote=True)}">{escape(name)}</a></h3>'
            f'{listing_note}<div class="cw-pick-price"{status}>{store_cell(observed, hi=hi, key=key, today=today)}<small>{observed[1]}/{observed[2]} GB</small></div>'
            f'<p>{escape(why[n])}</p>{pack_note}<p><strong>{"न लें अगर" if hi else "Skip it if"}</strong> {escape(skip[n])}</p></article>')
    limit, sale = f"₹{cap:,}", day(max(ON_SALE, min(sold_on)), hi)  # the oldest of these listing checks
    if cap == 10000:
        head = "सीधी बात" if hi else "The short version"
        seen_day = day(TEN_DAY, hi)
        note = (f"<strong>Samsung Galaxy F05 तभी लें जब आपके PIN पर स्टॉक हो और चार्जर, फ़ीस व डिलीवरी समेत कुल ₹10,000 से कम हो।</strong> 128 GB चाहिए तो Redmi A3x का स्टॉक देखें। Lava Bold N2 Lite के जाँचे गए पैक में चार्जर है। सामान्य लिस्टिंग और PIN की तारीख़ें अलग हैं। हमने फ़ोन ख़ुद चलाकर नहीं परखे।" if hi else
                f"Little is left under ₹10,000, and the 5G phones we opened within it on {seen_day} (Lava Yuva 5G, Infinix Hot 50 5G) were sold out. Check local stock and add delivery, fees and any charger to the listed prices for these three 4G phones. We have not used them ourselves.")
    else:
        head = f"हमारी {len(picks)} पसंद" if hi else f"Our {('four', 'five')[len(picks) - 4]} picks"
        note = (f"हर फ़ोन अलग ज़रूरत के लिए है, और {sale} को बिक्री की लिस्ट में था। हमने इन्हें ख़ुद चलाकर नहीं देखा; पसंद स्पेक्स से है। लिंक से आज का दाम, स्टॉक और विक्रेता देखें और {limit} से कम हो तभी लें।" if hi else
                f"Each one suits a different need and was still listed for sale on {sale}. We have not used these phones ourselves; the picks come from specifications. Open the link for today’s price, stock and seller, and buy only if it is still under {limit}.")
    if cap == 10000 and hi and excluded == len(picks):
        note = "<strong>इन तीनों पैक में से किसी की भी सामान्य लिस्टिंग में ₹10,000 से कम की खरीद पक्की नहीं हुई।</strong> नीचे हर पैक का स्टॉक और फ़ीस देखें। अपने PIN पर डिलीवरी और ज़रूरी अडैप्टर जोड़ें। हमने फ़ोन ख़ुद चलाकर नहीं परखे।"
    if picks is COLLEGE:  # the answer itself comes first, then how we chose
        first, cheap = newest["Nothing Phone (3a)"], newest["realme P3"]
        sale, was = day(min(o[4] for o in newest.values()), hi), sale
        head = "सीधा जवाब: ये 4 फ़ोन देखें" if hi else "Short answer: our four picks"
        note = (f"<strong>ज़्यादातर छात्र Nothing Phone (3a) लें।</strong> 8 GB RAM, 128 GB जगह और करीब मार्च 2031 तक अपडेट; {day(first[4], True)} को Flipkart पर ₹{first[0]:,}। पैसे बचाने हैं तो realme P3 (₹{cheap[0]:,}) लें, उसमें भी 8 GB असली RAM है।</p><p>" if hi else
                f"<strong>For most students: the Nothing Phone (3a).</strong> 8 GB of RAM, 128 GB of storage and security updates until about March 2031, for ₹{first[0]:,} on Flipkart on {day(first[4], False)}. To save money, take the realme P3 (₹{cheap[0]:,}); it also has 8 GB of physical RAM.</p><p>") + note.replace(was, sale)
    wait = ('<p><a href="/hi/guides/phone-price-now-or-wait/">दाम बढ़ रहे हैं: फ़ोन अभी लें या रुकें?</a></p>' if hi else
            '<p><a href="/guides/phone-price-now-or-wait/">Prices are rising: buy now or wait?</a></p>')
    extra = quick = ""
    if cap == 10000:
        from python import hindi_under_ten as ten
        extra = ten.f16_comparison(hi, today) + ten.open_box_delivery(hi)
    if hi and cap == 10000:
        links = {name: "/hi" + phones[name]["u"] if _file(root, "/hi" + phones[name]["u"].split("#")[0]).is_file() and "#" not in phones[name]["u"] else phones[name]["u"] for name in newest}
        quick, wait = ten.quick_table(newest, links, today), ""
        extra += ten.five_g(root, today) + budget_tools(newest) + ten.buy_or_wait()
        note += ' <a href="#phone-total">चार्जर और फ़ीस सहित कुल खर्च निकालें</a>'
    if picks is UNDER_25:
        from python import under_25k_5g as five
        links = {name: "/hi" + phones[name]["u"] if hi and "#" not in phones[name]["u"] and _file(root, "/hi" + phones[name]["u"]).is_file() else phones[name]["u"] for name in newest}
        head, note = "सीधा जवाब" if hi else "Short answer", five.note(newest, hi)
        quick, extra, wait = five.quick_table(newest, links, hi, today), five.specs(phones, newest, links, hi) + five.bands(links, hi), five.buy_or_wait(hi)
    content = f'<h2>{head}</h2><p>{note}</p>{quick}{"".join(cards)}'
    if cap == 10000 and not hi:
        from python.buyer_tools import history
        content = ('<section id="budget-band" tabindex="-1" data-budget-floor="0" data-budget-cap="10000" aria-labelledby="budget-band-title">'
                   + content.replace("<h2>", '<h2 id="budget-band-title">', 1) + "</section>")
        extra += history("budget", False)
    return CSS + MORE_CSS + f'<section id="top-picks">{content}{extra}{wait}</section>'


def _cut(markup: str, pattern: str) -> str:
    return re.sub(pattern, "", markup, count=1, flags=re.S)


def plain_ten(markup: str, shown: str) -> str:
    """The Hindi under-10,000 page in everyday words: its generic checklist had none."""
    markup = re.sub(r'<p class="byline">.*?</p>', f'<p class="byline">Coupon World · {shown} को जाँचा</p>', markup, count=1, flags=re.S)
    markup = _cut(markup, r'<aside class="note">.*?</aside>')
    # One leftover card; the quick table at the top now has this address and every pick.
    markup = _cut(markup, r'<section class="budget-lanes" id="budget-band".*?</section>')
    from python.hindi_under_ten import RAM
    markup, swapped = re.subn(r'<section><h2>“8 GB RAM” लिखा है, पर असली कितनी है\?</h2>.*?</section>', lambda _: RAM, markup, count=1, flags=re.S)
    if not swapped:
        raise RuntimeError("The Hindi under-10,000 page changed; review its lower sections")
    markup = re.sub(r'<section><h2>खरीद से पहले तीन चरण</h2>.*?</section>', '<section><h2>पैसे देने से पहले</h2><ol>'
                    '<li>लिस्टिंग में वही RAM और स्टोरेज चुनें जो यहाँ लिखी है। दाम ₹10,000 या उससे ज़्यादा हो तो रुकें।</li>'
                    '<li>अपना PIN डालकर देखें कि फ़ोन आपके यहाँ पहुँचेगा और वापसी के क्या नियम हैं।</li>'
                    '<li>बिल पर IMEI नंबर लिखवाएँ। वारंटी में यही काम आता है।</li></ol>'
                    '<p><a href="/hi/phones/all/">सभी फ़ोन, बजट के हिसाब से देखें</a></p></section>', markup, count=1, flags=re.S)
    return markup


def publish(root: Path) -> int:
    done = 0
    for route, (cap, picks, titles, descriptions, heads, landmark) in PAGES.items():
        for hi in (False, True):
            path = _file(root, ("/hi" if hi else "") + route)
            if not path.is_file():
                raise RuntimeError(f"Budget page is missing: {route}")
            n = int(hi)
            markup = retitle(path.read_text("utf-8"), titles[n], descriptions[n], heads[n])
            if 'id="cw-front-prices"' in markup:
                markup = price_heading(lower_prices(markup, landmark), hi)
            # The picks are the short answer now: drop the old one, its lead and the menu to it.
            markup = _cut(markup, r'<p class="answer-lead">.*?</p>')
            markup = _cut(markup, r'<section class="answer-rail".*?</section>')
            markup = markup.replace('<a href="#answer-quick">', '<a href="#top-picks">')
            if "under-20000" in route or "10000" in route:
                markup = _cut(markup, r'<section[^>]*class="quick-answer"[^>]*>.*?</section>')
            elif "under-25000" in route:
                markup = re.sub(r'(id="answer-quick"[^>]*><h2>).*?</h2>', lambda m: m.group(1) + ("अपने नेटवर्क के 5G बैंड देखें" if hi else "Check your network’s 5G bands") + "</h2>", markup, count=1)
            if "10000" in route:
                markup = _cut(markup, r'<p class="lead">.*?</p>')
                # Month-old amounts for a phone whose newest price is above the limit.
                markup = _cut(markup, r'<section class="budget-lanes" aria-labelledby="budget-lanes-title".*?</section>')
                markup = re.sub(r'<article class="budget-lane-card"(?:(?!</article>).)*Lava Virat V1(?:(?!</article>).)*</article>', "", markup, flags=re.S)
            reviewed = TEN_DAY if "10000" in route else "2026-12-28" if picks is UNDER_25 else REVIEWED
            shown = day(reviewed, hi)
            if "10000" in route and hi:
                markup = plain_ten(markup, shown)
            elif "10000" in route:
                # The legacy one-card band still quotes Kolar Gold at its older price.
                # Keep the jump target on the current comparison, as on the Hindi guide.
                markup = _cut(markup, r'<section class="budget-lanes" id="budget-band".*?</section>')
            markup = re.sub(r'(<p class="byline">(?:(?!</p>).)*?)\d{1,2} [^\s<]+ 20\d\d', lambda m: m.group(1) + shown, markup, count=1, flags=re.S)
            markup = re.sub(r'(<p class="byline">(?:(?!</p>).)*?<time datetime=")[\d-]+', lambda m: m.group(1) + reviewed, markup, count=1, flags=re.S)
            markup = re.sub(r'("dateModified"\s*:\s*")[\d-]+', lambda m: m.group(1) + reviewed, markup)
            if "10000" in route and hi:  # the check date belongs beside the headline, not under the tables
                line = re.search(r'<p class="byline">.*?</p>', markup, re.S).group(0)
                markup = after_h1(markup.replace(line, "", 1), line + section(root, cap, picks, hi=hi))
            else:
                markup = after_h1(markup, section(root, cap, picks, hi=hi))
            path.write_text(markup, "utf-8")
            done += 1
    return done

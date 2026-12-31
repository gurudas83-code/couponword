"""Static answers to recovered shopper questions; never a recommendation engine.

Historical semantic groups and the existing intent parser define requirements.
Only an editorially reviewed, distinct answer with sufficient source evidence
can enter the sitemap. Missing-evidence answers remain available but noindex.
No current offers, scores, demand-volume estimates or market-absence claims.
"""
from __future__ import annotations

import csv
import hashlib
import html
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from xml.etree import ElementTree as ET

from python.phone_public_price_checks import SOLD_OUT
from python.intent_engine import parse_query
from python.affiliate_links import amazon_link
from python.phone_guides import readable_check_date
from python.answer_editorial import dedupe_rows, focus_for, sort_rows, sort_phrase, glance_table, number_notes, diff_notes, faq_html, fmt, metric_value, NUMBERS_HEADING, METRICS
from python.phone_research_pages import accepted_specs, display_specs, eligible, model_title, slug_for, specification_label, specification_value, hindi_specification_value

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://coupon-world.in"
EN, HI = "/answers/", "/hi/answers/"
REVIEWED = "2026-12-01"
HISTORY = ROOT / "data/mobile_historical_query_groups_20261014.csv"
MAKER_HOSTS = {"samsung.com", "news.samsung.com", "apple.com", "support.apple.com", "oneplus.in", "oneplus.com", "mi.com", "po.co", "vivo.com", "vivonewsroom.in", "motorola.in", "motorola.com", "support.motorola.com", "nothing.tech", "in.nothing.tech", "realme.com", "oppo.com", "iqoo.com", "google.com", "store.google.com", "support.google.com", "lava.in", "lavamobiles.com", "infinixmobility.com", "tecno-mobile.com"}

# These are recovered questions, not invented keyword-volume claims.
MEMORY_QUERIES = [
    "mobile under 10000", "mobile under 15000", "mobile under 30000", "mobile under 30 k", "mobile under 30k",
    "5G mobile under 30000", "best camera phone under 15000", "best camera phone under 20000",
    "best camera phone under 30000", "best camera phone under 40000", "Samsung camera phone under 25000",
    "Samsung phone with good camera and battery", "phone under 25000 with AMOLED OIS and 8GB RAM",
    "camera and battery phone under 25000", "phone with clean software", "phone with long updates under 40000",
    "best battery phone under 30000", "best battery phone under 35000", "best battery phone under 50000",
    "12GB 512GB Samsung under 10000", "12GB 256GB phone under 10000",
    "camera phone under 30000 8GB RAM 256GB storage exclude Samsung",
    "phone under 20000 with 8GB RAM 128GB storage AMOLED good camera",
    "Samsung M36 vs Nothing Phone 3a", "Galaxy A36 vs Galaxy A56", "Galaxy A36 8GB 256GB",
    # 2026-12-01 owner-requested batch: water protection, homes with small
    # children, and big-battery thresholds.
    "bachon wale ghar ke liye mazboot phone under 25000", "paani se bachne wala phone under 30000",
    "IP68 phone under 50000", "6000mAh battery phone under 20000", "7000mAh battery phone under 30000",
    "phone with durable build under 25000", "phone under 30000 upgrade budget 5000",
    "is the second phone battery better", "Samsung A vs OnePlus",
    "phone under 35000", "phone under 40000", "phone under 60000", "phone under 70000",
    "phone under 80000", "phone under 90000", "phone under 100000",
    # 2026-12-01: third batch of recovered shopper wordings. Only wordings that
    # produced a distinct, >=2-match, non-duplicate answer in the generator are
    # kept; merged/duplicate/zero-evidence candidates were dropped.
    "OIS camera phone under 30000", "5000mAh battery phone under 20000",
    "5G mobile under 20000", "5G mobile under 25000",
    "120Hz display phone under 20000", "120Hz AMOLED phone under 30000",
    "gaming phone under 40000", "phone for BGMI under 30000",
    "fast charging phone under 25000", "fast charging phone under 30000",
    "clean UI phone under 20000",
    "phone for office use under 25000", "phone for student under 25000",
]

# Individually reviewed, distinct shopper decisions. Successful filtering alone
# never turns a generated benchmark permutation into an indexable SEO page.
INDEX_REVIEW_QUERIES = {
    "Samsung phone under 25000", "Samsung nahi chahiye phone under 20000",
    "Redmi nahi chahiye 20k ke andar", "120Hz AMOLED phone under 25000",
    "phone for student under 18000", "phone for office use under 20000",
    "phone under 25000 with AMOLED OIS and 8GB RAM", "5G mobile under 30000",
    "gaming phone under 30000",
    "best battery phone under 35000", "Galaxy A36 vs Galaxy A56",
    # 2026-11-29: second reviewed batch, Hindi/Hinglish shopper wordings from the
    # historical query log. Each still needs >=2 manufacturer-documented matches.
    "camera mast hona chahiye 20k tak", "gaming phone under 20k", "phone for BGMI under 25000",
    "phone under 20k camera achha but battery more important",
    "long software updates phone under 18000 parents ke liye", "25000 tak 8GB RAM mobile college use",
    "camera sabse acha under 30k", "40000 tak compact phone mobile daily use", "phone with long updates under 40000",
    "Samsung ya OnePlus phone under 30000", "OIS camera phone under 25000", "fast charging phone under 20000",
    "best processor phone under 25000", "phone with clean UI under 25000",
    "Samsung preferred but battery more important under 25k", "best camera phone under 40000",
    "best battery phone under 50000", "simple phone with good battery for parents", "Samsung only phone under 30000",
    "Samsung phone with good camera and battery",
    # 2026-12-01: third reviewed batch. Each listed wording produced a distinct
    # answer with >=2 manufacturer-documented matches and no duplicate/existing
    # collision in the generator ledger before being added here.
    "OIS camera phone under 30000", "5000mAh battery phone under 20000",
    "5G mobile under 20000", "5G mobile under 25000",
    "120Hz display phone under 20000", "120Hz AMOLED phone under 30000",
    "gaming phone under 40000", "phone for BGMI under 30000",
    "fast charging phone under 25000", "fast charging phone under 30000",
    "clean UI phone under 20000",
    "phone for office use under 25000", "phone for student under 25000",
    # 2026-12-01: fourth batch (owner request). Water-protection answers use only
    # the maker-stated IP rating; drop and scratch protection are not admitted as
    # proven capabilities (see the FAQ on those pages).
    "bachon wale ghar ke liye mazboot phone under 25000", "paani se bachne wala phone under 30000",
    "IP68 phone under 50000", "6000mAh battery phone under 20000", "7000mAh battery phone under 30000",
}

EDITORIAL_TITLES = {
 'samsung phone under 25000':('Samsung phones under ₹25,000 in India: prices compared','₹25,000 से कम के Samsung फोन: कीमत और तुलना'),
 'samsung nahi chahiye phone under 20000':('Non-Samsung phones under ₹20,000 in India','Samsung के अलावा ₹20,000 से कम के फोन'),
 'redmi nahi chahiye 20k ke andar':('Phones under ₹20,000 excluding Redmi','Redmi को छोड़कर ₹20,000 से कम के फोन'),
 '120hz amoled phone under 25000':('120 Hz AMOLED phones under ₹25,000','₹25,000 से कम के 120 Hz AMOLED फोन'),
 'phone for student under 18000':('Phones for students under ₹18,000 in India: compared','स्टूडेंट के लिए ₹18,000 से कम के फोन'),
 'phone for office use under 20000':('Phones for office use under ₹20,000','ऑफिस के काम के लिए ₹20,000 से कम के फोन'),
 'phone under 25000 with amoled ois and 8gb ram':('Phones under ₹25,000 with AMOLED, OIS and 8GB RAM','₹25,000 से कम में AMOLED, OIS और 8GB RAM वाले फोन'),
 '5g mobile under 30000':('5G phones under ₹30,000: regional and variant checks','₹30,000 से कम के 5G फोन: सटीक भारतीय वेरिएंट'),
 'phone with long updates under 40000':('Phones with the longest software updates under ₹40,000','₹40,000 से कम में सबसे लंबे अपडेट वाले फोन'),
 'gaming phone under 30000':('Gaming phones under ₹30,000 in India: prices and game tests','₹30,000 से कम के गेमिंग फोन: कीमत और गेम टेस्ट'),
 'best battery phone under 35000':('Big battery phones under ₹35,000: mAh and charging','₹35,000 से कम में बड़ी बैटरी वाले फोन'),
 'galaxy a36 vs galaxy a56':('Samsung Galaxy A36 5G vs Galaxy A56 5G: key differences','Samsung Galaxy A36 5G vs Galaxy A56 5G: क्या फर्क है'),
 'camera mast hona chahiye 20k tak':('Camera phones under ₹20,000 in India: what to check','₹20,000 तक अच्छे कैमरे वाले फोन'),
 'gaming phone under 20k':('Gaming phones under ₹20,000: chipset and refresh-rate checks','₹20,000 से कम के गेमिंग फोन: चिपसेट और रिफ्रेश रेट'),
 'phone for bgmi under 25000':('Phones for BGMI under ₹25,000: hardware to check','₹25,000 से कम में BGMI के लिए फोन: क्या जाँचें'),
 'phone under 20k camera achha but battery more important':('Battery first, good camera: phones under ₹20,000','₹20,000 से कम: बैटरी पहले, कैमरा भी अच्छा'),
 'long software updates phone under 18000 parents ke liye':('Phones for parents under ₹18,000 with long software updates','माता-पिता के लिए ₹18,000 तक लंबे अपडेट वाले फोन'),
 '25000 tak 8gb ram mobile college use':('8GB RAM phones for college under ₹25,000','कॉलेज के लिए ₹25,000 तक 8GB RAM वाले फोन'),
 'camera sabse acha under 30k':('Camera phones under ₹30,000 in India: OIS compared','₹30,000 से कम के कैमरा फोन: OIS की तुलना'),
 '40000 tak compact phone mobile daily use':('Compact phones under ₹40,000 for daily use','रोज़ाना इस्तेमाल के लिए ₹40,000 तक के कॉम्पैक्ट फोन'),
 'samsung ya oneplus phone under 30000':('Samsung or OnePlus phones under ₹30,000: compared','₹30,000 से कम में Samsung या OnePlus: तुलना'),
 'ois camera phone under 25000':('Phones with OIS under ₹25,000','₹25,000 से कम OIS कैमरा वाले फोन'),
 'fast charging phone under 20000':('Fast-charging phones under ₹20,000: watts and charger-in-box','₹20,000 से कम फास्ट चार्जिंग फोन: वॉट और बॉक्स में चार्जर'),
 'best processor phone under 25000':('Phones under ₹25,000 by chipset: what the processor tells you','₹25,000 से कम फोन: प्रोसेसर से क्या पता चलता है'),
 'phone with clean ui under 25000':('Phones under ₹25,000: fewer extra apps, easier to use','₹25,000 तक के फोन: कम फालतू ऐप्स, आसान इस्तेमाल'),
 'samsung preferred but battery more important under 25k':('Samsung phones under ₹25,000 with battery first','₹25,000 तक Samsung, बैटरी को प्राथमिकता'),
 'best camera phone under 40000':('Camera phones under ₹40,000 in India: zoom and OIS','₹40,000 से कम के कैमरा फोन: कौन सा चुनें'),
 'best battery phone under 50000':('Big battery phones under ₹50,000 in India','₹50,000 से कम में बड़ी बैटरी वाले फोन'),
 'simple phone with good battery for parents':('Simple phones with good battery for parents','माता-पिता के लिए सरल और अच्छी बैटरी वाले फोन'),
 'samsung only phone under 30000':('Samsung phones under ₹30,000 in India: specs compared','₹30,000 से कम के Samsung फोन: तुलना'),
 'samsung phone with good camera and battery':('Samsung phones with strong camera and battery specs','अच्छे कैमरा और बैटरी वाले Samsung फोन'),
 'ois camera phone under 30000':('Phones with OIS under ₹30,000','₹30,000 से कम OIS कैमरा वाले फोन'),
 '5000mah battery phone under 20000':('5000 mAh+ battery phones under ₹20,000','₹20,000 से कम के 5000 mAh या ज़्यादा बैटरी वाले फ़ोन'),
 '5g mobile under 20000':('5G phones under ₹20,000 in India: battery and chipset','₹20,000 से कम के 5G फोन: बैटरी और चिपसेट'),
 '5g mobile under 25000':('5G phones under ₹25,000 in India: bands and specs','₹25,000 से कम के 5G फोन: बैंड और स्पेक्स'),
 '120hz display phone under 20000':('120 Hz display phones under ₹20,000','₹20,000 से कम के 120 Hz डिस्प्ले फोन'),
 '120hz amoled phone under 30000':('120 Hz AMOLED phones under ₹30,000','₹30,000 से कम के 120 Hz AMOLED फोन'),
 'gaming phone under 40000':('Gaming phones under ₹40,000: chipset, Hz and battery','₹40,000 से कम के गेमिंग फोन: चिपसेट, Hz और बैटरी'),
 'phone for bgmi under 30000':('Phones for BGMI under ₹30,000: hardware to check','₹30,000 से कम में BGMI के लिए फोन: क्या जाँचें'),
 'fast charging phone under 25000':('Fast-charging phones under ₹25,000: watts and charger-in-box','₹25,000 से कम फास्ट चार्जिंग फोन: वॉट और बॉक्स में चार्जर'),
 'fast charging phone under 30000':('Fast-charging phones under ₹30,000','₹30,000 से कम के फ़ास्ट चार्जिंग फ़ोन'),
 'bachon wale ghar ke liye mazboot phone under 25000':('Phone for a home with small children under ₹25,000: water, drops and scratches','छोटे बच्चों वाले घर के लिए ₹25,000 तक का फोन: पानी, गिरना और खरोंच'),
 'paani se bachne wala phone under 30000':('Water- and dust-protected phones under ₹30,000 (IP64 or higher)','₹30,000 तक पानी और धूल से बचाव वाले फोन (IP64 या ऊपर)'),
 'ip68 phone under 50000':('IP68 phones under ₹50,000','₹50,000 तक IP68 वाले फोन'),
 '6000mah battery phone under 20000':('6000 mAh or bigger battery phones under ₹20,000','₹20,000 तक 6000 mAh या बड़ी बैटरी वाले फोन'),
 '7000mah battery phone under 30000':('7000 mAh or bigger battery phones under ₹30,000','₹30,000 तक 7000 mAh या बड़ी बैटरी वाले फोन'),
 'clean ui phone under 20000':('Phones with clean software under ₹20,000','₹20,000 से कम में साफ़ सॉफ़्टवेयर वाले फोन'),
 'phone for office use under 25000':('Phones for office use under ₹25,000','ऑफिस के काम के लिए ₹25,000 से कम के फोन'),
 'phone for student under 25000':('Phones for students under ₹25,000 in India: compared','स्टूडेंट के लिए ₹25,000 से कम के फोन'),
}

# Editorial advice is deliberately topic-specific. Manufacturer specifications
# describe hardware; they are not substitutes for controlled comparative tests.
ADVICE = {
 "camera": (
  "For photographs, check main-camera stabilization, moving subjects, low-light samples and skin tones. For video, inspect supported resolution, stabilization and microphone behaviour on the exact regional model. An OIS label is useful hardware evidence, not proof that one phone takes the best photographs.",
  "तस्वीरों के लिए मुख्य कैमरे का स्थिरीकरण, चलती वस्तु, कम रोशनी और त्वचा के रंग वाले नमूने देखें। वीडियो में रिजोल्यूशन, स्थिरीकरण और माइक्रोफोन का परिणाम जाँचें। OIS एक हार्डवेयर सुविधा है; इससे सर्वश्रेष्ठ तस्वीर का विजेता तय नहीं होता।"),
 "battery": (
  "For time away from a charger, compare measured runtime under a similar workload, screen brightness and network. Capacity is a useful screening fact, but a larger mAh number does not guarantee longer use. For example, vivo's India T4x page lists 6500 mAh with an LCD display; that fact does not establish an AMOLED screen or a runtime win.",
  "चार्जर से दूर उपयोग के लिए समान काम, स्क्रीन ब्राइटनेस और नेटवर्क पर मापा रनटाइम देखें। बड़ी mAh क्षमता लंबे उपयोग की गारंटी नहीं है। vivo के भारतीय T4x पेज पर 6500 mAh और LCD दर्ज है; इससे AMOLED या सबसे लंबी बैटरी लाइफ सिद्ध नहीं होती।"),
 "gaming": (
  "Choose the game, graphics preset and target frame rate first. Then look for a sustained session on the same phone, software version and settings, including heat and battery drain. A fast chipset or 120 Hz panel does not establish 120 FPS support in BGMI. Manufacturer demonstrations and independent measurements must remain separately labelled.",
  "पहले गेम, ग्राफिक्स सेटिंग और लक्षित फ्रेम रेट तय करें। फिर उसी फोन और सॉफ्टवेयर पर लंबे सत्र में FPS, तापमान और बैटरी खपत देखें। तेज चिपसेट या 120 Hz स्क्रीन से BGMI में 120 FPS का समर्थन सिद्ध नहीं होता। निर्माता के प्रदर्शन और स्वतंत्र परीक्षण अलग रखें।"),
 "display": (
  "Keep display technology, refresh rate and outdoor readability separate. AMOLED describes the panel type; Hz describes refresh capability. Peak brightness, automatic sustained brightness and typical brightness are different measurements. A large diagonal also needs an in-hand check of width and weight, particularly for one-handed use.",
  "स्क्रीन का प्रकार, रिफ्रेश रेट और धूप में पढ़ने की क्षमता अलग बातें हैं। AMOLED पैनल का प्रकार है और Hz रिफ्रेश क्षमता बताता है। पीक, सामान्य और ऑटो ब्राइटनेस को एक मान न मानें। एक हाथ से उपयोग के लिए स्क्रीन के विकर्ण के साथ चौड़ाई और वजन भी जाँचें।"),
 "memory": (
  "Physical RAM and internal storage are different requirements. An 8/128 question means 8 GB physical RAM and 128 GB internal storage; RAM expansion is not a replacement. A dated price observation for 8/128 must never admit 8/256 or 12/256 under the same budget. Check the selected SKU, expandable storage and usable space before purchase.",
  "भौतिक RAM और अंदरूनी स्टोरेज अलग जरूरतें हैं। 8/128 का अर्थ 8 GB भौतिक RAM और 128 GB स्टोरेज है; वर्चुअल RAM इसका विकल्प नहीं है। 8/128 की पुरानी कीमत से 8/256 या 12/256 को उसी बजट में शामिल नहीं किया जा सकता। खरीद से पहले चुना SKU और वास्तविक खाली जगह जाँचें।"),
 "software": (
  "Separate operating-system upgrades from security updates and count support from the manufacturer's stated start or end date. Samsung's India A36 documentation specifies six OS generations and six years of security updates; it does not mean six years remain from every purchase date. A 'clean UI' preference needs a current software walkthrough, app-removal check and notification experience, not a chipset score.",
  "OS अपग्रेड और सुरक्षा अपडेट अलग गिनें तथा निर्माता की घोषित शुरुआत या अंतिम तिथि देखें। Samsung के भारतीय A36 दस्तावेज में छह OS पीढ़ियाँ और छह वर्ष सुरक्षा अपडेट हैं; हर खरीद की तारीख से छह वर्ष शेष होने का अर्थ नहीं है। साफ UI के लिए वर्तमान सॉफ्टवेयर, ऐप हटाने और सूचनाओं का अनुभव देखें।"),
 "parents": (
  "For a parent, try the actual calling, contact search, text size, speaker audibility and grip before paying. Android offers separate font-size and display-size controls, but not every app follows every setting. A large screen can improve readability while making a phone harder to hold. Prioritize the person's own comfort, charging routine and nearby service access.",
  "माता-पिता के लिए कॉल, संपर्क खोजना, अक्षरों का आकार, स्पीकर और पकड़ खुद जाँचें। Android में फ़ॉन्ट और डिस्प्ले आकार की अलग सेटिंग हैं; सभी ऐप हर सेटिंग का पालन नहीं करते। बड़ी स्क्रीन पढ़ने में उपयोगी हो सकती है लेकिन पकड़ कठिन भी हो सकती है। उपयोगकर्ता की सुविधा, चार्जिंग आदत और सेवा केंद्र देखें।"),
 "student": (
  "For study, list the required learning apps, video calls, document scans and offline files. Confirm storage for those files, physical RAM for multitasking and a charging plan for the school or college day. A gaming preference should be considered after these essentials. Check repair cost and update support rather than treating extra virtual RAM as a study benefit.",
  "पढ़ाई के लिए जरूरी ऐप, वीडियो कॉल, दस्तावेज स्कैन और ऑफलाइन फाइलों की सूची बनाएं। उनके लिए स्टोरेज, मल्टीटास्किंग की भौतिक RAM और दिनभर की चार्जिंग व्यवस्था देखें। गेमिंग को इन आवश्यकताओं के बाद रखें। अतिरिक्त वर्चुअल RAM के बजाय मरम्मत खर्च और अपडेट समर्थन जाँचें।"),
 "office": (
  "For office use, verify your work-profile or company-device policy, required authentication apps, call quality and document handling. Security support and repair turnaround can matter more than peak gaming speed. Test the keyboard, conferencing app and network where you work; a specification sheet cannot certify call quality or weak-signal reliability at your location.",
  "कार्यालय के लिए कंपनी की डिवाइस नीति, work profile, जरूरी प्रमाणन ऐप, कॉल और दस्तावेज उपयोग जाँचें। सुरक्षा अपडेट और मरम्मत का समय पीक गेमिंग गति से अधिक महत्वपूर्ण हो सकते हैं। अपने कार्यस्थल पर कीबोर्ड, मीटिंग ऐप और नेटवर्क जाँचें; स्पेसिफिकेशन से स्थानीय कॉल गुणवत्ता सिद्ध नहीं होती।"),
 "build": (
  "Treat an IP rating as a defined ingress-protection claim under stated conditions, not a drop-proof or long-term-reliability certificate. Materials, grip, repairability and warranty exclusions need separate checks. Do not turn a manufacturer's durability demonstration into an independent ownership failure rate.",
  "IP रेटिंग को बताई परिस्थितियों में धूल-पानी सुरक्षा का दावा समझें; यह गिरने से सुरक्षा या दीर्घकालिक विश्वसनीयता का प्रमाणपत्र नहीं है। सामग्री, पकड़, मरम्मत और वारंटी अपवाद अलग जाँचें। निर्माता के प्रदर्शन को वास्तविक उपयोग की विफलता दर न मानें।"),
 "charging": (
  "The maximum advertised wattage is not the charging speed throughout a full cycle. Check the supported charging protocol, included adapter and cable, then compare measured 0–50% or 0–100% times under the same conditions. A third-party charger may use a different rate even when its wattage label is higher.",
  "अधिकतम घोषित वॉट पूरे चार्जिंग चक्र की स्थिर गति नहीं है। समर्थित प्रोटोकॉल, बॉक्स के चार्जर और केबल देखें, फिर समान परिस्थितियों में 0–50% या 0–100% का मापा समय मिलाएँ। अधिक वॉट वाला दूसरा चार्जर भी अलग गति दे सकता है।"),
 "connectivity": (
  "A 5G label does not guarantee coverage or speed at your address. Verify the exact India model, supported bands, operator compatibility and SIM behaviour. Keep 4G and 5G phones with similar names separate. Do not infer network capability from a related model or a retailer search headline.",
  "5G लिखे होने से आपके पते पर कवरेज या गति की गारंटी नहीं होती। सटीक भारतीय मॉडल, बैंड, ऑपरेटर और SIM व्यवहार जाँचें। मिलते-जुलते नाम वाले 4G और 5G फोन अलग रखें। दूसरे मॉडल या खोज शीर्षक से नेटवर्क क्षमता न मानें।"),
 "budget": (
  "Use the amount as a strict spending constraint, then choose camera, battery, gaming or software as your priority. Below a cap includes cheaper documented variants. Keep bank-card, exchange and membership conditions separate from an unconditional payable price. A saved reference is useful for research but does not establish today's stock, delivery or cheapest retailer.",
  "राशि को खर्च की सीमा मानें और कैमरा, बैटरी, गेमिंग या सॉफ्टवेयर की प्राथमिकता चुनें। सीमा के नीचे सस्ते दस्तावेज़ित वेरिएंट भी आते हैं। बैंक कार्ड, एक्सचेंज और सदस्यता की शर्तें सामान्य भुगतान राशि से अलग रखें। पुराना मूल्य-संदर्भ आज का स्टॉक, डिलीवरी या सबसे सस्ता विक्रेता सिद्ध नहीं करता।"),
 "comparison": (
  "Name both exact models and memory variants before comparing. Keep the reference phone separate from alternatives that pass the requested budget; the reference itself need not be affordable. Compare model-specific manufacturer fields side by side. Camera points, battery tests and FPS from incompatible protocols cannot be combined into a defensible overall winner.",
  "तुलना से पहले दोनों सटीक मॉडल और RAM/स्टोरेज बताएं। मूल फोन को बजट में आने वाले विकल्पों से अलग रखें; मूल फोन का बजट में होना जरूरी नहीं है। निर्माता के मॉडल-विशिष्ट तथ्य मिलाएँ। अलग परीक्षण पद्धति के कैमरा, बैटरी और FPS को जोड़कर समग्र विजेता तय नहीं किया जा सकता।"),
}

SOURCE_NOTES = [
 ("Samsung India A36 — memory, OIS and update policy", "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a36-5g-awesome-black-256gb-sm-a366ezkkins/"),
 ("vivo India T4x — LCD, memory and typical battery", "https://www.vivo.com/in/products/param/t4x-5g"),
 ("Nothing India Phone (3a) — camera and regional model", "https://in.nothing.tech/products/phone-3a"),
 ("Xiaomi FAQ — POCO X7 Pro India/global battery distinction", "https://www.mi.com/pk/support/faq/details/KA-522489/"),
 ("Android accessibility — font and display size", "https://support.google.com/accessibility/android/answer/11183305?hl=en-IN"),
]

TARGET_5G_25000 = "5g mobile under 25000"
TARGET_5G_30000 = "5g mobile under 30000"
CAMERA_30K_EN = "camera sabse acha under 30k"
CAMERA_40K_EN = "best camera phone under 40000"
CAMERA_20K_EN = "camera mast hona chahiye 20k tak"
OIS_30K_EN = "ois camera phone under 30000"
CHARGING_20K_EN = "fast charging phone under 20000"
CHARGING_30K_EN = "fast charging phone under 30000"
BATTERY_20K_EN = "6000mah battery phone under 20000"
BATTERY_30K_EN = "7000mah battery phone under 30000"
BATTERY_CAPACITY_EN = {BATTERY_20K_EN, BATTERY_30K_EN}
CHARGING_30K_SOURCES = {
    "oppo|reno12": (80, "https://www.oppo.com/in/smartphones/series-reno/reno12/"),
    "nothing|phone 3a": (50, "https://in.nothing.tech/products/phone-3a"),
}
CAMERA_30K_EN_OIS = {
    "lava|agni 4": "https://www.lavamobiles.com/smartphones/agni-4",
    "oppo|k13 turbo": "https://www.oppo.com/in/smartphones/series-k/k13-turbo/",
    "oppo|k13 turbo 5g": "https://www.oppo.com/in/smartphones/series-k/k13-turbo/",
    "nothing|phone 2a": "https://checkout.nothing.tech/pages/phone-2a",
    "nothing|phone 3a": "https://in.nothing.tech/products/phone-3a",
    "redmi|redmi note 15 5g": "https://www.mi.com/in/product/redmi-note-15-5g/",
    "xiaomi redmi|redmi note 15": "https://www.mi.com/in/product/redmi-note-15-5g/",
}

CAMERA_40K_EXTRA_OIS = {
    "google|pixel 7a": "https://support.google.com/pixelphone/answer/7158570?hl=en-IN",
    "oneplus|12r": "https://www.oneplus.in/12r/specs",
}

CAMERA_30K_NO_OIS = {
    "samsung|galaxy a06 5g": "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-green-128gb-sm-a066blghins/",
    "samsung|galaxy a06 5g light": "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-gray-64gb-sm-a066bzadins/",
}
CAMERA_30K_MOBILE_STYLE = """<style>
@media(max-width:700px){
.camera-30k #main,.camera-30k #answer-compare{min-width:0;max-width:100%;overflow-wrap:anywhere}
.camera-30k .answer-rail{grid-template-columns:minmax(0,1fr)}
.camera-30k #answer-compare .answer-glance{table-layout:fixed;width:100%;min-width:0}
.camera-30k #answer-compare .answer-glance :is(th,td){padding:.5rem .3rem;min-width:0;white-space:normal;overflow-wrap:anywhere}
.camera-30k #answer-compare .answer-glance th:first-child{width:38%}
.camera-30k #answer-compare .answer-glance thead th:nth-child(2){width:24%}
.camera-30k #answer-compare .answer-glance thead th:nth-child(n+3){width:19%}
}
.camera-30k #camera-more summary{cursor:pointer;font-weight:700;padding:.6rem 0}
</style>"""


def _camera_30k_en_cell(metric, value, hi=False):
    if metric == "ois":
        return {"YES": "Yes", "NO": "No"}.get(str(value).strip().upper(), "Not confirmed")
    return fmt(metric, value, hi) if value is not None else "Not confirmed"


def _camera_30k_en_rows(rows, focus, cap, extra_ois=None):
    # Later exact-variant prices supersede the older observation. Apply only
    # for this English presentation; keep the historical evidence untouched.
    current = []
    for card in rows:
        if card.get("_above_cap") and card["_above_cap"] >= cap:
            continue
        key = card.get("model_key")
        yes_source = (extra_ois or {}).get(key) or CAMERA_30K_EN_OIS.get(key)
        source = yes_source or CAMERA_30K_NO_OIS.get(key)
        if source and spec(card, "ois") is None:
            field = {"value": "YES" if yes_source else "NO", "label": "OIS", "source_url": source,
                     "checked_at": "2026-12-16", "applicability": "MODEL_SHARED",
                     "evidence_status": "WORKBOOK_MANUFACTURER_REVIEW"}
            card = dict(card, specifications={**(card.get("specifications") or {}), "ois": field})
        current.append(card)
    from python.phone_research_pages import clean_title
    unique = {}
    for card in sort_rows(current, focus["sort"], spec, model_title):
        unique.setdefault(clean_title(display_model_title(card)).casefold(), card)
    return list(unique.values())

def _confirmed_ois_en(g, cards, focus, cap):
    pool = clean_target_rows(candidates(dict(g, cap=cap, must=[x for x in g["must"] if x != "ois"]), cards))
    # This discovery alias points to the same Moonlight Silver retailer observation.
    pool = [c for c in pool if c.get("model_key") != "samsung|galaxy m17 5g mobile sapphire"]
    rows = _camera_30k_en_rows(pool, focus, cap)
    return [c for c in rows if _camera_30k_en_cell("ois", metric_value(c, "ois", spec)) == "Yes"]


def _charging_30k_en_rows(rows, focus, cap):
    from python.phone_research_pages import clean_title
    unique = {}
    for card in rows:
        key = card.get("model_key")
        if key == "samsung|galaxy m17 5g mobile sapphire" or (card.get("_above_cap") or 0) >= cap:
            continue
        rating = CHARGING_30K_SOURCES.get(key)
        if rating and spec(card, "wired_charging_max_w") is None:
            watts, source = rating
            field = {"value": watts, "label": "Wired charging", "source_url": source,
                     "checked_at": "2026-12-17", "applicability": "MODEL_SHARED",
                     "evidence_status": "WORKBOOK_MANUFACTURER_REVIEW"}
            card = dict(card, specifications={**(card.get("specifications") or {}), "wired_charging_max_w": field})
        unique.setdefault(clean_title(display_model_title(card)).casefold(), card)
    return sort_rows(list(unique.values()), focus["sort"], spec, model_title)


def _charging_65w(card):
    return (number(metric_value(card, "charging", spec)) or 0) >= 65


TARGET_5G_20000 = "5g mobile under 20000"


def display_model_title(card):
    """Turn a few raw discovery labels into names a shopper can understand."""
    name = model_title(card)
    replacements = {
        "Samsung Galaxy A06 5G Light": "Samsung Galaxy A06 5G",
        "Galaxy A06 5G Light": "Samsung Galaxy A06 5G",
        "Samsung Galaxy M17 5G Mobile Moonlight": "Samsung Galaxy M17 5G",
        "Galaxy M17 5G Mobile Moonlight": "Samsung Galaxy M17 5G",
        "realme NARZO 100x 5G Midnight": "realme NARZO 100x 5G",
        "realme narzo 100 Lite 5G Frost": "realme narzo 100 Lite 5G",
        "realme narzo 100 Lite 5G Thunder": "realme narzo 100 Lite 5G",
        "Samsung Galaxy F06 5G Bahama": "Samsung Galaxy F06 5G",
        "realme P4R 5G Smartphone": "realme P4R 5G",
    }
    return replacements.get(name, name)


def budget_5g_rows(rows):
    models={}
    for c in sorted(clean_target_rows(rows), key=lambda c: -c["research_budget_reference"]["reference_price_inr"]):
        key=re.sub(r" 5g$", "", display_model_title(c).casefold())
        # The 13 Dec retailer recheck in the 30k guide supersedes this saved price.
        ref=c["research_budget_reference"]
        if key.endswith("galaxy f70 pro") and ref["reference_price_inr"] == 24999:
            continue
        if c["model_key"] in SOLD_OUT:
            continue
        models.setdefault(key,_latest_observation(c))
    return sorted(models.values(), key=lambda c: -c["research_budget_reference"]["reference_price_inr"])


def _latest_observation(card):
    """Use the newest exact listing on file so one phone shows one price site-wide."""
    from python.assistant_knowledge import _store_checks
    from python.fiveg_30000_evidence import FLIPKART, OBSERVED, newest
    from python.phone_public_price_checks import CATALOGUE_CHECKS, checked_on
    ref, key = card.get("research_budget_reference") or {}, card.get("model_key")
    later = None
    if key in OBSERVED:
        price, ram, storage, _, url, seen = newest(key)
        later = price, ram, storage, seen, url
    elif key in CATALOGUE_CHECKS:
        price, ram, storage, _, pid = CATALOGUE_CHECKS[key]
        later = price, ram, storage, checked_on(key), f"https://www.flipkart.com/-/p/-?pid={pid}"
    elif (saved := (kept := _store_checks()).get(key) or kept.get(f"{key} 5g")) and saved[1] == "Flipkart":
        later = saved[0], ref.get("ram_gb"), ref.get("storage_gb"), saved[2], ref.get("source_url")
    have = (re.search(r"\d{4}-\d{2}-\d{2}", str(ref.get("checked_at") or "")) or [""])[0]
    if later and later[3] > have:
        return dict(card, research_budget_reference=dict(ref, reference_price_inr=later[0], ram_gb=later[1], storage_gb=later[2],
                    checked_at=f"IST {later[3]} 00:00:00", retailer="Flipkart", source_url=later[4]))
    seen = OBSERVED.get(card.get("model_key"))
    if not seen or have >= "2026-12-13" or (seen[1], seen[2]) != (ref.get("ram_gb"), ref.get("storage_gb")):
        return card
    newer = dict(ref, reference_price_inr=seen[0], checked_at="IST 2026-12-13 00:00:00",
                 retailer="Flipkart", source_url=FLIPKART + seen[4])
    return dict(card, research_budget_reference=newer)


def clean_target_rows(rows):
    """Remove duplicate discovery rows after shopper-facing name cleanup."""
    kept = {}
    for card in rows:
        key = display_model_title(card).casefold()
        current = kept.get(key)
        if current is None:
            kept[key] = card
            continue
        old_chip = str(metric_value(current, "chip", spec) or "")
        new_chip = str(metric_value(card, "chip", spec) or "")
        old_raw = bool(re.search(r"ghz", old_chip, re.I) and not re.search(r"snapdragon|exynos|dimensity|helio|bionic|tensor|mediatek|unisoc", old_chip, re.I))
        new_raw = bool(re.search(r"ghz", new_chip, re.I) and not re.search(r"snapdragon|exynos|dimensity|helio|bionic|tensor|mediatek|unisoc", new_chip, re.I))
        if old_raw and not new_raw:
            kept[key] = card
    return list(kept.values())

HUB_TOPICS = {
    "use": ("Phones for a person or a use", "किसी व्यक्ति या काम के लिए फोन"),
    "camera": ("Camera, battery and charging", "कैमरा, बैटरी और चार्जिंग"),
    "gaming": ("Gaming and performance", "गेमिंग और परफ़ॉर्मेंस"),
    "brand": ("Brand preferences", "ब्रांड की पसंद"),
    "compare": ("Comparisons", "तुलना"),
    "other": ("Display, 5G and other features", "डिस्प्ले, 5G और दूसरी सुविधाएँ"),
}


def hub_topic(question: str) -> str:
    q = question.lower()
    if " vs " in q:
        return "compare"
    if any(w in q for w in ("samsung", "oneplus", "redmi")):
        return "brand"
    if any(w in q for w in ("gaming", "bgmi", "processor")):
        return "gaming"
    if any(w in q for w in ("student", "office", "parents", "college", "simple", "compact", "daily", "bachon")):
        return "use"
    if any(w in q for w in ("camera", "battery", "charging", "ois")):
        return "camera"
    return "other"

def esc(value):
    return html.escape(str(value if value is not None else ""), quote=True)

def norm(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value or "").casefold()).strip()

def brand_key(value):
    key=norm(value)
    return {'xiaomi redmi':'redmi','google pixel':'google'}.get(key,key)

def tokens(value):
    return sorted({x.strip() for x in str(value or "").split(",") if x.strip()})

def number(value):
    return int(float(value)) if value not in (None, "") else None

def maker_url(value):
    u = urlsplit(str(value or ""))
    host = (u.hostname or "").removeprefix("www.")
    return u.scheme == "https" and any(host == h or host.endswith("."+h) for h in MAKER_HOSTS)

def historical_groups():
    with HISTORY.open(encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    if len(rows) != 334 or sum(int(r["Query Count"]) for r in rows) != 1000:
        raise ValueError("Historical coverage source must retain 334 groups / 1000 wordings")
    return [dict(id=r["Protected Group ID"], query=r["Example Query"], action=r["Intent Action"],
                 lower=number(r["Budget Min"]), cap=number(r["Budget Max"]), brands=tokens(r["Brand Filter"]),
                 must=tokens(r["Must Have"]), preferred=tokens(r["Preferred"]), avoid=tokens(r["Avoid"]),
                 target=r["Target Model"], persona=r["Persona"], qualifier=r["Extra Qualifier"],
                 query_ids=tokens(r["Query IDs"]), source="historical-canonical-20261014", reviewed=False)
            for r in rows]

def parsed_group(q, identifier):
    p = parse_query(q)
    group = dict(id=identifier, query=q, action="comparison" if p.get("compare") else "recommendation",
                lower=p.get("budget_min"), cap=p.get("budget_max"), brands=p.get("brands") or [],
                must=p.get("must_have") or [], preferred=p.get("preferred") or [], avoid=p.get("avoid") or [],
                target=p.get("exact_model") or "", persona=p.get("user_profile") or "", qualifier="",
                query_ids=[identifier], source="recovered-mobile-question", reviewed=True)
    # Editorial interpretation of recovered literal questions. This does not
    # modify the runtime parser, recommendation engine or scoring policy.
    if re.search(r"amoled",q,re.I) and not re.search(r"amoled\s+prefer|prefer\w*\s+amoled",q,re.I):
        group['must']=sorted(set(group['must']+['amoled_display']))
        group['preferred']=[x for x in group['preferred'] if x!='amoled_display']
    if re.search(r'\bois\b',q,re.I) and not re.search(r'prefer\w*\s+ois|ois\s+prefer',q,re.I):
        group['must']=sorted(set(group['must']+['ois']))
        group['preferred']=[x for x in group['preferred'] if x!='ois']
    # Water protection is matched only on the maker-stated IP rating.
    if re.search(r'\bip68\b',q,re.I):
        group['must']=sorted(set(group['must']+['ip68']))
    elif norm(q) in {'paani se bachne wala phone under 30000','bachon wale ghar ke liye mazboot phone under 25000'}:
        group['must']=sorted(set(group['must']+['ip64_plus']))
    if norm(q)=='galaxy a36 8gb 256gb':group['target']='galaxy a36 5g'
    pair_questions={
        'samsung m36 vs nothing phone 3a':['samsung|galaxy m36 5g','nothing|phone 3a'],
        'galaxy a36 vs galaxy a56':['samsung|galaxy a36 5g','samsung|galaxy a56 5g'],
    }
    group['pair']=pair_questions.get(norm(q),[])
    return group

def signature(g):
    fields = {k:g[k] for k in ("action", "lower", "cap", "brands", "must", "preferred", "avoid", "target", "persona", "qualifier")}
    fields['pair']=g.get('pair',[])
    for k in ("brands", "must", "preferred", "avoid"):
        fields[k] = sorted(norm(x) for x in fields[k])
    return json.dumps(fields, sort_keys=True)

def load_groups():
    groups = historical_groups()
    rows = json.loads((ROOT/"data/mobile_query_benchmark_phase3.json").read_text(encoding="utf-8"))
    rows += [{"id":"S"+r["id"], "q":r["query"]} for r in json.loads((ROOT/"data/mobile_search_benchmark.json").read_text(encoding="utf-8"))]
    rows += [{"id":f"MEM{i:03}", "q":q} for i,q in enumerate(MEMORY_QUERIES,1)]
    by_signature = {signature(g):g for g in groups}
    for r in rows:
        g = parsed_group(r["q"], r["id"])
        key = signature(g)
        if key in by_signature:
            existing = by_signature[key]
            existing.setdefault("aliases",[]).append(g["query"])
            existing["query_ids"] += g["query_ids"]
            existing["reviewed"] = True
        else:
            groups.append(g)
            by_signature[key]=g
    for g in groups:
        g["slug"] = re.sub(r"[^a-z0-9]+", "-", g["query"].lower()).strip("-")[:100] or g["id"].lower()
    seen = set()
    for g in groups:
        if g["slug"] in seen:
            g["slug"] += "-"+g["id"].lower()
        seen.add(g["slug"])
    return groups

def spec(card, *keys):
    for key in keys:
        item=(card.get("specifications") or {}).get(key)
        if item and maker_url(item.get("source_url")):
            return item.get("value")
    return None

def documented(card):
    return len([(k,v) for k,v in accepted_specs(card) if maker_url(v.get("source_url"))]) >= 8

def supported(card, ref, feature):
    f = feature.lower().replace("good_", "").replace("strong_", "")
    m=re.fullmatch(r"(\d+)gb_(ram|storage)", f)
    if m:
        return ref.get("ram_gb" if m[2]=="ram" else "storage_gb")==int(m[1])
    m=re.fullmatch(r"(\d+)mah_battery", f)
    if m:
        v=spec(card,"battery_mah_typical")
        return isinstance(v,(int,float)) and v >= int(m[1])
    if f=="ois":
        return str(spec(card,"ois")).casefold() in {"yes","true","supported"}
    if f in {"amoled_display","oled_display"}:
        return "oled" in str(spec(card,"display_type","display_type_description")).lower()
    m=re.fullmatch(r"(\d+)hz_display",f)
    if m:
        v=spec(card,"display_refresh_max_hz")
        return isinstance(v,(int,float)) and v>=int(m[1])
    if f=="5g":
        return "5g" in str(spec(card,"network_support")).lower()
    if f=="ip68":
        return bool(re.search(r"\bIP68\b",str(spec(card,"ip_rating") or ""),re.I))
    if f=="ip64_plus":
        # IP64 and above on the dust/water code the maker states (IP64 ... IP69).
        return bool(re.search(r"\bIP6[4-9]\b",str(spec(card,"ip_rating") or ""),re.I))
    if f.startswith("brand_"):
        return brand_key(card["brand"])==brand_key(f[6:])
    # A subjective preference is never admitted as a hard proven capability.
    return False

def topic(g):
    t=norm(g["query"]+" "+" ".join(g["preferred"]+g["must"]))
    if "compar" in g["action"] or " vs " in " "+t+" ": return "comparison"
    if {"ip68","ip64_plus"} & set(g["must"]): return "build"
    if g["persona"] in {"parent","parents"} or re.search(r"father|mother|parents|simple phone",t): return "parents"
    if re.search(r"student|college",t):return "student"
    if re.search(r"office",t):return "office"
    if re.search(r"battery more important|battery pe compromise|battery priority",t):return "battery"
    if re.search(r'gaming nahi|gaming nahin|not gaming',t) and 'camera' in t:return 'camera'
    if re.search(r"gaming|game|processor|bgmi",t):return "gaming"
    if re.search(r"camera|photograph|ois",t):return "camera"
    if re.search(r"battery|mah",t):return "battery"
    if re.search(r"charging",t):return "charging"
    if re.search(r"software|updates|clean ui",t):return "software"
    if re.search(r"durab|build|reliab",t):return "build"
    if re.search(r"ram|storage|8 128|12 256",t):return "memory"
    if re.search(r"display|amoled|compact|screen",t):return "display"
    if "5g" in t:return "connectivity"
    return "budget"

def hardware_key(card):
    # The existing source records use both labels for this exact POCO model.
    # Xiaomi's regional FAQ explicitly distinguishes its India battery.
    if card.get('model_key') in {'poco|x7 pro','poco|x7 pro 5g'}:
        return 'poco|x7pro'
    return (card.get('research_budget_reference') or {}).get('hardware_group_key')

def regional_records(cards):
    """Prefer an existing reviewed record for the same evidenced hardware/SKU.

    Never combine fields between records. If regional fields conflict and no
    reviewed representative exists, withhold that hardware family entirely.
    """
    families={}
    independent=[]
    for card in cards:
        ref=card.get('research_budget_reference') or {}
        key=hardware_key(card)
        if key:families.setdefault(key,[]).append(card)
        else:independent.append(card)
    for family in families.values():
        approved=[c for c in family if eligible(c)]
        if approved:
            independent.extend(approved)
            continue
        conflict=any(len({str(spec(c,key)) for c in family if spec(c,key) is not None})>1 for key in ('battery_mah_typical','display_resolution','display_inches'))
        if not conflict:independent.extend(family)
    return independent

# Dated exact-variant rechecks (13 Dec 2026, Flipkart) already published in
# curated_answer_guides but not part of the ₹30k 5G evidence table.
LATER_CHECKS = {"samsung|galaxy a36 5g": (39499, 8, 128)}


def candidates(g, cards):
    out=[]
    avoid={brand_key(x.removeprefix("brand_")) for x in g["avoid"] if x.startswith("brand_")}
    soft_brands={brand_key(x[6:]) for x in g["preferred"] if x.startswith("brand_")}
    allowed={brand_key(x) for x in g["brands"]}-avoid-soft_brands
    for c in regional_records(cards):
        if not documented(c):continue
        if brand_key(c["brand"]) in avoid:continue
        if allowed and brand_key(c["brand"]) not in allowed:continue
        ref=c.get("research_budget_reference") or {}
        if re.search(r"OUT.OF.STOCK|UNAVAILABLE|SOLD.OUT|DISCONTINUED", str(ref.get('stock_indication','')),re.I):continue
        if g.get('pair') and c['model_key'] not in g['pair']:continue
        if g["cap"] is not None:
            price=ref.get("reference_price_inr")
            if not isinstance(price,(int,float)) or not ref.get("checked_at") or ref.get("live_offer") is not False or ref.get("ranking_weight")!=0:continue
            if not price < g["cap"] or (g["lower"] is not None and price<g["lower"]):continue
            # A newer exact-variant recheck (13 Dec) may sit above this budget;
            # keep the saved row but say so next to the phone's name.
            from python.fiveg_30000_evidence import OBSERVED
            seen=OBSERVED.get(c.get("model_key")) or LATER_CHECKS.get(c.get("model_key"))
            if seen and (seen[1],seen[2])==(ref.get("ram_gb"),ref.get("storage_gb")) and seen[0]>=g["cap"]:
                c=dict(c,_above_cap=seen[0])
        if not all(supported(c,ref,f) for f in g["must"]):
            if g['cap'] is not None:continue
            # A no-budget exact-variant question may use an already frozen
            # manufacturer-verified variant. Clear the unrelated price record;
            # NEVER transfer the 8/128 price to the frozen 8/256 variant.
            variants=[v for v in c.get('_frozen_variants',[]) if all(supported(c,v,f) for f in g['must'])]
            if not variants:continue
            c=dict(c)
            c['research_budget_reference']={**variants[0], 'variant_basis':'FROZEN_VERIFIED_NO_PRICE'}
        if g["target"]:
            equal=norm(c["model"])==norm(g["target"]) or norm(model_title(c))==norm(g["target"])
            if g["action"]=="compare_against_model":
                if equal:continue
            elif not equal:continue
        out.append(c)
    # Source/research examples only, alphabetically grouped. No performance sort.
    unique={}
    for c in sorted(out,key=lambda c:model_title(c).casefold()):
        ref=c.get('research_budget_reference') or {}
        hardware=hardware_key(c) or norm(model_title(c))
        unique.setdefault((hardware,ref.get('ram_gb'),ref.get('storage_gb')),c)
    return list(unique.values())

def needs_clarification(g):
    q=g["query"].lower()
    return (g["action"]=="comparison" and not g.get("target") and not g.get('pair')) or "second phone" in q or "upgrade budget" in q

def description(g, rows, hi=False):
    if needs_clarification(g):
        return ("तुलना का सही जवाब देने के लिए दोनों सटीक मॉडल, RAM/स्टोरेज और प्राथमिकता जरूरी हैं। केवल सीरीज़ या ‘दूसरा फोन’ से निष्पक्ष विजेता तय नहीं हो सकता।" if hi else "A defensible comparison needs both exact models, memory variants and your priority. A series name or 'the second phone' is insufficient to identify a winner.")
    if g["action"]=="named_model_price_deal":
        return ("इस शोध रिकॉर्ड से आज की कीमत या सबसे सस्ता विक्रेता प्रमाणित नहीं है। नीचे निर्माता के तथ्य और स्वतंत्र विक्रेता खोज हैं; सटीक वेरिएंट, शर्तें और अंतिम कीमत वहाँ जाँचें।" if hi else "This research record does not certify today's price or a cheapest seller. The sourced facts and independent retailer searches below help check the exact variant, conditions and final payable price.")
    if g['action'] in {'named_model_camera_review','named_model_gaming_review','named_model_buy_decision'}:
        return ('इस रिकॉर्ड में निर्माता के तथ्य उपलब्ध हो सकते हैं, लेकिन नियंत्रित कैमरा/गेमिंग श्रेष्ठता या आज इसे खरीदने का निष्कर्ष प्रमाणित नहीं है। नीचे सही मॉडल के तथ्य और बाकी जाँच देखें।' if hi else 'Manufacturer facts may be documented, but this record does not certify controlled camera/gaming superiority or that buying this model today is the right decision. The exact model facts and remaining checks are shown below.')
    if g.get('pair'):
        return ('दोनों नामित मॉडल के उपलब्ध तथ्य नीचे दिए हैं। अधूरी जानकारी स्पष्ट रखी गई है; समान स्वतंत्र परीक्षण के बिना विजेता नहीं चुना गया है।' if hi else 'Available manufacturer facts for the two named models are shown below. Missing evidence remains explicit; no winner is selected without comparable independent tests.')
    if re.search(r'compact|clean ui|clean software|latest|good reviews', g['query'], re.I):
        return ('इस प्रश्न की कॉम्पैक्ट आकार, साफ सॉफ्टवेयर, नवीनतम मॉडल या अच्छे अनुभव वाली विशेष पसंद को इस रिकॉर्ड से प्रमाणित नहीं किया गया है। नीचे केवल बजट और अनिवार्य हार्डवेयर की जाँच है; इसे उस पसंद का प्रमाणित जवाब न मानें।' if hi else 'The requested compact handling, clean-software experience, latest-model status or review quality is not established by this record. The examples below only pass the budget and mandatory hardware checks; they do not certify that subjective preference.')
    if not rows:
        return ("इस सवाल की सभी अनिवार्य शर्तों के लिए हमारे दस्तावेज़ित रिकॉर्ड में पर्याप्त मेल नहीं मिला। इसका अर्थ भारत में ऐसा फोन नहीं बिकता, यह नहीं है। कोई सस्ता या दूसरे वेरिएंट का फोन चुपचाप विकल्प नहीं बनाया गया है।" if hi else "Our documented records do not establish a sufficient match for all mandatory conditions in this question. This is not proof that no such phone is sold in India. The budget, brand and exact-memory conditions have not been silently relaxed.")
    names=", ".join(model_title(c) for c in rows[:3])
    prefix=('हमारे रिकॉर्ड से यह तय नहीं होता कि कौन-सा फोन सबसे अच्छा चलता है। ' if hi else 'Our records cannot show which phone performs best. ') if re.search(r'best|achha|acha|mast|important|priority',g['query'],re.I) else ''
    return prefix+(f"हमारे रिकॉर्ड में {len(rows)} फोन नीचे की हर ज़रूरी शर्त पूरी करते हैं, जैसे {names}। यह प्रदर्शन रैंकिंग या आज के ऑफर की सूची नहीं है; अपनी प्राथमिकता नीचे दी गई जाँच से परखें।" if hi else f"{len(rows)} phones in our records meet every must-have below, including {names}. This is not a performance ranking or a list of current offers; use the checks below for your own priority.")

def constraints(g,hi):
    def readable(value):
        names={
            'amoled_display':('AMOLED display','AMOLED स्क्रीन'),
            'ois':('Optical image stabilization (OIS)','ऑप्टिकल इमेज स्थिरीकरण (OIS)'),
            'good_camera':('Camera quality preference','कैमरा गुणवत्ता की पसंद'),
            'good_battery':('Battery-life preference','बैटरी चलने की पसंद'),
            'strong_gaming_performance':('Gaming performance preference','गेमिंग प्रदर्शन की पसंद'),
            'clean_ui':('Clean software experience','साफ सॉफ्टवेयर अनुभव'),
            'easy_to_use':('Ease of use','उपयोग में आसानी'),
            'large_display':('Large display preference','बड़ी स्क्रीन की पसंद'),
            'compact_phone':('Compact handling preference','छोटे आकार और पकड़ की पसंद'),
            'good call quality':('Good call quality','अच्छी कॉल क्वालिटी'),
            'good_call_quality':('Good call quality','अच्छी कॉल क्वालिटी'),
            'parent':('Parent','माता-पिता'),
            'ip68':('IP68 stated by the maker','निर्माता का बताया IP68'),
            'ip64_plus':('IP64 or higher stated by the maker','निर्माता का बताया IP64 या उससे ऊपर'),
        }
        if value in names:return names[value][int(hi)]
        m=re.fullmatch(r'(\d+)mah_battery',value)
        if m:return f'{m[1]} mAh '+('या बड़ी बैटरी' if hi else 'or bigger battery')
        m=re.fullmatch(r'(\d+)gb_(ram|storage)',value)
        if m:return f'{m[1]} GB '+(('भौतिक RAM' if hi else 'physical RAM') if m[2]=='ram' else ('अंदरूनी स्टोरेज' if hi else 'internal storage'))
        if value.startswith('brand_'):return {'oneplus':'OnePlus','iqoo':'iQOO','poco':'POCO','cmf':'CMF','hmd':'HMD'}.get(value[6:].casefold(),value[6:].title())
        tokens={'5g':('5G','5G'),'120hz_display':('120Hz display','120Hz डिस्प्ले'),'120hz display':('120Hz display','120Hz डिस्प्ले'),
                'gamer':('Gaming','गेमिंग'),'professional':('Office work','ऑफिस का काम'),'student':('Student','स्टूडेंट'),
                'value_for_money':('Value for money','पैसा वसूल'),'value for money':('Value for money','पैसा वसूल'),
                'camera':('Camera','कैमरा'),'compact':('Compact size','छोटा आकार'),'daily use':('Daily use','रोज़ का इस्तेमाल'),
                'parents':('Parents','माता-पिता'),'college':('College','कॉलेज'),'fast charging':('Fast charging','फ़ास्ट चार्जिंग'),
                'software support':('Software support','सॉफ़्टवेयर सपोर्ट')}
        if value.casefold().replace('_',' ') in tokens:return tokens[value.casefold().replace('_',' ')][int(hi)]
        if value.casefold() in ('oneplus','iqoo','poco'):return {'oneplus':'OnePlus','iqoo':'iQOO','poco':'POCO'}[value.casefold()]
        if '|' in value:return ' '.join(w.upper() if any(ch.isdigit() for ch in w) else w.capitalize() for w in value.replace('|',' ').split())
        return value.replace('_',' ').replace('|',' / ')
    fields=[]
    if g["cap"] is not None:fields.append(("अधिकतम बजट" if hi else "Budget limit",(f'₹{g["cap"]:,} से कम' if hi else f'Below ₹{g["cap"]:,}')))
    if g["lower"] is not None:fields.append(("न्यूनतम बजट" if hi else "Lowest price considered",f'₹{g["lower"]:,}'))
    for key,en,hn in [("brands","Brand scope (subject to preferences/exclusions)","ब्रांड दायरा"),("must","Mandatory requirements","अनिवार्य शर्तें"),("preferred","Preferences; not proven superiority","पसंद; श्रेष्ठता प्रमाणित नहीं"),("avoid","Not wanted","ये नहीं चाहिए"),("target","Reference model","मूल मॉडल"),("persona","Use case","उपयोग"),("qualifier","Additional question","अतिरिक्त जरूरत")]:
        value=g[key]
        if key=="brands" and value and g.get("avoid") and {brand_key(x) for x in (value if isinstance(value,list) else [value])}<={brand_key(x.removeprefix("brand_")) for x in (g["avoid"] if isinstance(g["avoid"],list) else [g["avoid"]])}:
            continue
        if value:fields.append((hn if hi else en, ", ".join(readable(x) for x in value) if isinstance(value,list) else readable(value)))
    if g.get('pair'):fields.append(('तुलना के मॉडल' if hi else 'Explicit comparison models',', '.join(readable(x) for x in g['pair'])))
    return '<dl>'+''.join(f'<dt>{esc(k)}</dt><dd>{esc(v)}</dd>' for k,v in fields)+'</dl>'

_PUBLIC_ROOT=None

def phone_page(card,hi=False):
    """Internal research page for this model, only if it was published."""
    if _PUBLIC_ROOT is None:return None
    path=('/hi' if hi else '')+'/phones/'+slug_for(card)+'/'
    return path if (_PUBLIC_ROOT/path.lstrip('/')/'index.html').is_file() else None

def research_search_page(card):
    """Safe internal fallback when a standalone phone page is not published."""
    return '/?'+urlencode({'q': model_title(card)})+'#mobileResearchSearch'

def model_card(card,hi=False,focus_cols=(),band=False,*,spec_destination=None):
    ref=card.get("research_budget_reference") or {}
    fields=[(k,v) for k,v in display_specs(accepted_specs(card)) if maker_url(v.get("source_url"))]
    base=("chipset","display_type","display_inches","display_refresh_max_hz","rear_main_mp","ois","battery_mah_typical","wired_charging_max_w","os_upgrade_generations","security_support_years","network_support","ip_rating")
    first=tuple(METRICS[c][0] for c in focus_cols if c in METRICS)
    order={k:i for i,k in enumerate(first+tuple(k for k in base if k not in first))}
    fields.sort(key=lambda kv:order.get(kv[0],100))
    if focus_cols:fields=fields[:8]
    shown_fields=fields[:10]
    # Two columns only. The old third column repeated "Manufacturer source" on
    # every row, which read as noise; the sources are collected once below.
    cells=''.join(f'<tr><th scope="row">{esc(specification_label(k,v,hindi=hi))}</th><td>{esc(hindi_specification_value(specification_value(k,v)) if hi else specification_value(k,v))}</td></tr>' for k,v in shown_fields)
    source_urls=[]
    for _,v in shown_fields:
        u=v.get("source_url")
        if u and u not in source_urls:source_urls.append(u)
    def _host(u):
        h=urlsplit(u).hostname or u
        return h[4:] if h.startswith("www.") else h
    source_line=''
    if source_urls:
        links_html=" · ".join(f'<a href="{esc(u)}" rel="noopener noreferrer" target="_blank">{esc(_host(u))}</a>' for u in source_urls[:3])
        source_line=('<p class="answer-sources">'+("हर मान निर्माता के पेज से: " if hi else "Every value from the maker's page: ")+links_html+'</p>')
    memory=(f'{ref["ram_gb"]} GB RAM / {ref["storage_gb"]} GB '+('स्टोरेज' if hi else 'storage') if ref.get("ram_gb") and ref.get("storage_gb") else ("वेरिएंट का बजट प्रमाण उपलब्ध नहीं" if hi else "No exact-memory budget reference"))
    links=[]
    for item in card.get("retailer_search_links") or []:
        url=amazon_link(str(item.get("url") or ""))
        if urlsplit(url).hostname not in {"www.amazon.in","www.flipkart.com","www.croma.com"}:continue
        label=(("Croma की श्रेणी देखें" if hi else "Browse Croma category") if item["retailer"]=="Croma" and "/search" not in url else (item["retailer"]+" पर खोजें" if hi else "Search "+item["retailer"]))
        links.append(f'<a href="{esc(url)}" rel="sponsored nofollow noopener noreferrer" target="_blank">{esc(label)}</a>')
    dates=sorted({str(v.get("checked_at") or v.get("checked_date") or "") for _,v in fields if v.get("checked_at") or v.get("checked_date")})
    dates_text=", ".join(readable_check_date(d) for d in dates) or (readable_check_date(card["research_checked_at"]) if card.get("research_checked_at") else ("दर्ज नहीं" if hi else "Not recorded"))
    ref_checked=readable_check_date(ref["checked_at"]) if ref.get("checked_at") else ("उपलब्ध नहीं" if hi else "Not available")
    ref_link=(f'<a href="{esc(amazon_link(ref["source_url"]))}" rel="sponsored nofollow noopener noreferrer" target="_blank">{"तारीख़ वाला पुराना विक्रेता प्रमाण (आज का ऑफर नहीं)" if hi else "Dated retailer evidence (not a current offer)"}</a>' if str(ref.get('source_url','')).startswith('https://') else '')
    # The workbook reference is intentionally not presented as today's price.
    # Give the shopper an exact-variant, server-side live check instead. The
    # paid key remains on Render; the static Pages site only sends the model
    # identity and requested RAM/storage to that bounded endpoint.
    live_attrs = (
        f' data-live-price-check="{esc(card.get("model_key") or "")}"'
        f' data-live-price-ram="{esc(ref.get("ram_gb") or "")}"'
        f' data-live-price-storage="{esc(ref.get("storage_gb") or "")}"'
        if card.get("model_key") and ref.get("ram_gb") and ref.get("storage_gb") else ""
    )
    live_panel = (
        '<section class="answer-live-price" aria-labelledby="live-price-heading-' +
        esc(re.sub(r"[^a-zA-Z0-9-]+", "-", str(card.get("model_key") or "phone"))) + '">' +
        '<h4 id="live-price-heading-' + esc(re.sub(r"[^a-zA-Z0-9-]+", "-", str(card.get("model_key") or "phone"))) + '">' +
        ("वर्तमान कीमत जाँच" if hi else "Current price check") + '</h4>' +
        '<p>' + ("इसी RAM/स्टोरेज वेरिएंट की आज की विक्रेता कीमत जाँचें। पुरानी रिसर्च कीमत को आज की कीमत नहीं माना गया है।" if hi else "Checks today's retailer price for this exact RAM/storage variant. The dated research price is not treated as current.") + '</p>' +
        '<button type="button" class="live-price-button"' + live_attrs + '>' +
        ("अभी कीमत जाँचें" if hi else "Check current price now") + '</button>' +
        '<div class="answer-live-price-result" data-live-price-result role="status" aria-live="polite"></div>' +
        '</section>'
    )
    from python.spec_sheet import render as render_spec_sheet
    sheet_entries=[{"key":k,"label":specification_label(k,v,hindi=hi),
                    "value":(hindi_specification_value(specification_value(k,v)) if hi else specification_value(k,v)),
                    "source":v.get("source_url"),"source_label":_host(str(v.get("source_url") or ""))} for k,v in fields]
    sheet=render_spec_sheet(sheet_entries,hi,
        sources_heading=("निर्माता स्रोत" if hi else "Maker sources"),
        sources_note=esc("निर्माता स्रोत से जुड़े मॉडल तथ्य; भारत का सटीक वेरिएंट अभी पक्का करना है।" if hi else "Manufacturer-linked model facts; exact India SKU still requires confirmation."))
    page=phone_page(card,hi)
    heading=f'<a href="{esc(spec_destination or page or research_search_page(card))}">{esc(display_model_title(card))}</a>'
    colour=model_title(card).removeprefix(display_model_title(card)).strip()
    if not band and colour in {"Midnight","Frost","Thunder","Light","Bahama","Mobile Moonlight"}:
        memory += (" · रंग का लेबल " if hi else " · Colour label ") + esc(colour)
    if band:
        name=display_model_title(card)
        heading=f'<a href="{esc(page or research_search_page(card))}">{esc(name)}</a>'
        memory += (" · दर्ज कीमत " if hi else " · Reference price ") + f'₹{ref["reference_price_inr"]:,.0f}'
        suffix=model_title(card).removeprefix(name).strip()
        if suffix in {"Midnight","Frost","Thunder","Light","Bahama","Mobile Moonlight"}:
            memory += (" · रंग का लेबल " if hi else " · Colour label ") + esc(suffix)
        label="निर्माता की आधिकारिक जानकारी" if hi else "Official manufacturer specs"
        sources=" · ".join(f'<a href="{esc(u)}">{label if i==0 else esc(_host(u))} ↗</a>' for i,u in enumerate(source_urls))
        sheet=f'<div class="table-wrap"><table><tbody>{cells}</tbody></table></div><p class="answer-sources">{sources}</p>'
    more=f'<p><a href="{page}">{"इस फोन की पूरी स्पेसिफिकेशन और स्रोत देखें →" if hi else "See full specifications and sources for this phone →"}</a></p>' if page else ''
    return (f'<article class="answer-model"><h3>{heading}</h3><p>{esc(memory)}</p>'
            f'<p>{"बजट प्रमाण जाँच" if hi else "Budget evidence checked"}: {esc(ref_checked)}. '
            f'{"स्पेक रिकॉर्ड जाँच" if hi else "Saved specification checks"}: {esc(dates_text)}. {ref_link}</p>'
            + sheet
            + more + live_panel + '<p class="retail">'+" · ".join(links)+'</p>'
            + ('' if focus_cols else '<p>'+("ये खोज/ब्राउज़ लिंक हैं, सटीक ऑफर नहीं। स्टोर की खोज में दूसरे मॉडल भी दिख सकते हैं। कीमत, मेमोरी, स्टॉक और डिलीवरी विक्रेता पर जाँचें।" if hi else "Search/browse destinations, not verified exact offers. A store search can also list other models. Confirm memory, price, stock and delivery at the retailer.")+'</p>')+'</article>')

def route(g,hi=False):
    return (HI if hi else EN)+g["slug"]+"/"

def save(dest,path,text):
    target=dest/path.lstrip('/')/'index.html'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(text,encoding="utf-8")

def meta_description(title, rows, hi=False):
    """Page-specific search snippet built from the answer itself (kept within 160 characters)."""
    rows=_within_budget(rows)
    head=title.split(": ")[0]
    tail=" स्पेक्स निर्माता स्रोत से, रैंकिंग नहीं।" if hi else " Maker-sourced specs, not a ranking."
    if len(rows)<=2 and re.search(r" vs | बनाम ",head):
        options=[f"{head}: प्रोसेसर, कैमरा, चार्जिंग और अपडेट की तुलना, कंपनी के स्पेक्स के साथ।" if hi
                 else f"{head}: processor, camera, charging and updates side by side, from maker specs."]
    else:
        options=[]
        for count in (2,1):
            names=(" और " if hi else " and ").join(display_model_title(c) for c in _lead_rows(rows)[:count])
            if len(rows)<=2:
                core=f"{head}: {names} दोनों हर ज़रूरी शर्त पूरी करते हैं।" if hi else f"{head}: {names} both meet every must-have."
                options+=[core+tail,core]
                break
            core=f"{head}: {len(rows)} फोन मिले, जैसे {names}।" if hi else f"{head}: {len(rows)} phones match, including {names}."
            options+=[core+tail,core]
    return next((o for o in options if len(o)<=160),options[-1])

def document(title,body,path,hi,indexed,canonical=None,description=None,reviewed=REVIEWED,collection=None):
    other=path.removeprefix('/hi') if hi else '/hi'+path
    canon=SITE+(canonical or path)
    robots="index,follow,max-image-preview:large" if indexed else "noindex,follow"
    lang="hi-IN" if hi else "en-IN"
    crumb_home="होम" if hi else "Home"
    crumb_answers="मोबाइल सवाल" if hi else "Phone questions"
    crumb_current=title
    schema={"@context":"https://schema.org","@type":"WebPage","name":title,"url":canon,"inLanguage":lang,"dateModified":reviewed,"isPartOf":{"@type":"WebSite","name":"Coupon World","url":SITE+"/"}}
    breadcrumb={"@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":crumb_home,"item":SITE+"/"},
        {"@type":"ListItem","position":2,"name":crumb_answers,"item":SITE+(HI if hi else EN)},
        {"@type":"ListItem","position":3,"name":crumb_current,"item":canon},
    ]}
    article={"@type":"Article","headline":title,"url":canon,"dateModified":reviewed,"author":{"@type":"Organization","name":"Coupon World"},"publisher":{"@type":"Organization","name":"Coupon World"},"mainEntityOfPage":canon}
    graph={"@context":"https://schema.org","@graph":[schema,article,breadcrumb]}
    if collection:  # a directory of answers is a collection, not an article
        schema.update({"@type":"CollectionPage","mainEntity":{"@type":"ItemList","numberOfItems":len(collection),
                       "itemListElement":[{"@type":"ListItem","position":n,"url":SITE+url} for n,url in enumerate(collection,1)]}})
        graph["@graph"]=[schema,breadcrumb]
    breadcrumb_html=f'<nav class="answer-breadcrumbs" aria-label="Breadcrumb"><a href="/">{esc(crumb_home)}</a> <span aria-hidden="true">›</span> <a href="{HI if hi else EN}">{esc(crumb_answers)}</a> <span aria-hidden="true">›</span> <span>{esc(crumb_current)}</span></nav>'
    camera_mobile = not hi and path in {"/answers/camera-sabse-acha-under-30k/",
                                        "/answers/camera-mast-hona-chahiye-20k-tak/",
                                        "/answers/best-camera-phone-under-40000/",
                                        "/answers/ois-camera-phone-under-30000/",
                                        "/answers/fast-charging-phone-under-30000/",
                                        "/answers/fast-charging-phone-under-20000/"}
    page_css = CAMERA_30K_MOBILE_STYLE if camera_mobile else ""
    if not hi and path == "/answers/fast-charging-phone-under-30000/":
        page_css = page_css.replace("#camera-more summary", "#charging-more summary")
    page_body = '<body class="camera-30k">' if camera_mobile else "<body>"
    related_label="इस जवाब से जुड़े पेज" if hi else "Related Coupon World pages"
    related=(f'<aside class="answer-related" aria-labelledby="related-heading"><h2 id="related-heading">{related_label}</h2><ul>'
             f'<li><a href="{HI if hi else EN}">{"सभी मोबाइल सवाल" if hi else "All phone questions"}</a></li>'
             f'<li><a href="/phones/">{"स्रोत-आधारित मोबाइल स्पेसिफिकेशन" if hi else "Source-linked phone specifications"}</a></li>'
             f'<li><a href="/compare/">{"मोबाइल तुलना" if hi else "Phone comparisons"}</a></li>'
             f'<li><a href="/guides/">{"खरीद गाइड" if hi else "Buying guides"}</a></li></ul></aside>')
    if path == "/hi/answers/5g-mobile-under-30000/":
        related = ('<aside class="answer-related" aria-labelledby="related-heading">'
                   '<h2 id="related-heading">आप ये भी देख सकते हैं</h2><ul>'
                   '<li><a href="/hi/seo/phones-under-20000.html">₹20,000 से कम के फ़ोन</a></li>'
                   '<li><a href="/hi/answers/5g-mobile-under-25000/">₹25,000 से कम के 5G फ़ोन</a></li>'
                   '</ul></aside>')
    elif path == "/answers/5g-mobile-under-30000/":
        related = ('<aside class="answer-related" aria-labelledby="related-heading">'
                   '<h2 id="related-heading">You may also want to compare</h2><ul>'
                   '<li><a href="/seo/phones-under-20000.html">Phones under ₹20,000</a></li>'
                   '<li><a href="/answers/5g-mobile-under-25000/">5G phones under ₹25,000</a></li>'
                   '</ul></aside>')
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | Coupon World</title><meta name="description" content="{esc(description or (title+" — "+("निर्माता स्रोत वाले तथ्य, ज़रूरी शर्तें, तारीख़ वाला बजट प्रमाण और इससे क्या पक्का नहीं होता।" if hi else "sourced facts, exact requirements, dated budget evidence and the limits of what can be concluded.")))}"><meta name="robots" content="{robots}"><link rel="canonical" href="{esc(canon)}"><link rel="alternate" hreflang="{lang}" href="{esc(SITE+path)}"><link rel="alternate" hreflang="{"en-IN" if hi else "hi-IN"}" href="{esc(SITE+other)}"><link rel="stylesheet" href="/assets/phone-guides.css"><link rel="stylesheet" href="/assets/query-answers.css"><link rel="stylesheet" href="/assets/answer-live-price.css"><link rel="stylesheet" href="/assets/cw-spec-sheet.css?v=20261228"><script type="application/ld+json">{json.dumps(graph,ensure_ascii=False).replace('<','\\u003c')}</script>{page_css}</head>{page_body}<a class="skip" href="#main">{"मुख्य सामग्री" if hi else "Skip to content"}</a><header><nav aria-label="Main navigation"><a href="/">Coupon World</a><a href="{HI if hi else EN}">{"मोबाइल सवाल" if hi else "Phone questions"}</a><a href="/phones/">{"फोन" if hi else "Phones"}</a><a href="/compare/">{"तुलना" if hi else "Compare"}</a><a href="/guides/">{"गाइड" if hi else "Guides"}</a><a href="{other}">{"English" if hi else "हिंदी"}</a></nav></header><main id="main"><p class="eyebrow">{"COUPON WORLD / स्रोत-आधारित जवाब" if hi else "COUPON WORLD / SOURCE-LINKED ANSWERS"}</p>{breadcrumb_html}{body}{related}</main><footer></footer><script src="/assets/answer-live-price.js" defer></script></body></html>'''

def _page_link(card,hi):
    return phone_page(card,hi)

def _relevant_sources(g,rows,focus):
    """Only the background sources that bear on this particular question.

    The first four notes are about one specific phone, so a note is listed only
    when that phone is on this page. Before, a Galaxy A36 vs A56 comparison also
    listed vivo T4x and Nothing Phone (3a) sources, which had nothing to do with
    either phone."""
    if norm(g.get('query')) == TARGET_5G_30000:
        # This page already links each listed phone to its maker page. Do not
        # append unrelated background notes from another answer's source set.
        return []
    t=topic(g); keys={c['model_key'] for c in rows}
    picked=[]
    if keys & {'samsung|galaxy a36 5g'}:picked.append(SOURCE_NOTES[0])
    if keys & {'vivo|t4x','vivo|t4x 5g'}:picked.append(SOURCE_NOTES[1])
    if keys & {'nothing|phone 3a'}:picked.append(SOURCE_NOTES[2])
    if keys & {'poco|x7 pro','poco|x7 pro 5g'}:picked.append(SOURCE_NOTES[3])
    if t=='parents':picked.append(SOURCE_NOTES[4])
    return list(dict.fromkeys(picked))

def _first_metric(focus):
    first=next((m.removesuffix('_asc') for m in focus['sort'] if m!='brand'),'battery')
    return 'chip' if first=='tier' else first

def _within_budget(rows):
    """Rows whose newest dated price is still inside the asked budget."""
    return [c for c in rows if not c.get('_above_cap')] or rows


def _lead_rows(rows):
    """First row per shopper-facing name, so a sentence never repeats a phone."""
    out={}
    for c in rows:out.setdefault(display_model_title(c).casefold(),c)
    return list(out.values())


def _direct_line(g,rows,focus,hi):
    rows=_within_budget(rows)
    if not rows:
        return description(g,rows,hi)
    n=len(rows)
    if g.get('pair') and len(rows)==2:
        diffs=[d for d in diff_notes(rows,focus['cols'],spec,model_title,hi) if 'एक जैसा' not in d and 'the same' not in d]
        k=len(diffs)
        lead=(f"{display_model_title(rows[0])} और {display_model_title(rows[1])} में निर्माता के पेज के हिसाब से {k} {'बात' if k==1 else 'बातों'} में फ़र्क है; बाकी एक जैसा है। " if hi
              else f"By the makers' own pages, the {display_model_title(rows[0])} and {display_model_title(rows[1])} differ in {k} of the specs shown below; the rest match. ")
        return lead+('कौन बेहतर है, यह इस पर निर्भर है कि वे फ़र्क आपके काम के हैं या नहीं।' if hi else 'Which is better depends on whether those differences matter to you.')
    metric=_first_metric(focus)
    top=[f"{display_model_title(c)} ({fmt(metric,metric_value(c,metric,spec),hi)})" for c in _lead_rows(rows)[:3]]
    joined=(", ".join(top[:-1])+" और "+top[-1]) if hi and len(top)>1 else (", ".join(top[:-1])+" and "+top[-1]) if len(top)>1 else top[0]
    phrase=sort_phrase(focus['sort'],hi)
    caveat=''
    if re.search(r'compact|clean ui|clean software',g['query'],re.I):
        caveat=('ध्यान दें: छोटा आकार या साफ़ सॉफ़्टवेयर स्पेक शीट से साबित नहीं होता, इसलिए यह क्रम सिर्फ़ एक शुरुआती फ़िल्टर है। ' if hi
                else "Note: compact handling or clean software can't be proven from a spec sheet, so this order is only a starting filter. ")
    if not hi and norm(g["query"]) == CAMERA_30K_EN:
        distinct = len(rows)
        ois = sum(str(metric_value(c, "ois", spec)).upper() == "YES" for c in rows)
        return (f"Start with the {ois} model names with manufacturer-confirmed main-camera OIS "
                f"among {distinct} documented options with a dated India price below ₹30,000. "
                "OIS helps with hand shake, not a moving subject. If you mostly photograph children "
                "or pets indoors, compare moving-subject samples, not just megapixels. "
                "We haven’t tested the cameras or verified today’s checkout prices.")
    if not hi and norm(g["query"]) == OIS_30K_EN:
        return (f"{n} distinct models in our saved India price records meet both conditions: "
                "manufacturer-confirmed main-camera OIS and a dated price below ₹30,000. Start with real samples: "
                "a steady night scene for hand shake, and a moving person for motion blur. OIS helps with the first, "
                "but a faster shutter or better light matters more for the second. Check today's price for the exact variant.")
    if not hi and norm(g["query"]) == BATTERY_20K_EN:
        return (f"{n} models meet the capacity filter in our dated India price records. "
                "The 7,000 mAh OnePlus N6 Lite (4G) and realme NARZO 100 Lite 5G both list 15 W charging. "
                "If you often charge in short breaks, compare the listed 45 W alternatives below. "
                "Check the exact variant’s price before buying.")
    if not hi and norm(g["query"]) == BATTERY_30K_EN:
        return (f"{n} models meet the capacity filter in our dated India price records. "
                "The realme NARZO 100x 5G and P4R 5G both list 8,000 mAh. "
                "If short top-ups matter, compare the 7,000 mAh OPPO K13 Turbo, rated at 80 W with compatible equipment. "
                "The prices are saved records, not current checkout totals.")
    if not hi and norm(g["query"]) == CHARGING_30K_EN:
        fast = sum(_charging_65w(c) for c in rows)
        return (f"Start with {fast} of {n} documented models rated at 65 W or more with a compatible charger. "
                "The budget check uses dated India prices, not today’s stock or checkout totals. "
                "Using your existing charger? Check which charging protocol both devices support, not just the wattage on the plug.")
    if not hi and norm(g["query"]) == CAMERA_20K_EN:
        confirmed = sum(_camera_30k_en_cell("ois", metric_value(c, "ois", spec)) == "Yes" for c in rows)
        evidence = (f"{confirmed} of {n} documented models have manufacturer-confirmed main-camera OIS."
                    if confirmed else f"None of these {n} documented models has manufacturer-confirmed main-camera OIS in our records.")
        return (f"{evidence} This is a dated India price shortlist, not today's stock or checkout prices. "
                "If OIS is a must, verify the exact variant and price before buying. "
                "For everyday photos, compare samples in the lighting you actually use.")
    if not hi and norm(g["query"]) == "long software updates phone under 18000 parents ke liye":
        distinct = len({display_model_title(card).casefold() for card in rows})
        return (f"Start with the documented security-update promise: {joined}. "
                f"We found {n} dated variant records across {distinct} model names; these are not current checkout prices. "
                "The listed update years are the maker’s original promise, not the years remaining from the day you buy. "
                "Check the exact India model’s support end date before paying.")
    if focus['sort'][0] == 'tier':
        if hi:
            return (f"चिप के हिसाब से सबसे आगे: {joined}। हमारे रिकॉर्ड में {n} फोन इस बजट में आते हैं। "
                    "चिप के वर्ग हमने बनाए हैं; यह बेंचमार्क या हमारा गेम टेस्ट नहीं है।")
        return (f"Strongest chips first: {joined}. {n} phones in our records fit this budget. "
                "The chip classes are our own grouping, not a benchmark or a game test we ran.")
    if hi:
        return caveat+f"हमारे रिकॉर्ड में {n} फोन इस सवाल पर खरे उतरते हैं। {phrase} के क्रम में पहले तीन हैं: {joined}। यह किसी स्पेक का क्रम है, हमारा टेस्ट किया हुआ विजेता नहीं।"
    return caveat+f"{n} phones in our records fit this question. Sorted by {phrase}, the first three are {joined}. That's an order by one documented spec, not a winner we tested."

def _budget_step(g,rows,cards,hi, *, budget_extra=""):
    out=[]
    have={c['model_key'] for c in rows}
    cap=g.get('cap')
    if not hi and norm(g["query"]) == OIS_30K_EN:
        return ('<section class="answer-step"><h2>Why some models are not listed</h2>'
                '<p>The newer saved price for the Galaxy F70 Pro 5G (6 GB / 128 GB) was ₹37,999 on 13 Dec, '
                'so it is not in the under-₹30,000 comparison. A missing model can also mean its optical '
                'stabilisation or exact-variant price has not been documented.</p></section>')
    if not hi and norm(g["query"]) == CHARGING_30K_EN:
        return ('<section class="answer-step"><h2>Check the budget with the right charger</h2>'
                '<p>The Galaxy F70 Pro 5G (6 GB / 128 GB) showed ₹37,999 in our newer 13 Dec record, so it is not '
                'in the under-₹30,000 table. Include the cost of any adapter or cable you need. '
                '<a href="/answers/fast-charging-phone-under-25000/">See the tighter ₹25,000 charging shortlist</a>.</p></section>')
    if not hi and norm(g["query"]) in BATTERY_CAPACITY_EN:
        return ('<section class="answer-step"><h2>Check the exact price before stretching your budget</h2>'
                '<p>Compare the same memory configuration at today’s unconditional price. Do not count a bank-card '
                'offer or the value of an exchange unless it actually applies at checkout.</p></section>')
    # The 5G budget pages have their own brand tables; this older count contradicted them.
    if cap and cap+5000<=100000 and norm(g['query']) not in (TARGET_5G_20000, TARGET_5G_25000, TARGET_5G_30000):
        shown={display_model_title(c).casefold() for c in rows}
        more=[c for c in clean_target_rows(candidates(dict(g,cap=cap+5000),cards))
              if c['model_key'] not in have and display_model_title(c).casefold() not in shown]
        if not hi and norm(g["query"]) == CAMERA_30K_EN:
            more = [c for c in more if not c.get("_above_cap")]

        if more:
            names=", ".join(display_model_title(c) for c in more[:4])
            out.append(f"₹{cap+5000:,} तक बजट बढ़ाने पर {len(more)} और फोन जुड़ते हैं, जैसे {names}।" if hi
                       else f"Stretching to ₹{cap+5000:,} adds {len(more)} more {'phone' if len(more)==1 else 'phones'}, such as {names}.")
        else:
            out.append(f"₹{cap+5000:,} तक बढ़ाने पर भी हमारे रिकॉर्ड में कोई नया मेल नहीं जुड़ता, इसलिए बजट बढ़ाने का यहाँ खास फ़ायदा नहीं दिखता।" if hi
                       else f"Going up to ₹{cap+5000:,} adds no new match in our records, so stretching the budget doesn't buy you more choice here.")
    avoided=[x for x in g.get('avoid',[]) if x.startswith('brand_')]
    if norm(g['query']) == TARGET_5G_30000:
        out.append("₹35,000 तक तभी बढ़ाएँ जब उससे किसी अलग भारतीय वेरिएंट में आपकी ज़रूरी सुविधा मिले। पहले उसी वेरिएंट की बिना शर्त कीमत मिलाएँ।" if hi
                   else "Stretch to ₹35,000 only if a different India variant adds a feature you need. Check its unconditional price before stretching.")
    if avoided:
        # Without brands=[] the avoided brand becomes the only one allowed.
        full=candidates(dict(g,brands=[],avoid=[x for x in g['avoid'] if not x.startswith('brand_')]),cards)
        lost=len(full)-len(rows)
        brand=avoided[0][6:].title()
        out.append(f"{brand} हटाने से {lost} फोन बाहर होते हैं; बाकी {len(rows)} फोन नीचे हैं।" if hi
                   else f"Leaving out {brand} removes {lost} {'phone' if lost==1 else 'phones'}; the remaining {len(rows)} are below.")
    if not out:
        return ''
    head=('बजट और पसंद बदलने पर क्या बदलता है' if hi else 'What changes if you bend the conditions')
    note=('ये गिनतियाँ तारीख़ वाली पुरानी कीमतों पर आधारित हैं, आज के ऑफ़र पर नहीं।' if hi else 'These counts use dated price references, not today\'s offers.')
    if budget_extra:
        note=''  # the ₹30,000 page shows no counts here
    return f'<section class="answer-step"><h2>{head}</h2><ul>'+''.join(f'<li>{esc(x)}</li>' for x in out)+f'</ul>'+(f'<p>{note}</p>' if note else '')+f'{budget_extra}</section>'

def amoled_decision_guide(rows, hi):
    """Help readers choose between phones that already meet the screen requirements."""
    cases = (
        ("धूप में पढ़ने के लिए", "Typical या high-brightness mode की चमक देखें। छोटे हिस्से की HDR peak brightness पूरी स्क्रीन की चमक नहीं बताती।"),
        ("गेमिंग के लिए", "120 Hz स्क्रीन का रिफ्रेश रेट है। असली गेम FPS मॉडल, गेम सेटिंग और तापमान पर निर्भर है।"),
        ("बैटरी और चार्जिंग", "mAh क्षमता बताता है। असली रनटाइम के लिए एक जैसे टेस्ट देखें और पूरी चार्जिंग स्पीड के लिए सही चार्जर जाँचें।"),
    ) if hi else (
        ("Reading outdoors", "Compare typical or high-brightness mode figures. A small-area HDR peak does not tell you how bright the whole display gets outdoors."),
        ("Gaming", "120 Hz is the screen refresh rate. Actual game FPS depends on the phone, game settings and temperature."),
        ("Battery and charging", "mAh measures capacity. Compare like-for-like runtime tests and check which charger you need for the advertised charging speed."),
    )
    cards = "".join(f'<article><h3>{esc(label)}</h3><p>{esc(copy)}</p></article>' for label, copy in cases)
    leads = []
    for metric, en, hindi in (("battery", "Largest listed battery", "सबसे बड़ी दर्ज बैटरी"),
                             ("charging", "Highest listed charging power", "सबसे ज़्यादा दर्ज चार्जिंग पावर")):
        values = [(number(metric_value(row, metric, spec)), row) for row in rows]
        known = [(value, row) for value, row in values if value is not None]
        if known:
            maximum = max(value for value, _ in known)
            names = ", ".join(display_model_title(row) for value, row in known if value == maximum)
            leads.append(f'<li><strong>{hindi if hi else en}</strong> {esc(names)} · {esc(fmt(metric, maximum, hi))}</li>')
    title = "अपने इस्तेमाल से चुनें" if hi else "Choose for the way you use your phone"
    compare = "मॉडल की तुलना" if hi else "Compare models"
    details = "वेरिएंट और कीमत जाँचें" if hi else "Check variants and prices"
    battery = "बैटरी रनटाइम समझें" if hi else "Understand battery runtime"
    runtime = ('/hi' if hi else '') + '/seo/battery-mah-vs-real-runtime.html'
    return (f'<section class="amoled-guide"><h2>{title}</h2><div class="amoled-decisions">{cards}</div>'
            f'<ul>{"".join(leads)}</ul><div class="amoled-jumps"><a href="#amoled-compare">{compare}</a>'
            f'<a href="#amoled-models">{details}</a><a href="{runtime}">{battery}</a></div></section>')


def battery_decision_guide(rows, hi):
    cases = (
        ("कॉल, चैट और संगीत", "अगर दिन में चार्जर पास रहता है, तो 5,000 mAh से शुरुआत करें। अपने जैसा इस्तेमाल दिखाने वाले टेस्ट में स्टैंडबाय और कॉल दोनों देखें।"),
        ("यात्रा, GPS और हॉटस्पॉट", "लंबे दिन के लिए 6,000 mAh या उससे अधिक वाले मॉडल देखें। धूप में ज़्यादा चमक, लगातार GPS और कमज़ोर मोबाइल सिग्नल बैटरी पर असर डालते हैं।"),
        ("छोटे ब्रेक में चार्जिंग", "अधिकतम वॉट के साथ 20% से 80% तक का मापा समय देखें। पूरी स्पीड के लिए कौन-सा चार्जर और केबल चाहिए, यह भी जाँचें।"),
    ) if hi else (
        ("Calls, chat and music", "Start with 5,000 mAh if you can top up during the day. Look for a runtime test that measures standby and calls as well as screen time."),
        ("Travel, navigation and hotspot", "Shortlist 6,000 mAh or more for long days away from a charger. Outdoor brightness, continuous GPS and weak mobile signal can all change runtime."),
        ("Charging in short breaks", "Look for a measured 20% to 80% charging time. Check which adapter and cable the phone needs to reach its advertised wattage."),
    )
    title = "अपनी दिनचर्या के हिसाब से चुनें" if hi else "Choose for the way you use your phone"
    example = ("6,000 mAh की क्षमता 5,000 mAh से 20% ज़्यादा है। इससे इस्तेमाल के घंटे तय नहीं होते। दो फ़ोन की तुलना एक जैसी चमक, नेटवर्क और काम वाले टेस्ट में करें।"
               if hi else "6,000 mAh is 20% more charge capacity than 5,000 mAh. To compare runtime, look for tests that use the same brightness, network conditions and tasks.")
    capacities = [number(metric_value(row, "battery", spec)) for row in rows]
    larger = sum(value is not None and value >= 6000 for value in capacities)
    count = (f"नीचे दिए {len(rows)} फ़ोन में से {larger} में निर्माता ने कम से कम 6,000 mAh दर्ज किया है।"
             if hi else f"Of the {len(rows)} phones below, {larger} have a manufacturer-listed battery capacity of at least 6,000 mAh.")
    compare, details, runtime_label = (("तुलना देखें", "वेरिएंट और कीमत देखें", "बैटरी रनटाइम समझें") if hi
                                       else ("Compare phones", "Check variants and prices", "Understand battery runtime"))
    runtime = ('/hi' if hi else '') + '/seo/battery-mah-vs-real-runtime.html'
    cards = "".join(f'<article><h3>{esc(label)}</h3><p>{esc(copy)}</p></article>' for label, copy in cases)
    return (f'<section class="amoled-guide"><h2>{title}</h2><p>{count}</p><div class="amoled-decisions">{cards}</div>'
            f'<p>{example}</p><div class="amoled-jumps"><a href="#battery-compare">{compare}</a>'
            f'<a href="#battery-models">{details}</a><a href="{runtime}">{runtime_label}</a></div></section>')


def charging_decision_guide(rows, hi):
    cases = (
        ("छोटे ब्रेक में चार्जिंग", "एक जैसे टेस्ट में 20% से 80% तक का समय देखें। अधिकतम वॉट पूरे चार्ज के दौरान एक जैसे नहीं रहते।"),
        ("पुराना चार्जर रखना है?", "फ़ोन, अडैप्टर और केबल की compatibility मिलाएँ। USB-C पोर्ट होने पर भी हर चार्जर एक जैसी स्पीड नहीं देता।"),
        ("चार्जर की कीमत बजट में जोड़ें", "India वेरिएंट की बॉक्स सूची देखें। अडैप्टर अलग खरीदना पड़े तो फ़ोन और सही चार्जर की कुल कीमत की तुलना करें।"),
    ) if hi else (
        ("Short top-ups", "Compare measured 20% to 80% times under the same conditions. Peak watts describe the maximum power, and the phone can draw less as it charges."),
        ("Keeping your existing charger", "Check the charging protocol and the cable. Two USB-C adapters with the same wattage rating can charge the same phone at different speeds."),
        ("Total cost with a charger", "Check the box contents for the India variant. If you need to buy an adapter or cable separately, include it in your ₹30,000 budget."),
    )
    cards = "".join(f'<article><h3>{esc(label)}</h3><p>{esc(copy)}</p></article>' for label, copy in cases)
    rates = [number(metric_value(row, "charging", spec)) for row in rows]
    fast = sum(rate is not None and rate >= 65 for rate in rates)
    count = (f"{len(rows)} मेल खाते फ़ोन में से {fast} में 65 W या ज़्यादा वायर्ड चार्जिंग दर्ज है।" if hi
             else f"{fast} of the {len(rows)} matching phones list wired charging at 65 W or higher.")
    example = ("OPPO K13 Turbo का उदाहरण। OPPO India इस मॉडल के लिए 80 W SUPERVOOC, 33 W PPS और 13.5 W USB PD दर्ज करता है। India बॉक्स सूची में चार्जर और केबल हैं।"
               if hi else "OPPO K13 Turbo shows why protocol matters. OPPO India lists up to 80 W with SUPERVOOC, 33 W with PPS and 13.5 W with USB PD. The India box list includes a charger and cable.")
    title = "स्पेक शीट से सही चार्जर कैसे चुनें" if hi else "How to choose a phone and charger together"
    compare = "सभी फ़ोन की तुलना" if hi else "Compare every documented model"
    details = "चुने हुए मॉडल की जानकारी" if hi else "See detailed model checks"
    return (f'<section class="amoled-guide"><h2>{title}</h2><p>{count}</p>'
            f'<div class="amoled-decisions">{cards}</div><p>{example} '
            '<a href="https://www.oppo.com/in/smartphones/series-k/k13-turbo/specs/">OPPO India</a> · '
            '<a href="https://www.usb.org/usb-charger-pd">USB-IF</a></p>'
            f'<div class="amoled-jumps"><a href="#charging-compare">{compare}</a>'
            f'<a href="#charging-models">{details}</a></div></section>')


FULL_COMPARISONS = {
    "120hz amoled phone under 25000": ("amoled", amoled_decision_guide),
    "5000mah battery phone under 20000": ("battery", battery_decision_guide),
}


IP_WATER_EN = "paani se bachne wala phone under 30000"
IP_IMMERSION_EN = "ip68 phone under 50000"
IP_IEC_GUIDE = "https://www.iec.ch/taxonomy/term/914"


def ip_faq_en(focus):
    faq = list(focus["faq"])
    q, _, q_hi, a_hi = faq[0]
    faq[0] = (q, "In these ratings, 6 means dust-tight. The second digit covers water: 4 is splashes, "
             "5 is water jets, 7 is temporary immersion, 8 is immersion under specified conditions, "
             "and 9 is hot, high-pressure jets. The tests are different; an IP69 label alone "
             "does not establish IP68. Check the test conditions for your exact model.", q_hi, a_hi)
    q, _, q_hi, a_hi = faq[1]
    faq[1] = (q, "No. The maker’s test is not permission to use the phone in a pool or at sea. "
             "If the phone gets wet, follow its maker’s instructions; do not plug a cable into a wet port. "
             "Check the exact warranty before assuming liquid damage is covered.", q_hi, a_hi)
    return dict(focus, faq=faq)


def focused_body(g,rows,cards,hi,focus,title,existing):
    ip_guide_en = norm(g["query"]) if not hi and norm(g["query"]) in {IP_WATER_EN, IP_IMMERSION_EN} else ""
    if ip_guide_en:
        focus = ip_faq_en(focus)
    from python import under25_household_durability
    if norm(g["query"]) == under25_household_durability.QUERY and rows:
        return under25_household_durability.body(rows, hi, title, phone_page=phone_page)

    from python import hindi_parents_support as parents_pilot
    parents_hi = hi and norm(g["query"]) == parents_pilot.PILOT_QUERY
    from python import hindi_compact_40k as compact
    compact_hi = hi and norm(g["query"]) == compact.QUERY
    camera_test_hi = hi and norm(g["query"]) == "camera sabse acha under 30k"

    def camera_test_link(card):
        pages = {
            "CMF Phone 1": "/phones/under-15000/cmf-phone-1/",
        }
        archive = {
            "OPPO Reno12": "oppo-reno12", "Redmi Note 15 5G": "redmi-note-15-5g",
            "iQOO Z11 Lite 5G": "iqoo-z11-lite-5g", "iQOO Z11x": "iqoo-z11x",
            "Lava Agni 4": "lava-agni-4", "Nothing Phone (2a)": "nothing-phone-2a",
            "OPPO A5 5G": "oppo-a5-5g", "OPPO K13 Turbo": "oppo-k13-turbo",
            "OPPO K14x 5G": "oppo-k14x-5g", "realme 16x 5G": "realme-16x-5g",
        }
        name = model_title(card)
        anchor = archive.get(name)
        return _page_link(card, hi) or pages.get(name) or (f"/phones/all/#{anchor}" if anchor else None)
    camera_video_hi = hi and norm(g["query"]) == "camera mast hona chahiye 20k tak"

    def camera_video_link(card):
        name = model_title(card)
        archive = {
            "iQOO Z11 Lite 5G": "iqoo-z11-lite-5g", "OPPO A5 5G": "oppo-a5-5g",
            "OPPO K14x 5G": "oppo-k14x-5g", "Samsung Galaxy A06 5G Light": "samsung-galaxy-a06-5g-light",
            "Samsung Galaxy F06 5G Bahama": "samsung-galaxy-f06-5g-bahama",
            "realme narzo 100 Lite 5G Frost": "realme-narzo-100-lite-5g-frost",
            "Lava Bold N2": "lava-bold-n2", "Lava Virat V1": "lava-virat-v1",
        }
        anchor = archive.get(name)
        return _page_link(card, hi) or (
            "/phones/under-15000/cmf-phone-1/" if name == "CMF Phone 1" else
            f"/phones/all/#{anchor}" if anchor else None
        )

    charger_box_hi = hi and norm(g["query"]) == CHARGING_20K_EN
    charger_box_en = not hi and norm(g["query"]) == CHARGING_20K_EN

    def charger_box_link(card):
        name = model_title(card)
        archive = {
            "OPPO K14x 5G": "oppo-k14x-5g", "OPPO A5 5G": "oppo-a5-5g",
            "realme P3": "realme-p3", "iQOO Z11 Lite 5G": "iqoo-z11-lite-5g",
            "vivo T4x 5G": "vivo-t4x-5g", "CMF Phone 1": "cmf-phone-1",
            "Samsung Galaxy A06 5G": "samsung-galaxy-a06-5g",
            "Samsung Galaxy A06 5G Light": "samsung-galaxy-a06-5g-light",
            "Samsung Galaxy F05": "samsung-galaxy-f05", "Samsung Galaxy F06 5G Bahama": "samsung-galaxy-f06-5g-bahama",
            "Samsung Galaxy F16 5G": "samsung-galaxy-f16-5g", "OnePlus N6 Lite": "oneplus-n6-lite",
            "realme narzo 100 Lite 5G Frost": "realme-narzo-100-lite-5g-frost",
            "Lava Virat V1 5G": "lava-virat-v1-5g", "Samsung Galaxy F70e 5G": "samsung-galaxy-f70e-5g",
        }
        anchor = archive.get(name)
        return _page_link(card, hi) or (
            "/phones/under-15000/cmf-phone-1/" if name == "CMF Phone 1" else
            f"/phones/all/#{anchor}" if anchor else None
        )

    battery_camera_hi = hi and norm(g["query"]) == "phone under 20k camera achha but battery more important"

    battery_camera_en = not hi and norm(g["query"]) == "phone under 20k camera achha but battery more important"
    if battery_camera_en:
        from python import battery_camera_20k_en
        rows = [battery_camera_20k_en.with_verified_camera(card) for card in rows]
    if battery_camera_hi:
        from python import battery_camera_20k_hi
        rows = [battery_camera_20k_hi.with_verified_camera(card) for card in rows]

    def battery_camera_link(card):
        name = model_title(card)
        archive = {
            "realme narzo 100 Lite 5G Frost": "realme-narzo-100-lite-5g-frost",
            "iQOO Z11 Lite 5G": "iqoo-z11-lite-5g", "OPPO K14x 5G": "oppo-k14x-5g",
            "Lava Virat V1 5G": "lava-virat-v1-5g", "OPPO A5 5G": "oppo-a5-5g",
            "realme P3": "realme-p3", "CMF Phone 1": "cmf-phone-1",
            "Lava Bold N2": "lava-bold-n2", "Lava Virat V1": "lava-virat-v1",
            "Samsung Galaxy A06 5G Light": "samsung-galaxy-a06-5g-light",
            "Samsung Galaxy F06 5G Bahama": "samsung-galaxy-f06-5g-bahama",
            "Samsung Galaxy F16 5G": "samsung-galaxy-f16-5g",
        }
        anchor = archive.get(name)
        return _page_link(card, hi) or (f"/phones/all/#{anchor}" if anchor else None)

    camera_zoom_hi = hi and norm(g["query"]) == CAMERA_40K_EN
    camera_zoom_en = not hi and norm(g["query"]) == CAMERA_40K_EN

    def camera_zoom_link(card):
        archive = {
            "Redmi Note 15 5G": "redmi-note-15-5g", "Google Pixel 7a": "google-pixel-7a",
            "OPPO Reno12": "oppo-reno12", "iQOO Z11 Lite 5G": "iqoo-z11-lite-5g",
            "iQOO Z11x": "iqoo-z11x", "Lava Agni 4": "lava-agni-4",
            "Nothing Phone (2a)": "nothing-phone-2a", "OnePlus 12R": "oneplus-12r",
        }
        name = model_title(card)
        anchor = archive.get(name)
        return _page_link(card, hi) or (
            "/phones/under-15000/cmf-phone-1/" if name == "CMF Phone 1" else
            f"/phones/all/#{anchor}" if anchor else None
        )

    battery_workload_hi = hi and norm(g["query"]) == "best battery phone under 35000"

    battery_service_hi = hi and norm(g["query"]) == "best battery phone under 50000"

    battery_total_hi = hi and norm(g["query"]) == "6000mah battery phone under 20000"

    battery_carry_hi = hi and norm(g["query"]) == "7000mah battery phone under 30000"

    same_capacity_hi = hi and norm(g["query"]) == "5000mah battery phone under 20000"
    same_capacity_en = not hi and norm(g["query"]) == "5000mah battery phone under 20000"
    if same_capacity_en:
        from python.phone_research_pages import clean_title
        model_count = len({clean_title(display_model_title(row)).casefold() for row in rows})

    def same_capacity_link(card):
        key = card["model_key"]
        detail = {
            "realme|narzo 100 lite 5g frost": "realme-narzo-100-lite-5g-frost",
            "oppo|k14x 5g": "oppo-k14x-5g",
            "iqoo|z11 lite 5g": "iqoo-z11-lite-5g",
            "oppo|a5 5g": "oppo-a5-5g",
            "realme|p3": "realme-p3",
            "samsung|galaxy f06 5g bahama": "samsung-galaxy-f06-5g-bahama",
            "samsung|galaxy f16 5g": "samsung-galaxy-f16-5g",
        }.get(key)
        path = f"/hi/phones/model-specs/{detail}/" if detail else (
            "/phones/under-15000/cmf-phone-1/" if key == "cmf|phone 1" else None
        )
        if path and _PUBLIC_ROOT is not None and (_PUBLIC_ROOT / path.lstrip("/") / "index.html").is_file():
            return path
        if key == "samsung|galaxy a06 5g light":
            return "/phones/all/#samsung-galaxy-a06-5g-light"
        return _page_link(card, hi)

    ois_walk_hi = hi and norm(g["query"]) == "ois camera phone under 30000"

    def ois_walk_link(card):
        if model_title(card) == "OPPO Reno12":
            path = "/hi/phones/model-specs/oppo-reno12/"
            if _PUBLIC_ROOT is not None and (_PUBLIC_ROOT / path.lstrip("/") / "index.html").is_file():
                return path
        return _page_link(card, hi)

    def battery_workload_link(card):
        # Exact catalogue records, not the Flash Orange retailer example
        # shown on the separately generated budget comparison detail.
        archive = {
            "realme|narzo 100x 5g midnight": "realme-narzo-100x-5g-midnight",
            "realme|p4r 5g": "realme-p4r-5g",
            "realme|p4r 5g smartphone": "realme-p4r-5g-smartphone",
            "tecno|pova curve 2": "tecno-pova-curve-2",
            "iqoo|z11x": "iqoo-z11x",
            "oppo|a6 pro": "oppo-a6-pro",
            "oppo|k13 turbo": "oppo-k13-turbo",
            "oppo|k13 turbo 5g": "oppo-k13-turbo-5g",
            "realme|16x 5g": "realme-16x-5g",
            "realme|p4x": "realme-p4x",
            "realme|narzo 100 lite 5g frost": "realme-narzo-100-lite-5g-frost",
            "realme|narzo 100 lite 5g thunder": "realme-narzo-100-lite-5g-thunder",
            "oppo|k14x 5g": "oppo-k14x-5g",
            "iqoo|z11 lite 5g": "iqoo-z11-lite-5g",
            "realme|p4s 5g": "realme-p4s-5g",
            "vivo|s2 5g": "vivo-s2-5g",
            "vivo|t5 5g": "vivo-t5-5g",
            "oppo|f33 pro 5g": "oppo-f33-pro-5g",
            "oppo|a5 5g": "oppo-a5-5g",
            "realme|p3": "realme-p3",
        }
        anchor = archive.get(card["model_key"])
        return _page_link(card, hi) or (f"/phones/all/#{anchor}" if anchor else None)

    simple_parents_hi = hi and norm(g["query"]) == "simple phone with good battery for parents"

    def battery_carry_link(card):
        key = card["model_key"]
        detail = {
            "realme|narzo 100x 5g midnight": "realme-narzo-100x-5g-midnight",
            "realme|p4r 5g": "realme-p4r-5g",
            "iqoo|z11x": "iqoo-z11x",
            "oppo|k13 turbo": "oppo-k13-turbo",
            "realme|p4x": "realme-p4x",
            "realme|narzo 100 lite 5g frost": "realme-narzo-100-lite-5g-frost",
        }.get(key)
        path = f"/hi/phones/model-specs/{detail}/" if detail else None
        if path and _PUBLIC_ROOT is not None and (_PUBLIC_ROOT / path.lstrip("/") / "index.html").is_file():
            return path
        return battery_workload_link(card)

    def simple_parents_link(card):
        # Link the published spec record directly; no search links for the
        # 15 visible models in this guide. Keep exact aliases separate.
        title = model_title(card)
        named_pages = {
            "realme NARZO 100x 5G Midnight": "/hi/phones/model-specs/realme-narzo-100x-5g-midnight/",
            "realme P4R 5G": "/hi/phones/model-specs/realme-p4r-5g/",
        }
        archive = {
            "realme P4 Power": "realme-p4-power", "OnePlus Nord 6": "oneplus-nord-6",
            "POCO X8 Pro Max": "poco-x8-pro-max", "realme P4s 5G": "realme-p4s-5g",
            "Tecno Pova Curve 2": "tecno-pova-curve-2", "Tecno Pova 8 5G": "tecno-pova-8-5g",
            "OnePlus N6 5G": "oneplus-n6-5g", "OnePlus Nord CE 6 5G": "oneplus-nord-ce-6-5g",
            "Redmi Note 17 5G": "redmi-note-17-5g", "Redmi 17 5G": "redmi-17-5g",
            "iQOO 15R": "iqoo-15r", "Redmi Turbo 5": "redmi-turbo-5",
        }
        fragment = archive.get(title)
        return _page_link(card, hi) or named_pages.get(title) or (f"/phones/all/#{fragment}" if fragment else None)

    from python import samsung_battery_25k as samsung_battery
    battery_priority = norm(g["query"]) == samsung_battery.QUERY
    from python import charging_25k_picks
    charging_25k = norm(g["query"]) == charging_25k_picks.QUERY
    charger_fit_hi = charging_25k and hi

    def charger_fit_link(card):
        key = card["model_key"]
        return (same_capacity_link(card) or battery_carry_link(card) or
                ("/hi/phones/model-specs/nothing-phone-2a/" if key == "nothing|phone 2a" else
                 "/phones/all/#lava-agni-4" if key == "lava|agni 4" else None))
    band=norm(g['query']) == TARGET_5G_25000
    charging=norm(g['query'])=='fast charging phone under 30000'
    timed_topup_hi = hi and charging

    gaming_budget_hi = hi and norm(g["query"]) == "gaming phone under 20k"
    gaming_upgrade_hi = hi and norm(g["query"]) == "gaming phone under 40000"
    bgmi_hz_hi = hi and norm(g["query"]) == "phone for bgmi under 30000"

    samsung_series_hi = hi and norm(g["query"]) == "samsung only phone under 30000"

    def samsung_series_link(card):
        exact = {
            "samsung|galaxy f16 5g": "/hi/phones/model-specs/samsung-galaxy-f16-5g/",
            "samsung|galaxy f06 5g": "/phones/all/#samsung-galaxy-f06-5g",
            "samsung|galaxy f06 5g bahama": "/hi/phones/model-specs/samsung-galaxy-f06-5g-bahama/",
            "samsung|galaxy a06 5g light": "/phones/all/#samsung-galaxy-a06-5g-light",
        }.get(card["model_key"])
        return exact or _page_link(card, hi) or _page_link(card, False)

    def gaming_budget_link(card):
        slug = {
            "realme|p3": "realme-p3",
            "realme|narzo 100 lite 5g frost": "realme-narzo-100-lite-5g-frost",
            "iqoo|z11 lite 5g": "iqoo-z11-lite-5g",
            "oppo|k14x 5g": "oppo-k14x-5g",
            "oppo|a5 5g": "oppo-a5-5g",
            "samsung|galaxy f06 5g bahama": "samsung-galaxy-f06-5g-bahama",
            "samsung|galaxy f06 5g": "samsung-galaxy-f06-5g",
            "samsung|galaxy f16 5g": "samsung-galaxy-f16-5g",
            "lava|virat v1 5g": "lava-virat-v1-5g",
            "cmf|phone 1": "cmf-phone-1",
        }.get(card["model_key"])
        if card["model_key"] == "realme|p3":
            return "/hi/phones/model-specs/realme-p3/"
        return _page_link(card, hi) or _page_link(card, False) or (f"/phones/all/#{slug}" if slug else None)

    def gaming_upgrade_link(card):
        fragment = {
            "realme 16x 5G": "realme-16x-5g",
            "realme NARZO 100x 5G": "realme-narzo-100x-5g-midnight",
            "realme P4R 5G": "realme-p4r-5g",
            "realme P4x": "realme-p4x",
            "Tecno Pova Curve 2": "tecno-pova-curve-2",
            "vivo T5 5G": "vivo-t5-5g",
            "iQOO Z11x": "iqoo-z11x",
            "Lava Agni 4": "lava-agni-4",
            "Nothing Phone (2a)": "nothing-phone-2a",
            "OnePlus 12R": "oneplus-12r",
        }.get(display_model_title(card))
        return gaming_budget_link(card) or (f"/phones/all/#{fragment}" if fragment else None)

    def bgmi_hz_link(card):
        name = display_model_title(card)
        archive = {
            "CMF Phone 1": "cmf-phone-1",
            "OPPO K13 Turbo": "oppo-k13-turbo",
        }
        return (_page_link(card, hi) or _page_link(card, False)
                or (f"/phones/all/#{archive[name]}" if name in archive else gaming_upgrade_link(card)))

    def timed_topup_link(card):
        detail = {
            "OPPO K13 Turbo": "oppo-k13-turbo", "realme NARZO 100x 5G": "realme-narzo-100x-5g-midnight",
            "realme P4R 5G": "realme-p4r-5g", "realme 16x 5G": "realme-16x-5g",
            "realme P4x": "realme-p4x", "OPPO K14x 5G": "oppo-k14x-5g", "OPPO A5 5G": "oppo-a5-5g",
            "realme P3": "realme-p3", "Redmi Note 15 5G": "redmi-redmi-note-15-5g",
            "Nothing Phone (2a)": "nothing-phone-2a", "iQOO Z11x": "iqoo-z11x",
            "iQOO Z11 Lite 5G": "iqoo-z11-lite-5g", "Samsung Galaxy F06 5G": "samsung-galaxy-f06-5g-bahama",
            "Samsung Galaxy F16 5G": "samsung-galaxy-f16-5g",
            "realme narzo 100 Lite 5G": "realme-narzo-100-lite-5g-frost", "OPPO Reno12": "oppo-reno12",
        }.get(display_model_title(card))
        paths = {
            "Lava Agni 4": "/phones/all/#lava-agni-4",
            "CMF Phone 1": "/phones/under-15000/cmf-phone-1/",
            "Lava Virat V1 5G": "/phones/under-15000/lava-virat-v1-5g/",
            "Lava Bold N2": "/phones/all/#lava-bold-n2",
            "Lava Virat V1": "/phones/all/#lava-virat-v1",
        }
        return _page_link(card, hi) or (f"/hi/phones/model-specs/{detail}/" if detail else paths.get(display_model_title(card)))

    target_query = norm(g["query"]) == TARGET_5G_30000
    samsung_pair = norm(g["query"]) == "samsung galaxy a36 vs galaxy a56" or set(g.get("pair", ())) == {"samsung|galaxy a36 5g", "samsung|galaxy a56 5g"}
    reviewed = "2026-12-23" if target_query or focus["sort"][0] == "tier" else "2026-12-13" if samsung_pair else REVIEWED
    expanded=FULL_COMPARISONS.get(norm(g['query']))
    guide=expanded or (('charging', charging_decision_guide) if charging else None)
    lead=focus['lead'][int(hi)]
    if not hi and norm(g["query"]) == OIS_30K_EN:
        lead = ("Optical image stabilisation (OIS) compensates for small camera movements. It can help "
                "when you shoot a still scene by hand in dim light. It cannot stop a child or pet from moving. "
                "Use this list as a hardware and budget filter, not a ranking of photo quality.")
    if not hi and norm(g["query"]) == CAMERA_20K_EN:
        lead = ("A ₹20,000 camera budget does not tell you which phone handles indoor motion, faces or video better. "
                "Start with confirmed hardware, then compare real samples for the two phones you can actually buy. "
                "A bigger megapixel number alone does not settle it.")
    if charging and not hi:
        lead = ("Peak watts are useful for a shortlist, not a stopwatch. The charger, cable and battery temperature "
                "affect how much charge you get in a short break.")
        reviewed = "2026-12-17"
    direct = parents_pilot.DIRECT if parents_hi else _direct_line(g, rows, focus, hi)
    if ip_guide_en == IP_WATER_EN:
        lead = ("Start with the exact IP rating for the India model. Splash, water-jet and immersion "
                "ratings describe different lab tests, not everyday waterproofing.")
        direct = ("For splashes, compare phones with a maker-listed IP64 rating. If accidental immersion "
                  "is the concern, look for a separate IP67 or IP68 claim and read the maker’s limits. "
                  "The table uses saved India prices, not current offers.")
    elif ip_guide_en == IP_IMMERSION_EN:
        lead = ("IP68 means the maker lists dust-tight protection and an immersion test under specified "
                "conditions. It does not guarantee that a phone will survive a drop into water.")
        direct = ("Start with the maker’s IP68 claim for the exact India model. Compare the stated depth "
                  "and time, then check the warranty separately. An additional IP69 badge is for a "
                  "different test. The shortlist uses dated prices below ₹50,000, not current offers.")
    if same_capacity_en and rows:
        lead = ("A 5,000 mAh battery is a starting filter, not a promise about how long the phone will last. "
                "The comparison uses saved prices for Indian variants below ₹20,000, not current offers.")
        direct = (f"Compare {model_count} models across {len(rows)} dated variant records. For calls and messages, "
                  "look for a test that includes standby. For maps or hotspot use, compare battery drain in that task. "
                  "If short charging breaks matter most, look for measured 20–80% charging times.")
    if gaming_budget_hi:
        reviewed = "2026-12-23"
        lead = ("₹20,000 से कम में गेमिंग फ़ोन चाहिए? पहले चिपसेट देखें, फिर अपने गेम में मिलने वाली सेटिंग। "
                "स्क्रीन का 120 या 144 Hz उसके बाद देखें।")
        direct = ("नीचे तेज़ चिप वाले फ़ोन पहले हैं, फिर ज़्यादा Hz वाले। चिप के वर्ग हमने बनाए हैं, यह गेम टेस्ट नहीं है। "
                  "बजट के रिकॉर्ड पुराने हैं।")
    if gaming_upgrade_hi:
        reviewed = "2026-12-23"
        lead = ("गेमिंग के लिए ₹40,000 तक खर्च करने से पहले तय करें कि ज़्यादा पैसे में क्या चाहिए: "
                "मैच के आख़िर तक कम अटकना या उतने ही FPS पर बेहतर ग्राफ़िक्स।")
        direct = ("₹30,000 के अंदर कोई फ़ोन आपकी पसंद की सेटिंग पर पूरा मैच ठीक चला देता है, तो सिर्फ़ 144 Hz के लिए "
                  "बजट बढ़ाने की ज़रूरत नहीं। नीचे तेज़ चिप वाले फ़ोन पहले हैं; यह हमारा गेम टेस्ट नहीं है। "
                  "बजट का आधार पुराने दाम हैं।")
    if bgmi_hz_hi:
        reviewed = "2026-12-23"
        lead = ("BGMI के लिए ₹30,000 तक खर्च कर रहे हैं? स्क्रीन का Hz देखकर फ़ोन मत चुनें। "
                "पहले उसी मॉडल पर देखें कि आप जिस ग्राफ़िक्स सेटिंग पर खेलते हैं, उस पर कौन-सा FPS मिलता है।")
        direct = ("अगर आपको Smooth पर 90 FPS चाहिए, तो पहले BGMI में 90 FPS का विकल्प देखें। "
                  "फिर उसी सेटिंग पर मैच के आख़िरी हिस्से का टेस्ट देखें। नीचे तेज़ चिप वाले फ़ोन पहले हैं; "
                  "यह BGMI का टेस्ट नहीं है। बजट के रिकॉर्ड पुराने हैं।")
    if timed_topup_hi and rows:
        direct = direct.replace(
            f"हमारे रिकॉर्ड में {len(rows)} फोन इस सवाल पर खरे उतरते हैं।",
            "ये पुराने बजट रिकॉर्ड हैं, आज ₹30,000 के अंदर मिलने की पुष्टि नहीं।", 1)
    if compact_hi:
        direct = compact.DIRECT
    if camera_video_hi:
        reviewed = "2026-12-14"
        lead = "₹20,000 के अंदर कैमरा देख रहे हैं? ग्रुप वीडियो के लिए चौड़ा फ़्रेम, और बच्चों के वीडियो के लिए सही फ़्रेम रेट पहले जाँचें। सिर्फ़ 50 MP देखकर फैसला न करें।"
        if rows:
            ois_count = sum(str(spec(c, "ois")).casefold() in {"yes", "true", "supported"} for c in rows)
            context = (f"इन {len(rows)} सहेजे रिकॉर्ड में किसी के मुख्य कैमरे का OIS सत्यापित नहीं है। "
                       if not ois_count else f"इन {len(rows)} सहेजे रिकॉर्ड में {ois_count} में मुख्य कैमरे का OIS दर्ज है। ")
            direct = context + "इससे कैमरे की क्वालिटी या आज की कीमत तय नहीं होती। वीडियो के लिए वही लेंस और मोड देखें जिसका आप इस्तेमाल करेंगे।"
    if charger_box_hi:
        reviewed = "2026-12-14"
        lead = "स्पेक में लिखे वॉट बताते हैं कि फ़ोन कितनी पावर ले सकता है। डिब्बे में उतने वॉट का चार्जर मिलेगा या नहीं, यह अलग से देखें।"
        watts = [number(metric_value(row, "charging", spec)) for row in rows]
        verified_watts = [w for w in watts if w is not None]
        direct = "खरीदने से पहले फ़ोन की चार्जिंग क्षमता और बॉक्स के अडैप्टर की रेटिंग अलग-अलग मिलाएँ।"
        if verified_watts:
            top = max(verified_watts)
            shared = sum(w == top for w in verified_watts)
            direct = (f"नीचे के पुराने बजट रिकॉर्ड में सबसे ज़्यादा दर्ज क्षमता {top:g} W है ({shared} फ़ोन)। "
                      "ये घोषित वॉट हैं, चार्ज होने के समय का टेस्ट नहीं। बॉक्स के अडैप्टर की रेटिंग भी अलग से देखें।")
    if battery_camera_hi:
        reviewed = battery_camera_20k_hi.REVIEWED
        lead, direct = battery_camera_20k_hi.LEAD, battery_camera_20k_hi.DIRECT
    if camera_zoom_en:
        reviewed = "2026-12-17"
        lead = ("Start with the photo you take most. For a distant stage or portraits, compare a dedicated "
                "telephoto with the main-camera crop. For groups in a small room, look for an ultrawide. "
                "Megapixels alone tell you neither.")
        direct = ("Nothing Phone (3a) is an example with a separate 2× telephoto and an ultrawide. "
                  "Redmi Note 15 5G offers 3× in-sensor zoom from its main camera, not a separate telephoto. "
                  "Both have maker-listed main-camera OIS. Match the exact variant and today’s price before buying.")
    if camera_zoom_hi:
        reviewed = "2026-12-14"
        lead = ("₹40,000 से कम में कैमरा फ़ोन चुन रहे हैं? दूर से स्टेज या पोर्ट्रेट लेते हैं तो ज़ूम वाला कैमरा देखें। "
                "अगर अक्सर तंग कमरे में ग्रुप फ़ोटो लेते हैं, तो चौड़ा फ़्रेम ज़्यादा काम आएगा।")
        direct = ("फ़ोन अपनी सबसे आम फ़ोटो के हिसाब से चुनें। नीचे मुख्य कैमरे के MP का क्रम है, फ़ोटो की क्वालिटी की रैंकिंग नहीं। "
                  "बजट के रिकॉर्ड पुराने हैं; खरीदने से पहले उसी वेरिएंट का आज का दाम मिलाएँ।")
    if battery_workload_hi:
        reviewed = "2026-12-14"
        lead = ("₹35,000 से कम में बैटरी वाला फ़ोन चाहिए? नीचे क्षमता के हिसाब से फ़ोन देखें, "
                "फिर अपने रोज़ के काम पर मापा रनटाइम मिलाएँ। चार्जिंग के वॉट फ़ोन की क्षमता बताते हैं, चार्ज होने का समय नहीं।")
        direct = (f"नीचे {len(rows)} फ़ोनों के पुराने बजट रिकॉर्ड हैं। बड़ी बैटरी से शुरुआत करें, "
                  "लेकिन रोज़ मैप चलाते हैं या लैपटॉप को हॉटस्पॉट देते हैं तो उसी काम में बैटरी कितनी गिरती है, यह देखें। "
                  "यह सूची आज के दाम या बैटरी टेस्ट की रैंकिंग नहीं है।")
    if battery_service_hi:
        reviewed = "2026-12-14"
        lead = ("₹50,000 तक का फ़ोन कई साल चलाना है? बड़ी बैटरी के साथ यह भी देखें कि "
                "ज़रूरत पड़ने पर आपके शहर में बैटरी कहाँ और कितने में बदलेगी।")
        direct = (f"नीचे {len(rows)} फ़ोनों के पुराने बजट रिकॉर्ड क्षमता के क्रम में हैं। "
                  "पसंद के दो फ़ोन चुनें और उनके सही मॉडल की बैटरी की उपलब्धता और लगाने का कुल खर्च पूछें। "
                  "बड़े mAh से न चलने के घंटे तय होते हैं, न बाद में बैटरी मिलने की गारंटी।")
    if battery_carry_hi:
        reviewed = "2026-12-14"
        lead = ("₹30,000 के अंदर बड़ी बैटरी चाहिए? mAh के साथ फ़ोन का वज़न और मोटाई भी देखें, "
                "ख़ासकर अगर फ़ोन दिन भर जेब में रहता है।")
        direct = (f"नीचे {len(rows)} फ़ोनों के दर्ज बजट रिकॉर्ड हैं, आज के दाम नहीं। "
                  "पसंद के दो फ़ोन चुनें और देखें कि केस के साथ कौन-सा रोज़ साथ रखना आसान लगेगा।")
    if battery_total_hi:
        reviewed = "2026-12-14"
        lead = ("₹20,000 से कम में बड़ी बैटरी चाहिए? फ़ोन का दाम देखकर बजट तय न करें। "
                "अगर चार्जर अलग से खरीदना पड़ेगा, तो उसका खर्च भी जोड़ें।")
        direct = (f"नीचे {len(rows)} फ़ोनों के पुराने बजट रिकॉर्ड हैं, आज के ऑफ़र नहीं। "
                  "पहले उसी वेरिएंट का चेकआउट वाला दाम देखें। बॉक्स में काम का चार्जर मिले या घर का चार्जर काम करे, तो नया मत जोड़ें। "
                  "बैटरी के mAh क्षमता बताते हैं, चलने के घंटे नहीं।")
    if simple_parents_hi:
        reviewed = "2026-12-14"
        lead = "माँ-पापा के लिए फोन ले रहे हैं? पहले देखें कि वे खुद मैसेज पढ़ सकें और ज़रूरत पड़ने पर आसानी से कॉल लगा सकें।"
        direct = ("नीचे की तुलना से बड़ी बैटरी वाले फोन छाँटें। फिर माँ-पापा को फोन हाथ में देकर "
                  "एक मैसेज पढ़वाएँ और अपने नंबर पर कॉल लगवाएँ। बैटरी के mAh निर्माता के आँकड़े हैं, "
                  "एक चार्ज पर चलने के घंटे नहीं।")
    if battery_priority:
        direct, lead, reviewed = samsung_battery.DIRECT[int(hi)], samsung_battery.LEAD[int(hi)], "2026-12-13"
    if battery_camera_en:
        reviewed = battery_camera_20k_en.REVIEWED
        lead, direct = battery_camera_20k_en.LEAD, battery_camera_20k_en.DIRECT
    if charger_box_en:
        reviewed = "2026-12-17"
        lead = ("A phone’s maximum wired wattage, what comes in the box, and what your own adapter can deliver "
                "are three different things.")
        direct = ("Start with the realme P3 5G if you want a documented 45 W adapter in the India box. "
                  "OPPO rates the K14x 5G and A5 5G at up to 45 W with SUPERVOOC, but lists up to 33 W "
                  "with PPS and 13.5 W with standard USB Power Delivery. These models qualified on dated "
                  "under-₹20,000 records; check the exact variant’s delivered price before buying.")
    if charging_25k:
        direct, lead, reviewed = charging_25k_picks.DIRECT[int(hi)], charging_25k_picks.LEAD[int(hi)], "2026-12-13"
    if band:
        from python import under25_band_check
        direct, reviewed = under25_band_check.DIRECT[int(hi)], "2026-12-13"
        lead=("₹18,000 से ₹25,000 से कम की दर्ज कीमत वाले 5G फोन। खरीदने से पहले अपने ऑपरेटर के बैंड और भारतीय वेरिएंट की पुष्टि करें।" if hi else "Compare 5G phones with recorded prices from ₹18,000 to under ₹25,000. Check the Indian variant and your operator’s bands before buying.")
    if target_query:
        direct = ("13 दिसंबर 2026 को Flipkart पर दोबारा जाँचे गए बजट वाले वेरिएंट नीचे कम दाम से शुरू होते हैं। ये फ़ोन के दर्ज दाम हैं, अलग शुल्क और डिलीवरी से पहले। नवंबर की कीमतें अलग हैं; उन्हें आज का दाम न मानें।" if hi else
                  "Start with the exact Flipkart variants checked on 13 Dec 2026. Prices are for the phone before separate fees and delivery. The Galaxy F70 Pro 5G 6/128 GB Alpha Black listing showed ₹37,999, so this variant does not go on the under-₹30,000 shortlist.")
        if rows:
            from python import hindi_unified_30k as unified_30k
            ranked, above = unified_30k.ranking_data(rows, maker_url, hi=hi)
            direct = unified_30k.quick_answer(ranked, display_model_title, hi=hi) or direct
    if samsung_pair:
        direct = ("A56 में 12 MP अल्ट्रावाइड और Samsung का दर्ज मेटल फ्रेम मिलता है। A36 में 8 MP अल्ट्रावाइड है। दोनों में 45 W चार्जिंग और छह साल के सुरक्षा अपडेट का वादा है। दाम तभी मिलाएँ जब RAM और स्टोरेज एक जैसे हों।" if hi else
                  "The A56 adds a 12 MP ultrawide and a Samsung-documented metal frame. The A36 uses an 8 MP ultrawide. Both have 45 W charging and a six-year security commitment. Compare the price of the same RAM and storage before paying more.")
    intent_label = "इस पेज पर" if hi else "On this page"
    compare_id = f"{guide[0]}-compare" if guide else "answer-compare"
    compare_title = ("फ़ोनों की रैंकिंग" if hi else "Phone rankings") if target_query else ("मॉडल तुलना" if hi else "Model comparison")
    compare_label = ("रैंकिंग" if hi else "Rankings") if target_query else ("तुलना" if hi else "Compare")
    compare_caption = (("अंक, दाम और तारीख़ साथ देखें" if hi else "Compare scores, prices and check dates") if target_query else
                       ("दस्तावेज़ित तथ्य साथ देखें" if hi else "See documented facts together"))
    compare_rail = (f'<a href="#{compare_id}"><strong>{compare_title}</strong>'
                    f'<span>{compare_caption}</span></a>') if rows else ""
    compare_toc = f'<a href="#{compare_id}">{compare_label}</a>' if rows else ""
    quick_action = ""
    if target_query and rows and ranked:
        quick_action = (f' <a href="#{compare_id}">सभी {len(ranked)} फ़ोनों की रैंकिंग देखें</a>।' if hi else
                        f' <a href="#{compare_id}">See the rankings for all {len(ranked)} phones</a>.')
    if camera_test_hi:
        quick_action = ' <a href="#answer-method">कम रोशनी में दो फ़ोटो लेकर मिलाएँ</a>।'
    if camera_video_hi:
        quick_action = ' <a href="#answer-method">वीडियो मोड की छोटी जाँच देखें</a>।'
    if charger_box_hi:
        quick_action = ' <a href="#answer-method">बॉक्स के दो उदाहरण देखें</a>।'
    if battery_camera_hi:
        quick_action = ' <a href="#answer-method">दुकान पर ऐसे जाँचें</a>।'
    if camera_zoom_en:
        quick_action = ' <a href="#answer-method">Compare optical zoom, crop and ultrawide</a>.'
    if camera_zoom_hi:
        quick_action = ' <a href="#answer-method">ज़ूम या चौड़ा फ़्रेम: कैसे चुनें?</a>'
    if battery_workload_hi:
        quick_action = ' <a href="#answer-method">अपने काम के हिसाब से बैटरी जाँचें</a>।'
    if battery_service_hi:
        quick_action = ' <a href="#answer-method">सर्विस सेंटर से क्या पूछें?</a>'
    if battery_carry_hi:
        quick_action = ' <a href="#answer-method">जेब में रखने की छोटी जाँच देखें</a>।'
    if charger_fit_hi:
        quick_action = ' <a href="#answer-method">घर का चार्जर चलेगा? पहले ये देखें</a>।'
    if gaming_budget_hi:
        quick_action = ' <a href="#answer-method">चिपसेट, गेम सेटिंग और Hz का फर्क देखें</a>।'
    if gaming_upgrade_hi:
        quick_action = ' <a href="#answer-method">ज़्यादा पैसे देने से पहले दो जाँचें</a>।'
    if bgmi_hz_hi:
        quick_action = ' <a href="#answer-method">खरीदने से पहले ये दो सबूत देखें</a>।'
    if timed_topup_hi:
        quick_action = ' <a href="#answer-method">एक जैसे 20% से 80% वाले टेस्ट कैसे पहचानें?</a>'
    if same_capacity_hi:
        quick_action = ' <a href="#answer-method">दो 5,000 mAh फ़ोन कैसे मिलाएँ?</a>'
    if ois_walk_hi:
        quick_action = ' <a href="#answer-method">चलते हुए वीडियो की छोटी जाँच देखें</a>।'
    if battery_total_hi:
        quick_action = ' <a href="#answer-method">चार्जर जोड़कर बजट मिलाएँ</a>।'
    if simple_parents_hi:
        quick_action = ' <a href="#answer-method">तीन छोटी जाँचें देखें</a>।'
    if samsung_series_hi:
        quick_action = ' <a href="#answer-method">M17 और M17e में असली फर्क देखें</a>।'
    rail = (
        f'<section class="answer-rail" aria-label="{intent_label}">'
        f'<a href="#answer-quick"><strong>{"सीधा जवाब" if hi else "Quick answer"}</strong><span>{"पहले निष्कर्ष समझें" if hi else "Start with the conclusion"}</span></a>'
        + compare_rail +
        f'<a href="#answer-checks"><strong>{"खरीदने से पहले" if hi else "Before buying"}</strong><span>{"जो अभी जाँचना है" if hi else "What still needs checking"}</span></a>'
        f'</section>')
    extra_toc = '' if (target_query or samsung_pair) else f'<a href="#answer-requirements">{"शर्तें" if hi else "Requirements"}</a><a href="#answer-method">{"तरीका" if hi else "Method"}</a>'
    toc = f'<nav class="answer-toc" aria-label="{intent_label}"><strong>{intent_label}</strong><a href="#answer-quick">{"जवाब" if hi else "Answer"}</a>{compare_toc}{extra_toc}<a href="#answer-faq">{"सवाल-जवाब" if hi else "FAQs"}</a></nav>'
    body=(f'<h1>{esc(title)}</h1><p class="byline">{"Coupon World संपादकीय रिसर्च · जवाब की समीक्षा" if hi else "Coupon World editorial research · Answer reviewed"} {readable_check_date(reviewed)}</p>'
          f'<p class="answer-lead">{esc(lead)}</p>{rail}{toc}'
          f'<section id="answer-quick" class="quick-answer"><h2>{"सीधा जवाब" if hi else "Short answer"}</h2><p>{esc(direct)}{quick_action}</p></section>')
    if compact_hi:
        body += compact.width_table()
    if guide and rows:
        section_prefix, decision_guide = guide
        if not same_capacity_en:
            body+=decision_guide(rows,hi)
    if target_query and rows:
        from python.fiveg_30000_evidence import dedicated_specs_path, hindi_model_detail

        def score_phone(card):
            # Reuse published local spec pages. Some models only have a Hindi
            # evidence sheet; keep those internal links rather than linking shops.
            return _page_link(card, hi) or _page_link(card, not hi) or dedicated_specs_path(card["model_key"])

        if hi:
            for card in rows:
                path = score_phone(card)
                if path.startswith("/hi/phones/model-specs/"):
                    save(_PUBLIC_ROOT, path, hindi_model_detail(card, focus['cols'], spec=spec,
                                                               maker_url=maker_url, name_for=display_model_title))
    budget_extra = ""
    if target_query and rows and ranked:
        # The answer and the picks come first; the page menu follows them.
        quick = body[body.index('<section id="answer-quick"'):]
        body = body[:-len(quick)]
        opening = body[:body.index('<p class="answer-lead">')]
        body = (opening + quick + unified_30k.top_picks(ranked, name_for=display_model_title, phone_url=score_phone, hi=hi)
                + body[len(opening):])
        budget_extra = unified_30k.above_budget(above, name_for=display_model_title, phone_url=score_phone, hi=hi)
        heading = "₹30,000 से कम: फ़ोनों की रैंकिंग" if hi else "Phone rankings under ₹30,000"
        ranking_note = ("अंक दाम से नहीं, स्पेक्स से मिलते हैं। दाम तभी लिखा है जब पिछले सात दिन में देखा हो; "
                        "बाकी के लिए दुकान का लिंक है। सब फ़ोन पिछली जाँच में ₹30,000 से कम थे। ⓘ में आठ हिस्सों के अंक और उनका आधार देखें। "
                        "अपुष्ट स्पेक के अंक नहीं जोड़े हैं, इसलिए ऊपर की कोई पसंद यहाँ नीचे भी हो सकती है; यह फ़ोन टेस्ट का नतीजा नहीं है।" if hi else
                        "The score comes from specifications, not price. An amount appears only if we saw it in the last seven days; "
                        "otherwise the link opens the store page. Every phone here was under ₹30,000 at our last check. "
                        "Select ⓘ to see the eight scoring factors and their evidence. Unconfirmed specs earn no points, so a pick above can rank lower here; "
                        "these scores are not hands-on test results.")
        body += (f'<section class="answer-numbers" id="{compare_id}"><h2>{heading}</h2>'
                 f'<p>{ranking_note}</p>'
                 + unified_30k.ranking_table(ranked, name_for=display_model_title, phone_url=score_phone, maker_url=maker_url, hi=hi)
                 + '</section>')
    elif battery_camera_en and rows:
        from python.battery_camera_20k_hi import table_spec
        history = glance_table(rows, focus['cols'], table_spec(spec), model_title, battery_camera_link,
                               focus['sort'], limit=len(rows), name_for=display_model_title,
                               format_cell=_camera_30k_en_cell)
        history = re.sub(r"<caption>.*?</caption>",
                         "<caption>Distinct models from dated budget records, ordered by battery capacity.</caption>",
                         history, count=1)
        body += battery_camera_20k_en.compare(compare_id, history)
    elif charger_box_en and rows:
        from python import charging_20k_en
        history = glance_table(rows, focus['cols'], spec, model_title, lambda c: _page_link(c, hi),
                               focus['sort'], limit=len(rows), name_for=display_model_title)
        history = re.sub(r"<caption>.*?</caption>",
                         "<caption>Distinct models from dated budget records, ordered by documented wired wattage. "
                         "Not confirmed means the saved research does not establish a value.</caption>",
                         history, count=1)
        history = re.sub(r">(—|–|-)</td>", ">Not confirmed</td>", history)
        body += charging_20k_en.compare(compare_id, history)
    elif charging_25k and rows:
        history = glance_table(rows, focus['cols'], spec, model_title,
                               charger_fit_link if charger_fit_hi else lambda c: _page_link(c,hi),
                               focus['sort'], hi, limit=15)
        history = re.sub(r">(—|–|-)</td>", ">पुष्टि नहीं हुई</td>" if hi else ">Not confirmed</td>", history)
        history = re.sub(r"<caption>.*?</caption>",
                         "<caption>सहेजे हुए मॉडल स्पेक्स; नया दाम सत्यापित नहीं।</caption>" if hi else
                         "<caption>Saved model specifications, not verified current prices.</caption>", history, count=1)
        body += charging_25k_picks.compare(hi, history[:history.rfind("</div>")+6])
    elif battery_priority and rows:
        archive = glance_table(rows, focus['cols'], spec, model_title,
                               lambda c: samsung_battery.ARCHIVE_SPECS.get(c["model_key"]) or _page_link(c,hi),
                               focus['sort'], hi, limit=15)
        archive = re.sub(r">(—|–|-)</td>", ">पुष्टि नहीं हुई</td>" if hi else ">Not confirmed</td>", archive)
        archive = re.sub(r"<caption>.*?</caption>",
                         "<caption>सहेजे हुए मॉडल स्पेक्स; वर्तमान दाम की पुष्टि नहीं।</caption>" if hi else
                         "<caption>Saved model specifications; not current price evidence.</caption>", archive, count=1)
        if len(rows) > 15:
            archive = archive[:archive.rfind("</div>")+6]
            archive += (f"<p>पहले 15 सहेजे रिकॉर्ड। बाकी {len(rows)-15} रिकॉर्ड "
                        '<a href="/hi/answers/coverage/">कवरेज पेज</a> पर हैं।</p>' if hi else
                        f'<p>First 15 saved records. See the other {len(rows)-15} in <a href="/answers/coverage/">answer coverage</a>.</p>')
        body += samsung_battery.comparison(hi, archive)
    elif compact_hi and rows:
        old = glance_table(rows, focus['cols'], spec, model_title, lambda c: compact.link(c) or _page_link(c, hi),
                           focus['sort'], hi, limit=15)
        old = old[:old.rfind("</div>")+6]
        old = re.sub(r"<caption>.*?</caption>",
                     "<caption>सहेजे हुए मॉडल स्पेक्स, स्क्रीन साइज़ के क्रम में। यह हाथ में फ़िट होने या आज के दाम की रैंकिंग नहीं है।</caption>",
                     old, count=1)
        old = re.sub(r">(—|–|-)</td>", ">पुष्टि नहीं हुई</td>", old)
        body += (f'<section class="answer-numbers" id="{compare_id}"><h2>पुराने स्क्रीन और बैटरी रिकॉर्ड</h2>'
                 + old + '<p><a href="/hi/answers/coverage/">बाकी मॉडल की कवरेज देखें</a>।</p>'
                 + compact.local_specs() + '</section>')
    elif camera_test_hi and rows:
        notes = number_notes(rows, focus['notes'], spec, model_title, hi)
        shots = glance_table(rows, focus['cols'], spec, model_title, camera_test_link, focus['sort'], hi)
        shots = re.sub(r"<caption>.*?</caption>",
                       "<caption>पहले 15 दर्ज मॉडल, मुख्य कैमरे में OIS वाले पहले। ये निर्माता के दर्ज स्पेक्स हैं, फ़ोटो की रैंकिंग नहीं।</caption>",
                       shots, count=1)
        shots = re.sub(r">(—|–|-)</td>", ">पुष्टि बाकी</td>", shots)
        if len(rows) > 15:
            shots = shots[:shots.rfind("</div>")+6] + (
                f'<p>बाकी {len(rows)-15} रिकॉर्ड की गिनती <a href="/hi/answers/coverage/">कवरेज पेज</a> पर देखें।</p>')
        body += (f'<section class="answer-numbers" id="{compare_id}"><h2>{esc(NUMBERS_HEADING[int(hi)])}</h2>'
                 + ('<ul>' + ''.join(f'<li>{esc(x)}</li>' for x in notes) + '</ul>' if notes else '')
                 + shots + '</section>')
    elif camera_video_hi and rows:
        overview = glance_table(rows, focus['cols'], spec, model_title, camera_video_link, focus['sort'], hi)
        overview = re.sub(r"<caption>.*?</caption>",
                          "<caption>पहले 15 सहेजे रिकॉर्ड। ये दर्ज कैमरा स्पेक्स हैं, फोटो या वीडियो की रैंकिंग नहीं।</caption>",
                          overview, count=1)
        overview = re.sub(r">(—|–|-)</td>", ">पुष्टि बाकी</td>", overview)
        if len(rows) > 15:
            overview = overview[:overview.rfind("</div>")+6] + (
                f'<p>बाकी {len(rows)-15} रिकॉर्ड की गिनती <a href="/hi/answers/coverage/">कवरेज पेज</a> पर देखें।</p>')
        body += f'<section class="answer-numbers" id="{compare_id}"><h2>कैमरा स्पेक्स की तुलना</h2>{overview}</section>'
    elif parents_hi and rows:
        body += parents_pilot.comparison(rows, spec, model_title, compare_id)
    elif band and rows:
        caption="दर्ज कीमत के घटते क्रम में" if hi else "Dated reference prices, highest first"
        def priced_name(c):
            ref=c["research_budget_reference"]
            return f'{display_model_title(c)} · ₹{ref["reference_price_inr"]:,.0f} ({readable_check_date(ref["checked_at"])})'
        table=glance_table(rows,focus['cols'],spec,model_title,lambda c:_page_link(c,hi),focus['sort'],hi,name_for=priced_name)
        table=re.sub(r'<caption>.*?</caption>',f'<caption>{caption}</caption>',table,count=1)
        table=re.sub(r">(—|–|-)</td>", ">पुष्टि नहीं हुई</td>" if hi else ">Not confirmed</td>", table)
        body += under25_band_check.band_check(hi)
        body+=f'<section class="answer-numbers" id="{compare_id}"><h2>{esc(NUMBERS_HEADING[int(hi)])}</h2>{table}</section>'
    elif charger_box_hi and rows:
        overview = glance_table(rows, focus['cols'], spec, model_title, charger_box_link, focus['sort'], hi)
        overview = re.sub(r'<caption>.*?</caption>',
                          '<caption>निर्माता के बताए वायर्ड वॉट के क्रम में। जहाँ जानकारी नहीं मिली, वहाँ पुष्टि बाकी है।</caption>',
                          overview, count=1)
        overview = re.sub(r'>(—|–|-)</td>', '>पुष्टि बाकी</td>', overview)
        body += f'<section class="answer-numbers" id="{compare_id}"><h2>फ़ोन की चार्जिंग क्षमता की तुलना</h2>{overview}</section>'
    elif battery_camera_hi and rows:
        history = glance_table(rows, focus['cols'], battery_camera_20k_hi.table_spec(spec), model_title, battery_camera_link,
                               focus['sort'], hi, limit=len(rows), name_for=display_model_title,
                               format_cell=battery_camera_20k_hi.cell)
        history = re.sub(r"<caption>.*?</caption>",
                         "<caption>पुराने बजट रिकॉर्ड वाले फ़ोन, बड़ी बैटरी पहले। ये आज के दाम नहीं हैं।</caption>",
                         history, count=1)
        body += battery_camera_20k_hi.compare(compare_id, history)
    elif simple_parents_hi and rows:
        overview = glance_table(rows, focus['cols'], spec, model_title, simple_parents_link, focus['sort'], hi)
        overview = re.sub(r'<caption>.*?</caption>',
                          '<caption>दर्ज बैटरी क्षमता के क्रम में पहले 15 रिकॉर्ड। जहाँ जानकारी नहीं मिली, वहाँ पुष्टि बाकी है।</caption>',
                          overview, count=1)
        overview = re.sub(r'>(—|–|-)</td>', '>पुष्टि बाकी</td>', overview)
        overview = re.sub(r'<p>\d+ और फोन भी शर्तें पूरी करते हैं; पूरी सूची सवालों की कवरेज पेज पर है।</p>',
                          '<p>बाकी रिकॉर्ड की गिनती <a href="/hi/answers/coverage/">कवरेज पेज</a> पर देखें।</p>',
                          overview, count=1)
        notes = number_notes(rows, focus['notes'], spec, model_title, hi)
        stats = ('<details><summary>सभी दर्ज मॉडल के आँकड़े</summary><ul>'
                 + ''.join(f'<li>{esc(item)}</li>' for item in notes) + '</ul></details>') if notes else ''
        body += f'<section class="answer-numbers" id="{compare_id}"><h2>बैटरी और स्क्रीन की तुलना</h2>{overview}{stats}</section>'
    elif rows and not samsung_pair:
        note_name = display_model_title
        notes=diff_notes(rows,focus['cols'],spec,note_name,hi) if 'diff' in focus['notes'] else number_notes(rows,focus['notes'],spec,note_name,hi,remaining=target_query)
        section_id=f' id="{compare_id}"'
        link = (samsung_series_link if samsung_series_hi else
                bgmi_hz_link if bgmi_hz_hi else
                gaming_upgrade_link if gaming_upgrade_hi else
                gaming_budget_link if gaming_budget_hi else
                camera_zoom_link if camera_zoom_hi else
                battery_carry_link if battery_carry_hi else
                ois_walk_link if ois_walk_hi else
                same_capacity_link if same_capacity_hi else
                timed_topup_link if timed_topup_hi else
                battery_workload_link if (battery_workload_hi or battery_service_hi or battery_total_hi) else lambda c: _page_link(c, hi))
        overview = glance_table(
            rows, focus['cols'], spec, model_title, link,
            focus['sort'] + (['diff'] if 'diff' in focus['notes'] else []), hi,
            limit=len(rows) if (charging or target_query) else 15,
            max_cols=5 if target_query else 3, name_for=display_model_title,
        )
        if not hi and norm(g["query"]) == CAMERA_30K_EN:
            def camera_table(group, caption):
                table = glance_table(group, focus['cols'], spec, model_title, link, focus['sort'],
                                     limit=len(group), name_for=display_model_title, format_cell=_camera_30k_en_cell)
                return re.sub(r"<caption>.*?</caption>", f"<caption>{esc(caption)}</caption>", table, count=1)
            overview = ('<p id="camera-ois-key"><strong>Main-camera OIS:</strong> Yes means the maker confirms it; '
                        'No means the maker explicitly lists no OIS; Not confirmed means we found no definitive maker statement. '
                        'Electronic stabilisation (EIS) alone does not establish OIS.</p>'
                        + camera_table(rows[:15], "Up to 15 documented models. Main-camera OIS first, then megapixels; neither is a camera-quality test."))
            if len(rows) > 15:
                overview += (f'<details id="camera-more"><summary>Show {len(rows)-15} more documented models</summary>'
                             + camera_table(rows[15:], "Remaining models with dated under-budget records.") + '</details>')
            overview += ('<p>Examples checked: <a href="https://www.oppo.com/in/smartphones/series-k/k13-turbo/">'
                         'OPPO India lists OIS for the K13 Turbo main camera</a>; '
                         '<a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-green-128gb-sm-a066blghins/">'
                         'Samsung India lists no rear OIS on the Galaxy A06 5G</a>.</p>')
        if camera_zoom_en:
            def zoom_table(group, caption):
                table = glance_table(group, focus['cols'], spec, model_title, link, focus['sort'],
                                     limit=len(group), name_for=display_model_title, format_cell=_camera_30k_en_cell)
                return re.sub(r"<caption>.*?</caption>", f"<caption>{esc(caption)}</caption>", table, count=1)
            notes = []
            ois_count = sum(_camera_30k_en_cell("ois", metric_value(c, "ois", spec)) == "Yes" for c in rows)
            overview = (f'<p>{len(rows)} distinct models with dated India budget records; {ois_count} have '
                        'maker-confirmed main-camera OIS. Not confirmed does not mean no. '
                        'Electronic stabilisation alone does not count as optical stabilisation.</p>'
                        + zoom_table(rows[:15], "First 15 models by main-camera megapixels, not photo quality."))
            if len(rows) > 15:
                overview += (f'<details id="camera-more"><summary>Show {len(rows)-15} more documented models</summary>'
                             + zoom_table(rows[15:], "Remaining models with dated India budget records.") + '</details>')
        if not hi and norm(g["query"]) == CAMERA_20K_EN:
            overview = glance_table(rows, focus['cols'], spec, model_title, link, focus['sort'], limit=len(rows),
                                    name_for=display_model_title, format_cell=_camera_30k_en_cell)
            overview = re.sub(r"<caption>.*?</caption>",
                              "<caption>All documented models in this dated shortlist. No means the maker "
                              "explicitly lists no OIS. Not confirmed is not evidence of absence.</caption>",
                              overview, count=1)
            overview += ('<p><a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-gray-64gb-sm-a066bzadins/">'
                         'Samsung India lists no rear OIS for the Galaxy A06 5G (4 GB / 64 GB)</a>.</p>')
            notes = [f"{sum(_camera_30k_en_cell('ois', metric_value(c, 'ois', spec)) == 'Yes' for c in rows)} "
                     f"of {len(rows)} distinct models have manufacturer-confirmed OIS in this shortlist."]
        if not hi and norm(g["query"]) == OIS_30K_EN:
            notes = []
            overview = glance_table(rows, focus['cols'], spec, model_title, link, focus['sort'], limit=len(rows),
                                    name_for=display_model_title, format_cell=_camera_30k_en_cell)
            overview = re.sub(r"<caption>.*?</caption>",
                              "<caption>Models with documented main-camera OIS and an under-₹30,000 dated India price. "
                              "Megapixel counts are not camera test scores.</caption>", overview, count=1)
        if charging and not hi:
            def table(group, caption):
                html = glance_table(group, focus["cols"], spec, model_title, link, focus["sort"],
                                    limit=len(group), name_for=display_model_title, format_cell=_camera_30k_en_cell)
                return re.sub(r"<caption>.*?</caption>", f"<caption>{esc(caption)}</caption>", html, count=1)
            fast = [card for card in rows if _charging_65w(card)]
            other = [card for card in rows if not _charging_65w(card)]
            notes = []
            overview = table(fast, "Start here: maker-rated wired charging of 65 W or more. Not measured charging times.") if fast else ""
            if other:
                overview += (f'<details id="charging-more"><summary>Show {len(other)} other documented models</summary>'
                             + table(other, "Below 65 W or not confirmed; not part of the fast-charge shortlist.")
                             + '</details>')
            overview += ('<p>Maker ratings: <a href="https://www.oppo.com/in/smartphones/series-reno/reno12/">'
                         'OPPO Reno12: 80 W SUPERVOOC</a> · <a href="https://in.nothing.tech/products/phone-3a">'
                         'Nothing Phone (3a): 50 W</a>.</p>')
        if not hi and norm(g["query"]) in BATTERY_CAPACITY_EN:
            overview = re.sub(r"<caption>.*?</caption>",
                              "<caption>Saved under-budget models, sorted by maker-listed battery capacity. "
                              "Charging watts are manufacturer ratings, not measured refill times.</caption>", overview, count=1)
            overview = re.sub(r">[–—-]</td>", ">Not confirmed</td>", overview)
            notes = []
        if same_capacity_en:
            notes = []
            overview = re.sub(r"<caption>.*?</caption>",
                              "<caption>One row per model. Sorted by listed battery capacity, not measured runtime.</caption>",
                              overview, count=1)
            overview = re.sub(r">[–—-]</td>", ">Not confirmed</td>", overview)
        if samsung_series_hi or camera_zoom_hi or battery_workload_hi or battery_service_hi or battery_total_hi or battery_carry_hi or same_capacity_hi:
            overview = re.sub(r'>(—|–|-)</td>', '>पुष्टि बाकी</td>', overview)
        if gaming_budget_hi or gaming_upgrade_hi or bgmi_hz_hi:
            overview = re.sub(r"<caption>.*?</caption>",
                              "<caption>तेज़ चिप वाले पहले, फिर ज़्यादा Hz वाले। चिप के वर्ग हमारे हैं, गेम टेस्ट नहीं। "
                              "बजट के रिकॉर्ड पुराने हैं, आज के दाम नहीं।</caption>", overview, count=1)
            overview = re.sub(r">(—|–|-)</td>", ">पुष्टि बाकी</td>", overview)
            overview = re.sub(r"<p>\d+ और फोन भी शर्तें पूरी करते हैं; पूरी सूची सवालों की कवरेज पेज पर है।</p>",
                              '<p>बाकी रिकॉर्ड की गिनती <a href="/hi/answers/coverage/">कवरेज पेज</a> पर देखें।</p>',
                              overview, count=1)
            notes = [item.replace("सबसे तेज़ वायर्ड चार्जिंग", "सबसे ज़्यादा दर्ज वायर्ड चार्जिंग वॉट")
                     for item in notes]
        if timed_topup_hi:
            overview = re.sub(r'<caption>.*?</caption>',
                              '<caption>पुराने बजट रिकॉर्ड वाले मॉडल, निर्माता के बताए अधिकतम वॉट के क्रम में। '
                              'ये मापे हुए चार्जिंग समय या आज के दाम नहीं हैं।</caption>', overview, count=1)
            overview = re.sub(r'>(—|–|-)</td>', '>पुष्टि नहीं हुई</td>', overview)
        if timed_topup_hi or battery_workload_hi or battery_service_hi or battery_total_hi or battery_carry_hi:
            notes = [item.replace("सबसे तेज़ वायर्ड चार्जिंग", "सबसे ज़्यादा दर्ज वायर्ड चार्जिंग वॉट")
                     for item in notes]
        body+=(f'<section class="answer-numbers"{section_id}><h2>{esc(NUMBERS_HEADING[int(hi)])}</h2>'
               +('<ul>'+''.join(f'<li>{esc(x)}</li>' for x in notes)+'</ul>' if notes else '')
               +overview+'</section>')
    if battery_camera_en:
        body += battery_camera_20k_en.BUDGET
    elif battery_camera_hi:
        body += battery_camera_20k_hi.BUDGET
    elif battery_priority:
        body += samsung_battery.next_step(hi)
    else:
        body+=_budget_step(g,rows,cards,hi,budget_extra=budget_extra)
    if not (target_query or samsung_pair):
        body+=f'<section id="answer-requirements"><h2>{"इस सवाल की शर्तें" if hi else "What we filtered for"}</h2>'+constraints(g,hi)+'</section>'
        if simple_parents_hi:
            body += (
                '<section id="answer-method"><h2>माँ-पापा के साथ फोन की तीन छोटी जाँचें</h2><ol>'
                '<li><strong>मैसेज पढ़वाएँ।</strong> <a href="https://support.google.com/accessibility/answer/11183305?hl=en-IN">अक्षर या स्क्रीन पर चीज़ों का आकार</a> बढ़ाकर उनका अपना WhatsApp खोलें। कुछ ऐप में असर अलग हो सकता है।</li>'
                '<li><strong>अपना नंबर मिलवाएँ।</strong> स्पीड डायल मिले तो अपना नंबर वहाँ रखें। नहीं तो <a href="https://support.google.com/contacts/answer/7280886?co=GENIE.Platform%3DAndroid&amp;hl=en">Google Contacts में पसंदीदा संपर्क</a> बनाकर देखें। कॉल की आवाज़ और एक हाथ की पकड़ भी पूछ लें।</li>'
                '<li><strong>लॉक स्क्रीन से घर का नंबर ढूँढें।</strong> अगर फोन में विकल्प मिले, उनकी सहमति से <a href="https://support.google.com/android/answer/9319337?hl=en-IN">आपातकालीन संपर्क</a> जोड़ें। फोन लॉक कर केवल देखें कि नंबर मिल रहा है; टेस्ट के लिए आपातकालीन सेवा को कॉल न करें।</li>'
                '</ol><p>मेनू फोन और Android वर्ज़न के हिसाब से बदल सकते हैं। लंबी सिक्योरिटी सपोर्ट ज़्यादा ज़रूरी है तो <a href="/hi/answers/long-software-updates-phone-under-18000-parents-ke-liye/">₹18,000 तक लंबे अपडेट वाले फोन</a> अलग से देखें।</p></section>'
            )
        elif camera_test_hi:
            body += (
                '<section id="answer-method"><h2>कम रोशनी में दो फ़ोटो लेकर मिलाएँ</h2>'
                '<p>दोनों फ़ोन में 1× वाला मुख्य कैमरा रखें। रोशनी और दूरी एक जैसी हों। फ्लैश और फ़िल्टर बंद रखें।</p><ol>'
                '<li><strong>पहली फ़ोटो: कोई स्थिर चीज़।</strong> किताब का कवर या कोई बारीक लिखावट लें। '
                'अगर अक्सर नाइट मोड इस्तेमाल करते हैं, तो यह फ़ोटो दोनों फ़ोन पर नाइट मोड से भी लें। '
                'ज़ूम करके देखें कि अक्षर साफ़ हैं या नहीं।</li>'
                '<li><strong>दूसरी फ़ोटो: कोई चलता हुआ व्यक्ति।</strong> किसी जान-पहचान वाले की इजाज़त लेकर, '
                'उन्हें उसी रोशनी में सामान्य रफ़्तार से चलने को कहें। दोनों फ़ोन के सामान्य फ़ोटो मोड में दो-तीन बार लें। '
                'जिसमें चेहरा बार-बार साफ़ आए, वह आपके लिए बेहतर विकल्प है।</li></ol>'
                '<p>OIS हाथ हिलने का असर कम करता है, सामने वाले की चाल नहीं रोकता। '
                '<a href="https://support.usa.canon.com/kb/s/article/ART174642">Canon: हिलते विषय की सीमा</a> · '
                '<a href="https://support.google.com/pixelcamera/answer/9708795?hl=en">Google: नाइट मोड में फ़ोन स्थिर रखें</a>।</p>'
                '</section>'
            )
        elif bgmi_hz_hi:
            body += (
                '<section id="answer-method"><h2>BGMI के लिए दो सबूत: मेनू और असली मैच</h2>'
                '<ol><li><strong>पहली जाँच: गेम का ग्राफ़िक्स मेनू।</strong> '
                'दुकान में डेमो मिले या किसी का टेस्ट देखें, तो पहले मॉडल और BGMI वर्ज़न मिलाएँ। '
                'अगर Smooth पर 90 FPS चाहिए, तो उसी सेटिंग पर 90 FPS का विकल्प देखें। '
                '<a href="https://bgmi.helpshift.com/hc/en/6-bgmi/faq/709-guide-on-enabling-90-fps/">'
                'BGMI की 90 FPS सहायता</a> के मुताबिक विकल्प दिखना ज़रूरी है। वह पूरे मैच का नतीजा नहीं है।</li>'
                '<li><strong>दूसरी जाँच: मैच के आख़िरी हिस्से का FPS।</strong> उसी फ़ोन और सेटिंग का '
                '20–30 मिनट का टेस्ट देखें, खासकर जब फ़ोन गरम हो चुका हो। '
                'अगर वीडियो में गेम का मापा FPS नहीं दिखता, तो उसे 90 FPS का सबूत न मानें। '
                '<a href="https://bgmi.helpshift.com/hc/en/6-bgmi/faq/626-why-am-i-experiencing-frame-drop/">'
                'BGMI की मदद: गर्मी में फ्रेम क्यों गिरते हैं</a>।</li></ol>'
                '<p>मिसाल के लिए, <a href="https://www.realme.com/in/realme-16x-5g/specs">realme India</a> '
                'ने 16x 5G की स्क्रीन के लिए अधिकतम 144 Hz लिखा है। इससे BGMI में 90 FPS या 120 FPS साबित नहीं होता। '
                'हमने इन फ़ोनों का BGMI FPS नहीं मापा है।</p></section>'
            )
        elif gaming_upgrade_hi:
            body += (
                '<section id="answer-method"><h2>₹30,000 से ₹40,000: ज़्यादा पैसे कब दें?</h2>'
                '<ol><li><strong>मैच के आख़िर में कम अटकना चाहिए।</strong> अगर आपका लक्ष्य 60 FPS है, '
                'तो दोनों फ़ोन पर वही गेम, वही ग्राफ़िक्स और 60 FPS की सेटिंग मिलाएँ। समीक्षा में सिर्फ़ औसत नहीं, '
                'आख़िरी दस मिनट में बार-बार आने वाली रुकावटें भी देखें। लगातार स्मूद खेले तो कम दाम वाला फ़ोन रख सकते हैं।</li>'
                '<li><strong>उतने ही FPS पर बेहतर ग्राफ़िक्स चाहिए।</strong> अगर दोनों Smooth पर ठीक चलते हैं, '
                'तो ज़्यादा पैसे देने का कारण तभी है जब महँगा फ़ोन आपकी पसंद के बेहतर ग्राफ़िक्स पर भी उतना स्मूद चले। '
                'फ़ोन का अलग गेम में टेस्ट या सिर्फ़ बेंचमार्क स्कोर इस बात का जवाब नहीं देगा।</li></ol>'
                '<p><strong>इसी सूची की मिसाल:</strong> <a href="https://www.vivo.com/in/products/param/t5-pro-5g">vivo T5 Pro 5G</a> '
                'में 144 Hz और Snapdragon 7s Gen 4 है। <a href="https://www.realme.com/in/realme-p4s-5g/specs">realme P4s 5G</a> '
                'में भी 144 Hz है, पर चिप Dimensity 7400 Ultra है। ये निर्माता के स्पेक्स हैं; इनसे किसी का आज का दाम '
                'या एक जैसे गेम में कौन बेहतर चलेगा, तय नहीं होता। '
                '<a href="/hi/answers/gaming-phone-under-30000/">₹30,000 से कम के गेमिंग विकल्प पहले देखें</a>।</p></section>'
            )
        elif gaming_budget_hi:
            body += (
                '<section id="answer-method"><h2>गेमिंग फ़ोन चुनने का क्रम: चिपसेट, गेम सेटिंग, फिर Hz</h2>'
                '<ol><li><strong>चिपसेट से शुरू करें।</strong> '
                '<a href="https://www.realme.com/in/realme-narzo-100-lite-5g/specs">realme India की स्पेक शीट</a> '
                'में NARZO 100 Lite 5G का 144 Hz डिस्प्ले और Dimensity 6300 है। '
                '<a href="https://www.realme.com/in/realme-p3-5g/specs">realme P3 5G</a> में 120 Hz और Snapdragon 6 Gen 4 है। '
                'पहले फ़ोन में ज़्यादा Hz है, पर इससे उसके गेम का प्रदर्शन तय नहीं होता।</li>'
                '<li><strong>अपने गेम में देखें।</strong> अगर BGMI में आपको Smooth पर 60 FPS चाहिए, तो उसी फ़ोन '
                'और मौजूदा गेम वर्ज़न का Graphics मेनू देखें। सिर्फ़ Game Mode या 60 FPS वाला विकल्प दिखने से '
                'पूरा मैच 60 FPS पर चलना साबित नहीं होता।</li>'
                '<li><strong>फिर स्क्रीन चुनें।</strong> अगर दोनों फ़ोन आपकी गेम सेटिंग ठीक से चला पाते हैं, '
                'तो स्क्रीन की चमक, हाथ में पकड़ और सही वेरिएंट का दाम देखकर चुनें। '
                'सिर्फ़ 144 Hz के लिए बजट न बढ़ाएँ।</li></ol>'
                '<p>ऊपर दोनों चिपसेट और स्क्रीन के आँकड़े निर्माता के हैं; हमने इन फ़ोनों का FPS नहीं मापा।</p></section>'
            )
        elif timed_topup_hi:
            body += (
                '<section id="answer-method"><h2>15 मिनट का ब्रेक मिलता है? ऐसे मिलाएँ चार्जिंग टेस्ट</h2>'
                '<ol><li><strong>शुरुआत एक जैसी हो।</strong> दोनों भारतीय मॉडलों के टेस्ट में 20% से 80% तक '
                'के मिनट देखें। सिर्फ़ 15 मिनट मिलते हैं तो देखें, 20% से शुरू करके दोनों में 15 मिनट बाद '
                'कितने प्रतिशत अंक बढ़े। 0% से 100% का समय इससे सीधे मत मिलाएँ।</li>'
                '<li><strong>चार्जर और हालात भी मिलाएँ।</strong> दोनों अपने बताए तेज़ चार्जर और केबल पर हों, '
                'कमरे का तापमान करीब-करीब एक हो और स्क्रीन बंद हो। एक फ़ोन गेम के बाद गर्म था और दूसरा '
                'ठंडा, तो उस टेस्ट से बराबरी का फैसला न करें।</li></ol>'
                '<p><strong>इसी पेज की मिसाल:</strong> <a href="https://www.mi.com/global/support/faq/details/KA-528016/">'
                'Xiaomi का 42 मिनट वाला 0%–100% दावा</a> ग्लोबल POCO X7 Pro के लिए है, भारतीय 6,550 mAh '
                'मॉडल का 20%–80% नतीजा नहीं। <a href="https://www.oppo.com/in/smartphones/series-k/k13-turbo/specs/">'
                'OPPO India की K13 Turbo स्पेक शीट</a> अधिकतम 80 W और 7,000 mAh बताती है। '
                'इन दोनों स्रोतों से यह तय नहीं होता कि छोटे ब्रेक में कौन ज़्यादा चार्ज होगा। '
                'हमने चार्जिंग समय नहीं मापा है।</p></section>'
            )
        elif charger_fit_hi:
            body += (
                '<section id="answer-method"><h2>घर का USB-C चार्जर है? नया लेने से पहले ये मिलाएँ</h2>'
                '<ol><li><strong>पहले चार्जर का लेबल देखें।</strong> वॉट के साथ PD, PPS, SUPERVOOC या HyperCharge '
                'जैसा नाम ढूँढें। फ़ोन की स्पेक शीट से मिलाएँ। पुराने लैपटॉप चार्जर पर 65 W लिखा हो, '
                'तो वह फ़ोन की पूरी स्पीड का प्रमाण नहीं है।</li>'
                '<li><strong>अडैप्टर और केबल को साथ में जाँचें।</strong> उसी वेरिएंट के बॉक्स में दोनों दर्ज हों तो '
                'सिर्फ़ ज़्यादा वॉट देखकर नया चार्जर न लें। घर का चार्जर इस्तेमाल करना है तो अपनी केबल से '
                'उस फ़ोन पर ढंग की स्पीड मिलने की पुष्टि करें। अगर फ़ोन चार्ज हो रहा है पर धीमा है, तो देख लें कि '
                'रात भर की चार्जिंग के लिए वह आपके काम का है या नहीं।</li></ol>'
                '<p><strong>इसी सूची से दो मिसालें:</strong> <a href="https://www.mi.com/global/support/faq/details/KA-528013/">Xiaomi की POCO X7 Pro सहायता</a> '
                'में 90 W HyperCharge के लिए Xiaomi का अपना चार्जिंग तरीका और अलग से USB PD संगतता दर्ज है। '
                'इससे किसी भी PD चार्जर पर 90 W की पुष्टि नहीं होती। '
                '<a href="https://www.realme.com/in/realme-p3-pro/specs">realme India</a> P3 Pro के लिए 80 W SUPERVOOC '
                'और सामान्य बॉक्स में 80 W अडैप्टर व USB-C केबल दर्ज करता है। '
                'ये कंपनियों की जानकारी है; हमने घर के अलग-अलग चार्जरों की स्पीड नहीं मापी है।</p></section>'
            )
        elif ip_guide_en:
            if ip_guide_en == IP_WATER_EN:
                title_ip = "Splashes or immersion? Pick the test that matches"
                example = ("IP64 covers a splash test, not immersion. If the exact phone lists both IP68 and IP69, "
                           "compare its immersion limits separately from its jet-test claim.")
            else:
                title_ip = "Compare the immersion limits, not just the IP68 badge"
                example = ("Open the India spec sheet for each finalist and find the test depth, duration and "
                           "water conditions. If either maker omits those details, don’t rank the two by "
                           "depth or time. Check whether liquid damage is excluded on the India warranty page.")
            body += (f'<section id="answer-method"><h2>{title_ip}</h2><p>{example}</p>'
                     f'<p><a href="{IP_IEC_GUIDE}">IEC: what phone IP ratings test</a> · '
                     '<a href="https://support.google.com/pixelphone/answer/7533279?hl=en-IN">'
                     'Google: why water resistance can decline</a></p></section>')
        elif same_capacity_en:
            body += (
                '<section id="answer-method"><h2>Two 5,000 mAh phones: how to compare runtime</h2>'
                '<p><a href="https://in.nothing.tech/products/cmf-phone-1">Nothing India lists CMF Phone 1 at 5,000 mAh</a>, '
                'as does <a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-gray-64gb-sm-a066bzadins/">'
                'Samsung India for Galaxy A06 5G</a>. Neither spec tells you which will last longer.</p>'
                '<p>Pick one test that matches your day. For video, look for the same clip, brightness and network. '
                'For maps or hotspot, look for the same route or data load and similar signal strength. '
                'Compare battery percentage used over the same time, not one phone’s standby time against the other’s video time. '
                'Coupon World did not run these tests.</p><p><a href="/seo/battery-mah-vs-real-runtime.html">Read the battery runtime guide</a>.</p></section>'
            )
        elif same_capacity_hi:
            body += (
                '<section id="answer-method"><h2>दोनों में 5,000 mAh है? स्क्रीन और अपना काम देखें</h2>'
                '<p>इसी सूची में <a href="https://in.nothing.tech/products/cmf-phone-1">CMF Phone 1</a> और '
                '<a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-gray-64gb-sm-a066bzadins/">Galaxy A06 5G</a> '
                'दोनों 5,000 mAh के हैं। CMF में 120 Hz AMOLED और Dimensity 7300 है; Samsung में 90 Hz LCD और Dimensity 6300। '
                'ये कंपनी के स्पेक हैं, ज़्यादा चलने वाले फ़ोन का फैसला नहीं।</p>'
                '<ol><li><strong>वीडियो और पढ़ना ज़्यादा है?</strong> समान रोशनी में वही वीडियो, वही वीडियो क्वालिटी '
                'और लगभग बराबर स्क्रीन चमक रखें। 120 Hz सिर्फ़ अधिकतम रेट है; हर वीडियो उस रेट पर नहीं चलता। '
                '<a href="https://support.google.com/pixelphone/answer/6090612?hl=en-IN">Google भी अपनी बैटरी गाइड में</a> '
                'ज़्यादा रिफ्रेश रेट घटाने का सुझाव देता है।</li>'
                '<li><strong>गेम ज़्यादा खेलते हैं?</strong> उसी गेम और उसके उसी ग्राफ़िक्स व FPS विकल्प पर दोनों के '
                'लंबे सेशन का बैटरी खर्च देखें। एक फ़ोन पर अलग FPS या सेटिंग हो, तो चिप का नाम देखकर निष्कर्ष न निकालें।</li></ol>'
                '<p>अपनी आदत से मिलता-जुलता, एक जैसी सेटिंग वाला स्वतंत्र टेस्ट देखें। '
                'सिर्फ़ AMOLED या चिप देखकर बैटरी के घंटे नहीं बता सकते। हमने इन दोनों का रनटाइम नहीं मापा है।</p></section>'
            )
        elif ois_walk_hi:
            body += (
                '<section id="answer-method"><h2>चलते हुए वीडियो बनाते हैं? 15 सेकंड की जाँच करें</h2>'
                '<ol><li><strong>सेटिंग एक जैसी रखें।</strong> दोनों फ़ोन पर पिछला 1× कैमरा और सामान्य वीडियो मोड खोलें। '
                'जिस रिज़ॉल्यूशन और फ़्रेम रेट पर आप रिकॉर्ड करेंगे, वही सेट करें। दोनों पर वही सेटिंग न मिले तो '
                'बराबरी की जाँच के लिए दोनों में मिलने वाला विकल्प चुनें।</li>'
                '<li><strong>वही रास्ता, वही चाल।</strong> दुकान में डेमो मिले तो दो बार उसी जगह से गुज़रें। '
                'वीडियो में दरवाज़े की सीधी लाइन देखें: हर कदम पर फ़्रेम कितना उछलता है? '
                'अलग स्थिर वीडियो मोड हो तो उसे भी आज़माएँ। इलेक्ट्रॉनिक स्थिरीकरण (EIS) से फ़्रेम कुछ कट सकता है। '
                'अगर साथ चल रहे व्यक्ति का चेहरा धुंधला है, तो सिर्फ़ OIS उसे साफ़ नहीं कर देगा।</li></ol>'
                '<p><strong>स्पेक कैसे पढ़ें:</strong> <a href="https://www.oppo.com/in/smartphones/series-reno/reno12/specs/">OPPO India</a> '
                'Reno12 पर पिछले कैमरे की 4K/30 FPS रिकॉर्डिंग के साथ EIS/OIS दर्ज करता है। '
                '<a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a36-5g-awesome-black-128gb-sm-a366ezkjins/">Samsung India</a> '
                'Galaxy A36 5G पर पिछले कैमरे का OIS और 4K/30 FPS अलग-अलग दर्ज करता है; '
                'इससे किसी अलग स्थिर वीडियो मोड की पुष्टि नहीं होती। हमने चलकर दोनों फ़ोनों की रिकॉर्डिंग नहीं मापी है।</p></section>'
            )
        elif battery_carry_hi:
            body += (
                '<section id="answer-method"><h2>बड़ी बैटरी वाला फ़ोन जेब में कैसा लगेगा?</h2>'
                '<p>इसी सूची में <a href="https://www.realme.com/in/realme-p4x-5g/specs">realme P4x 5G</a> की '
                '7,000 mAh बैटरी है। फ़ोन करीब 208 ग्राम और 8.39 mm मोटा है। '
                '<a href="https://www.realme.com/in/realme-narzo-100x-5g/specs">realme NARZO 100x 5G</a> में '
                '8,000 mAh है; फ़ोन करीब 224 ग्राम और 8.8 mm मोटा है। '
                'ये निर्माता के आँकड़े हैं: बैटरी की सामान्य क्षमता और बिना केस का वज़न व आकार।</p>'
                '<p>दुकान में दोनों मिलें तो अपनी तरह का केस लगाकर उसी जेब में रखें जिसमें रोज़ फ़ोन रखते हैं। '
                'बैठकर देखें कि किनारा चुभता तो नहीं, और एक हाथ से निकालकर देखें। '
                'बड़ी बैटरी के लिए करीब 16 ग्राम ज़्यादा उठाना आपको ठीक लगे, तभी उसे प्राथमिकता दें। '
                '1,000 mAh ज़्यादा होना, चलने के घंटे तय नहीं करता।</p></section>'
            )
        elif samsung_series_hi:
            body += (
                '<section id="answer-method"><h2>M17 या M17e? नाम मिलता है, स्क्रीन और कैमरा नहीं</h2>'
                '<p>अगर दुकानदार कहे कि दोनों में 50 MP कैमरा और छह साल के सिक्योरिटी अपडेट हैं, तो एक बार पूरा नाम देख लें। '
                'नाम के आखिर का छोटा सा <strong>e</strong> यहाँ मायने रखता है।</p><ul>'
                '<li><strong>घर के अंदर फ़ोटो ज़्यादा लेते हैं?</strong> '
                '<a href="/hi/phones/samsung-galaxy-m17-5g/">Galaxy M17 5G</a> में FHD+ Super AMOLED और मुख्य कैमरे में OIS है। '
                'OIS हाथ हिलने का असर कम कर सकता है, लेकिन चलते बच्चे को साफ़ दिखाने की गारंटी नहीं। '
                '<a href="https://news.samsung.com/in/samsung-launches-galaxy-m17-5g-with-segment-first-ois-camera-enhanced-durability-ai-features-in-india">Samsung India का M17 स्रोत</a>।</li>'
                '<li><strong>मुख्य काम कॉल और मैसेज है?</strong> '
                '<a href="/hi/phones/samsung-galaxy-m17e-5g/">Galaxy M17e 5G</a> में HD+ LCD है और Samsung की स्पेक शीट के मुताबिक पीछे के कैमरे में OIS नहीं है। '
                'अगर खरीदते समय यह सस्ता पड़े और आपको AMOLED या OIS की ज़रूरत न हो, तभी इसे प्राथमिकता दें। '
                '<a href="https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m17e-5g-blitz-blue-128gb-sm-m076blbbins/">Samsung India का M17e स्रोत</a>।</li>'
                '<li><strong>बजट और कम करना है?</strong> '
                '<a href="/phones/all/#samsung-galaxy-f06-5g">Galaxy F06 5G</a> देखते समय जान लें कि '
                'Samsung ने चार साल के सिक्योरिटी अपडेट घोषित किए हैं, छह नहीं। '
                '<a href="https://news.samsung.com/in/samsung-launches-galaxy-f06-5g-its-most-affordable-5g-smartphone-in-india">Samsung India का F06 स्रोत</a>।</li></ul>'
                '<p>दुकान में दोनों M17 मिलें तो एक ही फोटो और उसी बारीक लिखावट को दोनों स्क्रीन पर देखें। '
                'ऑनलाइन ले रहे हैं तो पैसे देने से पहले लिस्टिंग और ऑर्डर में पूरा मॉडल नाम मिलाएँ। '
                'अपडेट की अवधि खरीद की तारीख से नए सिरे से शुरू नहीं होती।</p></section>'
            )
        elif battery_total_hi:
            body += (
                '<section id="answer-method"><h2>चार्जर जोड़ने के बाद भी ₹20,000 से कम?</h2>'
                '<p><strong>हिसाब:</strong> अपना PIN डालकर फ़ोन का चेकआउट वाला कुल दाम देखें। '
                'डिलीवरी पहले से जुड़ी है तो दोबारा न जोड़ें। '
                'बॉक्स में सही अडैप्टर मिले या आपके पास काम करने वाला अडैप्टर है, तो चार्जर का खर्च ₹0 रखें। '
                'वरना जिस अडैप्टर को खरीदना है, उसका असली दाम जोड़ें।</p>'
                '<p><strong>सिर्फ़ हिसाब की मिसाल:</strong> ₹19,500 का चेकआउट और ₹600 का नया चार्जर = ₹20,100। '
                '₹19,900 का फ़ोन, जिसके साथ सही चार्जर है, तब ₹200 सस्ता पड़ता है। '
                'पहले फ़ोन के लिए घर का चार्जर काम करे तो वही ₹19,500 वाला सस्ता है। ये किसी फ़ोन के ऑफ़र नहीं हैं।</p>'
                '<p><strong>इसी सूची से:</strong> <a href="https://www.realme.com/in/realme-p3-5g/specs">realme India</a> '
                'P3 5G के सामान्य बॉक्स में 45 W अडैप्टर दर्ज करता है। '
                'फ़ोन की चार्जिंग के वॉट देखकर बॉक्स का अंदाज़ा न लगाएँ; जिस विक्रेता से ले रहे हैं उसका पैक देखें।</p>'
                '</section>'
            )
        elif battery_service_hi:
            body += (
                '<section id="answer-method"><h2>फ़ोन कई साल रखना है? बैटरी बदलवाने का पूरा खर्च पूछें</h2>'
                '<p>जिन दो फ़ोनों पर बात अटकी है, उनका पूरा मॉडल नाम या मॉडल नंबर पास रखें। '
                '<a href="https://www.vivo.com/in/support/accessory">vivo India के पार्ट्स</a> और '
                '<a href="https://www.realme.com/in/support/spare-parts-price">realme India के पार्ट्स</a> '
                'से शुरुआत करें। दोनों के पन्ने पार्ट और सर्विस के खर्च को अलग समझने में मदद करते हैं।</p><ol>'
                '<li><strong>पहले अपने शहर में पूछें:</strong> इस मॉडल की असली बैटरी अभी मिल सकती है या मँगवानी पड़ेगी? '
                'स्टॉक नहीं है तो कितना इंतज़ार बताया जा रहा है?</li>'
                '<li><strong>फिर पूरा बिल पूछें:</strong> वारंटी के बाहर बैटरी, लगाने का शुल्क और टैक्स मिलाकर कितना पड़ेगा? '
                'नई बैटरी पर अलग वारंटी है या नहीं, यह भी पूछें।</li></ol>'
                '<p>वेबसाइट पर पार्ट का दाम दिखना, आपके शहर में उसका स्टॉक या भविष्य की उपलब्धता पक्की होना नहीं है। '
                'दोनों फ़ोन आज आपके काम के हों तो सर्विस और पूरे खर्च के जवाब से फैसला करें।</p></section>'
            )
        elif battery_workload_hi:
            body += (
                '<section id="answer-method"><h2>अपने दिन का सबसे भारी काम चुनें</h2>'
                '<ul><li><strong>रोज़ रास्ते में मैप चलाते हैं?</strong> दोनों फ़ोन पर एक जैसा रास्ता, '
                'नेटवर्क और लगभग बराबर स्क्रीन चमक रखें। उतनी ही देर मैप चलाकर देखें कि बैटरी कितने प्रतिशत अंक गिरी।</li>'
                '<li><strong>लैपटॉप के लिए हॉटस्पॉट चाहिए?</strong> दोनों पर एक ही जगह, उसी नेटवर्क और उसी लैपटॉप से '
                'उतनी ही देर एक जैसा काम करें। फ़ोन की स्क्रीन बंद रखें, ताकि स्क्रीन का खर्च अलग रहे।</li></ul>'
                '<p>दोनों की जाँच लगभग एक जैसे शुरुआती चार्ज से करें। दुकान में जाँच नहीं कर सकते तो '
                'अपने काम जैसा स्वतंत्र टेस्ट ढूँढें। छोटी जाँच से पूरे दिन के घंटे न निकालें। '
                '<a href="https://support.google.com/pixelphone/answer/6090612?hl=en-in">Google की बैटरी सहायता</a> '
                'स्क्रीन की चमक और हॉटस्पॉट को बैटरी खर्च से जोड़ती है।</p></section>'
            )
        elif camera_zoom_en:
            body += (
                '<section id="answer-method"><h2>Optical zoom, sensor crop or ultrawide?</h2><ul>'
                '<li><strong>Stage or portraits:</strong> From your usual distance, compare faces or signs at 2×. '
                '<a href="https://in.nothing.tech/products/phone-3a">Nothing India</a> lists a separate 2× optical '
                'telephoto on Phone (3a). <a href="https://www.mi.com/in/product/redmi-note-15-5g/faq/">Xiaomi India</a> '
                'lists 3× in-sensor zoom on Redmi Note 15 5G. A zoom button does not prove a second zoom lens.</li>'
                '<li><strong>Groups indoors:</strong> Try the ultrawide when you cannot step back. Examine faces near '
                'the edges, not just the centre. Nothing India lists an 8 MP ultrawide on Phone (3a); '
                '<a href="https://www.oppo.com/in/smartphones/series-reno/reno12/specs/">OPPO India</a> lists an 8 MP '
                'ultrawide on Reno12 5G. These are hardware examples, not test results.</li>'
                '<li><strong>Low light:</strong> OIS reduces hand shake, not the motion of a child or pet. '
                'Compare real photos of a moving subject in similar light before deciding.</li></ul>'
                '<p>Further OIS sources: <a href="https://support.google.com/pixelphone/answer/7158570?hl=en-IN">Google Pixel 7a</a> · '
                '<a href="https://www.oneplus.in/12r/specs">OnePlus 12R India</a> · '
                '<a href="https://www.lavamobiles.com/smartphones/agni-4">Lava Agni 4</a>.</p></section>'
            )
        elif camera_zoom_hi:
            body += (
                '<section id="answer-method"><h2>ज़ूम चाहिए या चौड़ा फ़्रेम?</h2>'
                '<ul><li><strong>स्टेज या दूर से पोर्ट्रेट:</strong> जहाँ से आप सच में फ़ोटो लेंगे, वहीं खड़े होकर 2× पर चेहरा या लिखावट देखें। '
                'स्पेक में अलग 2× टेलीफ़ोटो कैमरा खोजें; स्क्रीन पर 2× बटन होना अपने आप में अलग लेंस का प्रमाण नहीं है।</li>'
                '<li><strong>कमरे में ग्रुप फ़ोटो:</strong> पीछे हटने की जगह नहीं है तो अल्ट्रावाइड आज़माएँ। '
                'देखें कि दोनों किनारों पर खड़े लोगों के चेहरे कैसे दिखते हैं।</li></ul>'
                '<p>इसी सूची में <a href="/hi/phones/nothing-phone-3a/">Nothing Phone (3a)</a> एक उदाहरण है। '
                '<a href="https://in.nothing.tech/products/phone-3a">Nothing India</a> अलग 2× ऑप्टिकल ज़ूम वाला टेलीफ़ोटो '
                'और 8 MP अल्ट्रावाइड दर्ज करता है। यह लेंस का प्रमाण है, हमारे कैमरा टेस्ट का नतीजा नहीं।</p></section>'
            )
        elif battery_camera_hi:
            body += battery_camera_20k_hi.METHOD
        elif charger_box_hi:
            body += (
                '<section id="answer-method"><h2>फ़ोन के वॉट और बॉक्स के चार्जर का मिलान</h2>'
                '<p>पहले स्पेक में फ़ोन की अधिकतम वायर्ड चार्जिंग देखें। फिर उसी भारतीय पैक की बॉक्स सूची में अडैप्टर और उसकी रेटिंग देखें। '
                'सिर्फ़ केबल मिलना और पावर अडैप्टर मिलना अलग बातें हैं।</p><ul>'
                '<li><strong>realme P3 5G:</strong> <a href="https://www.realme.com/in/realme-p3-5g/specs">realme India</a> '
                'फ़ोन के लिए 45 W और बॉक्स में 45 W अडैप्टर, दोनों लिखता है।</li>'
                '<li><strong>vivo T4x 5G:</strong> <a href="https://www.vivo.com/in/products/param/t4x-5g">vivo India</a> '
                'फ़ोन की चार्जिंग 44 W बताता है और बॉक्स में चार्जर सूचीबद्ध करता है। उसी बॉक्स सूची में चार्जर के वॉट अलग से नहीं लिखे हैं।</li>'
                '</ul><p>ये निर्माता की सामान्य पैक सूचियाँ हैं। जिस विक्रेता से ले रहे हैं, उसके पैक की “In the Box” जानकारी मिलाएँ। '
                'वॉट न लिखे हों तो बॉक्स या अडैप्टर का लेबल देखकर ही मानें।</p></section>'
            )
        elif not hi and norm(g["query"]) == BATTERY_20K_EN:
            body += ('<section id="answer-method"><h2>Choose for your day, not the biggest number</h2><ul>'
                     '<li><strong>Away from a plug:</strong> Compare similar-use runtime, brightness and network. '
                     '<a href="https://www.oneplus.in/n6-lite/specs">OnePlus India</a> and '
                     '<a href="https://www.realme.com/in/realme-narzo-100-lite-5g/specs">realme India</a> list 7,000 mAh typical '
                     'for their two models, but the OnePlus is 4G and the realme supports 5G.</li>'
                     '<li><strong>Short charging breaks:</strong> '
                     '<a href="https://www.oppo.com/in/smartphones/series-k/k14x-5g/specs/">OPPO K14x 5G</a>, '
                     '<a href="https://www.oppo.com/in/smartphones/series-a/a5-5g/specs/">OPPO A5 5G</a> and '
                     '<a href="https://www.realme.com/in/realme-p3-5g/specs">realme P3 5G</a> list up to 45 W. '
                     'Compare measured 20–80% times with compatible equipment, not just the equal ratings.</li></ul></section>')
        elif not hi and norm(g["query"]) == BATTERY_30K_EN:
            body += ('<section id="answer-method"><h2>Choose between capacity and short top-ups</h2><ul>'
                     '<li><strong>Largest listed capacity:</strong> '
                     '<a href="https://www.realme.com/in/realme-narzo-100x-5g/specs">NARZO 100x 5G</a> and '
                     '<a href="https://www.realme.com/in/realme-p4r-5g/specs">P4R 5G</a> tie at 8,000 mAh typical and 45 W.</li>'
                     '<li><strong>Middle ground:</strong> '
                     '<a href="https://www.iqoo.com/in/products/param/z11x">iQOO Z11x</a> and '
                     '<a href="https://www.vivo.com/in/products/param/t5x?id=819">vivo T5x 5G</a> list 7,200 mAh and 44 W.</li>'
                     '<li><strong>Short breaks:</strong> '
                     '<a href="https://www.oppo.com/in/smartphones/series-k/k13-turbo/specs/">OPPO K13 Turbo</a> lists '
                     '7,000 mAh and up to 80 W SUPERVOOC. Check the adapter and cable, then compare measured 20–80% top-ups '
                     'under similar conditions.</li></ul></section>')
        elif not hi and norm(g["query"]) == OIS_30K_EN:
            body += ('<section id="answer-method"><h2>Pick the sample that matches your use</h2><ul>'
                     '<li><strong>Night streets or still portraits:</strong> Compare handheld 1× photos from both phones '
                     'in similar light. Look at fine detail, noise and skin tones.</li>'
                     '<li><strong>Children, pets or sports:</strong> Compare a moving subject, not a night skyline. '
                     'Look for a shutter fast enough to freeze movement.</li>'
                     '<li><strong>Video:</strong> Test the lens and settings you will actually use. '
                     'For example, <a href="https://www.oppo.com/in/smartphones/series-reno/reno12/specs/">OPPO India lists 4K at 30 fps for the Reno12 rear camera</a>. '
                     'A rear-camera mode does not guarantee the same setting for each lens.</li></ul>'
                     '<p><a href="/answers/ois-camera-phone-under-25000/">See the tighter ₹25,000 OIS shortlist</a>.</p></section>')
        elif not hi and norm(g["query"]) == CAMERA_20K_EN:
            body += (
                '<section id="answer-method"><h2>Three shots to compare before buying</h2><ol>'
                '<li><strong>Indoor faces:</strong> Compare a moving person under the same light with the rear 1× camera. '
                'OIS can steady your hands, but it cannot freeze the person.</li>'
                '<li><strong>Documents and QR codes:</strong> Use the main camera to check how quickly it focuses '
                'and whether small print is legible.</li>'
                '<li><strong>Video calls:</strong> Try the front camera under the light you normally call in. '
                'Check exposure and whether your face stays clear as you move.</li></ol>'
                '<p>If optical stabilisation is essential, use the <a href="/answers/ois-camera-phone-under-25000/">'
                'under-₹25,000 OIS comparison</a> and check the exact variant’s retailer price before stretching your budget.</p></section>'
            )
        elif battery_camera_en:
            body += battery_camera_20k_en.METHOD
        elif charger_box_en:
            from python import charging_20k_en
            body += charging_20k_en.METHOD
        elif camera_video_hi:
            body += (
                '<section id="answer-method"><h2>ग्रुप वीडियो चाहिए? पहले लेंस, फिर वीडियो सेटिंग देखें</h2><ol>'
                '<li><strong>वीडियो मोड में 1× खोलें।</strong> कमरे में पीछे हटने की जगह नहीं है तो देखें कि अलग अल्ट्रावाइड विकल्प मिलता है या नहीं। '
                'सिर्फ़ दूसरा कैमरा दिखने से अल्ट्रावाइड न मानें।</li>'
                '<li><strong>अब उसी लेंस पर रिज़ॉल्यूशन और फ़्रेम रेट मिलाएँ।</strong> 1080p या 4K और 30 या 60 FPS जो चाहिए, चुनें। '
                'अगर लेंस बदलने पर कोई विकल्प गायब हो जाए तो जिस मोड में वीडियो बनाना है, उसी का नतीजा मानें।</li></ol>'
                '<p><strong>इसी सूची से मिसाल:</strong> '
                '<a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-green-64gb-sm-a066blgdins/">Samsung India</a> '
                'Galaxy A06 5G (4/64 GB) के लिए 1080p/30 FPS दर्ज करता है। '
                '<a href="https://www.oppo.com/in/smartphones/series-a/a5-5g/specs/">OPPO India</a> A5 5G के पिछले कैमरे में '
                '1080p/30 और 60 FPS बताता है। उसका दूसरा कैमरा मोनोक्रोम है, अलग अल्ट्रावाइड नहीं। '
                'ये कंपनियों के बताए मोड हैं, हमारी वीडियो क्वालिटी की रैंकिंग नहीं।</p></section>'
            )
        else:
            body+=f'<section id="answer-method"><h2>{"फ़ैसला कैसे करें" if hi else "How to decide"}</h2><p>{esc(ADVICE[topic(g)][int(hi)])}</p></section>'
    from python.coupon_world_audit13 import samsung_content, samsung_faq, fiveg_faq
    if samsung_pair:
        body += samsung_content(hi)
    faq = samsung_faq(hi) if samsung_pair else faq_html(focus,hi)
    if battery_camera_en:
        faq = battery_camera_20k_en.FAQ
    if battery_camera_hi:
        faq = battery_camera_20k_hi.FAQ
    if charger_box_en:
        from python import charging_20k_en
        faq = charging_20k_en.FAQ
    if not hi and norm(g["query"]) == OIS_30K_EN:
        faq = ('<section class="answer-faq"><h2>Questions people ask about this</h2>'
               '<details><summary>Does OIS freeze a moving person?</summary><p>No. OIS steadies the camera. '
               'Better light and a faster shutter are more useful for freezing movement.</p></details>'
               '<details><summary>Is a higher megapixel count always better?</summary><p>No. More pixels can help with '
               'cropping in good light, but the lens, sensor, processing and lighting matter as well.</p></details>'
               '<details><summary>What if the maker lists only EIS?</summary><p>Electronic stabilisation is not confirmation '
               'of optical stabilisation. It can help with video, but we do not count it as OIS.</p></details></section>')
    if not hi and norm(g["query"]) == CAMERA_20K_EN:
        faq = faq.replace(esc("Look at the 'what ₹5,000 more adds' section below. If it adds phones with OIS that aren't here, the stretch may be worth it for you."),
                          'If main-camera OIS is non-negotiable, compare the '
                          '<a href="/answers/ois-camera-phone-under-25000/">documented OIS models under ₹25,000</a>. '
                          'Check the exact variant price and compare indoor samples before spending more.')
    if bgmi_hz_hi:
        focus = dict(focus, faq=[
            (*focus["faq"][0][:3], "पहले जिस ग्राफ़िक्स सेटिंग पर खेलते हैं, वही चुनें। फिर वहाँ दिए FPS विकल्प देखें; दूसरी ग्राफ़िक्स सेटिंग पर सूची अलग हो सकती है।"),
            (*focus["faq"][1][:3], "हाँ, फ़ोन गरम हो सकता है। गर्मी के साथ फ्रेम गिर भी सकते हैं; सिर्फ़ स्क्रीन का Hz देखकर इसका पता नहीं चलता।"),
        ])
        faq = faq_html(focus, hi)
    if camera_test_hi:
        faq = faq.replace("ट्यूबलाइट में अंदर की एक फोटो, किसी चलते बच्चे या पालतू की एक फोटो, और चलते हुए छोटा वीडियो लें। उन्हें उसी फोन और अपने अभी के फोन पर मिलाएँ।",
                          'फ़ोटो के लिए <a href="#answer-method">ऊपर वाली दो-फ़ोटो जाँच</a> करें। वीडियो ज़रूरी है तो चलते हुए छोटी क्लिप भी लें और चेहरा, फ्रेम का हिलना और आवाज़ देखें।')
    if charging and not hi:
        faq = ('<section class="answer-faq"><h2>Questions people ask about charging</h2>'
               '<details><summary>Will my 65 W USB-C charger deliver 65 W to the phone?</summary>'
               '<p>Not necessarily. The phone, adapter and cable need to support the same charging mode. '
               'A compatible lower-power mode may charge more slowly.</p></details>'
               '<details><summary>Does 80 W charge faster than 65 W?</summary><p>Not always. Compare the same '
               'battery interval on the exact models with compatible equipment, at similar temperatures.</p></details>'
               '<details><summary>Do I need to buy an adapter?</summary><p>Check the India box contents for '
               'your variant. If the right adapter or cable is extra, add that cost before comparing prices.</p></details></section>')
    if ois_walk_hi:
        faq = faq.replace(
            "कम रोशनी और चलती चीज़ों के लिए आमतौर पर हाँ। OIS हाथ हिलने से आने वाला धुंधलापन कम करता है; ज़्यादा मेगापिक्सल से ज़्यादातर फाइल बड़ी होती है। दोनों दिखाए गए हैं ताकि आप तौल सकें।",
            "कम रोशनी में स्थिर चीज़ की फ़ोटो लेते समय OIS हाथ हिलने का असर कम कर सकता है। दौड़ते बच्चे की फ़ोटो में यह बच्चे की चाल नहीं रोकता। ज़्यादा मेगापिक्सल अपने आप बेहतर फ़ोटो की गारंटी नहीं हैं।",
        ).replace("हम अंदाज़ा नहीं लगाते, खाली छोड़ते हैं;", "जहाँ पुष्टि नहीं हुई, हमने वही लिखा है;")
    if parents_hi:
        faq = faq.replace("हम अंदाज़ा नहीं लगाते, खाली छोड़ते हैं।", "जहाँ पुष्टि नहीं हुई, हमने वही लिखा है।")
    if target_query:
        faq += fiveg_faq(hi)
    if battery_priority:
        faq = samsung_battery.faq(faq, hi)
    body+=f'<div id="answer-faq" class="answer-faq-wrap">{faq}</div>'
    if rows and not (target_query or samsung_pair):
        shown=len(rows) if expanded else (min(len(rows),4) if norm(g["query"]) == "5g mobile under 30000" else min(len(rows),6))
        all_shown=shown==len(rows)
        heading=(("इस फोन की पूरी जानकारी" if shown==1 else "दोनों फोन की पूरी जानकारी" if shown==2 else "सभी "+str(shown)+" फोन की पूरी जानकारी") if hi else ("Full sourced specs for this phone" if shown==1 else "Full sourced specs for both phones" if shown==2 else "Full sourced specs for all "+str(shown)+" phones")) if all_shown else ("पहले "+str(shown)+" फोन की पूरी जानकारी" if hi else "Full sourced specs for the first "+str(shown))
        if same_capacity_en:
            heading = f"Sourced specifications for {len(rows)} dated variant records"
        if battery_priority:
            heading = "शोध के पुराने मॉडल रिकॉर्ड" if hi else "Saved model research"
        section_id=f' id="{section_prefix}-models"' if guide else ''
        if battery_priority:
            body += '<details class="answer-price-archive"><summary>' + esc(heading) + '</summary>'
        body+=(f'<section{section_id}><h2>{esc(heading)}</h2>'
               +f'<p>{"ऊपर वाले क्रम में। हर लाइन निर्माता के पेज से जुड़ी है। स्टोर लिंक खोज के लिए हैं, पक्के ऑफ़र नहीं; ख़रीदने से पहले मेमोरी, कीमत, स्टॉक और डिलीवरी विक्रेता पर जाँचें।" if hi else "In the order above. Every row links to the maker page. Store links are searches, not verified offers; confirm memory, price, stock and delivery at the retailer."}</p>'
               +''.join(model_card(c,hi,focus['cols'],band,spec_destination=parents_pilot.link(c) if parents_hi else
                                    (samsung_series_link(c) if samsung_series_hi else
                                     bgmi_hz_link(c) if bgmi_hz_hi else
                                     gaming_upgrade_link(c) if gaming_upgrade_hi else
                                     gaming_budget_link(c) if gaming_budget_hi else
                                     samsung_battery.ARCHIVE_SPECS.get(c["model_key"]) if battery_priority else
                                     compact.link(c) if compact_hi else
                                     simple_parents_link(c) if simple_parents_hi else
                                     camera_test_link(c) if camera_test_hi else
                                     camera_video_link(c) if camera_video_hi else
                                     battery_carry_link(c) if battery_carry_hi else
                                     ois_walk_link(c) if ois_walk_hi else
                                     same_capacity_link(c) if same_capacity_hi else
                                     charger_fit_link(c) if charger_fit_hi else
                                     timed_topup_link(c) if timed_topup_hi else None))
                        for c in rows[:shown])+'</section>')
        if battery_priority:
            body += '</details>'
    body+='<section id="answer-checks"><h2>'+('पैसे देने से पहले' if hi else 'Before paying')+'</h2><p>'+('बैंक कार्ड, एक्सचेंज और मेंबरशिप वाली छूट शर्तों के साथ आती है, इसलिए बिना छूट वाली कीमत भी मिलाएँ। ऊपर की कोई भी कीमत तारीख़ वाली पुरानी जानकारी है, आज का ऑफ़र नहीं।' if hi else 'Bank-card, exchange and membership discounts come with conditions, so compare the price without them too. Any price above is a dated reference, not today\'s offer.')+'</p></section>'
    sources=[] if not hi and (norm(g["query"]) in BATTERY_CAPACITY_EN or same_capacity_en) else _relevant_sources(g,rows,focus)
    if battery_camera_hi:
        sources = battery_camera_20k_hi.SOURCES
    if sources:
        body+=(f'<section><h2>{"इस जवाब के लिए देखे गए स्रोत" if hi else "Background sources for this answer"}</h2><ul>'
               +''.join(f'<li><a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a></li>' for label,url in sources)+'</ul></section>')
    if existing:
        body+=f'<p><a href="{("/hi" if hi else "")+existing}">{"इस बजट की पूरी गाइड पढ़ें" if hi else "Read the established budget guide"}</a></p>'
    return body

GAMING_CHIP_META = {
    "phone for bgmi under 30000": (
        "BGMI phones under ₹30,000 with the stronger chips first, not the highest Hz. Battery and refresh rate beside each, and the two in-game checks to make.",
        "₹30,000 तक BGMI के लिए तेज़ चिप वाले फ़ोन पहले, सिर्फ़ 144 Hz वाले नहीं। गेम में 90 FPS का विकल्प और लंबे मैच का टेस्ट कैसे देखें।"),
    "gaming phone under 40000": (
        "What does ₹30,000 to ₹40,000 add for gaming? Phones grouped by chip, with refresh rate and battery, and when the extra money is worth it.",
        "₹30,000 से ₹40,000 जाने पर गेमिंग में क्या बढ़ता है? चिप के हिसाब से फ़ोन, Hz और बैटरी के साथ, और ज़्यादा पैसे कब दें।"),
}


def publish_answers(destination):
    global _PUBLIC_ROOT
    dest=Path(destination)
    _PUBLIC_ROOT=dest
    cards=json.loads((dest/'data/mobile_research_catalogue.json').read_text(encoding='utf-8'))["model_cards"]
    frozen={p['canonical_product_id']:p for p in json.loads((dest/'data/mobile_research_preview.json').read_text(encoding='utf-8'))['products']}
    for card in cards:
        card['_frozen_variants']=[{'ram_gb':frozen[k]['ram_gb'],'storage_gb':frozen[k]['storage_gb']} for k in card.get('frozen_variant_ids',[]) if k in frozen]
    groups=load_groups()
    ledger=[]
    seen_evidence=set()
    for g in groups:
        if norm(g['query']) == TARGET_5G_25000:
            g=dict(g,lower=18000)
        rows=[] if needs_clarification(g) else candidates(g,cards)
        curated=[c for c in rows if eligible(c)]
        # Only manually recovered/reviewed intent topics with substantial
        # manufacturer evidence can be indexed. Historical permutations alone
        # are NOT an editorial publication approval.
        reviewed=any(norm(q) in {norm(g['query']),*(norm(q) for q in g.get('aliases',[]))} for q in INDEX_REVIEW_QUERIES)
        # A hand-written answer carries its own dated picks, so it does not depend on the catalogue's count.
        from python.curated_answer_guides import DATA as hand_written
        hand_picked=len(hand_written[norm(g['query'])][3]) if norm(g['query']) in hand_written else 0
        indexed=reviewed and max(len(curated),hand_picked)>=2 and not needs_clarification(g) and not g["qualifier"] and not g["action"].startswith("named_model")
        evidence_key=(topic(g),tuple(c['model_key'] for c in rows[:6]),tuple(g['must']),tuple(g['avoid']),g['persona'])
        if evidence_key in seen_evidence:indexed=False
        if indexed:seen_evidence.add(evidence_key)
        # Existing budget / ranked-category pages already own these intents.
        cap=g["cap"]
        simple=not any(g[k] for k in ('brands','must','preferred','avoid','target','persona','qualifier'))
        existing=f'/seo/phones-under-{cap}.html' if simple and cap in {10000,15000,20000,30000,50000} else None
        if simple and cap==25000:existing='/phones/under-25000/'
        if norm(g['query']) in {'best camera phone under 25000','gaming phone 25k tak','best phone 25000 tak'}:
            existing='/phones/under-25000/'+('best-camera/' if 'camera' in g['query'] else 'best-gaming/' if 'gaming' in g['query'] else '')
        if norm(g['query']) in {'samsung','oneplus','motorola phone'}:existing='/phones/'
        if existing:indexed=False
        focus=focus_for(norm(g['query'])) if indexed else None
        if focus:
            rows=sort_rows(rows,focus['sort'],spec,model_title,[x[6:] for x in g['preferred'] if x.startswith('brand_')])
            if norm(g['query']) == TARGET_5G_25000:
                rows=budget_5g_rows(rows)
            else:
                rows=dedupe_rows(rows,spec,model_title)
            if norm(g['query']) in (TARGET_5G_30000, TARGET_5G_20000):
                rows=clean_target_rows(rows)
            # A phone whose newer dated price is above the budget must not lead the page.
            rows=sorted(rows,key=lambda c:bool(c.get('_above_cap')))
        from python import gaming_phone_guide as gaming, student_phone_guide as student
        from python import curated_answer_guides as buyer_curated
        buyer_query = norm(g['query'])
        from python import samsung_battery_25k as samsung_battery
        from python import charging_25k_picks
        buyer_focus = bool(focus and buyer_query in buyer_curated.DATA)
        student_focus=bool(focus and norm(g['query'])==student.QUERY)
        gaming_focus=bool(focus and norm(g['query'])==gaming.QUERY)
        if student_focus:
            rows=student.choose(rows,cards)
        elif gaming_focus:
            rows=gaming.choose(rows)
        original_rows = rows
        for hi in (False,True):
            rows = (_camera_30k_en_rows(original_rows, focus, cap)
                    if not hi and focus and cap and buyer_query in {CAMERA_30K_EN, CAMERA_20K_EN} else original_rows)
            if not hi and buyer_query == CAMERA_40K_EN and focus and cap:
                rows = _camera_30k_en_rows(original_rows, focus, cap, CAMERA_40K_EXTRA_OIS)
            if not hi and buyer_query == OIS_30K_EN and focus and cap:
                rows = _confirmed_ois_en(g, cards, focus, cap)
            if not hi and buyer_query == CHARGING_30K_EN and focus and cap:
                rows = _charging_30k_en_rows(original_rows, focus, cap)
            title=("मोबाइल सवाल: "+g['query']) if hi else g['query'][0].upper()+g['query'][1:]+" — evidence answer"
            if g['query'].lower() in EDITORIAL_TITLES:title=EDITORIAL_TITLES[g['query'].lower()][int(hi)]
            if buyer_query == TARGET_5G_30000:
                title = '₹30,000 से कम के बेस्ट 5G फ़ोन: कीमत और तुलना' if hi else 'Best 5G Phones Under ₹30,000: Prices and Comparison'
            if buyer_query == samsung_battery.QUERY and hi:
                title = samsung_battery.TITLE_HI
            if buyer_focus:
                body=buyer_curated.render(buyer_query,hi,title,dest)
            elif student_focus:
                body=student.body(rows,hi,title,model_title,phone_page)
            elif gaming_focus:
                body=gaming.body(rows,hi,title,phone_page)
            elif focus:
                body=focused_body(g,rows,cards,hi,focus,title,existing)
            else:
                answer=description(g,rows,hi)
                body=f'<h1>{esc(title)}</h1><p class="byline">{"Coupon World संपादकीय रिसर्च · जवाब की समीक्षा" if hi else "Coupon World editorial research · Answer reviewed"} {readable_check_date(REVIEWED)}</p><section class="quick-answer"><h2>{"सीधा जवाब" if hi else "Direct answer"}</h2><p>{esc(answer)}</p></section>'
                body+=f'<section><h2>{"इस सवाल की शर्तें" if hi else "What we filtered for"}</h2>'+constraints(g,hi)+'</section>'
                if g['action']=='compare_against_model':
                    targets=[c for c in cards if norm(c['model'])==norm(g['target']) and documented(c)]
                    body+='<section><h2>'+('तुलना वाला मूल फोन (इस बजट में प्रमाणित नहीं)' if hi else 'Reference phone (not certified within this budget)')+'</h2>'+(''.join(model_card(c,hi) for c in targets[:1]) or ('<p>इस रिकॉर्ड में मूल मॉडल के लिए निर्माता स्रोत वाली पर्याप्त जानकारी नहीं है। कोई विजेता नहीं चुना गया।</p>' if hi else '<p>The reference model lacks sufficient manufacturer-linked fields in this record. No comparison winner is asserted.</p>'))+'</section>'
                body+=f'<section><h2>{"चुनाव का व्यावहारिक तरीका" if hi else "How to make this particular decision"}</h2><p>{esc(ADVICE[topic(g)][int(hi)])}</p></section>'
                if rows:
                    body+=f'<section><h2>{"दस्तावेज़ित विकल्प और सीमाएँ" if hi else "Documented examples and their limits"}</h2><p>{(f"{len(rows)} फोन आपकी ज़रूरी शर्तों पर खरे हैं। नीचे {min(len(rows),6)} फोन A–Z क्रम में हैं; यह रैंकिंग नहीं है।") if hi else (f"{len(rows)} phones match your must-haves. Showing {min(len(rows),6)} in A–Z order; this is not a ranking, and we haven’t tested which is best for your priority.")}</p>'+''.join(model_card(c,hi) for c in rows[:6])+'</section>'
                    if g.get('pair'):
                        missing=set(g['pair'])-{c['model_key'] for c in rows}
                        if missing:body+='<p>'+('इस मॉडल के लिए पर्याप्त स्रोत जानकारी नहीं: ' if hi else 'Comparison model without sufficient source fields: ')+esc(', '.join(sorted(missing)))+('। इसकी जगह कोई दूसरा मॉडल नहीं चुना गया।</p>' if hi else '. No substitute model has been selected.</p>')
                else:
                    body+=('<section><h2>सुझाव देने से पहले क्या चाहिए</h2><p>निर्माता स्रोत वाला सटीक मॉडल, माँगे गए RAM/स्टोरेज की तारीख़ वाली कीमत, और हर ज़रूरी फ़ीचर का प्रमाण चाहिए। हमारे रिकॉर्ड में मेल न मिलने का मतलब यह नहीं कि ऐसा फोन भारत में नहीं बिकता।</p></section>' if hi else '<section><h2>What is missing before a recommendation is defensible</h2><p>We need a manufacturer-linked exact model, a dated price reference for the requested memory configuration, and evidence for every mandatory feature. A zero-result research snapshot is not a nationwide availability finding.</p></section>')
                body+='<section><h2>'+('खरीद से पहले अंतिम जाँच' if hi else 'Before paying')+'</h2><p>'+esc(ADVICE['budget'][int(hi)])+'</p><p>'+('मूल्य का प्रदर्शन स्कोर में भार 0% है। स्पेसिफिकेशन, स्वतंत्र परीक्षण और विक्रेता के ऑफर अलग प्रमाण हैं।' if hi else 'Price has 0% weight in performance scoring. Manufacturer specifications, independent tests and retailer offers answer different questions.')+'</p></section>'
                body+=('<section><h2>इस जवाब के लिए देखे गए स्रोत</h2><p>इन स्रोतों की जाँच से ऊपर की टेबल की हर स्पेसिफिकेशन या कीमत की तारीख़ नई नहीं होती।</p><ul>' if hi else '<section><h2>Source context reviewed for this guide</h2><p>These background source checks do not refresh every saved specification or price date in the model tables.</p><ul>')+''.join(f'<li><a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a></li>' for label,url in SOURCE_NOTES)+'</ul></section>'
                if existing:
                    body+=f'<p><a href="{("/hi" if hi else "")+existing}">{"इस बजट की पूरी गाइड पढ़ें" if hi else "Read the established budget guide"}</a></p>'
                if not indexed:
                    body+=('<p class="note">रिसर्च की सीमाएँ बाकी हैं: कुछ प्रमाण अधूरे हैं, या इस फ़ैसले के लिए अलग खरीद गाइड पहले से है। चुनने से पहले मूल स्रोत और सटीक वेरिएंट जाँचें।</p>' if hi else '<p class="note">Research limitations remain: some evidence is incomplete, or a dedicated buying guide already covers this decision. Use the original sources and check the exact variant before choosing.</p>')
            # Only reviewed, evidence-backed groups become public answer pages.
            # The remaining historical groups stay in the coverage ledger and
            # are deliberately not emitted as crawlable page permutations.
            if indexed:
                search_summary=(("₹18,000 से कम के स्टूडेंट फ़ोन: RAM, स्टोरेज, 5G, डिस्प्ले, चार्जिंग और अपडेट की तुलना। कीमत और डिलीवरी स्टोर पर जाँचें।" if hi
                                 else "Compare India student phones under ₹18,000 by RAM, storage, display, 4G/5G, charging and security updates. Check the exact retailer listing.")
                                if student_focus else meta_description(title,rows,hi))
                if not hi and buyer_query == "5000mah battery phone under 20000":
                    search_summary = ("Compare 5,000 mAh and larger phones with dated India prices below ₹20,000. "
                                      "See how to compare runtime for your own use and check charging.")
                if hi and buyer_query == "phone for bgmi under 30000":
                    search_summary = "₹30,000 तक BGMI फ़ोन चुनें: स्क्रीन के Hz, गेम में 90 FPS का विकल्प और लंबे मैच में मापा FPS अलग-अलग जाँचें।"
                if hi and buyer_query == TARGET_5G_30000:
                    search_summary = ("₹30,000 से कम में 5 साफ़ पसंद: तेज़ चिप, छह साल के अपडेट, बड़ी बैटरी, पानी से बचाव और कम बजट। हर फ़ोन किसे नहीं लेना चाहिए, ये भी जानें।")
                if not hi and buyer_query == TARGET_5G_30000:
                    search_summary = ("Five clear picks under ₹30,000: fast chip, six years of updates, big battery, water rating and small budget. "
                                      "Plus who should skip each phone.")
                latest=student.REVIEWED if student_focus else ("2026-12-23" if route(g) == "/answers/5g-mobile-under-30000/" else "2026-12-13" if route(g) in ("/answers/5g-mobile-under-30000/", "/answers/5g-mobile-under-25000/", "/answers/galaxy-a36-vs-galaxy-a56/") else REVIEWED)
                chip_meta = GAMING_CHIP_META.get(buyer_query)
                if chip_meta:
                    search_summary, latest = chip_meta[int(hi)], "2026-12-23"
                if gaming_focus:
                    search_summary=("₹30,000 से कम के गेमिंग फ़ोन चिपसेट, GPU, असली RAM, तारीख़ वाले दाम और लंबे गेमिंग टेस्ट से तुलना करें।" if hi
                                    else "Compare gaming phones under ₹30,000 by chipset, GPU, physical RAM, exact dated prices and sustained gaming tests.")
                    latest=gaming.REVIEWED
                if buyer_focus:
                    search_summary=buyer_curated.DATA[buyer_query][1][int(hi)]
                    latest=buyer_curated.reviewed_on(buyer_query)
                if buyer_query == samsung_battery.QUERY:
                    search_summary, latest = samsung_battery.META[int(hi)], "2026-12-13"
                if not hi and buyer_query == "phone under 20k camera achha but battery more important":
                    search_summary = ("Compare 6,000 to 7,000 mAh phones with dated India prices below ₹20,000. "
                                      "See camera and charging trade-offs for everyday use.")
                    latest = "2026-12-17"
                if hi and buyer_query == "phone under 20k camera achha but battery more important":
                    from python import battery_camera_20k_hi
                    search_summary, latest = battery_camera_20k_hi.META, battery_camera_20k_hi.REVIEWED
                if not hi and buyer_query == CHARGING_20K_EN:
                    search_summary = ("Compare 45 W phones with dated under-₹20,000 records. "
                                      "See the India box contents and how SUPERVOOC, PPS and USB-PD differ.")
                    latest = "2026-12-17"
                if buyer_query == charging_25k_picks.QUERY:
                    search_summary, latest = charging_25k_picks.META[int(hi)], "2026-12-13"
                from python import under25_household_durability
                if buyer_query == under25_household_durability.QUERY:
                    latest = under25_household_durability.REVIEWED
                    search_summary = ("₹25,000 तक बच्चों वाले घर के लिए फ़ोन: IP रेटिंग, गिरने से बचाव, कवर और तारीख़ वाले भारतीय दाम अलग-अलग देखें।" if hi else
                                      "Compare India phones under ₹25,000 for a home with children: IP ratings, drop-test limits, cases, warranty and dated variant prices.")
                save(dest,route(g,hi),document(title,body,route(g,hi),hi,True,description=search_summary,reviewed=latest))
        ledger.append(dict(group_id=g['id'],question=g['query'],aliases=g.get('aliases',[]),query_ids=g['query_ids'],route=route(g),hindi_route=route(g,True),indexable=indexed,matched_model_keys=[c['model_key'] for c in rows],mandatory=g['must'],preferred=g['preferred'],price_weight=0,live_offer=False,status='INDEXABLE_RESEARCH_ANSWER' if indexed else 'NOINDEX_EVIDENCE_OR_DUPLICATE_HOLD',existing_intent_page=existing,shown_model_keys=[c['model_key'] for c in (rows if student_focus or gaming_focus or norm(g['query']) in FULL_COMPARISONS else rows[:6])],cap=cap,title_en=(EDITORIAL_TITLES.get(g['query'].lower()) or [None,None])[0],title_hi=(EDITORIAL_TITLES.get(g['query'].lower()) or [None,None])[1]))
        if buyer_focus:
            ledger[-1].update(buyer_curated.published_evidence(buyer_query, {c["model_key"] for c in cards}))
    # The public directory is a curated navigation aid, not a keyword dump.
    for hi in (False,True):
        groups={}
        for x in ledger:
            if x['indexable']:
                groups.setdefault(hub_topic(x['question']),[]).append(x)
        sections=''.join(
            f'<h2>{HUB_TOPICS[key][1 if hi else 0]}</h2><ul>'
            + ''.join(f'<li><a href="{x["hindi_route"] if hi else x["route"]}">{esc(_answer_label(x,hi))}</a></li>' for x in groups[key])
            + '</ul>' for key in HUB_TOPICS if key in groups)
        count=sum(len(v) for v in groups.values())
        title='मोबाइल खरीदने के सवाल और स्रोत-आधारित जवाब' if hi else 'Which mobile phone should you buy in India?'
        if hi:
            intro=(f'<p>किसी ठोस सवाल से शुरू करें। यहाँ {count} सवालों के जवाब हैं; हर जवाब में ज़रूरी शर्तें, पसंद, तारीख़ वाले बजट प्रमाण और अनजानी बातें साफ़ लिखी हैं। '
                   'ये जवाब लाइव कीमत, जाँचा हुआ सबसे अच्छा फोन या सर्च वॉल्यूम का दावा नहीं करते।</p>'
                   f'<p>समीक्षा {readable_check_date(REVIEWED)} · <a href="/hi/phones/">स्रोत-सहित फोन</a> · <a href="/hi/compare/">फोन तुलना</a></p>')
            method=('<h2>ये जवाब कैसे बनते हैं</h2><p>कोई सवाल तभी जवाब-पेज बनता है जब कम से कम दो फोन उसकी हर ज़रूरी शर्त निर्माता के दस्तावेज़ों से पूरी करते हों। '
                    'जिस सवाल का प्रमाण किसी दूसरे जवाब जैसा ही हो, उसे अलग पेज नहीं बनाया जाता। कीमतें सिर्फ़ तारीख़ और विक्रेता के साथ दिखती हैं।</p>')
        else:
            intro=(f'<div class="cw-answers-hub"><p class="answer-lead">Buying a phone in India? Start with your budget and the one thing you won’t compromise on. '
                   f'Browse {count} buying questions with manufacturer sources, variant details and dated price evidence.</p>'
                   '<nav class="cw-answer-topics" aria-label="Answer topics">'
                   + ''.join(f'<a href="#answers-{key}">{("Model comparisons" if key == "compare" else HUB_TOPICS[key][0])}</a>'
                             for key in HUB_TOPICS if key in groups)
                   + '</nav><form id="cw-answer-search" role="search" hidden><label for="cw-answer-query">Find a buying question</label>'
                   '<input type="search" id="cw-answer-query" placeholder="Try 30k 5G, battery or OIS" autocomplete="off" aria-controls="cw-answer-links">'
                   '<span id="cw-answer-count" role="status" aria-atomic="true"></span></form>'
                   '<script defer src="/assets/cw-answer-filter.js?v=20261228"></script>'
                   '<section id="cw-answer-starters" aria-labelledby="cw-answer-starters-title"><h2 id="cw-answer-starters-title">Quick answers before you shortlist</h2>'
                   '<div class="cw-answer-starter-grid">'
                   '<article><h3>What should I check first on a budget?</h3><p>Match the exact India RAM and storage variant. Compare the amount you would actually pay, including a charger if needed, not an old price or a card offer you cannot use.</p><a href="#answers-use">Choose by who will use it</a></article>'
                   '<article><h3>Does OIS make every photo sharper?</h3><p>It can reduce blur from your hands moving. It does not freeze a child or pet that’s moving, and megapixels alone don’t tell you how good a camera is.</p><a href="#answers-camera">Compare camera and battery trade-offs</a></article>'
                   '<article><h3>Does a 120 Hz screen mean 120 fps in games?</h3><p>No. Refresh rate describes the screen. Game frame rates also depend on the chipset, game settings and heat during longer sessions.</p><a href="#answers-gaming">Check gaming evidence</a></article>'
                   '<article><h3>Does any 5G phone work the same on every network?</h3><p>Check the exact India variant, the carrier’s bands, local coverage and plan. A printed 5G badge is not a coverage promise.</p><a href="#answers-other">Check 5G, display and software</a></article>'
                   '</div></section></div>')
            sections = '<div id="cw-answer-links">' + ''.join(
                f'<h2 id="answers-{key}">{("Model comparisons" if key == "compare" else HUB_TOPICS[key][0])}</h2><ul>'
                + ''.join(f'<li><a href="{x["route"]}">{esc(_answer_label(x, False))}</a></li>' for x in groups[key])
                + '</ul>' for key in HUB_TOPICS if key in groups) + '</div>'
            method=('<section id="answers-method"><h2>How to read our evidence</h2>'
                    '<p>We separate must-have specs from nice-to-haves. Manufacturer documents support the specs; prices, where available, are dated retailer observations, not live checkout quotes.</p>'
                    '<p>If two phones cannot be verified against the must-haves, or an existing guide serves the same question, we record the gap instead of publishing another shortlist.</p>'
                    '<p><a href="/guides/smartphone-buying-guide/">Understand phone specs</a> · <a href="/phones/">Browse source-linked phones</a> · <a href="/compare/">Compare exact models</a></p></section>')
        body=f'<h1>{title}</h1>{intro}{sections}{method}<p><a href="{HI if hi else EN}coverage/">{"सवालों की कवरेज और प्रमाण की कमियाँ" if hi else "Question coverage and evidence gaps"}</a></p>'
        save(dest,HI if hi else EN,document(title,body,HI if hi else EN,hi,True,description=(f'भारत में फोन खरीदने के {count} आम सवालों के सीधे जवाब: ज़रूरी शर्तें, निर्माता स्रोत वाले स्पेक्स और तारीख़ वाले बजट प्रमाण। लाइव कीमत या रैंकिंग का दावा नहीं।' if hi else f'Choose a phone by budget, camera, battery, gaming or brand: {count} buying guides for India with picks, maker specs and dated store prices.'),
                                                  reviewed='2026-12-28',collection=[x['hindi_route'] if hi else x['route'] for key in HUB_TOPICS for x in groups.get(key,[])]))
        table=''.join((f'<tr><td><a href="{x["hindi_route"] if hi else x["route"]}">{esc(x["question"])}</a></td>' if x["indexable"] else f'<tr><td>{esc(x["question"])}</td>') + f'<td>{len(x["matched_model_keys"])}</td><td>{("समीक्षित रिसर्च जवाब" if hi else "Reviewed research answer") if x["indexable"] else ("प्रमाण की कमी या मौजूदा गाइड" if hi else "Evidence gap or existing guide")}</td></tr>' for x in ledger)
        if hi:
            body=('<h1>सवालों की कवरेज और प्रमाण की कमियाँ</h1><p>यह सूची उन सभी खरीद-सवालों की है जिन पर हमने काम किया। जिस सवाल के लिए कम से कम दो फोन हर ज़रूरी शर्त निर्माता के दस्तावेज़ों से पूरी करते हैं, उसका जवाब-पेज है। बाकी सवालों के लिए अभी पूरा प्रमाण नहीं है, या कोई मौजूदा गाइड उन्हें पहले से कवर करती है। यह सूची सर्च में कितनी बार पूछा गया, इसका आँकड़ा नहीं है।</p>'
                  '<div class="table-wrap"><table><thead><tr><th>सवाल</th><th>प्रमाण से मेल खाते फोन</th><th>स्थिति</th></tr></thead><tbody>'+table+'</tbody></table></div>')
        else:
            body=('<h1>Question coverage and evidence gaps</h1><p>This list covers every buying question we have worked on. A question gets an answer page when at least two phones meet each of its must-have conditions in manufacturer documents. The rest either lack enough evidence for now or are already covered by an existing guide. The list is not a measure of how often a question is searched.</p>'
                  '<div class="table-wrap"><table><thead><tr><th>Question</th><th>Documented matches</th><th>Status</th></tr></thead><tbody>'+table+'</tbody></table></div>')
        path=(HI if hi else EN)+'coverage/'
        save(dest,path,document('सवालों की कवरेज' if hi else 'Question coverage',body,path,hi,False))
    ns='http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('',ns)
    tree=ET.parse(dest/'sitemap.xml');root=tree.getroot()
    urls={n.text for n in root.iter('{'+ns+'}loc')}
    paths=[EN,HI]+[x[k] for x in ledger if x['indexable'] for k in ('route','hindi_route')]
    for path in paths:
        if SITE+path in urls:raise ValueError('Duplicate answer sitemap URL')
        node=ET.SubElement(root,'{'+ns+'}url');ET.SubElement(node,'{'+ns+'}loc').text=SITE+path
        ET.SubElement(node,'{'+ns+'}lastmod').text=REVIEWED
    tree.write(dest/'sitemap.xml',encoding='utf-8',xml_declaration=True)
    report={'reviewed_on':REVIEWED,'historical_groups':334,'historical_wordings':1000,'answer_groups':len(ledger),'indexable_groups':sum(x['indexable'] for x in ledger),'noindex_groups':sum(not x['indexable'] for x in ledger),'ranking_price_weight':0,'live_offers_admitted':0,'answers':ledger}
    (dest/'data/mobile_query_answer_coverage.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
    )
    link_answers_from_phone_pages(dest,cards,ledger)
    homepage=dest/'index.html';text=homepage.read_text(encoding='utf-8');text=text.replace('</main>','<section class="container"><h2><a href="/answers/">Which mobile phone should you buy in India?</a></h2><p>Exact requirements, documented alternatives and clearly explained evidence gaps.</p></section></main>');homepage.write_text(text, encoding='utf-8')
    print(f'Question answers: {len(ledger)} EN/HI groups; {report["indexable_groups"]} indexable, {report["noindex_groups"]} held noindex')
    return report



def _answer_label(x,hi):
    return (x.get('title_hi') if hi else x.get('title_en')) or x['question']

def link_answers_from_phone_pages(dest,cards,ledger):
    """Give every indexable answer crawl paths from the pages that matter.

    Phone pages link to the answers that show that phone; the under-₹25,000
    hubs link to their budget's answers. Only existing pages are edited and
    only indexable answers are linked.
    """
    live=[x for x in ledger if x['indexable']]
    by_card={c['model_key']:c for c in cards}
    marker='data-related-answers'
    for hi in (False,True):
        pre='/hi' if hi else ''
        for key in {k for x in live for k in x['shown_model_keys']}:
            card=by_card.get(key)
            if not card:continue
            page=dest/(pre+'/phones/'+slug_for(card)+'/').lstrip('/')/'index.html'
            if not page.is_file():continue
            items=[x for x in live if key in x['shown_model_keys']][:8]
            text=page.read_text(encoding='utf-8')
            if marker in text or '</main>' not in text:continue
            heading='यह फोन इन सवालों के जवाब में शामिल है' if hi else 'Buying questions that include this phone'
            links=''.join(f'<li><a href="{x["hindi_route"] if hi else x["route"]}">{esc(_answer_label(x,hi))}</a></li>' for x in items)
            block=f'<section {marker}><h2>{heading}</h2><ul>{links}</ul></section>'
            page.write_text(text.replace('</main>',block+'</main>',1),encoding='utf-8')
        hub=dest/(pre+'/phones/under-25000/').lstrip('/')/'index.html'
        items=[x for x in live if x.get('cap')==25000]
        if hub.is_file() and items:
            text=hub.read_text(encoding='utf-8')
            if marker not in text and '</main>' in text:
                heading='₹25,000 तक के खास सवाल' if hi else 'Specific questions under ₹25,000'
                links=''.join(f'<li><a href="{x["hindi_route"] if hi else x["route"]}">{esc(_answer_label(x,hi))}</a></li>' for x in items)
                hub.write_text(text.replace('</main>',f'<section class="container" {marker}><h2>{heading}</h2><ul>{links}</ul></section></main>',1),encoding='utf-8')

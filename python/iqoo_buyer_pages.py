"""iQOO 15 and iQOO Neo 9 Pro buyer pages, and the iQOO 15 vs OnePlus 15 comparison (English and Hindi).

The two phone pages come from the site's own page maker (python/phone_fact_pages.py)
and get the same buying blocks as the Galaxy A36 and A56 pages. Every figure is from
the maker's India page, or from the exact Flipkart or Croma listing where the maker is
silent; the source is linked beside it. No price is written here.
"""
from __future__ import annotations

import json
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from python.phone_final_g45 import highlights, sourced
from python.phone_final_next import faq

SITE = "https://coupon-world.in"
CHECKED = "2026-12-29"
P = lambda en, hi: (en, hi)

I15 = "https://www.iqoo.com/in/products/iqoo15"
I15_SPEC = "https://www.iqoo.com/in/products/param/iqoo15"
I15_STORE = "https://shop.iqoo.com/in/product/2067"
I15_FLIPKART = "https://www.flipkart.com/iqoo-15-5g-alpha-512-gb/p/itm9db365d8009fa"
NEO = "https://www.iqoo.com/in/products/neo9pro"
NEO_SPEC = "https://www.iqoo.com/in/products/param/neo9pro"
NEO_STORE = "https://shop.iqoo.com/in/product/2054"
NEO_FLIPKART = "https://www.flipkart.com/iqoo-neo-9-pro-conqueror-black-256-gb/p/itmb395142fd7c8b"
I13 = "https://www.iqoo.com/in/products/param/iqoo13"
NEO10 = "https://www.iqoo.com/in/products/param/neo10"
OP15 = "https://www.oneplus.in/15"
OP15_SPEC = "https://www.oneplus.in/15/specs"
OP15_CROMA = "https://www.croma.com/oneplus-15-5g-12gb-ram-256gb-infinite-black-/p/319449"
OP13R = "https://www.oneplus.in/13r/specs"

# Facts reviewed on third-party sites stay off these sheets: maker or exact store listing only.
SHEET_HOSTS = ("iqoo.com", "oneplus.in", "flipkart.com", "croma.com", "qualcomm.com")
# Phones whose sheet also lists the reviewed extra facts (weight, Wi-Fi, SIM and so on).
FULL_SHEET = ("iqoo|15", "iqoo|neo 9 pro", "oneplus|15")
# Reviewed rows that would only repeat a figure already on the sheet.
SAID = {"Optical stabilization", "Dust and water resistance", "Ingress protection", "Display refresh rate", "Rear ultrawide", "Front camera"}
# (label, value, source) that no other record on the site holds.
EXTRA = {
    "iqoo|15": [
        (P("Display brightness", "स्क्रीन की चमक"), P("6,000 nits local peak; 2,600 nits global peak", "लोकल पीक 6,000 निट्स; पूरी स्क्रीन पर पीक 2,600 निट्स"), I15),
        (P("Zoom camera", "ज़ूम कैमरा"), P("50 MP Sony IMX882 periscope, 3× optical zoom", "50 MP Sony IMX882 पेरिस्कोप, 3× ऑप्टिकल ज़ूम"), I15),
        (P("Dimensions", "आकार"), P("163.35 × 76.8 mm; 8.14 mm (Alpha), 8.17 mm (Legend) or 8.28 mm (Apex) thick", "163.35 × 76.8 mm; मोटाई 8.14 mm (Alpha), 8.17 mm (Legend), 8.28 mm (Apex)"), I15_SPEC),
        (P("Update promise", "अपडेट का वादा"), P("5 years of OS updates and 7 years of security patches, as written on the Flipkart listing", "5 साल OS अपडेट और 7 साल सिक्योरिटी पैच, जैसा Flipkart लिस्टिंग पर लिखा है"), I15_FLIPKART),
        (P("In the box", "डिब्बे में"), P("Phone, charger, USB cable, phone case, eject tool, quick start guide and warranty card", "फ़ोन, चार्जर, USB केबल, कवर, SIM पिन, क्विक स्टार्ट गाइड और वारंटी कार्ड"), I15_STORE),
    ],
    "iqoo|neo 9 pro": [
        (P("India RAM and storage", "भारत में RAM और स्टोरेज"), P("8 GB + 128 GB, 8 GB + 256 GB or 12 GB + 256 GB", "8 GB + 128 GB, 8 GB + 256 GB या 12 GB + 256 GB"), NEO_STORE),
        (P("Low-light flicker control", "कम रोशनी में झिलमिलाहट"), P("2,160 Hz PWM dimming, in low light only", "2,160 Hz PWM डिमिंग, सिर्फ़ कम रोशनी में"), NEO),
        (P("In the box", "डिब्बे में"), P("Phone, charger, USB cable, phone case, eject tool, quick start guide and warranty card", "फ़ोन, चार्जर, USB केबल, कवर, SIM पिन, क्विक स्टार्ट गाइड और वारंटी कार्ड"), NEO_FLIPKART),
    ],
}

PHONES = {
    "iQOO 15": dict(
        slug="iqoo-15", src=I15_SPEC,
        variants="12 GB + 256 GB / 16 GB + 512 GB", variants_src=I15_STORE,
        answer=P("Buy the iQOO 15 if you play heavy games and want a very sharp 6.85-inch screen, a real 3× zoom camera and a 7,000 mAh battery. "
                 "Skip it if you want a small or light phone: it weighs 216 to 221 g.",
                 "भारी गेम खेलते हैं और 6.85 इंच की बहुत साफ़ स्क्रीन, असली 3× ज़ूम कैमरा और 7,000 mAh बैटरी चाहिए, तो iQOO 15 लें। "
                 "छोटा या हल्का फ़ोन चाहिए तो रहने दें, इसका वज़न 216 से 221 ग्राम है।"),
        facts=[P("6.85-inch AMOLED, 3168 × 1440, up to 144 Hz", "6.85 इंच AMOLED, 3168 × 1440, 144 Hz तक"),
               P("7,000 mAh typical; 100 W wired, 40 W wireless", "7,000 mAh सामान्य; तार से 100 W, वायरलेस 40 W"),
               P("50 MP main with OIS, 50 MP ultrawide, 50 MP 3× zoom", "50 MP मुख्य (OIS), 50 MP अल्ट्रावाइड, 50 MP 3× ज़ूम"),
               P("Snapdragon 8 Elite Gen 5", "Snapdragon 8 Elite Gen 5")],
        buy=[P("You play long sessions while plugged in. iQOO lists bypass charging and a separate Q3 gaming chip.",
               "चार्जर लगाकर देर तक खेलते हैं। iQOO इसमें बायपास चार्जिंग और अलग Q3 गेमिंग चिप बताता है।"),
             P("You photograph faraway things and want a separate 3× lens, not a digital crop.",
               "दूर की चीज़ों की फ़ोटो लेते हैं और डिजिटल क्रॉप नहीं, अलग 3× लेंस चाहिए।"),
             P("You worry about rain and dust. iQOO lists both IP68 and IP69.",
               "बारिश और धूल की चिंता रहती है। iQOO इसमें IP68 और IP69 दोनों बताता है।")],
        skip=[P("You use one hand most of the time. The body is 76.8 mm wide.",
                "ज़्यादातर एक हाथ से फ़ोन चलाते हैं। इसकी चौड़ाई 76.8 mm है।"),
              P("You need more than 512 GB. iQOO lists two versions and no memory card slot.",
                "512 GB से ज़्यादा जगह चाहिए। iQOO सिर्फ़ दो वेरिएंट बताता है, मेमोरी कार्ड का ज़िक्र नहीं है।")],
        rivals=[("oneplus-15", "OnePlus 15", OP15, P("same processor, with a bigger 7,300 mAh battery and faster 120 W charging. The screen is less sharp.",
                                                     "प्रोसेसर वही है, बैटरी बड़ी (7,300 mAh) और चार्जिंग तेज़ (120 W) है। स्क्रीन इससे कम शार्प है।")),
                ("iqoo-13", "iQOO 13", I13, P("the older model, 213 g, with a 2× zoom camera and a 6,000 mAh battery.",
                                             "पुराना मॉडल, 213 ग्राम का, 2× ज़ूम कैमरा और 6,000 mAh बैटरी के साथ।"))],
        faqs=[(P("Is the iQOO 15 good for gaming?", "क्या iQOO 15 गेम के लिए सही है?"),
               P("On paper, yes. It has the Snapdragon 8 Elite Gen 5, a Q3 gaming chip and an 8K vapour chamber. The 144 fps figure uses added frames and works only in some games. We have not tested it.",
                 "काग़ज़ पर हाँ। इसमें Snapdragon 8 Elite Gen 5, Q3 गेमिंग चिप और 8K वेपर चेंबर है। 144 fps में बीच के फ़्रेम जोड़े जाते हैं और यह कुछ ही गेम में चलता है। हमने इसे चलाकर नहीं देखा।"), I15),
              (P("Is a charger in the box?", "क्या डिब्बे में चार्जर मिलता है?"),
               P("Yes, iQOO’s India store lists a charger and a USB cable. The wireless dock is sold separately. One Flipkart listing leaves the charger out, so check the box list before you pay.",
                 "हाँ, iQOO के भारत वाले स्टोर पर चार्जर और USB केबल लिखे हैं। वायरलेस डॉक अलग से मिलता है। एक Flipkart लिस्टिंग में चार्जर नहीं लिखा, इसलिए पैसे देने से पहले डिब्बे की सूची देखें।"), I15_STORE),
              (P("Can I use it under water?", "क्या इसे पानी में चला सकते हैं?"),
               P("No. IP68 and IP69 are lab ratings. iQOO says it is not a professional water-resistant phone and that protection can drop with wear.",
                 "नहीं। IP68 और IP69 लैब की रेटिंग हैं। iQOO खुद कहता है कि यह पानी में चलाने वाला फ़ोन नहीं है और समय के साथ बचाव घट सकता है।"), I15)],
    ),
    "iQOO Neo 9 Pro": dict(
        slug="iqoo-neo-9-pro", src=NEO_SPEC,
        variants="8 GB + 128 GB / 8 GB + 256 GB / 12 GB + 256 GB", variants_src=NEO_STORE,
        answer=P("Buy the iQOO Neo 9 Pro if you find it new with a proper bill and want fast gaming and 120 W charging. "
                 "Skip it if you want a zoom camera or the longest updates: it launched with Android 14.",
                 "नया फ़ोन पक्के बिल के साथ मिल रहा हो और तेज़ गेमिंग व 120 W चार्जिंग चाहिए, तो iQOO Neo 9 Pro लें। "
                 "ज़ूम कैमरा या सबसे लंबे अपडेट चाहिए तो रहने दें, यह Android 14 के साथ आया था।"),
        facts=[P("6.78-inch LTPO AMOLED, 2800 × 1260, up to 144 Hz", "6.78 इंच LTPO AMOLED, 2800 × 1260, 144 Hz तक"),
               P("5,160 mAh typical, 120 W wired", "5,160 mAh सामान्य, तार से 120 W"),
               P("50 MP main with OIS, 8 MP ultrawide", "50 MP मुख्य (OIS), 8 MP अल्ट्रावाइड"),
               P("Snapdragon 8 Gen 2", "Snapdragon 8 Gen 2")],
        buy=[P("You want a flagship-series Snapdragon chip with a separate Q1 gaming chip.",
               "Snapdragon की ऊपर वाली सीरीज़ का चिप और साथ में अलग Q1 गेमिंग चिप चाहिए।"),
             P("You charge in short breaks. iQOO lists 120 W wired charging.",
               "थोड़े-थोड़े समय में चार्ज करते हैं। iQOO इसमें तार से 120 W चार्जिंग बताता है।")],
        skip=[P("You take zoom or portrait photos often. There is no separate zoom lens.",
                "अक्सर ज़ूम या पोर्ट्रेट फ़ोटो लेते हैं। इसमें अलग ज़ूम लेंस नहीं है।"),
              P("You want the biggest battery. The newer Neo 10 lists 7,000 mAh.",
                "सबसे बड़ी बैटरी चाहिए। नए Neo 10 में 7,000 mAh बताई गई है।")],
        rivals=[("iqoo-neo-10", "iQOO Neo 10", NEO10, P("the newer Neo, with a 7,000 mAh typical battery and the Snapdragon 8s Gen 4.",
                                                       "नया Neo, जिसमें 7,000 mAh सामान्य बैटरी और Snapdragon 8s Gen 4 है।")),
                ("oneplus-13r", "OnePlus 13R", OP13R, P("compare it if you want a separate 2× zoom camera and a 6,000 mAh battery.",
                                                       "अलग 2× ज़ूम कैमरा और 6,000 mAh बैटरी चाहिए तो इसे देखें।"))],
        faqs=[(P("Does every game run at 144 Hz?", "क्या हर गेम 144 Hz पर चलता है?"),
               P("No. iQOO says 144 Hz works only in some supported games. The screen changes between 1 Hz and 144 Hz by itself.",
                 "नहीं। iQOO के मुताबिक 144 Hz कुछ ही गेम में चलता है। स्क्रीन 1 Hz से 144 Hz के बीच खुद बदलती है।"), NEO),
              (P("Is the 128 GB version slower?", "क्या 128 GB वाला धीमा है?"),
               P("Its storage is an older type. iQOO lists UFS 3.1 for 128 GB and UFS 4.0 for 256 GB.",
                 "उसका स्टोरेज पुरानी किस्म का है। iQOO 128 GB में UFS 3.1 और 256 GB में UFS 4.0 बताता है।"), NEO),
              (P("Is a charger in the box?", "क्या डिब्बे में चार्जर मिलता है?"),
               P("Yes, the Flipkart listing for the 8 GB + 256 GB phone names a charger and cable. iQOO also sells a refurbished one without accessories, so read the title carefully.",
                 "हाँ, 8 GB + 256 GB वाली Flipkart लिस्टिंग में चार्जर और केबल लिखे हैं। iQOO बिना सामान वाला रीफ़र्बिश्ड फ़ोन भी बेचता है, इसलिए नाम ध्यान से पढ़ें।"), NEO_FLIPKART)],
    ),
}


def _host_ok(url: str) -> bool:
    host = (urlsplit(url or "").hostname or "").removeprefix("www.")
    return any(host == h or host.endswith("." + h) for h in SHEET_HOSTS)


def extra_entries(keys: list[str], raw: dict, hi: bool) -> list[dict]:
    """Reviewed extra facts for the sheet of these phones; nothing for any other phone."""
    from python.phone_spec_completeness_reviews import extra_spec_entries

    key = next((k for k in keys if k in FULL_SHEET), "")
    if not key:
        return []
    card = raw.get(key) or {}
    kept = {k: v for k, v in (card.get("audit_extra_specifications") or {}).items() if v.get("label") not in SAID and _host_ok(v.get("source_url"))
            and (key, k) != ("iqoo|neo 9 pro", "storage_options")}
    rows = extra_spec_entries({"audit_extra_specifications": kept}, hindi=hi)
    rows += [{"key": "in_box" if label[0] == "In the box" else "", "label": label[hi], "value": value[hi], "source": url,
              "source_label": (urlsplit(url).hostname or "").removeprefix("www.")} for label, value, url in EXTRA.get(key, ())]
    return rows


def blocks(name: str, hi: bool) -> tuple[str, str]:
    """(top, end): the buying blocks before the sheet, and the rivals and questions after it."""
    d = PHONES.get(name)
    if not d:
        return "", ""
    i = int(hi)
    labels = ("स्क्रीन", "बैटरी", "कैमरा", "प्रोसेसर") if hi else ("Display", "Battery", "Cameras", "Processor")
    source, prefix = ("मूल स्रोत", "/hi/phones/") if hi else ("Original source", "/phones/")
    top = (f'<section class="cw-final-section cw-final-overview"><p class="cw-final-identity"><strong>{"भारत का 5G मॉडल" if hi else "India 5G model"}</strong> · {sourced(source, d["src"])}</p>'
           + highlights([(label, fact[i]) for label, fact in zip(labels, d["facts"])]) + "</section>")
    lists = "".join(f'<article><h3>{title[i]}</h3><ul>{"".join(f"<li>{escape(x[i])}</li>" for x in d[key])}</ul></article>'
                    for title, key in ((P("Buy it if", "लें अगर"), "buy"), (P("Skip it if", "न लें अगर"), "skip")))
    top += (f'<section class="cw-decision-lens" aria-labelledby="buyer-verdict"><h2 id="buyer-verdict">{"किसके लिए सही है?" if hi else "Who should buy it, and who should skip it?"}</h2>'
            f'<div class="cw-final-decisions">{lists}</div></section>')
    top += (f'<section id="buyer-variants" class="cw-final-section"><h2>{"भारत का वेरिएंट चुनें" if hi else "Choose an India variant"}</h2>'
            f'<p>{escape(d["variants"])} · {sourced(source, d["variants_src"])}</p></section>')
    rivals = "".join(f'<li>{sourced(label, ("/phones/" if slug == "oneplus-15" else prefix) + slug + "/")}: {escape(reason[i])} {sourced("स्रोत" if hi else "Specifications", src)}.</li>' for slug, label, src, reason in d["rivals"])
    end = f'<section id="buyer-comparison" class="cw-final-section"><h2>{"दो विकल्प भी देखें" if hi else "Compare two alternatives"}</h2><ul>{rivals}</ul>'
    if name == "iQOO 15":
        end += f'<p><a href="{"/hi" if hi else ""}{COMPARE}">{"iQOO 15 या OnePlus 15: पूरी तुलना" if hi else "iQOO 15 vs OnePlus 15: full comparison"}</a></p>'
    end += "</section>"
    asked = "".join(faq(escape(q[i]), escape(a[i]) + f' {sourced("स्रोत" if hi else "Source", url)}.') for q, a, url in d["faqs"])
    end += f'<section id="buyer-faq" class="cw-final-section"><h2>{"खरीदने से पहले सवाल" if hi else "Buyer FAQs"}</h2>{asked}</section>'
    return top, end


def short_answer(route: str) -> str:
    """The reviewed answer for the top of one of these pages, or blank."""
    hi = route.startswith("/hi/")
    return next((d["answer"][hi] for d in PHONES.values() if route.endswith(f'/phones/{d["slug"]}/')), "")


# --- comparison ---------------------------------------------------------------

COMPARE = "/compare/iqoo-15-vs-oneplus-15/"
ROWS = (
    (P("Screen", "स्क्रीन"), P("6.85-inch AMOLED, 3168 × 1440, up to 144 Hz", "6.85 इंच AMOLED, 3168 × 1440, 144 Hz तक"),
     P("6.78-inch LTPO AMOLED, 2772 × 1272, up to 165 Hz", "6.78 इंच LTPO AMOLED, 2772 × 1272, 165 Hz तक")),
    (P("Processor", "प्रोसेसर"), P("Snapdragon 8 Elite Gen 5", "Snapdragon 8 Elite Gen 5"),
     P("Snapdragon 8 Elite Gen 5", "Snapdragon 8 Elite Gen 5")),
    (P("RAM and storage", "RAM और स्टोरेज"), P("12 GB + 256 GB or 16 GB + 512 GB", "12 GB + 256 GB या 16 GB + 512 GB"),
     P("12 GB + 256 GB or 16 GB + 512 GB", "12 GB + 256 GB या 16 GB + 512 GB")),
    (P("Battery (typical)", "बैटरी (सामान्य)"), P("7,000 mAh", "7,000 mAh"), P("7,300 mAh", "7,300 mAh")),
    (P("Wired charging", "तार से चार्जिंग"), P("100 W", "100 W"), P("120 W", "120 W")),
    (P("Wireless charging", "वायरलेस चार्जिंग"), P("40 W, dock sold separately", "40 W, डॉक अलग से"), P("50 W AIRVOOC", "50 W AIRVOOC")),
    (P("Main camera", "मुख्य कैमरा"), P("50 MP with OIS", "50 MP, OIS के साथ"), P("50 MP with OIS", "50 MP, OIS के साथ")),
    (P("Ultrawide camera", "अल्ट्रावाइड कैमरा"), P("50 MP", "50 MP"), P("50 MP", "50 MP")),
    (P("Zoom camera", "ज़ूम कैमरा"), P("50 MP, 3× optical", "50 MP, 3× ऑप्टिकल"), P("50 MP, 3.5× optical, with OIS", "50 MP, 3.5× ऑप्टिकल, OIS के साथ")),
    (P("Front camera", "सेल्फ़ी कैमरा"), P("32 MP", "32 MP"), P("32 MP with autofocus", "32 MP, ऑटोफ़ोकस के साथ")),
    (P("Water and dust rating", "धूल-पानी की रेटिंग"), P("IP68 and IP69", "IP68 और IP69"), P("IP66, IP68, IP69 and IP69K (Croma listing)", "IP66, IP68, IP69 और IP69K (Croma लिस्टिंग)")),
    (P("Software", "सॉफ़्टवेयर"), P("OriginOS 6 on Android 16", "Android 16 पर OriginOS 6"), P("OxygenOS 16 on Android 16", "Android 16 पर OxygenOS 16")),
    (P("Update promise", "अपडेट का वादा"), P("5 years OS, 7 years security (Flipkart listing)", "5 साल OS, 7 साल सिक्योरिटी (Flipkart लिस्टिंग)"),
     P("Not stated on the pages we checked", "जिन पेजों को देखा, उन पर नहीं लिखा")),
    (P("Weight", "वज़न"), P("216 to 221 g by colour", "रंग के हिसाब से 216 से 221 ग्राम"), P("211 g (Sand Storm) or 215 g", "211 ग्राम (Sand Storm) या 215 ग्राम")),
    (P("Width", "चौड़ाई"), P("76.8 mm", "76.8 mm"), P("76.7 mm", "76.7 mm")),
    (P("Charger in the box", "डिब्बे में चार्जर"), P("Yes, on iQOO’s India store", "हाँ, iQOO के भारत वाले स्टोर पर लिखा है"), P("Yes", "हाँ")),
)


def comparison(hi: bool) -> str:
    from python.x500_iphone_comparison import page

    i, pre = int(hi), "/hi" if hi else ""
    t = lambda en, hin: hin if hi else en
    route = pre + COMPARE
    rows = "".join(f"<tr><th>{escape(k[i])}</th><td>{escape(a[i])}</td><td>{escape(b[i])}</td></tr>" for k, a, b in ROWS)
    title = t("iQOO 15 vs OnePlus 15: Which Should You Buy?", "iQOO 15 या OnePlus 15: कौन सा लें?")
    description = t("iQOO 15 vs OnePlus 15 for India: same chip, so compare screen, battery, charging, zoom camera, updates and weight before you buy.",
                    "iQOO 15 और OnePlus 15 में प्रोसेसर एक ही है। स्क्रीन, बैटरी, चार्जिंग, ज़ूम कैमरा, अपडेट और वज़न का फ़र्क आसान हिंदी में देखें।")
    link = lambda label, url: f'<a href="{escape(url)}" target="_blank" rel="nofollow noopener">{escape(label)} ↗</a>'
    body = f"""<p class="crumb"><a href="{SITE}{pre}/">{t("Home", "होम")}</a> › <a href="{SITE}{pre}/compare/">{t("Phone comparisons", "फ़ोन तुलना")}</a> › iQOO 15 vs OnePlus 15</p>
<article class="hero"><span class="badge">{t("India pages and listings", "भारत वाले पेज और लिस्टिंग")} · {t("Checked", "जाँचा")} <time datetime="{CHECKED}">{t("29 December 2026", "29 दिसंबर 2026")}</time></span>
<h1>{t("iQOO 15 or OnePlus 15: which should you buy?", "iQOO 15 या OnePlus 15: कौन सा लें?")}</h1>
<p>{t("Both phones use the same Snapdragon 8 Elite Gen 5, so do not choose on the processor. Choose the iQOO 15 for the sharper screen. Choose the OnePlus 15 for the bigger battery, faster charging and longer zoom.",
      "दोनों में एक ही Snapdragon 8 Elite Gen 5 है, इसलिए प्रोसेसर देखकर मत चुनिए। ज़्यादा साफ़ स्क्रीन चाहिए तो iQOO 15 लें। बड़ी बैटरी, तेज़ चार्जिंग और लंबा ज़ूम चाहिए तो OnePlus 15 लें।")}</p></article>
<section><h2>{t("Who should buy which phone?", "किसे कौन सा जमेगा?")}</h2><div class="grid"><div class="good"><h3>{t("Take the iQOO 15 if", "iQOO 15 लें अगर")}</h3><ul>
<li>{t("You read or watch a lot and want 3168 × 1440 sharpness.", "फ़ोन पर बहुत पढ़ते या देखते हैं और 3168 × 1440 वाली साफ़ स्क्रीन चाहिए।")}</li>
<li>{t("You will keep it for years. Its Flipkart listing states 5 years of OS updates and 7 years of security patches.", "कई साल रखना है। Flipkart लिस्टिंग में 5 साल OS अपडेट और 7 साल सिक्योरिटी पैच लिखे हैं।")}</li></ul></div>
<div class="good"><h3>{t("Take the OnePlus 15 if", "OnePlus 15 लें अगर")}</h3><ul>
<li>{t("You are often away from a charger: 7,300 mAh, and OnePlus claims a full charge in about 39 minutes.", "अक्सर चार्जर से दूर रहते हैं: बैटरी 7,300 mAh है और OnePlus करीब 39 मिनट में पूरा चार्ज होने का दावा करता है।")}</li>
<li>{t("You shoot faraway subjects. The zoom lens is 3.5× and has OIS.", "दूर की चीज़ों की फ़ोटो लेते हैं। ज़ूम लेंस 3.5× का है और उसमें OIS है।")}</li></ul></div></div></section>
<section><h2>{t("iQOO 15 vs OnePlus 15: specifications side by side", "iQOO 15 और OnePlus 15 के स्पेक्स आमने-सामने")}</h2><div class="compare"><table class="facts"><thead><tr><th>{t("What we compared", "क्या देखा")}</th><th>iQOO 15</th><th>OnePlus 15</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section><h2>{t("Gaming: is there a real difference?", "गेम में असली फ़र्क क्या है?")}</h2><p>{t("The processor is the same. The OnePlus 15 screen goes up to 165 Hz, the iQOO 15 up to 144 Hz. Most games do not reach either figure, and iQOO says its 144 fps mode adds frames and depends on the game. We have not tested heat or frame rates on either phone.",
      "प्रोसेसर एक ही है। OnePlus 15 की स्क्रीन 165 Hz तक जाती है, iQOO 15 की 144 Hz तक। ज़्यादातर गेम यहाँ तक पहुँचते ही नहीं, और iQOO के मुताबिक उसका 144 fps मोड बीच के फ़्रेम जोड़ता है और गेम पर निर्भर है। हमने दोनों में गर्मी या फ़्रेम रेट नहीं नापा।")}</p></section>
<section><h2>{t("Battery and charging: OnePlus 15 leads on paper", "बैटरी और चार्जिंग: काग़ज़ पर OnePlus 15 आगे")}</h2><p>{t("It has 300 mAh more, 120 W against 100 W with a cable, and 50 W against 40 W without one. Both boxes list a charger. A wireless charger costs extra for either phone.",
      "इसमें 300 mAh ज़्यादा है। तार से 120 W मिलता है, iQOO में 100 W। वायरलेस में 50 W, iQOO में 40 W। दोनों के डिब्बे में चार्जर लिखा है। वायरलेस चार्जर दोनों के लिए अलग से खरीदना होगा।")}</p></section>
<section><h2>{t("Camera: what changes?", "कैमरा: क्या बदलता है?")}</h2><p>{t("Both have three 50 MP rear cameras. The OnePlus zoom reaches a little further, 3.5× against 3×, and its selfie camera has autofocus. OnePlus also lists 4K video at 120 fps; the iQOO 15 page gives no video recording figure. Megapixels alone do not decide photo quality.",
      "दोनों में पीछे 50 MP के तीन कैमरे हैं। OnePlus का ज़ूम थोड़ा आगे जाता है, 3× की जगह 3.5×, और उसके सेल्फ़ी कैमरे में ऑटोफ़ोकस है। OnePlus 4K वीडियो 120 fps पर बताता है; iQOO 15 के पेज पर वीडियो का आँकड़ा नहीं है। सिर्फ़ MP से फ़ोटो की क्वालिटी तय नहीं होती।")}</p></section>
<section><h2>{t("Before you pay", "पैसे देने से पहले")}</h2><ul><li>{t("Compare the same RAM and storage on both phones, on the same day.", "दोनों फ़ोन का एक जैसा RAM और स्टोरेज वाला वेरिएंट एक ही दिन मिलाएँ।")}</li>
<li>{t("Hold both if you can. They are large phones of almost the same width.", "हो सके तो दोनों हाथ में लेकर देखें। दोनों बड़े फ़ोन हैं और चौड़ाई लगभग बराबर है।")}</li>
<li>{t("Read the box list on the exact listing and check the seller’s warranty.", "जिस लिस्टिंग से खरीद रहे हैं, उसमें डिब्बे की सूची और बेचने वाले की वारंटी देखें।")}</li></ul></section>
<section><h2>{t("Where these facts come from", "जानकारी कहाँ से ली")}</h2><p>{t("We have not used these phones ourselves.", "हमने ये फ़ोन खुद चलाकर नहीं देखे हैं।")}</p><ul><li>{link(t("iQOO 15 specifications, iQOO India", "iQOO 15 के स्पेक्स, iQOO India"), I15_SPEC)}</li><li>{link(t("iQOO 15 product page, iQOO India", "iQOO 15 का पेज, iQOO India"), I15)}</li><li>{link(t("iQOO 15 versions and box, iQOO India store", "iQOO 15 के वेरिएंट और डिब्बा, iQOO India स्टोर"), I15_STORE)}</li><li>{link(t("iQOO 15 update promise, Flipkart listing", "iQOO 15 का अपडेट वादा, Flipkart लिस्टिंग"), I15_FLIPKART)}</li><li>{link(t("OnePlus 15 product page, OnePlus India", "OnePlus 15 का पेज, OnePlus India"), OP15)}</li><li>{link(t("OnePlus 15 resolution, IP rating and box, Croma listing", "OnePlus 15 का रेज़ोल्यूशन, IP रेटिंग और डिब्बा, Croma लिस्टिंग"), OP15_CROMA)}</li></ul></section>
<p><a href="{SITE}{pre}/phones/iqoo-15/">{t("iQOO 15: full page", "iQOO 15 का पूरा पेज")}</a> · <a href="{SITE}/phones/oneplus-15/">{t("OnePlus 15: full page", "OnePlus 15 का पूरा पेज (English)")}</a> · <a href="{SITE}{pre}/compare/">{t("Compare other phones", "दूसरे फ़ोन की तुलना")}</a></p>"""
    schema = {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": description, "url": SITE + route,
              "inLanguage": t("en-IN", "hi-IN"), "dateModified": CHECKED, "author": {"@type": "Organization", "name": "Coupon World"}}
    return page(title, description, SITE + route, body, schema, hi=hi, twin=(COMPARE, "/hi" + COMPARE))


def publish(root: Path) -> int:
    """Write both comparison pages, link them from the compare hubs and list them in the sitemap."""
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    tree = ET.parse(root / "sitemap.xml")
    for hi in (False, True):
        route = ("/hi" if hi else "") + COMPARE
        target = root / route.strip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(comparison(hi), "utf-8")
        node = ET.SubElement(tree.getroot(), f"{{{ns}}}url")
        ET.SubElement(node, f"{{{ns}}}loc").text = SITE + route
        ET.SubElement(node, f"{{{ns}}}lastmod").text = CHECKED
        hub = root / (("hi/" if hi else "") + "compare/index.html")
        markup = hub.read_text("utf-8")
        words = "iQOO 15 या OnePlus 15: कौन सा लें?" if hi else "iQOO 15 or OnePlus 15: which should you buy?"
        hub.write_text(markup.replace("</main>", f'<p><a href="{route}">{words}</a></p></main>', 1), "utf-8")
    tree.write(root / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    return 2

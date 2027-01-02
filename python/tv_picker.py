"""Render the source-backed TV picker and its model detail pages."""
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit

from python.product_artwork import GENERIC_CAPTION, TV_ART as TV_THUMB_ART, artwork_figure
from python.tv_dated_prices import format_tv_price, price_context, tv_dated_prices
from python.tv_compact_research import CHECKED as COMPACT_CHECKED
from python.tv_50_live_page import (
    REVIEWED_CODES, XIAOMI_REVIEW, compatibility_block, category_records,
    esc, spec_popup,
)

SITE = "https://coupon-world.in"
SIZE_GUIDES = {
    32: ("करीब 5 फ़ुट की दूरी से शुरू करें।", "क्या 32 इंच TV छोटे बेडरूम में ठीक है?", "छोटे कमरे में स्क्रीन और स्टैंड की चौड़ाई नापें। पास से बैठते हैं तो रेज़ोल्यूशन भी देखें।"),
    42: ("42 इंच OLED TV तभी चुनें जब आपकी बैठने की जगह और इस्तेमाल उसके पक्ष में हों: PS5 और फ़िल्मों के लिए बढ़िया विकल्प, पर दिनभर Excel या PDF के लिए पहले 31.5 इंच 4K मॉनिटर से मिलाएँ।", "42 और 43 इंच TV में क्या फ़र्क़ है?", "एक इंच का अंतर छोटा है; पैनल और उपयोग का अंतर बड़ा हो सकता है। यहाँ दिए 42 इंच LG OLED को सामान्य OTT/DTH के लिए 43 इंच LED/QLED विकल्पों से मिलाएँ। 4K 120 Hz चाहिए तो सही मॉडल पर HDMI इनपुट की पुष्टि करें।"),
    43: ("करीब 6 फ़ुट की दूरी पर 40–43 इंच से शुरुआत करें।", "43 इंच में Full HD और 4K कैसे चुनें?", "पास से देखते हैं या 4K स्ट्रीमिंग करते हैं तो 4K लें। सामान्य HD चैनलों के लिए अपस्केलिंग की क्वालिटी भी देखें।"),
    55: ("करीब 8 फ़ुट पर 50–55 इंच से शुरुआत करें।", "55 इंच में गेमिंग के लिए क्या देखें?", "कंसोल के लिए नेटिव रिफ़्रेश रेट और HDMI पर 4K 120 Hz इनपुट की पुष्टि करें।"),
    65: ("करीब 10 फ़ुट पर 65 इंच से शुरुआत करें।", "65 इंच TV लगाते समय क्या नापें?", "दीवार या स्टैंड की चौड़ाई, माउंट के लिए जगह और डिलीवरी का रास्ता नापें।"),
    75: ("करीब 12 फ़ुट या उससे ज़्यादा दूरी पर 75 इंच से शुरुआत करें।", "75 इंच TV खरीदने से पहले क्या जाँचें?", "दरवाज़े और लिफ़्ट से डिब्बा निकलेगा या नहीं, वॉल-माउंट की क्षमता और इंस्टॉलेशन की शर्तें दुकान से पक्की करें।"),
}
SIZE_GUIDES_EN = {
    32: ("Start at about 5 ft viewing distance.", "Is a 32-inch TV right for a small bedroom?", "Measure the screen and stand width for a small room. If you sit close, check the resolution too."),
    42: ("A 42-inch TV suits viewing from 4 to 6 ft — a bedroom, a study, or a desk used as a monitor.", "How does a 42-inch TV compare with a 43-inch TV?", "The screens are almost the same size, but the market is not. In India, 42 inch is almost only LG OLED, and it costs over a lakh (see the dated price check above). 43-inch TVs are LED and QLED and cost a fraction of that — compare them in the 43-inch guide. OLED gives deeper blacks and 120 Hz gaming; for TV channels and OTT alone, a 43-inch is enough."),
    43: ("Start with 40–43 inch at about 6 ft.", "Full HD or 4K in a 43-inch TV?", "Pick 4K if you sit close or stream 4K. For ordinary HD channels, check the upscaling quality as well."),
    55: ("Start with 50–55 inch at about 8 ft.", "What should I check in a 55-inch TV for gaming?", "For a console, confirm native refresh rate and 4K 120 Hz input over HDMI."),
    65: ("Start with 65 inch at about 10 ft.", "What should I measure before fitting a 65-inch TV?", "Measure wall or stand width, mounting clearance and the delivery path."),
    75: ("Start with 75 inch at about 12 ft or more.", "What should I check before buying a 75-inch TV?", "Check that the box fits through doors and the lift, the wall-mount rating and the retailer's installation terms."),
}
SIZE_CHECKS = {
    32: ("32 इंच में HD (1366×768) आम है। पास से टेक्स्ट पढ़ते हैं या मॉनिटर की तरह इस्तेमाल करेंगे तो Full HD की तुलना करें।",
         "स्मार्ट OS में आपके OTT ऐप (Hotstar, Prime Video, YouTube) हैं या नहीं, यह जाँचें।",
         "दीवार पर लगाना हो तो ब्रैकेट डिब्बे में है या अलग से खरीदना है, यह दुकान से पूछें।"),
    42: ("दूरी: 4 फ़ुट (1.3 मीटर) पर 42 इंच आँखों के सामने ~40° भरता है, यानी सिनेमा जैसा; 6 फ़ुट पर ~28°। 7 फ़ुट से दूर बैठते हैं तो यह छोटा लगेगा — 48 या 55 इंच देखें।",
         "नेटिव रिफ़्रेश (120 Hz) और VRR की अधिकतम दर (144 या 165 Hz) अलग चीज़ें हैं। PS5 के लिए 4K 120 Hz काफ़ी है; 144/165 Hz का फ़ायदा PC गेमिंग में है।",
         "स्टैंड के साथ चौड़ाई 93.2 सेमी और गहराई 17 सेमी है (LG के आँकड़े); टेबल इससे बड़ी हो। 42 इंच स्क्रीन का तिरछा माप है, स्टैंड का नहीं।"),
    43: ("43 इंच में 4K और Full HD दोनों मिलते हैं; 6 फ़ुट से पास बैठते हैं तो 4K का फ़र्क़ दिखता है।",
         "कम से कम 2 HDMI पोर्ट देखें — सेट-टॉप बॉक्स और साउंडबार/कंसोल दोनों के लिए।",
         "स्पीकर के वॉट से ज़्यादा ज़रूरी है कि आवाज़ साफ़ हो; छोटे कमरे में 20–24 W आम तौर पर काफ़ी है।"),
    55: ("55 इंच में 4K आम है; HDR10 के साथ Dolby Vision या HDR10+ स्ट्रीमिंग में मदद करते हैं।",
         "PS5/Xbox के लिए नेटिव 120 Hz और HDMI 2.1 (4K 120 Hz इनपुट) दोनों पक्के करें; MEMC या DLG वाला “120 Hz” नेटिव नहीं होता।",
         "साउंडबार लगाना है तो HDMI eARC पोर्ट देखें।"),
    65: ("65 इंच पर बैकलाइट का फ़र्क़ ज़्यादा दिखता है; तेज़ रोशनी वाले कमरे में Mini-LED या QLED, अँधेरे कमरे में OLED बेहतर रहता है।",
         "स्टैंड की चौड़ाई और टेबल का साइज़ नापें; कई 65 इंच TV के पैर किनारों पर होते हैं।",
         "डिलीवरी के लिए दरवाज़े और लिफ़्ट से डिब्बा निकलेगा या नहीं, पहले देख लें।"),
    75: ("75 इंच पर कमज़ोर अपस्केलिंग और बैकलाइट की कमियाँ साफ़ दिखती हैं; पैनल टाइप और लोकल डिमिंग पर ध्यान दें।",
         "दीवार की मज़बूती और वॉल-माउंट ब्रैकेट की क्षमता TV के वज़न से ज़्यादा होनी चाहिए।",
         "इंस्टॉलेशन की शर्तें और वारंटी (पैनल पर अलग वारंटी है या नहीं) दुकान से पक्की करें।"),
}
SIZE_CHECKS_EN = {
    32: ("HD (1366×768) is common at 32 inches. Compare Full HD if you sit close or read text on the TV.",
         "Check that the smart OS has your OTT apps (Hotstar, Prime Video, YouTube).",
         "If you will wall-mount it, ask the retailer whether the bracket is in the box."),
    42: ("At 4 ft (1.22 m) a 42-inch screen fills about 42° of your view. At 6 ft it fills about 29°. Beyond 7 ft, compare 48 or 55 inches.",
         "Check the full India suffix on an older C3, C4 or C5. Ask for a dated invoice and panel coverage in writing.",
         "If the desk is close, test your own document and game menus from the chair before committing to a TV."),
    43: ("43-inch TVs come in both 4K and Full HD; closer than 6 ft, 4K is visibly sharper.",
         "Look for at least 2 HDMI ports — one for the set-top box, one for a soundbar or console.",
         "Clear sound matters more than speaker watts; 20–24 W is usually enough for a small room."),
    55: ("4K is standard at 55 inch; Dolby Vision or HDR10+ on top of HDR10 help with streaming.",
         "For PS5/Xbox confirm both native 120 Hz and HDMI 2.1 (4K 120 Hz input); a MEMC or DLG “120 Hz” is not native.",
         "If you will add a soundbar, look for an HDMI eARC port."),
    65: ("Backlight differences show more at 65 inch: Mini-LED or QLED for bright rooms, OLED for dark rooms.",
         "Measure the stand and your table; many 65-inch TVs have feet at the edges.",
         "Check that the box will fit through your doors and lift before delivery."),
    75: ("Weak upscaling and backlight flaws are obvious at 75 inch; look closely at panel type and local dimming.",
         "The wall and the mount bracket must be rated above the TV's weight.",
         "Confirm installation terms and warranty (including any separate panel warranty) with the retailer."),
}


def screen_cm(size):
    return round(size * 0.8716 * 2.54), round(size * 0.4903 * 2.54)


DISTANCES = ((5, 32, 32), (6, 40, 43), (8, 50, 55), (10, 65, 65), (12, 75, None))
USES = {
    "gaming": ("गेमिंग / PS5", "दर्ज नेटिव रिफ़्रेश कम से कम 120 Hz, और HDMI 2.1 या HDMI पर 4K 120 Hz+ इनपुट की पुष्टि।"),
    "bright": ("रोशनी वाला कमरा", "QD Mini-LED, Mini-LED या QLED। स्क्रीन पर पड़ने वाली चमक भी जाँचें।"),
    "movies": ("फ़िल्में", "Dolby Vision या OLED पैनल।"),
    "bedroom": ("बेडरूम", "32 से 43 इंच की स्क्रीन।"),
    "sound": ("आवाज़", "कम से कम 40 W स्पीकर या Dolby Atmos।"),
    "cricket": ("क्रिकेट", "120 Hz स्क्रीन। इससे मदद मिलती है, पर ज़रूरी नहीं: अच्छे 60 Hz TV पर भी क्रिकेट ठीक दिखता है।"),
}
USES_EN = {
    "gaming": ("Gaming / PS5", "Documented native refresh of at least 120 Hz, plus HDMI 2.1 or confirmed 4K 120 Hz+ input."),
    "bright": ("Bright room", "QD Mini-LED, Mini-LED or QLED. Check screen reflections too."),
    "movies": ("Movies", "Dolby Vision or an OLED panel."),
    "bedroom": ("Bedroom", "A 32 to 43-inch screen."),
    "sound": ("Sound", "At least 40 W of speakers or Dolby Atmos."),
    "cricket": ("Cricket", "120 Hz screen. Helpful, not essential: a good 60 Hz TV also shows cricket well."),
}
FAQ = (
    ("QLED और Mini-LED में क्या फ़र्क़ है?", "QLED रंग की परत (quantum dot) बताता है, Mini-LED बैकलाइट बताता है। कुछ TV में दोनों होते हैं।"),
    ("60 Hz और 120 Hz में क्या फ़र्क़ है?", "नेटिव 120 Hz पैनल एक सेकंड में ज़्यादा फ़्रेम दिखाता है। DLG या मोशन वाले लेबल को नेटिव 120 Hz मानने से पहले स्पेक शीट देखें।"),
    ("मेरे कमरे के लिए कितना बड़ा TV ठीक रहेगा?", "अपनी सीट से स्क्रीन तक की दूरी नापें। 8 फ़ुट पर 55 इंच से शुरू करें, फिर कमरे और दीवार की चौड़ाई देखें।"),
    ("Google TV और Tizen में कैसे चुनें?", "आपके स्ट्रीमिंग ऐप, कास्टिंग और फ़ोन के साथ काम करना — यह उसी मॉडल पर जाँचें।"),
    ("वारंटी और इंस्टॉलेशन कैसे जाँचें?", "India मॉडल कोड, विक्रेता, पिन कोड और वॉल-माउंट की शर्तें खरीदने से पहले दुकान और कंपनी से मिलाएँ।"),
)
FAQ_EN = (
    ("What is the difference between QLED and Mini-LED?", "QLED describes the colour layer (quantum dots); Mini-LED describes the backlight. Some TVs use both."),
    ("What is the difference between 60 Hz and 120 Hz?", "A native 120 Hz panel can show more frames per second. Check the spec sheet before treating a DLG or motion label as native 120 Hz."),
    ("How big a TV is right for my room?", "Measure from your seat to the screen. Start at 55 inch for 8 ft, then check room and wall width."),
    ("How do I choose between Google TV and Tizen?", "Check your streaming apps, casting and phone compatibility on the exact model."),
    ("How do I check warranty and installation?", "Match the India model code, seller, PIN code and wall-mount terms with the retailer and maker before you buy."),
)
LANGS = ("en", "hi")
VIDEOS = (("size", "Size", "साइज़"), ("quality", "Quality", "क्वालिटी"), ("budget", "Budget", "बजट"))


def T(lang, en, hi):
    return hi if lang == "hi" else en


def localized(path, lang):
    return "/hi" + path if lang == "hi" else path


def clean(value):
    value = str(value or "").strip()
    return "" if value.casefold() in {"unknown", "not verified", "unverified", "n/a", "none"} else value


def distance_bounds(label):
    return f"{label[1]}+" if label[2] is None else f"{label[1]}-{label[2]}"


def native_refresh(row):
    value = clean(row.get("refresh"))
    if re.search(r"claim|verify|third.party|retailer|conflict", value, re.I):
        return None
    match = re.match(r"^(\d+)\s*Hz\b", value, re.I)
    return int(match[1]) if match else None


def panel(row):
    value = clean(row.get("technology"))
    for name, pattern in (
        ("QD Mini-LED", r"(?:qd|quantum dot).*mini"),
        ("Mini-LED", r"mini[ -]?led"), ("QNED", r"qned"),
        ("OLED", r"oled"), ("QLED", r"qled"), ("LED", r"led|lcd"),
    ):
        if re.search(pattern, value, re.I):
            return name
    return ""


def panel_key(row):
    return panel(row).casefold().replace(" ", "-") or "not-documented"


def use_tags(row):
    hz = native_refresh(row)
    tech = panel(row)
    fast = hz is not None and hz >= 120
    return [key for key, passed in {
        "gaming": fast and bool(re.search(r"\bHDMI\s*2\.1\b|\b4K\s*1(?:[2-9]\d)\s*Hz\b|\b4K1[2-9]\d\b", clean(row.get("hdmi")), re.I)),
        "bright": tech in {"QD Mini-LED", "Mini-LED", "QLED"} or row.get("code") == "OLED55G6PLA",
        "movies": tech == "OLED" or "dolby vision" in clean(row.get("hdr")).casefold(),
        "bedroom": 32 <= int(row.get("size") or 0) <= 43,
        "sound": (row.get("speaker_watts") or 0) >= 40 or "dolby atmos" in clean(row.get("audio_formats")).casefold(),
        "cricket": fast,
    }.items() if passed]


def shop_urls(row):
    query = clean(row.get("code")) or f'{row["brand"]} {row["model"]}'
    defaults = {
        "amazon": "https://www.amazon.in/s?" + urlencode({"k": query, "tag": "guru07cc-21"}),
        "flipkart": "https://www.flipkart.com/search?" + urlencode({"q": query}),
        "croma": "https://www.croma.com/search/?" + urlencode({"text": query}),
    }
    for key, host in (("flipkart", "flipkart.com"), ("croma", "croma.com")):
        value = urlsplit(clean(row.get(key)))
        if value.scheme == "https" and value.hostname in {host, "www." + host} and re.search(r"/p/[^/]+", value.path):
            query_string = urlencode([(k, v) for k, v in parse_qsl(value.query) if k.casefold() != "tag"])
            defaults[key] = value._replace(query=query_string, fragment="").geturl()
    # This exact catalogue SKU is embedded in the saved India Amazon listing.
    amazon = urlsplit(clean(row.get("amazon")))
    match = re.search(r"/dp/([A-Z0-9]{10})(?:/|$)", amazon.path)
    if (match and amazon.scheme == "https" and amazon.hostname in {"amazon.in", "www.amazon.in"}
            and row.get("code") and re.search(r"(?<![a-z0-9])" + re.escape(row["code"]) + r"(?![a-z0-9])", amazon.path.split("/dp/")[0], re.I)):
        defaults["amazon"] = f"https://www.amazon.in/dp/{match[1]}?tag=guru07cc-21"
    return defaults


def store_cta(store, url, lang):
    name = {"amazon": "Amazon", "flipkart": "Flipkart", "croma": "Croma"}[store]
    path = urlsplit(url).path.rstrip("/")
    is_search = path in {"/s", "/search"}
    return T(lang, f"{name} search" if is_search else f"{name} listing",
             f"{name} पर खोजें" if is_search else f"{name} की लिस्टिंग")


def model_route(row, lang="en"):
    if row.get("route"):
        return row["route"]
    existing = REVIEWED_CODES.get((row["brand"], row.get("code")))
    slug = existing or re.sub(r"[^a-z0-9]+", "-", f'{row["brand"]} {row.get("code") or row["model"]}'.casefold()).strip("-")
    return localized(f"/tvs/{slug}/", lang)


def fields(row):
    resolution = clean(row.get("resolution"))
    if re.search(r"3840\s*[x×]\s*2160", resolution, re.I) or resolution.casefold() == "4k uhd":
        resolution = "4K UHD (3840×2160)"
    watts = row.get("speaker_watts")
    return {
        "Size": f'{row["size"]} inch', "Panel": panel(row),
        "Resolution": resolution, "Refresh": clean(row.get("refresh")),
        "Gaming input": clean(row.get("gaming_mode")), "HDR": clean(row.get("hdr")), "OS": clean(row.get("os")), "HDMI": clean(row.get("hdmi")),
        "With stand (W × H × D)": clean(row.get("cabinet")),
        "Without stand (W × H × D)": clean(row.get("sans_stand")),
        "Mount": clean(row.get("mount")),
        "Sound": " · ".join(filter(None, [f"{watts:g} W" if watts is not None else "", clean(row.get("audio_formats"))])),
    }


LABELS_HI = {"Without stand (W × H × D)": "बिना स्टैंड (चौ × ऊँ × ग)", "Mount": "वॉल माउंट", "Size": "साइज़", "Panel": "पैनल", "Resolution": "रेज़ोल्यूशन", "Refresh": "रिफ़्रेश रेट", "HDR": "HDR",
             "Gaming input": "गेमिंग इनपुट", "OS": "स्मार्ट OS", "HDMI": "HDMI", "Sound": "आवाज़", "Model code": "मॉडल कोड", "With stand (W × H × D)": "स्टैंड सहित (चौ × ऊँ × ग)"}


def label(key, lang):
    return LABELS_HI.get(key, key) if lang == "hi" else key


def size_text(size, lang):
    return T(lang, f"{size} inch", f"{size} इंच")


TV_ART = ('<figure class="tv-art"><img src="/assets/tv-illustrations/tv-3d-960.webp" '
          'srcset="/assets/tv-illustrations/tv-3d-480.webp 480w, /assets/tv-illustrations/tv-3d-960.webp 960w" '
          'sizes="(min-width: 900px) 460px, 92vw" width="960" height="640" '
          'alt="Illustration of a smart TV"><figcaption>' + GENERIC_CAPTION + '</figcaption></figure>')
TV_ART_HI = TV_ART.replace('alt="Illustration of a smart TV"', 'alt="चित्र — किसी ब्रांड या मॉडल की असली फ़ोटो नहीं"')


def tv_graphic_note(lang):
    note = T(lang, "TV card graphics show screen size and panel type, not model photos.",
             "कार्ड के चित्र सिर्फ़ स्क्रीन साइज़ और पैनल टाइप दिखाते हैं।")
    return f'<p class="grid-note">{GENERIC_CAPTION}. {note}</p>'


def hero_video(lang):
    """One player at the top of the hub with three tabs; the clips load only when played."""
    tabs = "".join(
        f'<button type="button" data-src="/assets/tv-videos/tv-guide-{key}.mp4" data-poster="/assets/tv-videos/tv-guide-{key}.webp"'
        f' aria-pressed="{"true" if key == "size" else "false"}">{T(lang, en, hi)}</button>' for key, en, hi in VIDEOS)
    return ('<div class="hero-video"><video id="tv-guide-video" controls preload="none" playsinline width="960" height="540" '
            'poster="/assets/tv-videos/tv-guide-size.webp"><source src="/assets/tv-videos/tv-guide-size.mp4" type="video/mp4"></video>'
            f'<div class="vtabs" role="group" aria-label="{T(lang, "Video guides", "वीडियो गाइड")}">{tabs}</div>'
            f'<p class="vnote">{T(lang, "Three 1-minute video guides (in Hindi) · illustrations, not real products", "1-1 मिनट की 3 वीडियो गाइड · चित्र, असली प्रोडक्ट नहीं")}</p></div>')


def lang_switch(path, lang):
    other = "hi" if lang == "en" else "en"
    target = localized(path, other)
    return f'<a class="lang-switch" href="{target}" hreflang="{other}" lang="{other}">{T(lang, "हिंदी में पढ़ें", "Read in English")}</a>'


def head(title, description, canonical, schema=None, *, noindex=False, lang="hi", base_path=None, compact_schema=False):
    structured = json.dumps(schema, ensure_ascii=False, separators=(",", ":") if compact_schema else None).replace("<", "\\u003c") if schema else ""
    alternates = ""
    if base_path:
        alternates = (f'<link rel="alternate" hreflang="en-IN" href="{SITE}{base_path}">'
                      f'<link rel="alternate" hreflang="hi-IN" href="{SITE}/hi{base_path}">'
                      f'<link rel="alternate" hreflang="x-default" href="{SITE}{base_path}">')
    return (
        f'<!doctype html><html lang="{T(lang, "en-IN", "hi-IN")}"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{esc(title)}</title><meta name="description" content="{esc(description)}">'
        f'<meta name="robots" content="{"noindex" if noindex else "index"},follow">'
        f'<link rel="canonical" href="{SITE}{canonical}">{alternates}'
        f'<meta property="og:title" content="{esc(title)}"><meta property="og:url" content="{SITE}{canonical}">'
        f'<meta property="og:description" content="{esc(description)}">'
        f'<meta property="og:image" content="{SITE}/assets/tv-picker-og.png">'
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        '<link rel="stylesheet" href="/assets/tv-picker.css?v=tv-facets-20261206">'
        + (f'<script type="application/ld+json">{structured}</script>' if structured else "") + "</head>"
    )


def short_refresh(row, lang):
    """Cards show a short refresh figure; the full source wording stays on the model page."""
    value = clean(row.get("refresh"))
    hz = native_refresh(row)
    if hz:
        return f"{hz} Hz"
    if row.get("code") == "QA55QN90FAULXL":
        return T(lang, "120 Hz (store listing)", "120 Hz (दुकान की लिस्टिंग)")
    rate = re.match(r"^(\d+ Hz)", value)
    if rate:
        return T(lang, f"{rate[1]} (store listing)", f"{rate[1]} (दुकान की लिस्टिंग)")
    # The model page already records a rate and its source; show the same figure here.
    from python.tv_facts_page import facts
    known = (facts().get(row.get("code")) or {}) if row.get("code") else {}
    if known.get("hz") and not known.get("hzc"):
        if known.get("hzn") == "upto":
            return T(lang, f'Up to {known["hz"]} Hz', f'{known["hz"]} Hz तक')
        if known["kind"] == "maker" and known.get("hzn") != "listing":
            return f'{known["hz"]} Hz'
        return T(lang, f'{known["hz"]} Hz (store listing)', f'{known["hz"]} Hz (दुकान की लिस्टिंग)')
    return "" if not value else T(lang, "Native rate unconfirmed; see source", "नेटिव रेट की पुष्टि बाकी; स्रोत देखें")


def card(row, index, lang="en", *, show_store_notes=False):
    data = fields(row)
    urls = shop_urls(row)
    name = f'{row["brand"]} {row["model"]}'
    path = model_route(row, lang)
    tags = use_tags(row)
    uses = USES if lang == "hi" else USES_EN
    dialog_id = f"tv-spec-{index}"
    pending = (f'<span class="pending">{T(lang, "Not yet verified", "जाँच बाकी")}</span>'
               if row.get("status") == "Review required" or not clean(row.get("official")) else "")
    # Source labels keep a retailer listing distinct from maker confirmation.
    if int(row["size"]) == 75:
        from python import tv_buying_checks
        proof = {"75NU885": ("LG India · 75NU885BPLA", tv_buying_checks.LG75),
                 "75V6B": ("Croma · 75V6B", tv_buying_checks.TCL_RETAIL),
                 "L75MB-APIN": ("Reliance Digital · L75MB-APIN", tv_buying_checks.MI_RETAIL)}.get(row.get("code"))
        if proof:
            # Keep the catalogue compact. The size page carries the full evidence.
            if show_store_notes:
                source_label = esc(proof[0].split(" · ")[0])
                pending = f'<a href="{localized("/tvs/75-inch/", lang)}#tv-75-choices">{source_label}</a>'
            else:
                pending = tv_buying_checks.source(proof[1], proof[0])
    existing = REVIEWED_CODES.get((row["brand"], row.get("code")))
    dialog = spec_popup(dialog_id, name, existing, row.get("code")) if lang == "en" and (existing or row.get("code") in XIAOMI_REVIEW) else ""
    # Single-quoted attribute: JSON double quotes need no entity escaping, which keeps the hub under its size budget.
    shown = dict(data, Refresh=short_refresh(row, lang))
    compare = json.dumps({"specs": {k: v for k, v in shown.items() if v}},
                         ensure_ascii=False, separators=(",", ":"))
    compare = compare.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("'", "&#39;")
    shown["Refresh"] = shown["Refresh"] or T(lang, "Not confirmed", "पुष्टि बाकी")
    def spec_rows(keys):
        return "".join(f'<div><dt>{label(key, lang)}</dt><dd>{esc(shown[key])}</dd></div>' for key in keys if shown[key])
    specs = spec_rows(("Resolution", "Refresh"))
    extra_specs = spec_rows(("Gaming input", "HDR", "OS", "Sound", "HDMI", "With stand (W × H × D)", "Without stand (W × H × D)")) if row.get("standout") else spec_rows(("Gaming input", "HDR", "OS"))
    standout = clean(row.get("standout_hi" if lang == "hi" else "standout"))
    standout_html = f'<p class="tv-standout">{esc(standout)}</p>' if standout else ""
    code = clean(row.get("code"))
    code_html = f'<p class="tv-model-code">{esc(code)}</p>' if row.get("standout") and code else ""
    extra_specs = f'<dl>{extra_specs}</dl>' if extra_specs else ""
    badges = "".join(f'<span>{esc(uses[key][0])}</span>' for key in tags[:2])
    spec_link = f' data-tv-spec="{dialog_id if dialog else "tv-shared-spec"}" aria-haspopup="dialog"' if lang == "en" else ""
    tone = (data["Panel"] or "LED").split()[-1].lower()
    from python.product_store_offer_notes import notes_html
    extra_prices = notes_html("tv", code, hindi=lang == "hi", compact=True) if show_store_notes else ""
    observation = tv_dated_prices().get(code)
    price_data = f' data-dated-price="{observation["price"]}"' if observation else ""
    price_copy = (f'<p class="tv-standout tv-dated-price">{T(lang, "Recorded price", "दर्ज कीमत")}: '
                  f'₹{format_tv_price(observation["price"])} · <a href="{esc(observation["url"])}">{esc(observation["store"])}</a> · '
                  f'<time datetime="{observation["date"]}">{observation["date"]}</time>{price_context(observation, lang == "hi")}</p>') if observation else ""
    return (
        f'<article class="tv50-card" data-size="{esc(row["size"])}" data-panel="{panel_key(row)}" data-use="{esc(" ".join(tags))}" data-hz="{native_refresh(row) or ""}" data-compare-record=\'{compare}\'{price_data}>'
        f'<div class="tv-thumb t-{esc(tone)}"><b>{esc(row["size"])}″</b><i>{esc(data["Panel"])}</i></div>'
        + (f'<div class="badges">{pending}</div>' if pending else "") +
        f'<h3><a href="{esc(path)}">{esc(name)}</a></h3>{code_html}{standout_html}{price_copy}{extra_prices}<div class="badges uses">{badges}</div><dl>{specs}</dl>'
        f'<div class="buy"><a class="primary" href="{esc(urls["amazon"])}" rel="sponsored nofollow">{store_cta("amazon", urls["amazon"], lang)} ↗</a>'
        f'</div><details class="tv-card-more"><summary>{T(lang, "More specs &amp; stores", "और जानकारी व दुकानें")}</summary>'
        f'{extra_specs}<div class="alt"><a href="{esc(urls["flipkart"])}" rel="sponsored nofollow">{store_cta("flipkart", urls["flipkart"], lang)} ↗</a>'
        f'<a href="{esc(urls["croma"])}" rel="sponsored nofollow">{store_cta("croma", urls["croma"], lang)} ↗</a></div></details>'
        f'<div class="card-foot"><a href="{esc(path)}"{spec_link}>{T(lang, "Full specs →", "पूरी जानकारी →")}</a>'
        f'<label class="compare-choice" hidden><input type="checkbox"> {T(lang, "Compare", "तुलना")}</label></div>{dialog}</article>'
    )


def research_payload():
    """Machine-readable reviewed records that scripts/quality_audit.py verifies on the hub."""
    records = category_records()
    payload = json.dumps({"category": "tvs", "records": records}, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace("&", "\\u0026")
    anchors = "".join(f'<span data-model="{esc(record["slug"])}" hidden></span>' for record in records)
    return anchors + f'<script type="application/json" id="cr-payload">{payload}</script>' + compatibility_block(records)


PANEL_INFO = (
    ("oled", "OLED", "Pixels light themselves", "हर पिक्सेल अपनी रोशनी देता है"),
    ("qled", "QLED", "Quantum-dot LCD", "क्वांटम-डॉट LCD"),
    ("qd-mini-led", "QD Mini-LED", "Quantum dots and Mini-LED backlighting", "क्वांटम डॉट और Mini-LED बैकलाइट"),
    ("mini-led", "Mini-LED", "LCD with Mini-LED backlighting", "Mini-LED बैकलाइट वाला LCD"),
    ("qned", "QNED", "LG’s QNED range", "LG की QNED रेंज"),
    ("led", "LED", "LED-backlit LCD", "LED बैकलाइट वाला LCD"),
    ("not-documented", "", "Panel type not documented", "पैनल की पुष्टि बाकी"),
)
SIZE_LABELS = {
    32: ("Small-room TVs", "छोटे कमरे के TV"),
    42: ("Compact 4K OLED", "कॉम्पैक्ट 4K OLED"),
    43: ("Compact living-room TVs", "छोटे लिविंग रूम के TV"),
    50: ("Mid-size screens", "मध्यम आकार की स्क्रीन"),
    55: ("Living-room TVs", "लिविंग रूम के TV"),
    65: ("Large-screen TVs", "बड़ी स्क्रीन वाले TV"),
    75: ("Home cinema screens", "होम सिनेमा स्क्रीन"),
    85: ("Extra-large screens", "एक्स्ट्रा बड़ी स्क्रीन"),
    100: ("100-inch home cinema", "100 इंच होम सिनेमा"),
}


def size_collections(rows, lang):
    buckets = {}
    for i, row in enumerate(rows):
        buckets.setdefault(int(row["size"]), []).append((i, row))
    groups = []
    for size, items in sorted(buckets.items()):
        en, hi = SIZE_LABELS.get(size, ("TVs in this size", "इस साइज़ के TV"))
        labels = list(dict.fromkeys(panel(row) for _, row in items if panel(row)))
        types = " · ".join(labels[:3]) + (" +" + str(len(labels) - 3) if len(labels) > 3 else "")
        if not types:
            types = T(lang, "Panel type not documented", "पैनल की पुष्टि बाकी")
        width, _ = screen_cm(size)
        guide_url = localized(f"/tvs/{size}-inch/", lang)
        info = (f'<p><a href="{guide_url}">{T(lang, f"{size}-inch buying guide", f"{size} इंच खरीद गाइड")} →</a></p>'
                if size in SIZE_GUIDES else "")
        group_cards = "".join(card(row, i, lang, show_store_notes=True) for i, row in items)
        groups.append(f'''<details class="tv-size-group size-{size}" id="tv-size-{size}" data-tv-size="{size}">
<summary><span class="tv-size-art"><b>{size}″</b></span>
<span class="tv-size-copy"><strong>{T(lang, en, hi)}</strong><small>{esc(types)}</small>
<span class="tv-size-meta"><span data-group-count>{len(items)} {T(lang, "model" if len(items) == 1 else "models", "मॉडल")}</span> · {T(lang, f"≈{width} cm wide", f"लगभग {width} सेमी चौड़ी")}</span></span>
<span class="tv-size-caret" aria-hidden="true"></span></summary>
<div class="tv-size-content">{info}<div class="tv-grid">{group_cards}</div></div></details>''')
    return "".join(groups)


def panel_choices(rows, lang):
    counts = {}
    for row in rows:
        key = panel_key(row)
        counts[key] = counts.get(key, 0) + 1
    buttons, options = [], []
    for key, name, english, hindi in PANEL_INFO:
        if not counts.get(key):
            continue
        label = name or T(lang, english, hindi)
        subtitle = T(lang, english, hindi) if name else ""
        buttons.append(f'<button type="button" data-tv-panel="{key}" aria-pressed="false"><strong>{esc(label)} <span>{counts[key]}</span></strong>'
                       f'<small>{esc(subtitle)}</small></button>')
        options.append(f'<option value="{key}">{esc(label)}</option>')
    return "".join(buttons), "".join(options)


def gaming_quick_table(rows):
    known = {"55C6K", "K-55XR80M2", "OLED55G6PLA"}
    picks = [row for row in rows if clean(row.get("code")) in known and native_refresh(row) and clean(row.get("official"))]
    if not picks:
        return ""
    lines = "".join(f'<tr><th scope="row"><a href="{esc(row["official"])}">{esc(row["brand"])} {esc(row["code"])}</a></th>'
                    f'<td>{native_refresh(row)} Hz</td><td>{esc(row["hdmi"])}</td></tr>' for row in picks)
    return ('<section aria-labelledby="tv-gaming-quick"><h2 id="tv-gaming-quick">Console gaming: native refresh and HDMI input</h2>'
            '<p>Check the exact HDMI port for 4K at 120 Hz. Motion labels are not native refresh rates.</p>'
            '<div class="table-scroll"><table><thead><tr><th scope="col">India model (maker source)</th><th scope="col">Native panel</th>'
            '<th scope="col">HDMI evidence</th></tr></thead>'
            f'<tbody>{lines}</tbody></table></div></section>')


def room_size_example():
    return ('<section class="tv-tools" aria-labelledby="tv-seven-foot">'
            '<h2 id="tv-seven-foot">43 or 55 inches at 7 feet?</h2>'
            '<p>At 7 ft, 50 inches is the everyday size. Go to 55 for films: it fills about 32° of your view, against 25° for 43 inches. '
            'For DTH, try your usual channel on both from the same seat.</p>'
            '<ul><li><strong>100 cm cabinet opening:</strong> 55-inch screen alone is about 122 cm wide, so it cannot fit. '
            'A 43-inch screen is about 95 cm; check the full body, stand and clearance.</li>'
            '<li><strong>Budget:</strong> Add confirmed delivery and fitting to each TV quote. '
            'If only the 43-inch fits that total, do not judge by the TV price alone.</li></ul>'
            '<p><a href="/tvs/43-inch/">43-inch TVs</a> · <a href="/tvs/55-inch/">55-inch TVs</a> · '
            '<a href="/tvs/tv-size-calculator/">Other distances</a> · '
            '<a href="https://www.rtings.com/tv/reviews/by-size/size-to-distance-relationship">Angle method</a></p></section>')


def page(rows, updated, lang="en"):
    hub = localized("/tvs/", lang)
    uses = USES if lang == "hi" else USES_EN
    faq = FAQ if lang == "hi" else FAQ_EN
    count = len(rows)
    title = T(lang, f"Smart TV India 2026: {count} Models Compared", f"स्मार्ट TV India 2026: {count} मॉडल की तुलना")
    description = T(lang, f"Compare {count} India-market TVs by size, panel, refresh rate and use. Source notes, room-size guidance, video guides and retailer links.",
                    f"भारत में मिलने वाले {count} TV की साइज़, पैनल, रिफ़्रेश रेट और इस्तेमाल से तुलना करें। स्रोत, कमरे के हिसाब से साइज़, वीडियो गाइड और दुकानों के लिंक।")
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "ItemList", "numberOfItems": len(rows), "itemListElement": [
            {"@type": "ListItem", "position": index, "url": SITE + model_route(row, lang), "name": row["model"]}
            for index, row in enumerate(rows, 1)
        ]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq
        ]},
        {"@type": "CollectionPage", "url": SITE + hub, "dateModified": updated, "name": title, "inLanguage": T(lang, "en-IN", "hi-IN")},
    ]}
    available = {tag for row in rows for tag in use_tags(row)}
    options = "".join(f'<option value="{key}">{esc(text)}</option>' for key, (text, _) in uses.items() if key in available)
    rules = "".join(f"<li><strong>{esc(text)}</strong> — {esc(rule)}</li>" for key, (text, rule) in uses.items() if key in available)
    ft = T(lang, "ft", "फ़ुट")
    sizes = "".join(f'<tr><th scope="row">{band[0]} {ft}</th><td>{distance_bounds(band).replace("32-32", "32").replace("65-65", "65")} {T(lang, "inch", "इंच")}</td></tr>' for band in DISTANCES)
    questions = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)
    distances = "".join(f'<option value="{band[0]}" data-min="{band[1]}" data-max="{band[2] or ""}">{band[0]} {ft}</option>' for band in DISTANCES)
    exact_sizes = "".join(f'<option value="{n}">{size_text(n, lang)}</option>' for n in sorted({int(row["size"]) for row in rows}))
    size_links = " · ".join(f'<a href="{localized(f"/tvs/{size}-inch/", lang)}">{size_text(size, lang)} TV</a>' for size in sorted(SIZE_GUIDES))
    calc, guide = localized("/tvs/tv-size-calculator/", lang), "/tvs/how-to-choose/"
    extra = research_payload() if lang == "en" else ""
    panel_buttons, panel_options = panel_choices(rows, lang)
    return head(title, description, hub, schema, lang=lang, base_path="/tvs/", compact_schema=(lang == "en")) + f'''<body><main class="tv-shell tv-studio">
<nav class="tv-top-nav"><a href="/">Coupon World</a> · <a href="{calc}">{T(lang, "TV size calculator", "TV साइज़ कैलकुलेटर")}</a> · <a href="{guide}">{T(lang, "TV buying guide", "TV खरीद गाइड (English)")}</a> · {lang_switch("/tvs/", lang)}</nav>
<section class="hero tv-studio-hero"><div class="tv-studio-copy">
<p class="tv-kicker">{T(lang, "COUPON WORLD / TV CATALOGUE", "COUPON WORLD / TV कैटलॉग")}</p>
<h1>{T(lang, "Find the right TV for your room", "भारत में सही स्मार्ट TV चुनें")}</h1>
<p class="hero-answer">{T(lang, f"Compare {count} TVs, from a 32-inch bedroom screen to a 100-inch home cinema. Start with size, then check picture, ports and fit.", f"32 इंच के बेडरूम TV से 100 इंच के होम सिनेमा तक {count} TV की तुलना करें। पहले साइज़ चुनें, फिर तस्वीर, पोर्ट और कमरे में फिट देखें।")}</p>
<nav class="actions"><a href="#picker">{T(lang, "Browse by screen size", "स्क्रीन साइज़ से देखें")}</a><a href="#panel-picker">{T(lang, "Browse by panel", "पैनल से देखें")}</a></nav>
<div class="tv-hero-meta"><span>{count} {T(lang, "models", "मॉडल")}</span><span>32″–100″</span><a href="{calc}">{T(lang, "Size calculator ↗", "साइज़ कैलकुलेटर ↗")}</a></div>
</div>{TV_ART_HI if lang == "hi" else TV_ART}</section>
{(room_size_example() + chr(10) + gaming_quick_table(rows)) if lang == "en" else ""}
<section id="picker" aria-labelledby="catalogue-heading">
<p class="tv-kicker">{T(lang, "THE TV COLLECTION", "TV कलेक्शन")}</p>
<h2 id="catalogue-heading" tabindex="-1">{T(lang, "Choose your exact screen size", "स्क्रीन का साइज़ चुनें")}</h2>
<p class="grid-note">{T(lang, "Open a size to see its TVs and compare 2–3 picks. QuickCommerce prices can vary by PIN. Confirm stock and price at the store. Store links may earn us a commission at no extra cost to you.", "साइज़ खोलकर उसके TV देखें और 2–3 मॉडल की तुलना करें। QuickCommerce के दाम PIN के हिसाब से बदल सकते हैं। दुकान पर दाम और स्टॉक जाँचें। दुकान के लिंक से हमें कमीशन मिल सकता है, आपकी कीमत नहीं बढ़ती।")}</p>
{tv_graphic_note(lang)}
<div id="tv-filter-status" class="tv-filter-status" hidden><p id="tv-count" role="status"></p><a href="#panel-picker">{T(lang, "Change panel ↓", "पैनल बदलें ↓")}</a><button type="button" id="tv-budget-clear" hidden>{T(lang, "Clear budget only", "सिर्फ बजट हटाएँ")}</button><button type="reset" form="tv-picker">{T(lang, "Clear filters", "फ़िल्टर हटाएँ")}</button></div>
<div id="grid" class="tv-size-groups">{size_collections(rows, lang)}</div>
</section>
<section id="panel-picker" aria-labelledby="panel-heading">
<p class="tv-kicker">{T(lang, "DISPLAY TECHNOLOGY", "स्क्रीन टेक्नोलॉजी")}</p>
<h2 id="panel-heading">{T(lang, "Browse by panel type", "पैनल के हिसाब से TV देखें")}</h2>
<p>{T(lang, "Choose a panel to show its TVs in their size groups above. QD Mini-LED is listed separately from standard QLED.", "पैनल चुनें, उसके TV ऊपर अपने साइज़ में दिखेंगे। QD Mini-LED को सामान्य QLED से अलग रखा है।")}</p>
<div id="tv-panel-actions" class="tv-panel-actions" hidden>{panel_buttons}</div>
<noscript><p><a href="#picker">{T(lang, "Open a size to see the panel on each model", "हर मॉडल का पैनल देखने के लिए उसका साइज़ खोलें")}</a></p></noscript>
</section>
<details class="tv-advanced" id="tv-more-filters" hidden><summary>{T(lang, "Search by model or use more filters", "मॉडल खोजें या और फ़िल्टर लगाएँ")}</summary><form id="tv-picker">
<label class="tv-search">{T(lang, "Find a brand or model", "ब्रांड या मॉडल खोजें")} <input name="model" type="search" placeholder="{T(lang, "Try LG C6 or KD-32W835", "जैसे LG C6 या KD-32W835")}" maxlength="80"></label>
<label>{T(lang, "Screen size", "स्क्रीन का साइज़")} <select name="size"><option value="">{T(lang, "Any size", "सभी साइज़")}</option>{exact_sizes}</select></label>
<label>{T(lang, "Viewing distance", "बैठने की दूरी")} <select name="distance"><option value="">{T(lang, "Any distance", "सभी दूरियाँ")}</option>{distances}</select></label>
<label>{T(lang, "Panel type", "पैनल")} <select name="panel"><option value="">{T(lang, "Any panel", "सभी पैनल")}</option>{panel_options}</select></label>
<label>{T(lang, "Room light", "कमरे में रोशनी")} <select name="room"><option value="">{T(lang, "Any light", "कोई भी")}</option><option value="bright">{T(lang, "Bright room", "ज्यादा उजाला")}</option><option value="dim">{T(lang, "Dim room (OLED shortlist)", "कम उजाला (OLED)")}</option></select></label>
<label>{T(lang, "Budget limit (dated records)", "बजट (पुरानी दर्ज कीमतें)")} <select name="budget"><option value="">{T(lang, "Any budget", "कोई भी बजट")}</option><option value="30000">₹30,000</option><option value="50000">₹50,000</option><option value="75000">₹75,000</option><option value="100000">₹1,00,000</option><option value="200000">₹2,00,000</option><option value="250000">₹2,50,000</option></select></label>
<p>{T(lang, "Budget uses dated exact-model records, not live prices. Leave it blank to see models without a recorded price.", "बजट फ़िल्टर पुरानी, उसी मॉडल की दर्ज कीमत पर चलता है। बिना दर्ज कीमत वाले मॉडल देखने के लिए बजट खाली रखें।")}</p>
<label>{T(lang, "Main use", "मुख्य इस्तेमाल")} <select name="use"><option value="">{T(lang, "Any use", "सभी इस्तेमाल")}</option>{options}</select></label>
<label>{T(lang, "Native refresh", "नेटिव रिफ़्रेश रेट")} <select name="hz"><option value="">{T(lang, "Any rate", "सभी")}</option><option value="50">50 Hz</option><option value="60">60 Hz</option><option value="120">120 Hz+</option></select></label>
<button type="submit">{T(lang, "See matching TVs ↑", "मिलते हुए TV देखें ↑")}</button>
<button type="reset">{T(lang, "Clear filters", "फ़िल्टर हटाएँ")}</button>
</form></details>
<details class="tv-film"><summary>{T(lang, "Watch the TV buying guides", "TV खरीदने की वीडियो गाइड")}</summary>{hero_video(lang)}</details>
<details id="use-guide"><summary>{T(lang, "How were TVs matched to each use?", "इस्तेमाल के हिसाब से TV कैसे चुने गए?")}</summary><ul>{rules}</ul></details>
<section id="tv-compare" hidden><h2>{T(lang, "Compare your picks", "चुने हुए TV की तुलना")}</h2><div class="table-scroll"></div></section>
<aside id="compare-bar" hidden><span aria-live="polite"></span> <a href="#tv-compare">{T(lang, "View comparison", "तुलना देखें")}</a> <button type="button" id="tv-compare-clear">{T(lang, "Clear picks", "चुनाव हटाएँ")}</button></aside>
<section id="size-guide"><h2>{T(lang, "TV size by viewing distance", "दूरी से TV का साइज़ चुनें")}</h2><p>{T(lang, "These are starting points. Measure the wall and furniture space too.", "ये शुरुआती अंदाज़े हैं। दीवार और फ़र्नीचर की जगह भी नापें।")}</p>
<table><thead><tr><th>{T(lang, "Viewing distance", "बैठने की दूरी")}</th><th>{T(lang, "Suggested size", "सुझाया साइज़")}</th></tr></thead><tbody>{sizes}</tbody></table>
<p><a href="{calc}">{T(lang, "Open the TV size calculator", "TV साइज़ कैलकुलेटर खोलें")}</a></p></section>
<nav aria-label="{T(lang, "Screen size guides", "स्क्रीन साइज़ गाइड")}">{size_links}</nav>
<section class="tv-tools"><h2>{T(lang, "TV tools and guides", "TV टूल और गाइड")}</h2><ul><li><a href="{calc}">{T(lang, "TV size calculator with room preview", "कमरे की झलक के साथ TV साइज़ कैलकुलेटर")}</a></li><li><a href="{guide}">{T(lang, "How to choose a TV: panel types, HDR, ports and sound", "TV कैसे चुनें: पैनल, HDR, पोर्ट और आवाज़ (English)")}</a></li></ul></section>
<section><h2>{T(lang, "Frequently asked questions", "अक्सर पूछे जाने वाले सवाल")}</h2>{questions}</section>
{extra}
<dialog class="tv-spec-dialog" id="tv-shared-spec" aria-label="TV specifications"><form method="dialog"><button autofocus>Close</button></form><iframe title="TV specifications"></iframe></dialog>
<footer><p>{T(lang, "Coupon World takes part in affiliate programmes, including Amazon Associates.", "Coupon World एफ़िलिएट प्रोग्राम में शामिल है, जिसमें Amazon Associates भी है।")} As an Amazon Associate I earn from qualifying purchases.</p><p>{T(lang, "Last updated", "आख़िरी अपडेट")} <time datetime="{updated}">{updated}</time></p></footer>
</main><script defer src="/assets/tv-picker.js?v=tv-finder-20261218"></script></body></html>'''


def shopping_block(row, lang):
    from python.tv_retailer_quotes import retailer_quotes
    from python.tv_dated_prices import format_tv_price
    urls = shop_urls(row)
    evidence = retailer_quotes(row)
    for store in ("amazon", "flipkart"):
        if store in evidence:
            urls[store] = evidence[store]
    flipkart_price = ""
    if "flipkart_price" in evidence:
        checked = evidence["date"]
        amount = format_tv_price(evidence["flipkart_price"])
        context = price_context(evidence, lang == "hi")
        observation = T(lang, f"Flipkart listing for {row['code']}: ₹{amount}{context}. Confirm availability and the final price at checkout.",
                        f"{row['code']} की Flipkart लिस्टिंग: ₹{amount}{context}। खरीदने से पहले स्टॉक और अंतिम दाम जाँचें।")
        flipkart_price = f'<p class="tv-retail-observation"><time datetime="{esc(checked)}">{esc(checked)}</time> · {esc(observation)}</p>'
    return (
        '<section id="tv-detail-retailers" style="margin-block:20px">'
        f'<p><a class="primary" style="display:inline-flex;align-items:center;min-height:44px;padding:8px 14px;border-radius:8px;background:#00635a;color:white" href="{esc(urls["amazon"])}" rel="sponsored nofollow">{store_cta("amazon", urls["amazon"], lang)} ↗</a></p>'
        f'<p>{T(lang, "Affiliate link — we may earn a commission; your price stays the same.", "एफ़िलिएट लिंक — हमें कमीशन मिल सकता है, आपकी कीमत वही रहती है।")} As an Amazon Associate I earn from qualifying purchases.</p>'
        f'<p><a href="{esc(urls["flipkart"])}" rel="sponsored nofollow">{store_cta("flipkart", urls["flipkart"], lang)}</a> · '
        f'<a href="{esc(urls["croma"])}" rel="sponsored nofollow">{store_cta("croma", urls["croma"], lang)}</a></p>'
        + flipkart_price + f'<p><a href="{localized("/tvs/", lang)}">{T(lang, "Compare all TVs", "सभी TV की तुलना करें")}</a></p></section>'
    )


def publish_details(destination, rows, lang="en"):
    from python.tv_delivery import route_check

    for row in rows:
        path = model_route(row, lang)
        target = destination / path.strip("/") / "index.html"
        shopping = shopping_block(row, lang)
        if target.exists():
            markup = target.read_text(encoding="utf-8")
            delivery = route_check(row, lang) if not row.get("route") else ""
            if delivery and all(f'id="{key}"' not in markup for key in ('tv-delivery-route', 'tv-car-pickup', 'tv-delivery-slot')):
                markup = markup.replace("</h1>", "</h1>" + delivery, 1)
                target.write_text(markup, encoding="utf-8")
            additions = ""
            # Two legacy English dossiers are referenced by both catalogues.
            # Do not append Hindi content to those English-only URLs.
            if 'id="tv-related-models"' not in markup and (lang == "en" or path.startswith("/hi/")):
                additions += model_answers(row, lang) + model_journey(row, rows, lang)
            if 'id="tv-detail-retailers"' not in markup:
                additions += shopping
            if additions:
                target.write_text(markup.replace("</main>", additions + "</main>", 1), encoding="utf-8")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(detail_page(row, rows, shopping, lang), encoding="utf-8")


MAKER_DOMAINS = ("lg.com", "samsung.com", "sony.co.in", "sony.com", "mi.com", "tcl.com", "hisense-india.com", "hisense.com",
                 "realme.com", "motorola.com", "haier.com", "haierindia.com", "acer.com", "lumio.in", "thomsontv.in", "vutvs.com")
RETAILER_DOMAINS = ("amazon.in", "flipkart.com", "croma.com", "reliancedigital.in", "vijaysales.com")
STATUS_TEXT = {
    "Verified source": ("ok", "निर्माता स्रोत से मिलाया गया", "नीचे की जानकारी कंपनी (निर्माता) के India पेज से मिलाई गई है।"),
    "Partially verified": ("", "आंशिक रूप से जाँचा गया", "कुछ बातें पक्की हैं, कुछ पर अलग-अलग स्रोत अलग बात कहते हैं — नोट पढ़ें और खरीदने से पहले दुकान के पेज पर मॉडल कोड मिलाएँ।"),
    "Review required": ("review", "जाँच बाकी", "यह मॉडल अभी जाँच सूची में है; सही India मॉडल कोड और स्पेसिफ़िकेशन की पुष्टि बाकी है। खरीदने से पहले कंपनी का पेज ज़रूर देखें।"),
}
STATUS_TEXT_EN = {
    "Verified source": ("ok", "Checked against the maker", "The specs below were matched to the manufacturer's India page."),
    "Partially verified": ("", "Partly verified", "Some fields are confirmed; on others, sources disagree. Read the note and match the model code on the retailer page before you buy."),
    "Review required": ("review", "Not yet verified", "This model is still on our research list; the exact India model code and specs are not confirmed. Check the maker's page before you buy."),
}
SOURCE_KIND_HI = {"Manufacturer page": "कंपनी का पेज", "Retailer listing": "दुकान की लिस्टिंग", "Third-party spec listing": "दूसरी वेबसाइट की लिस्टिंग"}


# Hindi pages show these plain buyer notes in Hindi. A note is translated only
# when every sentence is listed here; anything else stays in its English source wording.
NOTE_SENTENCES_HI = {
    "Confirm the exact India model code before buying.": "खरीदने से पहले भारत वाला सटीक मॉडल कोड पक्का करें।",
    "Sources rechecked on 10 Nov 2026; only specs found in a source are shown.": "स्रोत 10 नवंबर 2026 को दोबारा जाँचे गए; सिर्फ़ वही जानकारी दिखाई गई है जो किसी स्रोत में मिली।",
    "Only specs found in a source are shown.": "सिर्फ़ वही जानकारी दिखाई गई है जो किसी स्रोत में मिली।",
    "Specs checked on the manufacturer's model or size-specific series page.": "जानकारी कंपनी के मॉडल पेज या उसी साइज़ वाली सीरीज़ के पेज से जाँची गई।",
    "Retailer links are for research, not live offers.": "दुकानों के लिंक जानकारी के लिए हैं, लाइव ऑफ़र नहीं।",
    "Xiaomi India's official page confirms the series and screen size but does not show the India model code.": "Xiaomi India का आधिकारिक पेज सीरीज़ और स्क्रीन साइज़ की पुष्टि करता है, पर भारत वाला मॉडल कोड नहीं दिखाता।",
    "Price and stock are not confirmed; the retailer link may open a search page.": "कीमत और स्टॉक पक्के नहीं हैं; दुकान का लिंक सर्च पेज खोल सकता है।",
    "Native refresh rate is different from DLG/Game Booster figures.": "नेटिव रिफ़्रेश रेट, DLG/Game Booster वाले आँकड़ों से अलग होता है।",
    "Native refresh rate comes from a third-party test; check the exact model match.": "नेटिव रिफ़्रेश रेट दूसरी वेबसाइट के टेस्ट से लिया गया है; सटीक मॉडल का मिलान जाँचें।",
    "Native panel refresh rate is not independently confirmed.": "पैनल का नेटिव रिफ़्रेश रेट अलग से पक्का नहीं हुआ है।",
    "Check the exact model code with the maker and retailer before buying.": "खरीदने से पहले कंपनी और दुकान से सटीक मॉडल कोड मिलाएँ।",
    "Check the exact listing and current price before buying.": "खरीदने से पहले सटीक लिस्टिंग और मौजूदा कीमत जाँचें।",
    "Check the exact India model suffix with the retailer before buying.": "खरीदने से पहले दुकान से भारत वाले मॉडल कोड का आख़िरी हिस्सा (suffix) मिलाएँ।",
    "Specs are from a retailer listing; check the exact model suffix before buying.": "जानकारी दुकान की लिस्टिंग से है; खरीदने से पहले मॉडल कोड का आख़िरी हिस्सा (suffix) जाँचें।",
    "A current listing was seen; the exact model's spec page still needs checking.": "एक मौजूदा लिस्टिंग दिखी; इस सटीक मॉडल का स्पेसिफ़िकेशन पेज अभी जाँचना बाकी है।",
    "Listed for comparison; this is not a sales ranking.": "तुलना के लिए शामिल; यह बिक्री की रैंकिंग नहीं है।",
    "Confirm the wall-mount/stand option and the exact model code.": "वॉल-माउंट/स्टैंड का विकल्प और सटीक मॉडल कोड पक्का करें।",
    "India model L55MC-IN matches the official Xiaomi India specification; DLG 120Hz is not native 120Hz; any retailer price is dated, not live.":
        "भारत वाला मॉडल L55MC-IN, Xiaomi India के स्पेक्स से मिलता है। DLG 120 Hz, नेटिव 120 Hz नहीं है। दुकान का दाम पुरानी तारीख का है, आज का नहीं।",
    "DLG 120Hz is not native 120Hz; 384 dimming zones on the 65-inch model.": "DLG 120 Hz, नेटिव 120 Hz नहीं है; 65 इंच वाले में 384 डिमिंग ज़ोन हैं।",
    "512 dimming zones on the 75-inch model; DLG 120Hz is not native 120Hz.": "75 इंच वाले में 512 डिमिंग ज़ोन हैं; DLG 120 Hz, नेटिव 120 Hz नहीं है।",
    "Samsung India lists 144 Hz with VRR and four 4K 144 Hz inputs; it does not separately state the native panel rate.":
        "Samsung India इसमें VRR के साथ 144 Hz और 4K 144 Hz वाले चार इनपुट बताता है; पैनल का नेटिव रेट अलग से नहीं लिखा।",
    "Store links are model searches, not confirmed listings.": "दुकान के लिंक मॉडल की खोज खोलते हैं, पक्की लिस्टिंग नहीं।",
    "Sony India's K-55XR80M2 IN page verifies 55-inch OLED, 4K, native 120Hz, Google TV, Dolby Vision/HDR10 and 4 HDMI ports; VRR applies to HDMI 3/4.":
        "Sony India के K-55XR80M2 IN पेज पर 55 इंच OLED, 4K, नेटिव 120 Hz, Google TV, Dolby Vision/HDR10 और 4 HDMI पोर्ट लिखे हैं; VRR सिर्फ़ HDMI 3 और 4 पर चलता है।",
    "The Croma listing is for research only; live price and stock are not confirmed.": "Croma की लिस्टिंग सिर्फ़ जानकारी के लिए है; आज का दाम और स्टॉक पक्का नहीं है।",
    "Samsung India official support confirms QA55QEF6AULXL as 55-inch QLED QEF6 4K TV.": "Samsung India सपोर्ट के मुताबिक QA55QEF6AULXL, 55 इंच का QLED QEF6 4K TV है।",
    "Its refresh rate, OS, HDR format, HDMI count and speaker wattage have not been rechecked; no exact retailer product link or live price is confirmed.":
        "इसका रिफ़्रेश रेट, OS, HDR, HDMI की गिनती और स्पीकर के वॉट दोबारा नहीं जाँचे गए; सटीक दुकान लिंक या आज का दाम पक्का नहीं है।",
    "TCL India lists 144 Hz native for 55C6K.": "TCL India, 55C6K में नेटिव 144 Hz बताता है।",
    "Croma reports 120 Hz.": "Croma पर 120 Hz लिखा है।",
    "Check the port marked for high-refresh input before connecting a console.": "कंसोल लगाने से पहले देखें कि कौन सा पोर्ट ज़्यादा रिफ़्रेश रेट वाला है।",
    "India 55-inch C6 only.": "यह जानकारी सिर्फ़ भारत वाले 55 इंच C6 की है।",
    "Store links are model searches.": "दुकान के लिंक मॉडल की खोज खोलते हैं।",
    "Confirm bracket, installation and the exact retail pack before purchase.": "खरीदने से पहले ब्रैकेट, इंस्टॉलेशन और डिब्बे का सामान पक्का करें।",
    "Store links are searches for this model.": "दुकान के लिंक इस मॉडल की खोज खोलते हैं।",
    "Confirm the stand, wall bracket and the installation terms for the exact order.": "अपने ऑर्डर में स्टैंड, वॉल ब्रैकेट और इंस्टॉलेशन की शर्तें पक्की करें।",
    "Samsung India checks: the dimensions shown exclude the stand.": "Samsung India के मुताबिक लिखा गया माप बिना स्टैंड का है।",
    "Confirm cabinet depth if using feet.": "स्टैंड पर रखना हो तो गहराई पक्की करें।",
    "Samsung India lists 4K 165 Hz PC input on all four HDMI ports.": "Samsung India चारों HDMI पोर्ट पर PC से 4K 165 Hz इनपुट बताता है।",
    "The maker page does not confirm the native panel rate.": "कंपनी के पेज पर पैनल का नेटिव रेट पक्का नहीं लिखा।",
    "Store links open model searches, not verified offers.": "दुकान के लिंक मॉडल की खोज खोलते हैं, पक्के ऑफ़र नहीं।",
    "The manufacturer's product and support pages for UA55M2EHAULXL are confirmed.": "UA55M2EHAULXL के प्रोडक्ट और सपोर्ट पेज कंपनी की साइट पर मिल गए हैं।",
    "Sony India specifies a 50 Hz panel separately from 4K HDMI input up to 60 Hz.": "Sony India 50 Hz का पैनल और 60 Hz तक का 4K HDMI इनपुट अलग-अलग बताता है।",
    "Store links are searches; they do not confirm price or stock.": "दुकान के लिंक खोज खोलते हैं; उनसे दाम या स्टॉक पक्का नहीं होता।",
    "LG's detailed specification lists 1366×768 (HD), not Full HD.": "LG के पूरे स्पेक्स में 1366×768 (HD) लिखा है, Full HD नहीं।",
    "Earlier model; check current store stock.": "यह पुराना मॉडल है; दुकान पर स्टॉक देख लें।",
    "Model and the newly added specs were confirmed on the official India product page on 10 Nov 2026; other specs keep their earlier source labels.":
        "मॉडल और नई जोड़ी गई जानकारी 10 नवंबर 2026 को भारत के आधिकारिक प्रोडक्ट पेज पर पक्की की गई; बाकी जानकारी पर पुराने स्रोत के लेबल ही हैं।",
}


def hindi_note(notes):
    """Return the Hindi note, or None when any sentence has no reviewed translation."""
    sentences = [part for part in re.split(r"(?<=\.)\s+", notes.strip()) if part]
    translated = [NOTE_SENTENCES_HI.get(part) for part in sentences]
    return " ".join(translated) if sentences and all(translated) else None


def source_kind(url):
    host = urlsplit(url).hostname or ""
    if any(host == domain or host.endswith("." + domain) for domain in RETAILER_DOMAINS):
        return "Retailer listing"
    if any(host == domain or host.endswith("." + domain) for domain in MAKER_DOMAINS):
        return "Manufacturer page"
    return "Third-party spec listing" if host else ""


def related_models(row, rows, lang):
    # Adjacent sizes are connected in both directions, with no 32-to-100 wraparound.
    # Same-size additions put similar panels first; the three reviewed 55-inch examples
    # also link to each other so a visitor can compare all three directly.
    by_route = {model_route(item, lang): item for item in rows}
    current = model_route(row, lang)
    key = lambda item: (int(item["size"]), panel(item), item["brand"].casefold(), item["model"].casefold())
    ordered = sorted(by_route.values(), key=key)
    pos = next((i for i, item in enumerate(ordered) if model_route(item, lang) == current), None)
    size = int(row["size"])
    ranked = []
    trio = {"L55MC-IN", "55C6K", "K-55XR80M2"}
    if row.get("code") in trio:
        ranked.extend(item for item in ordered if item.get("code") in trio)
    if pos is not None:
        ranked.extend(ordered[max(0, pos - 1):pos + 2])
    ranked.extend(sorted(ordered, key=lambda item: (abs(int(item["size"]) - size), panel(item) != panel(row), key(item))))
    unique = {}
    for item in ranked:
        uri = model_route(item, lang)
        if uri != current:
            unique.setdefault(uri, item)
        if len(unique) >= 4:
            break
    return list(unique.values())


def model_journey(row, rows, lang):
    size = int(row["size"])
    pick = localized("/tvs/", lang) + f"?size={size}#picker"
    size_url = localized(f"/tvs/{size}-inch/", lang) if size in SIZE_GUIDES else pick
    calc = localized("/tvs/tv-size-calculator/", lang)
    label_size = T(lang, f"Compare {size}-inch TVs", f"{size} इंच TV की तुलना")
    guide = T(lang, "TV buying guide", "TV खरीदने की गाइड (English)")
    alternatives = []
    for item in related_models(row, rows, lang):
        name = f'{item["brand"]} {item["model"]}'
        facts = " · ".join(filter(None, (size_text(item["size"], lang), panel(item), short_refresh(item, lang))))
        alternatives.append(f'<li><a href="{esc(model_route(item, lang))}">{esc(name)}</a> <small>{esc(facts)}</small></li>')
    links = (f'<p><a href="/tvs/how-to-choose/">{guide}</a> · '
             f'<a href="{esc(size_url)}">{label_size}</a> · '
             f'<a href="{calc}">{T(lang, "Check your room size", "अपने कमरे के लिए साइज़ जाँचें")}</a></p>')
    return (f'<section id="tv-related-models"><h2>{T(lang, "Compare alternative TVs", "दूसरे TV से तुलना करें")}</h2>'
            + links + f'<ul>{"".join(alternatives)}</ul></section>')


def model_answers(row, lang):
    from python.tv_model_answers import REVIEWED_ANSWERS
    answers = REVIEWED_ANSWERS.get(row.get("code"))
    source = clean(row.get("official"))
    if not answers or urlsplit(source).scheme != "https" or source_kind(source) != "Manufacturer page":
        return ""
    extra_sources = ""
    if row.get("code") == "OLED55G6PLA":
        extra_sources = (' · <a href="https://www.croma.com/-/p/323185">' + T(lang, "Check Croma’s exact-model box list", "Croma की इसी मॉडल की बॉक्स सूची") + '</a>'
                         ' · <a href="/' + ("hi/" if lang == "hi" else "") + 'tvs/lg-oled55c6pla/">' + T(lang, "Compare the 55-inch LG C6", "55 इंच LG C6 से तुलना") + '</a>')
    details = "".join(f'<details><summary>{esc(T(lang, q, q_hi))}</summary><p>{esc(T(lang, a, a_hi))}</p></details>'
                      for q, a, q_hi, a_hi in answers)
    return (f'<section class="panel" id="tv-buyer-answers"><h2>{T(lang, "Questions about this TV", "इस TV के बारे में आपके सवाल")}</h2>'
            f'{details}<p><a href="{esc(source)}">{T(lang, "Check the manufacturer’s India specifications", "कंपनी की India स्पेसिफ़िकेशन देखें")}</a>{extra_sources}</p></section>')


# A page with its own buyer guide, checked against the exact store listing.
OWN_GUIDE_CODES = {"55E75Q"}


def solid(row):
    """Enough sourced detail to stand as a page of its own in Hindi search results."""
    known = sum(bool(value) for value in fields(row).values())
    if row.get("route") or row.get("status") == "Review required":
        return False
    if row.get("code") in OWN_GUIDE_CODES:
        return True
    return source_kind(clean(row.get("official"))) == "Manufacturer page" and known >= (5 if row.get("status") == "Verified source" else 6)


def weak_hindi_routes(rows):
    """Hindi model page with too little sourced detail -> the Hindi page that already compares that TV.

    A TV recorded in data/tv_facts.json has a full Hindi page, so it is not forwarded.
    """
    from python.tv_facts_page import facts
    return {model_route(row, "hi"): f'/hi/tvs/{row["size"]}-inch/' if int(row["size"]) in SIZE_GUIDES else "/hi/tvs/"
            for row in rows if not row.get("route") and row.get("code") not in facts() and not solid(row) and row.get("code")}


def short_answer(row, lang):
    """Two plain sentences from the recorded fields: what it is, whom it suits, how far to sit."""
    data, size = fields(row), int(row["size"])
    hz, tags = native_refresh(row), use_tags(row)
    band = next((d for d, lo, hi in DISTANCES if lo <= size <= (hi or 999)), None)
    hdmi = re.match(r"\d+", data["HDMI"])
    name = f'{row["brand"]} {row["model"]}'
    facts = list(filter(None, (data["Resolution"], f"{hz} Hz" if hz else "", data["OS"], (f"{hdmi[0]} HDMI पोर्ट" if lang == "hi" else f"{hdmi[0]} HDMI ports") if hdmi else "")))
    joined = lambda items, word: items[0] if len(items) == 1 else f"{', '.join(items[:-1])} {word} {items[-1]}"
    if lang == "hi":
        words = {"gaming": "गेमिंग", "bright": "रोशनी वाले कमरे", "movies": "फ़िल्मों", "bedroom": "बेडरूम", "sound": "अच्छी आवाज़", "cricket": "क्रिकेट"}
        text = f'{name} एक {size} इंच का {data["Panel"] or "स्मार्ट"} TV है' + (f", {joined(facts, 'और')} के साथ। " if facts else "। ")
        text += f"इसे {joined([words[key] for key in tags[:2]], 'और')} के लिए देखें। " if tags else "यह रोज़ के चैनल और OTT के लिए है। "
        text += f"सोफ़ा स्क्रीन से करीब {band} फ़ुट या ज़्यादा दूर हो तो यह साइज़ ठीक रहेगा। " if band else ""
        return (text + ("" if "gaming" in tags else "PS5 पर तेज़ गेम खेलने हैं तो नेटिव 120 Hz वाला मॉडल देखें।")).strip()
    words = {"gaming": "gaming", "bright": "a bright room", "movies": "films", "bedroom": "a bedroom", "sound": "stronger sound", "cricket": "cricket"}
    kind = data["Panel"] or "smart"
    text = f'The {name} is a {size}-inch {kind} TV' + (f" with {joined(facts, 'and')}. " if facts else ". ")
    text += f"Look at it for {joined([words[key] for key in tags[:2]], 'and')}. " if tags else "It is meant for everyday channels and streaming. "
    text += f"The size works if your sofa is about {band} ft or more from the screen. " if band else ""
    return (text + ("" if "gaming" in tags else "For fast PS5 games, look for a native 120 Hz model.")).strip()


def detail_page(row, rows, shopping, lang="hi"):
    from python.tv_50_live_page import SPEC_OVERRIDES
    name = f'{row["brand"]} {row["model"]}'
    path = model_route(row, lang)
    # The English twins stay noindex, so an indexed Hindi page does not name them as its alternate.
    indexed = lang == "hi" and solid(row)
    base = model_route(row)
    size = int(row["size"])
    shown = fields(row)
    shown["Size"] = size_text(row["size"], lang)
    if lang == "hi" and row.get("code") in {"55M70UHMINI", "55E75Q"}:
        shown["HDMI"] = shown["HDMI"].replace("(eARC listed)", "(eARC दर्ज)")
        shown["Refresh"] = shown["Refresh"].replace("(retailer listing)", "(दुकान की लिस्टिंग)")
    specs = "".join(f'<tr><th scope="row">{label(key, lang)}</th><td>{esc(value)}</td></tr>' for key, value in shown.items() if value)
    if row.get("code"):
        specs = f'<tr><th scope="row">{label("Model code", lang)}</th><td>{esc(row["code"])}</td></tr>' + specs
    status_map = STATUS_TEXT if lang == "hi" else STATUS_TEXT_EN
    status_class, status_label, status_note = status_map.get(row.get("status"), status_map["Review required"])
    source = clean(row.get("official"))
    kind = source_kind(source) if urlsplit(source).scheme == "https" else ""
    kind_text = SOURCE_KIND_HI.get(kind, kind) if lang == "hi" else kind
    src_word = T(lang, "Source", "स्रोत")
    source_html = (f'<p><strong>{src_word}:</strong> {esc(kind_text)} — <a href="{esc(source)}" rel="nofollow noopener">{esc(urlsplit(source).hostname)} ↗</a></p>'
                   if kind else f'<p><strong>{src_word}:</strong> {T(lang, "no model-specific page recorded yet.", "अभी कोई model-specific page दर्ज नहीं है।")}</p>')
    checked = row.get("checked") or next((o["checked"] for o in SPEC_OVERRIDES if o["code"] == row.get("code")), "")
    byline = (f'{T(lang, "Re-checked on the maker page", "कंपनी के पेज से दोबारा जाँचा")}: <time datetime="{checked}">{checked}</time>' if checked
              else f'{T(lang, "TV catalogue updated", "TV सूची अपडेट")}: {esc(latest_check())}')
    width, height = screen_cm(size)
    band = next(((d, lo, hi) for d, lo, hi in DISTANCES if lo <= size <= (hi or 999)), None)
    checks = "".join(f"<li>{esc(item)}</li>" for item in (SIZE_CHECKS if lang == "hi" else SIZE_CHECKS_EN).get(size, ()))
    notes = clean(row.get("notes")).strip(" ;")
    note_hi = hindi_note(notes) if lang == "hi" and notes else None
    standout = clean(row.get("standout_hi" if lang == "hi" else "standout"))
    standout_html = f'<p class="tv-standout">{esc(standout)}</p>' if standout else ""
    if lang == "hi":
        room = (f'16:9 की {size} इंच स्क्रीन लगभग {width} सेमी चौड़ी और {height} सेमी ऊँची होती है (फ़्रेम अलग)। '
                f'इसे {f"लगभग {band[0]} फ़ुट या उससे ज़्यादा दूरी" if band else "कमरे की दूरी नापकर"} से देखना आरामदायक रहता है।')
    else:
        room = (f'A 16:9 {size}-inch screen is about {width} cm wide and {height} cm tall (frame extra). '
                f'It is comfortable to watch from {f"about {band[0]} ft or more" if band else "a measured distance"}.')
    document_head = head(f"{name} specs India" if lang == "en" else f"{name} स्पेसिफ़िकेशन",
                 T(lang, f"{name}: specs of this {size}-inch TV, source status and a pre-purchase checklist.",
                   f"{name}: {size} इंच {panel(row)} TV के स्पेक्स, किसके लिए सही है, कितनी दूर से देखें और खरीदने से पहले क्या जाँचें।".replace("  ", " ")),
                 path, noindex=not indexed, lang=lang, base_path=None if indexed else base)
    from python.tv_delivery import route_check
    delivery = route_check(row, lang) if not row.get("route") else ""
    if row.get("code") == "K-55XR35M2" and size == 55:
        from python.tv_sony_pilot import render

        return render(document_head, lang, lang_switch(base, lang),
                      model_journey(row, rows, lang), shopping)
    if row.get("code") == "55C6K":
        from python.tv_c6k_buyer import blocks
        routes = {item["code"]: model_route(item, lang) for item in rows if item.get("code")}
        buyer_hero, buyer_content = blocks(lang, routes)
        buyer_content = (
            f'<p class="byline">{byline}</p>{standout_html}<p>{status_note}</p>' + buyer_content
        )
    elif row.get("code") == "K-55XR80M2":
        from python.tv_sony8_buyer import blocks
        routes = {item["code"]: model_route(item, lang) for item in rows if item.get("code")}
        buyer_hero, buyer_content = blocks(lang, routes)
        buyer_content = f'<p class="byline">{byline}</p><p>{status_note}</p>' + buyer_content
    elif row.get("code") == "L55MC-IN":
        from python.tv_xiaomi_dth_buyer import blocks
        routes = {item["code"]: model_route(item, lang) for item in rows if item.get("code")}
        buyer_hero, buyer_content = blocks(lang, routes)
    elif row.get("code") in {"55M70UHMINI", "55E75Q"}:
        if row["code"] == "55M70UHMINI":
            from python.tv_haier_m70_buyer import blocks
        else:
            from python.tv_hisense_e75q_buyer import blocks
        routes = {item["code"]: model_route(item, lang) for item in rows if item.get("code")}
        buyer_hero, buyer_content = blocks(lang, routes)
    elif row.get("code") == "QA55QN80HAULXL":
        from python.tv_qn80h_buyer import blocks
        routes = {item["code"]: model_route(item, lang) for item in rows if item.get("code")}
        buyer_hero, buyer_content = blocks(lang, routes)
        buyer_content = f'<p class="byline">{byline}</p><p>{status_note}</p>' + buyer_content
    else:
        buyer_hero = (
            f'<section class="hero{" has-art" if not delivery else ""}"><div><h1>{esc(name)}</h1><p class="byline">{byline}</p><p class="tv-answer">{esc(short_answer(row, lang))}</p>'
            f'<p><span class="status {status_class}">{status_label}</span></p>{standout_html}<p>{status_note}</p></div>{("" if delivery else TV_ART_HI if lang == "hi" else TV_ART)}</section>'
        )
        buyer_content = ""
    return (document_head +
        f'<body><main class="tv-shell tv-detail"><nav><a href="/">Coupon World</a> · <a href="{localized("/tvs/", lang)}">{T(lang, "All TVs", "सभी TV")}</a> · {lang_switch(base, lang)}</nav>'
        f'{buyer_hero}{buyer_content}{delivery}'
        f'<section class="panel"><h2>{T(lang, "Specs", "स्पेसिफ़िकेशन")}</h2><table class="spec-table"><tbody>{specs}</tbody></table>'
        f'<p><small>{T(lang, "Fields no source confirmed are left out.", "जो जानकारी किसी स्रोत में पक्की नहीं मिली, वह यहाँ नहीं दिखाई गई।")}</small></p>{source_html}'
        + (f'<p><strong>{T(lang, "Note", "नोट" if note_hi else "स्रोत का नोट (English)")}:</strong> {esc(note_hi or notes)}</p>' if notes else "") + '</section>'
        + model_answers(row, lang) +
        f'<section><h2>{T(lang, f"Is {size} inch right for your room?", f"{size} इंच आपके कमरे के लिए")}</h2><p>{room}</p>' + (f"<ul>{checks}</ul>" if checks else "") +
        '</section>'
        + model_journey(row, rows, lang) +
        shopping + '</main></body></html>')


def size_card(row, lang="en"):
    data = fields(row)
    urls = shop_urls(row)
    uses = USES if lang == "hi" else USES_EN
    name = f'{row["brand"]} {row["model"]}'
    specs = "".join(f"<div><dt>{label(key, lang)}</dt><dd>{esc(data[key])}</dd></div>" for key in ("Panel", "Resolution", "Refresh", "HDR", "OS", "Sound") if data[key])
    badges = "".join(f"<span>{esc(uses[key][0])}</span>" for key in use_tags(row))
    return (
        f'<article class="tv50-card"><h3><a href="{esc(model_route(row, lang))}">{esc(name)}</a></h3>'
        f'{artwork_figure(TV_THUMB_ART, "tv-size-model-art")}'
        f'<div class="badges">{badges}</div><dl>{specs}</dl>'
        f'<a class="primary" href="{esc(urls["amazon"])}" rel="sponsored nofollow">{T(lang, "Amazon price ↗", "Amazon पर कीमत देखें ↗")}</a>'
        f'<p><a href="{esc(urls["flipkart"])}" rel="sponsored nofollow">Flipkart</a> · '
        f'<a href="{esc(urls["croma"])}" rel="sponsored nofollow">Croma</a> · '
        f'<a href="{esc(model_route(row, lang))}">{T(lang, "Full specs", "पूरी जानकारी")}</a></p></article>'
    )


def latest_check():
    from python.tv_50_live_page import SPEC_OVERRIDES
    day = max(COMPACT_CHECKED, *(o["checked"] for o in SPEC_OVERRIDES))
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    return f"{int(day[8:])} {months[int(day[5:7]) - 1]} {day[:4]}"


def compare_55_examples(matches, lang):
    choices = (
        ("L55MC-IN",
         "Streaming and everyday viewing: native 60 Hz; DLG 120 Hz is not native 120 Hz. The cabinet is 31.2 cm deep with its stand.",
         "स्ट्रीमिंग और रोज़ के लिए: नेटिव 60 Hz है। DLG 120 Hz को नेटिव 120 Hz न समझें। स्टैंड के साथ TV की गहराई 31.2 सेमी है।"),
        ("55C6K",
         "High-refresh gaming: TCL lists native 144 Hz and 4K up to 144 Hz with VRR. Confirm the right HDMI port on the India unit.",
         "हाई-रिफ़्रेश गेमिंग के लिए: TCL नेटिव 144 Hz और VRR के साथ 4K पर 144 Hz तक बताता है। भारत वाले मॉडल पर सही HDMI पोर्ट जाँचें।"),
        ("K-55XR80M2",
         "OLED for films in a dim room: Sony lists 4K120 input and specifies HDMI 3 and 4 for VRR. Measure for the 122.3 cm outside stand width.",
         "कम रोशनी में फ़िल्मों के लिए OLED विकल्प: Sony 4K120 बताता है और HDMI 3 व 4 पर VRR है। बाहर की तरफ़ लगे स्टैंड के लिए 122.3 सेमी चौड़ाई नापें।"),
    )
    by_code = {row.get("code"): row for row in matches}
    if not all(code in by_code and source_kind(clean(by_code[code].get("official"))) == "Manufacturer page" for code, _, _ in choices):
        return ""
    items = []
    for code, en, hi in choices:
        row = by_code[code]
        name = f'{row["brand"]} {row["model"]}'
        items.append(f'<li><a href="{esc(model_route(row, lang))}">{esc(name)}</a>: {esc(T(lang, en, hi))} '
                     f'<a href="{esc(row["official"])}">{T(lang, "Maker specs", "कंपनी की जानकारी")}</a></li>')
    return f'<section><h2>{T(lang, "Three 55-inch TVs to compare by use", "इस्तेमाल के हिसाब से तीन 55 इंच TV की तुलना")}</h2><ul>{"".join(items)}</ul></section>'


SIZE42_FAQ = (
    ("Can I use a 42-inch OLED as a PC monitor?", "Yes, it is a common use. These LG TVs have HDMI only, no DisplayPort, so for 4K at 120 Hz or more your graphics card needs HDMI 2.1. OLED can keep a faint image of things that stay on screen for hours, such as a taskbar, so auto-hide it and let the TV finish its pixel refresh after you switch off.",
     "क्या 42 इंच OLED को PC मॉनिटर की तरह इस्तेमाल कर सकते हैं?", "हाँ, यह आम इस्तेमाल है। इन LG TV में सिर्फ़ HDMI है, DisplayPort नहीं, इसलिए 4K पर 120 Hz या ज़्यादा के लिए ग्राफ़िक्स कार्ड में HDMI 2.1 चाहिए। OLED पर घंटों एक जगह टिकी चीज़ (जैसे टास्कबार) की हल्की छाप रह सकती है — टास्कबार ऑटो-हाइड रखें और TV बंद करने के बाद पिक्सेल रिफ़्रेश पूरा होने दें।"),
    ("Should I buy the 42-inch or the 48-inch?", "The LG C6 body is 107.1 cm wide at 48 inches and 93.2 cm at 42 inches. Measure the whole opening for a cabinet; on an open desk, check the stand footprint and the weight rating separately. Compare current checkout totals, not the dated listings on this page.",
     "42 इंच लें या 48 इंच?", "LG C6 की पूरी बॉडी 48 इंच में 107.1 सेमी और 42 इंच में 93.2 सेमी चौड़ी है। बंद जगह में पूरी बॉडी का नाप देखें; खुली मेज़ पर स्टैंड का आधार और वज़न की क्षमता अलग से जाँचें। पुराने दर्ज दाम नहीं, खरीद के दिन चेकआउट की कुल रकम मिलाएँ।"),
)


# On a phone the four columns ran off the screen; each store becomes one block instead.
TABLE42 = ("<style>@media(max-width:640px){#tv42-prices :is(table,tbody,tr,th,td){display:block;width:auto;min-width:0}#tv42-prices thead{display:none}"
           "#tv42-prices tr{margin:0 0 .8rem;padding:.7rem .9rem;border:1px solid #c9d8e4;border-radius:12px;background:#fff}#tv42-prices :is(th,td){padding:.2rem 0;border:0;white-space:normal}"
           "#tv42-prices td::before{content:attr(data-l) ': ';font-weight:600}}"
           "#tv42-form label{display:block;margin-top:.7rem;font-weight:600}#tv42-form br{display:none}"
           "#tv42-form input{display:block;width:100%;max-width:20rem;min-height:46px;margin:.3rem 0;padding:.55rem .8rem;border:1px solid #8aa1b5;border-radius:10px;font:inherit}"
           "#tv42-form button{min-height:46px;margin-top:.8rem;white-space:normal}</style>")


def compare_42_prices(matches, lang):
    if not any(row.get("code") == "OLED42C6PLA" for row in matches):
        return ""
    lg42 = "https://www.lg.com/in/tv-soundbars/oled-evo/oled42c6pla/"
    rd42 = "https://www.reliancedigital.in/product/lg-106-cm-42-inches-oled-evo-tv-c6-with-alpha-11-ai-processor-4k-gen3-vrr-165hz-refresh-rate-dolby-vision-atmos-2026-black-oled42c6pla-mq6ji6-10141501"
    croma48 = "https://www.croma.com/lg-evo-ai-121-cm-48-inch-3-star-oled-4k-ultra-hd-smart-webos-tv-with-ambient-filmmaker-mode-2026-model-/p/322607"
    croma42c5 = "https://www.croma.com/lg-evo-ai-c5-106-cm-42-inch-oled-4k-ultra-hd-smart-webos-tv-with-dolby-vision-dolby-atmos-2025-model-/p/316884"
    from python.phone_fact_pages import day
    rows = (
        ("LG OLED evo C6 42 · OLED42C6PLA", "LG India", lg42, "₹1,25,990", "2027-01-02", "MRP ₹1,39,990. Only a stock alert was offered for the 42-inch model.", "MRP ₹1,39,990। 42 इंच के लिए सिर्फ़ स्टॉक अलर्ट का विकल्प दिखा।"),
        ("LG OLED evo C6 42 · OLED42C6PLA", "Reliance Digital", rd42, "₹1,19,990", "2027-01-02", "Unavailable online for PIN 110001. Check store stock, mounting and installation fees separately.", "PIN 110001 पर ऑनलाइन उपलब्ध नहीं था। स्टोर में स्टॉक, माउंट और इंस्टॉलेशन का खर्च अलग जाँचें।"),
        ("LG OLED evo C6 42 · OLED42C6PLA", "Reliance Digital", rd42, "₹1,19,990", "2026-12-22", "Not available for PIN 110001 then", "PIN 110001 पर तब उपलब्ध नहीं था"),
        ("LG OLED evo C5 42 · OLED42C54LA", "Croma", croma42c5, "—", "2027-01-02", "Marked discontinued", "बिक्री बंद दिखाई"),
        ("LG OLED evo C6 48 · OLED48C6PLA", "Croma", croma48, "₹1,07,990", "2027-01-02", "Not available for PIN 110001. Display price before bank or cart offers.", "PIN 110001 पर उपलब्ध नहीं था। यह बैंक और कार्ट ऑफ़र से पहले का दाम है।"),
    )
    when = lambda d: f'<time datetime="{d}">{day(d, lang == "hi")}</time>'
    heads = T(lang, ("Model", "Store", "Price", "Note"), ("मॉडल", "दुकान", "दाम", "नोट"))
    body = "".join(f'<tr data-dated-price-row><th scope="row">{esc(name)}</th><td data-l="{heads[1]}"><a href="{esc(url)}" rel="nofollow">{esc(store)}</a></td>'
                   f'<td data-l="{heads[2]}">{esc(price)} · {when(d)}</td><td data-l="{heads[3]}">{esc(T(lang, en, hi))}</td></tr>'
                   for name, store, url, price, d, en, hi in rows)
    head_row = "<tr>" + "".join(f"<th>{h}</th>" for h in heads) + "</tr>"
    note = T(lang, "Read on each store’s own page on the day shown; not a checkout total and not a live offer. C4 and C3 are older generations: buy only if the seller confirms the exact model code and an India warranty.",
             "हर दाम उस दुकान के पेज पर लिखी तारीख़ को देखा गया। यह चेकआउट का कुल दाम या आज का ऑफ़र नहीं है। C4 और C3 पुरानी पीढ़ी के हैं: तभी लें जब दुकान सही मॉडल कोड और भारत की वारंटी पक्की करे।")
    title = T(lang, "Prices seen at stores", "दुकानों पर देखे दाम")
    return (f'{TABLE42}<section id="tv42-prices"><h2>{title}</h2><div class="table-scroll"><table><thead>{head_row}</thead><tbody>{body}</tbody></table></div>'
            f'<p><small>{esc(note)}</small></p></section>')


SIZE32_FAQ = (
    ("HD Ready or Full HD at 32 inches?", "Full HD is worth comparing if you sit close or read subtitles and small text. HD Ready can still suit DTH in a bedroom at about five feet. Check the actual pixel resolution, not the HD label alone.",
     "32 इंच में HD Ready या Full HD?", "पास बैठते हैं या छोटे सबटाइटल पढ़ते हैं तो Full HD की तुलना करें। लगभग पाँच फ़ुट से बेडरूम में DTH के लिए HD Ready भी काम आ सकता है। सिर्फ़ HD नाम नहीं, पिक्सेल देखें।"),
    ("Does QLED make a 32-inch TV sharper?", "Not by itself. QLED describes a colour technology; sharpness depends in part on resolution. A 32-inch QLED can still be HD Ready. Check resolution, reflections and the viewing angle separately.",
     "क्या 32 इंच का QLED ज़्यादा साफ़ दिखेगा?", "ज़रूरी नहीं। QLED रंगों की तकनीक है; तस्वीर कितनी बारीक दिखेगी, उसमें रेज़ोल्यूशन का भी हाथ है। QLED TV भी HD Ready हो सकता है।"),
    ("Which operating system is best for my streaming apps?", "Start with the apps you pay for and check their support on the exact India model. If you use a Fire TV Stick or a set-top box already, count the HDMI ports you will actually use before choosing by operating system.",
     "मेरे OTT ऐप के लिए कौन-सा सिस्टम सही है?", "पहले देखें कि जिन ऐप का आप इस्तेमाल करते हैं, वे इसी भारतीय मॉडल पर चलते हैं या नहीं। Fire TV Stick या सेट-टॉप बॉक्स पहले से है तो HDMI पोर्ट गिन लें।"),
    ("Can I use a set-top box and soundbar together?", "Count separate ports. A set-top box needs an HDMI input, while an HDMI soundbar needs the TV’s marked ARC or eARC port. Two HDMI ports can cover both; a streaming stick may need a third.",
     "सेट-टॉप बॉक्स और साउंडबार साथ लगा सकते हैं?", "अलग पोर्ट गिनें। सेट-टॉप बॉक्स के लिए HDMI चाहिए और HDMI साउंडबार के लिए ARC या eARC वाला पोर्ट। दोनों के लिए दो पोर्ट काफ़ी हो सकते हैं; स्ट्रीमिंग स्टिक के लिए तीसरा लग सकता है।"),
)


def size32_grid(matches, lang):
    cards_html = []
    for i,row in enumerate(matches):
        os = clean(row.get("os")).casefold()
        os_key = next((k for k in ("google", "tizen", "webos", "fire") if k in os), "other")
        resolution = fields(row)["Resolution"].casefold()
        res_key = "fhd" if "1080" in resolution or "full hd" in resolution else "hd" if "768" in resolution or "hd ready" in resolution else "other"
        src_note = ""
        if row.get("code") == "32HDGQMDDAQ":
            src_note = f'<p>{T(lang,"Flipkart lists 60 Hz, 40 W and three HDMI ports. Manufacturer specs not found.","Flipkart पर 60 Hz, 40 W और तीन HDMI पोर्ट दर्ज हैं। कंपनी की स्पेसिफ़िकेशन नहीं मिली।")}</p>'
        item = card(row, 900 + i, lang)
        item = item.replace('</article>', src_note + '</article>', 1)
        cards_html.append(f'<div class="tv32-result" data-os="{os_key}" data-resolution="{res_key}">{item}</div>')
    hub = localized("/tvs/", lang)
    return f'''<form id="tv32-filter" hidden style="margin:12px 0;gap:10px">
<label>{T(lang,"Smart TV system","स्मार्ट TV सिस्टम")} <select name="os" style="min-height:44px"><option value="">{T(lang,"Any","कोई भी")}</option><option value="google">Google TV</option><option value="tizen">Tizen</option><option value="webos">webOS</option><option value="fire">Fire TV</option></select></label>
<label>{T(lang,"Panel","पैनल")} <select name="panel" style="min-height:44px"><option value="">{T(lang,"Any","कोई भी")}</option><option value="qled">QLED</option><option value="led">LED</option></select></label>
<label>{T(lang,"Resolution","रेज़ोल्यूशन")} <select name="resolution" style="min-height:44px"><option value="">{T(lang,"Any","कोई भी")}</option><option value="fhd">Full HD</option><option value="hd">HD Ready</option></select></label>
<label>{T(lang,"Recorded price up to","दर्ज कीमत की सीमा")} <select name="budget" style="min-height:44px"><option value="">{T(lang,"Any","कोई भी")}</option><option value="15000">₹15,000</option><option value="20000">₹20,000</option></select></label>
<button type="reset" style="min-height:44px">{T(lang,"Clear filters","फ़िल्टर हटाएँ")}</button>
<p id="tv32-count" role="status" data-count="{T(lang,"TVs shown","TV दिख रहे हैं")}" data-empty="{T(lang,"No TVs match these filters.","इन फ़िल्टर से कोई TV नहीं मिला।")}" data-price-empty="{T(lang,"No recorded prices match. Clear the budget to see TVs without dated prices.","कोई दर्ज कीमत नहीं मिली। बिना दर्ज कीमत वाले TV देखने के लिए बजट हटाएँ।")}"></p>
</form>
<p><a id="tv32-compare" href="{hub}?size=32#picker">{T(lang,"Open 32-inch TV comparison","32 इंच TV की तुलना खोलें")}</a></p>
<div id="tv32-grid" class="tv-grid">{''.join(cards_html)}</div>
<script>
(() => {{
 const f=document.getElementById("tv32-filter"), count=document.getElementById("tv32-count"), compare=document.getElementById("tv32-compare");
 const items=[...document.querySelectorAll("#tv32-grid .tv32-result")];
 for(const item of items) item.querySelector(".compare-choice").hidden=false;
 function update(){{
  const selected=[];
  let shown=0;
  for(const item of items){{
    const card=item.firstElementChild;
    item.hidden=[["os",item.dataset.os],["panel",card.dataset.panel],["resolution",item.dataset.resolution]].some(([key,value])=>f.elements[key].value && f.elements[key].value!==value);
    if(f.elements.budget.value && (!card.dataset.datedPrice || Number(card.dataset.datedPrice) > Number(f.elements.budget.value))) item.hidden=true;
    const cb=item.querySelector("input[type=checkbox]");
    if(item.hidden) cb.checked=false;
    else {{shown++; if(cb.checked)selected.push(card.querySelector("h3 a").pathname.split("/").filter(Boolean).pop());}}
  }}
  for(const item of items){{const cb=item.querySelector("input[type=checkbox]"); cb.disabled=selected.length>=3&&!cb.checked;}}
  count.textContent=shown ? shown+" "+count.dataset.count : f.elements.budget.value ? count.dataset.priceEmpty : count.dataset.empty;
  const url=new URL(compare.href);
  if(selected.length>=2){{url.searchParams.set("compare",selected.join(","));url.hash="tv-compare";}}
  else{{url.searchParams.delete("compare");url.hash="picker";}}
  compare.href=url.href;
 }}
 f.hidden=false;
 f.style.display="flex"; f.style.flexWrap="wrap"; f.style.alignItems="center";
 f.addEventListener("change",update);
 f.addEventListener("reset",()=>setTimeout(update,0));
 document.getElementById("tv32-grid").addEventListener("change",update);
 update();
}})();
</script>'''


def desk42_hindi():
    """Exact India SKUs: body opening and stand support are different measurements."""
    return """
    <section id="tv-42-desk" aria-labelledby="tv-42-desk-title">
      <h2 id="tv-42-desk-title">42″ OLED, 48″ OLED या 4K मॉनिटर? अपनी मेज़ पर जाँचें</h2>
      <p><strong>48″ सस्ता दिखे, तब भी नाप पहले लें।</strong> 100 सेमी की <em>दो रुकावटों के बीच की जगह</em> में 42″ C6 के बाद 6.8 सेमी बचते हैं, लेकिन 48″ C6 के लिए 7.1 सेमी कम पड़ते हैं। 100 सेमी की <em>खुली मेज़</em> से अकेले यह फैसला नहीं होता: 48″ का स्टैंड 47 सेमी चौड़ा है।</p>
      <svg viewBox="0 0 440 150" width="440" height="150" style="max-width:100%;height:auto;display:block" role="img" aria-labelledby="tv-42-diagram">
        <title id="tv-42-diagram">100 सेमी की बंद जगह के मुकाबले LG 42 इंच की कुल चौड़ाई 93.2 सेमी और 48 इंच की 107.1 सेमी</title>
        <rect x="24" y="12" width="350" height="128" rx="8" fill="#eaf1ec" stroke="#486356" stroke-dasharray="5 4"/>
        <text x="36" y="39" fill="#123c31" font-size="15">100 सेमी की बंद जगह</text>
        <rect x="24" y="51" width="326.2" height="30" rx="5" fill="#17614f"/>
        <text x="36" y="71" fill="white" font-size="15">42″ · 93.2 सेमी</text>
        <rect x="24" y="94" width="374.85" height="30" rx="5" fill="#923b2f"/>
        <text x="36" y="114" fill="white" font-size="15">48″ · 107.1 सेमी</text>
      </svg>
      <p><small>Coupon World का माप-चित्र, असली प्रोडक्ट फ़ोटो नहीं।</small></p>
      <svg viewBox="0 0 440 120" width="440" height="120" style="max-width:100%;height:auto;display:block" role="img" aria-labelledby="tv42-open-desk">
        <title id="tv42-open-desk">खुली 100 सेमी मेज़ पर 47 सेमी आधार बीच में, 107.1 सेमी बॉडी मेज़ की चौड़ाई से बड़ी</title>
        <rect x="35" y="72" width="350" height="30" rx="5" fill="#eaf1ec" stroke="#486356"/>
        <rect x="22.6" y="17" width="374.9" height="37" rx="5" fill="#17614f"/>
        <rect x="127.7" y="54" width="164.5" height="18" fill="#923b2f"/>
        <text x="48" y="41" fill="white" font-size="15">48″ बॉडी · 107.1 सेमी</text>
        <text x="147" y="68" fill="white" font-size="12">आधार · 47 सेमी</text>
        <text x="47" y="92" fill="#123c31" font-size="15">खुली मेज़ · 100 सेमी</text>
      </svg>
      <p><small>खुली मेज़ में बीच का आधार और ऊपर की बॉडी अलग हैं। यह स्थिरता की मंज़ूरी नहीं है।</small></p>
      <ul>
        <li><strong><a href="https://www.lg.com/in/tv-soundbars/oled-evo/oled42c6pla/">42″ C6 · OLED42C6PLA</a>:</strong> स्टैंड सहित कुल 93.2 × 57.7 × 17.0 सेमी (चौ × ऊँ × ग); आधार 71.8 × 17.0 सेमी; 10.1 किग्रा।</li>
        <li><strong><a href="https://www.lg.com/in/tv-soundbars/oled-evo/oled48c6pla/">48″ C6 · OLED48C6PLA</a>:</strong> स्टैंड सहित कुल 107.1 × 67.5 × 23.0 सेमी; आधार 47.0 × 23.0 सेमी; 16.7 किग्रा।</li>
      </ul>
      <form id="tv42-form" hidden>
        <label for="tv42-slot">रुकावटों के बीच खाली चौड़ाई (सेमी; खुली हो तो खाली छोड़ें)</label><br>
        <input id="tv42-slot" type="number" min="1" max="600" step="0.1" inputmode="decimal" value="100"><br>
        <label for="tv42-width">मेज़ की खाली चौड़ाई (सेमी)</label><br>
        <input id="tv42-width" type="number" min="1" max="600" step="0.1" required inputmode="decimal" value="100"><br>
        <label for="tv42-depth">मेज़ की खाली गहराई (सेमी)</label><br>
        <input id="tv42-depth" type="number" min="1" max="500" step="0.1" required inputmode="decimal" value="60"><br>
        <label for="tv42-eye">अपनी सीट पर आँख से स्क्रीन तक दूरी (सेमी)</label><br>
        <input id="tv42-eye" type="number" min="10" max="1000" step="0.1" required inputmode="decimal" value="75"><br>
        <button type="submit">42″ और 48″ का नाप मिलाएँ</button>
      </form>
      <div id="tv42-result" aria-live="polite" aria-atomic="true"></div>
      <p><small>ये सिर्फ़ माप हैं। केबल, वेंटिलेशन, बाहर निकला हिस्सा, मेज़ की वज़न क्षमता और स्टैंड की सुरक्षा अलग से जाँचें। देखने का कोण आराम की गारंटी नहीं है।</small></p>
      <p id="c6-soundbar"><strong>क्या साउंडबार के बिना काम चलेगा?</strong> दोनों TV पर धीमी बातचीत वाला एक ही सीन उतने वॉल्यूम पर चलाएँ जितना आप घर पर रखते हैं। अपनी सीट से हर बात साफ़ सुनाई दे तो पहले TV के स्पीकर ही इस्तेमाल करें। LG India के मुताबिक <a href="https://www.lg.com/in/tv-soundbars/oled-evo/oled42c6pla/">42 इंच C6 में 20 W और 2.0 चैनल</a> हैं और <a href="https://www.lg.com/in/tv-soundbars/oled-evo/oled48c6pla/">48 इंच C6 में 40 W और 2.2 चैनल</a>। सिर्फ़ वॉट से पता नहीं चलता कि संवाद कितने साफ़ सुनाई देंगे।</p>
      <p>साउंडबार रखना हो तो देखें कि उससे स्क्रीन का निचला हिस्सा न ढके। दिन में अपनी सीट से खिड़की का प्रतिबिंब भी जाँचें।</p>
      <h3>दुकान में अपना 90 सेकंड का टेस्ट</h3>
      <ol>
        <li><strong>30 सेकंड:</strong> Excel, PDF या कोड रोज़ की स्केलिंग पर खोलकर बीच और किनारे के अक्षर पढ़ें। दिनभर यही काम है तो <a href="https://www.lg.com/in/monitors/uhd-4k-5k/32un650-w/">31.5″ 4K IPS</a> साथ में आज़माएँ; यह PS5 120 Hz की सिफारिश नहीं है।</li>
        <li><strong>30 सेकंड:</strong> घर वाली दूरी और रोशनी में छोटे सबटाइटल पढ़ें। स्क्रीन के कोने देखने के लिए बार-बार सिर घुमाना पड़ता है तो छोटा स्क्रीन भी देखें।</li>
        <li><strong>30 सेकंड:</strong> PS5 पर समर्थित गेम और <a href="https://www.playstation.com/en-in/support/hardware/ps5-4k-resolution-guide/">Video Output</a> में 120 Hz जाँचें। सिर्फ़ PS5 के लिए 165 Hz का प्रीमियम न दें। PC हो तो GPU/डॉक और HDMI की अपनी सीमा जाँचें।</li>
      </ol>
      <p>एक ही टास्कबार या शीट घंटों खुली रहती है तो OLED की स्थायी छाप (burn-in) और भारत की वारंटी की शर्त लिखित में पूछें। <a href="/hi/tvs/43-inch/">सामान्य OTT/DTH के लिए 43″ विकल्प देखें</a>। नीचे के पुराने दाम को आज का ऑफ़र न समझें।</p>
    </section>
    <script>
    (() => {
      const form = document.getElementById("tv42-form");
      const by = key => document.getElementById("tv42-" + key);
      const delta = (have, need) => Math.round((have - need) * 10) / 10;
      const status = v => v < 0 ? Math.abs(v) + " सेमी कम" : v === 0 ? "कोई अतिरिक्त जगह नहीं" : v + " सेमी बचते हैं";
      const output = by("result");
      form.addEventListener("input", () => output.replaceChildren());
      form.addEventListener("submit", event => {
        event.preventDefault();
        if (!form.checkValidity()) return;
        const slot = by("slot").valueAsNumber;
        const width = by("width").valueAsNumber;
        const depth = by("depth").valueAsNumber;
        const eye = by("eye").valueAsNumber;
        if (![width, depth, eye].every(Number.isFinite)) return;
        const list = document.createElement("ul");
        for (const [size, chassis, feet, deep] of [[42,93.2,71.8,17],[48,107.1,47,23]]) {
          const angle = Math.round(360 / Math.PI * Math.atan(size * 2.54 * 16 / Math.hypot(16, 9) / (2 * eye)));
          const line = document.createElement("li");
          const openingGap = Number.isFinite(slot) ? delta(slot, chassis) : null;
          const opening = openingGap === null ? "बंद जगह नहीं जाँची" : openingGap < 0
            ? "बॉडी नहीं समाएगी, " + status(openingGap)
            : "बंद जगह: " + status(openingGap);
          const over = delta(chassis, width);
          const desk = over > 0 ? "मेज़ की खाली चौड़ाई से बॉडी " + over + " सेमी बड़ी है।" : "";
          const base = width < feet || depth < deep ? "स्टैंड का आधार नहीं समाएगा" : "स्टैंड के आधार का नाममात्र नाप समाता है";
          line.textContent = size + "″ · " + opening + " · " + base + "; चौड़ाई में " + status(delta(width, feet)) +
            ", गहराई में " + status(delta(depth, deep)) + " · सामने का कोण लगभग " + angle + "°। " + desk;
          list.append(line);
        }
        output.replaceChildren(list);
      });
      form.hidden = false;
    })();
    </script>
    """


def publish_sizes(destination, rows, lang="en"):
    guides = SIZE_GUIDES if lang == "hi" else SIZE_GUIDES_EN
    for size, (intro, question, answer) in guides.items():
        base = f"/tvs/{size}-inch/"
        path = localized(base, lang)
        title = T(lang, f"{size}-inch Smart TV India: models and buying guide", f"{size} इंच स्मार्ट TV India: मॉडल और खरीद गाइड")
        matches = [row for row in rows if int(row["size"]) == size]
        if size == 32:
            matches.sort(key=lambda row: row.get("code") == "32HDGQMDDAQ")
        extra_faq = {32: SIZE32_FAQ, 42: SIZE42_FAQ}.get(size, ())
        questions = [(question, answer)] + [(T(lang,en_q,hi_q), T(lang,en_a,hi_a)) for en_q,en_a,hi_q,hi_a in extra_faq]
        visible_faq = "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q,a in questions)
        description = T(lang, f"{len(matches)} source-linked {size}-inch TVs: compare panel, refresh rate, HDR, OS and sound. {intro}",
                        f"{len(matches)} स्रोत-जुड़े {size} इंच TV: पैनल, रिफ़्रेश रेट, HDR, OS और आवाज़ की तुलना करें। {intro}")
        schema = {"@context": "https://schema.org", "@graph": [
            {"@type": "ItemList", "numberOfItems": len(matches), "itemListElement": [
                {"@type": "ListItem", "position": index, "url": SITE + model_route(row, lang), "name": f'{row["brand"]} {row["model"]}'}
                for index, row in enumerate(matches, 1)
            ]},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q,a in questions
            ]},
        ]}
        others = " · ".join(f'<a href="{localized(f"/tvs/{other}-inch/", lang)}">{size_text(other, lang)}</a>' for other in guides if other != size)
        target = destination / path.strip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        width, height = screen_cm(size)
        check_items = (SIZE_CHECKS if lang == "hi" else SIZE_CHECKS_EN)[size]
        if size == 42 and lang == "hi":
            check_items = (
                "बिस्तर से देखते हैं तो अपनी सीट से छोटे सबटाइटल और DTH स्कोर पढ़कर देखें। डेस्क पर आँख से स्क्रीन की दूरी अलग से नापें।",
                "नेटिव 120 Hz और VRR की अधिकतम दर अलग हैं। PS5 पर समर्थित गेम के लिए 4K 120 Hz जाँचें; 144/165 Hz केवल संगत PC सेटअप की वजह से मायने रखता है।",
                "कैबिनेट में TV की कुल चौड़ाई नापें। खुली मेज़ पर स्टैंड के पूरे आधार और वज़न की क्षमता अलग से जाँचें।",
            )
        checks = "".join(f"<li>{esc(item)}</li>" for item in check_items)
        quick = compare_55_examples(matches, lang) if size == 55 else compare_42_prices(matches, lang) if size == 42 else ""
        if lang == "en" and size == 42:
            from python import tv_buying_checks
            quick = tv_buying_checks.desk() + quick
            title = "42-inch OLED TV in India: desk fit, prices and 48-inch comparison"
            description = "Compare LG 42-inch OLED TVs in India. Check the 42 and 48-inch C6 against your cabinet or desk, then compare dated prices, sound and gaming."
        if size == 42:
            from python.buyer_tools import tv_cost
            quick += tv_cost(lang == "hi")
            lg_help = "https://www.lg.com/in/support/product-support/troubleshoot/help-library/cs-CT52006776-20155658828170/"
            visible_faq += T(lang,
                "<h3>Why is the taskbar cut off on my 42-inch LG TV over HDMI?</h3>"
                "<p>Set Picture → Aspect Ratio to Original or 16:9. If the edges are still missing, turn on Just Scan "
                "where available. Label the HDMI input PC and check the computer’s display resolution. "
                "For a set-top box, check its output settings too. ",
                "<h3>42 इंच के LG TV पर HDMI से कंप्यूटर जोड़ने पर टास्कबार क्यों कट रही है?</h3>"
                "<p>Picture → Aspect Ratio में Original या 16:9 चुनें। किनारे फिर भी कटें तो Just Scan का विकल्प हो तो उसे चालू करें। "
                "HDMI इनपुट को PC नाम दें और कंप्यूटर का डिस्प्ले रिज़ॉल्यूशन मिलाएँ। सेट-टॉप बॉक्स लगा है तो उसकी आउटपुट सेटिंग भी देखें। ")
            visible_faq += f'<a href="{lg_help}" rel="noopener noreferrer">LG India</a></p>'
        if lang == "hi" and size == 42:
            title = "42 इंच OLED TV: मेज़ पर आएगा या नहीं, दाम और 48 इंच से तुलना"
            description = "LG के 42 इंच OLED TV: 42 और 48 इंच C6 को अपनी मेज़ या कैबिनेट के नाप से मिलाएँ, फिर तारीख़ वाले दाम, आवाज़ और गेमिंग देखें।"
        if lang == "hi":
            body = (f'<h1>{esc(title)}</h1><p class="byline">स्पेक्स आख़िरी बार जाँचे: {esc(latest_check())}</p>'
                    f'<p>{esc(intro)} नीचे {len(matches)} मॉडल हैं; हर जानकारी कंपनी या दुकान के स्रोत से ली गई है, जो पक्की नहीं है वह नहीं दिखाई गई।</p>'
                    f'<p><a href="/hi/tvs/tv-size-calculator/">कमरे का साइज़ जाँचें</a> · <a href="/hi/tvs/?size={size}#picker">यह साइज़ TV चुनने वाले टूल में खोलें</a> · <a href="/tvs/how-to-choose/">TV खरीदने की गाइड (English)</a></p>'
                    f'{desk42_hindi() if size == 42 and any(r.get("code") == "OLED42C6PLA" for r in matches) else ""}{quick}<h2>{size} इंच स्क्रीन कितनी बड़ी होती है</h2><p>16:9 की {size} इंच स्क्रीन लगभग {width} सेमी चौड़ी और {height} सेमी ऊँची होती है (फ़्रेम और स्टैंड अलग)। वेंटिलेशन और माउंट की जगह के लिए उसी मॉडल का मैनुअल देखें।</p>'
                    f'<h2>{size} इंच TV खरीदने से पहले क्या देखें</h2><ul>{checks}</ul>'
                    f'<h2>{size} इंच के मॉडल</h2>')
            foot = ('<p><small>एफ़िलिएट लिंक — हमें कमीशन मिल सकता है, आपकी कीमत वही रहती है। कीमत तभी दिखाई जाती है जब तारीख़ और दुकान का स्रोत दर्ज हो।</small></p>'
                    f'<h2>अक्सर पूछे जाने वाले सवाल</h2>{visible_faq}<nav aria-label="दूसरे साइज़">दूसरे साइज़: {others}</nav>'
                    '<footer><p>Coupon World एफ़िलिएट प्रोग्राम में शामिल है, जिसमें Amazon Associates भी है। As an Amazon Associate I earn from qualifying purchases.</p></footer>')
        else:
            body = (f'<h1>{esc(title)}</h1><p class="byline">Specs last checked: {esc(latest_check())}</p>'
                    f'<p>{esc(intro)} Below are {len(matches)} models; every spec comes from a maker or retailer source, and unconfirmed fields are left out.</p>'
                    f'<p><a href="/tvs/tv-size-calculator/">Check your room size</a> · <a href="/tvs/?size={size}#picker">Open this size in the TV picker</a> · <a href="/tvs/how-to-choose/">TV buying guide</a></p>'
                    f'{quick}<h2>How big is a {size}-inch screen?</h2><p>A 16:9 {size}-inch screen is about {width} cm wide and {height} cm tall (frame and stand extra). Check the model’s manual for ventilation and mounting clearance.</p>'
                    f'<h2>What to check before buying a {size}-inch TV</h2><ul>{checks}</ul>'
                    f'<h2>{size}-inch models</h2>')
            foot = ('<p><small>Affiliate links — we may earn a commission; your price stays the same. Prices are shown only with a date and a retailer source.</small></p>'
                    f'<h2>Frequently asked questions</h2>{visible_faq}<nav aria-label="Other sizes">Other sizes: {others}</nav>'
                    '<footer><p>Coupon World takes part in affiliate programmes, including Amazon Associates. As an Amazon Associate I earn from qualifying purchases.</p></footer>')
        grid = size32_grid(matches, lang) if size == 32 else f'<div class="tv-grid">{"".join(card(row, 900 + i, lang) for i, row in enumerate(matches))}</div>'
        header = head(title, description, path, schema, noindex=len(matches) < 3, lang=lang, base_path=base)
        if lang == "en" and size == 42:
            header = tv_buying_checks.assets(header)
        target.write_text(header +
            f'<body><main class="tv-shell"><nav><a href="/">Coupon World</a> · <a href="{localized("/tvs/", lang)}">{T(lang, "Compare all TVs", "सभी TV की तुलना करें")}</a> · {lang_switch(base, lang)}</nav>'
            + body + tv_graphic_note(lang) + grid + foot + '</main></body></html>', encoding="utf-8")

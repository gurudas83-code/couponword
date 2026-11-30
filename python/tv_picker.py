"""Render the source-backed TV picker and its model detail pages."""
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit

from python.tv_50_live_page import (
    REVIEWED_CODES, XIAOMI_REVIEW, compatibility_block, category_records,
    esc, spec_popup,
)

SITE = "https://coupon-world.in"
SIZE_GUIDES = {
    32: ("करीब 5 फ़ुट की दूरी से शुरू करें।", "क्या 32 इंच TV छोटे बेडरूम में ठीक है?", "छोटे कमरे में स्क्रीन और स्टैंड की चौड़ाई नापें। पास से बैठते हैं तो resolution भी देखें।"),
    43: ("करीब 6 फ़ुट की दूरी पर 40–43 इंच से शुरुआत करें।", "43 इंच में Full HD और 4K कैसे चुनें?", "पास से इस्तेमाल या 4K streaming के लिए 4K देखें। सामान्य HD content के लिए upscaling भी जाँचें।"),
    55: ("करीब 8 फ़ुट पर 50–55 इंच से शुरुआत करें।", "55 इंच में गेमिंग के लिए क्या देखें?", "Console के लिए native refresh और HDMI पर 4K120 input की पुष्टि करें।"),
    65: ("करीब 10 फ़ुट पर 65 इंच से शुरुआत करें।", "65 इंच TV लगाते समय क्या नापें?", "दीवार या स्टैंड की चौड़ाई, mounting clearance और delivery का रास्ता नापें।"),
    75: ("करीब 12 फ़ुट या उससे ज़्यादा दूरी पर 75 इंच से शुरुआत करें।", "75 इंच TV खरीदने से पहले क्या जाँचें?", "दरवाज़े और लिफ़्ट से box निकलेगा या नहीं, wall mount की क्षमता और installation की शर्तें retailer से पक्की करें।"),
}
SIZE_CHECKS = {
    32: ("ज़्यादातर 32 इंच TV HD (1366×768) होते हैं; 5 फ़ुट की दूरी पर यह काफ़ी है, 4K की ज़रूरत नहीं।",
         "Smart OS में आपके OTT apps (Hotstar, Prime Video, YouTube) उपलब्ध हैं या नहीं, यह जाँचें।",
         "दीवार पर लगाना हो तो bracket box में है या अलग से खरीदना है, यह retailer से पूछें।"),
    43: ("43 इंच पर 4K और Full HD दोनों मिलते हैं; 6 फ़ुट से पास बैठते हैं तो 4K का फ़र्क़ दिखता है।",
         "कम से कम 2 HDMI port देखें — set-top box और soundbar/console दोनों के लिए।",
         "Speaker की वॉट क्षमता से ज़्यादा ज़रूरी है कि आवाज़ साफ़ हो; छोटे कमरे में 20–24 W आम तौर पर काफ़ी है।"),
    55: ("55 इंच पर 4K standard है; HDR10 के साथ Dolby Vision या HDR10+ streaming content में मदद करते हैं।",
         "PS5/Xbox के लिए native 120 Hz और HDMI 2.1 (4K 120 Hz input) दोनों पक्के करें; MEMC या DLG वाला “120 Hz” native नहीं होता।",
         "Soundbar लगाना है तो HDMI eARC port देखें।"),
    65: ("65 इंच पर backlight का फ़र्क़ ज़्यादा दिखता है; तेज़ रोशनी वाले कमरे में Mini-LED या QLED, अँधेरे कमरे में OLED बेहतर रहता है।",
         "Stand की चौड़ाई और टेबल का साइज़ नापें; कई 65 इंच TV के पैर किनारों पर होते हैं।",
         "Delivery के लिए दरवाज़े और लिफ़्ट से box निकलेगा या नहीं, पहले देख लें।"),
    75: ("75 इंच पर कमज़ोर upscaling और backlight की कमियाँ साफ़ दिखती हैं; panel type और local dimming पर ध्यान दें।",
         "दीवार की मज़बूती और wall-mount bracket की क्षमता TV के वज़न से ज़्यादा होनी चाहिए।",
         "Installation की शर्तें और warranty (panel पर अलग warranty है या नहीं) retailer से पक्की करें।"),
}


def screen_cm(size):
    return round(size * 0.8716 * 2.54), round(size * 0.4903 * 2.54)


DISTANCES = ((5, 32, 32), (6, 40, 43), (8, 50, 55), (10, 65, 65), (12, 75, None))
USES = {
    "gaming": ("गेमिंग / PS5", "दर्ज native refresh कम से कम 120 Hz, और HDMI 2.1 या HDMI पर 4K 120 Hz+ input की पुष्टि।"),
    "bright": ("रोशनी वाला कमरा", "QD Mini-LED, Mini-LED या QLED। स्क्रीन पर पड़ने वाली चमक भी जाँचें।"),
    "movies": ("फ़िल्में", "Dolby Vision या OLED पैनल।"),
    "bedroom": ("बेडरूम", "32 से 43 इंच की स्क्रीन।"),
    "sound": ("आवाज़", "कम से कम 40 W स्पीकर आउटपुट या Dolby Atmos।"),
    "cricket": ("क्रिकेट", "दर्ज native refresh कम से कम 120 Hz।"),
}
FAQ = (
    ("QLED और Mini-LED में क्या फर्क है?", "QLED colour layer को बताता है। Mini-LED backlight को बताता है। कुछ TVs दोनों इस्तेमाल करते हैं।"),
    ("60 Hz और 120 Hz में क्या फर्क है?", "Native 120 Hz panel अधिक frames दिखा सकता है। DLG या motion label को native 120 Hz समझने से पहले spec sheet देखें।"),
    ("मेरे कमरे के लिए कितना बड़ा TV ठीक रहेगा?", "अपनी सीट से स्क्रीन तक की दूरी नापें। 8 ft पर 55 inch से शुरू करें और कमरे की चौड़ाई तथा viewing preference भी देखें।"),
    ("Google TV और Tizen में कैसे चुनें?", "अपने streaming apps, casting और phone compatibility को exact model पर जाँचें।"),
    ("Warranty और installation कैसे जाँचें?", "India SKU, seller, PIN code और wall mount की शर्तें खरीदने से पहले retailer और manufacturer से मिलाएँ।"),
)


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


def use_tags(row):
    hz = native_refresh(row)
    tech = panel(row)
    fast = hz is not None and hz >= 120
    return [key for key, passed in {
        "gaming": fast and bool(re.search(r"\bHDMI\s*2\.1\b|\b4K\s*1(?:[2-9]\d)\s*Hz\b|\b4K1[2-9]\d\b", clean(row.get("hdmi")), re.I)),
        "bright": tech in {"QD Mini-LED", "Mini-LED", "QLED"},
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


def model_route(row):
    existing = REVIEWED_CODES.get((row["brand"], row.get("code")))
    slug = existing or re.sub(r"[^a-z0-9]+", "-", f'{row["brand"]} {row.get("code") or row["model"]}'.casefold()).strip("-")
    return f"/tvs/{slug}/"


def fields(row):
    resolution = clean(row.get("resolution"))
    if re.search(r"3840\s*[x×]\s*2160", resolution, re.I) or resolution.casefold() == "4k uhd":
        resolution = "4K UHD (3840×2160)"
    watts = row.get("speaker_watts")
    return {
        "Size": f'{row["size"]} inch', "Panel": panel(row),
        "Resolution": resolution, "Refresh": clean(row.get("refresh")),
        "HDR": clean(row.get("hdr")), "OS": clean(row.get("os")), "HDMI": clean(row.get("hdmi")),
        "Sound": " · ".join(filter(None, [f"{watts:g} W" if watts is not None else "", clean(row.get("audio_formats"))])),
    }


TV_ART = ('<figure class="tv-art"><img src="/assets/tv-illustrations/tv-3d-960.webp" '
          'srcset="/assets/tv-illustrations/tv-3d-480.webp 480w, /assets/tv-illustrations/tv-3d-960.webp 960w" '
          'sizes="(min-width: 900px) 460px, 92vw" width="960" height="640" fetchpriority="high" '
          'alt="Smart TV का 3D illustration"><figcaption>Illustration — किसी खास brand या model की photo नहीं।</figcaption></figure>')


TV_VIDEOS = ('<section id="tv-videos"><h2>1-1 मिनट की 3 वीडियो गाइड</h2><div class="tv-vids">' + "".join(
    f'<figure><video controls preload="none" playsinline width="960" height="540" poster="/assets/tv-videos/tv-guide-{k}.webp"><source src="/assets/tv-videos/tv-guide-{k}.mp4" type="video/mp4"></video><figcaption>{n}</figcaption></figure>'
    for k, n in (('size', 'सही साइज़ कैसे चुनें'), ('quality', 'सही क्वालिटी'), ('budget', 'सही बजट'))) + '</div></section>')


def head(title, description, canonical, schema=None, *, noindex=False):
    structured = json.dumps(schema, ensure_ascii=False).replace("<", "\\u003c") if schema else ""
    return (
        '<!doctype html><html lang="hi-IN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{esc(title)}</title><meta name="description" content="{esc(description)}">'
        f'<meta name="robots" content="{"noindex" if noindex else "index"},follow">'
        f'<link rel="canonical" href="{SITE}{canonical}">'
        f'<meta property="og:title" content="{esc(title)}"><meta property="og:url" content="{SITE}{canonical}">'
        f'<meta property="og:description" content="{esc(description)}">'
        f'<meta property="og:image" content="{SITE}/assets/tv-picker-og.png">'
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        '<link rel="stylesheet" href="/assets/tv-picker.css">'
        + (f'<script type="application/ld+json">{structured}</script>' if structured else "") + "</head>"
    )


def card(row, index):
    data = fields(row)
    urls = shop_urls(row)
    name = f'{row["brand"]} {row["model"]}'
    path = model_route(row)
    tags = use_tags(row)
    dialog_id = f"tv-spec-{index}"
    pending = '<span class="pending">जाँच बाकी</span>' if row.get("status") == "Review required" or not clean(row.get("official")) else ""
    existing = REVIEWED_CODES.get((row["brand"], row.get("code")))
    if existing or row.get("code") in XIAOMI_REVIEW:
        dialog = spec_popup(dialog_id, name, existing, row.get("code"))
    else:
        dialog = ""
    # Single-quoted attribute: JSON double quotes need no entity escaping, which keeps the hub under its size budget.
    compare = json.dumps({"name": name, "specs": {k: v for k, v in data.items() if v}, "amazon": urls["amazon"]},
                         ensure_ascii=False, separators=(",", ":"))
    compare = compare.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("'", "&#39;")
    specs = "".join(f'<div><dt>{key}</dt><dd>{esc(data[key])}</dd></div>' for key in ("Resolution", "Refresh", "HDR", "OS") if data[key])
    badges = "".join(f'<span>{esc(USES[key][0])}</span>' for key in tags)
    return (
        f'<article class="tv50-card" data-size="{esc(row["size"])}" data-use="{esc(" ".join(tags))}" data-hz="{native_refresh(row) or ""}" data-compare-record=\'{compare}\'>'
        f'<div class="badges"><span>{esc(data["Size"])}</span><span>{esc(data["Panel"])}</span>{pending}</div>'
        f'<h3><a href="{esc(path)}">{esc(name)}</a></h3><div class="badges">{badges}</div><dl>{specs}</dl>'
        f'<a class="primary" href="{esc(urls["amazon"])}" rel="sponsored nofollow">Amazon पर कीमत देखें ↗</a>'
        '<small>Affiliate link · खरीदने पर हमें commission मिल सकता है, आपके लिए कीमत वही।</small>'
        f'<p><a href="{esc(urls["flipkart"])}" rel="sponsored nofollow">Flipkart</a> · '
        f'<a href="{esc(urls["croma"])}" rel="sponsored nofollow">Croma</a></p>'
        f'<a href="{esc(path)}" data-tv-spec="{dialog_id if dialog else "tv-shared-spec"}" aria-haspopup="dialog">पूरी specs</a>'
        f'<label class="compare-choice" hidden><input type="checkbox"> तुलना में जोड़ें</label>{dialog}</article>'
    )


def research_payload():
    """Machine-readable reviewed records that scripts/quality_audit.py verifies on the hub."""
    records = category_records()
    payload = json.dumps({"category": "tvs", "records": records}, ensure_ascii=False).replace("<", "\\u003c").replace("&", "\\u0026")
    anchors = "".join(f'<span data-model="{esc(record["slug"])}" hidden></span>' for record in records)
    return anchors + f'<script type="application/json" id="cr-payload">{payload}</script>' + compatibility_block(records)


def page(rows, updated):
    title = "Smart TV India 2026: 50 Models Compared"
    description = "Compare 50 India-market TVs by size, panel, refresh rate and viewing needs. Check source notes, room-size guidance and retailer listings."
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "ItemList", "numberOfItems": len(rows), "itemListElement": [
            {"@type": "ListItem", "position": index, "url": SITE + model_route(row), "name": row["model"]}
            for index, row in enumerate(rows, 1)
        ]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ
        ]},
        {"@type": "CollectionPage", "url": SITE + "/tvs/", "dateModified": updated, "name": title},
    ]}
    available = {tag for row in rows for tag in use_tags(row)}
    options = "".join(f'<option value="{key}">{esc(label)}</option>' for key, (label, _) in USES.items() if key in available)
    rules = "".join(f"<li><strong>{esc(label)}</strong> — {esc(rule)}</li>" for key, (label, rule) in USES.items() if key in available)
    sizes = "".join(f'<tr><th scope="row">{band[0]} फ़ुट</th><td>{distance_bounds(band).replace("32-32", "32").replace("65-65", "65")} इंच</td></tr>' for band in DISTANCES)
    questions = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in FAQ)
    distances = "".join(f'<option value="{band[0]}" data-min="{band[1]}" data-max="{band[2] or ""}">{band[0]} फ़ुट</option>' for band in DISTANCES)
    return head(title, description, "/tvs/", schema) + f'''<body><main class="tv-shell">
<nav><a href="/">Coupon World</a> · <a href="/tvs/how-to-choose/">TV buying guide</a></nav>
<section class="hero has-art"><div><h1>India में सही Smart TV चुनें — 32 से 75 inch, 50 models compare करें</h1>
<p class="hero-answer">सीधा जवाब: पहले बैठने की दूरी से size चुनें — करीब 6 फ़ुट पर 43 इंच, 8 फ़ुट पर 50–55 इंच, 10 फ़ुट पर 65 इंच — फिर कमरे की रोशनी के हिसाब से panel (तेज़ रोशनी में Mini-LED या QLED, अँधेरे कमरे में फ़िल्मों के लिए OLED), और PS5/Xbox के लिए native 120 Hz व HDMI 2.1 देखें।</p>
<nav class="actions"><a href="#size-guide">दूरी से चुनें</a><a href="#picker">इस्तेमाल से चुनें</a></nav></div>{TV_ART}</section>
<section id="picker"><h2>अपना TV चुनें</h2><form id="tv-picker" hidden>
<label>बैठने की दूरी <select name="distance"><option value="">सभी दूरियाँ</option>{distances}</select></label>
<label>मुख्य इस्तेमाल <select name="use"><option value="">सभी इस्तेमाल</option>{options}</select></label>
<label>Native refresh <select name="hz"><option value="">सभी दरें</option><option value="50">50Hz</option><option value="60">60Hz</option><option value="120">120Hz+</option></select></label>
<button type="reset">फ़िल्टर हटाएँ</button></form>
<noscript><p><a href="#size-guide">Distance guide</a> · <a href="#use-guide">Use rules</a> · <a href="#grid">सभी TV देखें</a></p></noscript></section>
<details id="use-guide"><summary>इस्तेमाल के हिसाब से TV कैसे चुने गए?</summary><ul>{rules}</ul></details>
<section aria-labelledby="catalogue-heading"><h2 id="catalogue-heading">50 TVs</h2><p id="tv-count" aria-live="polite"></p>
<div id="grid" class="tv-grid">{''.join(card(row, i) for i, row in enumerate(rows))}</div></section>
<section id="tv-compare" hidden><h2>चुने हुए टीवी की तुलना</h2><div class="table-scroll"></div></section>
<aside id="compare-bar" hidden><span aria-live="polite"></span> <a href="#tv-compare">तुलना देखें</a></aside>
{TV_VIDEOS}<section id="size-guide"><h2>दूरी से TV size चुनें</h2><p>ये starting points हैं। दीवार और furniture की जगह भी नापें।</p>
<table><thead><tr><th>Viewing distance</th><th>Suggested size</th></tr></thead><tbody>{sizes}</tbody></table>
<p><a href="/tvs/tv-size-calculator/">3D size calculator</a></p></section>
<nav aria-label="स्क्रीन साइज गाइड">{' · '.join(f'<a href="/tvs/{size}-inch/">{size} इंच TV</a>' for size in SIZE_GUIDES)}</nav>
<section><h2>अक्सर पूछे जाने वाले सवाल</h2>{questions}</section>
{research_payload()}
<dialog class="tv-spec-dialog" id="tv-shared-spec" aria-label="TV specifications"><form method="dialog"><button autofocus>Close</button></form><iframe title="TV specifications"></iframe></dialog>
<footer><p>Coupon World affiliate programmes में participate करता है, including Amazon Associates. As an Amazon Associate I earn from qualifying purchases.</p><p>Last updated <time datetime="{updated}">{updated}</time></p></footer>
</main><script defer src="/assets/tv-picker.js"></script></body></html>'''


def publish_details(destination, rows):
    for row in rows:
        path = model_route(row)
        target = destination / path.strip("/") / "index.html"
        urls = shop_urls(row)
        shopping = (
            '<section id="tv-detail-retailers" style="margin-block:20px">'
            f'<p><a class="primary" style="display:inline-flex;align-items:center;min-height:44px;padding:8px 14px;border-radius:8px;background:#00635a;color:white" href="{esc(urls["amazon"])}" rel="sponsored nofollow">Amazon पर कीमत देखें ↗</a></p>'
            '<p>Affiliate link — खरीदने पर हमें commission मिल सकता है, आपके लिए कीमत वही। As an Amazon Associate I earn from qualifying purchases.</p>'
            f'<p><a href="{esc(urls["flipkart"])}" rel="sponsored nofollow">Flipkart</a> · '
            f'<a href="{esc(urls["croma"])}" rel="sponsored nofollow">Croma</a></p>'
            '<p><a href="/tvs/">सभी TVs compare करें</a></p></section>'
        )
        if target.exists():
            markup = target.read_text(encoding="utf-8")
            if 'id="tv-detail-retailers"' not in markup:
                target.write_text(markup.replace("</main>", shopping + "</main>", 1), encoding="utf-8")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(detail_page(row, rows, shopping), encoding="utf-8")


MAKER_DOMAINS = ("lg.com", "samsung.com", "sony.co.in", "sony.com", "mi.com", "tcl.com", "hisense-india.com", "hisense.com",
                 "realme.com", "motorola.com", "haier.com", "acer.com", "lumio.in", "thomsontv.in", "vutvs.com")
RETAILER_DOMAINS = ("amazon.in", "flipkart.com", "croma.com", "reliancedigital.in", "vijaysales.com")
STATUS_TEXT = {
    "Verified source": ("ok", "निर्माता स्रोत से मिलाया गया", "नीचे के specs निर्माता (manufacturer) के India page से मिलाए गए हैं।"),
    "Partially verified": ("", "आंशिक रूप से जाँचा गया", "कुछ fields पक्के हैं, कुछ पर अलग-अलग स्रोत अलग बात कहते हैं — नोट्स पढ़ें और खरीदने से पहले retailer page पर model code मिलाएँ।"),
    "Review required": ("review", "जाँच बाकी", "यह model अभी research सूची में है; सही India SKU और specs की पुष्टि बाकी है। खरीदने से पहले निर्माता का page ज़रूर देखें।"),
}


def source_kind(url):
    host = urlsplit(url).hostname or ""
    if any(host == domain or host.endswith("." + domain) for domain in RETAILER_DOMAINS):
        return "Retailer listing"
    if any(host == domain or host.endswith("." + domain) for domain in MAKER_DOMAINS):
        return "Manufacturer page"
    return "Third-party spec listing" if host else ""


def detail_page(row, rows, shopping):
    from python.tv_50_live_page import SPEC_OVERRIDES
    name = f'{row["brand"]} {row["model"]}'
    path = model_route(row)
    size = int(row["size"])
    specs = "".join(f'<tr><th scope="row">{key}</th><td>{esc(value)}</td></tr>' for key, value in fields(row).items() if value)
    if row.get("code"):
        specs = f'<tr><th scope="row">Model code</th><td>{esc(row["code"])}</td></tr>' + specs
    status_class, status_label, status_note = STATUS_TEXT.get(row.get("status"), STATUS_TEXT["Review required"])
    source = clean(row.get("official"))
    kind = source_kind(source) if urlsplit(source).scheme == "https" else ""
    source_html = (f'<p><strong>स्रोत:</strong> {esc(kind)} — <a href="{esc(source)}" rel="nofollow noopener">{esc(urlsplit(source).hostname)} ↗</a></p>'
                   if kind else '<p><strong>स्रोत:</strong> अभी कोई model-specific page दर्ज नहीं है।</p>')
    checked = next((o["checked"] for o in SPEC_OVERRIDES if o["code"] == row.get("code")), "")
    byline = f'निर्माता page से दोबारा जाँचा: <time datetime="{checked}">{checked}</time>' if checked else f'TV catalogue अपडेट: {esc(latest_check())}'
    width, height = screen_cm(size)
    band = next(((d, lo, hi) for d, lo, hi in DISTANCES if lo <= size <= (hi or 999)), None)
    distance = f"लगभग {band[0]} फ़ुट या उससे ज़्यादा दूरी" if band else "कमरे की दूरी नापकर"
    checks = "".join(f"<li>{esc(item)}</li>" for item in SIZE_CHECKS.get(size, ()))
    size_link = f'<a href="/tvs/{size}-inch/">सभी {size} इंच TVs</a> · ' if size in SIZE_GUIDES else ""
    peers = [other for other in rows if int(other["size"]) == size and other is not row][:4]
    peer_html = "".join(f'<li><a href="{esc(model_route(other))}">{esc(other["brand"] + " " + other["model"])}</a></li>' for other in peers)
    notes = clean(row.get("notes")).strip(" ;")
    return (head(f"{name} specs India", f"{name}: {size} इंच TV के specs, स्रोत की स्थिति और खरीदने से पहले की जाँच-सूची।", path, noindex=True) +
        f'<body><main class="tv-shell tv-detail"><nav><a href="/">Coupon World</a> · <a href="/tvs/">सभी TVs</a></nav>'
        f'<section class="hero has-art"><div><h1>{esc(name)}</h1><p class="byline">{byline}</p>'
        f'<p><span class="status {status_class}">{status_label}</span></p><p>{status_note}</p></div>{TV_ART}</section>'
        f'<section class="panel"><h2>Specs</h2><table class="spec-table"><tbody>{specs}</tbody></table>'
        f'<p><small>जो field किसी स्रोत में पक्का नहीं मिला, वह यहाँ नहीं दिखाया गया।</small></p>{source_html}'
        + (f'<p><strong>नोट:</strong> {esc(notes)}</p>' if notes else "") + '</section>'
        f'<section><h2>{size} इंच आपके कमरे के लिए</h2><p>16:9 की {size} इंच स्क्रीन लगभग {width} सेमी चौड़ी और {height} सेमी ऊँची होती है (frame अलग)। '
        f'इसे {distance} से देखना आरामदायक रहता है।</p>' + (f"<ul>{checks}</ul>" if checks else "") +
        f'<p>{size_link}<a href="/tvs/tv-size-calculator/">Size calculator</a></p></section>'
        + (f'<section><h2>इसी साइज़ के दूसरे TV</h2><ul>{peer_html}</ul></section>' if peer_html else "") +
        shopping + '</main></body></html>')


def size_card(row):
    data = fields(row)
    urls = shop_urls(row)
    name = f'{row["brand"]} {row["model"]}'
    specs = "".join(f"<div><dt>{key}</dt><dd>{esc(data[key])}</dd></div>" for key in ("Panel", "Resolution", "Refresh", "HDR", "OS", "Sound") if data[key])
    badges = "".join(f"<span>{esc(USES[key][0])}</span>" for key in use_tags(row))
    return (
        f'<article class="tv50-card"><h3><a href="{esc(model_route(row))}">{esc(name)}</a></h3>'
        f'<div class="badges">{badges}</div><dl>{specs}</dl>'
        f'<a class="primary" href="{esc(urls["amazon"])}" rel="sponsored nofollow">Amazon पर कीमत देखें ↗</a>'
        f'<p><a href="{esc(urls["flipkart"])}" rel="sponsored nofollow">Flipkart</a> · '
        f'<a href="{esc(urls["croma"])}" rel="sponsored nofollow">Croma</a> · '
        f'<a href="{esc(model_route(row))}">पूरी specs</a></p></article>'
    )


def latest_check():
    from python.tv_50_live_page import SPEC_OVERRIDES
    day = max(o["checked"] for o in SPEC_OVERRIDES)
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    return f"{int(day[8:])} {months[int(day[5:7]) - 1]} {day[:4]}"


def publish_sizes(destination, rows):
    for size, (intro, question, answer) in SIZE_GUIDES.items():
        path = f"/tvs/{size}-inch/"
        title = f"{size} इंच Smart TV India · मॉडल और खरीद गाइड"
        matches = [row for row in rows if int(row["size"]) == size]
        description = f"{len(matches)} source-linked {size} इंच TVs: panel, refresh rate, HDR, OS और sound compare करें। {intro}"
        schema = {"@context": "https://schema.org", "@graph": [
            {"@type": "ItemList", "numberOfItems": len(matches), "itemListElement": [
                {"@type": "ListItem", "position": index, "url": SITE + model_route(row), "name": f'{row["brand"]} {row["model"]}'}
                for index, row in enumerate(matches, 1)
            ]},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": answer}}
            ]},
        ]}
        others = " · ".join(f'<a href="/tvs/{other}-inch/">{other} इंच</a>' for other in SIZE_GUIDES if other != size)
        target = destination / path.strip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(head(title, description, path, schema, noindex=len(matches) < 3) +
            f'<body><main class="tv-shell"><nav><a href="/">Coupon World</a> · <a href="/tvs/">सभी TVs compare करें</a></nav>'
            f'<h1>{esc(title)}</h1><p class="byline">TV catalogue में सबसे नई निर्माता-स्रोत जाँच: {esc(latest_check())}</p><p>{esc(intro)} नीचे {len(matches)} मॉडल हैं; हर spec manufacturer या retailer source से लिया गया है, जो field पक्का नहीं है वह नहीं दिखाया गया।</p>'
            f'<p><a href="/tvs/tv-size-calculator/">कमरे का आकार जाँचें</a> · <a href="/tvs/?distance={next(d for d, lo, hi in DISTANCES if lo <= size <= (hi or 999))}">Picker में यह size खोलें</a></p>'
            f'<h2>{size} इंच स्क्रीन कितनी बड़ी होती है</h2><p>16:9 की {size} इंच स्क्रीन लगभग {screen_cm(size)[0]} सेमी चौड़ी और {screen_cm(size)[1]} सेमी ऊँची होती है (frame और stand अलग)। दीवार पर दोनों तरफ़ कम से कम 15 सेमी और ऊपर 20 सेमी जगह छोड़ें।</p>'
            f'<h2>{size} इंच TV खरीदने से पहले क्या देखें</h2><ul>{"".join(f"<li>{esc(item)}</li>" for item in SIZE_CHECKS[size])}</ul>'
            f'<h2>{size} इंच के मॉडल</h2><div class="tv-grid">{"".join(size_card(row) for row in matches)}</div>'
            '<p><small>Affiliate links — खरीदने पर हमें commission मिल सकता है, आपके लिए कीमत वही। Prices तभी दिखाए जाएँगे जब तारीख और retailer source दर्ज हों।</small></p>'
            f'<h2>अक्सर पूछा जाने वाला सवाल</h2><h3>{esc(question)}</h3><p>{esc(answer)}</p>'
            f'<nav aria-label="दूसरे साइज">दूसरे साइज: {others}</nav>'
            '<footer><p>Coupon World affiliate programmes में participate करता है, including Amazon Associates. As an Amazon Associate I earn from qualifying purchases.</p></footer>'
            '</main></body></html>', encoding="utf-8")

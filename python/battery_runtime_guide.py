"""Bespoke English + Hindi page for /seo/battery-mah-vs-real-runtime.html.

Replaces the generic guide template for this one topic with a page built on
saved, source-linked data: independent lab runtimes (Notebookcheck Wi-Fi
v1.3) joined with each maker's listed battery capacity. Estimates are shown
as ranges and every assumption is labelled. No prices, rankings or winners.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import urlencode

from python.page_feedback import markup as feedback_markup
from python.phone_guides import budget_examples

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://coupon-world.in"
SLUG = "battery-mah-vs-real-runtime"
EN_PATH = f"/seo/{SLUG}.html"
HI_PATH = f"/hi/seo/{SLUG}.html"
UPDATED = "2026-12-13"
VOLT = 3.87  # assumed nominal cell voltage, stated on the page

# The Poco X7 Pro lab unit was the global 6000 mAh version (India: 6550).
TESTED_MAH = {"poco|x7 pro": 6000}

NAMES = {
    "samsung|galaxy a36 5g": "Samsung Galaxy A36 5G",
    "samsung|galaxy a56 5g": "Samsung Galaxy A56 5G",
    "google|pixel 9a": "Google Pixel 9a",
    "nothing|phone 3a": "Nothing Phone (3a)",
    "oneplus|nord 4": "OnePlus Nord 4",
    "poco|x7 pro": "POCO X7 Pro",
}

# Average-draw ranges for the estimator (watts). Browsing is derived from the
# six lab results below; the rest are labelled planning assumptions.
MODES = [
    ("browse", "Wi-Fi web browsing (like the lab test)", "Wi-Fi पर वेब ब्राउज़िंग (लैब टेस्ट जैसा)", None, True),
    ("video", "Video streaming", "वीडियो स्ट्रीमिंग", (1.0, 1.8), False),
    ("nav", "Maps navigation on mobile data", "मोबाइल डेटा पर मैप नेविगेशन", (1.5, 3.0), False),
    ("game", "Heavy 3D gaming", "भारी 3D गेमिंग", (3.0, 6.0), False),
]


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def T(lang: str, en: str, hi: str) -> str:
    return hi if lang == "hi" else en


def minutes(text: str) -> int:
    h, m = text.replace("m", "").split("h")
    return int(h) * 60 + int(m)


def hm(total: int, lang: str) -> str:
    return T(lang, f"{total // 60}h {total % 60:02d}m", f"{total // 60} घं {total % 60:02d} मि")


def lab_rows(destination: Path) -> tuple[list[dict], str]:
    ledger = json.loads((ROOT / "data/mobile_independent_test_evidence.json").read_text(encoding="utf-8"))
    catalogue = json.loads((destination / "data/mobile_research_catalogue.json").read_text(encoding="utf-8"))
    cards = {c["model_key"]: c for c in catalogue["model_cards"]}
    from python.phone_research_pages import slug_for
    rows = []
    for model in ledger["models"]:
        key = model["model_key"]
        test = next(m for m in model["metrics"] if m["category"] == "battery")
        card = cards[key]
        spec = card["specifications"]
        listed = spec["battery_mah_typical"]
        tested = TESTED_MAH.get(key, listed["value"])
        mins = minutes(test["value"])
        slug = slug_for(card)
        rows.append({
            "key": key, "name": NAMES[key], "mah": int(tested), "listed": int(listed["value"]),
            "mah_src": listed["source_url"], "chip": spec.get("chipset", {}).get("value", ""),
            "display": spec.get("display_inches", {}).get("value", ""),
            "minutes": mins, "per1000": round(mins / (tested / 1000)),
            "watts": round(tested * VOLT / 1000 / (mins / 60), 2),
            "test_url": test["source_url"], "unit": test["tested_unit"], "checked": test["checked_at"],
            "page": slug if (destination / "phones" / slug / "index.html").is_file() else None,
        })
    rows.sort(key=lambda r: -r["minutes"])
    return rows, ledger["checked_at"]


def big_batteries(destination: Path) -> list[dict]:
    from python.phone_research_pages import eligible, model_title, slug_for
    catalogue = json.loads((destination / "data/mobile_research_catalogue.json").read_text(encoding="utf-8"))
    out = []
    for card in catalogue["model_cards"]:
        spec = card["specifications"]
        mah = spec.get("battery_mah_typical", {}).get("value")
        slug = slug_for(card)
        if not (isinstance(mah, (int, float)) and mah >= 6000 and eligible(card)):
            continue
        if not (destination / "phones" / slug / "index.html").is_file():
            continue
        out.append({"name": model_title(card), "mah": int(mah), "slug": slug,
                    "watt": spec.get("wired_charging_max_w", {}).get("value"),
                    "src": spec["battery_mah_typical"].get("source_url", "")})
    out.sort(key=lambda r: (-r["mah"], r["name"].casefold()))
    return out[:12]


STYLE = """<style>
.bat-hero{display:grid;grid-template-columns:1.1fr .9fr;gap:26px;align-items:center}
.bat-stat{background:#173d2f;color:#eef6ea;border-radius:18px;padding:24px 26px}
.bat-stat b{display:block;font-size:2.4rem;letter-spacing:-.04em;line-height:1.1;color:#ffd66b}
.bat-stat p{color:#cfe0c8;margin:8px 0 0;font-size:.86rem}
.bat-chart{background:#fff;border:1px solid #d9e3d1;border-radius:16px;padding:20px 22px;margin-top:22px}
.bat-bar{display:grid;grid-template-columns:150px 1fr 74px;gap:10px;align-items:center;font-size:.8rem;margin:9px 0}
.bat-bar i{display:block;height:18px;border-radius:9px;background:linear-gradient(90deg,#2f7a55,#7cc58f)}
.bat-bar span{color:#4b6450}.bat-bar strong{text-align:right}
.bat-bar em{font-style:normal;color:#7a8d76;font-size:.72rem;display:block}
.bat-table{width:100%;min-width:680px;border-collapse:collapse;font-size:.8rem;background:#fff;border-radius:12px;overflow:hidden}
.bat-table th,.bat-table td{padding:10px 9px;border-bottom:1px solid #e2e9db;text-align:left;vertical-align:top}
.bat-table th{background:#edf2e6;font-size:.72rem;letter-spacing:.03em}
.bat-wrap{overflow-x:auto;border:1px solid #d9e3d1;border-radius:12px}
.bat-formula{font-family:ui-monospace,Consolas,monospace;background:#fff;border:1px dashed #9db58f;border-radius:12px;padding:14px 16px;font-size:.88rem;color:#1f4a35}
.bat-calc{background:#fff;border:2px solid #2f7a55;border-radius:18px;padding:22px}
.bat-calc label{display:block;font-size:.8rem;font-weight:650;margin:10px 0 4px}
.bat-calc input,.bat-calc select{width:100%;padding:11px;border:1px solid #b9cbb0;border-radius:10px;font-size:1rem;background:#fbfcf8}
.bat-out{margin-top:16px;background:#173d2f;color:#fff;border-radius:14px;padding:16px 18px}
.bat-out b{font-size:1.7rem;color:#ffd66b}.bat-out small{display:block;color:#cfe0c8;margin-top:6px;line-height:1.6}
.bat-reasons{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;padding:0;list-style:none}
.bat-reasons li{background:#fff;border:1px solid #d9e3d1;border-radius:14px;padding:16px 18px;font-size:.86rem;color:#50664f}
.bat-reasons strong{display:block;color:#193e32;font-size:.95rem;margin-bottom:4px}
.bat-check{padding-left:0;list-style:none}.bat-check li{padding:8px 0 8px 32px;position:relative;border-bottom:1px solid #e2e9db;font-size:.9rem}
.bat-check li:before{content:"✓";position:absolute;left:4px;top:7px;color:#2f7a55;font-weight:800}
.bat-big{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;padding:0;list-style:none}
.bat-big li{background:#fff;border:1px solid #d9e3d1;border-radius:13px;padding:14px}
.bat-big b{display:block;font-size:1.25rem;color:#2f7a55}.bat-big a{font-weight:650;text-decoration:none}
.bat-big small{display:block;color:#6c7c67;font-size:.72rem;margin-top:4px}
.bat-faq details{background:#fff;border:1px solid #d9e3d1;border-radius:12px;padding:12px 16px;margin:10px 0}
.bat-faq summary{cursor:pointer;font-weight:650}
.bat-src{font-size:.75rem;color:#6c7c67}
@media(max-width:760px){.bat-hero,.bat-reasons,.bat-big{grid-template-columns:1fr}.bat-bar{grid-template-columns:112px 1fr 64px}}
</style>"""


def calculator(rows: list[dict], lang: str) -> str:
    lo = min(r["watts"] for r in rows)
    hi = max(r["watts"] for r in rows)
    opts = []
    for key, en, hin, rng, derived in MODES:
        a, b = (lo, hi) if derived else rng
        tag = T(lang, "derived from the lab table above", "ऊपर की लैब तालिका से निकाला गया") if derived else T(lang, "rough planning assumption", "मोटा अनुमान, मापा हुआ नहीं")
        opts.append(f'<option value="{key}" data-lo="{a}" data-hi="{b}" data-tag="{esc(tag)}">{esc(T(lang, en, hin))}</option>')
    hours = T(lang, "h", "घंटे")
    return f'''<section class="bat-calc" id="estimator"><h2>{T(lang, "Estimate your own runtime", "अपनी बैटरी लाइफ का अनुमान लगाएँ")}</h2>
<p>{T(lang, "Enter the battery capacity and pick how you will use the phone. You get a range, not a single number, because the same capacity behaves differently on different phones.", "बैटरी क्षमता डालें और फोन के इस्तेमाल का तरीका चुनें। नतीजा एक रेंज के रूप में मिलेगा, एक पक्की संख्या नहीं, क्योंकि एक जैसी क्षमता अलग-अलग फोन में अलग चलती है।")}</p>
<label for="batMah">{T(lang, "Battery capacity (mAh)", "बैटरी क्षमता (mAh)")}</label><input id="batMah" type="number" inputmode="numeric" min="1000" max="20000" step="100" value="5000">
<label for="batMode">{T(lang, "Main use", "मुख्य इस्तेमाल")}</label><select id="batMode">{"".join(opts)}</select>
<div class="bat-out" aria-live="polite"><b id="batHours">—</b> <span>{T(lang, "of continuous use, full charge to empty", "लगातार इस्तेमाल, पूरी चार्ज से खाली होने तक")}</span><small id="batNote"></small></div>
<p class="bat-src">{T(lang, f"Method: capacity × {VOLT} V ÷ 1000 = energy in Wh; energy ÷ average power draw = hours. {VOLT} V is an assumed typical cell voltage. Real results also depend on brightness, signal, software and battery age.", f"तरीका: क्षमता × {VOLT} V ÷ 1000 = ऊर्जा (Wh); ऊर्जा ÷ औसत बिजली खपत (W) = घंटे। {VOLT} V एक सामान्य मानी गई सेल वोल्टेज है। असली नतीजा ब्राइटनेस, नेटवर्क सिग्नल, सॉफ़्टवेयर और बैटरी की उम्र पर भी निर्भर करता है।")}</p></section>
<script>(function(){{var m=document.getElementById("batMah"),s=document.getElementById("batMode"),o=document.getElementById("batHours"),n=document.getElementById("batNote");
function f(x){{var h=Math.floor(x),mi=Math.round((x-h)*60);if(mi==60){{h++;mi=0}}return h+"{"h" if lang=="en" else " घं"} "+(mi<10?"0":"")+mi+"{"m" if lang=="en" else " मि"}"}}
function u(){{var mah=parseFloat(m.value),opt=s.options[s.selectedIndex];if(!(mah>=500&&mah<=30000)){{o.textContent="—";n.textContent="{T(lang, "Enter a capacity between 500 and 30,000 mAh.", "500 से 30,000 mAh के बीच क्षमता डालें।")}";return}}
var wh=mah*{VOLT}/1000,lo=parseFloat(opt.dataset.lo),hi=parseFloat(opt.dataset.hi);o.textContent=f(wh/hi)+" – "+f(wh/lo);
n.textContent="≈ "+wh.toFixed(1)+" Wh · "+lo+"–"+hi+" W "+"{T(lang, "average draw", "औसत खपत")} ("+opt.dataset.tag+")"}}
m.addEventListener("input",u);s.addEventListener("change",u);u()}})();</script>'''


def body(destination: Path, lang: str, guide: dict) -> tuple[str, list[tuple[str, str]]]:
    rows, checked = lab_rows(destination)
    five = [r for r in rows if 5000 <= r["mah"] <= 5100]
    lo5, hi5 = min(five, key=lambda r: r["minutes"]), max(five, key=lambda r: r["minutes"])
    a36 = next(r for r in rows if r["key"] == "samsung|galaxy a36 5g")
    a56 = next(r for r in rows if r["key"] == "samsung|galaxy a56 5g")
    poco = next(r for r in rows if r["key"] == "poco|x7 pro")
    pixel = next(r for r in rows if r["key"] == "google|pixel 9a")
    gap = a56["minutes"] - a36["minutes"]
    pre = "/hi" if lang == "hi" else ""
    maxm = max(r["minutes"] for r in rows)

    bars = "".join(
        f'<div class="bat-bar"><span>{esc(r["name"])} <em>({r["mah"]:,} mAh)</em></span>'
        f'<i style="width:{round(100 * r["minutes"] / maxm)}%" aria-hidden="true"></i><strong>{hm(r["minutes"], lang)}</strong></div>'
        for r in rows)

    def name_cell(r):
        if r["page"]:
            return f'<a href="{pre}/phones/{r["page"]}/">{esc(r["name"])}</a>'
        return esc(r["name"])

    trs = "".join(
        f'<tr><td>{name_cell(r)}</td><td>{r["mah"]:,} mAh'
        + (T(lang, f'<br><small>India model: {r["listed"]:,} mAh</small>', f'<br><small>भारतीय मॉडल: {r["listed"]:,} mAh</small>') if r["listed"] != r["mah"] else "")
        + f'</td><td>{esc(r["chip"])}</td><td>{esc(r["display"])}″</td><td><strong>{hm(r["minutes"], lang)}</strong></td>'
        f'<td>{r["per1000"]} {T(lang, "min", "मि")}</td>'
        f'<td><a href="{esc(r["test_url"])}" rel="noopener noreferrer" target="_blank">Notebookcheck</a> · <a href="{esc(r["mah_src"])}" rel="noopener noreferrer" target="_blank">{T(lang, "maker spec", "कंपनी स्पेक")}</a><br><small>{esc(r["unit"])}</small></td></tr>'
        for r in rows)

    reasons = [
        (T(lang, "The chip", "प्रोसेसर (चिप)"),
         T(lang, "A newer, more efficient processor does the same work with less power. The two 5,000 mAh Samsung phones above use different processors, which is a likely part of their gap.",
           "नया और कुशल प्रोसेसर वही काम कम बिजली में करता है। ऊपर के दो 5,000 mAh Samsung फोन में अलग-अलग प्रोसेसर हैं, जो उनके अंतर की एक संभावित वजह है।")),
        (T(lang, "The screen", "स्क्रीन"),
         T(lang, "Display size, brightness and refresh rate change the draw. Running a 120 Hz screen at high brightness outdoors costs more than indoor reading at 60 Hz.",
           "स्क्रीन का आकार, ब्राइटनेस और रिफ्रेश रेट खपत बदलते हैं। धूप में तेज़ ब्राइटनेस पर 120 Hz स्क्रीन, घर के अंदर 60 Hz पर पढ़ने से ज़्यादा बैटरी खाती है।")),
        (T(lang, "Network and signal", "नेटवर्क और सिग्नल"),
         T(lang, "A weak signal makes the modem work harder. Lab tests use stable Wi-Fi, so a day on patchy mobile data can end sooner than a review suggests.",
           "कमज़ोर सिग्नल में मॉडेम ज़्यादा मेहनत करता है। लैब टेस्ट स्थिर Wi-Fi पर होता है, इसलिए कमज़ोर मोबाइल नेटवर्क वाले दिन बैटरी रिव्यू के आँकड़े से जल्दी खत्म हो सकती है।")),
        (T(lang, "Software tuning", "सॉफ़्टवेयर ट्यूनिंग"),
         T(lang, "Background-app rules, updates and the maker's power management all matter. A software update can change runtime after a review is published.",
           "बैकग्राउंड ऐप के नियम, अपडेट और कंपनी का पावर मैनेजमेंट—सब असर डालते हैं। रिव्यू छपने के बाद कोई अपडेट भी बैटरी लाइफ बदल सकता है।")),
        (T(lang, "Battery age", "बैटरी की उम्र"),
         T(lang, "Every lithium-ion battery loses capacity with charge cycles and heat. A two-year-old phone will not match its first-month runtime.",
           "हर लिथियम-आयन बैटरी चार्ज साइकिल और गर्मी के साथ क्षमता खोती है। दो साल पुराना फोन पहले महीने जितना नहीं चलेगा।")),
        (T(lang, "Typical vs rated capacity", "Typical बनाम Rated क्षमता"),
         T(lang, "Makers usually advertise the typical capacity. The rated (minimum) capacity is slightly lower. Compare the same kind of figure across phones.",
           "कंपनियाँ आमतौर पर typical क्षमता बताती हैं। Rated (न्यूनतम) क्षमता थोड़ी कम होती है। तुलना करते समय सभी फोन का एक ही तरह का आँकड़ा देखें।")),
    ]
    reasons_html = "".join(f"<li><strong>{esc(a)}:</strong> {esc(b)}</li>" for a, b in reasons)

    checks = [
        T(lang, "Note the exact India model and its listed battery capacity (typical or rated).", "सटीक भारतीय मॉडल और उसकी बताई गई बैटरी क्षमता (typical या rated) नोट करें।"),
        T(lang, "Look for an independent runtime test and read which test it was (browsing, video, gaming).", "स्वतंत्र रनटाइम टेस्ट खोजें और देखें कि टेस्ट किस काम का था (ब्राउज़िंग, वीडियो, गेमिंग)।"),
        T(lang, "Check that the tested unit has the same battery as the India model; some global units differ.", "जाँचें कि टेस्ट किए गए फोन की बैटरी भारतीय मॉडल जैसी ही है; कुछ ग्लोबल मॉडल अलग होते हैं।"),
        T(lang, "Compare the processor generation, not only the battery number.", "सिर्फ बैटरी का नंबर नहीं, प्रोसेसर की पीढ़ी भी मिलाएँ।"),
        T(lang, "Confirm the charging watts and whether a charger is in the box.", "चार्जिंग वॉट और बॉक्स में चार्जर है या नहीं, यह पक्का करें।"),
        T(lang, "Plan for your longest day away from a charger, with a margin for battery ageing.", "चार्जर से दूर अपने सबसे लंबे दिन के हिसाब से सोचें, बैटरी पुरानी होने की गुंजाइश रखकर।"),
    ]
    checks_html = "".join(f"<li>{esc(c)}</li>" for c in checks)

    big = big_batteries(destination)
    big_html = "".join(
        f'<li><b>{r["mah"]:,} mAh</b><a href="{pre}/phones/{r["slug"]}/">{esc(r["name"])}</a>'
        f'<small>{(T(lang, "Up to ", "अधिकतम ") + str(r["watt"]) + " W " + T(lang, "wired charging", "वायर्ड चार्जिंग")) if r["watt"] else T(lang, "Charging watts not listed", "चार्जिंग वॉट दर्ज नहीं")}'
        f' · <a href="{esc(r["src"])}" rel="noopener noreferrer" target="_blank">{T(lang, "source", "स्रोत")}</a></small></li>'
        for r in big)

    faqs = [
        (T(lang, "Is 5000 mAh enough for a full day?", "क्या 5000 mAh पूरे दिन के लिए काफ़ी है?"),
         T(lang, f"For most people's mixed use, usually yes, but it depends on the phone. In the same Wi-Fi browsing test, 5,000–5,100 mAh phones lasted between {hm(lo5['minutes'], lang)} and {hm(hi5['minutes'], lang)}. Heavy gaming, navigation or a weak signal shorten that a lot.",
           f"ज़्यादातर लोगों के मिले-जुले इस्तेमाल के लिए आमतौर पर हाँ, लेकिन यह फोन पर निर्भर है। एक ही Wi-Fi ब्राउज़िंग टेस्ट में 5,000–5,100 mAh वाले फोन {hm(lo5['minutes'], lang)} से {hm(hi5['minutes'], lang)} तक चले। भारी गेमिंग, नेविगेशन या कमज़ोर सिग्नल इसे काफ़ी घटा देते हैं।")),
        (T(lang, "Does a 6000 mAh phone always last longer than a 5000 mAh phone?", "क्या 6000 mAh वाला फोन हमेशा 5000 mAh वाले से ज़्यादा चलता है?"),
         T(lang, f"No. In the table above, the {poco['name']} test unit ({poco['mah']:,} mAh) ran {hm(poco['minutes'], lang)}, while the {pixel['name']} ({pixel['mah']:,} mAh) ran {hm(pixel['minutes'], lang)} in the same test.",
           f"नहीं। ऊपर की तालिका में {poco['name']} का टेस्ट यूनिट ({poco['mah']:,} mAh) {hm(poco['minutes'], lang)} चला, जबकि {pixel['name']} ({pixel['mah']:,} mAh) उसी टेस्ट में {hm(pixel['minutes'], lang)} चला।")),
        (T(lang, "How do I convert mAh to hours?", "mAh को घंटों में कैसे बदलें?"),
         T(lang, f"Multiply mAh by the cell voltage (about {VOLT} V) and divide by 1,000 to get watt-hours. Divide that by the phone's average power draw in watts. Because the draw changes with use, the answer is a range. The estimator above does this for you.",
           f"mAh को सेल वोल्टेज (लगभग {VOLT} V) से गुणा करके 1,000 से भाग दें, वॉट-घंटे (Wh) मिलेंगे। इसे फोन की औसत बिजली खपत (वॉट) से भाग दें। खपत इस्तेमाल के साथ बदलती है, इसलिए जवाब एक रेंज होता है। ऊपर का कैलकुलेटर यही करता है।")),
        (T(lang, "Do 120 Hz screens and 5G drain the battery?", "क्या 120 Hz स्क्रीन और 5G बैटरी ज़्यादा खाते हैं?"),
         T(lang, "They can. A higher refresh rate and a modem working in a weak signal both use more power. Many phones lower the refresh rate automatically on static content; check the setting on your phone.",
           "हाँ, ऐसा हो सकता है। ज़्यादा रिफ्रेश रेट और कमज़ोर सिग्नल में काम करता मॉडेम, दोनों ज़्यादा बिजली लेते हैं। कई फोन स्थिर स्क्रीन पर रिफ्रेश रेट अपने-आप घटा देते हैं; अपने फोन की सेटिंग देखें।")),
        (T(lang, "Should I charge to 100% every night?", "क्या हर रात 100% तक चार्ज करना चाहिए?"),
         T(lang, "Heat and long periods at full charge speed up battery wear. If your phone offers a charge limit or adaptive charging option, using it can help the battery age more slowly. Follow your phone maker's guidance.",
           "गर्मी और लंबे समय तक 100% पर रहना बैटरी को जल्दी घिसते हैं। अगर फोन में चार्ज लिमिट या adaptive charging का विकल्प है, तो उसे चालू करने से बैटरी धीरे पुरानी होती है। अपनी फोन कंपनी की सलाह मानें।")),
    ]
    faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)

    query = "/?" + urlencode({"q": guide["query"]}) + "#mobileResearchSearch"
    amazon = "https://www.amazon.in/s?" + urlencode({"k": "6000mAh battery phone", "tag": "guru07cc-21"})
    other = T(lang, f'<a href="{HI_PATH}" lang="hi">हिंदी में पढ़ें</a>', f'<a href="{EN_PATH}" lang="en">Read in English</a>')
    checked_h = "4 Nov 2026" if checked == "2026-11-04" else checked
    updated_h = T(lang, "13 Dec 2026", "13 दिसंबर 2026")

    html_ = f'''{STYLE}<nav class="crumbs" aria-label="Breadcrumb"><a href="/">{T(lang, "Home", "होम")}</a> / <a href="{T(lang, "/guides/phone-budget-guides/", "/hi/guides/phone-budget-guides/")}">{T(lang, "Phone guides", "मोबाइल गाइड")}</a> / {T(lang, "Battery", "बैटरी")}</nav>
<article style="max-width:860px"><div class="eyebrow">{T(lang, "BATTERY GUIDE · WITH LAB DATA", "हिंदी बैटरी गाइड · लैब डेटा के साथ")}</div>
<h1>{T(lang, "5000 mAh = how many hours? Why mAh alone can't tell you battery life", "5000 mAh बैटरी कितने घंटे चलेगी? सिर्फ mAh से बैटरी लाइफ क्यों पता नहीं चलती")}</h1>
<div class="bat-hero"><p class="lead">{T(lang, f"mAh tells you how big the fuel tank is, not how far the phone goes on it. Two Samsung phones with the same 5,000 mAh battery were {hm(gap, lang)} apart in the same lab test. Here is the data, the reasons, and a simple way to estimate your own runtime.", f"mAh बताता है कि टंकी कितनी बड़ी है, यह नहीं कि फोन उसमें कितना चलेगा। एक जैसी 5,000 mAh बैटरी वाले दो Samsung फोन एक ही लैब टेस्ट में {hm(gap, lang)} के अंतर पर रहे। यहाँ डेटा, उसकी वजहें और अपनी बैटरी लाइफ का अनुमान लगाने का आसान तरीका है।")}</p>
<div class="bat-stat"><b>{hm(lo5["minutes"], lang)} → {hm(hi5["minutes"], lang)}</b><p>{T(lang, "Range for 5,000–5,100 mAh phones in the same Notebookcheck Wi-Fi browsing test", "एक ही Notebookcheck Wi-Fi ब्राउज़िंग टेस्ट में 5,000–5,100 mAh वाले फोन की रेंज")}</p></div></div>
<p class="byline">{T(lang, "By Coupon World editorial research", "Coupon World संपादकीय शोध")} · {T(lang, "Updated", "अपडेट")} <time datetime="{UPDATED}">{updated_h}</time> · {other}</p>
<section class="quick-answer" aria-label="{T(lang, "Quick answer", "सीधा जवाब")}"><h2>{T(lang, "Does a bigger mAh number mean longer battery life?", "क्या ज़्यादा mAh का मतलब ज़्यादा बैटरी लाइफ है?")}</h2>
<p>{T(lang, "Not on its own. A bigger battery helps only when the rest of the phone is equally efficient. The processor, screen, software and signal decide how fast that capacity is used. Compare an independent runtime test of the same model alongside the mAh figure.", "अकेले नहीं। बड़ी बैटरी तभी फ़ायदा देती है जब फोन का बाकी हिस्सा भी उतना ही कुशल हो। प्रोसेसर, स्क्रीन, सॉफ़्टवेयर और सिग्नल तय करते हैं कि क्षमता कितनी तेज़ी से खर्च होगी। mAh के साथ उसी मॉडल का स्वतंत्र रनटाइम टेस्ट भी देखें।")}</p></section>

<section id="lab-data"><h2>{T(lang, "Same test, very different hours", "एक ही टेस्ट, घंटों में बड़ा फ़र्क")}</h2>
<p>{T(lang, "All six phones below ran the same Notebookcheck Wi-Fi v1.3 browsing test, which loads web pages on a loop until the battery is empty. Because the test is the same, the differences come from the phones themselves.", "नीचे के सभी छह फोन एक ही Notebookcheck Wi-Fi v1.3 ब्राउज़िंग टेस्ट से गुज़रे, जिसमें बैटरी खत्म होने तक वेब पेज बार-बार खुलते रहते हैं। टेस्ट एक ही है, इसलिए फ़र्क फोन की वजह से है।")}</p>
<div class="bat-chart" role="img" aria-label="{T(lang, "Bar chart of Wi-Fi browsing runtime for six phones", "छह फोन के Wi-Fi ब्राउज़िंग रनटाइम का बार चार्ट")}">{bars}</div>
<p><strong>{T(lang, "What stands out:", "ध्यान देने वाली बात:")}</strong> {T(lang, f"{a56['name']} and {a36['name']} both list 5,000 mAh, yet the A56 lasted {hm(gap, lang)} longer. The {poco['name']} test unit had the biggest battery here ({poco['mah']:,} mAh) but did not top the list.", f"{a56['name']} और {a36['name']} दोनों में 5,000 mAh है, फिर भी A56 {hm(gap, lang)} ज़्यादा चला। {poco['name']} के टेस्ट यूनिट में यहाँ सबसे बड़ी बैटरी ({poco['mah']:,} mAh) थी, फिर भी वह सबसे ऊपर नहीं रहा।")}</p>
<div class="bat-wrap"><table class="bat-table"><thead><tr><th>{T(lang, "Phone", "फोन")}</th><th>{T(lang, "Battery (tested unit)", "बैटरी (टेस्ट यूनिट)")}</th><th>{T(lang, "Processor", "प्रोसेसर")}</th><th>{T(lang, "Screen", "स्क्रीन")}</th><th>{T(lang, "Wi-Fi runtime", "Wi-Fi रनटाइम")}</th><th>{T(lang, "Per 1,000 mAh", "हर 1,000 mAh पर")}</th><th>{T(lang, "Sources", "स्रोत")}</th></tr></thead><tbody>{trs}</tbody></table></div>
<p class="bat-src">{T(lang, f"Runtimes are Notebookcheck's published results for the review unit shown; we checked them on {checked_h}. Battery capacity is the maker's listed typical figure. Review units were mostly European models; the India variant, firmware and settings may differ, so treat these as a comparison of efficiency, not a promise for your phone. “Per 1,000 mAh” is our own division of runtime by capacity.", f"रनटाइम Notebookcheck के प्रकाशित नतीजे हैं, दिखाए गए रिव्यू यूनिट के लिए; हमने इन्हें {checked_h} को जाँचा। बैटरी क्षमता कंपनी द्वारा बताई typical क्षमता है। ज़्यादातर रिव्यू यूनिट यूरोपीय मॉडल थे; भारतीय वेरिएंट, फ़र्मवेयर और सेटिंग अलग हो सकती है, इसलिए इसे दक्षता की तुलना समझें, आपके फोन की गारंटी नहीं। “हर 1,000 mAh पर” हमारी अपनी गणना है (रनटाइम ÷ क्षमता)।")}</p></section>

<section id="formula"><h2>{T(lang, "How mAh turns into hours", "mAh घंटों में कैसे बदलता है")}</h2>
<p>{T(lang, "mAh measures charge. To know how long it lasts you need energy and the rate the phone spends it.", "mAh चार्ज की मात्रा है। यह कितना चलेगा, यह जानने के लिए ऊर्जा और फोन की खर्च करने की रफ़्तार चाहिए।")}</p>
<p class="bat-formula">{T(lang, "Energy (Wh) = mAh × voltage ÷ 1000", "ऊर्जा (Wh) = mAh × वोल्टेज ÷ 1000")}<br>{T(lang, "Hours = Energy (Wh) ÷ average power draw (W)", "घंटे = ऊर्जा (Wh) ÷ औसत बिजली खपत (W)")}<br><br>{T(lang, f"Example: 5,000 mAh × {VOLT} V ÷ 1000 ≈ {5000 * VOLT / 1000:.1f} Wh. At 1 W average draw that is about {5000 * VOLT / 1000:.0f} hours; at 2 W, about {5000 * VOLT / 2000:.0f} hours.", f"उदाहरण: 5,000 mAh × {VOLT} V ÷ 1000 ≈ {5000 * VOLT / 1000:.1f} Wh। 1 W औसत खपत पर लगभग {5000 * VOLT / 1000:.0f} घंटे; 2 W पर लगभग {5000 * VOLT / 2000:.0f} घंटे।")}</p>
<p>{T(lang, f"Working backwards from the lab table, these six phones averaged roughly {min(r['watts'] for r in rows)}–{max(r['watts'] for r in rows)} W while browsing on Wi-Fi (using an assumed {VOLT} V). That difference in draw is exactly why their hours differ.", f"लैब तालिका से उल्टा हिसाब लगाएँ तो ये छह फोन Wi-Fi ब्राउज़िंग में लगभग {min(r['watts'] for r in rows)}–{max(r['watts'] for r in rows)} W औसत खर्च कर रहे थे ({VOLT} V मानकर)। खपत का यही अंतर घंटों के अंतर की असली वजह है।")}</p></section>

{calculator(rows, lang)}

<section id="why"><h2>{T(lang, "Six reasons the same mAh lasts different hours", "एक जैसी mAh अलग-अलग घंटे क्यों चलती है: छह वजहें")}</h2><ul class="bat-reasons">{reasons_html}</ul></section>

<section id="checklist"><h2>{T(lang, "Battery checklist before you buy", "खरीदने से पहले बैटरी चेकलिस्ट")}</h2><ul class="bat-check">{checks_html}</ul>
<p>{T(lang, 'Related: <a href="/seo/phone-charging-watts-vs-time.html">charging watts vs real charging time</a> · <a href="/seo/battery-phone-buying-guide.html">battery phone buying guide</a>', 'संबंधित: <a href="/hi/seo/phone-charging-watts-vs-time.html">चार्जिंग वॉट बनाम असली चार्जिंग समय</a> · <a href="/hi/seo/battery-phone-buying-guide.html">बैटरी फोन खरीद गाइड</a>')}</p></section>

<section id="big-battery"><h2>{T(lang, "Phones with 6,000 mAh or more in our research", "हमारे शोध में 6,000 mAh या उससे ज़्यादा बैटरी वाले फोन")}</h2>
<p>{T(lang, "Sorted by listed battery capacity only. This is not a ranking of real battery life; check each phone's page and sources.", "सिर्फ बताई गई बैटरी क्षमता के क्रम में। यह असली बैटरी लाइफ की रैंकिंग नहीं है; हर फोन का पेज और स्रोत देखें।")}</p>
<ul class="bat-big">{big_html}</ul></section>

<section class="bat-faq" id="faq"><h2>{T(lang, "Common questions", "आम सवाल")}</h2>{faq_html}</section>

{budget_examples(destination, guide, hindi=(lang == "hi"))}
<section class="action"><h2>{T(lang, "Find a phone with the battery you need", "अपनी ज़रूरत की बैटरी वाला फोन खोजें")}</h2><p>{T(lang, "Open the research tool with “battery phone”, add your budget, and compare up to three phones with their sources.", "रिसर्च टूल में “battery phone” खोलें, अपना बजट जोड़ें और स्रोतों के साथ तीन फोन तक की तुलना करें।")}</p>
<a class="button" href="{esc(query)}">{T(lang, "Search battery phones ↗", "बैटरी फोन खोजें ↗")}</a> <a class="button" href="/compare/">{T(lang, "Compare phones ↗", "फोन की तुलना करें ↗")}</a>
<p><a href="{esc(amazon)}" rel="sponsored nofollow noopener noreferrer" target="_blank">{T(lang, "Search 6000 mAh phones on Amazon (affiliate link)", "Amazon पर 6000 mAh फोन खोजें (affiliate लिंक)")}</a> · {T(lang, "Confirm the variant, price and delivery at the retailer.", "वेरिएंट, कीमत और डिलीवरी विक्रेता पर पक्की करें।")}</p></section>
<section><h2>{T(lang, "Sources and method", "स्रोत और तरीका")}</h2><p>{T(lang, "Runtime figures come from Notebookcheck reviews (linked per phone). Battery capacities come from each maker's specification page. Calculations on this page are ours and are labelled. We did not test these phones ourselves.", "रनटाइम आँकड़े Notebookcheck रिव्यू से हैं (हर फोन के साथ लिंक)। बैटरी क्षमता हर कंपनी के स्पेसिफिकेशन पेज से है। इस पेज की गणनाएँ हमारी हैं और उन पर लेबल है। हमने ये फोन खुद टेस्ट नहीं किए।")}</p>
<ul><li><a href="{pre}/seo/phone-research-evidence-method.html">{T(lang, "Coupon World evidence method", "Coupon World की प्रमाण पद्धति")}</a></li><li><a href="{pre}/phones/">{T(lang, "Phone specifications with original sources", "मूल स्रोतों के साथ फोन स्पेसिफिकेशन")}</a></li></ul></section></article>'''
    return html_, faqs


def schema(lang: str, path: str, title: str, desc: str, faqs) -> str:
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": title, "description": desc, "inLanguage": T(lang, "en-IN", "hi-IN"),
         "datePublished": "2026-11-04", "dateModified": UPDATED,
         "author": {"@type": "Organization", "name": "Coupon World editorial research"},
         "publisher": {"@type": "Organization", "name": "Coupon World"}, "mainEntityOfPage": BASE + path},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q,
            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": T(lang, "Home", "होम"), "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": T(lang, "Phone guides", "मोबाइल गाइड"), "item": BASE + T(lang, "/guides/phone-budget-guides/", "/hi/guides/phone-budget-guides/")},
            {"@type": "ListItem", "position": 3, "name": title, "item": BASE + path}]}]}
    return json.dumps(graph, ensure_ascii=False).replace("<", "\\u003c")


def document(lang: str, title: str, desc: str, path: str, content: str, ld: str) -> str:
    hub = T(lang, "/guides/phone-budget-guides/", "/hi/guides/phone-budget-guides/")
    foot = T(lang,
             "<p>As an Amazon Associate I earn from qualifying purchases. Retailer search links do not confirm a current price, stock or delivery.</p>",
             "<p>कुछ विक्रेता खोज लिंक संबद्ध (affiliate) हैं; योग्य खरीद पर हमें कमीशन मिल सकता है। खोज लिंक आज की कीमत, स्टॉक या डिलीवरी की पुष्टि नहीं करते।</p><p>As an Amazon Associate I earn from qualifying purchases.</p>")
    return f'''<!doctype html><html lang="{T(lang, "en-IN", "hi-IN")}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)} | Coupon World</title><meta name="description" content="{esc(desc)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{BASE + path}"><link rel="alternate" hreflang="en-IN" href="{BASE + EN_PATH}"><link rel="alternate" hreflang="hi-IN" href="{BASE + HI_PATH}"><link rel="alternate" hreflang="x-default" href="{BASE + EN_PATH}"><meta property="og:type" content="article"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{BASE + path}"><meta property="og:image" content="{BASE}/assets/coupon-world-og.svg"><meta name="twitter:card" content="summary"><meta name="twitter:title" content="{esc(title)}"><link rel="stylesheet" href="/assets/phone-guides.css?v=20261104"><link rel="stylesheet" href="/assets/page-feedback.css?v=20261112"><script async src="https://www.googletagmanager.com/gtag/js?id=G-921WL91ZGW"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-921WL91ZGW");</script><script defer src="/assets/discovery-analytics.js?v=20261104"></script><script type="application/ld+json">{ld}</script></head><body><a class="skip" href="#content">{T(lang, "Skip to content", "मुख्य सामग्री पर जाएँ")}</a><header><nav aria-label="{T(lang, "Main navigation", "मुख्य नेविगेशन")}"><a class="brand" href="/">CW <span>Coupon World<small>{T(lang, "Find your next phone", "अपना अगला फोन खोजें")}</small></span></a><a href="{hub}">{T(lang, "Phone guides", "मोबाइल गाइड")}</a>{T(lang, f'<a href="{HI_PATH}" lang="hi">हिंदी</a>', f'<a href="{EN_PATH}" lang="en">English</a>')}<a href="/#mobileResearchSearch">{T(lang, "Find a phone ↗", "फोन खोजें ↗")}</a></nav></header><main id="content">{content}{feedback_markup("buying_guide", hindi=lang == "hi")}</main><script defer src="/assets/page-feedback.js?v=20261112"></script><footer><a href="{hub}">{T(lang, "All phone buying guides", "सभी मोबाइल गाइड")}</a>{foot}</footer></body></html>'''


def render(destination: Path) -> list[str]:
    destination = Path(destination)
    guides = json.loads((ROOT / "data/phone-guides.json").read_text(encoding="utf-8"))
    guide = next(p for p in guides["pages"] if p["slug"] == SLUG)
    meta = {
        "en": ("5000 mAh = How Many Hours? Battery mAh vs Real Runtime",
               "Four 5,000–5,100 mAh phones lasted 14h 48m to 21h 13m in the same lab test. See why mAh alone can't predict battery life, with a runtime estimator."),
        "hi": ("5000 mAh बैटरी कितने घंटे चलेगी? mAh बनाम असली बैटरी लाइफ",
               "एक ही लैब टेस्ट में 5,000–5,100 mAh वाले चार फोन 14 घं 48 मि से 21 घं 13 मि तक चले। जानें सिर्फ mAh से बैटरी लाइफ क्यों तय नहीं होती, कैलकुलेटर के साथ।"),
    }
    written = []
    for lang, path in (("en", EN_PATH), ("hi", HI_PATH)):
        content, faqs = body(destination, lang, guide)
        title, desc = meta[lang]
        target = destination / path.lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(document(lang, title, desc, path, content, schema(lang, path, title, desc, faqs)), encoding="utf-8")
        written.append(path)
    # The page was rebuilt: tell crawlers via the sitemap date.
    sitemap = destination / "sitemap.xml"
    if sitemap.is_file():
        text = sitemap.read_text(encoding="utf-8")
        for path in written:
            text = re.sub(r"(<loc>" + re.escape(BASE + path) + r"</loc><lastmod>)[^<]*", r"\g<1>" + UPDATED, text)
        sitemap.write_text(text, encoding="utf-8")
    return written

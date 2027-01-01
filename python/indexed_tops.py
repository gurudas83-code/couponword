"""Answer-first tops for the indexed hub pages that still opened with store prices.

Google has indexed about 25 of our pages (owner's Valid export, 21 Dec 2026).
The budget, 75-inch, battery and A36/A56 pages already answer first. These did
not: both compare pages, the gaming guide, both TV hubs, the earbuds list and
the guides hub. Every figure comes from the saved lab results or the maker
specifications at build time; prices move lower on the page, unchanged.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from python.focus_pages import EVIDENCE, LINK, _block, _file, after_h1, esc, lower_prices, price_heading, retitle
from python.index_focus import _table
from python.phone_fact_pages import rupees

NAMES = {"samsung|galaxy a36 5g": "Samsung Galaxy A36", "samsung|galaxy a56 5g": "Samsung Galaxy A56", "nothing|phone 3a": "Nothing Phone (3a)",
         "poco|x7 pro": "POCO X7 Pro", "oneplus|nord 4": "OnePlus Nord 4", "google|pixel 9a": "Google Pixel 9a"}
# Distance from the sofa to the screen -> size, as on /tvs/how-to-choose/.
DISTANCE = ((5, (32,)), (6, (43,)), (8, (50, 55)), (10, (65,)), (12, (75, 85)))


def lab() -> list[dict]:
    rows = []
    for m in json.loads(EVIDENCE.read_text("utf-8"))["models"]:
        row = {"name": NAMES.get(m["model_key"])}
        for x in m["metrics"]:
            if x["protocol"] == "Notebookcheck Wi-Fi v1.3":
                h, mins = map(int, re.match(r"(\d+)h (\d+)m", x["value"]).groups())
                row.update(run=h * 60 + mins, url=x["source_url"], unit=x["tested_unit"].split(" · ")[0])
            elif x["label"].startswith("Genshin") and x["conditions"] == "Highest graphics preset":
                row["fps"] = x["value"]
        if row["name"] and "run" in row:
            rows.append(row)
    return rows


def _dated(markup: str, old: str, new: str) -> str:
    """The visible review date must match the rewrite."""
    if old not in markup:
        raise RuntimeError(f"Review date not found: {old}")
    return markup.replace(old, new, 1)


def _after_hero(markup: str, block: str) -> str:
    at = markup.index("</section>", markup.index("</h1>")) + len("</section>")
    return markup[:at] + block + markup[at:]


def compare(root: Path, hi: bool) -> None:
    path = _file(root, "/hi/compare/" if hi else "/compare/")
    rows = sorted(lab(), key=lambda r: -r["run"])
    by = {r["name"]: r for r in rows}
    a, b = by["Samsung Galaxy A36"], by["Samsung Galaxy A56"]
    clock = lambda m: f"{m // 60} घंटे {m % 60} मिनट" if hi else f"{m // 60} h {m % 60} min"
    fps = lambda r: f'{r["fps"]:g} fps' if "fps" in r else ("यह गेम नहीं जाँचा" if hi else "Not tested in this game")
    cells = [[LINK(r["url"], r["name"]), esc(r["unit"]), clock(r["run"]), fps(r)] for r in rows]
    pre = "/hi" if hi else ""
    if hi:
        title, h1 = "दो फ़ोन की तुलना करें: स्पेक्स, बैटरी और गेमिंग टेस्ट", "दो फ़ोन की तुलना: कौन सा आपके लिए ठीक है?"
        text = "कोई भी दो या तीन फ़ोन चुनकर तुलना करें। साथ में छह फ़ोन के Notebookcheck लैब टेस्ट: Wi-Fi पर बैटरी और Genshin Impact में fps।"
        body = (f'<p><strong>स्पेक्स बराबर हों, तब भी फ़ोन बराबर नहीं होते।</strong> Galaxy A36 और A56 दोनों में 5,000 mAh बैटरी और 45 W चार्जिंग है। फिर भी Notebookcheck के Wi-Fi टेस्ट में A36 {clock(a["run"])} चला और A56 {clock(b["run"])}।</p>'
                f'<p>इसलिए पहले <a href="/hi/phones/all/">अपने दो-तीन फ़ोन चुनकर स्पेक्स मिलाएँ</a>, फिर उसी मॉडल का टेस्ट देखें। A36 और A56 में अटके हैं तो <a href="{pre}/answers/galaxy-a36-vs-galaxy-a56/">सीधा जवाब यहाँ है</a>।</p>'
                + _table(["फ़ोन", "जाँचा गया वेरिएंट", "Wi-Fi पर ब्राउज़िंग", "Genshin Impact"], cells, "छह फ़ोन के लैब टेस्ट")
                + "<p>सारे नतीजे Notebookcheck के हैं; गेम सबसे ऊँची ग्राफ़िक्स पर चला। यूनिट विदेश के थे और RAM अलग थी, इसलिए भारत के फ़ोन में फ़र्क आ सकता है। हमने ये फ़ोन खुद नहीं चलाए।</p>")
        head = "स्पेक्स से आगे क्या देखें"
        landmark = r"<h2>तुलना का क्रम</h2>"
    else:
        title, h1 = "Compare phones in India: specs, battery and gaming tests", "Compare two phones: which one suits you?"
        text = "Pick any two or three phones and compare them. Plus Notebookcheck lab results for six phones: Wi-Fi battery life and Genshin Impact frame rates."
        body = (f'<p><strong>Two phones can match on paper and still behave differently.</strong> The Galaxy A36 and A56 both have a 5,000 mAh battery and 45 W charging. In Notebookcheck’s Wi-Fi test the A36 ran {clock(a["run"])} and the A56 {clock(b["run"])}.</p>'
                f'<p>So <a href="/phones/all/">pick your two or three phones and compare the specs</a>, then look for a test of that exact model. Stuck between the A36 and A56? <a href="/answers/galaxy-a36-vs-galaxy-a56/">Here is the direct answer</a>.</p>'
                + _table(["Phone", "Version tested", "Wi-Fi browsing", "Genshin Impact"], cells, "Lab results for six phones")
                + "<p>All results are Notebookcheck’s; the game ran at its highest graphics setting. The units were sold abroad and their RAM differs, so an Indian phone may not match. We have not used these phones ourselves.</p>")
        head = "What to look at beyond the spec sheet"
        landmark = r"<h2>A comparison sequence that avoids misleading results</h2>"
    markup = _dated(path.read_text("utf-8"), "12 नवंबर 2026" if hi else "12 November 2026", "23 दिसंबर 2026" if hi else "23 December 2026")
    markup = re.sub(r'(</h1>)<p><a href="[^"]*/phones/all/"><strong>.*?</strong></a></p>', r"\1", markup, count=1, flags=re.S)
    path.write_text(after_h1(price_heading(lower_prices(retitle(markup, title, text, h1), landmark), hi), _block(head, body)), "utf-8")


def gaming(root: Path) -> None:
    path = _file(root, "/seo/gaming-phone-buying-guide.html")
    rows = sorted((r for r in lab() if "fps" in r), key=lambda r: -r["fps"])
    best, last = rows[0], rows[-1]
    body = (f'<p><strong>Ask for measured frames, not the screen’s Hz.</strong> In Genshin Impact at the highest graphics setting, the {best["name"]} averaged {best["fps"]:g} fps and the {last["name"]} {last["fps"]:g} fps, although both have a 120 Hz screen. '
            "Above about 50 fps looks smooth; near 24 fps, lower the graphics setting or pick another phone.</p>"
            + _table(["Phone", "Version tested", "Average frame rate"], [[LINK(r["url"], r["name"]), esc(r["unit"]), f'{r["fps"]:g} fps'] for r in rows], "Measured Genshin Impact frame rates")
            + "<p>Tests by Notebookcheck, read on 4 November 2026. Game versions and RAM differ between units, and they were sold outside India, so use this as a guide. These results say nothing about BGMI, which was not part of the test. We have not used these phones ourselves.</p>"
            '<p>Have a budget? See <a href="/answers/gaming-phone-under-30000/">gaming phones under ₹30,000</a> or <a href="/answers/phone-for-bgmi-under-25000/">phones for BGMI under ₹25,000</a>.</p>')
    markup = _dated(path.read_text("utf-8"), '<time datetime="2026-11-04">4 Nov 2026</time>', '<time datetime="2026-12-23">23 Dec 2026</time>')
    markup = retitle(markup, "Gaming phones tested: real fps in Genshin Impact, compared",
                     "Measured Genshin Impact frame rates for five phones, from 24 to 59.5 fps, and why a 120 Hz screen does not mean 120 fps in games.",
                     "Which phone is good for gaming? Look at measured fps")
    markup = price_heading(lower_prices(markup, r'<section class="decision-support"'), False)
    # A list of recently seen prices reads like gaming picks, and most of those phones are not.
    markup = re.sub(r'<section class="budget-lanes".*?</section>', "", markup, count=1, flags=re.S)
    path.write_text(after_h1(markup, _block("The short version", body)), "utf-8")


def tv_hub(root: Path, hi: bool) -> None:
    from python.tv_50_live_page import load_50_rows
    from python import tv_buying_checks
    count = Counter(int(r["size"]) for r in load_50_rows())
    pre = "/hi" if hi else ""
    path = _file(root, pre + "/tvs/")

    def sizes(group):
        out = []
        for s in group:
            route = f"{pre}/tvs/{s}-inch/"
            name = f"{s} इंच" if hi else f"{s} inch"
            out.append(f'<a href="{route}">{name}</a>' if _file(root, route).is_file() else name)
        return (" या " if hi else " or ").join(out)
    rows = [[f"{feet} फ़ुट" if hi else f"{feet} ft", sizes(group), str(sum(count[s] for s in group))] for feet, group in DISTANCE]
    if hi:
        body = ("<p><strong>पहले सोफ़े से स्क्रीन तक की दूरी नापें, फिर साइज़ चुनें।</strong> दाम और पैनल उसके बाद देखें।</p>"
                + _table(["दूरी", "साइज़", "हमारे पास मॉडल"], rows, "दूरी से TV का साइज़")
                + '<p>4K फ़िल्में ज़्यादा देखते हैं तो एक साइज़ बड़ा ले सकते हैं। <a href="/hi/tvs/tv-size-calculator/">अपने कमरे का नाप डालें</a> या <a href="/hi/tvs/75-inch/">75 इंच की दूरी का पूरा जवाब पढ़ें</a>।</p>')
        head, landmark = "कितने इंच का TV लें?", r'<section id="panel-picker"'
    else:
        body = ("<p><strong>Measure from the sofa to the screen first, then pick the size.</strong> Price and panel come after that.</p>"
                + _table(["Distance", "Size", "Models we list"], rows, "TV size by distance")
                + '<p>If you mostly watch 4K films, you can go one size up. <a href="/tvs/tv-size-calculator/">Try your own room</a> or read <a href="/tvs/75-inch/">how far to sit from a 75-inch TV</a>.</p>')
        head, landmark = "What size TV should you buy?", r'<section id="panel-picker"'
    markup = path.read_text("utf-8")
    old_title = re.search(r"<title>(.*?)</title>", markup).group(1)
    title = "TV कितने इंच का लें? दूरी से साइज़, 64 मॉडल की तुलना" if hi else "Which TV to buy in India: size by distance, 64 models"
    text = ("कमरे की दूरी से TV का साइज़ चुनें, फिर भारत के 64 TV की पैनल, रिफ़्रेश रेट और HDMI से तुलना करें। हर दाम के साथ तारीख।" if hi else
            "Pick a TV size from your viewing distance, then compare 64 TVs sold in India by panel, refresh rate and HDMI ports. Every price carries its date.")
    h1 = re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", markup, re.S).group(1)).strip()
    assert old_title and "64" in old_title, "TV hub title changed"
    markup = price_heading(lower_prices(retitle(markup, title, text, h1), landmark), hi)
    markup = _after_hero(markup, _block(head, body) + tv_buying_checks.hub(hi))
    path.write_text(tv_buying_checks.assets(markup, interactive=False), "utf-8")


def earbuds(root: Path) -> None:
    from python.tv_earbuds_workbook_pages import display_name, load_catalogue, public_specs, display_spec
    path = _file(root, "/accessories/earbuds-20/")
    markup = path.read_text("utf-8")
    data = {}
    for tr in re.findall(r'<tr><th scope="row"><a href="#(eb\d\d)">(.*?)</a></th>(.*?)</tr>', markup, re.S):
        data[tr[0]] = [tr[1]] + [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<td>(.*?)</td>", tr[2], re.S)]
    if len(data) != 20:
        raise RuntimeError("Earbuds comparison table changed")
    hours = lambda v: float(m.group(1)) if (m := re.fullmatch(r"([\d.]+) h", v)) else 0
    link = lambda k: f'<a href="#{k}">{data[k][0]}</a>'
    top = max(hours(r[2]) for r in data.values())
    longest = [k for k, r in data.items() if hours(r[2]) == top]
    no_anc = [k for k, r in data.items() if r[1].startswith("No active ANC")]
    case = [k for k, r in data.items() if re.search(r"IP5\d earbuds and case", r[5])]
    if not (longest and no_anc and case):
        raise RuntimeError("Earbuds facts changed; review the short answer")
    names = lambda ks: " and ".join(link(k) for k in ks)
    rows = [["Longest with noise cancelling on", names(longest), f"{top:g} h per charge"],
            ["Case also survives dust and splashes", names(case), "IP54 on buds and case"],
            ["OnePlus phone, or unsure about Hi-Res", '<a href="/accessories/earbuds-20/eb12/">OnePlus Buds Pro 3</a>', "See what works with your phone"]]
    body = ("<p><strong>Compare battery with noise cancelling on, for the buds alone.</strong> The big number on the box usually counts the case with noise cancelling off.</p>"
            + _table(["If you want", "Look at", "Why"], rows, "Earbuds by need")
            + f"<p>{names(no_anc)} do not cancel noise while you listen; their noise reduction is only for calls. All figures are the makers’ claims, not our tests.</p>")
    # Counts of our own fields and how-to steps held the answer below the first screen.
    markup = re.sub(r'<div class="cw-earbud-metrics">.*?</div>\s*<p class="cw-buying-steps">.*?</p>', "", markup, count=1, flags=re.S)
    markup = retitle(markup, "Best wireless earbuds in India: 20 compared by price and ANC", "20 wireless earbuds sold in India, compared by price, battery with noise cancelling on, IP rating and codecs. See which have no real ANC. Every figure linked.",
                     "Best wireless earbuds in India: 20 compared by price, noise cancelling and battery")
    path.write_text(_after_hero(markup, _block("Pick by need", body)), "utf-8")


def guides(root: Path) -> None:
    path = _file(root, "/guides/")
    text = "Direct answers on phones, TVs and earbuds in India: what size TV for your room, which phones come with a charger, and phones by budget."
    markup = path.read_text("utf-8")
    markup = _dated(markup, "29 Nov 2026 · more guides added to this hub", "23 Dec 2026 · quick answers added")
    had = 'name="description"' in markup
    markup = retitle(markup, "Phone, TV and earbuds buying guides for India", text, "Buying guides for phones, TVs and earbuds")
    if not had:
        markup = markup.replace("</title>", f'</title><meta name="description" content="{esc(text)}">', 1)
    rows = (("/tvs/how-to-choose/", "What size TV for my room?", "6 ft: 43 inch. 8 ft: 50 to 55. 10 ft: 65. 12 ft: 75 or 85."),
            ("/guides/charger-in-box/", "Which phones come with a charger?", "A sourced list, phone by phone."),
            ("/answers/galaxy-a36-vs-galaxy-a56/", "Galaxy A36 or A56?", "A56 for heavy games or ultrawide photos; A36 for calls and video."),
            ("/seo/phones-under-10000.html", "Is any good phone left under ₹10,000?", "Very few, and all of ours are 4G. See what was in stock."),
            ("/accessories/earbuds-20/eb12/", "Do the OnePlus Buds Pro 3 work fully with my phone?", "Not Hi-Res on an iPhone, or on Android without LHDC."))
    items = "".join(f'<li><a href="{u}"><strong>{esc(q)}</strong></a> {esc(a)}</li>' for u, q, a in rows)
    path.write_text(after_h1(markup, _block("Quick answers", f"<ul>{items}</ul>")), "utf-8")


def publish(root: Path) -> int:
    for hi in (False, True):
        compare(root, hi)
        tv_hub(root, hi)
    gaming(root)
    earbuds(root)
    guides(root)
    return 7

"""The college page as one short read: answer, four cards, one table, budgets, questions.

Four older blocks repeated the same four phones (review of 28 December 2026).
Their useful parts now live in the cards and the single comparison table. Update
years are shown as an end month, because "3 years from launch" on a phone
launched in March 2025 leaves the reader far less than three years.
"""
from __future__ import annotations

import re
from html import escape
from pathlib import Path

from python.budget_picks import COLLEGE, PHONES, seen
from python.phone_fact_pages import day
from python.price_moves_page import rows as price_moves
from python.query_sections import Page, out, rupees

ROUTE = "/answers/25000-tak-8gb-ram-mobile-college-use/"
REVIEWED = "2026-12-28"
MONTHS = {1: ("January", "जनवरी"), 3: ("March", "मार्च")}
# Launch month in India, security years from launch, where we read it (28 Dec 2026).
UPDATES = {
    "Nothing Phone (3a)": ((2025, 3), 6, "https://in.nothing.tech/products/phone-3a", "Nothing India"),
    "realme P3": ((2025, 3), 4, "https://us.smartprix.com/bytes/realme-extends-34-software-policy-to-p3-series-earlier-number-series-upgrade-reiterated", "Smartprix"),
    "vivo T4x 5G": ((2025, 3), 3, "https://www.fonearena.com/blog/448066/vivo-t4x-5g-price-india-specifications.html/amp", "FoneArena"),
    "POCO X7 Pro 5G": ((2025, 1), 4, "https://www.gizbot.com/mobile/news/poco-x7-x7-pro-launched-in-india-price-specs-features-108067.html", "Gizbot"),
}
# Screen, chip, main camera, box and Amazon link: maker pages and the Flipkart listings opened on 28 Dec 2026.
FACTS = {
    "Nothing Phone (3a)": ("6.77″ AMOLED", "Snapdragon 7s Gen 3", ("50 MP, OIS + 2× zoom", "50 MP, OIS + 2× ज़ूम"), False, "https://www.amazon.in/s?k=Nothing+Phone+%283a%29&tag=guru07cc-21"),
    "realme P3": ("6.67″ AMOLED", "Snapdragon 6 Gen 4", ("50 MP, no OIS listed", "50 MP, OIS नहीं लिखा"), True, "https://www.amazon.in/dp/B0F1TH6L1Q?tag=guru07cc-21"),
    "vivo T4x 5G": ("6.72″ LCD", "Dimensity 7300", ("50 MP, no OIS listed", "50 MP, OIS नहीं लिखा"), True, "https://www.amazon.in/s?k=vivo+T4x+5G&tag=guru07cc-21"),
    "POCO X7 Pro 5G": ("6.67″ AMOLED", "Dimensity 8400-Ultra", ("50 MP, OIS", "50 MP, OIS"), True, "https://www.amazon.in/dp/B0DT9TGGTT?tag=guru07cc-21"),
}
# Grams and where we read them (28 Dec 2026). The colour matters for vivo: Marine Blue is 208 g.
WEIGHTS = {
    "realme P3": (194, "https://www.91mobiles.com/compare/Nothing/Phone+3a+Pro/vs/realme/P3.html", "91mobiles"),
    "POCO X7 Pro 5G": (195, "https://www.91mobiles.com/poco-x7-pro-price-in-india", "91mobiles"),
    "Nothing Phone (3a)": (201, "https://www.notebookcheck.net/The-elegant-all-rounder-presses-all-the-right-buttons-Nothing-Phone-3a-review.994680.0.html", "Notebookcheck"),
    "vivo T4x 5G": (204, "https://www.gsmarena.com/vivo_t4x-13707.php", "GSMArena"),
}
CSS = """<style>.cc-upd{display:inline-block;background:#e6f2ec;border-radius:.4rem;padding:.15rem .5rem;font-weight:600}#answer-compare table{width:100%!important;min-width:0!important;table-layout:fixed;border-collapse:collapse;background:#fff}#answer-compare :is(th,td){border:1px solid #d3dfe9;padding:.55rem;text-align:left;vertical-align:top;color:#142d42;width:auto!important;min-width:0!important;max-width:none!important;overflow-wrap:break-word}#answer-compare :is(th,td):last-child{width:19%!important}#answer-compare thead th{background:#eaf1f8}#answer-compare small{color:#465a6d}#answer-compare td a{display:inline-flex;align-items:center;min-height:40px;margin-right:.7rem}
@media(max-width:700px){#answer-compare :is(th,td):last-child{width:auto!important}#answer-compare thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}#answer-compare :is(table,tbody){display:block}#answer-compare tr{display:grid;grid-template-columns:1fr 1fr;border:1px solid #c5d5e2;border-radius:.6rem;margin:0 0 .8rem;overflow:hidden}#answer-compare tr>*{width:auto!important;border:0;border-bottom:1px solid #e3ebf2}#answer-compare tr>:is(th,td:last-child){grid-column:1/-1;width:auto!important}#answer-compare tr>th{background:#eaf1f8}#answer-compare td::before{content:attr(data-label);display:block;font-size:.8rem;color:#465a6d}}
#college-faq summary{min-height:44px;display:list-item;padding:.6rem .2rem;cursor:pointer}.answer-related li,.browse-more li{padding:.35rem 0}</style>"""


def until(name: str, hi: bool) -> str:
    (year, month), years, *_ = UPDATES[name]
    word = f"{MONTHS[month][hi]} {year + years}"
    return f"करीब {word} तक" if hi else f"until about {word}"


def compare(pg: Page) -> str:
    hi, t, rows = pg.hi, pg.t, []
    heads = (t("Phone", "फ़ोन"), t("Screen", "स्क्रीन"), t("RAM / storage", "असली RAM / जगह"), t("Chip", "चिप"), t("Main camera", "मुख्य कैमरा"), t("Battery / phone charging", "बैटरी / फ़ोन चार्जिंग"),
             t("Security updates", "सिक्योरिटी अपडेट"), t("Price we saw", "देखा गया दाम"))
    for name, *_ in COLLEGE:
        phone, (screen, chip, camera, boxed, amazon) = pg.phones[name], FACTS[name]
        price, ram, storage, colour, when, store, url = seen(PHONES[name])
        spec = phone["s"]
        box = t("Charger in the box", "डिब्बे में चार्जर है") if boxed else t("No charger in the box", "डिब्बे में चार्जर नहीं")
        if name == "vivo T4x 5G":
            box = t("Charger included; adapter rating not listed", "चार्जर शामिल; अडैप्टर की वाट क्षमता नहीं लिखी")
        search = "/s?k=" in amazon
        buy = (f'<strong>{rupees(price)}</strong> <small>{escape(store)} · {escape(colour)} · {pg.when(when)}</small><br><a href="{escape(url, quote=True)}" rel="sponsored nofollow noreferrer">{t("Open " + store, store + " पर देखें")}</a> '
               f'<a href="{escape(amazon, quote=True)}" rel="sponsored nofollow noreferrer">{t("Search Amazon", "Amazon पर खोजें") if search else t("Price on Amazon", "Amazon पर दाम")}</a>')
        cells = (escape(screen), f"{ram} GB / {storage} GB", escape(chip), camera[hi], f'{int(spec["mah"]):,} mAh, {int(spec["w"])} W<br><small>{box}</small>', until(name, hi), buy)
        rows.append(f'<tr id="pick-{escape(PHONES[name].split("|")[1].replace(" ", "-"))}"><th scope="row">{pg.link(phone)}</th>' + "".join(f'<td data-label="{escape(h, quote=True)}">{c}</td>' for h, c in zip(heads[1:], cells)) + "</tr>")
    sources = " · ".join(out(url, f"{name}: {site}") for name, (_, _, url, site) in UPDATES.items())
    note = t(f"Update dates are our sum: launch month plus the years announced. The maker’s last date can differ a little. Sources: {sources}. Prices are without bank or exchange offers. We may earn a commission from Amazon links, at no extra cost to you.",
             f"अपडेट का महीना हमारा हिसाब है: लॉन्च का महीना + बताए गए साल। कंपनी की आख़िरी तारीख़ थोड़ी अलग हो सकती है। स्रोत: {sources}। दाम में बैंक या एक्सचेंज ऑफ़र नहीं जुड़े। Amazon के लिंक से ख़रीदने पर हमें कमीशन मिल सकता है, आपका पैसा नहीं बढ़ता।")
    return (f'<section id="answer-compare"><h2>{t("All four side by side", "चारों फ़ोन की तुलना")}</h2><table><thead><tr>' + "".join(f'<th scope="col">{h}</th>' for h in heads)
            + f'</tr></thead><tbody>{"".join(rows)}</tbody></table><p><small>{note}</small></p></section>')


def other_needs(pg: Page) -> str:
    """The college searches the four picks do not answer by themselves."""
    t, base = pg.t, "/hi" if pg.hi else ""
    ram = lambda p: re.match(r"(8|12) ?GB", p["p"][3] or "")
    low, samsung = pg.under(15000, test=ram), pg.under(25000, test=lambda p: ram(p) and p["b"].lower() == "samsung")
    items = []
    if low:
        items.append(t(f"<strong>Only ₹15,000?</strong> The lowest price we saw for 8 GB of RAM: {pg.row(low[-1])}.", f"<strong>सिर्फ़ ₹15,000 हैं?</strong> 8 GB RAM का सबसे कम दाम जो हमने देखा: {pg.row(low[-1])}।"))
    items.append(t(f'<strong>Good camera first?</strong> Take the Nothing Phone (3a): it has OIS and a 2× zoom camera. More in <a href="{base}/answers/ois-camera-phone-under-25000/">camera phones under ₹25,000</a>.',
                   f'<strong>अच्छा कैमरा चाहिए?</strong> Nothing Phone (3a) लें: उसमें OIS और 2× ज़ूम कैमरा है। और फ़ोन: <a href="{base}/answers/ois-camera-phone-under-25000/">₹25,000 तक के कैमरा फ़ोन</a>।'))
    if samsung:
        items.append(t(f'<strong>Want a Samsung?</strong> {pg.row(samsung[0])}. See <a href="{base}/answers/samsung-phone-under-25000/">Samsung phones under ₹25,000</a>.',
                       f'<strong>Samsung ही चाहिए?</strong> {pg.row(samsung[0])}। देखें: <a href="{base}/answers/samsung-phone-under-25000/">₹25,000 तक के Samsung फ़ोन</a>।'))
    return f'<section id="college-needs"><h2>{t("₹15,000, camera or Samsung: which one for college?", "₹15,000, कैमरा या Samsung: कॉलेज के लिए कौन सा?")}</h2><ul>' + "".join(f"<li>{i}</li>" for i in items) + "</ul></section>"


def timing(pg: Page) -> str:
    """Buy now or wait, from the launch prices on file for these same phones."""
    hi, t = pg.hi, pg.t
    moves = {row["name"].removesuffix(" 5G"): row for row in price_moves()}
    lines = []
    for name, *_ in COLLEGE:
        row = moves.get(name.removesuffix(" 5G"))
        if not row:
            continue
        gap, now, launch = row["now"] - row["launch"], rupees(row["now"]), rupees(row["launch"])
        if gap:
            lines.append(t(f'<strong>{escape(name)}</strong>: {now} on {pg.when(row["date"])}, {rupees(abs(gap))} {"more" if gap > 0 else "less"} than its {launch} launch price.',
                           f'<strong>{escape(name)}</strong>: {pg.when(row["date"])} को {now}, यानी लॉन्च के दाम {launch} से {rupees(abs(gap))} {"ज़्यादा" if gap > 0 else "कम"}।'))
        else:
            lines.append(t(f"<strong>{escape(name)}</strong>: {now}, the same as at launch.", f"<strong>{escape(name)}</strong>: {now}, लॉन्च जितना ही।"))
    if not lines:
        raise RuntimeError("no launch price on file for any college pick")
    guide = f'<a href="{"/hi" if hi else ""}/guides/phone-price-now-or-wait/">{t("Launch and current prices of more phones", "और फ़ोन के लॉन्च और अब के दाम देखें")}</a>'
    return (f'<section id="college-timing"><h2>{t("Prices are rising: buy now or wait?", "दाम बढ़ रहे हैं: अभी लें या रुकें?")}</h2>'
            + t("<p>If classes are starting and your phone is failing, buy now. If it still works, keep it; a sale may or may not bring these prices down.</p>",
                "<p>क्लास शुरू हो रही है और फ़ोन जवाब दे रहा है, तो अभी ले लें। पुराना ठीक चल रहा है तो उसी को चलाएँ। सेल में ये दाम घटेंगे ही, यह पक्का नहीं है।</p>")
            + "<ul>" + "".join(f"<li>{line}</li>" for line in lines) + f"</ul><p>{guide}</p></section>")


def new_questions(pg: Page) -> str:
    hi, t, base = pg.hi, pg.t, "/hi" if pg.hi else ""
    gaming = []
    for name in ("POCO X7 Pro 5G", "vivo T4x 5G"):
        phone = pg.phones[name]
        if phone.get("o") or not pg.fresh(phone) or phone["p"][0] >= 25000:
            continue
        amount, store, when, variant = phone["p"]
        version = f", {escape(variant)}" if variant else ""
        gaming.append(f"{name} ({FACTS[name][1]}{version}, {rupees(amount)}, {escape(store)}, {day(when, hi)})")
    choices = " · ".join(gaming) or t("Check current store prices before choosing.", "चुनने से पहले दुकान पर नए दाम जाँचें।")
    order = sorted(WEIGHTS, key=lambda n: WEIGHTS[n][0])
    grams = ", ".join(f"{n} {WEIGHTS[n][0]} g" for n in order)
    sources = " · ".join(out(WEIGHTS[n][1], f"{n}: {WEIGHTS[n][2]}") for n in order)
    boxed = [n for n, *_ in COLLEGE if FACTS[n][3]]
    bare = [n for n, *_ in COLLEGE if not FACTS[n][3]]
    names = ", ".join(boxed)
    vivo_source = out("https://www.vivo.com/in/products/param/t4x-5g", "vivo India")
    pairs = (
        (t("Which phone is best for photos of notes and the board?", "नोट्स और बोर्ड की फ़ोटो के लिए कौन सा फ़ोन लें?"),
         t("The Nothing Phone (3a). Its OIS reduces blur from shaky hands in a dim classroom, and the 2× zoom camera helps from a back bench. The POCO X7 Pro 5G also has OIS, but no zoom camera. Any of the four can scan a page in good light.",
           "Nothing Phone (3a)। इसका OIS कम रोशनी वाली क्लास में हाथ हिलने से आने वाला धुंधलापन घटाता है, और 2× ज़ूम कैमरा पीछे की बेंच से काम आता है। POCO X7 Pro 5G में भी OIS है, पर ज़ूम कैमरा नहीं। अच्छी रोशनी में पन्ना स्कैन करने का काम चारों कर लेंगे।")),
        (t("Which of these phones is the lightest?", "इनमें सबसे हल्का फ़ोन कौन सा है?"),
         t(f"The {order[0]}, but only just: {grams}. That is a {WEIGHTS[order[-1]][0] - WEIGHTS[order[0]][0]} g gap, so do not choose on weight alone. The vivo figure is for Pronto Purple. <small>Sources: {sources}</small>",
           f"{order[0]}, पर फ़र्क बहुत कम है: {grams}। सबसे हल्के और सबसे भारी में सिर्फ़ {WEIGHTS[order[-1]][0] - WEIGHTS[order[0]][0]} g का अंतर है, इसलिए सिर्फ़ वज़न देखकर फ़ोन न चुनें। vivo का वज़न Pronto Purple रंग का है। <small>स्रोत: {sources}</small>")),
        (t("Which one should I buy for BGMI and college?", "BGMI और कॉलेज, दोनों के लिए कौन सा लें?"),
         t(f'For BGMI, check the chip and your budget first. {choices} We have not measured FPS. Check the current game settings on the exact phone. For classes, compare screen readability and space for notes. <a href="{base}/answers/phone-for-bgmi-under-25000/">BGMI phone guide</a>',
           f'BGMI के लिए चिप और बजट साथ देखें। {choices} हमने FPS नहीं नापा है। उसी मॉडल में गेम की सेटिंग जाँचें। क्लास के लिए स्क्रीन पर पढ़ने में आसानी और नोट्स की जगह भी देखें। <a href="{base}/answers/phone-for-bgmi-under-25000/">BGMI गाइड</a>')),
        (t("Which of these phones come with a charger in the box?", "किस फ़ोन के डिब्बे में चार्जर मिलता है?"),
         t(f'{names} include chargers. {vivo_source} lists a standard charger and up to 44 W phone charging, but does not state the adapter label rating; check the box. The {", ".join(bare)} does not include an adapter, so add the cost of one if needed. <a href="{base}/guides/charger-in-box/">Check more phones</a>',
           f'{names} के साथ चार्जर मिलता है। {vivo_source} के मुताबिक T4x में सामान्य चार्जर शामिल है और फ़ोन 44 W तक चार्ज होता है; अडैप्टर की वाट क्षमता बॉक्स के लेबल पर जाँचें। {", ".join(bare)} में अडैप्टर नहीं आता; जरूरत हो तो उसका खर्च जोड़ें। <a href="{base}/guides/charger-in-box/">और फ़ोन देखें</a>')),
    )
    return "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in pairs)


def say_once(markup: str, pg: Page) -> str:
    """"Not tested" stays beside the picks and in the site footer; AI help stays in the footer."""
    for line in pg.t((" We did not test whether these phones keep every app open.", " The shortlist is research-based, not a hands-on ranking."),
                     (" हर ऐप खुला रहेगा, इसका हमने परीक्षण नहीं किया।", " यह रिसर्च पर आधारित सूची है, हैंड्स-ऑन रैंकिंग नहीं।")):
        if markup.count(line) != 1:
            raise RuntimeError(f"college page disclaimer moved: {line[:60]}")
        markup = markup.replace(line, "")
    return markup


def cut(markup: str, start: str, end: str = "</section>") -> str:
    better, count = re.subn(rf"{start}.*?{end}", "", markup, count=1, flags=re.S)
    if not count:
        raise RuntimeError(f"college page block moved: {start}")
    return better


def rebuild(markup: str, pg: Page) -> str:
    hi, t = pg.hi, pg.t
    for start in ('<section class="quick-answer"', '<section class="amoled-guide"', '<section class="answer-numbers" id="answer-compare"', '<section id="cw-front-prices"', '<section id="cw-indexed-price-reference"'):
        markup = cut(markup, start)
    asked = re.search(r'<section id="cw-asked".*?</section>', markup, re.S).group(0)
    markup = markup.replace(asked, "")
    google = "".join(re.findall(r"<details>.*?</details>", asked, re.S))
    college = re.search(r'<section id="college-faq">.*?</section>', markup, re.S)
    if not college:
        raise RuntimeError("college questions moved")
    ours = "".join(re.findall(r"<details>.*?</details>", college.group(0), re.S))
    # The A36 line beside these links quoted an older price than our own newest check.
    more = " · ".join(re.findall(r"<a .*?</a>", college.group(0).rsplit("</details>", 1)[1], re.S))
    faq = (f'<section id="cw-asked" aria-labelledby="cw-asked-title"><h2 id="cw-asked-title">{t("College phone questions", "कॉलेज के फ़ोन पर आम सवाल")}</h2>'
           f'<div id="college-faq">{new_questions(pg)}{google}{ours}<p>{more}</p></div></section>')
    markup = markup.replace(college.group(0), faq)
    markup = markup.replace(f'<p><a href="#answer-compare">{t("Compare the shortlist", "शॉर्टलिस्ट की तुलना करें")}</a></p>', "")
    markup = cut(markup, r'<p><a href="(?:/hi)?/guides/phone-price-now-or-wait/">', "</p>")
    markup = say_once(markup, pg)
    picks = re.search(r'<section id="top-picks">.*?</section>', markup, re.S)
    markup = markup[:picks.end()] + compare(pg) + timing(pg) + markup[picks.end():].replace('<div class="cwq">', '<div class="cwq">' + other_needs(pg), 1)
    for name, *_ in COLLEGE:
        card = re.search(rf'<article class="cw-pick" data-pick="{re.escape(escape(name, quote=True))}">.*?</article>', markup, re.S).group(0)
        line = f'<p><span class="cc-upd">{t("Security updates", "सिक्योरिटी अपडेट")}: {until(name, hi)}</span></p>'
        markup = markup.replace(card, card.replace("</div><p>", "</div>" + line + "<p>", 1))
    byline = re.search(r'<p class="byline">.*?</p>', markup, re.S).group(0)
    shown = f'<p class="byline">Coupon World · {t("Checked", "जाँचा")}: <time datetime="{REVIEWED}">{day(REVIEWED, hi)}</time></p>'
    markup = markup.replace(byline, "").replace("</h1>", "</h1>" + shown, 1)
    markup = re.sub(r'("dateModified"\s*:\s*")[\d-]+', rf"\g<1>{REVIEWED}", markup)
    if hi:
        markup = markup.replace('<li><a href="/guides/">', '<li><a href="/hi/guides/phone-budget-guides/">')
    return markup.replace("</head>", CSS + "</head>", 1)


def publish(root: Path, pages: dict[bool, Page]) -> int:
    for hi, pg in pages.items():
        path = root / ("hi" if hi else "") / ROUTE.strip("/") / "index.html"
        path.write_text(rebuild(path.read_text("utf-8"), pg), "utf-8")
    return len(pages)

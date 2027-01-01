"""Answer-first tops for the six pages with a real chance in search.

Google showed the whole site 33 times in 87 days (Search Console, to 18 Dec
2026). These pages hold something others lack: lab runtimes explained in
Hindi, an honest account of why TV distance advice disagrees, and a measured
A36/A56 verdict. Each opened with a price block; the answer now comes first
and the prices sit lower, unchanged. Figures come from the recorded lab data
and dated prices at build time.
"""
from __future__ import annotations

import html
import json
import math
import re
from pathlib import Path

from python.index_focus import REVISED, _table
from python.phone_fact_pages import CSS, day, rupees

esc = lambda v: html.escape(str(v), quote=True)
EVIDENCE = Path(__file__).resolve().parents[1] / "data/mobile_independent_test_evidence.json"
LG = "https://www.lg.com/in/magazine/55-vs-65-vs-75-tv-size-guide/"
SAMSUNG = "https://www.samsung.com/uk/tvs/tv-buying-guide/what-size-tv-should-i-get/"
BAJAJ = "https://www.bajajfinserv.in/bmall/televisions/75-inch-tv"
LINK = lambda url, text: f'<a href="{url}" rel="nofollow noopener noreferrer">{text}</a>'


def _file(root: Path, route: str) -> Path:
    path = root / route.lstrip("/")
    return path / "index.html" if route.endswith("/") else path


# A comparison must fit a phone: the last column is usually the answer.
STYLE = ("<style>#a36-heating .pf-table{min-width:0;width:100%;table-layout:fixed}#a36-heating .pf-table th,#a36-heating .pf-table td{white-space:normal;overflow-wrap:anywhere}#answer-first .pf-table{min-width:0;width:100%;table-layout:fixed}#answer-first .pf-table th,#answer-first .pf-table td{white-space:normal;overflow-wrap:anywhere;hyphens:none}"
         "@media(max-width:600px){#answer-first .pf-table{font-size:.86rem}#answer-first .pf-table th,#answer-first .pf-table td{padding:.5rem .35rem}.tvguide .hero-stage,.tvguide .hero-triad{display:none}}"
         "#home-questions{max-width:1120px;margin:1.5rem auto;padding:0 16px}#home-questions a{text-decoration:underline;line-height:2}</style>")


def _block(heading: str, body: str) -> str:
    return f'<section class="cw-topic" id="answer-first"><h2>{esc(heading)}</h2>{body}</section>'


def retitle(markup: str, title: str, description: str, h1: str) -> str:
    """New title, description and headline everywhere the old ones were repeated."""
    old_title = re.search(r"<title>(.*?)</title>", markup, re.S).group(1)
    old_h1 = re.search(r"<h1[^>]*>(.*?)</h1>", markup, re.S).group(1)
    plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", old_h1)).strip()
    markup = markup.replace(old_title, esc(title)).replace(f">{old_h1}</h1>", f">{esc(h1)}</h1>", 1)
    if len(plain) > 12:
        markup = markup.replace(plain, esc(h1))
    markup = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)?title" content=")[^"]*', lambda m: m.group(1) + esc(title), markup)
    markup = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)?description" content=")[^"]*', lambda m: m.group(1) + esc(description), markup)
    markup = re.sub(r'("dateModified"\s*:\s*")[^"]*', lambda m: m.group(1) + max(REVISED, m.group(0)[-10:]), markup)
    markup = re.sub(r"(<h1[^>]*>).*?</h1>", lambda m: m.group(1) + esc(h1) + "</h1>", markup, count=1, flags=re.S)
    return markup.replace("</head>", ("" if CSS in markup else CSS) + STYLE + "</head>", 1)


def lower_prices(markup: str, before: str) -> str:
    """Move the price block, untouched, to just before a later landmark."""
    found = (re.search(r'<div id="cw-front-prices".*?</section></div>(?=<p class="byline")', markup, re.S)
             or re.search(r'<section id="cw-front-prices".*?</section>', markup, re.S))
    if not found:
        return markup
    rest = markup[:found.start()] + markup[found.end():]
    at = re.search(before, rest)
    if not at or at.start() < found.start():
        raise RuntimeError(f"No later place for the price block: {before}")
    return rest[:at.start()] + found.group(0) + rest[at.start():]


def swap(markup: str, old: str, new: str) -> str:
    """Replace wording that must be there, so a changed template is noticed."""
    if old not in markup:
        raise RuntimeError(f"Text to tidy is missing: {old[:60]}")
    return markup.replace(old, new, 1)


def price_heading(markup: str, hi: bool) -> str:
    """The price block is no longer first, so it should not say it is."""
    return swap(markup, "पहले दर्ज दुकान भाव देखें" if hi else "Dated store prices first", "दुकानों पर देखे गए दाम" if hi else "Store prices we saw")


def reviewed(markup: str, hi: bool = False, on: str = REVISED) -> str:
    """The visible review date must match the date given to search engines."""
    def newer(m):
        return m.group(1) + day(on, hi)
    markup, n = re.subn(r'(<p class="(?:byline|mb-meta|meta)"[^>]*>(?:(?!</p>).)*?)\d{1,2} [^\s<]+ 20\d\d', newer, markup, count=1, flags=re.S)
    if not n:
        raise RuntimeError("Review date not found")
    return re.sub(r'(<p class="byline">(?:(?!</p>).)*?<time datetime=")[\d-]+', lambda m: m.group(1) + on, markup, count=1, flags=re.S)


def after_h1(markup: str, block: str) -> str:
    return markup.replace("</h1>", "</h1>" + block, 1)


# --- TV distance ------------------------------------------------------------

WIDTH = 16 / math.hypot(16, 9)  # screen width as a share of the diagonal


def angle(diagonal: float, feet: float) -> int:
    """How many degrees of the view a screen fills."""
    return round(2 * math.degrees(math.atan(diagonal * WIDTH / 2 / (feet * 12))))


def distance(diagonal: float, degrees: float) -> float:
    """Feet from the screen at which it fills this many degrees."""
    return round(diagonal * WIDTH / 2 / math.tan(math.radians(degrees / 2)) / 12, 1)


def _feet(diagonal: float, hi: bool) -> list[str]:
    ft = "फ़ुट" if hi else "ft"
    return [f'{diagonal}{" इंच" if hi else "-inch"}', *(f"{distance(diagonal, a):g} {ft}" for a in (40, 32, 26))]


def _distance_table(hi: bool, sizes) -> str:
    head = (["TV", "सिनेमा जैसा (40°)", "फ़िल्म और खेल (32°)", "रोज़ का TV, DTH (26°)"] if hi else ["TV", "Cinema feel (40°)", "Films and sport (32°)", "Everyday, DTH (26°)"])
    return _table(head, [_feet(s, hi) for s in sizes], "TV से दूरी" if hi else "Viewing distance by TV size")


def tv75(root: Path, hi: bool) -> None:
    from python import tv_buying_checks
    path = _file(root, "/hi/tvs/75-inch/" if hi else "/tvs/75-inch/")
    markup = path.read_text("utf-8")
    if hi:
        title, h1 = "75 इंच TV कितनी दूरी से देखें? कमरे का साइज़ और मॉडल", "75 इंच TV के लिए कितनी दूरी चाहिए?"
        description = "75 इंच TV के लिए रोज़ 10 से 12 फ़ुट और फ़िल्मों के लिए 8 से 10 फ़ुट दूरी रखें। Samsung 7.5 और Bajaj 12–14 फ़ुट क्यों कहते हैं, और देखने लायक 4 मॉडल।"
        body = (f"<p><strong>रोज़ के TV के लिए 10 से 12 फ़ुट, 4K फ़िल्मों के लिए 8 से 10 फ़ुट।</strong> सोफ़े से स्क्रीन तक नापें, दीवार से दीवार तक नहीं। 10 फ़ुट पर आम तौर पर 65 इंच काफ़ी है; बड़ी तस्वीर चाहिए तो 75 लें। 8 फ़ुट से कम हो तो 55 या 65 इंच देखें।</p>"
                f"<h3>हर कंपनी अलग दूरी क्यों बताती है?</h3><p>{LINK(SAMSUNG, 'Samsung UK')} 7.5 फ़ुट कहता है, {LINK(LG, 'LG India')} 2.8 से 3.5 मीटर (करीब 9 से 11.5 फ़ुट), और {LINK(BAJAJ, 'Bajaj Finserv')} 12 से 14 फ़ुट। "
                f"तीनों अलग एहसास की बात कर रहे हैं। 7.5 फ़ुट पर 75 इंच की स्क्रीन आपकी नज़र का {angle(75, 7.5)}° घेरती है, जैसे सिनेमा में। 12 फ़ुट पर वही स्क्रीन {angle(75, 12)}° घेरती है, जो समाचार और सीरियल के लिए आरामदेह है।</p>"
                "<ul><li><strong>ज़्यादातर 4K फ़िल्में और गेम:</strong> 8 से 10 फ़ुट ठीक है।</li><li><strong>DTH, केबल और पुराने वीडियो:</strong> 10 फ़ुट या ज़्यादा रखें। पास से कम क्वालिटी वाला वीडियो धुंधला दिखता है।</li></ul>"
                + _distance_table(True, (55, 65, 75)) + "<p>टेबल का हिसाब हमारा है: स्क्रीन की चौड़ाई और नज़र के कोण से निकाला गया। अपनी पसंद से थोड़ा आगे-पीछे कर सकते हैं।</p>"
                )
        markup = swap(markup, "करीब 12 फ़ुट या उससे ज़्यादा दूरी पर 75 इंच से शुरुआत करें। नीचे 4 मॉडल हैं; हर जानकारी कंपनी या दुकान के स्रोत से ली गई है, जो पक्की नहीं है वह नहीं दिखाई गई।",
                      "नीचे चार मॉडल हैं। खरीदते समय बिल पर पूरा मॉडल कोड मिलाएँ।")
        markup = swap(markup, "Illustration · not a photo of this model.", "यह चित्र है, मॉडल की फ़ोटो नहीं।")
        landmark, heading = r"<h2>75 इंच के मॉडल</h2>", "सीधा जवाब"
    else:
        title, h1 = "75-inch TV viewing distance in feet, and models in India", "How far should you sit from a 75-inch TV?"
        description = "Sit 10 to 12 ft from a 75-inch TV for everyday viewing, 8 to 10 ft for 4K films. Why Samsung says 7.5 ft and Bajaj 12–14 ft, a distance table, and 4 models to look at."
        body = (f"<p><strong>About 10 to 12 ft for everyday TV, 8 to 10 ft for 4K films.</strong> Measure from the sofa to the screen, not wall to wall. At 10 ft, 65 inches is the usual choice; take 75 if you want a bigger picture. With less than 8 ft, look at 55 or 65 inches.</p>"
                f"<h3>Why does every site give a different number?</h3><p>{LINK(SAMSUNG, 'Samsung UK')} says 7.5 ft, {LINK(LG, 'LG India')} says 2.8 to 3.5 m (about 9 to 11.5 ft) and {LINK(BAJAJ, 'Bajaj Finserv')} says 12 to 14 ft. "
                f"They are describing different feelings. At 7.5 ft a 75-inch screen fills {angle(75, 7.5)}° of your view, like a cinema seat. At 12 ft it fills {angle(75, 12)}°, which is easier for news and serials.</p>"
                "<ul><li><strong>Mostly 4K films and games:</strong> 8 to 10 ft works.</li><li><strong>DTH, cable and older videos:</strong> keep 10 ft or more. Low-quality video looks soft up close.</li></ul>"
                + _distance_table(False, (55, 65, 75)) + "<p>The table is our own arithmetic from screen width and viewing angle. Move a little either way to taste.</p>"
                )
        markup = swap(markup, "Start with 75 inch at about 12 ft or more. Below are 4 models; every spec comes from a maker or retailer source, and unconfirmed fields are left out.",
                      "Check the full model suffix on the invoice against the four listings below.")
        landmark, heading = r"<h2>75-inch models</h2>", "Short answer"
    markup = after_h1(lower_prices(retitle(markup, title, description, h1), landmark), _block(heading, body) + tv_buying_checks.large_tv(hi))
    path.write_text(tv_buying_checks.assets(markup), "utf-8")


def tv_choose(root: Path) -> None:
    path = _file(root, "/tvs/how-to-choose/")
    markup = path.read_text("utf-8")
    title, h1 = "What size TV for my room? Distance in feet, LED vs QLED", "What size TV should you buy for your room?"
    description = "6 ft away: 43 inch. 8 ft: 50–55. 10 ft: 65. 12 ft: 75 or 85. Then match the panel to your room’s light. A TV size table in feet for Indian homes."
    body = ("<p><strong>Measure from your eyes at the sofa to the front of the screen.</strong> Then find your distance in the table. The sizes in the banner match the everyday column. If you mostly watch 4K films or sport, use the middle column.</p>"
            + _distance_table(False, (43, 50, 55, 65, 75))
            + f"<p>Brands disagree because they assume different viewing. {LINK(SAMSUNG, 'Samsung UK')} uses a cinema-like 40° view, so it puts a 55-inch TV at 5.5 ft. {LINK(LG, 'LG India')} says 1.8 to 2.3 m for 55 inches, about 6 to 7.5 ft. The table is our own arithmetic from screen width and angle.</p>"
            "<ul><li><strong>Sun on the screen, lights on:</strong> QLED or Mini LED, and check reflections in the shop.</li><li><strong>Films at night, lights off:</strong> OLED has the deepest black.</li>"
            "<li><strong>DTH and news all day:</strong> a good 4K LED is enough; spend the difference on size or sound.</li></ul>"
            '<p><a href="/tvs/43-inch/">43-inch TVs</a> · <a href="/tvs/55-inch/">55-inch TVs</a> · <a href="/tvs/65-inch/">65-inch TVs</a> · <a href="/tvs/75-inch/">75-inch distance and models</a> · <a href="/tvs/tv-size-calculator/">Try your own room</a> · <a href="#tv-demo">Showroom checks</a> · <a href="#tv-bill">Five-year costs</a></p>')
    markup = lower_prices(retitle(markup, title, description, h1), r'<section id="tv-finder"')
    markup = reviewed(price_heading(markup, False))
    markup = swap(markup, "<strong>Short answer:</strong> pick the size from your viewing distance first (about 43 inch at 6 ft, 50–55 inch at 8 ft, 65 inch at 10 ft). For daytime", "<strong>After size, check the panel.</strong> For daytime")
    lead = "See the science, feel the difference, and decide with confidence. Size, light, technology and comfort—one guided experience."
    if lead not in markup:
        raise RuntimeError("TV guide banner changed; update focus_pages.tv_choose")
    markup = markup.replace(lead, "6 ft away: 43 inches. 8 ft: 50 to 55. 10 ft: 65. 12 ft: 75 or 85. Films in 4K? Go one size up.", 1)
    hero = re.search(r'<section class="world-hero">', markup)
    # The headline sits inside a decorative banner, so the answer goes right under the banner.
    at = markup.index('<div class="world-strap">', hero.end())
    path.write_text(markup[:at] + _block("Size by distance", body) + markup[at:], "utf-8")


# --- Galaxy A36 or A56 ------------------------------------------------------

def _tests() -> dict[str, dict]:
    models = {m["model_key"]: m["metrics"] for m in json.loads(EVIDENCE.read_text("utf-8"))["models"]}
    out = {}
    for short, key in (("a36", "samsung|galaxy a36 5g"), ("a56", "samsung|galaxy a56 5g")):
        row = {}
        for m in models[key]:
            if m["protocol"] == "Notebookcheck Wi-Fi v1.3":
                hours, minutes = map(int, re.match(r"(\d+)h (\d+)m", m["value"]).groups())
                row["run"], row["url"] = hours * 60 + minutes, m["source_url"]
            elif m["label"].startswith("Genshin"):
                row["fps"] = float(m["value"])
        out[short] = row
    return out


def _front_price(markup: str, name: str) -> tuple[int, str, str] | None:
    """Price, date and colour from one exact 8/128 Flipkart row recorded as in stock."""
    block = re.search(r'<section id="cw-front-prices".*?</section>', markup, re.S)
    card = re.search(rf"<h3>[^<]*{name}[^<]*</h3>(.*?)(?=<h3>|</section>)", block.group(0), re.S) if block else None
    if not card:
        return None
    for row in card.group(1).split("</li>"):
        found = re.search(
            r'cw-front-amount">₹([\d,]+)</strong>\s*(?:·\s*)?'
            r'<a href="https://(?:www\.)?flipkart\.com/[^"]+"[^>]*>Flipkart(?: ↗)?</a>'
            r'<span class="cw-front-store-note">8 GB / 128 GB · (?!check |रंग )([^<·]*[^<·\s]) · '
            r'<time datetime="(\d{4}-\d\d-\d\d)">[^<]*</time> · (?:In stock when checked|जाँच के समय स्टॉक में था)(?: · |</span>)',
            row,
        )
        if found:
            return int(found.group(1).replace(",", "")), found.group(3), found.group(2)
    return None


# Read 25 Dec 2026. Highest outer temperature on either side during 3DMark, in a 22 °C room; both European units.
A36_A56_REVIEWED = "2026-12-25"
HEAT = {"a36": 43.5, "a56": 49.0}
HEAT_TEST = {"a36": "https://www.notebookcheck.net/Samsung-Galaxy-A36-5G-review-The-affordable-smartphone-focuses-on-security-a-premium-feel.1013221.0.html",
             "a56": "https://www.notebookcheck.net/Loads-of-innovations-in-the-premium-mid-range-Samsung-Galaxy-A56-5G-review.1020512.0.html"}
HEAT_OWNERS = "https://r2.community.samsung.com/t5/Galaxy-A/Overheating/m-p/19783301"
HEAT_OWNERS_2 = "https://r2.community.samsung.com/t5/Galaxy-A/A36-heating-issue/td-p/18708604"
PUBG_TEST = "https://androidauthority.com/samsung-galaxy-a36-review-3542757/"
A36_INDIA = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a36-5g-awesome-black-128gb-sm-a366ezkjins/"


def heat_and_quick_answers(hi: bool) -> str:
    """Questions buyers type about the A36: does it heat up, wireless charging, water, SIMs."""
    a, b = HEAT["a36"], HEAT["a56"]
    if hi:
        return ('<section class="cw-topic" id="a36-heating"><h2>क्या Samsung A36 गर्म होता है?</h2>'
                "<p><strong>हाँ, भारी काम में गर्म होता है। पर गर्मी से बचने के लिए A56 लेना सही वजह नहीं है, क्योंकि लैब टेस्ट में A56 उससे भी ज़्यादा गर्म हुआ।</strong></p>"
                + _table(["3DMark का भारी टेस्ट, कमरा 22 °C", "Galaxy A36", "Galaxy A56"], [["बाहर से सबसे ज़्यादा गर्मी", f"<strong>{a:g} °C</strong>", f"{b:g} °C"], ["लगातार चलाने पर स्पीड कितनी टिकी", "99.4%", "95.4%"]], "A36 और A56 कितने गर्म हुए")
                + f"<p>ये नतीजे Notebookcheck के हैं ({LINK(HEAT_TEST['a36'], 'A36')}, {LINK(HEAT_TEST['a56'], 'A56')}) और फ़ोन यूरोप वाले थे। गर्मी के मौसम में आपका फ़ोन इससे ज़्यादा गर्म लग सकता है।</p>"
                f"<p><strong>लोग क्या बता रहे हैं?</strong> Samsung के फ़ोरम पर कुछ A36 वालों ने आम इस्तेमाल में भी {LINK(HEAT_OWNERS_2, '41')} से {LINK(HEAT_OWNERS, '42 °C')} तक गर्म होने की शिकायत लिखी है। वहीं {LINK(PUBG_TEST, 'Android Authority')} ने 40 मिनट PUBG Mobile (HD, 60 fps) खेला और उन्हें ज़्यादा गर्मी नहीं मिली। यानी हर फ़ोन में ऐसा हो, यह पक्का नहीं है।</p>"
                "<p><strong>नया A36 गर्म हो रहा है तो:</strong> पहले फ़ोन का अपडेट करें, चार्ज करते समय न चलाएँ और ब्राइटनेस कम करके देखें। हल्के काम में भी गर्म रहे तो रिटर्न की तारीख निकलने से पहले Samsung सर्विस सेंटर में दिखाएँ।</p>"
                "<h3>A36 के बारे में छोटे सवाल</h3><ul>"
                f"<li><strong>वायरलेस चार्जिंग?</strong> {LINK(PUBG_TEST, 'नहीं है')}। केबल से 45 W तक चार्ज होता है।</li>"
                f"<li><strong>पानी में चलेगा?</strong> {LINK(A36_INDIA, 'IP67 है')}: साफ़ पानी में 1 मीटर तक, 30 मिनट। स्विमिंग पूल और समुद्र में न ले जाएँ।</li>"
                f"<li><strong>दो सिम?</strong> हाँ, {LINK(A36_INDIA, 'Samsung India')} दो नैनो सिम बताता है।</li></ul></section>")
    return ('<section class="cw-topic" id="a36-heating"><h2>Does the Samsung A36 heat up?</h2>'
            "<p><strong>Yes, under heavy load. But heat is not a reason to pay more for the A56: in the same lab’s test, the A56 got hotter.</strong></p>"
            + _table(["3DMark stress test, 22 °C room", "Galaxy A36", "Galaxy A56"], [["Hottest point outside", f"<strong>{a:g} °C</strong>", f"{b:g} °C"], ["Speed kept over repeated runs", "99.4%", "95.4%"]], "How hot the A36 and A56 got")
            + f"<p>Both results are from Notebookcheck ({LINK(HEAT_TEST['a36'], 'A36')}, {LINK(HEAT_TEST['a56'], 'A56')}), on European units. In an Indian summer either phone can feel hotter than this.</p>"
            f"<p><strong>What owners say:</strong> on Samsung’s own forum, some A36 owners report {LINK(HEAT_OWNERS_2, '41')} to {LINK(HEAT_OWNERS, '42 °C')} even in ordinary use. {LINK(PUBG_TEST, 'Android Authority')} played PUBG Mobile for 40 minutes (HD, 60 fps) and saw no overheating. So it is a real complaint, but not proof that every unit does it.</p>"
            "<p><strong>If your new A36 runs hot:</strong> install updates, don’t use it while charging and lower the brightness. If it stays hot with light use, take it to a Samsung service centre before the return window closes.</p>"
            "<h3>Quick answers about the A36</h3><ul>"
            f"<li><strong>Wireless charging?</strong> {LINK(PUBG_TEST, 'No')}. It charges by cable at up to 45 W.</li>"
            f"<li><strong>Waterproof?</strong> It is {LINK(A36_INDIA, 'rated IP67')}: up to 1 metre of fresh water for 30 minutes. Keep it out of pools and the sea.</li>"
            f"<li><strong>Dual SIM?</strong> Yes, {LINK(A36_INDIA, 'Samsung India')} lists two nano-SIMs.</li></ul></section>")


def a36_a56(root: Path, hi: bool) -> None:
    path = _file(root, ("/hi" if hi else "") + "/answers/galaxy-a36-vs-galaxy-a56/")
    markup, t = path.read_text("utf-8"), _tests()
    low, high = _front_price(markup, "A36"), _front_price(markup, "A56")
    india_review = "https://www.gadgets360.com/mobiles/reviews/samsung-galaxy-a56-a36-review-9012820"
    clock = lambda m: f"{m // 60} घंटे {m % 60} मिनट" if hi else f"{m // 60} h {m % 60} min"
    fps = lambda k: f'{t[k]["fps"]:g}'
    known = bool(low and high and low[1] == high[1] and high[0] > low[0])
    more = rupees(high[0] - low[0]) if known else ""
    if hi:
        title, h1 = "Samsung Galaxy A36 vs A56: A56 पर ज़्यादा खर्च करें?", "Samsung Galaxy A36 या A56: कौन सा लें?"
        description = "1× और अल्ट्रावाइड 4K वीडियो में A36 और A56 का फ़र्क समझें। कैमरा, गेमिंग, गर्म होने और बैटरी के टेस्ट से तय करें कि A56 पर ज़्यादा खर्च करें या नहीं।"
        price = (f"<p>एक जैसे 8 GB / 128 GB वेरिएंट में A36 ({low[2]}) {rupees(low[0])} और A56 ({high[2]}) {rupees(high[0])} का दिखा, यानी A56 {more} महँगा (Flipkart, {day(max(low[1], high[1]), True)} को देखा)। रंग और दिन बदलने पर दाम थोड़ा अलग मिल सकता है। ये दर्ज लिस्टिंग दाम हैं, आज का चेकआउट नहीं।</p>" if known else "")
        body = (f"<p><strong>A56 पर ज़्यादा खर्च तभी करें जब भारी गेम या अल्ट्रावाइड कैमरा आपके काम का हो।</strong> कॉल, WhatsApp और वीडियो देखने के लिए A36 से शुरू करें। सिर्फ़ बैटरी के लिए ज़्यादा देने से पहले अपने उपयोग जैसा टेस्ट देखें।</p>{price}"
                + "<p><strong>शादी या घर के अंदर ग्रुप वीडियो बनाते हैं?</strong> 1× मुख्य कैमरे से दोनों 4K/30 fps रिकॉर्ड करते हैं। फ़्रेम में सबको लेने के लिए अल्ट्रावाइड पर जाएँ, तो A56 4K/30 fps रिकॉर्ड करता है; A36 का अल्ट्रावाइड 1080p तक है। अगर आप ज़्यादातर 1× पर शूट करते हैं, तो केवल 4K के लिए A56 पर ज़्यादा देने की ज़रूरत नहीं।</p>"
                + f"<p>वीडियो मोड की तुलना: {LINK(india_review, 'Gadgets 360 की जाँच')}। कम रोशनी में इनमें से कोई रिज़ॉल्यूशन अपने आप बेहतर वीडियो की गारंटी नहीं देता।</p>"
                + _table(["क्या देखा", "Galaxy A36", "Galaxy A56"], [["Wi-Fi पर लगातार ब्राउज़िंग", clock(t["a36"]["run"]), f'<strong>{clock(t["a56"]["run"])}</strong>'], ["Genshin Impact, सबसे ऊँची ग्राफ़िक्स", f'{fps("a36")} fps', f'<strong>{fps("a56")} fps</strong>'],
                                                                      ["Gadgets 360: PCMark Work 3.0", "12 घंटे 2 मिनट", "12 घंटे 13 मिनट"], ["अल्ट्रावाइड कैमरा", "8 MP", "<strong>12 MP</strong>"], ["सुरक्षा अपडेट", "31 मार्च 2031 तक", "<strong>31 मार्च 2032 तक</strong>"], ["चार्जिंग", "45 W तक", "45 W तक"]], "A36 और A56 का फ़र्क")
                + f"<p>बैटरी और गेम के नतीजे Notebookcheck के टेस्ट से हैं ({LINK(t['a36']['url'], 'A36')}, {LINK(t['a56']['url'], 'A56')})। उन्होंने यूरोप वाले यूनिट जाँचे और A36 का वेरिएंट 6 GB RAM वाला था, इसलिए इसे भारत के यूनिट का नतीजा न मानें। {LINK(india_review, 'Gadgets 360')} के PCMark टेस्ट में सिर्फ़ 11 मिनट का अंतर था। काम और टेस्ट अलग हैं, इसलिए इन नतीजों से अपने फ़ोन का बैकअप तय न करें।</p>"
                "<ul><li><strong>A56 लें अगर:</strong> भारी गेम खेलते हैं, अक्सर वाइड ग्रुप फ़ोटो लेते हैं या एक साल ज़्यादा सुरक्षा अपडेट चाहिए।</li><li><strong>A36 लें अगर:</strong> बचे पैसे से चार्जर और कवर लेना है। "
                '<a href="/hi/guides/charger-in-box/">दोनों के डिब्बे में चार्जर नहीं आता</a>।</li></ul>')
        landmark, heading = r'<section[^>]*>\s*<h2>पैसे देने से पहले</h2>', "सीधी बात"
    else:
        title, h1 = "Samsung Galaxy A36 vs A56: which should you buy in India?", "Samsung Galaxy A36 or A56: which should you buy?"
        description = "Galaxy A36 vs A56 on gaming, heating, ultrawide photos and battery tests, with dated India prices. See when the A56 is worth paying extra for."
        price = (f"<p>For the same 8 GB / 128 GB version we saw the A36 ({low[2]}) at {rupees(low[0])} and the A56 ({high[2]}) at {rupees(high[0])}, so the A56 cost {more} more (Flipkart, {day(max(low[1], high[1]))}). Colours and dates can change the price. These are recorded listing prices, not today’s checkout total.</p>" if known else "")
        body = (f"<p><strong>Pay extra for the A56 if demanding games or its ultrawide camera matter to you.</strong> Start with the A36 for calls, messaging and video. If battery life alone matters, compare a test that matches your usage before paying more.</p>{price}"
                + f"<p><strong>Filming groups?</strong> Both record 4K at 30 fps on the main camera. On the ultrawide, the A56 records 4K at 30 fps and the A36 stops at 1080p ({LINK(india_review, 'Gadgets 360')}).</p>"
                + _table(["What was checked", "Galaxy A36", "Galaxy A56"], [["Non-stop Wi-Fi browsing", clock(t["a36"]["run"]), f'<strong>{clock(t["a56"]["run"])}</strong>'], ["Genshin Impact, highest graphics", f'{fps("a36")} fps', f'<strong>{fps("a56")} fps</strong>'],
                                                                          ["Gadgets 360: PCMark Work 3.0", "12 h 2 min", "12 h 13 min"], ["Ultrawide camera", "8 MP", "<strong>12 MP</strong>"], ["Security updates", "until 31 March 2031", "<strong>until 31 March 2032</strong>"], ["Charging", "up to 45 W", "up to 45 W"]], "Galaxy A36 and A56 compared")
                + f"<p>Battery and game results are from Notebookcheck’s tests ({LINK(t['a36']['url'], 'A36')}, {LINK(t['a56']['url'], 'A56')}). They used European units, and their A36 had 6 GB of RAM, so do not treat those numbers as India-unit results. In {LINK(india_review, 'Gadgets 360')}’s PCMark workload the gap was only 11 minutes. Different tests are not a prediction of your battery life.</p>"
                "<ul><li><strong>Choose the A56 if</strong> you play demanding games, often take wide group photos, or want one more year of security updates.</li><li><strong>Choose the A36 if</strong> you would rather spend the difference on a charger and case. "
                '<a href="/guides/charger-in-box/">Neither has a charger in the box</a>.</li></ul>')
        landmark, heading = r"<section[^>]*>\s*<h2>Before paying</h2>", "The short version"
    markup = after_h1(lower_prices(retitle(markup, title, description, h1), landmark), _block(heading, body) + heat_and_quick_answers(hi))
    markup = re.sub(r'("dateModified"\s*:\s*")[^"]*', lambda m: m.group(1) + A36_A56_REVIEWED, markup)
    path.write_text(_say_once(price_heading(reviewed(markup, hi, A36_A56_REVIEWED), hi), hi), "utf-8")


def _say_once(markup: str, hi: bool) -> str:
    """The template had its own short answer, menu cards and a second price list; keep one of each."""
    markup, lead = re.subn(r'<p class="answer-lead">.*?</p>', "", markup, count=1, flags=re.S)
    markup, rail = re.subn(r'<section class="answer-rail".*?</section>', "", markup, count=1, flags=re.S)
    if not (lead and rail):
        raise RuntimeError("Comparison page template changed; update focus_pages._say_once")
    markup = swap(markup, '<h2>सीधा जवाब</h2>' if hi else '<h2>Short answer</h2>', '<h2>स्पेक्स में क्या अलग है</h2>' if hi else '<h2>What differs on paper</h2>')
    markup = swap(markup, '<a href="#answer-quick">', '<a href="#answer-first">')
    found = re.search(r'<section id="cw-indexed-price-reference".*?</section>', markup, re.S)
    if not found:
        raise RuntimeError("Launch price block not found")
    launch = "लॉन्च कीमत" if hi else "launch price"
    block = re.sub(r"<li>(?:(?!<li>|</li>|<ul).)*</li>", lambda m: m.group(0) if launch in m.group(0) else "", found.group(0), flags=re.S)
    block = re.sub(r"</ul>\s*<p[^>]*>(?:(?!</p>).)*croma.*?</p>", "</ul>", block, flags=re.S | re.I)
    block = re.sub(r"<h2[^>]*>.*?</h2>\s*<p[^>]*>.*?</p>", lambda m: re.match(r"<h2[^>]*>", m.group(0)).group(0) + ("भारत में लॉन्च के समय के दाम</h2><p>ये पुराने दाम हैं। अभी के दाम ऊपर दी गई दुकानों पर देखें।</p>" if hi else "India launch prices</h2><p>These are historical. For recent prices, see the stores above.</p>"), block, count=1, flags=re.S)
    return markup[:found.start()] + block + markup[found.end():]


# --- battery hours in Hindi -------------------------------------------------

VOLT = 3.87
# Average draw in watts: browsing from the page's own lab table, the rest rough, as its calculator says.
USES = (("इंटरनेट चलाना (Wi-Fi)", .93, 1.31), ("वीडियो देखना", 1.0, 1.8), ("Maps से रास्ता देखना", 1.5, 3.0), ("भारी गेम", 3.0, 6.0))
USES_EN = ("Browsing on Wi-Fi", "Watching video", "Maps navigation", "Heavy games")


def hours(mah: int, low: float, high: float) -> str:
    energy = mah * VOLT / 1000
    return f"{round(energy / high)}–{round(energy / low)} घंटे"


def battery(root: Path) -> None:
    path = _file(root, "/hi/seo/battery-mah-vs-real-runtime.html")
    markup = path.read_text("utf-8")
    for low, high in ((USES[0][1], USES[0][2]),):
        if f'data-lo="{low}" data-hi="{high}"' not in markup:
            raise RuntimeError("Battery page draw figures changed; update focus_pages.USES")
    title, h1 = "5000 mAh बैटरी कितने घंटे चलती है? 6000 और 7000 से तुलना", "5000 mAh बैटरी कितने घंटे चलती है?"
    description = "5000 mAh बैटरी लगातार इंटरनेट पर करीब 15 से 21 घंटे चलती है, भारी गेम में 3 से 6 घंटे। 6000 और 7000 mAh का हिसाब, लैब टेस्ट और कैलकुलेटर।"
    sizes = (5000, 6000, 7000)
    body = (f"<p><strong>लगातार इंटरनेट चलाएँ तो करीब {hours(5000, *USES[0][1:])}, भारी गेम खेलें तो {hours(5000, *USES[3][1:])}।</strong> आम दिन में फ़ोन ज़्यादातर समय जेब में रहता है, इसलिए एक चार्ज में दिन निकल जाना आम बात है।</p>"
            + _table(["काम", *(f"{s} mAh" for s in sizes)], [[n, *(hours(s, lo, hi) for s in sizes)] for n, lo, hi in USES], "बैटरी कितने घंटे चलेगी")
            + "<p>पहली लाइन में बिजली की खपत छह फ़ोनों के लैब टेस्ट से ली गई है, और 6000 व 7000 mAh के घंटे उसी खपत से गिने गए हैं। बाकी तीन लाइनें मोटा अनुमान हैं, टेस्ट नहीं। घंटे लगातार इस्तेमाल के हैं, फ़ुल चार्ज से बंद होने तक।</p>"
            "<h3>5000 लें या 6000 mAh?</h3><p>फ़ोन एक जैसे हों तो 6000 mAh करीब 20% ज़्यादा चलेगा। पर अलग फ़ोन में यह उल्टा भी हो सकता है: नीचे के टेस्ट में 5,000 mAh वाला Galaxy A56, 6,000 mAh वाले POCO X7 Pro से थोड़ा ज़्यादा चला। इसलिए mAh के साथ उसी मॉडल का बैटरी टेस्ट देखें।</p>")
    markup = swap(markup, "6,000 mAh या उससे ज़्यादा बैटरी वाले फोन", "6,000 mAh या उससे ज़्यादा बैटरी वाले कुछ फोन")
    # Month-old store prices for unrelated phones do not belong in a battery explainer.
    markup = re.sub(r'<section class="budget-lanes".*?</section>', "", markup, count=1, flags=re.S)
    path.write_text(after_h1(reviewed(retitle(markup, title, description, h1), True, "2026-12-31"), _block("सीधा जवाब", body)), "utf-8")
    battery_english(root)


def battery_english(root: Path) -> None:
    path = _file(root, "/seo/battery-mah-vs-real-runtime.html")
    markup = path.read_text("utf-8")
    said = lambda mah, use: hours(mah, *use[1:]).replace(" घंटे", " hours")
    sizes = (5000, 6000, 7000)
    title, h1 = "How many hours does a 5000 mAh battery last? 6000 and 7000 too", "How many hours does a 5000 mAh battery last?"
    description = "About 15 to 21 hours of nonstop browsing, or 3 to 6 hours of heavy games. Compare 6000 and 7000 mAh, see lab tests and fix a battery that drains fast."
    body = (f"<p><strong>About {said(5000, USES[0])} of nonstop browsing, or {said(5000, USES[3])} of heavy games.</strong> On an ordinary day the phone spends most of its time in your pocket, so one charge usually covers the day.</p>"
            + _table(["Use", *(f"{s} mAh" for s in sizes)], [[name, *(said(s, use) for s in sizes)] for name, use in zip(USES_EN, USES)], "How long a battery lasts")
            + "<p>The first row uses the power draw measured on six phones in a lab test, and the same draw for 6000 and 7000 mAh. The other rows are rough estimates, not tests. Hours are nonstop use from full to empty.</p>"
            "<h3>5000 or 6000 mAh: which should you buy?</h3><p>If the phones are alike, 6000 mAh lasts about 20% longer. Between different phones it can go the other way: in the test below, the 5,000 mAh Galaxy A56 slightly outlasted the 6,000 mAh POCO X7 Pro. So look for a battery test of the exact model.</p>")
    markup = re.sub(r'<section class="budget-lanes".*?</section>', "", markup, count=1, flags=re.S)
    path.write_text(after_h1(reviewed(retitle(markup, title, description, h1), False, "2026-12-31"), _block("Short answer", body)), "utf-8")


# --- links from the two home pages ------------------------------------------

def home_links(root: Path) -> None:
    english = (("/answers/galaxy-a36-vs-galaxy-a56/", "Galaxy A36 or A56: which should you buy?"), ("/guides/charger-in-box/", "Which phones come with a charger?"),
               ("/tvs/how-to-choose/", "What size TV for my room?"), ("/tvs/75-inch/", "How far to sit from a 75-inch TV"),
               ("/accessories/earbuds-20/eb12/", "OnePlus Buds Pro 3: what works with your phone?"))
    hindi = (("/hi/seo/battery-mah-vs-real-runtime.html", "5000 mAh बैटरी कितने घंटे चलती है?"), ("/hi/answers/galaxy-a36-vs-galaxy-a56/", "Samsung A36 या A56: कौन सा लें?"),
             ("/hi/guides/charger-in-box/", "किस फ़ोन के डिब्बे में चार्जर मिलता है?"), ("/hi/tvs/75-inch/", "75 इंच TV कितनी दूरी से देखें?"))
    items = lambda rows, lang="": "".join(f'<li><a href="{u}"{lang}>{esc(n)}</a></li>' for u, n in rows)
    for route, block in (("/", f'<section class="cw-topic" id="home-questions" aria-labelledby="homeQuestionsTitle"><h2 id="homeQuestionsTitle">Questions we can answer</h2><ul>{items(english)}{items(hindi[:1], " lang=" + chr(34) + "hi" + chr(34))}</ul></section>'),
                         ("/hi/", f'<section class="cw-topic" id="home-questions"><h2>इन सवालों के जवाब</h2><ul>{items(hindi)}</ul></section>')):
        path = _file(root, route)
        markup = path.read_text("utf-8")
        mark = markup.find('id="researchCategoriesTitle"') if route == "/" else markup.find("</main>")
        at = markup.rfind("<section", 0, mark) if route == "/" else mark
        if mark < 0 or at < 0:
            raise RuntimeError(f"No place for the question links on {route}")
        path.write_text((markup[:at] + block + markup[at:]).replace("</head>", STYLE + "</head>", 1), "utf-8")


def publish(root: Path) -> int:
    for hi in (False, True):
        tv75(root, hi)
        a36_a56(root, hi)
    tv_choose(root)
    battery(root)
    home_links(root)
    return 6

"""Straight answers on the eight hub pages Google has found but never opened.

Search Console's "Discovered - currently not indexed" export of 28 December
2026 lists both phone hubs, the Hindi homepage, three budget pages and the 43-
and 55-inch TV pages. Each one lists models; none said plainly which to look at
first. The answers here use the recorded specifications and dated store prices,
so a phone or TV leaves its row when its price goes stale or passes the budget.
Reasons and drawbacks are checked against those records by test_budget_picks.py.
"""
from __future__ import annotations

import re
from datetime import date
from html import escape
from pathlib import Path

from python.phone_fact_pages import day, rupees
from python.query_sections import CSS, NEEDS, Page, by_brand, by_need, file_of, out, spec, table, text, tv_cell, tv_rows

REVISED = "2026-12-28"
TCL = "https://tcl.com/in/en/blog/what-size-smart-tv-should-i-buy"
SONY = "https://www.playstation.com/en-in/support/hardware/ps5-4k-resolution-guide/"
MORE_CSS = """<style>.cwq thead th:last-child{width:auto}.cwq .mp-lead{font-size:1.06rem}.cwq .mp-pick td p{margin:0 0 .35rem}.mp-hero-p{margin:.6rem 0 0}</style>"""

# need, phone, why, who should skip it
UNDER_15 = (
    ("To keep it for years", "Samsung Galaxy F16 5G", "Six years of security updates from launch and a Full HD+ AMOLED screen.", "you play heavy games or keep many apps open; this version has 4 GB of RAM."),
    ("Better photos", "POCO M7 Pro 5G", "50 MP camera with OIS, which steadies low-light shots, plus an AMOLED screen and 45 W charging.", "delivery or a case would push you past ₹15,000."),
    ("Rain, dust and rough use", "realme 14x 5G", "Rated IP68 and IP69, with a 6,000 mAh battery and 45 W charging.", "you read small text a lot; the screen is HD+ LCD."),
    ("A quicker chip", "Infinix Note 50X 5G", "Dimensity 7300 Ultimate chip, 5,500 mAh battery and 45 W charging.", "you want a sharp screen; this one is HD+ LCD."),
    ("8 GB of RAM for the least money", "Moto G45 5G", "8 GB of physical RAM in the version we checked, with a Snapdragon 6s Gen 3 chip.", "you want long support or quick charging; it was launched with three years of security updates and charges at 18 W."),
)
UNDER_25 = (
    ("Most people", "Nothing Phone (3a)", "AMOLED screen, OIS camera, a 2× zoom lens and six years of security updates from launch.", "you need a charger in the box; there is none, and buying one can take the total past ₹25,000."),
    ("Games", "POCO X7 Pro 5G", "Dimensity 8400-Ultra chip, 6,550 mAh battery and 90 W charging.", "you want security updates for longer than four years from launch."),
    ("Saving money", "realme P3", "AMOLED 120 Hz screen, 8 GB of RAM, 6,000 mAh battery and 45 W charging.", "you want an ultrawide camera; it has none."),
    ("A big battery that fills fast", "OPPO K13 5G", "7,000 mAh battery with 80 W charging and an AMOLED screen.", "you want a camera with OIS, or security updates past three years from launch."),
)
HINDI = (
    (10000, "Samsung Galaxy F05", "25 W चार्जिंग और लॉन्च से 4 साल के सुरक्षा अपडेट", "आपको 5G चाहिए; यह 4G फ़ोन है"),
    (10000, "Lava Bold N2 Lite", "5000 mAh बैटरी और Android 15 Go", "आप कई ऐप या गेम चलाते हैं; इसमें 3 GB RAM है और यह 4G फ़ोन है"),
    (15000, "Samsung Galaxy F16 5G", "AMOLED स्क्रीन और लॉन्च से 6 साल के सुरक्षा अपडेट", "आप भारी गेम खेलते हैं; इसमें 4 GB RAM है"),
    (15000, "POCO M7 Pro 5G", "OIS कैमरा, AMOLED स्क्रीन और 45 W चार्जिंग", "डिलीवरी या कवर जोड़ने पर बजट ₹15,000 से ऊपर जाए"),
    (20000, "realme P3", "AMOLED स्क्रीन, 8 GB RAM और 6,000 mAh बैटरी", "आपको अल्ट्रावाइड कैमरा चाहिए"),
    (25000, "Nothing Phone (3a)", "OIS कैमरा, AMOLED स्क्रीन और लॉन्च से 6 साल के सुरक्षा अपडेट", "डिब्बे में अडैप्टर चाहिए; USB-C केबल है, लेकिन अडैप्टर नहीं"),
    (30000, "Samsung Galaxy M47 5G", "6,000 mAh बैटरी, OIS कैमरा और लॉन्च से 6 साल के सुरक्षा अपडेट", "आप घंटों भारी गेम खेलते हैं"),
)
BANDS = ((0, 10000), (10000, 15000), (15000, 20000), (20000, 25000), (25000, 30000), (30000, 40000), (40000, 60000))


def wrap(*sections) -> str:
    return '<div class="cwq">' + "".join(f'<section id="{i}"><h2>{escape(t)}</h2>{b}</section>' for i, t, b in (s for s in sections if s)) + "</div>"


def fits(pg: Page, name: str, cap: int) -> dict | None:
    phone = pg.phones.get(name)
    return phone if phone and pg.fresh(phone) and phone["p"][0] < cap else None


def picks(pg: Page, cap: int, rows) -> str:
    cells = [(escape(need), f"<p>{pg.row(phone)}</p><p>{escape(why)}</p><p><strong>Skip it if</strong> {escape(skip)}</p>")
             for need, name, why, skip in rows if (phone := fits(pg, name, cap))]
    return table(("You want", "Look at this first"), cells).replace("<table>", '<table class="mp-pick">') if len(cells) > 1 else ""


def lead(words: str) -> str:
    return f'<p class="mp-lead"><strong>Short answer:</strong> {words}</p>'


NOTE = "<p><small>The day we saw each price is beside it. We chose these from specifications and have not used the phones ourselves. Check today’s price, stock and seller before you pay.</small></p>"


def band_name(low: int, high: int) -> str:
    return f"Under {rupees(high)}" if not low else f"{rupees(low)}–{rupees(high)}"


def what_money_buys(pg: Page):
    """Share of the phones we could price that have each feature, one row per budget."""
    tests = (("8 GB of RAM or more", None, lambda p: int(re.match(r"(\d+) ?GB", p["p"][3]).group(1)) >= 8), ("6,000 mAh or more", "mah", lambda p: spec(p, "mah") >= 6000), ("45 W or faster", "w", lambda p: spec(p, "w") >= 45))
    rows = []
    for low, high in BANDS:
        group, cells = pg.under(high, low), []
        if len(group) < 4:
            continue
        for _, key, test in tests:
            known = [p for p in group if ((p.get("s") or {}).get(key) not in (None, "") if key else re.match(r"\d+ ?GB RAM /", p["p"][3] or ""))]
            cells.append(f"{sum(bool(test(p)) for p in known)} of {len(known)}" if len(known) >= 4 else "Too few known")
        rows.append((band_name(low, high), *cells))
    if len(rows) < 3:
        return None
    return ("mp-bands", "What does each budget get you?", table(("Budget", *(t[0] for t in tests)), rows)
            + "<p>“3 of 10” means we know that figure for 10 phones in the budget and 3 have it. RAM is that of the version we priced. The table counts phones on this site with a price seen in the last 30 days, not every phone on sale.</p>")


START = (("a tight limit of ₹10,000", "/seo/phones-under-10000.html", "phones under ₹10,000"), ("₹10,000 to ₹15,000", "/phones/under-15000/", "phones under ₹15,000"),
         ("₹15,000 to ₹20,000", "/seo/phones-under-20000.html", "phones under ₹20,000"), ("₹20,000 to ₹25,000", "/phones/under-25000/", "phones under ₹25,000"),
         ("₹25,000 to ₹30,000", "/answers/5g-mobile-under-30000/", "5G phones under ₹30,000"))


def phones_hub(pg: Page) -> str:
    links = "".join(f'<li>For {a}: <a href="{u}">{b}</a></li>' for a, u, b in START if file_of(pg.root, u).is_file())
    return wrap(("answer-first", "Which phone should you look at first?",
                 lead("fix your budget, then pick the one thing you will not give up: battery, camera, screen or years of updates.")
                 + f"<ul>{links}</ul><p>Already have two or three names? <a href=\"/phones/all/\">Tick them in the full list</a> to compare them side by side.</p>"), what_money_buys(pg))


def cheapest(pg: Page):
    wants = (("5G", lambda p: "5G" in p["n"] or text(p, "net").startswith("5G")), ("AMOLED screen", lambda p: "AMOLED" in text(p, "panel")), ("Camera with OIS", lambda p: text(p, "ois") == "YES"),
             ("IP68 water rating", lambda p: "IP68" in text(p, "ip")), ("6 years or more of security updates", lambda p: spec(p, "sec") >= 6), ("7,000 mAh battery or bigger", lambda p: spec(p, "mah") >= 7000),
             ("8 GB RAM + 256 GB", NEEDS[0][2]), ("80 W charging or faster", lambda p: spec(p, "w") >= 80), ("Small phone, 6.4 inches or less", lambda p: 0 < spec(p, "inch") <= 6.4))
    rows = [(label, "<br>".join(pg.row(p) for p in found[::-1][:2])) for label, test in wants if (found := pg.under(10 ** 7, 0, test))]
    return ("answer-first", "Cheapest phone with each feature", table(("You want", "Lowest prices we saw"), rows)
            + "<p><small>Two phones a row, cheapest first. RAM/storage and the day we saw the price are beside each one. Only prices from the last 30 days count, and a phone whose maker does not state the feature is left out.</small></p>") if len(rows) > 3 else None


def twenty(pg: Page) -> str:
    chain = [(cap, fits(pg, name, cap), why) for cap, name, why in (
        (15000, "Samsung Galaxy F16 5G", "Six years of security updates and an AMOLED screen, with 4 GB of RAM"), (20000, "realme P3", "8 GB of RAM, a 6,000 mAh battery and 45 W charging, still with AMOLED"),
        (25000, "Nothing Phone (3a)", "Adds OIS, a zoom lens and six years of security updates; no charger in the box"))]
    best = chain[1][1]
    water = ('It is also rated IP66, IP68 and IP69 against water. That helps in rain or an accidental dip, but realme’s warranty does not cover water damage. <a href="/answers/paani-se-bachne-wala-phone-under-30000/">Water-protected phones by budget</a>.'
             if best and all(r in text(best, "ip") for r in ("IP66", "IP68", "IP69")) else "")
    words = (f'for most people, the {pg.link(best)}: AMOLED screen, 8 GB of RAM and a 6,000 mAh battery for {rupees(best["p"][0])} on {day(best["p"][2], False)}. {water} ' if best else "start with the one feature you need most. ")
    stretch = ("mp-stretch", "Is it worth going up or down one budget?", table(("Budget", "Phone and what changes"), [(f"Under {rupees(cap)}", f"{pg.row(p)}<br>{why}") for cap, p, why in chain if p])
               + "<p>Go down if you mainly call, message and watch videos. Go up only for a better camera or if you will keep the phone for five years or more.</p>") if all(p for _, p, _ in chain) else None
    need = by_need(pg, 20000)
    return wrap(("answer-first", "Which phone should you buy under ₹20,000?", lead(words + 'Need another reason to choose? Use the table below, or read <a href="/answers/5g-mobile-under-20000/">our five 5G picks and who should skip each</a>.') + NOTE), need, stretch, by_brand(pg, 20000))


def screen(inch: int) -> tuple[int, int]:
    return round(inch * .8716 * 2.54), round(inch * .4903 * 2.54)


# use, model code, why, limit
TV43 = (("Everyday 4K TV", "UA43UE81AFULXL", "4K, HDR10+ and three HDMI ports.", "The screen runs at 60 Hz, so it is not for 120 fps games."),
        ("Lowest price", "L43MB-AFIN", "Google TV with a 60 Hz screen.", "It is Full HD, not 4K, and has two HDMI ports. A set-top box and a soundbar fill both."),)
TV55 = (("Lowest price for 4K", "55P6L", "4K with Dolby Vision and Google TV.", "The screen is 60 Hz with three HDMI ports, by store listings, so it is not for 120 fps games."),
        ("Bright room on a budget", "L55MC-FSMIN", "QD Mini-LED backlight, HDR10+ and an eARC port for a soundbar.", "The screen is 60 Hz; “DLG 120 Hz” on the box is not a native 120 Hz screen."),
        ("PS5 or Xbox", "55C6K", "144 Hz screen that accepts 4K up to 144 Hz.", "TCL India does not number the fast HDMI port, so confirm it on the unit."),
        ("Films in a dark room", "OLED55C6PLA", "OLED, so black areas switch off fully. Four HDMI ports take 4K at 120 Hz.", "It costs far more than the others here."))


def tv_picks(pg: Page, size: int, rows) -> str:
    seen = {r["n"].split(" ", 1)[1]: r for r in tv_rows(pg) if r["size"] == size}
    return table(("You want", "Look at this first"), [(need, f"<p>{tv_cell(pg, seen[code])}</p><p>{why}</p><p><strong>Know this:</strong> {limit}</p>") for need, code, why, limit in rows if code in seen]).replace("<table>", '<table class="mp-pick">')


def tv(pg: Page, size: int) -> str:
    rows = [r for r in tv_rows(pg) if r["size"] == size]
    w, h = screen(size)
    price = f'Prices we saw run from {rupees(rows[0]["p"][0])} to {rupees(rows[-1]["p"][0])}. ' if len(rows) > 1 else ""
    ps5 = out(SONY, "Sony’s PS5 guide")
    guide = out(TCL, "TCL India’s size guide")
    if size == 43:
        first = lead(f"buy a 43-inch TV if you sit about 5 to 7 ft away, as in most bedrooms and small living rooms. From 8 ft, go for <a href=\"/tvs/55-inch/\">55 inches</a>. {price}")
        asked = (("mp-room", "Is a 43-inch TV big enough for a living room?", f"<p>Yes, if the sofa is up to about 7 ft from the screen. Farther back, subtitles and cricket scores look small. For a bedroom it is rarely too big: {guide} allows 4K at this size from 4.3 ft and Full HD from 5.4 ft.</p>"),
                 ("mp-43v55", "43 or 55 inch: how big is the difference?", f"<p>A 55-inch picture is {screen(55)[0]} × {screen(55)[1]} cm against {w} × {h} cm, so about 64% more area. Tape both sizes on your wall and look from your seat. If the wall or cabinet has less than 125 cm free, 43 or 50 inches is the safer choice.</p>"),
                 ("mp-ps5", "Is a 43-inch TV good for PS5?", f"<p>Yes, for normal play at 60 frames a second. None of the 43-inch TVs we list has a confirmed 120 Hz screen, so games will not show their 120 fps modes. {ps5} says those need a TV with 4K 120 Hz support and an HDMI 2.1 port. For that, see our <a href=\"/tvs/55-inch/\">55-inch</a> or <a href=\"/tvs/42-inch/\">42-inch</a> pages.</p>"))
        return wrap(("answer-first", "Which 43-inch TV should you buy?", first + tv_picks(pg, 43, TV43) + "<p><small>Chosen from maker specifications and dated prices; we have not tested these TVs.</small></p>"), *asked)
    first = lead(f"buy a 55-inch TV if you sit about 7 to 9 ft away. Pick Mini-LED for a bright room, OLED for a dark one, and a true 120 Hz screen only if you own a console. {price}")
    asked = (("mp-room", "Is 55 inches too big for my room?", f"<p>Usually not from 7 ft. {guide} allows 4K at this size from 5.5 ft. Measure the furniture too: the picture alone is {w} cm wide, and many stands need a cabinet about as wide as the TV. Below 6 ft, a <a href=\"/tvs/43-inch/\">43-inch TV</a> is more comfortable.</p>"),
             ("mp-120", "Does a 55-inch TV need 120 Hz?", f"<p>Not for DTH, YouTube or films. It matters for a PS5 or Xbox. {ps5} asks for a TV with 4K 120 Hz support, an HDMI 2.1 port and an Ultra High Speed cable. “MEMC”, “DLG” and “Motion Rate” numbers on the box are not the screen’s real refresh rate.</p>"),
             ("mp-power", "How much electricity will it use?", "<p>Read the BEE star label on the exact model: it prints units a year for a fixed number of viewing hours. Multiply that by your rate for one unit. For example, 100 units a year at ₹8 a unit is ₹800. Bright picture modes use more. We do not give one figure for all 55-inch TVs because models differ.</p>"))
    return wrap(("answer-first", "Which 55-inch TV should you buy?", first + tv_picks(pg, 55, TV55) + "<p><small>Chosen from maker specifications and dated prices; we have not tested these TVs.</small></p>"), *asked)


def first_in_stock(pg: Page, picks) -> list:
    """One phone a budget: the next choice steps in when the first has no fresh price or shows only Notify Me."""
    from python.buyer_tools import guide_phone
    rows = {}
    for cap, name, *words in picks:
        phone = fits(pg, name, cap)
        phone = phone and guide_phone(phone)
        if phone and cap not in rows and phone["p"][0] < cap and not phone.get("guide_listing", {}).get("notify"):
            rows[cap] = (cap, phone, words)
    return list(rows.values())


def hindi_home(pg: Page) -> str:
    rows = [(f"{rupees(cap)} तक", f"{pg.row(phone)}<br>{escape(why)}<br><strong>न लें अगर</strong> {escape(skip)}") for cap, phone, (why, skip) in first_in_stock(pg, HINDI)]
    return wrap(("budget-picks", "किस बजट में पहले कौन सा फ़ोन देखें?", table(("बजट", "फ़ोन और हमारा देखा दाम"), rows)
                 + "<p><small>पसंद स्पेसिफिकेशन से है; हमने ये फ़ोन ख़ुद नहीं चलाए। आज का दाम और स्टॉक दुकान पर देख लें।</small></p>")) if len(rows) > 2 else ""


def once(markup: str, pattern: str, new, what: str) -> str:
    markup, n = re.subn(pattern, new, markup, count=1, flags=re.S)
    if not n:
        raise RuntimeError(f"Main pages: {what} not found")
    return markup


def before(markup: str, pattern: str, block: str) -> str:
    return once(markup, pattern, lambda m: block + m.group(0), pattern)


def head(markup: str, title: str = "", about: str = "", h1: str = "") -> str:
    """Title, description and headline, also where social cards and schema repeat them."""
    if h1:
        old = re.search(r"<h1[^>]*>(.*?)</h1>", markup, re.S).group(1)
        markup = markup.replace(f">{old}</h1>", f">{escape(h1)}</h1>", 1)
        if len(old) > 12:
            markup = markup.replace(f'"headline":"{old}"', f'"headline":"{h1}"').replace(f'"headline": "{old}"', f'"headline": "{h1}"')
    if title:
        markup = once(markup, r"<title>.*?</title>", f"<title>{escape(title)}</title>", "title")
        markup = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)title" content=")[^"]*', lambda m: m.group(1) + escape(title, quote=True), markup)
    if about:
        markup = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)?description" content=")[^"]*', lambda m: m.group(1) + escape(about, quote=True), markup)
    markup = re.sub(r'("dateModified"\s*:\s*")\d{4}-\d\d-\d\d', lambda m: m.group(1) + REVISED, markup)
    return markup.replace("</head>", ("" if ".cwq{" in markup else CSS) + MORE_CSS + "</head>", 1)


def drop_stale_lanes(pg: Page, markup: str, cap: int) -> str:
    """A band card goes when a newer check of the same phone and memory is above the band."""
    size = lambda s: re.findall(r"(\d+) ?GB", s)[:2]

    def keep(m):
        name = re.search(r"<h3[^>]*>(.*?)</h3>", m.group(0), re.S)
        phone = pg.phones.get(re.sub(r"<[^>]+>", "", name.group(1)).strip()) if name else None
        memory = re.search(r"\d+ GB RAM / \d+ GB", m.group(0))
        same = phone and phone.get("p") and memory and size(memory.group(0)) == size(phone["p"][3] or "")
        return "" if same and phone["p"][0] >= cap else m.group(0)
    return re.sub(r'<article class="budget-lane-card".*?</article>', keep, markup, flags=re.S)


def publish(root: Path, today: date | None = None) -> int:
    today = today or date.today()
    pg = Page(root, False, today)
    done = []

    def save(route, change):
        path = file_of(root, route)
        path.write_text(change(path.read_text("utf-8")), "utf-8")
        done.append(route)

    def all_phones(m):
        count = re.search(r"All (\d+) phones", m).group(1)
        block = cheapest(pg)
        m = head(m, f"All {count} phones in India compared: price, battery, camera",
                 f"Search and compare {count} phones sold in India. See the cheapest with 5G, AMOLED, OIS, IP68 or long updates, with maker specs and dated prices.", f"Compare all {count} phones in India")
        return before(m, r'<nav class="repo-brands"', wrap(block) if block else "")

    def fifteen(m):
        rows = picks(pg, 15000, UNDER_15)
        best = fits(pg, "Samsung Galaxy F16 5G", 15000)
        words = lead(f'for most people, the {pg.link(best)}, seen at {rupees(best["p"][0])} on {day(best["p"][2], False)}. It gets six years of security updates from launch; no phone we list at this price promises more.') if best else ""
        m = head(m, "Best phones under ₹15,000 in India: 5 picks by need", "Five phones under ₹15,000 for five needs: long updates, photos, rough use, speed and 8 GB RAM. Each says who should skip it, with dated prices.", "Best phones under ₹15,000 in India")
        m = m.replace("Our four editorial picks — which one suits you?", "Four phones compared in detail").replace("These four are the editorial comparison set for this guide.", "Four phones are then compared line by line.")
        return before(m, r'<nav aria-label="On this page" class="cw-u15-jump"', wrap(("answer-first", "Which phone should you buy under ₹15,000?", words + rows + NOTE), by_brand(pg, 15000)))

    def under_twenty(m):
        m = head(m, "Best phones under ₹20,000 in India: by battery, camera, brand", "Which phone to buy under ₹20,000: a short answer, then phones by battery, AMOLED, OIS, 256 GB and brand, with the price and date we saw.")
        # An older shortlist here still held a phone above ₹20,000 and prices without a date.
        m = once(m, r'<section class="cw-rank-answer" id="top-15-20".*?</section>', "", "old shortlist")
        m = once(m, r"<p>Short answer: start with the exact RAM/storage variant.*?</p>", '<p class="mp-hero-p">A quick answer first, then phones by need and by brand. Every price shows the store check date.</p>', "old short answer")
        for title in ("Jump to a related search", "Shortlist comparison", "Source-backed phones for this query", "How Coupon World labels this list", "Manufacturer links used in this research"):
            m = once(m, rf'<section[^>]*>\s*<h2>{re.escape(title)}</h2>.*?</section>', "", title)
        m = m.replace("Updated 2026-12-04", f"Updated {REVISED}")
        return before(drop_stale_lanes(pg, m, 20000), r'<section class="budget-lanes" id="budget-band"', twenty(pg))

    def twenty_five(m):
        best = fits(pg, "Nothing Phone (3a)", 25000)
        words = lead(f'for most people, the {pg.link(best)}, seen at {rupees(best["p"][0])} on {day(best["p"][2], False)}. For games take the POCO X7 Pro; to save money take the realme P3.') if best else ""
        m = head(m, "", "Which phone to buy under ₹25,000 in India: a short answer, picks for games, battery and saving money, who should skip each, and dated prices.")
        m = once(m, r"Guide revised 11 December 2026", "Guide revised 28 December 2026", "review date")
        m = before(m, r'<nav class="cw-u15-jump"', wrap(("answer-first", "Which phone should you buy under ₹25,000?", words + picks(pg, 25000, UNDER_25) + NOTE)))
        more = wrap(by_need(pg, 25000), by_brand(pg, 25000))
        return before(m, r'<section id="u25-cost"', more)

    def hub(m):
        m = head(m, "Phones in India: what each budget gets you, specs of 50 models", "See what each phone budget gets you in India, from 8 GB RAM to 6,000 mAh, then compare 50 phones by brand with maker sources.", "Phones in India: specs and what each budget gets you")
        return before(m, r'<section id="browse-phones"', phones_hub(pg))

    def tv_page(size):
        about = {43: "Which 43-inch TV to buy in India: the right distance, Full HD or 4K, PS5, and 14 models compared with dated prices.",
                 55: "Which 55-inch TV to buy in India: picks for bright rooms, films, PS5 and low price, the right distance, and 22 models compared."}[size]

        def change(m):
            count = re.search(r"Below are (\d+) models", m).group(1)
            m = head(m, f"Which {size}-inch TV to buy in India: {count} models compared", re.sub(r"\d+ models", f"{count} models", about), f"Which {size}-inch TV should you buy in India?")
            return once(m, r"(<p>(?:(?!</p>).)*?Below are \d+ models(?:(?!</p>).)*</p>)", lambda x: tv(pg, size) + x.group(1), "TV introduction")
        return change

    for route, change in (("/phones/", hub), ("/phones/all/", all_phones), ("/phones/under-15000/", fifteen), ("/seo/phones-under-20000.html", under_twenty),
                          ("/phones/under-25000/", twenty_five), ("/tvs/43-inch/", tv_page(43)), ("/tvs/55-inch/", tv_page(55))):
        save(route, change)
    redate(root, done)
    return len(done)


def publish_hindi_home(root: Path, today: date | None = None) -> bool:
    """After the homepage boxes are built: one table under them, so the boxes stay as they are."""
    path = root / "hi/index.html"
    markup, block = path.read_text("utf-8"), hindi_home(Page(root, True, today or date.today()))
    end = markup.index("</nav>", markup.index('id="home-boxes"')) + len("</nav>")
    if block:
        path.write_text(head(markup[:end] + block + markup[end:]), "utf-8")
        redate(root, ["/hi/"])
    return bool(block)


def redate(root: Path, routes) -> None:
    xml = (root / "sitemap.xml").read_text("utf-8")
    for route in routes:
        xml = re.sub(rf"(loc>https://coupon-world\.in{re.escape(route)}</(?:\w+:)?loc>\s*<(?:\w+:)?lastmod>)([\d-]+)", lambda m: m.group(1) + max(m.group(2), REVISED), xml)
    (root / "sitemap.xml").write_text(xml, "utf-8")

"""A compact, source-linked treatment of the existing English Galaxy A37 page only."""
from datetime import date, datetime
from html import escape
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

from html.parser import HTMLParser
from xml.etree import ElementTree as ET

ROUTE = "phones/samsung-galaxy-a37-5g/index.html"
KEY = "samsung|galaxy a37 5g"
IST = ZoneInfo("Asia/Kolkata")
PHOTO = "/assets/phone-photos/samsung-galaxy-a37-5g.jpg"
SPEC = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a37-5g-awesome-charcoal-128gb-sm-a376ezadins/"
NEWS = "https://news.samsung.com/in/samsung-unveils-galaxy-a57-5g-and-galaxy-a37-5g-packing-pro-level-features-in-camera-and-ai"
MODELS = "https://news.samsung.com/in/galaxy-a57-5g-and-a37-5g-give-young-users-ai-tools-for-photo-editing-productivity-and-social-media"
LAUNCH = "https://www.livemint.com/technology/gadgets/samsung-reveals-galaxy-a37-a57-india-price-check-launch-offers-specificiations-and-more-11774501179677.html"
SALE = "https://www.gadgets360.com/mobiles/news/samsung-galaxy-a57-5g-galaxy-a37-5g-sale-in-india-begins-price-offers-11337384"
SAMSUNG = "https://www.samsung.com/in/smartphones/galaxy-a37/buy/"
RELIANCE = "https://www.reliancedigital.in/product/samsung-galaxy-a37-5g-128-gb-8-gb-ram-awesome-charcoal-mobile-phone-mnacdv-9995156"
REVIEW = "https://www.91mobiles.com/reviews/samsung-galaxy-a37-review/"
LAB = "https://www.notebookcheck.net/Strong-but-the-competition-isn-t-sleeping-Samsung-Galaxy-A37-5G-review.1328741.0.html"
HEAT = "https://www.samsung.com/in/support/mobile-devices/what-to-do-when-your-samsung-galaxy-device-heats-up-while-in-use/"
DRAIN = "https://www.samsung.com/in/support/mobile-devices/what-to-do-when-your-samsung-galaxy-device-battery-drains-faster/"
HEAT_THREAD = "https://r2.community.samsung.com/t5/Galaxy-A/My-new-A37-Phone-is-getting-heat-up-soon-Why/m-p/22295734/highlight/true"
DRAIN_THREAD = "https://r2.community.samsung.com/t5/Samsung-Health/Battry-drain-Problem-galaxy-a37/m-p/22474345"
CHARGE = "https://www.samsung.com/us/support/answer/ANS10010499/"
WARRANTY = "https://www.samsung.com/in/support/warranty/"
CHECK_DAY = date(2026, 12, 24)
# Only the exact India 8/128 GB Awesome Charcoal listings belong in this comparison.
PRODUCTS = {
    "Amazon": ("B0GS1FKBS9", "https://www.amazon.in/dp/B0GS1FKBS9?tag=guru07cc-21"),
    "Flipkart": ("MOBHHENSZADTY7KP", "https://www.flipkart.com/-/p/-?pid=MOBHHENSZADTY7KP"),
    "Croma": ("322130", "https://www.croma.com/samsung-galaxy-a37-5g-8gb-ram-128gb-awesome-charcoal-/p/322130"),
}


def link(url, text, store=False):
    rel = "sponsored nofollow noopener noreferrer" if store else "noopener noreferrer"
    return f'<a href="{escape(url, quote=True)}" rel="{rel}">{escape(text)}</a>'


def stamp(day):
    return f'<time datetime="{day.isoformat()}">{day.day} {day:%b %Y}</time>'


def offers(snapshot, now):
    """Keep the two manual observations dated. A later build alone never refreshes them."""
    rows = [(CHECK_DAY, 48999, "Samsung India", SAMSUNG, ""),
            (CHECK_DAY, 48999, "Reliance Digital", RELIANCE, "")]
    saved = snapshot.get("stores", {}).get(KEY, {})
    for store, (pid, url) in PRODUCTS.items():
        candidates = []
        for item in saved.get(store, {}).get("offers", []):
            if (str(item.get("retailer_product_id")) != pid or item.get("availability") != "in_stock"
                    or item.get("currency") != "INR" or item.get("conditional_price")
                    or item.get("variant") != "8GB RAM / 128GB · Awesome Charcoal"
                    or str(item.get("pincode")) != "110001"):
                continue
            try:
                when = datetime.fromisoformat(item["observed_at"])
            except (KeyError, TypeError, ValueError):
                continue
            if when.tzinfo is None or when > now:
                continue
            amount = item.get("price")
            if type(amount) not in (int, float) or not 0 < amount < 200000 or int(amount) != amount:
                continue
            if when.astimezone(IST).date() >= CHECK_DAY:
                candidates.append((when, int(amount)))
        if candidates:
            when, value = max(candidates)
            rows.append((when.astimezone(IST).date(), value, store, url, "PIN 110001"))
    return sorted(rows, key=lambda r: (-r[0].toordinal(), r[1]))


def price_panel(rows, searches):
    d, amount, vendor, _, pin = rows[0]
    diff = amount - 41999
    change = f'₹{abs(diff):,} {"above" if diff > 0 else "below"}' if diff else "the same as"
    choices = []
    for day, price, name, url, location in rows:
        where = f" · {location}" if location else ""
        choices.append(f'<li>{link(url, name + " ↗", True)}<strong>₹{price:,}</strong>'
                       f'<small>Checked {stamp(day)}{where}</small></li>')
    links = [link(url, name + " ↗", True) for name, (_, url) in PRODUCTS.items()
             if name not in {r[2] for r in rows}]
    return f"""<section id="buyer-retailers"><h3>8 GB + 128 GB · Awesome Charcoal</h3>
<p>Match <strong>SM-A376EZADINS</strong> and your delivery PIN. The first price is the lowest from the most recent day shown.</p>
<div id="cw-dated-phone-prices" aria-labelledby="cw-dated-phone-prices-title">
<h4 id="cw-dated-phone-prices-title">Store prices in India</h4>
<ul class="a37-prices">{''.join(choices)}</ul></div>
<p>The {vendor} listing was <strong>{change}</strong> the launch price of ₹41,999 for the same memory configuration. Compare the total before exchange or card discounts.</p>
{('<p>Check another store · ' + ' · '.join(links) + '</p>') if links else ''}
<p class="a37-hint">Some stores open a different colour or the 256 GB option. Check the selected memory before comparing prices.</p>
<details><summary>Launch record and store searches</summary>
<p>Samsung India published its announcement on {link(NEWS, "26 March 2026")}. {link(LAUNCH, "Mint")} reported the 8 GB + 128 GB price of ₹41,999. {link(SALE, "Gadgets 360")} confirmed the sale price on 10 April.</p>
<p>{link(SPEC,"Samsung India model page")} · {link(MODELS,"India variants")}</p>
{searches}</details></section>"""


def issues():
    return f"""<p>These are questions from owners and observations from reviews. Individual reports cannot tell us how common a problem is.</p>
<details><summary>The phone feels hot during setup or charging</summary>
<p>Pause games, camera use and downloads. If the phone gets hot while charging, disconnect it and let it cool naturally. Check the cable and charger before trying again. If the warning recurs, contact Samsung support.</p>
<p>{link(HEAT_THREAD,"Owner question")} · {link(HEAT,"Samsung India guidance")}</p></details>
<details><summary>The battery drains quickly after switching phones</summary>
<p>Initial setup and app restoration can temporarily increase consumption. Open Settings → Battery and look for high background use. Compare another day after setup finishes. Restricting a messaging app can delay alerts.</p>
<p>{link(DRAIN_THREAD,"Owner question")} · {link(DRAIN,"Samsung India battery help")}</p></details>
<details><summary>Zoomed pictures lose detail</summary>
<p>The A37 has a main, an ultrawide and a macro camera. Its 10× zoom is digital. Try the main camera at 1× in daylight before judging sharpness. If a dedicated zoom lens matters, this model lacks one.</p>
<p>{link(SPEC,"Samsung camera specifications")} · {link(LAB,"Notebookcheck camera tests")}</p></details>
<details><summary>Games feel less smooth than scrolling</summary>
<p>The screen can refresh at 120 Hz. Games set their own frame rates. Try the same game for 15 minutes at your usual graphics setting and check whether it stays smooth. 91mobiles found the A37 better suited to everyday use than demanding workloads.</p>
<p>{link(REVIEW,"91mobiles India review")} · {link(LAB,"Notebookcheck performance tests")}</p></details>
<details><summary>Charging takes longer than expected</summary>
<p>45 W is the peak supported power. Check the adapter and cable for Super Fast Charging 2.0 compatibility. The wall adapter is sold separately. Compare charging progress at a similar starting percentage with the display off.</p>
<p>{link(CHARGE,"Charging support")} · {link(SAMSUNG,"Box contents")}</p></details>"""

GLOBAL = "https://news.samsung.com/global/samsung-unveils-galaxy-a57-5g-and-galaxy-a37-5g-packing-pro-level-features-at-awesome-price"

# Original answers. Community discussions supply questions, never defect rates.
FAQ = (
    ("Is 128 GB enough, or should I buy 256 GB?",
     "Samsung lists 105 GB of available storage on the 128 GB model. Check how much your current phone uses. If it already holds 90 GB, that leaves about 15 GB before new downloads. There is no microSD slot.",
     ((SPEC, "Samsung India"), (LAB, "Storage review"))),
    ("Does the box include a 45 W charger?",
     "No. Samsung lists the phone, a data cable and a SIM ejector. Factor in a compatible wall adapter if you do not have one. Charging power can reach 45 W with compatible equipment.",
     ((SAMSUNG, "Box contents"), (CHARGE, "Charging requirements"))),
    ("Can I use two SIMs or an eSIM in India?",
     "Samsung lists two physical nano-SIM slots on the Indian SM-A376EZADINS. Its specifications do not list eSIM. Check this exact model before moving an eSIM-only plan.",
     ((SPEC, "India SIM details"),)),
    ("How long will Samsung support this phone?",
     "Samsung lists security support through 31 March 2032 and up to six generations of Android upgrades. Buying later does not restart that period.",
     ((SPEC, "Security end date"), (NEWS, "Update policy"))),
    ("Which camera should I use for photos and video?",
     "Use the stabilised 50 MP main camera for most photos, the 8 MP ultrawide when you cannot step back and the 5 MP macro for close detail. Video tops out at 4K at 30 fps. There is no dedicated telephoto lens.",
     ((SPEC, "Camera specifications"), (REVIEW, "Camera review"))),
    ("Can I take it swimming because it has IP68?",
     "No. The rating covers a controlled test in fresh water up to 1.5 metres for up to 30 minutes. Avoid seawater and pools. Check the warranty terms before assuming liquid damage is covered.",
     ((SPEC, "IP68 test conditions"), (WARRANTY, "Warranty terms"))),
    ("Does 12 GB of RAM give me more storage?",
     "The 8 GB + 256 GB and 12 GB + 256 GB versions store the same amount. Extra RAM is useful if you switch between large apps. Pick the storage size first.",
     ((MODELS, "India configurations"),)),
    ("Will the battery last two days?",
     "Samsung’s estimate depends on its usage test. In its review, 91mobiles comfortably got through a day. Expect different results with long camera sessions, navigation or weak 5G coverage.",
     ((SPEC, "Samsung test conditions"), (REVIEW, "Independent review"))),
    ("Is the 120 Hz screen enough for high-frame-rate gaming?",
     "120 Hz is the display limit. The game, graphics settings and processor determine how many frames it can produce. Try your most demanding game before buying.",
     ((LAB, "Performance review"), (SPEC, "Refresh rate"))),
    ("Does the phone support NFC and Wi-Fi 6?",
     "Yes. Samsung lists NFC and dual-band Wi-Fi 6. Contactless payment also depends on your bank, card and wallet app.",
     ((SPEC, "Connectivity"),)),
    ("Can I connect a wired headset or use DeX?",
     "Samsung lists USB-C for wired audio and no DeX support. If you use a 3.5 mm headset, check that your USB-C audio adapter is compatible.",
     ((SPEC, "Ports and services"),)),
    ("What should I verify when my order arrives?",
     "Match the model code, colour and memory on the box to the order and invoice. Confirm seller warranty terms and keep the invoice. Follow the store’s opening and damage-reporting procedure.",
     ((SPEC, "Model details"), (WARRANTY, "Samsung India warranty"))),
    ("When did the A37 arrive in India?",
     "Samsung unveiled the series globally on 25 March 2026. Samsung India published its announcement on 26 March. Indian retail sales began on 10 April. The base model launched at ₹41,999.",
     ((GLOBAL, "Global announcement"), (NEWS, "Samsung India"), (SALE, "India sale"))),
)


def questions():
    def item(row):
        question, answer, refs = row
        sources = " · ".join(link(*x) for x in refs)
        return (f'<details class="a37-question"><summary>{escape(question)}</summary>'
                f'<p>{escape(answer)}</p><p class="a37-refs">{sources}</p></details>')
    return f"""<section id="buyer-faq"><h3>Questions &amp; answers from the internet</h3>
<p>We grouped questions from online owner discussions, product pages and reviews to help you decide. Open a question to see our answer and its sources.</p>
<label class="a37-search" hidden>Search all {len(FAQ)} questions
<input type="search" placeholder="Try charger, eSIM or camera" autocomplete="off" id="a37-query"></label>
<p class="a37-count" role="status"></p>
<div class="a37-first">{''.join(map(item, FAQ[:5]))}</div>
<details class="a37-more"><summary>Show {len(FAQ)-5} more questions</summary>
{''.join(map(item, FAQ[5:]))}</details></section>"""


class MainTree(HTMLParser):
    """Read the site's own generated, explicitly closed HTML using only the standard library."""
    VOID = frozenset("area base br col embed hr img input link meta param source track wbr".split())

    def __init__(self, source):
        super().__init__()
        self.tree = ET.TreeBuilder()
        self.feed(source)
        self.close()
        self.root = self.tree.close()

    def handle_starttag(self, tag, attrs):
        self.tree.start(tag, {name: value or "" for name, value in attrs})
        if tag in self.VOID:
            self.tree.end(tag)

    def handle_endtag(self, tag):
        if tag not in self.VOID:
            self.tree.end(tag)

    def handle_data(self, value):
        self.tree.data(value)


def markup(node):
    return ET.tostring(node, method="html", encoding="unicode")


def complete_specs(sheet):
    """Use the production spec ledger and preserve every original evidence link."""
    outer = sheet.find('.//div[@class="cw-spec-sheet"]')
    # The outer control already expands the full sheet. Keep the inner group structure.
    for details in outer.findall('./details'):
        inner = details.find('./div[@class="spec-sheet"]')
        if inner is not None:
            outer.insert(list(outer).index(details), inner)
            outer.remove(details)
    extras = {
        "performance": [("Storage available", "105 GB on the 128 GB version before your own files")],
        "display": [("Panel", "6.7-inch Super AMOLED, 16 million colours")],
        "camera": [("Lens apertures", "Main f/1.8, ultrawide f/2.2, macro f/2.4"),
                   ("Selfie lens", "12 MP, f/2.2, fixed focus, no OIS"),
                   ("Zoom and slow motion", "Up to 10× digital zoom and HD slow motion at 240 fps")],
        "software": [("At launch", "Android 16 with One UI 8.5"), ("Desktop mode", "Samsung DeX is not supported")],
        "connectivity": [("5G bands in India", "n1, n3, n5, n7, n8, n20, n28, n38, n40, n41, n66, n77, n78"),
                         ("4G LTE bands", "B1, B2, B3, B4, B5, B7, B8, B12, B17, B20, B25, B26, B28, B38, B40, B41, B66"),
                         ("Wired audio", "USB-C")],
        "build": [("Front glass", "Corning Gorilla Glass Victus+"), ("Water and dust rating", "IP68 under laboratory conditions")],
    }
    for group, rows in extras.items():
        section = next(s for s in outer.iter("section") if "spec-group-" + group in s.get("class", "").split())
        ul = section.find("./ul")
        present = {x.text.strip().casefold() for x in ul.findall('./li/span') if x.text}
        for title, value in rows:
            if title.casefold() in present:
                continue
            ref = NEWS if title == "At launch" else SPEC
            row = ET.SubElement(ul, "li")
            ET.SubElement(row, "span").text = title
            strong = ET.SubElement(row, "strong")
            strong.text = value + " "
            ET.SubElement(strong, "a", {"class": "spec-source-mark", "href": ref,
                "aria-label": "Samsung source for " + title, "target": "_blank", "rel": "noopener noreferrer"}).text = "↗"
    for row in outer.findall('.//li[span="Reviewed India configuration"]/strong'):
        row.text = "8 GB RAM and 128 GB storage on SM-A376EZADINS. "
    for title in sheet.findall('./h2'):
        sheet.remove(title)
    return (f'<p>India model SM-A376EZADINS. Each arrow opens the source for that row. '
            f'{link(SPEC,"Samsung India specifications")} · {link(NEWS,"Launch software")} · '
            f'{link(MODELS,"Memory options")}</p>' + markup(sheet))


def chooser():
    return f"""<section id="buyer-verdict" class="cw-decision-lens"><h3>Who should buy it?</h3>
<p><strong>Buy it if</strong> you want a bright AMOLED display, a stabilised main camera and a long update window. <strong>Skip it if</strong> you need a memory card or optical zoom.</p>
<p>{link(REVIEW, "91mobiles")} found the main camera reliable for everyday photos. {link(LAB, "Notebookcheck")} saw weaker performance from the secondary cameras. Its overseas model uses a different memory configuration.</p></section>
<section id="buyer-variants"><h3>Which version fits your use?</h3>
<dl class="a37-variants">
<dt>8 GB + 128 GB</dt><dd>Choose this for streaming, calls and light app use. Samsung lists about 105 GB free.</dd>
<dt>8 GB + 256 GB</dt><dd>Choose this if you save videos, photos and large apps on the phone.</dd>
<dt>12 GB + 256 GB</dt><dd>Choose this for more multitasking headroom. You get the same storage as the 8 GB + 256 GB version.</dd>
</dl><p>{link(MODELS, "India manufacturer source")}</p></section>"""


# All small line icons are inline so opening a section needs no asset request.
PATHS = {
    "Camera": "M3 7h4l2-3h6l2 3h4v13H3Z M16 13a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z",
    "Battery": "M3 6h16v12H3Z M22 10v4 M11 8l-3 5h5l-2 3",
    "RAM": "M5 5h14v14H5Z M9 9h6v6H9Z M9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3",
    "Storage": "M3 14l3-10h12l3 10v6H3Z M3 14h18 M6 17h1m3 0h1",
    "specs": "M5 2h10l4 4v16H5Z M14 2v5h5M9 11h6m-6 4h6m-6 4h3",
    "issues": "M10 4q2-3 4 0l8 14q1 2-2 2H4q-3 0-2-2Z M12 9v4m0 3v.5",
    "questions": "M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-6 4V6a2 2 0 0 1 1-2Z M10 9a2 2 0 1 1 3 2l-1 1m0 2.5v.2",
    "choose": "M2 4h8v16H2Z M14 4h8v16h-8Z M5 16h2m10 0h2",
    "zoom": "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Z M15 15l6 6M7 10h6m-3-3v6",
}


def icon(name):
    return (f'<svg aria-hidden="true" viewBox="0 0 24 24" width="24" height="24" fill="none" '
            f'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="{PATHS[name]}"/></svg>')

def hero(rows):
    day, value, store, _, pin = rows[0]
    stamp_text = stamp(day)
    stats = (("Camera", "50 MP", "Main · OIS"), ("Battery", "5,000 mAh", "45 W wired"),
             ("RAM", "8 GB", "Physical"), ("Storage", "128 GB", "105 GB free"))
    tiles = "".join(f'<div><dt>{icon(k)}{k}</dt><dd>{v}<small>{s}</small></dd></div>' for k,v,s in stats)
    return f"""<div class="a37-top" id="a37-overview">
<figure id="phone-photos"><a class="a37-photo" href="{PHOTO}" aria-label="Enlarge the Galaxy A37 5G photo">
<img src="{PHOTO}" width="660" height="880" fetchpriority="high" decoding="async"
alt="Samsung Galaxy A37 5G on a shop display, photographed by Coupon World"><span>{icon('zoom')}</span></a>
<figcaption><a href="https://coupon-world.in/guides/about-coupon-world/">Coupon World original photo</a></figcaption></figure>
<div class="a37-name"><p>India · SM-A376E</p><h1>Samsung Galaxy A37 5G</h1>
<p>6.7″ Super AMOLED · 120 Hz · Exynos 1480</p></div>
<div class="a37-money">
<div class="a37-initial"><span>India launch price</span><strong>₹41,999</strong>
<small><a href="{NEWS}">26 March 2026</a> · 8 GB + 128 GB</small></div>
<a class="a37-tap a37-cost" href="#a37-prices" aria-controls="a37-prices">
<span data-check-day="{day}">Check today’s price</span><strong>₹{value:,}</strong>
<small>{store} · {stamp_text}{' · '+pin if pin else ''}</small></a>
</div></div>
<dl class="a37-facts" aria-label="Key specifications for the 8 GB and 128 GB version">{tiles}</dl>"""


def panel(key, title, body):
    return f"""<section class="a37-panel" id="a37-{key}" aria-labelledby="a37-{key}-heading">
<div class="a37-head"><h2 id="a37-{key}-heading" tabindex="-1">{escape(title)}</h2>
<a href="#a37-overview" class="a37-close" aria-label="Close {escape(title)}">Close ×</a></div>
{body}<a href="#a37-overview" class="a37-back">↑ Back to phone overview</a></section>"""


def render(old, rows):
    # Transform only the generated main. Site navigation, metadata and structured data stay intact.
    main = MainTree(old).root
    parents = {child: parent for parent in main.iter() for child in parent}

    def take(identifier):
        node = main.find(f'.//*[@id="{identifier}"]')
        if node is None:
            raise ValueError("A37 missing section " + identifier)
        parents[node].remove(node)
        return node

    photo = main.find(f'.//figure//img[@src="{PHOTO}"]')
    if photo is None or "Coupon World original photo" not in old:
        raise ValueError("A37 requires the cleared owner photograph")
    while photo.tag != "figure":
        photo = parents[photo]
    parents[photo].remove(photo)
    specs = complete_specs(take("specifications"))
    options = take("buyer-retailers")
    links = []
    for anchor in options.iter("a"):
        anchor.tail = None
        links.append(markup(anchor))
    prices = price_panel(rows, "<p>" + " · ".join(links) + "</p>")
    comparison = take("buyer-comparison")
    for el in comparison.findall("./h2"):
        el.tag = "h3"
    box = take("box-and-protection")
    for block in list(main.iter()):
        classes = block.get("class", "").split()
        if ("cw-final-overview" in classes or "eyebrow" in classes
                or block.get("id") in {"buyer-verdict", "buyer-variants", "buyer-faq"}):
            parents[block].remove(block)
    # Keep comparison, discovery, feedback and answer links functional inside the relevant panels.
    feedback = ""
    for el in main.findall('.//section[@data-page-feedback]'):
        feedback += markup(el)
        parents[el].remove(el)
    more = "".join(markup(x) for x in main if x.tag != "nav" and (len(x) or (x.text or "").strip()))
    more = f'<details class="a37-guides"><summary>Related phones, guides and tools</summary>{more}</details>'
    content = [
        ("specs", "Full specifications", specs + markup(box)),
        ("issues", "Issues & fixes", issues()),
        ("questions", "Questions & answers", questions() + feedback),
        ("choose", "Compare & choose", chooser() + markup(comparison) + more),
    ]
    controls = "".join(f'<a class="a37-tap" href="#a37-{key}" aria-controls="a37-{key}">{icon(key)}<span>{escape(label)}</span></a>'
                       for key, label, _ in content)
    panels = "".join(panel(*item) for item in content)
    return (f'<main id="content" class="page-shell a37-page">{hero(rows)}'
            f'<nav class="a37-nav" aria-label="Explore the Galaxy A37 5G">{controls}</nav>'
            f'{panel("prices", "Prices & stores", prices)}{panels}</main>')


def publish(root: Path):
    target = root / ROUTE
    old = target.read_text("utf-8")
    if 'id="a37-overview"' in old:
        return
    data = root / "data/india_daily_price_watch_snapshot.json"
    rows = offers(json.loads(data.read_text("utf-8")) if data.is_file() else {}, datetime.now(IST))
    match = re.search(r'<main\b[^>]*>.*?</main>', old, re.S)
    main = render(match[0], rows)
    changed = old[:match.start()] + main + old[match.end():]
    resources = ('<link rel="stylesheet" href="/assets/a37-buyer.css?v=20261224">'
                 '<script defer src="/assets/a37-buyer.js?v=20261224"></script>')
    changed = changed.replace('</head>', resources + '</head>', 1)
    changed = changed.replace('<body ', '<body data-a37="compact" ', 1)
    # A single disclosure also covers direct retailer links in the price panel.
    changed = re.sub(r'<p class="cw-disclaimer">.*?</p>',
                     '<p class="cw-disclaimer"><strong>Disclaimer:</strong> We have not hands-on tested these phones. '
                     'Prices are dated observations. Check the selected variant, stock, warranty and final price with the store. '
                     'IP68 is a laboratory rating, not a waterproof guarantee. Some links earn us a commission at no extra cost to you. '
                     'As an Amazon Associate I earn from qualifying purchases.</p>', changed, count=1, flags=re.S)
    changed = re.sub(r'<p>As an Amazon Associate I earn from qualifying purchases\.\s*'
                     r'(?:<a [^>]*>[^<]*</a>\s*)?</p>', '', changed)
    target.write_text(changed, encoding="utf-8")

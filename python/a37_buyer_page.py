"""A compact, source-linked treatment of the existing English Galaxy A37 page only."""
from datetime import date, datetime
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote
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
URL = "https://coupon-world.in/phones/samsung-galaxy-a37-5g/"
TITLE = "Samsung Galaxy A37 5G India: Price, Specs, Issues & Buying Advice"
DESCRIPTION = ("Compare Galaxy A37 5G prices in India. See how much of 128 GB is free, check eSIM and charger "
               "details, and troubleshoot heating during setup or slow charging.")
PHOTO_ALT = "Samsung Galaxy A37 5G on a shop display"
PHOTO_URL = "https://coupon-world.in" + PHOTO
CHARGE_IN = "https://www.samsung.com/in/support/mobile-devices/enable-fast-charging-and-fast-wireless-charging-samsung-galaxy/"
CHECK_DAY = date(2026, 12, 24)
LAUNCH_PRICE = 41999
ONLINE_DAY = date(2026, 12, 25)
# The same Flipkart listing on CHECK_DAY, so rivals are compared at one store on one day.
FLIPKART_ON_CHECK_DAY = 45999
# Model, capacity, colour, unconditional list price, retailer and evidence, decision point.
RIVALS = (
    ("A36", 128, "Dark Blue", 29999, "Flipkart",
     "https://www.flipkart.com/samsung-galaxy-a36-5g-dark-blue-128-gb/p/itm2efbf47502056",
     "Consider the A36 if 45 W charging matters and its IP67 rating meets your needs."),
    ("A56", 128, "Awesome Olive", 34247, "Flipkart",
     "https://www.flipkart.com/samsung-galaxy-a56-5g-awesome-olive-128-gb/p/itm81265b7c9602c",
     "For group shots, compare the A56’s 12 MP ultrawide with the A37’s 8 MP camera. The A56 is rated IP67."),
    ("A57", 256, "Awesome Navy", 63999, "Reliance Digital",
     "https://www.reliancedigital.in/product/samsung-galaxy-a57-5g-256-gb-8-gb-ram-awesome-navy-mobile-phone-mnacdr-9995150",
     "This A57 has double the storage. Compare it with the 256 GB A37 before paying extra."),
)

# Only the exact India 8/128 GB Awesome Charcoal listings belong in this comparison.
PRODUCTS = {
    "Amazon": ("B0H951MQKH", "https://www.amazon.in/dp/B0H951MQKH?tag=guru07cc-21"),
    "Flipkart": ("MOBHHENSZADTY7KP", "https://www.flipkart.com/-/p/-?pid=MOBHHENSZADTY7KP"),
    "Croma": ("322130", "https://www.croma.com/samsung-galaxy-a37-5g-8gb-ram-128gb-awesome-charcoal-/p/322130"),
}


def link(url, text, store=False):
    rel = "sponsored nofollow noopener noreferrer" if store else "noopener noreferrer"
    return f'<a href="{escape(url, quote=True)}" rel="{rel}">{escape(text)}</a>'


def stamp(day):
    return f'<time datetime="{day.isoformat()}">{day.day} {day:%b %Y}</time>'


def offers(snapshot, now):
    """Keep the reviewed observations dated. A later build alone never refreshes them.

    Amazon is linked without an amount: its programme rules allow a price here only
    when Amazon serves it or it comes from Amazon's own API.
    """
    rows = [(CHECK_DAY, 48999, "Samsung India", SAMSUNG, ""),
            (CHECK_DAY, 48999, "Reliance Digital", RELIANCE, ""),
            (ONLINE_DAY, 45999, "Flipkart", PRODUCTS["Flipkart"][1], "PIN 110001")]
    saved = snapshot.get("stores", {}).get(KEY, {})
    for store, (pid, url) in PRODUCTS.items():
        if store == "Amazon":
            continue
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
            day = when.astimezone(IST).date()
            kept = next((x for x in rows if x[2] == store), None)
            if kept and kept[0] > day:
                continue
            rows = [x for x in rows if x[2] != store] + [(day, value, store, url, "PIN 110001")]
    return sorted(rows, key=lambda r: (-r[0].toordinal(), r[1]))


def price_gap(price, reference, label):
    diff = price - reference
    if not diff:
        return f"Same as {label}"
    return f'₹{abs(diff):,} {"above" if diff > 0 else "below"} {label}'


def price_panel(rows, searches):
    low = min(price for _, price, *_ in rows)
    choices = []
    for day, price, name, url, location in rows:
        where = f" · {location}" if location else ""
        note = "Lowest price shown here" if price == low else f"₹{price - low:,} more than {rows[0][2]}"
        choices.append(f'<li>{link(url, "Buy at " + name + " ↗", True)}<strong>₹{price:,}</strong>'
                       f'<small><b>{note}</b> · Checked {stamp(day)}{where}</small></li>')
    choices.insert(1, f'<li>{link(PRODUCTS["Amazon"][1], "Buy at Amazon ↗", True)}<span class="a37-see">See price</span>'
                      '<small><b>Current price on Amazon</b> · opens this memory and colour</small></li>')
    links = [link(url, name + " ↗", True) for name, (_, url) in PRODUCTS.items()
             if name != "Amazon" and name not in {r[2] for r in rows}]
    return f"""<section id="buyer-retailers"><h3>Same phone, {len(rows) + 1} stores: 8 GB + 128 GB · Awesome Charcoal</h3>
<p>Prices exclude exchange and card offers. The launch price was ₹{LAUNCH_PRICE:,}.</p>
<div id="cw-dated-phone-prices" aria-labelledby="cw-dated-phone-prices-title">
<h4 id="cw-dated-phone-prices-title">Store prices in India</h4>
<ul class="a37-prices">{''.join(choices)}</ul></div>
<p class="a37-hint"><strong>Before you pay:</strong> select 8 GB + 128 GB, enter your PIN and check the seller’s name and warranty. Amazon and Flipkart can switch to another colour, memory size or seller.</p>
<p><a href="#buyer-comparison">Compare A36, A56 and A57 prices →</a></p>
{('<p>No price checked here · ' + ' · '.join(links) + '</p>') if links else ''}
<details><summary>Launch record and store searches</summary>
<p>Samsung India published its announcement on {link(NEWS, "26 March 2026")}. {link(LAUNCH, "Mint")} reported the 8 GB + 128 GB price of ₹41,999. {link(SALE, "Gadgets 360")} confirmed the sale price on 10 April.</p>
<p>{link(SPEC,"Samsung India model page")} · {link(MODELS,"India variants")}</p>
{searches}</details></section>"""


# Each issue has a visible first step. Keep its full answer and sources in the initial HTML.
ISSUES = (
    ("heat", "Owner question", "Why does my A37 heat up during setup or charging?",
     "Pause heavy apps and let the phone cool.",
     "Disconnect the charger if the phone gets hot. Let it cool naturally and check the cable and adapter before reconnecting. Contact Samsung if the warning returns.",
     ((HEAT_THREAD, "Owner discussion"), (HEAT, "Samsung India guidance"))),
    ("drain", "Owner question", "Why is the battery draining so fast after setup?",
     "Check background use in Settings → Battery.",
     "App restoration can temporarily increase consumption. Compare another day after setup finishes. Restricting a messaging app can delay alerts.",
     ((DRAIN_THREAD, "Owner discussion"), (DRAIN, "Samsung India battery help"))),
    ("zoom", "Camera review", "Why do zoomed photos lose detail?",
     "Try the main camera at 1× in daylight.",
     "The A37 has a main, an ultrawide and a macro camera. Its 10× zoom is digital. The phone has no dedicated telephoto lens.",
     ((SPEC, "Samsung camera details"), (LAB, "Notebookcheck tests"))),
    ("gaming", "Review finding", "Why do games feel less smooth than scrolling?",
     "Lower the graphics setting and compare the same scene.",
     "The display can refresh at 120 Hz. The game and processor determine how many frames it can produce. The 91mobiles review favoured the A37 for everyday use over demanding games.",
     ((REVIEW, "91mobiles review"), (LAB, "Notebookcheck tests"))),
    ("charging", "Samsung guidance", "Why is charging slow, and do I need a 5 A cable for 45 W?",
     "Check the adapter and USB-C cable together.",
     "Use a compatible 45 W Super Fast Charging 2.0 adapter. Samsung India uses a 5 A cable as its reference and also lists support for 3 A cables on some newer devices. Samsung’s A37 guide does not say every A37 requires a 5 A cable. Check compatibility before replacing yours. Charging slows as the battery fills.",
     ((CHARGE_IN, "Samsung India cable guide"), (CHARGE, "A37 charging guide"), (SAMSUNG, "Box contents"))),
)


def issues():
    cards = ['<p>Owner questions describe individual experiences. They do not show how common a problem is.</p>']
    for key, kind, title, tip, answer, refs in ISSUES:
        sources = " ".join(link(*x) for x in refs)
        cards.append(f'<details id="a37-{key}"><summary><span class="a37-kind">{kind}</span>'
                     f'<span>{escape(title)}</span><span class="a37-tip">{escape(tip)}</span></summary>'
                     f'<p>{escape(answer)}</p><p class="a37-refs">{sources}</p></details>')
    return "".join(cards)


GLOBAL = "https://news.samsung.com/global/samsung-unveils-galaxy-a57-5g-and-galaxy-a37-5g-packing-pro-level-features-at-awesome-price"

# Original answers. Community discussions supply questions, never defect rates.
FAQ = (
    ("How much storage is free on the 128 GB Galaxy A37 5G?",
     "Samsung lists 105 GB of available storage on the 128 GB model. Check how much your current phone uses. If it already holds 90 GB, that leaves about 15 GB before new downloads. There is no microSD slot.",
     ((SPEC, "Samsung India"), (LAB, "Storage review"))),
    ("Does the Galaxy A37 5G come with a charger in India?",
     "No. Samsung lists the phone, a data cable and a SIM ejector. Factor in a compatible wall adapter if you do not have one. Charging power can reach 45 W with compatible equipment.",
     ((SAMSUNG, "Box contents"), (CHARGE, "Charging requirements"))),
    ("Does the Galaxy A37 5G support eSIM or two physical SIMs in India?",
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


def faq_schema():
    # A single linked FAQ node. Its text is produced from exactly the same records as the visible answers.
    pairs = [(key, q, tip + " " + answer) for key, _, q, tip, answer, _ in ISSUES]
    pairs += [(f"faq-{i}", q, answer) for i, (q, answer, _) in enumerate(FAQ, 1)]
    node = {"@context": "https://schema.org", "@type": "FAQPage", "@id": URL + "#buyer-faq",
            "url": URL, "inLanguage": "en-IN", "name": "Galaxy A37 5G questions and fixes",
            "mainEntity": [{"@type": "Question", "name": q, "url": URL + "#a37-" + key,
                            "acceptedAnswer": {"@type": "Answer", "text": answer}}
                           for key, q, answer in pairs]}
    return '<script type="application/ld+json">' + json.dumps(node, ensure_ascii=False).replace("<", "\\u003c") + '</script>'


def questions():
    def item(entry):
        number, (question, answer, refs) = entry
        sources = " · ".join(link(*x) for x in refs)
        return (f'<details class="a37-question" id="a37-faq-{number}"><summary>{escape(question)}</summary>'
                f'<p>{escape(answer)}</p><p class="a37-refs">{sources}</p></details>')
    return f"""<section id="buyer-faq"><h3>Questions &amp; answers from the internet</h3>
<p>We grouped questions from online owner discussions, product pages and reviews to help you decide. Open a question to see our answer and its sources.</p>
<label class="a37-search" hidden>Search all {len(FAQ)} questions
<input type="search" placeholder="Try charger, eSIM or camera" autocomplete="off" id="a37-query"></label>
<p class="a37-count" role="status"></p>
<div class="a37-first">{''.join(map(item, enumerate(FAQ[:5], 1)))}</div>
<details class="a37-more"><summary>Show {len(FAQ)-5} more questions</summary>
{''.join(map(item, enumerate(FAQ[5:], 6)))}</details></section>"""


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
    # Keep the native disclosure usable on browsers without JavaScript.
    outer.find('./details/summary').text = "Hardware, software and connectivity"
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


def alternatives():
    previous_series = "https://news.samsung.com/in/samsung-india-launches-galaxy-a56-5g-galaxy-a36-5g-featuring-awesome-intelligence-all-new-design-and-enhanced-durability"
    parts = ['<section id="buyer-comparison"><h3>Compare three Galaxy models</h3>',
             f'<p>Store listings checked on {stamp(CHECK_DAY)}. Confirm the colour, stock and price at your PIN.</p>']
    for model, storage, colour, value, store, src, reason in RIVALS:
        path = f"/phones/samsung-galaxy-{model.lower()}-5g/"
        # Only compare like memory at one store on one day. A57 India starts at 256 GB.
        gap = price_gap(value, FLIPKART_ON_CHECK_DAY, "the A37 on Flipkart") if store == "Flipkart" and storage == 128 else ""
        detail = gap or ("Different storage" if storage != 128 else "Check fresh prices")
        spec = MODELS if model == "A57" else previous_series
        parts.append(f'<article class="a37-rival"><h4>{link(path, "Galaxy " + model + " 5G")} (₹{value:,})</h4>'
                     f'<p>8 GB + {storage} GB · {colour}</p><strong>{detail}</strong>'
                     f'<p>{reason}</p><div class="a37-refs">{link(src, store + " price ↗", True)} '
                     f'{link(spec, "Samsung specifications ↗")}</div></article>')
    return "".join(parts) + "</section>"


def chooser(row):
    date_seen, amount, vendor = row[:3]
    decision = "Compare before buying"
    advice = (f'The A37 was ₹{amount:,} at {vendor}, '
              f'{price_gap(amount, LAUNCH_PRICE, "the launch price")}. ')
    if FLIPKART_ON_CHECK_DAY > RIVALS[1][3]:
        advice += (f'On Flipkart, the A56 with the same memory was ₹{FLIPKART_ON_CHECK_DAY - RIVALS[1][3]:,} less than the A37. '
                   'Choose the A37 if its IP68 rating matters more to you. ')
    return f"""<section id="buyer-verdict" class="cw-decision-lens"><h3>Who should buy it?</h3>
<p class="a37-hint"><strong>{decision}.</strong> {advice}<a href="#buyer-comparison">Check A36, A56 and A57 prices</a> before you pay.</p>
<p class="a37-refs">{vendor} · 8 GB + 128 GB · {stamp(date_seen)} <a href="#a37-prices">View stores</a></p>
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
    "bag": "M4 7h16l1 14H3L4 7Z M8 10V6a4 4 0 0 1 8 0v4",
    "share": "M9 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z M21 5a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z M21 19a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z M8.5 10.5l7-4M8.5 13.5l7 4",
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
    others = " · ".join(f"{x[2]} ₹{x[1]:,}" for x in rows[1:2]) + " · Amazon: see price"
    share = quote("Samsung Galaxy A37 5G\n" + URL + "?utm_source=whatsapp&utm_medium=share", safe="")
    stats = (("Camera", "50 MP", "Main · OIS"), ("Battery", "5,000 mAh", "45 W wired"),
             ("RAM", "8 GB", "Physical"), ("Storage", "128 GB", "105 GB free"))
    tiles = "".join(f'<div><dt>{icon(k)}{k}</dt><dd>{v}<small>{s}</small></dd></div>' for k,v,s in stats)
    return f"""<div class="a37-top" id="a37-overview">
<figure id="phone-photos"><a class="a37-photo" href="{PHOTO}" aria-label="Enlarge the Galaxy A37 5G photo">
<img src="{PHOTO}" width="660" height="880" fetchpriority="high" decoding="async"
alt="{PHOTO_ALT}"><span>{icon('zoom')}</span></a>
<figcaption><a href="https://coupon-world.in/guides/about-coupon-world/">Coupon World original photo</a></figcaption></figure>
<div class="a37-name"><p>India · SM-A376E</p><h1>Samsung Galaxy A37 5G</h1>
<p>6.7″ Super AMOLED · 120 Hz · Exynos 1480</p>
<div class="a37-actions">
<a class="a37-buy" href="#a37-prices" aria-controls="a37-prices">{icon("bag")}View prices &amp; buy</a>
<a class="cwg-share" href="https://wa.me/?text={share}" aria-label="Share on WhatsApp" title="Share on WhatsApp" target="_blank" rel="noopener nofollow">{icon("share")}<span>WhatsApp</span></a>
</div></div>
<div class="a37-money">
<div class="a37-initial"><span>India launch price</span><strong>₹{LAUNCH_PRICE:,}</strong>
<small><a href="{NEWS}">26 March 2026</a> · 8 GB + 128 GB</small></div>
<a class="a37-tap a37-cost" href="#a37-prices" aria-controls="a37-prices">
<span data-check-day="{day}">Checked price</span><strong>₹{value:,}</strong>
<small class="a37-gap">{price_gap(value, LAUNCH_PRICE, "launch")}</small>
<small>{store} · {stamp_text}{' · '+pin if pin else ''}</small>
<small class="a37-others">{others}</small></a>
</div></div>
<dl class="a37-facts" aria-label="Key specifications for the 8 GB and 128 GB version">{tiles}</dl>"""


def panel(key, title, body):
    return f"""<section class="a37-panel" id="a37-{key}" aria-labelledby="a37-{key}-heading">
<div class="a37-head"><h2 id="a37-{key}-heading" tabindex="-1">{escape(title)}</h2>
<a href="#a37-overview" class="a37-close" aria-label="Close {escape(title)}">Close ×</a></div>
{body}<a href="#a37-overview" class="a37-back">↑ Back to phone overview</a></section>"""


def render(old, rows):
    # Build the compact main from the existing model-specific evidence.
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
    take("buyer-comparison")
    comparison = alternatives()
    # Replace the alphabetical model cards with the priced, sourced alternatives above.
    for section in main.findall(".//section"):
        if section.find('./div[@class="mobile-fact-grid"]') is not None and section.find("./h2") is not None:
            if "related" in "".join(section.find("./h2").itertext()).lower():
                parents[section].remove(section)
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
    more = f'<details class="a37-guides"><summary>More guides and tools</summary>{more}</details>'
    content = [
        ("specs", "Full specifications", specs + '<p><a href="#box-and-protection">Box contents and IP68 protection</a></p>'),
        ("issues", "Issues & fixes", issues()),
        ("questions", "Questions & answers", questions() + feedback),
        ("choose", "Compare & choose", chooser(rows[0]) + comparison + markup(box) + more),
    ]
    controls = "".join(f'<a class="a37-tap" href="#a37-{key}" aria-controls="a37-{key}">{icon(key)}<span>{escape(label)}</span></a>'
                       for key, label, _ in content)
    panels = "".join(panel(*item) for item in content)
    return (f'<main id="content" class="page-shell a37-page">{hero(rows)}'
            f'<nav class="a37-nav" aria-label="Explore the Galaxy A37 5G">{controls}</nav>'
            f'{panel("prices", "Prices & stores", prices)}{panels}</main>')


def search_metadata(head):
    """Keep the HTML, share cards and existing WebPage node in sync without changing the canonical."""
    head = re.sub(r'<title>.*?</title>', f'<title>{escape(TITLE)}</title>', head, count=1, flags=re.S)
    fields = {"description": DESCRIPTION}
    for network in ("og", "twitter"):
        fields.update({network + ":title": TITLE, network + ":description": DESCRIPTION,
                       network + ":image": PHOTO_URL, network + ":image:alt": PHOTO_ALT})

    def meta(match):
        field = match.group(2)
        if field not in fields:
            return match.group(0)
        return match.group(1) + escape(fields[field], quote=True) + '"'

    head = re.sub(r'(<meta (?:name|property)="([^"]+)" content=")[^"]*"', meta, head)
    if 'name="twitter:image:alt"' not in head:
        head += f'<meta name="twitter:image:alt" content="{PHOTO_ALT}">'

    def graph(match):
        node = json.loads(match.group(1))
        for item in node.get("@graph", [node]):
            if item.get("@type") == "WebPage" and item.get("url") == URL:
                item.update(name=TITLE, description=DESCRIPTION, image=PHOTO_URL)
        encoded = json.dumps(node, ensure_ascii=False).replace("<", "\\u003c")
        return f'<script type="application/ld+json">{encoded}</script>'

    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', graph, head, flags=re.S)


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
    resources = ('<link rel="stylesheet" href="/assets/a37-buyer.css?v=20261225b">'
                 '<script defer src="/assets/a37-buyer.js?v=20261225b"></script>')
    head, end, body = changed.partition('</head>')
    changed = search_metadata(head) + resources + faq_schema() + end + body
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

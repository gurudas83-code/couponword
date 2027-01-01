"""Help for narrow buyer questions that big price sites leave open.

"Best phone under 20,000" results are held by large publishers. A few exact
questions are not: does a feature of the OnePlus Buds Pro 3 work with my
phone, A36 or A56, how far to sit from a 75-inch TV. This step answers the
first on the page Google already indexed, and links each answer from pages
about the same product, where a reader would really want it.
"""
from __future__ import annotations

import re
from pathlib import Path

from python.focus_pages import LINK, _file, esc, retitle
from python.index_focus import _table

MAKER = "https://www.oneplus.in/oneplus-buds-pro-3"
SPECS = MAKER + "/specs"
TOMS = "https://www.tomsguide.com/au/reviews/oneplus-buds-pro-3"
GSMA = "https://m.gsmarena.com/oneplus_buds_pro_3_review-amp-64208.php"
UPDATED = "2026-12-24"
EB12 = "/accessories/earbuds-20/eb12/"
CSS = """<style>.cw-fit{margin:22px 0}.cw-fit-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}
.cw-fit-card{background:#fff;border:1px solid #d6e4e1;border-radius:14px;padding:14px 16px;color:#10283a}.cw-fit-card h3{margin:0 0 .4em}
.cw-fit-card ul{margin:0;padding-left:1.1em}.cw-fit-card li{margin:.35em 0}.cw-related{margin:22px 0}
.eb-page .pf-table{min-width:0;width:100%;table-layout:fixed}.eb-page .pf-table th,.eb-page .pf-table td{white-space:normal;overflow-wrap:anywhere}</style>"""

PHONES = (
    ("OnePlus phone", ("Hi-Res requires a phone with LHDC 4.0 or later. From Android 12, compatible OnePlus phones can enable it in their earbuds settings.",
                       "Spatial Audio and Golden Sound from Android 11.",
                       "94 ms game mode and AI Translation on select models only; translation also needs OxygenOS 15.0.1 or later.")),
    ("Other Android phone", ("Hi-Res only if the phone supports LHDC 4.0 or later, set through the HeyMelody app. Look for LHDC in your phone’s specifications.",
                             "Spatial Audio and Golden Sound through HeyMelody, from Android 7.0.",
                             "No AI Translation, and OnePlus does not promise the 94 ms game mode.")),
    ("iPhone", ("No Hi-Res sound; OnePlus says iOS is not supported.",
                "Spatial Audio and Golden Sound through the HeyMelody app.",
                "No AI Translation, and OnePlus does not promise the 94 ms game mode.")),
)


FACTS = (
    ("Noise cancelling", "Adaptive, up to 50 dB claimed"),
    ("Codecs", "LHDC 5.0, AAC, SBC"),
    ("Bluetooth", "5.4; connects to two devices at once"),
    ("Drivers", "11 mm + 6 mm"),
    ("Microphones", "3, plus a bone sensor for your voice"),
    ("Water and dust", "IP55 for the earbuds, not the case"),
    ("Charging time", "70 min by cable, 2 h 30 min wireless"),
    ("Charging case input", "5 V / 2 A (10 W)"),
    ("In the box", "USB-C cable; no wall adapter listed"),
    ("Weight", "5.28 g each earbud, 61.13 g with case"),
    ("Ear tips in the box", "XS, S, M, L"),
    ("Colours", "Midnight Opus, Lunar Radiance, Sapphire Blue"),
)


def _sub(pattern: str, new: str, markup: str) -> str:
    markup, n = re.subn(pattern, lambda _: new, markup, count=1, flags=re.S)
    if not n:
        raise RuntimeError(f"Buds Pro 3 page changed: {pattern[:50]}")
    return markup


def buds(root: Path) -> None:
    path = _file(root, EB12)
    markup = path.read_text("utf-8")
    markup = retitle(markup, "OnePlus Buds Pro 3 with iPhone or Android: what works?",
                     "What the OnePlus Buds Pro 3 can do with a OnePlus phone, another Android phone or an iPhone: Hi-Res, Spatial Audio, game mode and battery, from OnePlus India.",
                     "OnePlus Buds Pro 3: what works with your phone?")
    markup = _sub(r'<p class="eb-byline">.*?</p>', f'<p class="eb-byline">Updated <time datetime="{UPDATED}">24 Dec 2026</time> · Facts from OnePlus India, read 23 Dec</p>', markup)
    markup = _sub(r'<p class="eb-answer">.*?</p>',
                  '<p class="eb-answer"><strong>Short answer:</strong> OnePlus lists no phone limit for noise cancelling. Hi-Res sound is different: it needs an Android phone with LHDC 4.0 or later, and iPhones do not get it. '
                  'Without LHDC, buy these for noise cancelling and fit, not for Hi-Res.</p>', markup)
    cards = "".join(f'<div class="cw-fit-card"><h3>{esc(n)}</h3><ul>{"".join(f"<li>{esc(x)}</li>" for x in items)}</ul></div>' for n, items in PHONES)
    battery = _table(["Noise cancelling and codec", "Buds alone", "With case"],
                     [["Off, AAC", "10 h", "43 h"], ["On, AAC", "6 h", "25.5 h"], ["On, LHDC", "5 h", "21.5 h"], ["Calls, noise cancelling on", "4 h", "17 h"]], "OnePlus battery figures")
    block = (f'<section class="cw-fit" id="phone-fit"><h2>Find your phone</h2><div class="cw-fit-grid">{cards}</div>'
             f'<p>Source: {LINK(MAKER, "OnePlus India’s product page")}. Reviewers differ on Hi-Res with other brands: {LINK(GSMA, "GSMArena")} found the switch in the HeyMelody app, while {LINK(TOMS, "Tom’s Guide")} says those phones lose it. '
             'Tom’s Guide also heard no difference with it on, so do not pay extra for Hi-Res.</p>'
             f'<h2>How long one charge lasts</h2>{battery}'
             f'<p>{LINK(SPECS, "OnePlus figures")}; music was measured at 50% volume. The 43-hour claim needs the case and noise cancelling off. GSMArena measured 8 h 47 min on LHDC with noise cancelling off.</p>'
             f'<p><strong>Six-hour commute or study session?</strong> The maker gives 6 h with AAC and ANC, 5 h with LHDC and ANC and only 4 h of calls with ANC. Leave margin or schedule a case break; 25.5 h includes repeated recharges. {LINK("https://www.gadgets360.com/audio/reviews/oneplus-buds-pro-3-review-6377216", "Gadgets 360’s own test")} reported about 24 h total on AAC with ANC, and 20 h 18 min with LHDC and smart ANC, at half volume. These are combined runtimes, not one uninterrupted session.</p>'
             f'<p><strong>Reuse your phone charger?</strong> The case accepts 5 V / 2 A; check the adapter’s 5 V output and use a suitable cable. Its wireless and wired charging times are maker figures, not a reason to buy a high-wattage phone adapter. {LINK(SPECS, "India charging specifications")}.</p></section>')
    # Prices opened the page; they now follow the answer.
    found = re.search(r'<div id="cw-front-prices".*?(?=<p class="eb-byline">)', markup, re.S)
    if not found:
        raise RuntimeError("Buds Pro 3 price block not found")
    markup = markup.replace(found.group(0), "", 1)
    prices = (found.group(0).replace("Verified product on ", "See it on ").replace("<h2>Prices on Amazon, Flipkart and Croma</h2>", "<h2>Price and stores</h2>")
              .replace("<p>Prices can change after the dates shown.", "<p>Exact listings on Amazon, Flipkart and Croma. Prices can change after the dates shown.", 1))
    at = markup.index("</section>", markup.index('<p class="eb-answer">')) + len("</section>")
    markup = markup[:at] + block + prices + markup[at:]
    # The saved-check panel held November prices for unnamed colours, and the tiles repeated the table.
    markup = _sub(r'<div class="api-price-observations">.*?</div></div>', "", markup)
    markup = _sub(r'<div class="eb-tiles">.*?</div></div>(?=\s*<section>)', "", markup)
    specs = _table(["Spec", "OnePlus Buds Pro 3"], [[esc(k), esc(v)] for k, v in FACTS], "OnePlus Buds Pro 3 specifications")
    markup = _sub(r"<section><h2>Specifications and original sources</h2>.*?</section>",
                  f'<section><h2>Specifications</h2><p>From {LINK(SPECS, "OnePlus India’s spec sheet")}; the IP55 limit is on its {LINK(MAKER, "product page")}. We have not tested these earbuds ourselves.</p>{specs}</section>', markup)
    markup = _sub(r"<section><h2>What to check on this model</h2>.*?</section>",
                  "<section><h2>Before you pay</h2><ul><li>Look for LHDC in your phone’s own specifications. GSMArena notes that most Android phones will use AAC instead.</li>"
                  "<li>GSMArena found the treble too bright; the equaliser in the app can lower it. Listen first if you can.</li>"
                  "<li>Try different tip sizes, check the seal using quiet music or steady indoor background noise, then switch ANC on and off at the same volume. Ask the person on the other end whether your voice sounds clear on a test call. Ask about returns before opening the box, and check the India warranty.</li></ul></section>", markup)
    markup = markup.replace('"@type": "WebPage", "name": "OnePlus Buds Pro 3"', f'"@type": "WebPage", "dateModified": "{UPDATED}", "name": "OnePlus Buds Pro 3: what works with your phone?"', 1)
    path.write_text(markup.replace("</head>", CSS + "</head>", 1), "utf-8")


def _routes(root: Path, pattern: str) -> list[str]:
    return ["/" + p.relative_to(root).as_posix().removesuffix("index.html") for p in sorted(root.glob(pattern))]


def related(root: Path) -> int:
    """One link, on pages about the same product, to the page that settles the next question."""
    plans = []
    for hi in (False, True):
        pre = "hi/" if hi else ""
        plans.append((f"/{pre}answers/galaxy-a36-vs-galaxy-a56/", "Samsung A36 या A56: कौन सा लें?" if hi else "Galaxy A36 or A56: which should you buy?",
                      [r for r in _routes(root, pre + "phones/samsung-galaxy-a[235]*/index.html")], hi))
    plans.append((EB12, "OnePlus Buds Pro 3: what works with your phone?",
                  _routes(root, "phones/oneplus-*/index.html") + _routes(root, "accessories/earbuds-20/eb*/index.html") + ["/guides/earbuds-buying-guide/"], False))
    added = 0
    for target, text, pages, hi in plans:
        if not _file(root, target).is_file():
            raise RuntimeError(f"Missing page {target}")
        for route in pages:
            path = _file(root, route)
            markup = path.read_text("utf-8") if path.is_file() else ""
            if (route == target or f'href="{target}"' in markup or markup.count("</main>") != 1
                    or re.search(r'http-equiv=["\']?refresh|name="robots" content="noindex', markup, re.I)):
                continue
            block = f'<p class="cw-related"><strong>{"आगे देखें" if hi else "Related"}:</strong> <a href="{target}">{esc(text)}</a></p>'
            path.write_text(markup.replace("</main>", block + "</main>", 1), "utf-8")
            added += 1
    return added


def publish(root: Path) -> dict:
    buds(root)
    return {"related_links": related(root)}

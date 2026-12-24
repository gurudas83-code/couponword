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

MAKER = "https://www.oneplus.in/oneplus-buds-pro-3"
SPECS = MAKER + "/specs"
TOMS = "https://www.tomsguide.com/au/reviews/oneplus-buds-pro-3"
GSMA = "https://m.gsmarena.com/oneplus_buds_pro_3_review-amp-64208.php"
CHECKED = "2026-12-23"
EB12 = "/accessories/earbuds-20/eb12/"
CSS = """<style>.cw-fit{margin:22px 0}.cw-fit-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}
.cw-fit-card{background:#fff;border:1px solid #d6e4e1;border-radius:14px;padding:14px 16px;color:#10283a}.cw-fit-card h3{margin:0 0 .4em}
.cw-fit-card ul{margin:0;padding-left:1.1em}.cw-fit-card li{margin:.35em 0}.cw-related{margin:22px 0}</style>"""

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


def buds(root: Path) -> None:
    path = _file(root, EB12)
    markup = path.read_text("utf-8")
    markup = retitle(markup, "OnePlus Buds Pro 3 with iPhone or Android: what works?",
                     "What the OnePlus Buds Pro 3 can do with a OnePlus phone, another Android phone or an iPhone: Hi-Res, Spatial Audio, game mode and battery, from OnePlus India.",
                     "OnePlus Buds Pro 3: what works with your phone?")
    markup = re.sub(r'<p class="eb-answer">.*?</p>',
                    '<p class="eb-answer"><strong>Short answer:</strong> noise cancelling has no phone requirement listed. Hi-Res sound does: it needs an Android phone with LHDC 4.0 or later, and iPhones do not get it. '
                    'If your phone lacks LHDC, buy these for noise cancelling and fit, not for Hi-Res.</p>', markup, count=1, flags=re.S)
    cards = "".join(f'<div class="cw-fit-card"><h3>{esc(n)}</h3><ul>{"".join(f"<li>{esc(x)}</li>" for x in items)}</ul></div>' for n, items in PHONES)
    block = (f'<section class="cw-fit" id="phone-fit"><h2>Find your phone</h2><div class="cw-fit-grid">{cards}</div>'
             f'<p>From {LINK(MAKER, "OnePlus India’s product page")}, read on <time datetime="{CHECKED}">23 Dec 2026</time>. One review disagrees: {LINK(TOMS, "Tom’s Guide")} says phones from other brands lose the Hi-Res mode, '
             'so check your exact phone model in the app or ask for a demo before paying. Do not assume opened earbuds can be returned.</p>'
             '<h3>How long one charge lasts</h3><ul><li>Noise cancelling off, AAC: 10 hours</li><li>Noise cancelling on, AAC: 6 hours</li><li>Noise cancelling on, LHDC: 5 hours</li></ul>'
             f'<p>These are {LINK(SPECS, "OnePlus figures")} at 50% volume. The 43 hours on the box counts the case, with noise cancelling off. {LINK(GSMA, "GSMArena")} measured 8 h 47 min on LHDC with noise cancelling off.</p></section>')
    # Prices opened the page; they now follow the answer, unchanged.
    prices = re.search(r'<div id="cw-front-prices".*?(?=<p class="eb-byline">)', markup, re.S)
    if not prices:
        raise RuntimeError("Buds Pro 3 price block not found")
    markup = markup.replace(prices.group(0), "", 1)
    at = markup.index("</section>", markup.index('<p class="eb-answer">')) + len("</section>")
    markup = markup[:at] + block + prices.group(0) + markup[at:]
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

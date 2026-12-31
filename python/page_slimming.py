"""Say a note once per page, describe every picture, and keep pages under 150 KB.

Runs on finished pages, before the direct answers are placed. Three rules:

* A note, caption or disclaimer that a page printed on every card is printed once.
  Buttons, store links and specifications stay on each card; they are not notes.
* Every picture says what it shows. A drawing says it is not a photo of the model.
* Heavy lists drop second copies of the same data. No phone, TV or fact is removed.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

LIMIT = 150_000
esc = lambda v: html.escape(str(v), quote=True)
plain = lambda s: " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def _file(root: Path, route: str) -> Path:
    path = root / route.lstrip("/")
    return path / "index.html" if route.endswith("/") else path


def note(text: str) -> str:
    return f'<p class="cw-once">{esc(text)}</p>'


def once(markup: str, patterns: list[str], text: str, before: str, *, least: int = 3) -> str:
    """Take a repeated note off every card and print it once, just before the list."""
    found = sum(len(re.findall(p, markup, re.S)) for p in patterns)
    if found < least:
        return markup
    for p in patterns:
        markup = re.sub(p, "", markup, flags=re.S)
    if not text:
        return markup
    at = re.search(before, markup, re.S)
    if not at:
        at = re.search(r"(?<=</h1>)", markup)
    return markup[:at.start()] + note(text) + markup[at.start():]


# --- pictures -----------------------------------------------------------------

EMPTY = re.compile(r'<img\b[^>]*\balt=""[^>]*>')
CARD = re.compile(r"<(?:article|dialog|main)\b")


def describe_pictures(markup: str, hi: bool) -> str:
    """Name what a picture with an empty description shows, from the heading of its own card."""
    def name_for(at: int) -> str:
        starts = [m.start() for m in CARD.finditer(markup, 0, at)]
        card = markup[starts[-1] if starts else 0:]
        end = re.search(r"</(?:article|dialog)>", card)
        card = card[:end.start()] if end else card[:4000]
        heading = re.search(r"<h[1-4]\b[^>]*>(.*?)</h[1-4]>", card, re.S)
        return plain(heading.group(1)) if heading else ""

    out, last = [], 0
    for m in EMPTY.finditer(markup):
        tag, source = m.group(0), (re.search(r'src="([^"]+)"', m.group(0)) or ["", ""])[1]
        name = name_for(m.start())
        if "magnifier" in source:
            text = "Phone seen through a magnifying glass"
        elif "/phone-photos/" in source:
            text = f"{name} की फ़ोटो" if hi else f"Photo of the {name}"
        elif "-ai-" in source:
            text = f"{name} की AI से बनी तस्वीर, असली फ़ोटो नहीं" if hi else f"AI-made picture of the {name}, not a photo"
        else:
            text = f"चित्र, {name} की असली फ़ोटो नहीं" if hi else f"Illustration, not a photo of the {name}"
        out += [markup[last:m.start()], tag.replace('alt=""', f'alt="{esc(text)}"')]
        last = m.end()
    return "".join(out) + markup[last:]


# --- notes said once ------------------------------------------------------------

DRAWING = r"<figcaption[^>]*>Illustration · not a photo of this model</figcaption>"
DRAWING_HI = r"<figcaption[^>]*>समझाने वाली तस्वीर · इस मॉडल की असली फ़ोटो नहीं</figcaption>"
SMALL_DRAWING = r'<small class="phone-catalogue-credit">(?:Illustration · not a photo of this model|समझाने वाली तस्वीर · इस मॉडल की असली फ़ोटो नहीं)</small>'
SAID_DRAWING = ("Illustration · not a photo of this model: the drawings below only mark a card.", "समझाने वाली तस्वीर · इस मॉडल की असली फ़ोटो नहीं: नीचे के चित्र सिर्फ़ कार्ड की पहचान के लिए हैं।")


def home(m: str, hi: bool) -> str:
    m = once(m, [r"<li>Exchange: no quote verified; check with the store for your old device\.</li>", r"<li>Bank offer: not verified here\.</li>",
                 r"<li>(?:Croma|Flipkart): no price displayed for this configuration\.</li>", r"<li>Amazon: check the retailer link; no price verified here\.</li>",
                 r"<li>India launch price for this configuration: not verified\.</li>",
                 r"<small>Dated listings, not checkout totals\. Choose one eligible bank offer; no stacking or automatic deduction\.</small>"],
             "Prices on these cards are dated listings, not checkout totals. Where a card names no launch price, bank offer or exchange value, we have not confirmed one; "
             "ask the store. Use one bank offer at a time.", r'<div class="cw-pick-grid">')
    m = m.replace("</a> · price not verified here</li>", "</a></li>")
    m = re.sub(r" · Check the linked store(?:; price not displayed here| for the price; no amount republished)\.(?=</li>)", "", m)  # "Check price at store" says it
    # A box that only listed what we did not know has nothing left to open.
    return re.sub(r'<details class="cw-home-store-evidence"><summary>[^<]*</summary><ul>\s*</ul>\s*</details>', "", m)


def top_thirty(m: str, hi: bool) -> str:
    m = once(m, [r'<p class="cw-retail-note">.*?</p>', r"<p><small>(?:Documented facts, not a measured real-world performance ranking\.|दस्तावेज़ित जानकारी, वास्तविक दुनिया की परफॉर्मेंस रैंकिंग नहीं।)</small></p>",
                 r"<small>(?:AI-generated illustration · not a photo of this model|AI से बनी तस्वीर · इस मॉडल की असली फ़ोटो नहीं)</small>",
                 r"<p>(?:No separate model page yet; open it in phone research|इस मॉडल का अलग पेज अभी नहीं; रिसर्च टूल में देखें)</p>",
                 r"<p>(?:Battery capacity is not measured screen-on time;|बैटरी क्षमता वास्तविक स्क्रीन-ऑन समय नहीं है)[^<]*</p>",
                 r"<p>(?:The chipset and refresh rate are only a starting point;|चिपसेट और रिफ्रेश रेट बस शुरुआत हैं;)[^<]*</p>"],
             "ये कंपनी के बताए स्पेक्स हैं, हमारे टेस्ट या रैंकिंग नहीं। बैटरी की क्षमता से चलने का समय और चिप से गेम की स्पीड तय नहीं होती। दुकान के लिंक खोज खोलते हैं, इसलिए RAM, स्टोरेज, दाम और स्टॉक वहीं मिलाएँ। AI से बनी तस्वीरें असली फ़ोटो नहीं हैं।" if hi else
             "These are maker specifications, not our tests or a ranking. Battery capacity is not running time, and a chipset does not tell you game speed. Store links open a search, so match RAM, storage, price and stock there. AI-made pictures are not photos of the model.",
             r'<div class="cw-pilot-grid">')

    def one_link(p: re.Match) -> str:
        links = re.findall(r'<a href="([^"]+)">(.*?)</a>', p.group(1), re.S)
        own = next((u for u, _ in links if "/phones/" in u), links[0][0])
        word = ("पूरे स्पेक्स देखें" if hi else "See full specifications") if "/phones/" in own else ("फ़ोन खोज में खोलें" if hi else "Open in phone search")
        return f'<p class="cw-pilot-links"><a href="{own}">{word}</a></p>'
    return re.sub(r'<p class="cw-pilot-links">(.*?)</p>', one_link, m, flags=re.S)


def budget_guides(m: str, hi: bool) -> str:
    rule = re.search(r'<details class="cw-rank-formula">.*?</details>', m, re.S)
    lead = r"<p>यह तारीख़ वाले रिकॉर्ड की सूची है, आज का स्टॉक या प्रदर्शन रैंकिंग नहीं।.*?</p>" if hi else r"<p>Ordered by how many specs we could source, not by tested performance\..*?</p>"
    first = re.search(r'<section class="cw-rank-answer"', m)
    if rule and first and len(re.findall(r'<details class="cw-rank-formula">', m)) >= 3:
        shared = re.search(lead, m, re.S)
        text = re.sub(r"\s*·?\s*\d+ में से \d+ विकल्प।?", "", shared.group(0)) if shared else ""
        m = m[:first.start()] + text + rule.group(0) + "\0" + m[first.start():]
        head, rest = m.split("\0", 1)
        m = head + re.sub(lead, "", re.sub(r'<details class="cw-rank-formula">.*?</details>', "", rest, flags=re.S), flags=re.S)
    m = m.replace(" Ties are listed by name.", "").replace(" प्रमाण बराबर होने पर नाम का क्रम।", "")
    m = re.sub(r"<p><strong>(?:Why here|यह क्रम क्यों):</strong> (\d+) (?:source-linked specs in the record\.|स्पेसिफिकेशन के स्रोत उपलब्ध।)</p>",
               lambda k: f"<p>स्रोत वाले स्पेक्स: {k.group(1)}</p>" if hi else f"<p>Sourced specs: {k.group(1)}</p>", m)
    return m.replace("<p>साक्ष्य, तुलना और खरीद से पहले जाँच</p>", "")


def buying_guide(m: str, hi: bool) -> str:
    tail = r" · dated, not today(?:'|&#x27;|’)s price|\s*· तारीख़ वाली क़ीमत, आज की नहीं"
    if len(re.findall(tail, m)) >= 3:
        m = re.sub(tail, "", m)
        text = "नीचे के दाम उसी तारीख के हैं जो साथ लिखी है, आज के नहीं।" if hi else "Each price below is from the date beside it, not today."
        m = re.sub(r'(?=<div class="bg-results")', lambda _: note(text), m, count=1)
    return m


def earbuds(m: str, hi: bool) -> str:
    return once(m, [DRAWING, r"(?<=</strong>) · Exact listing or store search as labelled",
                    r"<br>Public (?:Croma|Flipkart) listing; stock, fees and delivery PIN not (?:checked|verified)\."],
                SAID_DRAWING[0] + " Each store button opens the exact listing or a search, as it says. We did not check stock, fees or delivery to your PIN.", r'<article class="cr-card')


def accessories(m: str, hi: bool) -> str:
    return once(m, [DRAWING], SAID_DRAWING[0], r'<article class="cr-card')


def catalogue(m: str, hi: bool) -> str:
    return once(m, [SMALL_DRAWING], SAID_DRAWING[hi], r'<div class="phone-catalogue-grid">|<article class="phone-catalogue-card"')


def upcoming(m: str, hi: bool) -> str:
    return once(m, [r"<figcaption>Illustration · not a photo of this model</figcaption>"], SAID_DRAWING[0], r'<(?:section|div|ul)[^>]*class="uc-(?:grid|list|cards)[^"]*"|(?<=</h1>)')


def new_models(m: str, hi: bool) -> str:
    m = m.replace(". Check today’s price at the store.</p>", "</p>").replace("Price: not shown yet. Check the store links for today’s price.", "Price: not shown yet")
    return once(m, [r"<figcaption>In-store photo taken by Coupon World · colour shown is one of the India options</figcaption>",
                    r"<figcaption[^>]*>(?:AI-generated illustration|Illustration) · not a photo of this model</figcaption>"],
                "Prices below are from the date beside them; check today’s price at the store. Shop photos on this page were taken by Coupon World and show one of the India colours. The drawings are illustrations, not photos of the model.", r"<article\b")


def under_fifteen(m: str, hi: bool) -> str:
    m = once(m, [r"<p>Verified India Variant · Current stock requires seller verification</p>"],
             "These are the India versions. Ask the seller about stock before you order.", r"<article\b")
    return m.replace("<span>Price checked on Flipkart; stock and delivery PIN not verified</span>", "<span>Flipkart</span>")


def coverage(m: str, hi: bool) -> str:
    same = "प्रमाण की कमी या मौजूदा गाइड" if hi else "Evidence gap or existing guide"
    if m.count(f"<td>{same}</td>") < 3:
        return m
    m = m.replace(f"<td>{same}</td>", "<td>–</td>")
    return m.replace('<div class="table-wrap">', note("“–” का मतलब: अभी प्रमाण कम है, या जवाब किसी मौजूदा गाइड में है।" if hi else "“–” means there is not enough evidence yet, or an existing guide already answers it.") + '<div class="table-wrap">', 1)


def score_tables(m: str, hi: bool) -> str:
    tail = ", टेस्ट का रनटाइम नहीं" if hi else ", not measured runtime"
    if m.count(tail) >= 3:
        text = "बैटरी के mAh क्षमता बताते हैं, टेस्ट में चलने का समय नहीं।" if hi else "The mAh figures are capacity, not running time from a test."
        m = m.replace(tail, "").replace("</h1>", "</h1>\0", 1)
        first = re.search(r"<(?:div|section)\b[^>]*(?:table-wrap|answer-numbers|score)", m)
        m = m[:first.start()] + note(text) + m[first.start():] if first else m.replace("\0", note(text), 1)
        m = m.replace("\0", "")
    long = (r"<b>न लें अगर</b> आप कई ऐप साथ चलाते हैं \(4 GB RAM\) या आप भारी गेम खेलते हैं \(साधारण चिप\)।" if hi else
            r"<b>Skip it if</b> you keep many apps open \(4 GB RAM\), or you play heavy games \(basic chip\)\.")
    return re.sub(long, "<b>कमी:</b> 4 GB RAM, साधारण चिप" if hi else "<b>Weak spots:</b> 4 GB RAM, basic chip", m)


def parents_updates(m: str, hi: bool) -> str:
    # Each phone keeps its shop link; the dates and the caution move to the shared note.
    m = re.sub(r"<p>बजट प्रमाण जाँच: 3 Nov 2026\. स्पेक रिकॉर्ड जाँच: 3 Nov 2026\. (<a [^>]*>)तारीख़ वाला पुराना विक्रेता प्रमाण \(आज का ऑफर नहीं\)</a></p>", r"<p>\1दुकान का पेज</a></p>", m)
    return once(m, [r"<p>इसी RAM/स्टोरेज वेरिएंट की आज की विक्रेता कीमत जाँचें।[^<]*</p>"],
                "दाम और स्पेक्स 3 नवंबर 2026 को देखे गए थे। खरीदने से पहले उसी RAM और स्टोरेज वाले फ़ोन का आज का दाम देखें।", r'<section class="answer-live-price"|<h4')


def fifty_thousand(m: str, hi: bool) -> str:
    dates = re.findall(r"<p>(?:Budget evidence checked|बजट प्रमाण की जाँच): (<time[^>]*>[^<]*</time>)\.?</p>", m)
    if len(dates) < 3 or len(set(dates)) != 1:
        return m
    m = re.sub(r"<p>(?:Budget evidence checked|बजट प्रमाण की जाँच): <time[^>]*>[^<]*</time>\.?</p>", "\0", m)
    text = f'<p class="cw-once">{"इन फ़ोन के दाम" if hi else "Prices for these phones were checked on"} {dates[0]}{" को देखे गए।" if hi else "."}</p>'
    at = m.rfind("<ul", 0, m.index("\0"))
    return (m[:at] + text + m[at:]).replace("\0", "")


def related_dates(m: str, hi: bool) -> str:
    """The check date of another phone belongs on that phone's page."""
    line = r'<p class="mobile-fact-small">Specs checked: <time[^>]*>[^<]*</time></p>'
    return re.sub(line, "", m) if len(re.findall(line, m)) >= 3 else m


# --- weight ---------------------------------------------------------------------

# The order of the figures in data-f on each card; assets/cw-phone-list.js reads the same list.
FIGURES = ("mah", "hz", "w", "inch", "main", "uw", "front", "ip", "ois", "sec", "price")


def phone_list(m: str, hi: bool) -> str:
    """One line of facts and one of price on each card; the filters read the figures from one attribute."""
    def card(k: re.Match) -> str:
        c = k.group(0)
        head, body = c[:c.index(">")], c[c.index(">") + 1:]
        value = lambda name: (re.search(rf'\bdata-{name}="([^"]*)"', head) or ["", ""])[1]
        chip, words = html.unescape(value("chip")), html.unescape(value("words"))
        words = " ".join(w for w in words.replace(chip, " ").split() if not re.fullmatch(r"IP\d\w*|/|&|5G", w))
        figures = "|".join(value(name) for name in FIGURES).rstrip("|")
        head = f'<article class="repo-phone" id="{value_of(head, "id")}" data-f="{figures}"' + (f' data-words="{esc(words)}"' if words else "") + f' data-name="{value("name")}">'
        own = re.search(r'<h3><a href="([^"#]+)"', body)
        rows = [(plain(a), b.strip()) for a, b in re.findall(r"<li><span>([^<]*)</span>(.*?)</li>", body, re.S)]
        said = [({"Main camera": "Camera ", "मुख्य कैमरा": "कैमरा "}.get(a, "")) + b.rstrip(".") for a, b in rows if a not in ("Source", "स्रोत")]
        said = said or [plain(b) for b in re.findall(r"<li>((?!<span>).*?)</li>", body, re.S)[:1]]  # "being checked"
        said = [re.sub(r"^Qualcomm (?=Snapdragon)|(?<=\w) Mobile Platform$", "", x) for x in said]  # the same chip name, said shorter
        facts = f'<p class="repo-facts">{" · ".join(said)}</p>' if said else ""
        body = re.sub(r'<ul class="repo-facts">.*?</ul>', lambda _: facts, body, count=1, flags=re.S)
        body = re.sub(r' · Recorded price only\. Confirm stock, delivery PIN and final total (?:on|at) [^<]*?\.(?=</p>)', "", body)
        body = re.sub(r"। आज का दाम दुकान पर देखें।(?=</p>)", "", body)
        body = re.sub(r' data-cw-dated-phone-price="[^"]*"', "", body)
        body = re.sub(r'<time datetime="[^"]*">([^<]*)</time>', r"\1", body)
        # The date stands on the card, and the note above the list says that it is not today's price.
        body = body.replace(" <small>(dated, not today's price)</small>", "").replace("; dated, not today's price)", ")")
        body = body.replace("Sold out: last listed at", "Sold out:").replace("अभी बिक चुका है। पिछली बार लिखा दाम:", "बिक चुका:")
        body = re.sub(r'<a class="repo-open" href="/(?:hi/)?phones/all/#[^"]*">[^<]*</a>', "", body)  # it opened this same card
        if own:  # everything taken off here is on the phone's own page, which the name opens
            body = re.sub(r'<a class="repo-open" href="[^"]*">[^<]*</a>', "", body)
            body = re.sub(r'<a rel="nofollow noopener noreferrer" href="https://www\.(flipkart|amazon)\.(?:com|in)/[^"]*">[^<]*</a>', lambda x: x.group(1).title(), body)
            body = re.sub(r'<details class=["\']cw-(?:conditional-bank|phone-box)["\']>.*?</details>', "", body, flags=re.S)
            body = re.sub(r'(<p class="cw-launch-price">.*?)(?:\.| ·)? <a href="[^"]*">.*?</p>', r"\1</p>", body, flags=re.S)
            body = re.sub(r'<p class="cw-extra-listing">.*?</p>', "", body, flags=re.S)
        body = body.replace('rel="nofollow noopener noreferrer"', 'rel="nofollow noopener"')
        for credit in ("In-store photo by Coupon World.", "Coupon World की दुकान पर ली फ़ोटो."):
            body = body.replace(f"<figcaption>{credit}</figcaption>", "").replace(credit + " · ", "").replace(credit + " ", "")
        return head + body.replace(' style="margin:.25rem 0"', "").replace(' style="display:block;width:min(100%,10rem);height:auto"', "")
    newest = max(re.findall(r'<time datetime="(\d{4}-\d\d-\d\d)', m), default="")
    m = re.sub(r'<article class="repo-phone".*?</article>', card, m, flags=re.S)
    text = ("दाम उसी तारीख के हैं जो साथ लिखी है; लॉन्च दाम आज का ऑफ़र नहीं। RAM, स्टॉक और आख़िरी दाम दुकान पर मिलाएँ। बैंक ऑफ़र, डिब्बे का सामान और दुकान के लिंक फ़ोन के अपने पेज पर हैं। दुकान में ली फ़ोटो Coupon World की हैं।" if hi else
            "Each price is from the date beside it; a launch price is the maker’s, not a current offer. Match the version, stock and final total at the store. Bank offers, box contents and store links are on each phone’s own page. In-store photos are by Coupon World.")
    when = f' {"सबसे नया दाम" if hi else "Newest price"}: <time datetime="{newest}">{newest}</time>{"।" if hi else "."}</p>' if newest else "</p>"
    return m.replace('<section class="repo-brand"', note(text).replace("</p>", when) + '<section class="repo-brand"', 1)


def value_of(tag: str, name: str) -> str:
    return re.search(rf'\s{name}="([^"]*)"', tag).group(1)


def price_watch(m: str, hi: bool) -> str:
    """The pop-up repeated the whole sheet of its card; the script now shows the card's own sheet there."""
    m = re.sub(r'(<dialog id="phone-specs-\d+".*?<h3>[^<]*</h3>)<dl>.*?</dl>', r"\1", m, flags=re.S)

    def sheet(k: re.Match) -> str:
        last = ""

        def row(r: re.Match) -> str:
            nonlocal last
            link = re.search(r'\s*<a href="([^"]+)" aria-label="[^"]*">([^<]*)</a>', r.group(0))
            if not link:
                return r.group(0)
            same, last = link.group(1) == last, link.group(1)
            return r.group(0).replace(link.group(0), "" if same else f' <a href="{link.group(1)}">{link.group(2)}</a>')
        return re.sub(r"<div><dt>.*?</div>", row, k.group(0), flags=re.S)
    # A phone with its own page keeps its full sheet there; the card keeps the summary and the link.
    m = re.sub(r'<details class="phone-watch-allspecs">(?:(?!</details>).)*</details>(?=<p class="phone-watch-internal-link">)', "", m, flags=re.S)
    m = re.sub(r'<details class="phone-watch-allspecs">.*?</details>', sheet, m, flags=re.S)
    m = m.replace(", as listed by vivo India.", ".").replace(", as stated by vivo India.", ".")
    m = once(m, [r"<figcaption>Illustration · not a photo of this model</figcaption>", r"(?:<br>)?(?:Source reviewed 2026-11-22|Reviewed 22 Nov 2026)[^<]*", r"(?<=</a>) · Recheck price and stock"],
             SAID_DRAWING[0] + " Store prices here were read on 22 November 2026; check price and stock with the store.", r'<section id="reported-top-five"')
    m = re.sub(r"<p[^>]*>Manufacturer specifications are available in the dialog\.</p>", "", m)
    return m.replace('<section id="reported-top-five"', note("In each sheet, a row without its own link comes from the source linked above it.") + '<section id="reported-top-five"', 1)


def tv_list(m: str, hi: bool) -> str:
    """Every card opens the same viewer of the TV's own page, and the compare data keeps only what the card does not print."""
    m = re.sub(r'<dialog class="tv-spec-dialog" id="tv-spec-\d+".*?</dialog>', "", m, flags=re.S)
    shared = 'id="tv-shared-spec"' in m
    m = re.sub(r' data-tv-spec="tv-spec-\d+"', ' data-tv-spec="tv-shared-spec"' if shared else "", m)
    if "data-tv-spec=" not in m:  # nothing on this page opens the viewer
        m = re.sub(r'<dialog class="tv-spec-dialog".*?</dialog>', "", m, flags=re.S)
        m = re.sub(r"<style>\s*\.tv-spec-dialog.*?</style>", "", m, flags=re.S)
        m = re.sub(r'<script>\s*document\.addEventListener\("click", event => \{\s*const trigger = event\.target\.closest\("\[data-tv-spec\]"\).*?</script>', "", m, flags=re.S)
        # The TV's name is already the link to its page.
        m = re.sub(r'(<div class="card-foot">)<a href="[^"]*">पूरी जानकारी →</a>', r"\1", m)

    def names(k: re.Match) -> str:
        data = json.loads(k.group(1))
        for part in data.get("@graph", []) if isinstance(data, dict) else []:
            for entry in part.get("itemListElement", []) if part.get("@type") == "ItemList" else []:
                entry.pop("name", None)  # a list of page addresses needs no second copy of the names
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") + "</script>"
    m = re.sub(r'<script type="application/ld\+json">(.*?)</script>', names, m, flags=re.S)

    def card(k: re.Match) -> str:
        c = re.sub(r"<div><dt>[^<]*</dt><dd>(?:Not confirmed|पुष्टि बाकी)</dd></div>", "", k.group(0))
        c = c.replace('<div class="badges uses"></div>', "").replace("<summary>और जानकारी व दुकानें</summary>", "<summary>और जानकारी</summary>")
        c = c.replace(">Flipkart पर खोजें ↗", ">Flipkart खोज ↗").replace(">Croma पर खोजें ↗", ">Croma खोज ↗")
        name = re.search(r"<h3>(.*?)</h3>", c, re.S)
        c = re.sub(r'<p class="tv-model-code">([^<]*)</p>', lambda r: "" if name and r.group(1) in plain(name.group(1)) else r.group(0), c)
        shown = {plain(v) for v in re.findall(r"<dd>(.*?)</dd>", c, re.S)}

        def keep(r: re.Match) -> str:
            data = json.loads(html.unescape(r.group(1)))
            data["specs"] = {a: b for a, b in data["specs"].items() if a not in ("Size", "Panel") and b not in shown}
            if data == {"specs": {}}:
                return ""
            return " data-compare-record='" + html.escape(json.dumps(data, ensure_ascii=False, separators=(",", ":")), quote=False).replace("'", "&#39;") + "'"
        return re.sub(r" data-compare-record='([^']*)'", keep, c, count=1)
    return re.sub(r'<article class="tv50-card".*?</article>', card, m, flags=re.S)


def earbud_list(m: str, hi: bool) -> str:
    """The comparison reads each card's own sheet, so the second copy of all 20 sheets goes."""
    m = re.sub(r'<script type="application/json" id="cr-payload">.*?</script>', '<script type="application/json" id="cr-payload">{"category":"accessories","from":"cards"}</script>', m, flags=re.S)
    m = re.sub(r'(<a class="cw-spec-src" href="[^"]+" aria-label="[^"]*") title="[^"]*"', r"\1", m)
    return re.sub(r'\sdata-search="[^"]*"', "", m)


RULES = {
    "/": (home,), "/seo/top-30-phone-research-india.html": (top_thirty,), "/hi/seo/top-30-phone-research-india.html": (top_thirty,),
    "/guides/phone-budget-guides/": (budget_guides,), "/hi/guides/phone-budget-guides/": (budget_guides,),
    "/guides/smartphone-buying-guide/": (buying_guide,), "/hi/guides/smartphone-buying-guide/": (buying_guide,),
    "/accessories/earbuds-20/": (earbuds, earbud_list), "/accessories/": (accessories,), "/phones/": (catalogue,), "/hi/phones/": (catalogue,),
    "/phones/upcoming-india/": (upcoming,), "/phones/new-india-mobiles/": (new_models,), "/phones/under-15000/": (under_fifteen,),
    "/answers/coverage/": (coverage,), "/hi/answers/coverage/": (coverage,),
    "/answers/5g-mobile-under-30000/": (score_tables,), "/hi/answers/5g-mobile-under-30000/": (score_tables,),
    "/hi/answers/long-software-updates-phone-under-18000-parents-ke-liye/": (parents_updates,),
    "/seo/phones-under-50000.html": (fifty_thousand,), "/hi/seo/phones-under-50000.html": (fifty_thousand,),
    "/phones/all/": (phone_list,), "/hi/phones/all/": (phone_list,), "/seo/india-30-phone-price-watch.html": (price_watch,),
    "/tvs/": (tv_list,), "/hi/tvs/": (tv_list,),
}

# --- titles and a missing date ------------------------------------------------

TITLES = {
    "/phones/under-15000/redmi-15-5g/": "Redmi 15 5G price in India: variants, battery and charger",
    "/phones/under-15000/redmi-a7-pro-5g/": "Redmi A7 Pro 5G price in India: variants and update years",
    "/seo/phones-under-15000.html": "Best phones under ₹15,000: 8 GB RAM, 128 GB, 6,000 mAh",
}
# The day the phone's facts were last read (data/under_15000_current_research.json, checked_on).
DATES = {"/phones/under-15000/karbonn-rebel-4g/": ("2026-12-05", "5 December 2026")}


def titles_and_dates(root: Path) -> int:
    for route, title in TITLES.items():
        path = _file(root, route)
        m = path.read_text("utf-8")
        m = re.sub(r"<title>.*?</title>", f"<title>{esc(title)}</title>", m, count=1, flags=re.S)
        m = re.sub(r'(<meta (?:name|property)="(?:og:title|twitter:title)" content=")[^"]*', lambda k: k.group(1) + esc(title), m)
        path.write_text(m, "utf-8")
    for route, (day, words) in DATES.items():
        path = _file(root, route)
        m = path.read_text("utf-8")
        line = f'<p class="mobile-fact-small">Specs checked: <time datetime="{day}">{words}</time></p>'
        fresh = re.sub(r'(<section class="pc-panel" id="pc-specs".*?</div>)', lambda k: k.group(1) + line, m, count=1, flags=re.S)
        if fresh == m:
            raise RuntimeError(f"No place for the check date: {route}")
        path.write_text(fresh, "utf-8")
    return len(TITLES) + len(DATES)


# These scripts now read the slimmer pages, so browsers must not keep the old copy.
FRESH = re.compile(r"(/assets/(?:cw-phone-list|phone-watch-dialog|tv-picker|category-research)\.js)(?:\?v=[\w-]+)?")
CSS = '<link rel="stylesheet" href="/assets/cw-page-fixes.css?v=20261229">'


def publish(root: Path) -> dict:
    done = {"pages": 0, "pictures": 0, "titles_and_dates": titles_and_dates(root)}
    for path in sorted(root.rglob("*.html")):
        m = path.read_text("utf-8")
        if 'http-equiv="refresh"' in m:
            continue
        route = "/" + path.relative_to(root).as_posix().removesuffix("index.html")
        hi, fresh = route.startswith("/hi/"), m
        for rule in RULES.get(route, ()):
            fresh = rule(fresh, hi)
        fresh = FRESH.sub(r"\1?v=20261229", related_dates(fresh, hi))
        described = describe_pictures(fresh, hi)
        done["pictures"] += described != fresh
        if described != m:
            if CSS not in described:
                described = described.replace("</head>", CSS + "</head>", 1)
            path.write_text(described, "utf-8")
            done["pages"] += 1
    heavy = {str(p.relative_to(root)): p.stat().st_size for p in root.rglob("*.html") if p.stat().st_size > LIMIT}
    if heavy:
        # A warning, so that a daily data update never stops a release; test_page_fixes.py holds the limit.
        print(f"WARNING: pages over 150 KB: {heavy}")
    return done

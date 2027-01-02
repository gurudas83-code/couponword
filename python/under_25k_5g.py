"""The 5G page under 25,000: a quick answer, all five picks side by side, and their 5G bands.

The page showed bands for three phones it does not recommend. This table covers
the picks themselves, exactly as the maker or the India store listing prints
them, against the bands Jio and Airtel publish. A phone whose bands we could
not find says so. What remains of the older research stays on the page, folded.
"""
from __future__ import annotations

import re
from html import escape
from urllib.parse import urlencode

from python.phone_fact_pages import day
from python.under_30k_picks import store_cell

REVIEWED = "2026-12-28"
JIO = "https://www.jio.com/help/faq/mobile/jio-true-5g/about-5g/what-are-the-bands-on-which-jio-5g-is-available.html"
AIRTEL = "https://www.airtel.in/blog/prepaid/how-to-connect-airtel-5g-to-smartphones/"
BOTH = ("n1", "n3", "n8", "n28", "n78")
# name: (best for, main facts, charger in the box), each (English, Hindi)
FACTS = {
    "Nothing Phone (3a)": (("Most people", "ज़्यादातर लोग"), ("AMOLED, OIS and 2× zoom, 6 years of security updates", "AMOLED, OIS और 2× ज़ूम, 6 साल के security update"), ("Not in the box", "डिब्बे में नहीं")),
    "POCO X7 Pro 5G": (("Games", "गेम"), ("Dimensity 8400-Ultra, AMOLED, 6,550 mAh", "Dimensity 8400-Ultra, AMOLED, 6,550 mAh"), ("90 W in the box", "90 W, डिब्बे में")),
    "Infinix Hot 70 Pro 5G": (("Rain and water", "बारिश और पानी"), ("IP68, 6,000 mAh, LCD", "IP68, 6,000 mAh, LCD"), ("In the box", "डिब्बे में")),
    "realme P4x": (("Speed with a big battery", "तेज़ चिप, बड़ी बैटरी"), ("Dimensity 7400 Ultra, 7,000 mAh, LCD", "Dimensity 7400 Ultra, 7,000 mAh, LCD"), ("In the box", "डिब्बे में")),
    "OnePlus N6 5G": (("Biggest battery", "सबसे बड़ी बैटरी"), ("8,000 mAh, IP65, but 4 GB of RAM", "8,000 mAh, IP65, पर 4 GB RAM"), ("In the box", "डिब्बे में")),
}
# Bands Jio or Airtel uses that the phone lists, as printed, and where we read them.
BANDS = {
    "Nothing Phone (3a)": (BOTH, "https://in.nothing.tech/products/phone-3a", ("Nothing India", "Nothing India")),
    "POCO X7 Pro 5G": (BOTH, "https://www.flipkart.com/poco-x7-pro-5g-obsidian-black-256-gb/p/itm83a82908d7dbb/", ("Flipkart listing", "Flipkart लिस्टिंग")),
    "realme P4x": (("n1", "n3", "n8", "n28B", "n78"), "https://www.realme.com/in/realme-p4x-5g/specs", ("realme India", "realme India")),
    "Infinix Hot 70 Pro 5G": None, "OnePlus N6 5G": None,
}


def _table(head, rows) -> str:
    return ("<table><thead><tr>" + "".join(f'<th scope="col">{h}</th>' for h in head) + "</tr></thead><tbody>"
            + "".join(f'<tr><th scope="row">{a}</th>' + "".join(f"<td>{c}</td>" for c in rest) + "</tr>" for a, *rest in rows) + "</tbody></table>")


def _name(name: str, links: dict) -> str:
    return f'<a href="{escape(links[name])}">{escape(name)}</a>'


def note(newest: dict, hi: bool) -> str:
    a, b, c = (newest[n] for n in ("Nothing Phone (3a)", "POCO X7 Pro 5G", "OnePlus N6 5G"))
    first, last = min(o[4] for o in newest.values()), max(o[4] for o in newest.values())
    when = (f"{day(first, hi)} से {day(last, hi)} के बीच" if hi else f"between {day(first, hi)} and {day(last, hi)}") if first != last else (f"{day(last, hi)} को" if hi else f"on {day(last, hi)}")
    over = [name for name, observation in newest.items() if observation[0] >= 25000]
    warning = (" " + ("बजट से बाहर दर्ज वेरिएंट: " if hi else "Recorded variants over budget: ") +
               ", ".join(f"{name} ({newest[name][1]}/{newest[name][2]} GB, ₹{newest[name][0]:,})" for name in over) +
               ("। इन्हें ₹25,000 की पसंद न मानें।" if hi else ". These are comparisons, not under-₹25,000 picks.")) if over else ""
    if hi:
        return (f"<strong>ज़्यादातर लोग Nothing Phone (3a) लें</strong> (₹{a[0]:,})। गेम के लिए और डिब्बे में तेज़ चार्जर के लिए POCO X7 Pro (₹{b[0]:,}) लें। सबसे बड़ी बैटरी OnePlus N6 5G (₹{c[0]:,}) में है।</p>"
                f"<p>दाम {when} देखे। हमने ये फ़ोन ख़ुद नहीं चलाए; पसंद स्पेक्स से है। आज का दाम ₹25,000 से कम हो तभी लें।" + warning)
    return (f"<strong>Most people should buy the Nothing Phone (3a)</strong> (₹{a[0]:,}). For games, or a fast charger in the box, take the POCO X7 Pro (₹{b[0]:,}). For the biggest battery, look at the OnePlus N6 5G (₹{c[0]:,}).</p>"
            f"<p>We saw these prices {when}. We chose from specifications, not hands-on tests. Buy only if today’s price is still under ₹25,000." + warning)


def quick_table(newest: dict, links: dict, hi: bool, today=None) -> str:
    n = int(hi)
    rows = [(f"{_name(name, links)}<br><small>{seen[1]}/{seen[2]} GB</small>",
             f'<strong>{FACTS[name][0][n]}</strong><br>{FACTS[name][1][n]}<br><small>{"चार्जर" if hi else "Charger"}: {FACTS[name][2][n]}</small>', store_cell(seen, hi=hi, today=today) + (("<br><strong>बजट से बाहर</strong>" if hi else "<br><strong>Over budget</strong>") if seen[0] >= 25000 else "")) for name, seen in newest.items()]
    return ('<style>#top-picks .cw-dated-store{display:block}#top-picks .cw-pick .cw-dated-store{display:inline-block}</style>'
            f'<section class="cwq" id="picks-compared"><h2>{"पाँच फ़ोनों की तुलना" if hi else "Five phones compared"}</h2>'
            + _table(("फ़ोन", "किसके लिए", "देखा गया दाम") if hi else ("Phone", "Best for", "Price seen"), rows) + "</section>")


def bands(links: dict, hi: bool) -> str:
    n, rows = int(hi), []
    for name in FACTS:
        found = BANDS[name]
        if found:
            listed, url, label = found
            rows.append((_name(name, links), ", ".join(listed), f'<a href="{escape(url)}" rel="nofollow noopener noreferrer">{label[n]}</a>'))
        else:
            rows.append((_name(name, links), "हमारे देखे पेजों पर नहीं लिखे" if hi else "Not on the pages we read", "लेने से पहले विक्रेता से पूछें" if hi else "Ask the seller before you pay"))
    jio, airtel = (f'<a href="{u}" rel="nofollow noopener noreferrer">{t}</a>' for u, t in ((JIO, "Jio"), (AIRTEL, "Airtel")))
    if hi:
        return ('<section class="cwq" id="picks-bands"><h2>ये फ़ोन Jio और Airtel 5G पर चलेंगे?</h2>'
                f"<p><strong>पहले तीन में दोनों नेटवर्क के मुख्य 5G बैंड दर्ज हैं।</strong> {jio} n28, n78 और n258 बताता है; {airtel} n8, n3, n1, n78 और n258।</p>"
                + _table(("फ़ोन", "Jio/Airtel वाले बैंड, जो दर्ज हैं", "कहाँ लिखा है"), rows)
                + "<p><small>इन तीनों की सूची में n258 नहीं है। realme n28B लिखता है; अपने इलाके के लिए Jio से पूछ लें। बैंड होने का मतलब यह नहीं कि आपके घर पर सिग्नल अच्छा होगा।</small></p></section>")
    return ('<section class="cwq" id="picks-bands"><h2>Will these phones work on Jio and Airtel 5G?</h2>'
            f"<p><strong>Three of the five list the main 5G bands of both networks.</strong> {jio} names n28, n78 and n258. {airtel} names n8, n3, n1, n78 and n258.</p>"
            + _table(("Phone", "Jio and Airtel bands it lists", "Where we read it"), rows)
            + "<p><small>None of the three lists n258. realme writes n28B, so check with Jio for your area. A matching band does not promise a good signal at your home.</small></p></section>")


# Where each phone's specification was read, and its exact Amazon page when we have one.
MAKER = {
    "Nothing Phone (3a)": ("https://in.nothing.tech/products/phone-3a", "Nothing India"),
    "POCO X7 Pro 5G": ("https://www.po.co/global/product/poco-x7-pro/specs/", "POCO"),
    "Infinix Hot 70 Pro 5G": ("https://infinixmobiles.in/products/hot-70-pro", "Infinix India"),
    "realme P4x": ("https://www.realme.com/in/realme-p4x-5g/specs", "realme India"),
    "OnePlus N6 5G": ("https://www.oneplus.in/n6", "OnePlus India"),
}
AMAZON = {"POCO X7 Pro 5G": "https://www.amazon.in/dp/B0DT9TGGTT?tag=guru07cc-21"}
# OnePlus does not name the panel on its page; this listing does.
N6_SCREEN = "https://www.91mobiles.com/oneplus-n6-5g-price-in-india"


def specs(phones: dict, newest: dict, links: dict, hi: bool) -> str:
    """The full facts of the five picks themselves, from the recorded specification sheet."""
    n, cards = int(hi), []
    battery = f' (<a href="https://www.mi.com/global/support/faq/details/KA-522489/" rel="nofollow noopener noreferrer">{"भारत वाली बैटरी" if hi else "India battery"}</a>)'
    unknown = "हमारे रिकॉर्ड में नहीं" if hi else "Not on our record"
    for name, seen in newest.items():
        s = phones[name]["s"]
        chip = re.sub(r" 5G$", "", s["chip"])
        if name == "OnePlus N6 5G":
            short = f"6.8″ LCD, {s['hz']} Hz"
            screen = f'{short}, HD+ (720p) <small>(<a href="{N6_SCREEN}" rel="nofollow noopener noreferrer">91mobiles</a>)</small>'
        else:
            short = screen = f"{s['inch']}″ {'AMOLED' if 'AMOLED' in s['panel'] else s['panel']}, {s['hz']} Hz"
        power = f"{s['mah']:,} mAh, {s['w']} W"
        camera = f"{s['main']:.0f} MP" + (" OIS" if s.get("ois") == "YES" else "")
        if s.get("tele"):
            camera += f" + {s['tele']} MP " + ("2× ज़ूम" if hi else "2× zoom")
        if s.get("uw"):
            camera += f" + {s['uw']} MP " + ("अल्ट्रावाइड" if hi else "ultrawide")
        years = (f"लॉन्च से {s['sec']} साल" if hi else f"{s['sec']} years from launch") if s.get("sec") else unknown
        labels = ("स्क्रीन", "प्रोसेसर", "बैटरी और चार्जिंग", "पीछे का कैमरा", "सेल्फ़ी कैमरा", "पानी से बचाव", "Security update", "RAM/स्टोरेज, जो देखी") if hi else (
            "Display", "Processor", "Battery and charging", "Rear camera", "Front camera", "Water rating", "Security updates", "RAM/storage we checked")
        values = (screen, escape(chip), power, camera, f"{s['front']:.0f} MP", escape(s["ip"]), years, f"{seen[1]}/{seen[2]} GB")
        rows = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in zip(labels, values))
        url, label = MAKER[name]
        search = "https://www.amazon.in/s?" + urlencode({"k": f"{name} {seen[1]}GB {seen[2]}GB", "tag": "guru07cc-21"})
        amazon = AMAZON.get(name)
        shop = ("Amazon पर दाम देखें" if hi else "Check price on Amazon") if amazon else ("Amazon पर खोजें" if hi else "Search Amazon")
        cards.append(f'<details data-pick-spec="{escape(name, quote=True)}"><summary><strong>{escape(name)}</strong> · {short} · {escape(chip)} · {power}</summary><table><tbody>{rows}</tbody></table>'
                     f'<p>{"कंपनी का पेज" if hi else "Maker’s page"}: <a href="{url}" rel="nofollow noopener noreferrer">{label}</a>{battery if name == "POCO X7 Pro 5G" else ""} · {_name(name, links)} · '
                     f'<a href="{escape(amazon or search)}" rel="sponsored nofollow noopener noreferrer">{shop}</a></p></details>')
    return ('<style>#picks-specs details{margin:0 0 .6rem;border:1px solid #b9cbdc;border-radius:12px;background:#fff;padding:.3rem .8rem}#picks-specs summary{cursor:pointer;padding:.6rem 0;min-height:44px;box-sizing:border-box}#picks-specs tbody th{width:38%}</style>'
            f'<section class="cwq" id="picks-specs"><h2>{"पाँचों फ़ोन के स्पेक्स" if hi else "Full specs of the five phones"}</h2>'
            f'<p>{"पूरी जानकारी के लिए फ़ोन पर टैप करें।" if hi else "Tap a phone for its camera, water rating and updates."}</p>' + "".join(cards) + "</section>")


def buy_or_wait(hi: bool) -> str:
    from python.price_moves_page import rows
    moves = rows()
    dearer = sum(r["now"] > r["launch"] for r in moves)
    cheaper = sum(r["now"] < r["launch"] for r in moves)
    if hi:
        return ('<section class="cwq" id="buy-or-wait"><h2>दाम बढ़ रहे हैं: फ़ोन अभी लें या रुकें?</h2>'
                f"<p><strong>फ़ोन की ज़रूरत है तो अभी ले लें।</strong> हमने {len(moves)} फ़ोन के लॉन्च और अब के दाम मिलाए: {dearer} महँगे हुए और {cheaper} सस्ते। पुराना फ़ोन ठीक चल रहा है तो सिर्फ़ दाम बढ़ने के डर से न लें। "
                '<a href="/hi/guides/phone-price-now-or-wait/">किस फ़ोन का दाम कितना बदला, देखें</a></p></section>')
    return ('<section class="cwq" id="buy-or-wait"><h2>Prices are rising: buy now or wait?</h2>'
            f"<p><strong>If you need a phone, buy now.</strong> We compared {len(moves)} phones with their launch prices: {dearer} cost more today and {cheaper} cost less. If your phone still works well, do not rush only because prices may rise. "
            '<a href="/guides/phone-price-now-or-wait/">See how each price changed</a></p></section>')


def _drop(markup: str, opening: str) -> str:
    """Remove one whole section, with any sections inside it."""
    start = re.search(opening, markup)
    if not start:
        raise RuntimeError(f"The under-25,000 5G page changed; not found: {opening}")
    depth = 0
    for tag in re.finditer(r"<(/?)section\b[^>]*>", markup[start.start():]):
        depth += -1 if tag.group(1) else 1
        if not depth:
            return markup[:start.start()] + markup[start.start() + tag.end():]
    raise RuntimeError(f"A section of the under-25,000 5G page is not closed: {opening}")


# These described phones the page does not recommend, or repeated the band table above.
REPLACED = (r'<section id="answer-quick"', r'<section id="operator-band-check"', r'<section class="answer-numbers"', r'<section id="cw-front-prices"', r'<section id="answer-method"',
            r"<section[^>]*><h2>(?:Full sourced specs for (?:the first|all|both|this)|(?:पहले|सभी) \d+ फोन की पूरी|(?:दोनों|इस) फोन की पूरी)", r"<section[^>]*><h2>(?:Background sources for this answer|इस जवाब के लिए देखे गए स्रोत)")


def tidy(markup: str, hi: bool) -> str:
    """One story: the five picks. Drop the second phone list and lines said twice."""
    for opening in REPLACED:
        if hi and "cw-front-prices" in opening:
            continue
        markup = _drop(markup, opening)
    if not hi:
        markup = _drop(markup, r'<section id="cw-indexed-k14x-launch"')
    # The operator question is answered phone by phone above; the site notice below already covers AI help and testing.
    for gone in (r"<details><summary>(?:Do all these phones support my operator|क्या ये सभी फोन मेरे ऑपरेटर)(?:(?!</details>).)*</details>",):
        markup, count = re.subn(gone, "", markup, count=1, flags=re.S)
        if not count:
            raise RuntimeError(f"The under-25,000 5G page changed; not found: {gone}")
    return markup


def fold(markup: str, hi: bool) -> str:
    """Last step: everything between the answers and the reader questions goes under one heading to open."""
    markup = tidy(markup, hi)
    start = re.search(r'<nav class="answer-toc".*?</nav>', markup, re.S)
    asked = re.search(r'<section id="cw-asked".*?</section>', markup, re.S)
    if asked:  # reader questions stay in view, after the folded part
        markup = markup.replace(asked.group(0), "", 1)
        start = re.search(r'<nav class="answer-toc".*?</nav>', markup, re.S)
    end = markup.find('<section class="browse-more"')
    if not start or start.start() > end:
        raise RuntimeError("The under-25,000 5G page changed; review what is folded")
    body = markup[start.end():end]
    if len(re.findall(r"<section\b", body)) != body.count("</section>"):
        raise RuntimeError("The folded part of the under-25,000 5G page is not whole")
    label = "हमने कैसे चुना, और ज़्यादा बजट में क्या मिलेगा" if hi else "How we chose, and what a bigger budget adds"
    return (markup[:start.start()] + f'<details class="cw-more-research" id="more-research"><summary><strong>{label}</strong></summary>{body}</details>' + (asked.group(0) if asked else "") + markup[end:]).replace(
        "</head>", "<style>.cw-more-research{margin:24px 0;padding:14px 16px;border:1px solid #b9cbdc;border-radius:12px;background:#fff}.cw-more-research>summary{cursor:pointer;min-height:44px;display:flex;align-items:center;color:#10283f}</style></head>", 1)

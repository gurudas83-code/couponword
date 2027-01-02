"""The ten pages we want to lift first: answer, small table, four plain questions, links from the homepages.

The month in a title is the month of the newest store price on that page, never today's
date: if the daily price job stops, the title stops moving too. A price in the opening line
or the table is read from the page's own picks, so it can never disagree with them.
FAQ markup repeats the visible questions only. Google stopped showing FAQ rich results on
7 May 2026, so it is there to describe the page, not to win a bigger result.
"""
from __future__ import annotations

import html
import json
import re
from datetime import datetime
from html import escape
from pathlib import Path

from python.phone_answers import CSS

MONTHS = {"जनवरी": 1, "फ़रवरी": 2, "मार्च": 3, "अप्रैल": 4, "मई": 5, "जून": 6, "जुलाई": 7, "अगस्त": 8, "सितंबर": 9, "अक्टूबर": 10, "नवंबर": 11, "दिसंबर": 12}
HINDI = {v: k for k, v in MONTHS.items()}
STYLE = ("<style>.ten-pick{width:100%;border-collapse:collapse;table-layout:fixed;background:#fff;margin:.6rem 0 .3rem;font-size:.95rem;min-width:0}.ten-pick :is(th,td){border:1px solid #c9d8e4;padding:.55rem .5rem;text-align:left;vertical-align:top;white-space:normal;overflow-wrap:anywhere;color:#142d42}"
         ".ten-pick thead th{background:#eaf1f8}.ten-pick thead th:nth-child(2){width:38%}#answer-quick .ten-pick{font-size:.88rem}#answer-quick .ten-pick :is(th,td){padding:.5rem .35rem}.ten-answer{margin:.8rem 0}.ten-answer p{margin:.4rem 0}.ten-answer small{color:#465a6d}</style>")

# route: title without the month, opening line, the four questions. {Name} becomes "Name (₹price)".
E20 = ("5G phones under ₹20,000: 5 picks",
       "Most people should buy the {realme P3}. For steadier photos take the {POCO M7 Pro 5G}; for a quick chip and a long battery, the {vivo T4x 5G}. For six years of updates, look at the {Samsung Galaxy F16 5G}.",
       (("Which is the best 5G phone under ₹20,000?", "The {realme P3}, for most people: 8 GB of RAM, an AMOLED screen and a 6,000 mAh battery in one phone. The others on this page beat it at one thing each."),
        ("Do these phones come with a charger?", "The realme P3, POCO M7 Pro and vivo T4x do. The Samsung Galaxy F16 box lists a USB-C cable but no wall charger, so add its cost."),
        ("How many years will a phone under ₹20,000 last?", "Plan on three to four. Security updates for the realme P3 end around March 2029 and for the vivo T4x around March 2028. The Samsung F16 is promised six years from launch."),
        ("What if I want to spend less?", "The {POCO M7 Pro 5G} is the cheapest of our five. For less than that, see <a href=\"/seo/phones-under-10000.html\">phones under ₹10,000</a>, which are mostly 4G.")))
H20 = ("₹20,000 तक के 5G फ़ोन: 5 पसंद",
       "ज़्यादातर लोग {realme P3} लें। कम रोशनी की फ़ोटो के लिए {POCO M7 Pro 5G} और लंबी बैटरी के लिए {vivo T4x 5G} देखें। छह साल के अपडेट चाहिए तो {Samsung Galaxy F16 5G}।",
       (("₹20,000 तक का सबसे बढ़िया 5G फ़ोन कौन सा है?", "ज़्यादातर लोगों के लिए {realme P3}: 8 GB RAM, AMOLED स्क्रीन और 6,000 mAh बैटरी एक साथ। बाकी चार फ़ोन किसी एक बात में इससे आगे हैं।"),
        ("क्या इनके डिब्बे में चार्जर मिलता है?", "realme P3, POCO M7 Pro और vivo T4x में मिलता है। Samsung Galaxy F16 के डिब्बे में USB-C केबल लिखी है, वॉल चार्जर नहीं; उसका खर्च जोड़ें।"),
        ("₹20,000 का फ़ोन कितने साल चलेगा?", "तीन से चार साल मानकर चलें। realme P3 के security update करीब मार्च 2029 तक और vivo T4x के करीब मार्च 2028 तक हैं। Samsung F16 में लॉन्च से छह साल का वादा है।"),
        ("इससे सस्ता कौन सा लें?", "हमारे पाँच में सबसे सस्ता {POCO M7 Pro 5G} है। उससे भी कम बजट है तो <a href=\"/hi/seo/phones-under-10000.html\">₹10,000 तक के फ़ोन</a> देखें, वे ज़्यादातर 4G हैं।")))
PAGES = {
    "/answers/5g-mobile-under-20000/": E20, "/hi/answers/5g-mobile-under-20000/": H20,
    "/answers/5g-mobile-under-25000/": ("Best 5G phones under ₹25,000: 5 compared", "",
        (("Which is the best 5G phone under ₹25,000?", "The {Nothing Phone (3a)}, for most people. For games, the {POCO X7 Pro 5G} has the faster chip."),
         ("Do these phones come with a charger?", "The POCO X7 Pro has a 90 W charger in the box. The Nothing Phone (3a) has none, so add its cost."),
         ("How many years will a phone under ₹25,000 last?", "The Nothing Phone (3a) has security updates until about March 2031. The POCO X7 Pro stops around January 2029."),
         ("What if I want to spend less?", "See <a href=\"/answers/5g-mobile-under-20000/\">5G phones under ₹20,000</a>. The realme P3 there also has 8 GB of RAM and an AMOLED screen."))),
    "/answers/5g-mobile-under-30000/": ("Best 5G phones under ₹30,000: 5 picks",
        "Take the {POCO X7 Pro 5G} for speed and games. Take the {Samsung Galaxy M47 5G} for six years of updates, or the {vivo T5x 5G} for rough use and water. To spend much less, the {realme P3 5G} has an AMOLED screen.",
        (("Which is the best 5G phone under ₹30,000?", "The {POCO X7 Pro 5G} leads our ranking on its chip, battery and charging. It costs well under the limit too."),
         ("How many years will a phone under ₹30,000 last?", "It depends on the updates. The Samsung Galaxy M47 is promised six years; the POCO X7 Pro stops around January 2029."),
         ("What if I want to spend less?", "See <a href=\"/answers/5g-mobile-under-25000/\">5G phones under ₹25,000</a>. Three of our five picks here already cost less than that."))),
    "/answers/camera-sabse-acha-under-30k/": ("Best camera phones under ₹30,000: 3 picks", "",
        (("Which phone has the best camera under ₹30,000?", "The {Nothing Phone (3a)}, for most people, because of its separate 2× zoom camera. For groups and rain, the {Samsung Galaxy A36 5G}."),
         ("Do these camera phones come with a charger?", "Only the POCO X7 Pro. The Nothing Phone (3a) and Galaxy A36 have none in the box."),
         ("How many years will they last?", "The Nothing Phone (3a) and Galaxy A36 get six years of security updates from launch. The POCO X7 Pro stops around January 2029."),
         ("What if I want to spend less?", "See <a href=\"/answers/camera-mast-hona-chahiye-20k-tak/\">camera phones under ₹20,000</a>. Look for OIS there, not megapixels."))),
    "/hi/answers/camera-mast-hona-chahiye-20k-tak/": ("₹20,000 तक के कैमरा फ़ोन: OIS वाली 3 पसंद", "",
        (("₹20,000 तक सबसे अच्छा कैमरा फ़ोन कौन सा है?", "कम पैसे में {POCO M7 Pro 5G}, इसके मुख्य कैमरे में OIS है। लंबे अपडेट भी चाहिए तो {Samsung Galaxy F70 5G} देखें।"),
         ("ये फ़ोन कितने साल चलेंगे?", "Samsung Galaxy F70 में सितंबर 2031 तक अपडेट बताए गए हैं। Infinix Note 40 में सिर्फ़ 36 महीने का वादा था, इसलिए लंबे समय के लिए Samsung बेहतर है।"),
         ("क्या 108 MP वाला कैमरा 50 MP से अच्छा होता है?", "ज़रूरी नहीं। ज़्यादा MP से फ़ोटो को काटकर बड़ा करना आसान होता है। कम रोशनी में OIS और फ़ोन की प्रोसेसिंग ज़्यादा काम आती है।"),
         ("इससे ज़्यादा बजट हो तो?", "<a href=\"/hi/answers/camera-sabse-acha-under-30k/\">₹30,000 तक के कैमरा फ़ोन</a> देखें, वहाँ अलग ज़ूम कैमरा भी मिलता है।"))),
    "/answers/25000-tak-8gb-ram-mobile-college-use/": ("Best 8 GB RAM phones for college under ₹25,000", "", ()),
    "/seo/phones-under-10000.html": ("Phones under ₹10,000 in India: what is left",
        "Check the total for your PIN first. The {Samsung Galaxy F05} needs a separate adapter. The {Redmi A3x} has 128 GB of storage. The {Lava Bold N2 Lite} here is the 3/64 GB Nilgiri Blue pack. Kolar Gold has a separate listing. All three are 4G.",
        (("Which is the best phone under ₹10,000?", "For storage, check the {Redmi A3x} 4/128 GB. Only buy if the exact pack is available and the total after fees, delivery and any adapter is below ₹10,000. A Notify Me button does not confirm stock."),
         ("Do these phones come with a charger?", "The Lava Bold N2 Lite and Redmi A3x list one. The Samsung Galaxy F05 does not, so add its cost."),
         ("How many years will a phone under ₹10,000 last?", "About two to three for calls, WhatsApp and UPI. With 3 or 4 GB of RAM it will feel slow sooner if you keep many apps open."))),
    "/answers/galaxy-a36-vs-galaxy-a56/": ("Samsung Galaxy A36 vs A56: which to buy", "",
        (("Do the Galaxy A36 and A56 come with a charger?", "No. Neither has one in the box. Both take up to 45 W."),
         ("Is there a cheaper choice than the Galaxy A36?", "The <a href=\"/phones/nothing-phone-3a/\">Nothing Phone (3a)</a>. It adds a 2× zoom camera, but it is rated only for splashes, while the A36 is IP67."))),
    "/tvs/42-inch/": ("42-inch TV in India: prices, size and desk fit",
        "The LG C6 is 93.2 cm wide at 42 inches and 107.1 cm at 48 inches. A 107 cm opening is too narrow for the 48 even before allowing for ventilation. Check the model and delivery PIN in the store table. For DTH, compare the 43-inch LED too.",
        (("Which is the best 42-inch TV in India?", "The LG OLED evo C6 42 (OLED42C6PLA) is the newest one we could price. Check stock and the India warranty first."),
         ("How many years will a 42-inch OLED last?", "No maker gives a figure in years. Ask how long the panel is covered, and avoid leaving a still picture on it for hours."),
         ("What is cheaper than a 42-inch OLED?", "A <a href=\"/tvs/43-inch/\">43-inch LED TV</a>. It is almost the same width and costs far less."))),
}
# Where the page already has its own first table of picks, a second one would only repeat it.
NO_TABLE = {"/answers/5g-mobile-under-25000/", "/answers/galaxy-a36-vs-galaxy-a56/", "/tvs/42-inch/"}
plain = lambda s: " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def file_of(root: Path, route: str) -> Path:
    return root / route.strip("/") / "index.html" if route.endswith("/") else root / route.strip("/")


def when(text: str):
    if m := re.search(r"(\d{1,2}) ([^\s\d]+) (20\d\d)", text):
        if m[2] in MONTHS:
            return datetime(int(m[3]), MONTHS[m[2]], int(m[1]))
        for shape in ("%d %b %Y", "%d %B %Y"):
            try:
                return datetime.strptime(m[0], shape)
            except ValueError:
                pass
    return None


def picks(markup: str) -> list[dict]:
    """The page's own pick cards: name, link, what it is for, price and the day it was seen."""
    out = []
    for card in re.findall(r'<article class="cw-pick".*?</article>', markup, re.S):
        head = re.search(r'<h3><a href="([^"]+)">(.*?)</a></h3>', card, re.S)
        role = re.search(r'class="cw-role">(.*?)</p>', card, re.S)
        text = plain(card[card.find("</h3>"):])
        price = re.search(r"₹([\d,]+)", text)
        if head:
            out.append({"n": plain(head[2]), "u": head[1], "role": role[1] if role else "", "price": price[0] if price else "", "date": when(text) if price else None,
                        "notify": "Notify Me" in text, "over": 'data-over-budget="true"' in card})
    return out


def fill(text: str, found: list[dict], linked: bool) -> str:
    by = {p["n"]: p for p in found}

    def one(m):
        p = by.get(m[1])
        if not p:
            raise RuntimeError(f"{m[1]} is no longer a pick on this page; review python/ten_pages.py")
        name = f'<a href="{p["u"]}">{escape(p["n"])}</a>' if linked else escape(p["n"])
        return name + (f' ({p["price"]})' if p["price"] else "")
    return re.sub(r"\{([^}]+)\}", one, text)


def month(found: list[dict], markup: str, hi: bool) -> str:
    dates = [p["date"] for p in found if p["date"]] or [d for d in (when(x) for x in re.findall(r"₹[\d,]+[^₹]{0,60}?\d{1,2} \w+ 20\d\d", plain(markup))) if d]
    if not dates:
        return ""
    new = max(dates)
    return f"{HINDI[new.month]} {new.year}" if hi else new.strftime("%b %Y")


def lift(markup: str, route: str) -> str:
    title, lead, asked = PAGES[route]
    hi, found = route.startswith("/hi/"), picks(markup)
    if route == "/seo/phones-under-10000.html" and len(found) == 3 and all(p["over"] or p["notify"] for p in found):
        lead = "None of these three general listings confirmed a purchase under ₹10,000. " + lead
    stamp = month(found, markup, hi)
    if stamp:
        title = f"{title} ({stamp})"
    old = re.search(r"<title>(.*?)</title>", markup, re.S)[1]
    markup = markup.replace(f"<title>{old}</title>", f"<title>{escape(title)}</title>", 1)
    markup = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)title" content=")[^"]*', lambda m: m[1] + escape(title), markup)
    body = f'<p><strong>{"सीधा जवाब:" if hi else "Short answer:"}</strong> {fill(lead, found, True)}</p>' if lead else ""
    shown = [p for p in found if p["price"] and p["date"]]
    if route not in NO_TABLE and len(shown) > 1:
        rows = "".join(f'<tr><th scope="row"><a href="{p["u"]}">{escape(p["n"])}</a></th><td>{p["role"]}</td><td>{p["price"]}<br><small>{"जाँचा" if hi else "Checked"}: {p["date"].day} {HINDI[p["date"].month] if hi else p["date"].strftime("%b")}'
                       f'{" · Notify Me" if p["notify"] else ""}{" · Over budget" if p["over"] else ""}</small></td></tr>' for p in shown)
        heads = ("फ़ोन", "किसके लिए", "दाम") if hi else ("Phone", "Best for", "Price seen")
        body += f'<table class="ten-pick"><thead><tr>{"".join(f"<th scope=col>{h}</th>" for h in heads)}</tr></thead><tbody>{rows}</tbody></table>'
    if body:
        block = f'<div class="ten-answer">{body}</div>'
        quick = re.search(r'<section id="answer-quick".*?</section>', markup, re.S)
        if quick and lead:  # one short answer, not two
            more = "".join(re.findall(r'<a href="#[^"]+">[^<]*</a>', quick[0]))
            markup = (markup[:quick.start()] + f'<section id="answer-quick" class="quick-answer"><h2>{"सीधा जवाब" if hi else "Short answer"}</h2>'
                      + block.replace(f'<strong>{"सीधा जवाब:" if hi else "Short answer:"}</strong> ', "") + (f"<p>{more}</p>" if more else "") + "</section>" + markup[quick.end():])
        elif quick:
            markup = markup[:quick.end()] + block + markup[quick.end():]
        else:
            first = re.search(r'<section id="top-picks"><h2>(?:Short answer|सीधा जवाब)[^<]*</h2>\s*<p>.*?</p>', markup, re.S)
            spot = first.end() if first else markup.index("</h1>") + 5
            markup = markup[:spot] + block + markup[spot:]
    have = {plain(q) for q in re.findall(r"<summary[^>]*>(.*?)</summary>", markup, re.S)}
    new = [(q, fill(a, found, True)) for q, a in asked if q not in have]
    if new:
        head = "आम सवाल: कौन सा लें, चार्जर और कितने साल" if hi else "Quick questions before you buy"
        section = f'<section class="cw-faqs" id="buyer-basics"><h2>{head}</h2>' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in new) + "</section>"
        spots = [i for i in (markup.find(x) for x in ('<section id="answer-checks"', '<section id="cw-asked"', '<section class="browse-more"', '<section id="more-phones"', '<section class="cw-faqs cw-new"')) if i > 0]
        at = min(spots) if spots else markup.rindex("</main>")
        markup = markup[:at] + section + markup[at:]
    if '"FAQPage"' not in markup and (pairs := [(plain(q), plain(a)) for q, a in re.findall(r"<details><summary>([^<]*\?)</summary><p>(.*?)</p></details>", markup, re.S)]):
        node = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "hi-IN" if hi else "en-IN",
                "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs[:10]]}
        markup = markup.replace("</head>", f'<script type="application/ld+json">{json.dumps(node, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script></head>', 1)
    return markup.replace("</head>", STYLE + (CSS if ".cw-faqs{" not in markup else "") + "</head>", 1)


def home(root: Path, hi: bool) -> int:
    path = root / ("hi/index.html" if hi else "index.html")
    markup = path.read_text("utf-8")
    rows = [(r, plain(re.search(r"<h1[^>]*>(.*?)</h1>", file_of(root, r).read_text("utf-8"), re.S)[1])) for r in PAGES]
    rows = [x for x in rows if x[0].startswith("/hi/") == hi]
    if hi:  # the Hindi homepage points to the Hindi side of the same subjects
        rows += [(f"/hi{r}", plain(re.search(r"<h1[^>]*>(.*?)</h1>", file_of(root, "/hi" + r).read_text("utf-8"), re.S)[1])) for r in PAGES if not r.startswith("/hi/") and "/hi" + r not in PAGES and file_of(root, "/hi" + r).is_file()]
    else:
        rows += [(r, plain(re.search(r"<h1[^>]*>(.*?)</h1>", file_of(root, r).read_text("utf-8"), re.S)[1])) for r in PAGES if r.startswith("/hi/")]
    items = "".join(f'<li><a href="{r}"{chr(32) + chr(108) + "ang=" + chr(34) + "hi" + chr(34) if r.startswith("/hi/") and not hi else ""}>{escape(h)}</a></li>' for r, h in rows)
    block = f'<section class="container cw-faqs cw-new" id="top-answers"><h2>{"सबसे काम के जवाब" if hi else "Straight answers people come for"}</h2><ul>{items}</ul></section>'
    found = re.search(r'<(?:section|div|details)[^>]*id="box-phones"', markup)
    if not found:
        raise RuntimeError("Homepage boxes changed; review ten_pages.home")
    path.write_text((markup[:found.start()] + block + markup[found.start():]).replace("</head>", (CSS if ".cw-faqs{" not in markup else "") + "</head>", 1), "utf-8")
    return len(rows)


def publish(root: Path) -> dict:
    for route in PAGES:
        path = file_of(root, route)
        path.write_text(lift(path.read_text("utf-8"), route), "utf-8")
    return {"pages": len(PAGES), "home_links": home(root, False) + home(root, True)}

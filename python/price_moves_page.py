"""Buy a phone now or wait? Launch price against the newest price we recorded.

Only the same RAM and storage is compared. The launch price is the maker's own
announcement and the newer one is a dated store listing, each with its link.
What the page says about the trend is counted from those rows at build time.

reserve() writes the empty page early, so the menu, sitemap and link checks
treat it like any other page. fill() runs last.
"""
from __future__ import annotations

import re
from datetime import date
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

from python.charger_box_page import _file, _table
from python.indexed_route_prices import CANDIDATES, seen_on
from python.phone_detail_prices import load as detail_prices, checked_for
from python.phone_fact_pages import NS, SITE, _shell, day, host, rupees
from python.phone_guides import _BUDGET_PUBLIC_CHECKS
from python.phone_public_price_checks import CATALOGUE_CHECKS, CHECKS, checked_on, recheck_of
from python.product_launch_prices import load_prices
from python.under_30k_picks import checked

ROUTE = "/guides/phone-price-now-or-wait/"
REVIEWED = "2026-12-23"
MARKET = "https://www.business-standard.com/technology/tech-news/india-s-smartphone-market-contracts-2026-pressure-persist-2027-126120400628_1.html"
DECEMBER = "https://www.gizbot.com/mobile/news/phone-price-hike-india-december-2026-full-list-samsung-motorola-oneplus-poco-nothing-130481.html"
TITLES = ("Buy a phone now or wait? Launch vs current prices, India", "फ़ोन अभी लें या रुकें? लॉन्च और अब के दाम का फ़र्क")
DESCRIPTIONS = ("Phone prices in India are rising. See what each phone cost at launch and what the same version costs now, and decide whether to wait.",
                "भारत में फ़ोन महँगे हो रहे हैं। देखें कौन सा फ़ोन लॉन्च पर कितने का था, वही वेरिएंट अब कितने का है, और रुकना ठीक है या नहीं।")

# Model name in the launch-price file -> store-check key. Left out on purpose:
# Galaxy A36 and vivo Y11 (stores disagree widely on the same version) and the
# 128 GB Galaxy A06 (its low price is of a sold-out listing).
LAUNCHED = {
    "vivo Y21 5G": "vivo|y21 5g", "vivo V70 FE": "vivo|v70 fe",
    "OPPO Reno16 5G": "oppo|reno16 5g", "OPPO F35 5G": "oppo|f35 5g", "OPPO F35 Pro 5G": "oppo|f35 pro 5g", "realme 16 5G": "realme|16 5g",
    "realme 16T 5G": "realme|16t 5g", "Motorola Signature 27": "motorola|signature 27",
}
A06_PID = "MOBH9YKVEHBDSPCF"  # Light Gray, 4/64 GB
LAUNCH_YEAR = {"vivo T4x 5G": 2025, "realme P3 5G": 2025, "Galaxy A36 5G": 2025, "Galaxy A56 5G": 2025}


def _memory(label: str) -> tuple:
    numbers = [int(x) for x in re.findall(r"\d+", label)]
    return (numbers[0], numbers[1]) if len(numbers) == 2 else (None, numbers[0])


def rows() -> list[dict]:
    out, launches = [], {r["model"]: r for r in load_prices()}
    for model, key in LAUNCHED.items():
        launch = launches[model]
        price, ram, storage, _colour, pid = CHECKS.get(key) or CATALOGUE_CHECKS[key]
        for variant in launch["variants"]:
            if _memory(variant["label"]) == (ram, storage):
                out.append({"name": ("Samsung " if model.startswith("Galaxy") else "") + model, "memory": f"{ram}/{storage} GB", "year": int(launch["announced"][:4]),
                            "launch": variant["inr"], "launch_url": launch["source"], "now": price, "store": "Flipkart",
                            "now_url": f"https://www.flipkart.com/-/p/-?pid={pid}", "date": checked_on(key)})
    a06 = launches["Galaxy A06 5G"]
    price, ram, storage, _colour = _BUDGET_PUBLIC_CHECKS[A06_PID]
    out.append({"name": "Samsung Galaxy A06 5G", "memory": f"{ram}/{storage} GB", "year": 2025, "launch": next(v["inr"] for v in a06["variants"] if _memory(v["label"]) == (ram, storage)),
                "launch_url": a06["source"], "now": price, "store": "Flipkart", "now_url": f"https://www.flipkart.com/-/p/-?pid={A06_PID}", "date": recheck_of(A06_PID)[1]})
    for model, (_slug, launch, source, offers) in CANDIDATES.items():
        if model == "Galaxy A36 5G":
            continue
        store, _colour, price, url = offers[0]
        seen, own = seen_on(url), checked("vivo|t4x 5g") if model == "vivo T4x 5G" else None
        if own:  # vivo's own shop had this one out of stock
            price, seen, store, url = own[0], own[4], own[5], own[6]
        out.append({"name": ("Samsung " if model.startswith("Galaxy") else "") + model, "memory": "8/128 GB", "year": LAUNCH_YEAR[model],
                    "launch": launch, "launch_url": source, "now": price, "store": store.replace(" e-store", ""), "now_url": url, "date": seen})
    phone = launches["iPhone 17"]
    store, _variant, price, url = detail_prices()["phones"]["apple-iphone-17"][0]
    out.append({"name": "Apple iPhone 17", "memory": "256 GB", "year": 2025, "launch": phone["variants"][0]["inr"], "launch_url": phone["source"],
                "now": price, "store": store, "now_url": url, "date": checked_for(detail_prices(), "apple-iphone-17")})
    return sorted(out, key=lambda r: r["launch"] - r["now"])


def reserve(root: Path) -> None:
    ET.register_namespace("", NS)
    tree = ET.parse(root / "sitemap.xml")
    for hi in (False, True):
        here, other = ("/hi" + ROUTE, ROUTE) if hi else (ROUTE, "/hi" + ROUTE)
        n = int(hi)
        markup = _shell(hi, here, other, TITLES[n], DESCRIPTIONS[n], f'<h1>{"फ़ोन अभी लें या रुकें?" if hi else "Should you buy a phone now or wait?"}</h1><!--pm:body-->',
                        REVIEWED, "Phone prices in India", [MARKET, DECEMBER])
        markup = markup.replace(',"additionalType":"https://schema.org/ProductModel"', "")
        path = _file(root, here)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(markup, "utf-8")
        node = ET.SubElement(tree.getroot(), f"{{{NS}}}url")
        ET.SubElement(node, f"{{{NS}}}loc").text = SITE + here
    tree.write(root / "sitemap.xml", encoding="utf-8", xml_declaration=True)


def _link(url: str, text: str) -> str:
    return f'<a href="{escape(url, quote=True)}" rel="nofollow noopener noreferrer">{escape(text)}</a>'


def body(root: Path, hi: bool) -> str:
    t = (lambda en, hin: hin) if hi else (lambda en, hin: en)
    data = rows()
    up, down = [r for r in data if r["now"] > r["launch"]], [r for r in data if r["now"] < r["launch"]]
    new_up = [r for r in up if r["year"] == 2026]
    new = [r for r in data if r["year"] == 2026]
    most, least = data[0], data[-1]
    link = lambda path, text: f'<a href="{"/hi" if hi and _file(root, "/hi" + path).is_file() else ""}{path}">{escape(text)}</a>'
    first, last = min(r["date"] for r in data), max(r["date"] for r in data)
    when = day(last, hi) if first == last else f"{day(first, hi)} {t('and', 'और')} {day(last, hi)}"
    same = [r for r in new if r["now"] == r["launch"]]
    if any(r["now"] < r["launch"] for r in new) or any(r["year"] != 2025 for r in down):
        raise RuntimeError("The price trend changed; rewrite the lead of price_moves_page")

    def line(r):
        gap = r["now"] - r["launch"]
        move = (t("same", "बराबर") if not gap else f'<strong class="{"pm-up" if gap > 0 else "pm-down"}">{"+" if gap > 0 else "−"}{rupees(abs(gap))}</strong><br><small>{t("dearer", "महँगा") if gap > 0 else t("cheaper", "सस्ता")} {abs(gap) * 100 / r["launch"]:.0f}%</small>')
        return [f'{escape(r["name"])}<br><small>{r["memory"]}</small>', f'{_link(r["launch_url"], rupees(r["launch"]))}<br><small>{r["year"]}</small>',
                f'{_link(r["now_url"], rupees(r["now"]))}<br><small>{escape(r["store"])}</small>', move]

    out = "<style>.pm-up,.pm-down{white-space:nowrap}.pm-up{color:#9a2d12}.pm-down{color:#0a5c3f}.pf .pf-table.pf-table{min-width:0;width:100%}.pf .pf-table small{color:#42555c}</style>"
    out += t(f'<p class="pf-sum">If your phone is broken or too slow to use, buy now. Waiting for a big price drop is a poor bet this year: {len(new_up)} of the {len(new)} phones launched in 2026 that we checked cost more now than on launch day. The other {len(same)} cost the same, and none has become cheaper.</p>',
             f'<p class="pf-sum">फ़ोन ख़राब है या बहुत धीमा हो गया है, तो अभी ले लें। इस साल दाम गिरने का इंतज़ार घाटे का सौदा हो सकता है: 2026 में आए जिन {len(new)} फ़ोन के दाम हमने देखे, उनमें {len(new_up)} अब लॉन्च के दिन से महँगे हैं। बाकी {len(same)} उसी दाम पर हैं, सस्ता एक भी नहीं हुआ।</p>')
    out += t(f"<p>This is not only our list. {_link(MARKET, 'Business Standard')} reports Counterpoint’s figure that phones already on sale in India rose 21% on average by September 2026. Memory chips cost more, and brands are passing it on. {_link(DECEMBER, 'Gizbot')} lists more increases from Samsung, Motorola, OnePlus, POCO and Nothing in December.</p>",
             f"<p>यह सिर्फ़ हमारी लिस्ट की बात नहीं है। {_link(MARKET, 'Business Standard')} में Counterpoint का आँकड़ा है कि भारत में पहले से बिक रहे फ़ोन सितंबर 2026 तक औसतन 21% महँगे हुए। मेमोरी चिप महँगी हुई है और कंपनियाँ वह खर्च दाम में जोड़ रही हैं। {_link(DECEMBER, 'Gizbot')} की लिस्ट में दिसंबर में Samsung, Motorola, OnePlus, POCO और Nothing के दाम फिर बढ़े हैं।</p>")
    out += f'<h2>{t("Launch price and price now, same version", "लॉन्च का दाम और अब का दाम, वही वेरिएंट")}</h2>'
    out += t(f"<p>Prices seen on {when}, before bank and exchange offers. Open the link for today’s price and stock. One store, one colour: another seller can differ. A very low price on an old phone often means it is sold out.</p>",
             f"<p>दाम {when} को देखे गए, बैंक और एक्सचेंज ऑफ़र के बिना। आज का दाम और स्टॉक लिंक पर देखें। यह एक दुकान और एक रंग का दाम है, दूसरी जगह अलग हो सकता है। पुराने फ़ोन का बहुत कम दाम दिखे तो अक्सर वह स्टॉक में नहीं होता।</p>")
    out += _table([t("Phone", "फ़ोन"), t("At launch", "लॉन्च पर"), t("Now", "अब"), t("Change", "फ़र्क")], [line(r) for r in data], t("Launch price against price now", "लॉन्च और अब के दाम"))
    out += t(f'<p>The biggest rise here is the {escape(most["name"])}, up {rupees(most["now"] - most["launch"])}. The biggest drop is the {escape(least["name"])}, down {rupees(least["launch"] - least["now"])}. The {len(down)} that got cheaper came out in 2025, but other 2025 phones went up, so age alone does not mean a discount.</p>',
             f'<p>यहाँ सबसे ज़्यादा {escape(most["name"])} महँगा हुआ, {rupees(most["now"] - most["launch"])}। सबसे ज़्यादा {escape(least["name"])} सस्ता हुआ, {rupees(least["launch"] - least["now"])}। जो {len(down)} फ़ोन सस्ते हुए, वे 2025 के हैं, पर 2025 के बाकी फ़ोन महँगे भी हुए। यानी पुराना होने से दाम गिरना पक्का नहीं।</p>')
    out += f'<h2>{t("What should you do?", "तो आप क्या करें?")}</h2><ul>'
    out += t("<li><strong>Your phone is failing:</strong> buy now, within your budget. Do not stretch it because prices may rise.</li>"
             "<li><strong>You want to spend less:</strong> compare a 2025 phone with its launch price in the table above, and check how many update years are left before you pay.</li>"
             "<li><strong>Only the battery is weak:</strong> ask the brand’s service centre for a battery price first. It can cost far less than a new phone.</li>"
             "<li><strong>Your phone works fine:</strong> keep it. A possible price rise is not a reason to buy something you do not need.</li>",
             "<li><strong>फ़ोन जवाब दे रहा है:</strong> अभी लें, पर अपने बजट में। दाम बढ़ने के डर से बजट मत बढ़ाइए।</li>"
             "<li><strong>कम खर्च करना है:</strong> ऊपर टेबल में 2025 के फ़ोन का लॉन्च दाम से मिलान करें, और पैसे देने से पहले पूछ लें कि कितने साल के अपडेट बचे हैं।</li>"
             "<li><strong>सिर्फ़ बैटरी कमज़ोर है:</strong> पहले कंपनी के सर्विस सेंटर से बैटरी बदलने का दाम पूछें। यह नए फ़ोन से काफ़ी सस्ता पड़ सकता है।</li>"
             "<li><strong>फ़ोन ठीक चल रहा है:</strong> उसे चलाते रहें। दाम बढ़ सकते हैं, सिर्फ़ इस वजह से नया फ़ोन लेना ज़रूरी नहीं।</li>")
    out += t(f'<li><strong>You want one exact phone launching in January:</strong> wait for its price. {link("/phones/upcoming-india/", "See confirmed launch dates")}.</li></ul>',
             f'<li><strong>जनवरी में आने वाला कोई ख़ास फ़ोन चाहिए:</strong> उसके दाम आने तक रुकें। {link("/phones/upcoming-india/", "पक्की लॉन्च तारीखें देखें")}।</li></ul>')
    out += f'<h2>{t("Picks by budget", "बजट के हिसाब से पसंद")}</h2><p>' + " · ".join((
        link("/seo/phones-under-10000.html", t("Under ₹10,000", "₹10,000 से कम")), link("/answers/5g-mobile-under-20000/", t("Under ₹20,000", "₹20,000 से कम")),
        link("/answers/5g-mobile-under-25000/", t("Under ₹25,000", "₹25,000 से कम")), link("/answers/5g-mobile-under-30000/", t("Under ₹30,000", "₹30,000 से कम")))) + "</p>"
    out += f'<h2>{t("How we made this list", "यह लिस्ट कैसे बनी")}</h2>'
    out += t(f"<p>A phone is here only if we have the maker’s launch price and a store price for the same RAM and storage. That gives {len(data)} phones, not the whole market. Nobody can promise what prices will do next, and we do not either. Reviewed {day(REVIEWED)}.</p>",
             f"<p>फ़ोन इस लिस्ट में तभी है जब उसी RAM और स्टोरेज का लॉन्च दाम और दुकान का दाम, दोनों हमारे पास हों। ऐसे {len(data)} फ़ोन हैं, पूरा बाज़ार नहीं। आगे दाम क्या होंगे, यह कोई पक्का नहीं बता सकता, हम भी नहीं। जाँच {day(REVIEWED, True)}।</p>")
    return out


def fill(root: Path) -> int:
    if len(rows()) < 10:
        raise RuntimeError("Too few launch and store price pairs for the price page")
    for hi in (False, True):
        path = _file(root, ("/hi" if hi else "") + ROUTE)
        path.write_text(path.read_text("utf-8").replace("<!--pm:body-->", body(root, hi), 1), "utf-8")
        # A way in from the page that answers the neighbouring question.
        home = _file(root, "/hi/" if hi else "/")
        markup = home.read_text("utf-8")
        item = f'<li><a href="{"/hi" if hi else ""}{ROUTE}">{"फ़ोन अभी लें या रुकें?" if hi else "Buy a phone now or wait?"}</a></li>'
        markup, n = re.subn(r'(id="home-questions".*?<ul>)', lambda m: m.group(1) + item, markup, count=1, flags=re.S)
        if not n:
            raise RuntimeError("Home question links not found")
        home.write_text(markup, "utf-8")
    return len(rows())

"""Small, scoped shopper price records for indexed recommendation pages."""
from html import escape
from urllib.parse import urlencode
import re

from python.product_launch_prices import inr
from python.product_store_offer_notes import notes_html

SAMSUNG = "https://news.samsung.com/in/samsung-india-launches-galaxy-a56-5g-galaxy-a36-5g-featuring-awesome-intelligence-all-new-design-and-enhanced-durability"
VIVO = "https://vivonewsroom.in/press-release/vivo-t4x-the-ultimate-performance-all-rounder-now-on-sale-with-exciting-offers/"
REALME = "https://www.realme.com/in/newsroom/realme-7th-anniversary-sale"
REALME_LAUNCH = "https://telecom.economictimes.indiatimes.com/news/devices/realme-launches-ai-equipped-p3-5g-smartphone-series-price-starts-from-rs-16999/119200484"
# Exact 8 GB + 128 GB Amazon listings. No amounts: Amazon's programme rules allow a
# price on our pages only when Amazon serves it or it comes from Amazon's own API.
AMAZON_DAY = "2026-12-25"
AMAZON = {
    "Galaxy A36 5G": ("Dark Blue", "B0HJ1YVT1V"),
    "Galaxy A56 5G": ("Awesome Midnight Blue", "B0H1X5XP25"),
    "realme P3 5G": ("Space Silver", "B0F1TH6L1Q"),
}


def amazon_url(asin):
    return f"https://www.amazon.in/dp/{asin}?tag=guru07cc-21"


CANDIDATES = {
    "Galaxy A36 5G": ("samsung-galaxy-a36-5g", 32999, SAMSUNG, (
        ("Flipkart", "Dark Blue", 29999, "https://www.flipkart.com/samsung-galaxy-a36-5g-dark-blue-128-gb/p/itm2efbf47502056"),)),
    "Galaxy A56 5G": ("samsung-galaxy-a56-5g", 41999, SAMSUNG, (
        ("Flipkart", "Awesome Olive", 34239, "https://www.flipkart.com/samsung-galaxy-a56-5g-awesome-olive-128-gb/p/itm81265b7c9602c"),)),
    "vivo T4x 5G": ("vivo-t4x-5g", 14999, VIVO, (
        ("vivo India e-store", "Pronto Purple", 19499, "https://shop.vivo.com/in/product/10303?skuId=19139"),)),
    "realme P3 5G": ("realme-p3-5g", 17999, REALME, (
        ("Flipkart", "Space Silver", 16999, "https://www.flipkart.com/realme-p3-5g-space-silver-128-gb/p/itm69060f73d27e8"),)),
}
# Listings seen again after the first check on 21 Dec 2026.
SEEN_AGAIN = dict.fromkeys((
    "https://www.flipkart.com/samsung-galaxy-a36-5g-dark-blue-128-gb/p/itm2efbf47502056",
    "https://www.flipkart.com/samsung-galaxy-a56-5g-awesome-olive-128-gb/p/itm81265b7c9602c",
    "https://www.flipkart.com/realme-p3-5g-space-silver-128-gb/p/itm69060f73d27e8",
), "2026-12-25")
SEEN_AGAIN.update(dict.fromkeys((
    "https://www.flipkart.com/product/p/itmba6549a957d84", "https://www.flipkart.com/product/p/itm09d67ebe5ea27"), "2026-12-24"))


def seen_on(url):
    return SEEN_AGAIN.get(url, "2026-12-21")


def stamp(url):
    seen = seen_on(url)
    return f'<time datetime="{seen}">{int(seen[-2:])} Dec 2026</time>'


SCOPED = ("galaxy-a36-vs-galaxy-a56", "25000-tak-8gb-ram-mobile-college-use",
          "5g-mobile-under-20000", "5g-mobile-under-25000")


def localized(en, hi, hindi):
    return hi if hindi else en


def block(models, hindi):
    def l(en, hi):
        return localized(en, hi, hindi)
    entries = []
    for name in models:
        _slug, launch, source, offers = CANDIDATES[name]
        cells = [f'<li><a href="{source}">{l("India launch price","भारत की लॉन्च कीमत")}: {inr(launch)}</a></li>']
        if _slug == "realme-p3-5g":
            cells.append(f'<li><a href="{REALME_LAUNCH}">{l("Launch-day price report · 19 Mar 2025", "लॉन्च के दिन की रिपोर्ट · 19 मार्च 2025")}</a>. {l("The brand source confirms the regular price, before discounts.", "ब्रांड के स्रोत में भी छूट से पहले यही नियमित भाव है।")}</li>')
        for merchant, color, amount, url in offers:
            note = (inr(amount) + ' · ' + stamp(url)
                    if amount else l("check store price", "दुकान पर दाम देखें"))
            cells.append(f'<li><a href="{escape(url, quote=True)}">{merchant}</a> · {escape(color)} · {note}</li>')
        search_name = ("Samsung " if _slug.startswith("samsung-") else "") + name
        search = "https://www.amazon.in/s?" + urlencode({"k": search_name + " 8GB 128GB", "tag": "guru07cc-21"})
        if name in AMAZON:
            colour, asin = AMAZON[name]
            cells.append(f'<li><a href="{escape(amazon_url(asin))}" rel="sponsored nofollow">Amazon</a> · {escape(colour)} · {l("check the price on Amazon", "दाम Amazon पर देखें")}</li>')
        else:
            cells.append(f'<li><a href="{escape(search)}" rel="sponsored nofollow">{l("Search Amazon for 8/128", "Amazon पर 8/128 खोजें")}</a> · {l("price not verified", "कीमत सत्यापित नहीं")}</li>')
        if _slug == "samsung-galaxy-a56-5g":
            cells.append('<li><a href="https://www.croma.com/samsung-galaxy-a56-5g-8gb-ram-128gb-awesome-midnight-blue-/p/325048">Croma · Awesome Midnight Blue</a> · ₹42,999 · '
                         '<time datetime="2026-12-21">21 Dec 2026</time> · PIN 400049. '
                         + l("Different colour from the Flipkart listing; confirm delivery.", "Flipkart की लिस्टिंग से रंग अलग है; डिलीवरी की पुष्टि करें।") + '</li>')
            cells.append(f'<li><a href="https://www.croma.com/samsung-galaxy-a56-5g-8gb-ram-128gb-awesome-lightgray-/p/314442">Croma · 8/128 Lightgray</a> · {l("listing discontinued; no price shown (21 Dec 2026)", "इस लिस्टिंग पर बिक्री बंद और कीमत नहीं दिखी (21 दिसंबर 2026)")}</li>')
        if _slug == "vivo-t4x-5g":
            cells.append('<li><a href="https://www.croma.com/vivo-t4x-5g-8gb-ram-128gb-pronto-purple-/p/314879">Croma · Pronto Purple</a> · '
                         + l("retailer marked this listing discontinued; no visible price (21 Dec 2026).", "इस लिस्टिंग पर बिक्री बंद दिखी; कीमत नहीं दिखी (21 दिसंबर 2026)।") + '</li>')
        if _slug == "realme-p3-5g":
            cells.append('<li>' + l("Croma: same-variant shop price not verified (21 Dec 2026).", "Croma: इसी वेरिएंट की दुकान कीमत सत्यापित नहीं (21 दिसंबर 2026)।") + '</li>')
        extra = notes_html("phone", _slug, hindi=hindi) if name == "Galaxy A36 5G" else ""
        entries.append(f'<li><strong>{escape(name)} · 8 GB / 128 GB</strong><ul>{"".join(cells)}</ul>{extra}</li>')
    return ('<section id="cw-indexed-price-reference" aria-labelledby="cw-indexed-price-heading">'
            f'<h2 id="cw-indexed-price-heading">{l("Price references for these phone models","इन फ़ोन मॉडल की कीमत के स्रोत")}</h2>'
            f'<p>{l("Launch prices are historical. Dated store listings exclude bank offers; delivery, seller and checkout totals can vary.","लॉन्च की कीमत पुरानी है। तारीख़ के साथ दिए दुकान के दाम में बैंक ऑफ़र नहीं हैं। डिलीवरी, विक्रेता और अंतिम दाम बदल सकते हैं।")}</p>'
            f'<ul>{"".join(entries)}</ul>'
            + f'<small>{l("Amazon affiliate links; we may earn a commission.","Amazon एफ़िलिएट लिंक; हमें कमीशन मिल सकता है।")}</small>' + '</section>')


def publish_indexed_price_references(root):
    count = 0
    for hindi in (False, True):
        for key in SCOPED:
            if hindi and key == "5g-mobile-under-25000":
                continue
            page = root / ("hi/answers" if hindi else "answers") / key / "index.html"
            if not page.is_file():
                continue
            text = page.read_text(encoding="utf-8")
            if 'id="cw-indexed-price-reference"' in text:
                continue
            if key == "galaxy-a36-vs-galaxy-a56":
                names = ["Galaxy A36 5G", "Galaxy A56 5G"]
            else:
                # Match visible, linked model inventory rather than navigation
                # to unrelated shopping pages; 8/128 must occur in that row.
                names = [name for name, (slug, *_tail) in CANDIDATES.items()
                         if (name == "vivo T4x 5G" or
                             (name == "realme P3 5G" and key == "25000-tak-8gb-ram-mobile-college-use"))
                         and re.search(
                             r"<tr\b[^>]*>(?:(?!</tr>).)*(?:" + re.escape(slug) + "|" + re.escape(name) + ")"
                             + r"(?:(?!</tr>).)*8\s*(?:GB(?:\s+physical)?)?\s*/\s*128\s*GB",
                             text, re.I | re.S)]
            if names and "</main>" in text:
                page.write_text(text.replace("</main>", block(names, hindi) + "</main>", 1), encoding="utf-8")
                count += 1
    for prefix in ("answers", "hi/answers"):
        hindi = prefix.startswith("hi/")
        for budget in ("20000", "25000"):
            if hindi and budget == "25000":
                continue
            page = root / prefix / f"5g-mobile-under-{budget}" / "index.html"
            if not page.is_file():
                continue
            markup = page.read_text(encoding="utf-8")
            if not re.search(r"<(tr|article)\b[^>]*>(?:(?!</\1>).)*iQOO Z11 Lite(?:(?!</\1>).)*4\s*(?:GB(?:\s+RAM)?)?\s*/\s*128\s*GB",
                             markup, re.I | re.S):
                continue
            heading = localized("iQOO Z11 Lite 5G: maker listing", "iQOO Z11 Lite 5G: कंपनी की लिस्टिंग", hindi)
            wording = localized("Listed price; out of stock when checked. Not a checkout price or a buyable recommendation.",
                                "जाँच के समय लिस्टिंग पर स्टॉक नहीं था। यह चेकआउट का भाव या खरीदने की सिफारिश नहीं है।", hindi)
            count += insert(page, f'<section id="cw-indexed-iqoo-z11"><h2>{heading}</h2>'
                            '<p>4 GB / 128 GB · Midnight Blue · <a href="https://shop.iqoo.com/in/product/2077?skuId=8477">iQOO India</a>'
                            f' · ₹19,999 · <time datetime="2026-12-21">21 Dec 2026</time>. {wording}</p></section>',
                            marker='id="cw-indexed-iqoo-z11"')
    for route, hindi in (("compare/index.html", False), ("hi/compare/index.html", True)):
        page = root / route
        count += insert(page, block(["Galaxy A36 5G", "Galaxy A56 5G"], hindi))
    for route, hindi in (("tvs/75-inch/index.html", False), ("hi/tvs/75-inch/index.html", True)):
        count += insert(root / route, tv75(hindi), marker='id="cw-indexed-tv75-prices"')
    for route, title, stock, amount, source, model in (
        ("seo/phones-under-10000.html", "Lava Virat V1", "4 GB + 64 GB", 9999,
         "https://techarcinsights.com/industry-updates/lava-debuts-virat-series-with-virat-v1-5g-and-virat-v1-offering-powerful-performance-and-durable-design/", "Lava Virat V1"),
        ("seo/gaming-phone-buying-guide.html", "Motorola Edge 70", "8 GB + 256 GB", 29999,
         "https://m.thewire.in/article/ptiprnews/motorola-launches-edge-70-in-india-the-highly-anticipated-no-compromise-ultra-thin-phone-with-stunning-design-three-versatile-50mp-cameras-up-to-40-hours-of-battery-life-military-grade-d", "Motorola Edge 70"),
    ):
        page = root / route
        if page.is_file() and model in page.read_text(encoding="utf-8"):
            count += insert(page, f'<section id="cw-indexed-price-reference"><h2>India launch price</h2><p><strong>{title} · {stock}: {inr(amount)}</strong> · <a href="{escape(source)}">Brand announcement</a>. Historic regular price, not a current store price or a bank offer.</p></section>')
    for path, hi in (("answers/5g-mobile-under-20000/index.html", False),
                     ("hi/answers/5g-mobile-under-20000/index.html", True),
                     ("answers/5g-mobile-under-25000/index.html", False)):
        p = root / path
        if p.is_file() and "OPPO K14x 5G" in p.read_text(encoding="utf-8"):
            count += insert(p, k14x(hi), marker='id="cw-indexed-k14x-launch"')
    guide = root / "tvs/how-to-choose/index.html"
    if guide.is_file() and "55C6K" in guide.read_text(encoding="utf-8"):
        extra = notes_html("tv", "55C6K")
        if extra:
            count += insert(guide, '<section id="cw-indexed-c6k-store"><h2>TCL C6K 55: second store check</h2>'
                            + extra + '<p>Compare the same 55C6K code with the dated Flipkart listing above, then check delivery and installation.</p></section>',
                            marker='id="cw-indexed-c6k-store"')
    return count


def insert(page, addition, marker='id="cw-indexed-price-reference"'):
    if not page.is_file():
        return 0
    markup = page.read_text(encoding="utf-8")
    if marker in markup or "</main>" not in markup:
        return 0
    page.write_text(markup.replace("</main>", addition + "</main>", 1), encoding="utf-8")
    return 1


def k14x(hindi):
    source = "https://www.business-standard.com/amp/content/press-releases-ani/oppo-launches-k14x-5g-in-india-bringing-power-performance-and-smoothness-for-worry-free-everyday-use-starting-inr-13-499-126021001251_1.html"
    heading = localized("OPPO K14x 5G: India launch variants", "OPPO K14x 5G: भारत की लॉन्च कीमतें", hindi)
    detail = localized("The 128 GB configurations are not the 4 GB / 64 GB listing above. Neither amount includes bank offers or is today's price.",
                       "ये 128 GB वाले वेरिएंट ऊपर की 4 GB / 64 GB लिस्टिंग से अलग हैं। इनमें बैंक ऑफर नहीं है और ये आज के भाव नहीं हैं।", hindi)
    return (f'<section id="cw-indexed-k14x-launch"><h2>{heading}</h2>'
            f'<p>4 GB + 128 GB: ₹14,999 · 6 GB + 128 GB: ₹16,999 · <a href="{source}">OPPO India · 10 Feb 2026</a>.</p><p>{detail}</p></section>')


def tv75(hindi):
    evidence = (
        ("Xiaomi L75MC-IN", (
            ("Flipkart", 98843, "https://www.flipkart.com/product/p/itmba6549a957d84"),
            ("Xiaomi India", 99999, "https://www.mi.com/in/product/xiaomi-tv-s-mini-led-series/buy/?gid=4224101095"),
        )),
        ("Xiaomi L75MB-APIN", (
            ("Flipkart", 69999, "https://www.flipkart.com/product/p/itm09d67ebe5ea27"),
            ("Reliance Digital", 72999, "https://www.reliancedigital.in/product/xiaomi-1905-cm-75-inch-ultra-hd4k-x-pro-series-qled-google-tv-l75mb-apin-msr65b-10409332"),
        )),
        ("LG 75NU885BPLA", ()),
    )
    lines = []
    for name, offers in evidence:
        rows = "".join(f'<li><a href="{escape(u)}">{store}</a> · {inr(amount)} · {stamp(u)}</li>' for store, amount, u in offers)
        extra = notes_html("tv", "75NU885", hindi=hindi) if not offers else ""
        lines.append(f'<li><strong>{name}</strong>' + (f'<ul>{rows}</ul>' if rows else "") + extra + '</li>')
    lines.append('<li><strong>TCL 75V6B</strong> · '
                 '<a href="https://www.croma.com/tcl-v6b-190-cm-75-inch-4k-ultra-hd-led-smart-google-tv-with-dolby-audio-2024-model-/p/308010">Croma</a> · '
                 + localized("listing discontinued; no price shown (21 Dec 2026)", "इस लिस्टिंग पर बिक्री बंद और कीमत नहीं दिखी (21 दिसंबर 2026)", hindi) + '</li>')
    return ('<section id="cw-indexed-tv75-prices"><h2>'
            + localized("Store price checks for 75-inch models", "75 इंच के मॉडल: दुकान के दर्ज भाव", hindi)
            + '</h2><p>'
            + localized("Listed amounts before bank or exchange discounts. Confirm delivery to your floor and installation separately. Launch prices not confirmed here.",
                        "ये भाव बैंक या एक्सचेंज छूट से पहले के हैं। अपने फ्लोर तक डिलीवरी और इंस्टॉलेशन अलग से जाँचें। इन मॉडलों की लॉन्च कीमत की पुष्टि नहीं है।", hindi)
            + '</p><ul>' + "".join(lines) + '</ul></section>')

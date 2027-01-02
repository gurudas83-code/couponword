"""Show dated exact-model references first on the 21 Dec GSC priority routes."""
from html import escape
from pathlib import Path
import re
from urllib.parse import urlencode

from python.front_price_photo import photo
from python.homepage_store_prices import LINK_ONLY
from python.indexed_route_prices import AMAZON, AMAZON_DAY, CANDIDATES, amazon_url, seen_on
from python.product_launch_prices import inr
from python.phone_detail_prices import publish as publish_phone_details
from python.product_store_offer_notes import load as store_notes, notes_html

CSS = '<link rel="stylesheet" href="/assets/cw-front-prices.css?v=20261225">'
FRONT = 'id="cw-front-prices"'
DAY = '2026-12-21'
RECHECK = '2026-12-28'
STOCK = 'In stock when checked'
OEM_OUT = 'OEM listing marked out of stock'
GOLD_FEE = "Above budget. BTPLD listed a ₹129 fee separately. Subtotal before delivery ₹11,628."
HINDI = {GOLD_FEE: 'बजट से बाहर। BTPLD की ₹129 फ़ीस जोड़कर डिलीवरी से पहले ₹11,628।',
         STOCK: 'जाँच के समय स्टॉक में था',
         OEM_OUT: 'कंपनी की लिस्टिंग पर स्टॉक नहीं था'}

# Store label, exact colour/variant, amount, listing URL, check date.
def listing(store, variant, amount, url, day=DAY, condition=""):
    return store, variant, amount, url, day, condition


def amazon(variant, asin):
    """The exact Amazon listing, without an amount (see AMAZON in indexed_route_prices)."""
    return listing("Amazon", variant, None, amazon_url(asin), AMAZON_DAY)


T4X = ("vivo T4x 5G", "", [
    listing("Flipkart", "8 GB / 128 GB · Pronto Purple", 18999,
            "https://www.flipkart.com/vivo-t4x-5g-pronto-purple-128-gb/p/itm017656bdd097b", RECHECK),
    listing("vivo India", "8 GB / 128 GB · Pronto Purple", 19499,
            "https://shop.vivo.com/in/product/10303?skuId=19139", condition=OEM_OUT),
])
NOTHING3A = ("Nothing Phone (3a)", "", [
    listing("Flipkart", "8 GB / 128 GB · White", 24999, "https://www.flipkart.com/nothing-phone-3a-white-128-gb/p/itm49557c5a65f9c", RECHECK),
])
P3 = ("realme P3 5G", "", [
    listing("Flipkart", "8 GB / 128 GB · Comet Grey", 16999, CANDIDATES["realme P3 5G"][3][0][3], RECHECK, STOCK),
    amazon("8 GB / 128 GB · Space Silver", AMAZON["realme P3 5G"][1]),
])
NARZO100L = ("realme NARZO 100 Lite 5G", "", [
    listing("Flipkart", "4 GB / 64 GB · Frost Silver", 15140, "https://www.flipkart.com/-/p/-?pid=MOBHMZ3SPJZGNYQR", RECHECK),
    listing("Flipkart", "4 GB / 128 GB · Frost Silver", 16666, "https://www.flipkart.com/-/p/-?pid=MOBHMZ3UF6EHPUSW", RECHECK),
    amazon("4 GB / 128 GB · Frost Silver", "B0GTRHJYYF"),
])
POCO = ("POCO X7 Pro 5G", "", [
    listing("Flipkart", "8 GB / 256 GB · Obsidian Black", 23999,
            "https://www.flipkart.com/poco-x7-pro-5g-obsidian-black-256-gb/p/itm83a82908d7dbb", RECHECK, STOCK),
    amazon("8 GB / 256 GB · Nebula Green", "B0DT9TGGTT"),
])
M17E = ("Samsung Galaxy M17e 5G", "", [
    listing("Flipkart", "4 GB / 128 GB · Blitz Blue", 16788,
            "https://www.flipkart.com/-/p/-?pid=MOBHHTAUEZHBNGAQ", RECHECK),
    amazon("6 GB / 128 GB · Vibe Violet", "B0GN1NNYXF"),
])
LAVA = ("Lava Bold N2 Lite", "", [
    listing("Flipkart", "3 GB / 64 GB · Kolar Gold", 11499,
            "https://www.flipkart.com/-/p/-?pid=MOBHNSAGKCHVH7ST", "2027-01-02", GOLD_FEE),
    amazon("3 GB / 64 GB · Kolar Gold", "B0GPXTY8V5"),
])
EB12 = ("OnePlus Buds Pro 3 · Midnight Opus", "", [
    listing("Flipkart", "Midnight Opus", 12999,
            "https://www.flipkart.com/oneplus-buds-pro-3-midnight-opus-bluetooth-headset/p/itmb3b8258254e33", RECHECK),
    amazon("Colour not named: choose Midnight Opus", "B0DBHX75C4"),
    listing("Croma", "Midnight Opus · 310642", 7864,
            "https://www.croma.com/oneplus-buds-pro-3-tws-earbuds-with-adaptive-noise-cancellation-ip55-dust-resistant-fast-charging-midnight-opus-/p/310642"),
])
# The earbuds hub front uses exact refs confirmed in the variant dossier.
# No photos on TV/earbuds unless permission and exact identity are documented.

def samsung(name):
    slug, _, _, evidence = CANDIDATES[name.removeprefix("Samsung ")]
    rows = [listing(store, "8 GB / 128 GB · " + color, amount, url, seen_on(url), STOCK)
            for store, color, amount, url in evidence]
    colour, asin = AMAZON[name.removeprefix("Samsung ")]
    rows.append(amazon("8 GB / 128 GB · " + colour, asin))
    if slug == "samsung-galaxy-a36-5g":
        rows += notes("phone", slug)
    else:
        rows += [listing("Croma", "8 GB / 128 GB · Awesome Midnight Blue", 42999,
                         "https://www.croma.com/samsung-galaxy-a56-5g-8gb-ram-128gb-awesome-midnight-blue-/p/325048", condition="PIN 400049")]
    return name, "samsung|" + name.removeprefix("Samsung ").casefold(), rows


def notes(kind, key):
    return [listing(r["store"], r["variant"], r["amount"], r["url"], r["checked"], "PIN " + r["pin"])
            for r in store_notes().get((kind, key), {}).get("prices", [])]


TV_AMAZON = {"K-55XR80M2": "B0F7XBHN9V", "K-55XR35M2": "B0GY3TMJCT"}


def tv_models(codes):
    from python.tv_50_live_page import load_50_rows
    from python.tv_retailer_quotes import retailer_quotes
    by_code = {r["code"]: r for r in load_50_rows()}
    prices = []
    for code in codes:
        row = by_code.get(code)
        if not row:
            continue
        direct = retailer_quotes(row)
        offers = []
        if direct.get("flipkart_price"):
            offers.append(listing("Flipkart", code, direct["flipkart_price"], direct["flipkart"], direct["date"]))
        if code in TV_AMAZON:
            offers.append(amazon(code, TV_AMAZON[code]))
        offers.extend(notes("tv", code))
        if offers:
            prices.append((f'{row["brand"]} · {code}', "", offers))
    return prices


def shown(row):
    return row[2] is not None and row[0] not in LINK_ONLY


def gaps(rows):
    """Compare only the same memory version, and never against a listing that was out of stock."""
    groups = {}
    for row in rows:
        if shown(row) and row[5] != OEM_OUT:
            groups.setdefault(row[1].split(" · ")[0] if " GB" in row[1] else "", []).append(row)
    marks = {}
    for same in groups.values():
        if len(same) > 1:
            low = min(r[2] for r in same)
            for r in same:
                marks[r] = r[2] - low
            if all(marks[r] == 0 for r in same):
                marks.update(dict.fromkeys(same, None))
    return marks


def shop_day(day, hi):
    return f'{int(day[-2:])} {"दिसंबर" if hi else "Dec"} {day[:4]}' if day[5:7] == "12" else day


def price_rows(rows, hi=False):
    marks, out = gaps(rows), []
    for row in sorted(filter(shown, rows), key=lambda r: r[2]):
        store, variant, value, url, day, condition = row
        tag = ""
        if row in marks:
            gap = marks[row]
            text = (("दोनों दुकानों पर एक ही दाम" if hi else "Same price at both stores") if gap is None else
                    ("यहाँ दिए दामों में सबसे कम" if hi else "Lowest price shown here") if gap == 0 else
                    (f"सबसे कम से {inr(gap)} ज़्यादा" if hi else f"{inr(gap)} more than the lowest shown"))
            tag = f'<b class="cw-front-tag{" cw-front-low" if not gap else ""}">{text}</b>'
        note = HINDI.get(condition, condition) if hi else condition
        out.append(f'<li class="cw-front-offer"><strong class="cw-front-amount">{inr(value)}</strong>'
                   f'<a href="{escape(url)}">{escape(store)} ↗</a>'
                   f'<span class="cw-front-store-note">{escape(variant)} · <time datetime="{day}">{shop_day(day, hi)}</time>'
                   + (f' · {escape(note)}' if note else "") + f'</span>{tag}</li>')
    for store, variant, value, url, *_ in rows:
        if store == "Amazon" and value is None:
            see, note = (("दाम देखें", "ताज़ा दाम Amazon पर") if hi else ("See price", "Current price on Amazon"))
            out.append(f'<li class="cw-front-offer"><span class="cw-front-see">{see}</span>'
                       f'<a href="{escape(url)}" rel="sponsored nofollow noopener">{escape(store)} ↗</a>'
                       f'<span class="cw-front-store-note">{escape(variant)} · {note}</span></li>')
    return "".join(out)


def other_stores(rows, hi):
    links = " · ".join(f'<a href="{escape(url)}">{escape(store)} ↗</a> ({escape(variant.split(" · ")[-1])})'
                       for store, variant, _, url, *_ in (r for r in rows if not shown(r) and r[0] != "Amazon"))
    return f'<p class="cw-front-more">{"दाम दुकान पर देखें" if hi else "Check the price at"}: {links}</p>' if links else ""


def card_block(records, *, hi, output, reference=""):
    label = "पहले दर्ज दुकान भाव देखें" if hi else "Dated store prices first"
    guard = ("सही वैरिएंट और तारीख देखें। दाम में बैंक और एक्सचेंज ऑफ़र नहीं जुड़े। पैसे देने से पहले अपना PIN, विक्रेता और वारंटी देख लें।"
             if hi else "Exact variants and check dates below. Bank and exchange offers are not included. Check your PIN, the seller and warranty before you pay.")
    cards = []
    for name, key, rows in records:
        if not rows:
            continue
        search = "https://www.amazon.in/s?" + urlencode({"k": name, "tag": "guru07cc-21"})
        picture, credit = photo(key, name, hindi=hi, root=output) if key else "", ""
        if picture:
            credit = re.search(r"<figcaption>(.*?)</figcaption>", picture, re.S)[1]
            picture = re.sub(r"<figcaption>.*?</figcaption>", "", picture, flags=re.S)
        foot = [] if any(r[0] == "Amazon" for r in rows) else [
            f'<a href="{escape(search)}" rel="sponsored nofollow">'
            + ("Amazon पर मॉडल खोजें; कीमत की पुष्टि नहीं" if hi else "Search the model on Amazon; no price verified") + "</a>"]
        if credit:
            foot.append(("फ़ोटो: " if hi else "Photo: ") + credit)
        cards.append(f'<li><div class="cw-front-head">{picture}<h3>{escape(name)}</h3></div>'
                     f'<ul class="cw-front-store-list">{price_rows(rows, hi)}</ul>{other_stores(rows, hi)}'
                     + "".join(f'<small class="cw-front-foot">{x}</small>' for x in foot) + "</li>")
    more = (f'<p><a href="#{reference}">' + ("लॉन्च कीमत और बाकी स्रोत" if hi else "Launch prices and more source notes") + "</a></p>") if reference else ""
    affiliate = "Amazon लिंक पर खरीद से कमीशन मिल सकता है।" if hi else "We may earn from qualifying Amazon purchases."
    return (f'<section {FRONT} class="cw-front-prices" aria-labelledby="cw-front-price-title">'
            f'<h2 id="cw-front-price-title">{label}</h2><p>{guard}</p><ul class="cw-front-grid">'
            + "".join(cards) + f'</ul>{more}<small>{affiliate}</small></section>')


def move_existing(markup, source_id, *, dedicated=False):
    pattern = re.compile(r'<section id="' + re.escape(source_id) + r'"[^>]*>.*?</section>', re.S)
    match = pattern.search(markup)
    if not match:
        return markup, ""
    block = match.group(0)
    block = exact_link_only(block, hi="कीमत" in block or "दुकान" in block)
    if dedicated:
        block = re.sub(r'(<a href="https://www\.croma\.com/[^>]+>[^<]+</a><br>)<b class="eb-price">₹[\d,]+</b> · ',
                       r'\1Check the price on Croma · ', block)
        block = block.replace('class="eb-price"', 'class="eb-price cw-front-amount"')
    else:
        block = re.sub(r'(<a href="https://www\.reliancedigital\.in/[^>]+>[^<]+</a>) · ₹[\d,]+',
                       r'\1 · Check store', block)
        block = re.sub(r'(₹\d[\d,]*)', r'<strong class="cw-front-amount">\1</strong>', block)
    wrapped = f'<div {FRONT} class="cw-front-prices">{block}</div>'
    return markup[:match.start()] + markup[match.end():], wrapped


def exact_link_only(markup, *, hi=False):
    label = "दुकान पर भाव देखें" if hi else "Check price at store"
    shop = r"https://www\.(?:croma\.com|reliancedigital\.in|bigbasket\.com)/"
    # Only remove the amount generated next to a controlled store CTA. Never
    # remove budget thresholds, other retailers' amounts, or product specs.
    anchor = r'<a\b[^>]*href="' + shop + r'[^>]*>[^<]*</a>'
    markup = re.sub(r'(<p class="cw-extra-listing">)([^<]*₹[\d,]+[^<]*|<strong>[^<]*₹[\d,]+</strong>\s*·\s*[^<]*)('
                    + anchor + r')', lambda m: m[1]+m[3]+" · "+label, markup)
    markup = re.sub(r'(' + anchor + r') · (?:<strong class="cw-front-amount">)?₹[\d,]+(?:</strong>)?',
                    lambda m:m[1]+" · "+label, markup)
    markup = re.sub(r'(' + anchor + r'<small class="cr-muted">)<b class="eb-price">₹[\d,]+</b>',
                    lambda m:m[1]+label, markup)
    return markup

def publish(output: Path) -> list[str]:
    pair = [samsung("Samsung Galaxy A36 5G"), samsung("Samsung Galaxy A56 5G")]
    records = {}
    for prefix in ("", "hi/"):
        for route, rows in {
            "compare/index.html": pair,
            "answers/galaxy-a36-vs-galaxy-a56/index.html": pair,
            "answers/25000-tak-8gb-ram-mobile-college-use/index.html": [NOTHING3A,P3,T4X,POCO],
            "answers/5g-mobile-under-20000/index.html": [P3,T4X],
            "tvs/index.html": tv_models(("K-55XR35M2","55C6K","K-55XR80M2")),
        }.items():
            records[prefix+route] = rows
    records.update({
        "hi/answers/phone-under-20k-camera-achha-but-battery-more-important/index.html": [T4X, NARZO100L, P3],
        "answers/phone-under-20k-camera-achha-but-battery-more-important/index.html": [T4X, NARZO100L, P3],
        "answers/5g-mobile-under-25000/index.html": [POCO,M17E],
        "tvs/how-to-choose/index.html": tv_models(("55C6K",)),
        "seo/phones-under-10000.html": [LAVA],
        "seo/gaming-phone-buying-guide.html": [pair[0]],
    })
    moves = {"tvs/75-inch/index.html": "cw-indexed-tv75-prices",
             "hi/tvs/75-inch/index.html": "cw-indexed-tv75-prices",
             "accessories/earbuds-20/eb12/index.html": "cw-retailer-detail"}
    valid_targets = dict.fromkeys(("index.html", *records, *moves))
    done = []
    for route in valid_targets:
        file = output / route
        if not file.is_file():
            continue
        s = file.read_text(encoding="utf-8")
        if FRONT in s or CSS in s or "</head>" not in s:
            continue
        if re.search(r'<meta[^>]+http-equiv=["\']refresh', s, re.I):
            continue
        if route in moves:
            s, block = move_existing(s, moves[route], dedicated=route.endswith("eb12/index.html"))
            if route.endswith("/75-inch/index.html") and block:
                hi = route.startswith("hi/")
                offer = notes_html("tv", "L75MC-IN", hindi=hi)
                if offer:
                    title = "Xiaomi L75MC-IN: योग्य भुगतान पर ऑफर" if hi else "Xiaomi L75MC-IN: eligible payment offers"
                    block = block[:-6] + f'<section><h2>{title}</h2>{offer}</section></div>'

        elif route in records:
            if not records[route]:
                continue
            ref = next((rid for rid in ("cw-indexed-price-reference","cw-indexed-k14x-launch","cw-indexed-c6k-store")
                        if f'id="{rid}"' in s), "")
            block = card_block(records[route], hi=route.startswith("hi/"), output=output, reference=ref)
        else:
            block = ""
        if block:
            s, count = re.subn(r'</h1\s*>', lambda m:m[0]+block, s, count=1, flags=re.I)
            if not count:
                continue
        elif route != "index.html":
            continue
        if "data-cw-bank-expiry=" in s and "/assets/expire-bank-offers.js" not in s:
            s = s.replace("</head>", '<script defer src="/assets/expire-bank-offers.js"></script></head>', 1)
        if route != "index.html":
            s = exact_link_only(s, hi=route.startswith("hi/"))
            # Mark prices in the existing evidence sections too. Avoid wrapping
            # every rupee figure on the page (budgets, scoring and specs differ).
            sections = r'(<section id="cw-indexed-(?:price-reference|iqoo-z11|k14x-launch)"[^>]*>.*?</section>)'
            s = re.sub(sections, lambda match: re.sub(
                r'(₹\d[\d,]*)', r'<strong class="cw-front-amount">\1</strong>', match[0]), s, flags=re.S)
        file.write_text(s.replace("</head>", CSS + "</head>", 1), encoding="utf-8")
        done.append(route)
    return done + publish_phone_details(output, CSS, exact_link_only)

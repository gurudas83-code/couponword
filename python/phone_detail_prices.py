"""Exact India phone prices for existing buyer pages; retail links are not price evidence."""
from datetime import date
from functools import lru_cache
from html import escape
from pathlib import Path
import json
import re
from urllib.parse import urlsplit

from python.product_launch_prices import inr

DATA = Path(__file__).resolve().parents[1] / "data" / "india_phone_detail_prices.json"
RECHECK_DATA = DATA.with_name("phone_detail_rechecks.json")
OEM = {
    "Apple India": ("www.apple.com", "/in/shop/buy-iphone/iphone-17/"),
    "OPPO India": ("www.oppo.com", "/in/product/"),
    "vivo India": ("shop.vivo.com", "/in/product/"),
    "OnePlus India": ("www.oneplus.in", "/oneplus-n6-lite"),
    "Xiaomi India": ("www.mi.com", "/in/product/redmi-a7-pro-5g/"),
    "Samsung India": ("www.samsung.com", "/in/smartphones/"),
}
OPPO_PATH = {
    "under-15000/oppo-a6x-5g": "/in/product/a6x-5g.P.P1110110",
    "new-india-mobiles/oppo-f35-pro-5g": "/in/product/f35-pro-5g.P.P1110180",
}
LINKS = {"Flipkart": ("www.flipkart.com", "/"), "Reliance Digital": ("www.reliancedigital.in", "/product/")}
SECTION = 'id="cw-dated-phone-prices"'

# Dated public product-page observations, not checkout, PIN or stock claims.
# Keep the separate date of any older OEM row when adding a retailer check.
DIRECT_RECHECKS = {
    "samsung-galaxy-f16-5g": (
        "4 GB / 128 GB · Vibing Blue", 12499,
        "https://www.flipkart.com/hi/samsung-galaxy-f16-5g-vibing-blue-128-gb/p/itm21ffc210450ff", "2026-12-25"),
    "samsung-galaxy-f70e-5g": (
        "4 GB / 128 GB · Spotlight Blue", 17999,
        "https://1.www.flipkart.com/samsung-galaxy-f70e-5g-spotlight-blue-128-gb/p/itmfe8b93b7695f6?ov_redirect=true", "2026-12-25"),
    "vivo-t4x-5g": (
        "8 GB / 128 GB · Pronto Purple", 18999,
        "https://www.flipkart.com/vivo-t4x-5g-pronto-purple-128-gb/p/itm017656bdd097b", "2026-12-25"),
}

F16_UPDATE = "https://news.samsung.com/in/samsung-launches-galaxy-f16-5g-with-segment-leading-features-in-india"


@lru_cache(maxsize=1)
def load():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    date.fromisoformat(data["checked"])
    if not set(data["out_of_stock"]) <= data["phones"].keys():
        raise ValueError("Stock note must match an exact phone slug")
    for slug, rows in data["phones"].items():
        if not re.fullmatch(r"(?:(?:under-15000|new-india-mobiles)/)?[a-z0-9-]+", slug) or not rows:
            raise ValueError("Exact existing phone slug and listing needed")
        sources = set()
        for store, variant, amount, url in rows:
            parsed = urlsplit(url)
            allowed = (OEM if amount is not None else (OEM | LINKS)).get(store)
            selected_family = (slug == "new-india-mobiles/oppo-f35-pro-5g"
                               and not parsed.query and variant.endswith("(select on store page)"))
            signature = (url, variant)
            if (not allowed or parsed.scheme != "https" or parsed.netloc != allowed[0]
                    or not parsed.path.startswith(allowed[1]) or parsed.fragment
                    or (store == "OPPO India" and (parsed.path != OPPO_PATH.get(slug) or (not selected_family and not re.fullmatch(r"sku=\d+", parsed.query))))
                    or not variant.strip() or signature in sources
                    or (amount is not None and (type(amount) is not int or not 0 < amount < 600000))):
                raise ValueError(f"Unsafe phone price reference: {slug} {store}")
            sources.add(signature)
    return data

def render(rows, checked, hi, *, out_of_stock=False, a56_olive=False, recheck=None, f16=False):
    title = "स्टोर पर दर्ज कीमत" if hi else "Dated store price"
    guard = ("भारत का वैरिएंट और जाँच की तारीख नीचे हैं। यह स्टॉक या चेकआउट की पुष्टि नहीं है। बैंक और एक्सचेंज अलग हैं।" if hi
             else "Exact India variant and check date. This is not a stock or checkout guarantee. Bank and exchange benefits are separate.")
    fallback = ("आज का प्रकाशित करने योग्य कीमत का प्रमाण नहीं मिला। दुकान पर सही वैरिएंट और उपलब्धता जाँचें।" if hi
                else "No verified current price to publish for this model. Check the exact variant and stock at the store.")
    if not recheck and not any(r[2] is not None for r in rows):
        title = "आज की कीमत: दुकान पर जाँचें" if hi else "Current price: check the store"
        guard = fallback
    if a56_olive:
        title = "Galaxy A56 8/128 GB: Flipkart पर कीमत देखें" if hi else "Galaxy A56 8/128 GB: check the Flipkart price"
        guard = (
            "नीचे Awesome Olive 8/128 GB की सीधी लिस्टिंग है। Flipkart पर अपना PIN डालकर सामान्य भाव, अतिरिक्त शुल्क और EMI या बैंक ऑफर अलग-अलग देखें। हमारे पेज पर Flipkart की लाइव रकम नहीं दिखाई जाती। Samsung India पर इसी वैरिएंट का खरीद भाव नहीं दिखा।"
            if hi else
            "Open the exact Awesome Olive 8/128 GB listing. On Flipkart, check the regular price, fees and any EMI or bank offer separately for your delivery PIN. We do not display a live Flipkart amount here. Samsung India did not show a purchase price for this selection."
        )
    if out_of_stock:
        guard += (" जाँच के समय निर्माता के स्टोर पर स्टॉक नहीं था।" if hi else " The manufacturer listing was out of stock when checked.")
    items = []
    if recheck:
        variant, amount, url, cutoff = recheck
        parsed = urlsplit(url)
        if (parsed.scheme != "https" or parsed.netloc not in {"www.flipkart.com", "1.www.flipkart.com"}
                or not re.fullmatch(r"/(?:hi/)?[a-z0-9-]+/p/itm[a-f0-9]+", parsed.path)
                or parsed.query not in {"", "ov_redirect=true"} or parsed.fragment
                or not variant or type(amount) is not int or not 0 < amount < 600000):
            raise ValueError("Expected a reviewed Flipkart product detail listing")
        date.fromisoformat(cutoff)
    combined = [("Flipkart", *recheck)] if recheck else []
    combined.extend((*row, checked) for row in rows)
    for store, variant, amount, url, day in combined:
        money = f'<strong class="cw-front-amount">{inr(amount)}</strong> · ' if amount is not None else ""
        caption = ("भाव जाँचा" if hi else "Price checked") if amount is not None else ("लिंक जाँचा" if hi else "Listing link checked")
        items.append(f'<li>{money}<a href="{escape(url, quote=True)}">{escape(store)}</a>'
                     f'<span class="cw-front-store-note">{escape(variant)} · {caption} '
                     f'<time datetime="{day}">{day}</time></span></li>')
    extras = ""
    if f16 and recheck:
        box = ("बॉक्स में USB-C केबल है; वॉल चार्जर सूची में नहीं है।" if hi
               else "The box lists a USB-C cable, not a wall charger.")
        updates = ("Samsung ने लॉन्च पर छह Android अपग्रेड और छह साल के सुरक्षा अपडेट बताए।" if hi
                   else "At launch Samsung announced six Android upgrades and six years of security updates.")
        label = "स्रोत" if hi else "Source"
        extras = (f'<p>{box} <a href="{escape(recheck[2], quote=True)}">{label}</a></p>'
                  f'<p>{updates} <a href="{F16_UPDATE}">{label}</a></p>')
    return (f'<div {SECTION} role="region" class="cw-front-prices" aria-labelledby="cw-dated-phone-prices-title">'
            f'<h2 id="cw-dated-phone-prices-title">{title}</h2><p>{guard}</p>'
            f'<ul class="cw-front-store-list">{"".join(items)}</ul>{extras}</div>')

def publish(output, css, unlicensed_links):
    data = load()
    touched = []
    for slug, rows in data["phones"].items():
        for prefix in ("", "hi/"):
            route = f"{prefix}phones/{slug}/"
            file = output / route / "index.html"
            if not file.is_file():
                continue
            s = file.read_text(encoding="utf-8")
            if SECTION in s or f'<link rel="canonical" href="https://coupon-world.in/{route}">' not in s:
                continue
            if re.search(r'<meta[^>]+http-equiv=["\']refresh', s, re.I):
                continue
            block = render(rows, data["checked"], bool(prefix), out_of_stock=slug in data["out_of_stock"],
                           a56_olive=slug == "samsung-galaxy-a56-5g" and not any(r[2] is not None for r in rows))
            s, n = re.subn(r"</h1\s*>", lambda m: m[0]+block, s, count=1, flags=re.I)
            if not n:
                continue
            s = unlicensed_links(s, hi=bool(prefix))
            if css not in s:
                s = s.replace("</head>", css+"</head>", 1)
            file.write_text(s, encoding="utf-8")
            touched.append(route)
    return touched


def publish_direct_rechecks(output, css):
    """Update the three exact detail pages without re-ranking related guides."""
    data = load()
    touched = []
    old_section = re.compile(r'<div ' + SECTION + r'[^>]*>.*?</div>', re.S)
    for slug, observation in DIRECT_RECHECKS.items():
        for prefix in ("", "hi/"):
            route = f"{prefix}phones/{slug}/"
            page = output / route / "index.html"
            if not page.is_file():
                continue
            html = page.read_text(encoding="utf-8")
            if f'<link rel="canonical" href="https://coupon-world.in/{route}">' not in html:
                continue
            block = render(data["phones"].get(slug, []), data["checked"], bool(prefix),
                           out_of_stock=slug in data["out_of_stock"], recheck=observation,
                           f16=slug == "samsung-galaxy-f16-5g")
            if block in html:
                continue
            if old_section.search(html):
                updated = old_section.sub(lambda _: block, html, count=1)
            else:
                updated, count = re.subn(r"</h1\s*>", lambda m: m[0] + block, html, count=1, flags=re.I)
                if not count:
                    raise ValueError("Missing heading on exact detail route: " + route)
            if css not in updated:
                updated = updated.replace("</head>", css + "</head>", 1)
            page.write_text(updated, encoding="utf-8")
            touched.append(route)
    return touched


@lru_cache(maxsize=1)
def compact_rechecks():
    """Exact selected-PID listing checks for the corresponding detail page only."""
    records = json.loads(RECHECK_DATA.read_text(encoding="utf-8"))
    result = {}
    for key, item in records.items():
        pid = item["pid"]
        url = f"https://www.flipkart.com/-/p/-?pid={pid}"
        if (not re.fullmatch(r"(?:[a-z0-9-]+/)*[a-z0-9-]+", key)
                or not re.fullmatch(r"MOB[A-Z0-9]{13}", pid)
                or item["url"] != url or type(item["amount"]) is not int
                or not 0 < item["amount"] < 600000):
            raise ValueError(f"Unsafe exact phone observation: {key}")
        date.fromisoformat(item["date"])
        variant = f'{item["ram"]} GB / {item["storage"]} GB · {item["colour"]}'
        facts = []
        for field in ("box", "updates"):
            if field not in item:
                continue
            en, hi, source = item[field]
            parsed = urlsplit(source)
            if (not en.strip() or not hi.strip() or parsed.scheme != "https"
                    or parsed.netloc not in {"www.realme.com", "www.oppo.com", "www.mi.com", "www.flipkart.com"}
                    or (parsed.netloc == "www.flipkart.com" and source != url)):
                raise ValueError(f"Unverified fact reference: {key}/{field}")
            facts.append((en, hi, source))
        result[f"/phones/{key}/"] = ((item["amount"], "Flipkart", item["date"], variant), url, facts)
    return result

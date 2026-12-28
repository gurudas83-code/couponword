"""One page must not say two things about one phone.

Runs on the finished pages, before the compact layout. A line that calls a fact
missing is dropped once that fact is recorded; a line that calls the price
missing is dropped once a dated or launch price is shown; notes written for
editors are put in a buyer's words.
"""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

from python.phone_public_price_checks import CATALOGUE_CHECKS, CHECKS, SOLD_OUT, sold_out_on
from python.product_launch_prices import load_prices

# Hindi "not confirmed" label -> the recorded fact that answers it.
HINDI = {"OS अपग्रेड का वादा": "osup", "सिक्योरिटी अपडेट अवधि": "sec", "नेटवर्क सपोर्ट": "net", "चार्जिंग स्पीड": "w", "पानी/धूल रेटिंग (IP)": "ip",
         "OIS": "ois", "रिफ्रेश रेट": "hz", "फ्रंट कैमरा": "front", "अल्ट्रा-वाइड कैमरा": "uw", "ऑपरेटिंग सिस्टम": "os", "टेलीफोटो कैमरा": "tele"}
# Hindi labels that another line of the same page already answers.
SAID = {"osup": r"OS अपग्रेड|OS अपडेट|OS generations?|OS upgrades?|Android अपडेट", "sec": r"\S+ साल (?:के|तक) (?:के )?सिक्योरिटी|years of security"}
# Apple gives no wattage, only the adapter it recommends.
ADAPTER = {"/phones/apple-iphone-18-pro-max/": ("60 W", "https://support.apple.com/en-in/148591"),
           "/phones/apple-iphone-17/": ("40 W", "https://www.apple.com/in/iphone-17/specs/")}
EDITORIAL = (
    (r"<strong>Current price unavailable\.</strong> We don’t have a recent price for this exact version yet\. ", "The price we last recorded, or the launch price, is at the top of this page with its date. ", True),
    (r"<div><dt>Current price</dt><dd><strong>Current price unavailable</strong><br><small>Live authorized retailer feed required\.</small></dd></div>",
     "<div><dt>Price</dt><dd>See the top of this page, with its date.</dd></div>", True),
    (r"<div><dt>Verified image</dt><dd>No cleared model photo</dd></div>\s*", "", False),
    (r"<div><dt>Stock status</dt>.*?</dd></div>\s*", "", False),
    (r"<div><dt>Last checked</dt><dd><strong>Retailer price/stock: not checked</strong>.*?</dd></div>\s*", "", False),
    (r"Source-reviewed research model\. ", "", False),
    (r"\s*This is not a certified exact retailer SKU, a live stock check or an independently tested recommendation\.", " We have not tested this phone ourselves.", False),
    (r" \(search only; not a verified listing\)", "", False),
    (r" on the reviewed India SKU ([A-Z0-9-]+)", r" (model \1)", False),
    (r"\bon the reviewed Samsung India model\b", "on the Samsung India model", False),
    (r"See the other audited India models", "See the other phones in this list", False),
    (r"has a reviewed 8 GB", "has an 8 GB", False),
    (r"\((?:independently )?reviewed (?=India|\d)", "(", False),
    (r"\b([Tt]he|this|two|[Tt]hese) (?:previously )?reviewed (?=[A-Za-z0-9])", r"\1 ", False),
    (r"\bper India SKU\b", "for the India model", False),
    (r"\b([Tt])h(?:e|is) (?:exact )?India SKU\b", r"\1he India model", False),
    (r"\b(this|the red F36 5G) SKU\b", r"\1 model", False),
    (r"<strong>Current price unavailable:</strong>", "<strong>Today’s price:</strong>", False),
    (r"<strong>Current price unavailable here for Amazon\.</strong> ", "", False),
    (r"<strong>Current price unavailable on this page\.</strong> ", "", True),
    (r"<p[^>]*>We don(?:'|’|&#39;|&#x27;)t have a dated store price for this phone,? so it is not placed in a budget range\.</p>", "", True),
    (r"We have not tested this phone, and we show no price until one is checked at a store\.", "We have not tested this phone.", True),
)


def _adapter(route: str, hi: bool) -> str:
    """The charger Apple recommends, where it gives no wattage."""
    if route not in ADAPTER:
        return ""
    watts, url = ADAPTER[route]
    label = "तार से चार्जिंग" if hi else "Wired charging"
    value = f"Apple वॉट नहीं बताता; {watts} या ज़्यादा का अडैप्टर लेने को कहता है" if hi else f"Apple gives no wattage; it recommends a {watts} or higher adapter"
    host = escape(urlsplit(url).hostname.removeprefix("www."))
    return (f'<ul class="spec-rows pf-more"><li><span>{label}</span><strong>{value} <a class="spec-source-mark" href="{escape(url, quote=True)}" target="_blank" '
            f'rel="noopener noreferrer" title="{host}" aria-label="{host} – {label}">↗</a></strong></li></ul>')


def tidy(page: str, row: dict, route: str, priced: bool, hi: bool) -> str:
    facts, more = row.get("s") or {}, _adapter(route, hi)
    if not hi:
        def missing(match):
            left = [x for x in match[1].split(", ") if not (x == "wired charging power" and route in ADAPTER)]
            return more + (f'<p class="pf-missing">Not found on the maker’s pages so far: {", ".join(left)}. Ask the seller if it matters to you.</p>' if left else "")
        page, found = re.subn(r'<p class="pf-missing">Not found on the maker’s pages so far: (.*?)\. Ask the seller if it matters to you\.</p>', missing, page, count=1)
        if more and not found:
            page = page.replace('<p class="pf-date">', more + '<p class="pf-date">', 1)
    else:
        def unsure(match):
            rest = page[:match.start()] + page[match.end():]
            left = []
            for label in match[1].split(", "):
                field = HINDI.get(label)
                answered = bool(field and facts.get(field)) or bool(field in SAID and re.search(SAID[field], rest)) or (field == "w" and route in ADAPTER)
                # A camera list that is complete and names no telephoto has answered the question.
                if label == "टेलीफोटो कैमरा" and facts.get("cams"):
                    answered = True
                if not answered:
                    left.append(label)
            return f"<p>ये बातें अभी कंपनी के पेज से पक्की नहीं हुईं: {', '.join(left)}।</p>" if left else "<p>मुख्य स्पेसिफिकेशन हमारे पास हैं, फिर भी खरीदने से पहले अपना वेरिएंट ज़रूर जाँचें।</p>"
        page = re.sub(r"<p>ये बातें अभी कंपनी के पेज से पक्की नहीं हुईं: ([^<]*?)।</p>", unsure, page)
        if more:
            page = page.replace("<h2>अपूर्ण जानकारी</h2>", "<h2>अपूर्ण जानकारी</h2>" + more, 1)
        if priced:
            page = page.replace("<p>इस फोन की तारीख़ वाली दुकान-कीमत हमारे पास नहीं है, इसलिए इसे किसी बजट रेंज में नहीं रखा गया।</p>", "")
    for pattern, new, needs_price in EDITORIAL:
        if priced or not needs_price:
            page = re.sub(pattern, new, page, flags=re.S)
    return page


def price_extras(root: Path) -> dict[str, dict]:
    """Per phone address: the launch price, and the last listing when it was sold out."""
    result = {}
    for item in load_prices():
        for route in [r for r in item["routes"] if r.startswith("/phones/")] + ([f'/phones/all/#{item["phone_anchor"]}'] if item.get("phone_anchor") else []):
            result.setdefault(route, {})["launch"] = item
    directory = json.loads((root / "data/phone_directory.json").read_text("utf-8"))["phones"]
    for key, (amount, *_, pid) in (CATALOGUE_CHECKS | CHECKS).items():
        if key in directory:
            result.setdefault(directory[key]["url"], {})["listing"] = (amount, f"https://www.flipkart.com/-/p/-?pid={pid}")
    for key, listing in SOLD_OUT.items():
        if key in directory:
            result.setdefault(directory[key]["url"], {})["sold"] = (*listing, sold_out_on(key))
    return result


def publish(root: Path) -> int:
    rows = json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
    extras, changed = price_extras(root), 0
    for row in rows:
        route = row["u"]
        if "#" in route:
            continue
        priced = bool(row.get("p") and row["p"][1] != "Amazon") or bool({"launch", "sold"} & extras.get(route, {}).keys())
        for hi in (False, True):
            path = root / (("hi" if hi else "") + route).strip("/")
            path = path / "index.html" if route.endswith("/") else path
            if not path.is_file():
                continue
            before = path.read_text("utf-8")
            after = tidy(before, row, route, priced, hi)
            if after != before:
                path.write_text(after, "utf-8")
                changed += 1
    return changed

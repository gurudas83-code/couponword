"""What the Hindi under-10,000 page adds to its picks: a quick table, the truth about 5G, and buy-now-or-wait.

People type "10000 से कम में बेस्ट फ़ोन" and "5G phone under 10000". We found
no 5G phone we could call in stock inside the budget, so the page says that and
shows the nearest ones instead of promising a sale price.
"""
from __future__ import annotations

import json
from html import escape
from pathlib import Path

from python.phone_fact_pages import day, rupees
from python.under_30k_picks import fresh, store_cell

HISTORY = Path(__file__).resolve().parents[1] / "data/guide_price_history.json"
SEEN = "2026-12-28"
FOR = {"Samsung Galaxy F05": ("केबल के साथ 4G फ़ोन", "25 W तक चार्जिंग, 4 साल के security update", "अलग लेना होगा"),
       "Redmi A3x": ("फ़ोटो-वीडियो की जगह", "128 GB जगह, 10 W चार्जिंग", "डिब्बे में"),
       "Lava Bold N2 Lite": ("नया Android", "Android 15 Go, 3 GB RAM", "डिब्बे में (Nilgiri Blue)")}
# Listings opened on 28 December 2026: name, page, (price, RAM, storage, colour, store page), main facts.
NEAR = (("Moto G45 5G", "/phones/under-15000/moto-g45-5g/", (10999, 4, 128, "Brilliant Blue", "https://www.flipkart.com/motorola-g45-5g-brilliant-blue-128-gb/p/itm83cc1cca54e32"),
         "Snapdragon 6s Gen 3, 5,000 mAh, 120 Hz स्क्रीन"),
        ("POCO M6 5G", "", (10999, 4, 128, "Galactic Black", "https://www.flipkart.com/poco-m6-5g-galactic-black-128-gb/p/itm7c8342f636e36"),
         "Dimensity 6100+, 5,000 mAh, 90 Hz स्क्रीन। स्टॉक साफ़ नहीं दिखा, अपने PIN पर देखें"))
GONE = (("Lava Yuva 5G", "lava|yuva 5g 128gb", "/hi/phones/lava-yuva-5g/", "/phones/lava-yuva-5g/", "UNISOC T750, 5,000 mAh, 50 MP कैमरा"),
        ("Infinix Hot 50 5G", "infinix|hot 50 5g", "/hi/phones/infinix-hot-50-5g/", "/phones/infinix-hot-50-5g/", "Dimensity 6300, 5,000 mAh, 48 MP कैमरा"))


def _table(head, rows) -> str:
    return ("<table><thead><tr>" + "".join(f'<th scope="col">{h}</th>' for h in head) + "</tr></thead><tbody>"
            + "".join(f'<tr><th scope="row">{a}</th>' + "".join(f"<td>{c}</td>" for c in rest) + "</tr>" for a, *rest in rows) + "</tbody></table>")


def listing(url):
    """Keep the exact product ID when replacing broken /-/p/- store links."""
    if not url.startswith("https://www.flipkart.com/-/p/-?pid="):
        return url
    pid = url.split("=")[-1]
    links = {s["id"]: s["url"] for s in json.loads(HISTORY.read_text("utf-8"))["series"]
             if s["topic"] == "budget" and s["store"] == "Flipkart"}
    links["MOBH9ASGZWYBDPUD"] = "https://www.flipkart.com/samsung-galaxy-f16-5g-bling-black-128-gb/p/itm98473f83de0f1?pid=MOBH9ASGZWYBDPUD"
    return links.get(pid, url)


def quick_table(newest: dict, links: dict, today=None) -> str:
    """Takes the place, and the address, of the old one-card price list lower down."""
    from python.buyer_tools import manual_listing
    from scripts.guide_daily import local_phones
    pins = local_phones(True)
    rows = []
    for name, seen in newest.items():
        role, main, charger = FOR[name]
        quote = store_cell(seen, hi=True, today=today)
        entry = manual_listing(name, seen, today)
        if entry:
            if entry["notify"]:
                quote = f'<strong>सिर्फ़ Notify Me</strong><br><small>दर्ज दाम</small> {quote}'
            if entry["fee"] is not None:
                quote += (f'<br><small>{escape(entry["seller"])} · {escape(entry["variant"])}'
                          f' · ₹{entry["fee"]} Protect Promise फ़ीस अलग</small>')
            subtotal = entry["amount"] + (entry["fee"] or 0)
            if subtotal >= 10000:
                quote = (f'<strong>बजट से बाहर · {rupees(subtotal)} डिलीवरी और अलग अडैप्टर से पहले</strong><br>' + quote)
        if name in pins and seen[-1].endswith("pid=" + pins[name][2]):
            quote = (f'<strong>{pins[name][1]}</strong><details><summary>सामान्य लिस्टिंग</summary>'
                     + quote + '</details>')
        if (entry and entry["fee"] is not None and not entry["notify"] and name == "Lava Bold N2 Lite"
                and (name not in pins or pins[name][0] == entry["amount"])):
            subtotal = entry["amount"] + entry["fee"]
            if subtotal < 10000:
                quote += (f'<br><small>सामान्य लिस्टिंग में ₹{entry["fee"]} फ़ीस जोड़कर {rupees(subtotal)}। '
                          f'अन्य खर्च {rupees(9999-subtotal)} तक रखें।</small>')
        rows.append((f'<a href="{escape(links[name])}">{escape(name)}</a><br><small>{seen[1]}/{seen[2]} GB</small>',
                     f'<strong>{role}</strong><br>{main}' + (f'<br><small>चार्जर: {charger}</small>' if charger else ""), quote))
    return ('<style>#top-picks .cw-dated-store{display:block}#top-picks .cw-pick .cw-dated-store{display:inline-block}</style>'
            '<section class="cwq ten-table" id="budget-band" tabindex="-1" style="scroll-margin-top:6rem" data-budget-floor="0" data-budget-cap="10000" aria-labelledby="budget-band-title">'
            '<h2 id="budget-band-title">₹10,000 से कम के फ़ोन की तुलना</h2>' + _table(("फ़ोन", "किसके लिए", "देखा गया दाम"), rows)
            + "</section>")


def f16_comparison(hi, today=None) -> str:
    """An exact over-budget example, separate from the picks and calculator presets."""
    from python.buyer_tools import anchor, manual_listing
    from scripts.guide_daily import local_phones
    name = "Samsung Galaxy F16 5G"
    entry = manual_listing(name, today=today)
    if not entry or entry["amount"] < 10000 or entry["notify"]:
        return ""
    pin = local_phones(hi).get(name)
    local = f'<p>{pin[1]}</p>' if pin and pin[2] == entry["pid"] else ""
    label = "5G की तुलना • बजट से ऊपर" if hi else "5G comparison • above budget"
    pack = "डिब्बे में अडैप्टर की पुष्टि करें" if hi else "Check the box for an adapter"
    link = ("/hi" if hi else "") + "/guides/charger-in-box/#" + anchor(name)
    fee, amount = entry["fee"], entry["amount"]
    note = ""
    if fee is not None:
        note = (f"। {rupees(fee)} फ़ीस सहित {rupees(amount + fee)}। डिलीवरी और अलग अडैप्टर का खर्च इसमें शामिल नहीं है।" if hi else
                f". With the {rupees(fee)} fee, the subtotal is {rupees(amount + fee)} before delivery and any adapter.")
    return (f'<section class="cwq" id="f16-comparison"><h3>{label}</h3>'
            f'<p><strong>{name}</strong> · {escape(entry["variant"])}</p>{local}'
            f'<p>{"सामान्य लिस्टिंग" if hi else "General listing"} · {day(entry["date"], hi)} · '
            f'<a href="{escape(entry["url"])}" rel="sponsored nofollow noreferrer">Flipkart {rupees(amount)}</a>'
            f' · {escape(entry["seller"])}{note} <a href="{link}">{pack}</a></p></section>')


def five_g(root: Path, today=None) -> str:
    from python.phone_public_price_checks import SOLD_OUT, sold_out_on
    from python.buyer_tools import anchor, history
    rows = []
    checked = {r["url"]: r for r in json.loads(HISTORY.read_text("utf-8"))["series"] if r["topic"] == "5G"}
    for name, url, (price, ram, rom, colour, store), facts in NEAR:
        shown = f'<a href="{url}">{name}</a>' if url else name
        record = checked.get(store, {"seen": {SEEN: price}})
        observed = max(record["seen"])
        price = record["seen"][observed]
        if record.get("availability", {}).get(observed) == "sold_out":
            offer = (f'<a href="{escape(store)}" rel="sponsored nofollow noreferrer">स्टॉक में नहीं था</a>'
                     f'<br><small>{day(observed, True)} · आख़िरी दर्ज दाम {rupees(price)}</small>')
            if name == "POCO M6 5G":
                facts = "Dimensity 6100+, 5,000 mAh, 90 Hz स्क्रीन। बॉक्स में 10 W चार्जर दर्ज है।"
        else:
            offer = store_cell((price, ram, rom, colour, observed, "Flipkart", store), hi=True, today=today)
            if name == "Moto G45 5G":
                facts += "। यह 4/128 GB का दाम है। मॉडल पेज पर 8 GB का दाम अलग हो सकता है।"
        fee = record.get("protect_fees", {}).get(observed)
        if fee is not None and fresh(observed, today):
            offer += f"<br><small>{rupees(fee)} फ़ीस सहित {rupees(price + fee)}। डिलीवरी अलग।</small>"
        rows.append((f"{shown}<br><small>{ram}/{rom} GB · {colour}</small>", facts, offer))
    for name, key, hindi, english, facts in GONE:
        price, ram, rom = SOLD_OUT[key][:3]
        url = hindi if (root / hindi.strip("/") / "index.html").is_file() else english
        seen = sold_out_on(key)
        colour, pid = SOLD_OUT[key][3:5]
        record = next((r for r in checked.values()
                       if r["item"] == f"{name} · {ram}/{rom} GB · {colour}" and
                       (r["id"] == pid or (name == "Lava Yuva 5G" and r["id"] == "itmb4e1b9f316328"))), None)
        if record:
            latest = max(record["seen"])
            if latest >= seen and record.get("availability", {}).get(latest) == "sold_out":
                seen, price = latest, record["seen"][latest]
                fee = record.get("protect_fees", {}).get(latest)
                if fee:
                    facts += f"। अलग {rupees(fee)} फ़ीस के साथ {rupees(price+fee)} बनते, डिलीवरी से पहले ही बजट से ज़्यादा"
            facts += f'। <a href="/hi/guides/charger-in-box/#{anchor(name)}">{escape(colour)} की बॉक्स सूची</a>'
        rows.append((f'<a href="{url}">{name}</a><br><small>{ram}/{rom} GB</small>', facts, f"<strong>बिक चुका था</strong><br><small>{day(seen, True)}। आख़िरी दर्ज दाम {rupees(price)}</small>"))
    return ('<section class="cwq" id="five-g-under-ten"><h2>क्या ₹10,000 से कम में 5G फ़ोन मिलता है?</h2>'
            "<p><strong>इन लिस्टिंग में बिना ऑफ़र ₹10,000 से कम में किसी 5G फ़ोन का स्टॉक पक्का नहीं हुआ।</strong> हर जाँच की तारीख़ नीचे है।</p>"
            + _table(("5G फ़ोन", "मुख्य बातें", "हालत"), rows)
            + history("5G", True)
            + "<p><strong>सेल में देख रहे हैं?</strong> कार्ड की छूट या एक्सचेंज से दाम ₹10,000 के नीचे जा सकता है, पर वह हर किसी को नहीं मिलता। पैसे देने से पहले आख़िरी रकम देखें। "
              "लिस्टिंग में “Locked with Airtel Prepaid” लिखा हो तो रुकें: पहले पूछ लें कि आपका SIM उसमें चलेगा या नहीं।</p></section>")


def nearest_5g(today=None, hi: bool = False) -> str:
    """The same nearest phone for other pages; blank once its price is a week old."""
    name, url, (price, ram, rom, _colour, _store), _facts = NEAR[0]
    return f'<a href="{url}">{name}</a> · {rupees(price)} <small>{ram}/{rom} GB · {"28 दिसंबर" if hi else "28 Dec"}</small>' if fresh(SEEN, today) else ""


def open_box_delivery(hi: bool) -> str:
    source = "https://stories.flipkart.com/open-box-delivery-flipkart-customer-trust"
    pack = ("/hi" if hi else "") + "/guides/charger-in-box/#box-samsung-galaxy-f05"
    answer = (
        "<h2>Flipkart पर फ़ोन लेते समय चार्जर न मिले तो क्या करें?</h2>"
        "<p>पहले अपने ऑर्डर की “In the box” सूची मिलाएँ। "
        f'<a href="{pack}">Galaxy F05 के 4/64 GB पैक</a> में केबल मिलती है, अडैप्टर अलग लेना पड़ता है। '
        "अगर ऑर्डर पर Open Box Delivery है, तो डिलीवरी की पुष्टि से पहले मॉडल, RAM, स्टोरेज, टूट-फूट और सूची का हर सामान जाँचें। "
        "गलत फ़ोन, नुकसान या वादा किया सामान गायब हो तो डिलीवरी स्वीकार करने से पहले ही एजेंट को दिखाकर वापस करने को कहें। "
        if hi else
        "<h2>What if there’s no charger when my Flipkart phone arrives?</h2>"
        "<p>Check the order’s “In the box” list. The "
        f'<a href="{pack}">Galaxy F05 4/64 GB pack</a> includes a cable and needs a separate adapter. '
        "If your order offers Open Box Delivery, check the model, RAM, storage, visible damage and listed accessories "
        "before confirming delivery. If the phone is wrong, damaged or missing a promised item, show the agent "
        "and request a return before accepting it. ")
    return (f'<section class="cwq" id="phone-open-box">{answer}'
            f'<a href="{source}" rel="noopener noreferrer">Flipkart Open Box Delivery</a></p></section>')


def buy_or_wait() -> str:
    series = [s for s in json.loads(HISTORY.read_text("utf-8"))["series"] if s["topic"] == "budget"]
    days = sorted(set.intersection(*(set(s["seen"]) for s in series))) if series else []
    steady = all(len(set(s["seen"].values())) == 1 for s in series)
    from python.price_moves_page import rows
    moves = rows()
    dearer = sum(r["now"] > r["launch"] for r in moves)
    first = f"ऊपर के तीनों 4G फ़ोन के दाम {day(days[0], True)} से {day(days[-1], True)} की हमारी जाँचों में एक जैसे रहे। " if steady and len(series) == 3 and len(days) >= 2 else ""
    return ('<section class="cwq" id="buy-or-wait"><h2>फ़ोन अभी लें या सेल का इंतज़ार करें?</h2>'
            f"<p><strong>ज़रूरत अभी है तो स्टॉक और फ़ीस समेत कुल खर्च देखकर ही लें।</strong> {first}जल्दी नहीं है और आपके पास छूट वाला बैंक कार्ड है, तो सेल में आख़िरी रकम मिलाकर देखें।</p>"
            f'<p>5G फ़ोन के जल्द ₹10,000 से नीचे आने के भरोसे न रुकें: हमने {len(moves)} फ़ोन के लॉन्च और अब के दाम मिलाए, उनमें {dearer} महँगे हो गए। <a href="/hi/guides/phone-price-now-or-wait/">किस फ़ोन का दाम कितना बढ़ा, देखें</a></p></section>')


RAM = ('<section><h2>“8 GB RAM” लिखा है, पर असली कितनी है?</h2><p>सस्ते फ़ोन में अक्सर असली और वर्चुअल RAM जोड़कर बड़ा नंबर लिखा जाता है। वर्चुअल RAM फ़ोन की स्टोरेज से बनती है और असली RAM से धीमी होती है। '
       "लिस्टिंग में 4 GB + 4 GB लिखा हो तो उसे 4 GB ही मानें। इस बजट में कम से कम 4 GB असली RAM लें।</p>"
       "<p>Flipkart पर Infinix Smart 8 (128 GB) में 8 GB RAM लिखी है और वर्चुअल RAM अलग। पर यह Android 13 Go वाला पुराना फ़ोन है, इसलिए सिर्फ़ RAM देखकर न लें।</p></section>")

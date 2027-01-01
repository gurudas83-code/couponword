"""The questions people type into Google, answered on the eight hub pages, and a box to ask another.

Wordings come from Google's India search suggestions read on 28 December 2026.
One clear answer serves the many ways of asking the same thing; repeating a page
per wording would only make thin copies. Every phone and TV named here comes from
the recorded specifications and a store price seen in the last 30 days, so an
answer changes, or drops out, with the record.
"""
from __future__ import annotations

import re
from datetime import date
from html import escape
from pathlib import Path

from python.indexed_tops import lab
from python.phone_fact_pages import day, rupees
from python.query_sections import Page, chip, chip_rank, file_of, spec, text, tv_cell, tv_rows

SEEN = "2026-12-28"
STYLE = ('<style>.hubq{margin:28px 0;color:#142d42;line-height:1.6}.hubq>h2{font-size:1.28rem;line-height:1.3;margin:0 0 .4rem;color:#10283f}.hubq details{border:1px solid #cbd8ea;border-radius:10px;margin:.5rem 0;padding:.65rem .8rem;background:#fff}'
         '.hubq summary{cursor:pointer;font-weight:700;color:#10294b}.hubq details p{margin:.5rem 0 0;color:#203a5c}.hubq a{color:#0b5a8a}.hubq small{color:#465a6d;font-size:.84rem}.hubq .hubq-from{font-size:.88rem;color:#465a6d;margin:0 0 .6rem}'
         '</style>')
ASK_STYLE = ('<style>.hubq-ask{box-sizing:border-box;max-width:48rem;margin:1rem auto;color:#142d42;line-height:1.5;grid-column:1/-1;padding:14px;border:1px solid #b9cbdc;border-radius:12px;background:#eaf1f8}.hubq-ask label{display:block;font-weight:700;margin-bottom:.4rem;color:#10283f}.hubq-ask div{display:flex;gap:8px}'
         '.hubq-ask input{flex:1;min-width:0;min-height:44px;padding:0 .7rem;border:1px solid #6d8498;border-radius:8px;font:inherit;font-size:16px;background:#fff;color:#142d42}.hubq-ask button{min-height:44px;padding:0 1rem;border:0;border-radius:8px;background:#0b5a4c;color:#fff;font:inherit;font-weight:700}.hubq-ask p{margin:.5rem 0 0}</style>')
STYLE += ASK_STYLE


def wireless(p) -> bool:
    return any("wireless" in f"{a} {b}".lower() and re.search(r"wireless charg|W wireless|Qi", f"{a} {b}") and not re.search(r"(?i)unsupported|not supported|not listed|does not|no wireless", b)
               for a, b in (p.get("x") or {}).items())


def ram(p) -> int:
    found = re.match(r"(\d+) ?GB(?: RAM)? ?/", p["p"][3] or "")
    return int(found.group(1)) if found else 0


def rom(p) -> int:
    found = re.search(r"/ ?(\d+) ?(GB|TB)", p["p"][3] or "")
    return int(found.group(1)) * (1024 if found.group(2) == "TB" else 1) if found else 0


def some(pg: Page, found, count=4, extra=lambda p: "") -> str:
    return "; ".join(pg.row(p, extra(p)) for p in found[:count])


def have(pg: Page, cap: int, test, yes: str, no: str, extra=lambda p: "", key=None, count=4, start=" The cheapest we saw with it: ") -> str:
    """Name the phones that fit, or say none does and where the feature starts."""
    found = pg.under(cap, test=test)
    if key:
        found.sort(key=key)
    if found:
        return f"{yes} {some(pg, found, count, extra)}" + pg.t(".", "।")
    above = pg.under(10 ** 7, cap, test)
    return no + (pg.t(start, " इसके साथ सबसे सस्ता: ") + pg.row(above[-1]) + pg.t(".", "।") if above else "")


def budget(pg: Page, cap: int, best: str, why: str) -> list[tuple[str, str]]:
    money, phone = rupees(cap), pg.phones.get(best)
    fits = phone and pg.fresh(phone) and phone["p"][0] < cap
    by_chip = lambda p: (chip_rank(p), p["p"][0])
    rows = [(f"Which phone is best under {money}?", f"For most people, {pg.row(phone)}. {why} The best one for you depends on what you need most; the table above sorts them by need.") if fits else None,
            (f"Which phone under {money} has the best camera?", have(pg, cap, lambda p: text(p, "ois") == "YES", "OIS helps reduce blur from shaky hands. Options by price, lowest first.", "We found no confirmed OIS option at this price.", key=lambda p: p["p"][0])
             + " Compare photos taken in similar light. We have not tested these cameras ourselves."),
            (f"Which phone under {money} has the highest AnTuTu score or is best for gaming?", have(pg, cap, lambda p: chip_rank(p) < 99, "We do not run AnTuTu, so we give no scores. By chip, the stronger ones are:", "No phone here has one of the stronger chips we track.", chip, by_chip)),
            (f"Which phone under {money} has wireless charging?", have(pg, cap, wireless, "Only a few do. On our list:", "None on our list at this price.")),
            (f"Which Samsung phone is best under {money}?", have(pg, cap, lambda p: p["b"] == "Samsung", "Pick the one with the longer update promise and enough RAM:", "No Samsung phone with a recent price here.", lambda p: f'{spec(p, "sec"):.0f} years of security updates' if spec(p, "sec") else "", lambda p: (-spec(p, "sec"), -ram(p), -p["p"][0]))),
            (f"Which vivo phone can I get under {money}?", have(pg, cap, lambda p: p["b"] == "vivo", "With a recent price:", "We found no vivo phone with a recent price here.", start=" The cheapest vivo phone we saw: ")),
            (f"Which phones under {money} have a Snapdragon processor?", have(pg, cap, lambda p: "Snapdragon" in text(p, "chip"), "On our list:", "None on our list at this price.", chip) + " A Snapdragon name does not make a phone faster by itself; compare the exact chip."),
            (f"Which phone under {money} has 256 GB of storage?", have(pg, cap, lambda p: rom(p) == 256, "In the version we priced:", "None in the versions we priced."))]
    if cap <= 15000:
        rows += [(f"Is there a phone under {money} with a 7000 mAh battery?", have(pg, cap, lambda p: spec(p, "mah") >= 7000, "Yes:", "Not on our list.", lambda p: f'{spec(p, "mah"):,.0f} mAh')),
                 (f"Is there a phone under {money} with 8 GB of RAM?", have(pg, cap, lambda p: ram(p) >= 8, "Yes, with physical RAM in the version we priced:", "Not in the versions we priced.")),
                 (f"Which phone under {money} has an AMOLED display?", have(pg, cap, lambda p: "AMOLED" in text(p, "panel"), "On our list:", "None on our list."))]
    else:
        rows += [(f"Is there a phone under {money} with 512 GB of storage?", have(pg, cap, lambda p: rom(p) == 512, "Yes:", "Not in the versions we priced.") + " A memory card, where the phone takes one, is the cheaper way to add space."),
                 ("Is 6 GB of RAM enough, or should I get 8 GB?", "6 GB is fine for calls, WhatsApp, UPI, video and light games. Choose 8 GB if you keep many apps open, play heavy games or will use the phone for four years or more. Count physical RAM only, not “virtual” or “extended” RAM.")]
    return [r for r in rows if r]


def cheap_5g(pg: Page) -> str:
    """The 4/128 GB Moto G45 5G we saw is cheaper than the version in the phone lists."""
    from python.hindi_under_ten import nearest_5g
    near = nearest_5g(pg.today, pg.hi)
    found = sorted((p for p in pg.under(10 ** 7, test=lambda p: "5G" in p["n"]) if not near or p["n"] != "Moto G45 5G"), key=lambda p: p["p"][0])
    return pg.t("The lowest prices we saw: ", "सबसे कम दाम जो हमने देखे: ") + "; ".join(x for x in (near, some(pg, found, 2)) if x) + pg.t(".", "।")


def launches(pg: Page) -> list[tuple[str, str]]:
    """Newest India launches on file that have a page here, newest first."""
    from python.product_launch_prices import load_prices
    seen = {}
    for row in load_prices():
        name = next((n for n in pg.phones if n == row["model"] or n == "Samsung " + row["model"]), None)
        if name and row["announced"] <= pg.today.isoformat():
            seen[name] = max(row["announced"], seen.get(name, ""))
    return sorted(seen.items(), key=lambda x: x[1], reverse=True)


def newest(pg: Page) -> str:
    return "; ".join(f"{pg.link(pg.phones[n])} ({day(d, pg.hi)})" for n, d in launches(pg)[:4])


def longest_run() -> dict:
    return max(lab(), key=lambda r: r["run"])


def phones_hub(pg: Page) -> list[tuple[str, str]]:
    run, every = longest_run(), 10 ** 7
    big = sorted((p for p in pg.phones.values() if spec(p, "mah")), key=lambda p: -spec(p, "mah"))[:3]
    apple, samsung = ([p for p in pg.under(every) if p["b"] == b] for b in ("Apple", "Samsung"))
    rows = [("Which phone is best in India right now?", 'There is no single winner. Under ₹15,000, ₹20,000 and ₹25,000 we name one phone for most people and others by need: <a href="/phones/under-15000/">under ₹15,000</a>, <a href="/seo/phones-under-20000.html">under ₹20,000</a>, <a href="/phones/under-25000/">under ₹25,000</a>.'),
            ("How do I choose a phone?", "Fix the total you can pay. Pick one thing you will not give up: battery, camera, screen, speed or years of updates. Compare two or three phones on that one thing. Then check the RAM and storage version, the charger, the seller and delivery to your PIN code."),
            ("Which phone is best, iPhone or Samsung?", f"Choose by budget and what you already use. The lowest Samsung price we saw is {pg.row(samsung[-1])}; the lowest iPhone price is {pg.row(apple[-1])}. An iPhone makes sense if your family uses iMessage, FaceTime or a Mac. Samsung gives you more choice at every price.") if apple and samsung else None,
            ("Which phone has the best battery life?", f'In the lab results we hold for six phones, the {escape(run["name"])} ran longest on Wi-Fi: {run["run"] // 60} hours {run["run"] % 60} minutes in <a href="{escape(run["url"])}" rel="nofollow noopener noreferrer">Notebookcheck’s test</a>. A bigger mAh number does not always last longer. <a href="/seo/battery-mah-vs-real-runtime.html">See why</a>.'),
            ("Which phone has the highest battery mAh?", "The largest batteries on our list: " + "; ".join(f'{pg.link(p)}, {spec(p, "mah"):,.0f} mAh' for p in big) + "."),
            ("Which phone has the best camera quality?", 'We have not compared photos ourselves, so we name no winner. Look for OIS, a real ultrawide and a zoom lens, then see sample photos in a review of that exact model. <a href="/seo/camera-phone-buying-guide.html">How to judge a phone camera</a>.'),
            ("Which phone has wireless charging?", have(pg, every, wireless, "The lowest prices we saw for phones that have it:", "", key=lambda p: p["p"][0])),
            ("Which phone has the highest RAM?", have(pg, every, lambda p: ram(p) >= 16, "These versions have 16 GB:", "", key=lambda p: p["p"][0], count=3) + " Most people do not need more than 8 GB."),
            ("Which phones have launched recently in India?", f'The newest on our site: {newest(pg)}. <a href="/phones/upcoming-india/">Phones coming next</a>.')]
    return [r for r in rows if r]


def all_phones(pg: Page) -> list[tuple[str, str]]:
    known = list(pg.phones.values())
    top = lambda key, n=3: sorted((p for p in known if spec(p, key)), key=lambda p: -spec(p, key))[:n]
    seven = sorted((p for p in pg.under(10 ** 7) if spec(p, "sec") >= 7), key=lambda p: p["p"][0])
    straight = [p for p in top("inch", 9) if spec(p, "inch") < 7.2]
    return [("How do I compare two phones here?", "Type a name or pick a budget in the filter at the top. Tick two or three phones, then open the comparison. You see their screen, chip, battery, charging, camera and water rating side by side."),
            ("Which phone has the biggest battery?", "; ".join(f'{pg.link(p)}, {spec(p, "mah"):,.0f} mAh' for p in top("mah")) + "."),
            ("Which phone charges the fastest?", "By the makers’ wired figures: " + "; ".join(f'{pg.link(p)}, {spec(p, "w"):.0f} W' for p in top("w")) + '. Watts are a maximum, not a time. <a href="/seo/phone-charging-watts-vs-time.html">What watts mean in minutes</a>.'),
            ("Which phone gets updates for the longest time?", f"Seven years of security updates is the longest promise on our list. The lowest prices we saw: {some(pg, seven, 3)}. Years count from launch, not from the day you buy.") if len(seven) > 1 else None,
            ("Which phone has the largest screen?", "Leaving out folding phones: " + "; ".join(f'{pg.link(p)}, {spec(p, "inch"):g} inches' for p in straight[:3]) + "."),
            ("Which is the cheapest 5G phone?", cheap_5g(pg)),
            ("Are these today’s prices?", "No. Each price shows the store and the day we saw it. Prices change by colour, seller, offer and PIN code, so open the store link before you decide."),
            ("Which phones have launched recently?", f"The newest on our site: {newest(pg)}.")]


def hindi_home(pg: Page) -> list[tuple[str, str]]:
    every, run = 10 ** 7, longest_run()
    return [("कौन सा फ़ोन सबसे अच्छा है?", "सबके लिए एक ही फ़ोन सबसे अच्छा नहीं होता। पहले बजट तय करें, फिर एक चीज़ चुनें जो सबसे ज़रूरी है: बैटरी, कैमरा, स्क्रीन या लंबे अपडेट। ऊपर की तालिका में हर बजट का एक फ़ोन है।"),
            ("मुझे कौन सा फ़ोन लेना चाहिए?", "घर के बड़ों के लिए लंबे अपडेट और पढ़ने में आरामदायक स्क्रीन देखें। पढ़ाई के लिए ऐप, PDF और वीडियो के हिसाब से असली RAM व स्टोरेज चुनें; AMOLED होना ज़रूरी नहीं। दिन भर बाहर रहते हैं तो अपने इस्तेमाल के बैटरी घंटे देखें। गेम के लिए लगातार चलने की क्षमता और गर्मी भी देखें। "
             '<a href="/hi/answers/simple-phone-with-good-battery-for-parents/">मम्मी-पापा के लिए फ़ोन</a>'),
            ("कौन सा फ़ोन वाटरप्रूफ़ है?", have(pg, every, lambda p: "IP68" in text(p, "ip"), "IP68 धूल और तय शर्तों में पानी में डुबोने की परीक्षा बताता है; IP69 की तेज़ धार वाली परीक्षा अलग है। फ़ोन पूरी तरह वाटरप्रूफ़ नहीं होता। IP68 इनमें दर्ज है:", "", key=lambda p: p["p"][0], count=3) + ' पानी से बचाव की शर्तें अलग मॉडल में अलग होती हैं और समय के साथ बचाव घट सकता है। पानी से हुई ख़राबी आम तौर पर वारंटी में नहीं आती। <a href="https://www.realme.com/in/realme-p3-5g" rel="nofollow noopener noreferrer">realme P3 की परीक्षण शर्तें</a>।'),
            ("हाल में कौन सा फ़ोन लॉन्च हुआ है?", f"हमारी साइट पर सबसे नए: {newest(pg)}।"),
            ("सबसे अच्छा कैमरा किस फ़ोन में है?", have(pg, 25000, lambda p: text(p, "ois") == "YES", "₹25,000 तक OIS वाले मुख्य कैमरे से शुरुआत करें। OIS आपके हाथ का कंपन कम करता है, सामने वाले की हरकत नहीं। विकल्प:", "") + ' फ़ोटो की तुलना हमने ख़ुद नहीं की है। <a href="/hi/answers/camera-mast-hona-chahiye-20k-tak/">दुकान में 1× कैमरा जाँचने की गाइड</a>।'),
            ("सबसे बड़ी बैटरी किस फ़ोन में है?", "; ".join(f'{pg.link(p)}, {spec(p, "mah"):,.0f} mAh' for p in sorted((p for p in pg.phones.values() if spec(p, "mah")), key=lambda p: -spec(p, "mah"))[:3])
             + f'। ज़्यादा mAh का मतलब हमेशा ज़्यादा घंटे नहीं होता: <a href="/hi/seo/battery-mah-vs-real-runtime.html">5000 mAh बैटरी कितने घंटे चलती है?</a>'),
            ("सबसे सस्ता 5G फ़ोन कौन सा है?", cheap_5g(pg) + ' <a href="/hi/seo/phones-under-10000.html">₹10,000 के आसपास क्या मिलता है</a>'),
            ("गेम के लिए कौन सा फ़ोन अच्छा है?", have(pg, 25000, lambda p: chip_rank(p) < 99, "₹25,000 तक तेज़ चिप वाले:", "", chip, lambda p: (chip_rank(p), p["p"][0]), 3) + " हमने गेम चलाकर नहीं देखा; यह क्रम चिप से है।"),
            ("कितने इंच का टीवी लें?", 'सोफ़े से 6 फ़ुट दूर बैठते हैं तो 43 इंच, 8 फ़ुट पर 55 इंच और 10 फ़ुट पर 65 इंच देखें। <a href="/hi/tvs/tv-size-calculator/">अपने कमरे का नाप डालें</a>')]


def cm(inch: int) -> tuple[int, int]:
    return round(inch * .8716 * 2.54), round(inch * .4903 * 2.54)


def feet(inch: int) -> str:
    return f"{inch * .8716 / 12:.1f} × {inch * .4903 / 12:.1f} ft"


def bottom(inch: int) -> int:
    return round(105 - inch * .4903 * 2.54 / 2)


def tv(pg: Page, size: int) -> list[tuple[str, str]]:
    rows = [r for r in tv_rows(pg) if r["size"] == size]
    w, h = cm(size)
    price = f"We saw {len(rows)} models with a recent price" + (": " if size == 43 else ". The lowest four: ") + "; ".join(tv_cell(pg, r) for r in (rows if size == 43 else rows[:4])) + "." if rows else "No recent price on file."
    sams = [r for r in rows if r["n"].startswith("Samsung")]
    out = [(f"What are the dimensions of a {size}-inch TV in cm and feet?", f"The picture is about {w} × {h} cm, or {feet(size)}. The frame adds roughly 1 to 3 cm on each side, and the stand adds depth. Use the maker’s sheet for the exact body size."),
           (f"What is the price of a {size}-inch TV in India?", price)]
    if size == 43:
        out += [("Can I get a 43-inch TV under ₹20,000?", have_tv(pg, rows, 20000) + " A lower price in a sale is possible. Check the panel, HDMI ports and warranty before you buy an unfamiliar brand."),
                ("Is a 43-inch TV too small?", "Not for a bedroom or a seat 5 to 7 ft away. In a bigger hall with the sofa 8 ft or more from the wall, most people are happier with 50 or 55 inches."),
                ("Is a 43-inch TV good for a bedroom?", "Yes. It is the easy choice when the bed is about 5 to 7 ft from the wall. Mount it a little higher than in a hall and tilt it down so you can watch lying down."),
                ("Is a 43-inch TV good for gaming?", "For casual play, yes. Look for 4K, a game mode with low lag and three HDMI ports. The 43-inch TVs on our list are 60 Hz or slower, so do not expect 120 fps."),
                ("43 inch or 50 inch: which should I buy?", f"A 50-inch picture is {cm(50)[0]} × {cm(50)[1]} cm, about 35% more area. Take 50 inches if you sit 7 ft or farther and the wall has room. Stay with 43 inches for a small room or a tight cabinet."),
                ("How wide should the table or stand be for a 43-inch TV?", f"The TV is about {w} cm wide plus the frame, so plan for 100 cm or more. Many TVs stand on two feet near the ends; check the distance between the feet in the maker’s drawing.")]
    else:
        out += [("Is a 55-inch TV big enough for a living room?", "Yes, for a sofa about 7 to 9 ft away. At 10 ft or more, compare a <a href=\"/tvs/65-inch/\">65-inch TV</a>."),
                ("Is a 55-inch TV too big for a bedroom?", "It works if the bed is at least 6 to 7 ft from the screen and the wall is free. Closer than that, 43 inches is easier on the neck."),
                ("How far should you sit from a 55-inch TV?", "About 7 to 9 ft suits most homes. For 4K films you can sit closer: <a href=\"https://tcl.com/in/en/blog/what-size-smart-tv-should-i-buy\" rel=\"nofollow noopener noreferrer\">TCL India’s guide</a> allows 5.5 ft for 4K and 6.9 ft for Full HD."),
                ("Why is a 55-inch TV not 55 inches wide?", f"TV sizes are measured corner to corner. A 55-inch picture is about {55 * .8716:.0f} inches wide and {55 * .4903:.0f} inches tall."),
                ("Can a 55-inch TV be wall mounted?", f"Yes, if the wall is solid and the mount matches the TV’s VESA hole spacing and weight on the maker’s page. For an eye level of 105 cm, the bottom of the picture comes to about {bottom(55)} cm from the floor."),
                ("Can a 55-inch TV fit in a car?", f"Often not in a small car. The picture alone is {w} cm wide and the box is bigger. Ask the shop for the box size and measure the door opening, not only the seat. Home delivery is usually the safer choice."),
                ("55 inch or 65 inch: how much bigger is it?", f"A 65-inch picture is {cm(65)[0]} × {cm(65)[1]} cm against {w} × {h} cm, about 40% more area. Choose 65 inches from about 9 ft, if the wall and cabinet are wide enough."),
                ("55 inch or 50 inch: which should I buy?", f"A 50-inch picture is {cm(50)[0]} cm wide, about 11 cm less. If your seat is around 7 ft away, either works; let the wall space and price decide. From 8 ft, take 55 inches.")]
    if sams:
        out.append((f"Which Samsung {size}-inch TV has a recent price?", "; ".join(tv_cell(pg, r) for r in sams[:4]) + "."))
    return out


def have_tv(pg: Page, rows, cap: int) -> str:
    found = [r for r in rows if r["p"][0] < cap]
    if found:
        return "Yes: " + "; ".join(tv_cell(pg, r) for r in found[:3]) + "."
    return "Not among the TVs we could price. The lowest we saw was " + tv_cell(pg, rows[0]) + "." if rows else "We have no recent price at this size."


def ask_form(hi: bool, tv: bool = False) -> str:
    label, button = ("अपना सवाल पूछें", "पूछें") if hi else ("Ask a buying question", "Ask")
    if tv:
        hint = "6 फ़ुट 6 इंच पर कितने इंच का TV लें?" if hi else "What size TV for 6 ft 6 in?"
    else:
        hint = "मॉडल या बजट के साथ सवाल लिखें" if hi else "Include a model or budget"
    foot = ("जवाब होमपेज पर खुलेगा। जानकारी का आधार हमारी साइट है। निजी जानकारी न लिखें।" if hi else
            "The homepage assistant checks this site's records. Leave out personal details.")
    return ('<form class="hubq-ask" action="/#cwAssistant" onsubmit="location.href=\'/#cwAssistant?ask=\'+encodeURIComponent(this.querySelector(\'input\').value.trim());return false">'
            f'<label for="hub-ask">{label}</label><div><input id="hub-ask" type="search" required maxlength="240" autocomplete="off" placeholder="{hint}"><button type="submit">{button}</button></div><p><small>{foot}</small></p></form>')


def add_ask_forms(root: Path) -> int:
    """Reuse the question box on buyer guides, without loading the assistant on each page."""
    from python.query_sections import ROUTES, ENGLISH, HINDI
    routes = set(ROUTES) | {"/hi" + route for route in ROUTES} | set(ENGLISH) | set(HINDI)
    count = 0
    for route in sorted(routes):
        path = file_of(root, route)
        if not path.is_file():
            continue
        markup = path.read_text("utf-8")
        if 'id="hub-ask"' in markup or 'id="cwAssistant"' in markup or 'http-equiv="refresh"' in markup:
            continue
        start, end, tail = markup.rpartition("</main>")
        if not end:
            continue
        form = ask_form(route.startswith("/hi/"), "/tvs/" in route)
        path.write_text(start.replace("</head>", ASK_STYLE + "</head>", 1) + form + end + tail, "utf-8")
        count += 1
    return count


def block(items, hi: bool) -> str:
    items = [i for i in items if i]
    head = "लोग Google पर यह पूछते हैं" if hi else "Questions people ask on Google"
    note = (f"सवाल Google के भारत वाले सुझावों से हैं, {day(SEEN, True)} को देखे। हर दाम के साथ तारीख है।" if hi else f"Based on Google’s suggestions for India, read on {day(SEEN, False)}. Every price shows the day we saw it.")
    rows = "".join(f"<details{' open' if n == 0 else ''}><summary>{escape(q)}</summary><p>{a}</p></details>" for n, (q, a) in enumerate(items))
    return (f'<section class="hubq" id="hub-questions" aria-labelledby="hub-questions-title"><h2 id="hub-questions-title">{head}</h2><p class="hubq-from">{note}</p>{rows}'
            + ask_form(hi) + "</section>")


# Where the questions go on each page: before the first of these that is there.
PLACES = {"/phones/": r'<section id="browse-phones"', "/phones/all/": r'<nav class="repo-brands"', "/phones/under-15000/": r'<section class="cw-u15-cost" id="budget-cost"', "/seo/phones-under-20000.html": r'<section class="budget-lanes" id="budget-band"',
          "/phones/under-25000/": r'<section id="u25-cost"', "/tvs/43-inch/": r"<h2>What to check before buying", "/tvs/55-inch/": r"<h2>What to check before buying"}


def _write(root: Path, route: str, items, hi: bool, place) -> int:
    path = file_of(root, route)
    markup, items = path.read_text("utf-8"), [i for i in items if i]
    at = place(markup)
    path.write_text((markup[:at] + block(items, hi) + markup[at:]).replace("</head>", STYLE + "</head>", 1), "utf-8")
    return len(items)


def publish(root: Path, today: date | None = None) -> int:
    pg = Page(root, False, today or date.today())
    pages = {"/phones/": phones_hub(pg), "/phones/all/": all_phones(pg), "/tvs/43-inch/": tv(pg, 43), "/tvs/55-inch/": tv(pg, 55),
             "/phones/under-15000/": budget(pg, 15000, "Samsung Galaxy F16 5G", "It gets six years of security updates from launch and has an AMOLED screen."),
             "/seo/phones-under-20000.html": budget(pg, 20000, "realme P3", "It has an AMOLED screen, 8 GB of RAM and a 6,000 mAh battery."),
             "/phones/under-25000/": budget(pg, 25000, "Nothing Phone (3a)", "It has OIS, a 2× zoom lens and six years of security updates from launch.")}

    def before(pattern):
        def find(markup):
            found = re.search(pattern, markup)
            if not found:
                raise RuntimeError(f"No place for the questions: {pattern}")
            return found.start()
        return find
    return sum(_write(root, route, items, False, before(PLACES[route])) for route, items in pages.items())


def publish_hindi_home(root: Path, today: date | None = None) -> int:
    pg = Page(root, True, today or date.today())

    def after_table(markup):
        at = markup.find('<section id="budget-picks">')
        return markup.index("</section></div>", at) + len("</section></div>") if at > 0 else markup.index("</nav>", markup.index('id="home-boxes"')) + len("</nav>")
    return _write(root, "/hi/", hindi_home(pg), True, after_table)

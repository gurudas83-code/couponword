"""Every phone page answers a buyer first: should I buy it, and the questions people type.

Google's India suggestions for new phones (read 31 December 2026) ask the same things:
price and launch date, "5G or 4G", "good or not", the processor, and what else to buy.
Each answer comes from the recorded specifications, the dated prices, the charger list
and how the phone measures against others near its price. A question the page already
answers is not asked twice, and one we hold no fact for is left out.
Runs last, on finished pages.
"""
from __future__ import annotations

import json
import re
from datetime import date
from html import escape
from pathlib import Path

from python.phone_fact_pages import chip_name, day, num, rupees, standouts, tier

ROOT = Path(__file__).resolve().parents[1]
MAX_AGE = 30  # days a seen price may be compared
CSS = ('<style>.cw-faqs{margin:1rem 0}.cw-faqs h2{font-size:1.2rem;margin:0 0 .5rem}.cw-faqs details{border:1px solid #cbd8ea;border-radius:10px;margin:.5rem 0;background:#fff}'
       '.cw-faqs summary{cursor:pointer;font-weight:700;color:#10294b;padding:.7rem .85rem}.cw-faqs details p{margin:0;padding:0 .85rem .8rem;color:#203a5c}'
       '.cw-new li{margin:.45rem 0}</style>')

# What a measured strength or weakness means for a buyer.
GOOD = {"mah": ("you want long battery life", "बैटरी ज़्यादा चलनी चाहिए"), "w": ("you want quick charging", "जल्दी चार्ज होने वाला फ़ोन चाहिए"), "hz": ("you want a smoother screen", "स्मूद स्क्रीन चाहिए"),
        "front": ("selfies and video calls matter to you", "सेल्फी और वीडियो कॉल ज़्यादा करते हैं"), "sec": ("you keep a phone for many years", "एक ही फ़ोन कई साल चलाते हैं"),
        "ip": ("your phone may get wet", "फ़ोन भीगने का डर रहता है"), "ois": ("you want steadier photos in dim light", "कम रोशनी में हिले बिना फ़ोटो चाहिए")}
WEAK = {"mah": ("you want the longest battery life", "सबसे ज़्यादा चलने वाली बैटरी चाहिए"), "w": ("you need fast charging", "तेज़ चार्जिंग चाहिए"), "hz": ("you want a very smooth screen", "बहुत स्मूद स्क्रीन चाहिए"),
        "front": ("selfies matter most", "सेल्फी सबसे ज़रूरी है"), "sec": ("you want updates for many years", "कई साल तक अपडेट चाहिए")}
FACT = {"mah": ("{:,} mAh", "{:,} mAh"), "w": ("{} W", "{} W"), "hz": ("{} Hz", "{} Hz"), "front": ("{} MP", "{} MP"), "sec": ("{} years", "{} साल")}

# A question is skipped when the page has already asked it in some form.
ASKED = {"net": r"5G (?:or|या)|4G (?:or|या)|support 5G|5G (?:phone|फ़ोन)|5G चल", "launch": r"launched|launch in India|लॉन्च",
         "charger": r"charger|चार्जर", "game": r"gam|BGMI|गेम", "battery": r"battery|बैटरी", "water": r"water|IP6|pool|पानी|भीग",
         "sec": r"update|अपडेट", "better": r"(?:better|instead|alternative).*(?:price|than)|इस दाम", "photo": r"camera|photo|OIS|कैमर|फ़ोटो"}


def shown(field: str, value, hi: bool) -> str:
    return FACT[field][hi].format(int(value) if field == "mah" else num(value))


def fresh(row: dict, today: date) -> bool:
    price = row.get("p")
    return bool(price) and not row.get("o") and 0 <= (today - date.fromisoformat(price[2])).days <= MAX_AGE


def priced(row: dict, launch: dict | None) -> dict:
    """A phone we have not yet seen in a store is measured against others near its launch price."""
    if row.get("p") or not launch:
        return row
    first = launch["variants"][0]
    return row | {"p": [first["inr"], "launch", launch["announced"], first["label"]], "at_launch": True}


def verdict(row: dict, phones: list[dict], hi: bool) -> str:
    """Buy it if ..., skip it if ...; only what at least two in three rivals do worse or better."""
    notes, s, n = standouts(row, [p for p in phones if p["u"] != row["u"]]), row["s"], int(hi)

    def say(kind, words, most):
        out = []
        for _, field, *_ in notes[kind]:
            if field == "front" and kind == "good" and s[field] < 32:
                continue  # more than its rivals, and still an ordinary selfie camera
            if field in words and len(out) < most:
                value = f" ({shown(field, s[field], hi)})" if field in FACT else f' ({s["ip"]})' if field == "ip" and len(str(s["ip"])) < 14 else ""
                out.append(words[field][n] + value)
        return out

    good, weak = say("good", GOOD, 2), say("weak", WEAK, 1)
    name, parts = escape(row["n"]), []
    at = ("लॉन्च दाम" if hi else "launch price") if row.get("at_launch") else ("दाम" if hi else "price")
    if hi:
        if good:
            parts.append(f"{name} लें अगर {' या '.join(good)}।")
        if weak:
            parts.append(f"न लें अगर {weak[0]}।")
        if not good:
            parts.insert(0, f"{name} आम इस्तेमाल के लिए ठीक है, पर इसमें हमें ऐसी कोई बात नहीं मिली जो इस {at} के ज़्यादातर फ़ोनों से बेहतर हो।" if row.get("p") else f"{name} में हमें ऐसी कोई बात नहीं मिली जो ज़्यादातर फ़ोनों से बेहतर हो।")
    else:
        if good:
            parts.append(f"Buy the {name} if {' or '.join(good)}.")
        if weak:
            parts.append(f"Skip it if {weak[0]}.")
        if not good:
            parts.insert(0, f"The {name} covers everyday use, but nothing in its specifications beats most phones {f'near its {at}' if row.get('p') else 'on our list'}.")
    return " ".join(parts)


def link(row: dict, hi: bool, root: Path) -> str:
    url = row["u"]
    if hi and (root / ("hi" + url) / "index.html").is_file():
        url = "/hi" + url
    return f'<a href="{escape(url, quote=True)}">{escape(row["n"])}</a>'


def rivals(row: dict, phones: list[dict], today: date) -> list[tuple[str, dict]]:
    """For each need, the phone near this price that does it best, if it beats this one clearly."""
    if not fresh(row, today):
        return []
    price, s, found = row["p"][0], row["s"], []
    near = [p for p in phones if p["u"] != row["u"] and "#" not in p["u"] and p.get("s") and fresh(p, today) and price * .8 <= p["p"][0] <= price * 1.1]
    for field, step in (("mah", 500), ("sec", 1), ("w", 15)):
        mine = s.get(field)
        best = max((p for p in near if isinstance(p["s"].get(field), (int, float))), key=lambda p: (p["s"][field], -p["p"][0]), default=None)
        if best and isinstance(mine, (int, float)) and best["s"][field] >= mine + step:
            found.append((field, best))
    mine = tier(s.get("chip"))
    best = max((p for p in near if tier(p["s"].get("chip"))), key=lambda p: (tier(p["s"]["chip"]), -p["p"][0]), default=None)
    if mine and best and tier(best["s"]["chip"]) > mine:
        found.append(("chip", best))
    return found


def questions(row: dict, phones: list[dict], box: dict, launch: dict | None, hi: bool, root: Path, today: date) -> list[tuple[str, str, str]]:
    from python.focus_pages import USES, hours
    s, name, t = row["s"], escape(row["n"]), (lambda en, hin: hin if hi else en)
    out = []
    if launch:
        prices = " · ".join(f'{escape(v["label"])} {rupees(v["inr"])}' for v in launch["variants"][:3])
        now = (t(f" On {day(row['p'][2], hi)} we saw it at {rupees(row['p'][0])} on {row['p'][1]}.", f" {day(row['p'][2], hi)} को {row['p'][1]} पर दाम {rupees(row['p'][0])} दिखा।") if fresh(row, today) and row["p"][1] not in ("Amazon", "launch") else "")
        out.append(("launch", t(f"When did the {name} launch in India, and at what price?", f"{name} भारत में कब और किस दाम पर लॉन्च हुआ?"),
                    t(f"It was announced on {day(launch['announced'], hi)} at {prices}.", f"घोषणा {day(launch['announced'], hi)} को हुई। लॉन्च कीमत: {prices}।") + now
                    + f' <a href="{escape(launch["source"], quote=True)}" rel="nofollow noopener noreferrer">{t("Source", "स्रोत")}</a>'))
    net = str(s.get("net") or "")
    if re.match(r"5G", net) and "5G" in row["n"]:
        pass  # the name says it
    elif re.match(r"5G", net):
        out.append(("net", t(f"Is the {name} 5G or 4G?", f"{name} 5G है या 4G?"), t("It is a 5G phone, and it works on 4G too. To use 5G you also need a 5G plan and coverage where you live.", "यह 5G फ़ोन है और 4G पर भी चलता है। 5G के लिए प्लान और आपके इलाके में 5G नेटवर्क भी चाहिए।")))
    elif net.startswith("4G"):
        out.append(("net", t(f"Is the {name} 5G or 4G?", f"{name} 5G है या 4G?"), t("4G only. It cannot use a 5G network, even with a 5G SIM.", "सिर्फ़ 4G। 5G SIM लगाने पर भी इसमें 5G नहीं चलेगा।")))
    state, watts = box.get(row["u"], ("", ""))
    if state in ("yes", "no"):
        page = ("/hi" if hi else "") + "/guides/charger-in-box/"
        more = f' <a href="{page}">{t("See the source and other phones", "स्रोत और बाकी फ़ोन देखें")}</a>'
        out.append(("charger", t(f"Does the {name} have a charger in the box?", f"{name} के डिब्बे में चार्जर मिलता है?"),
                    (t(f"Yes{f', {watts} W' if watts else ''}, on the listing we checked.", f"हाँ{f', {watts} W का' if watts else ''}, हमारी देखी लिस्टिंग के मुताबिक।") if state == "yes" else t("No. Add the price of a charger if you do not have one.", "नहीं। चार्जर नहीं है तो उसका दाम भी जोड़ लें।")) + more))
    chip, level = chip_name(s.get("chip")), tier(s.get("chip"))
    if chip and level:
        chip = escape(chip)
        said = {1: ("Only for light games. The {c} is an entry-level chip, so expect low settings in BGMI.", "सिर्फ़ हल्के गेम के लिए। {c} शुरुआती चिप है, BGMI में सेटिंग कम रखनी होगी।"),
                2: ("Fine for casual play. The {c} is a budget chip; keep heavy games on low or medium settings.", "थोड़ा-बहुत खेलने के लिए ठीक है। {c} बजट चिप है; भारी गेम में सेटिंग कम या मीडियम रखें।"),
                3: ("Good for most games. The {c} is a mid-range chip; very heavy games may need medium settings.", "ज़्यादातर गेम के लिए अच्छा है। {c} मिड-रेंज चिप है; बहुत भारी गेम में मीडियम सेटिंग रखनी पड़ सकती है।"),
                4: ("Yes. The {c} is one of the stronger chips and suits heavy games.", "हाँ। {c} तेज़ चिप है और भारी गेम के लिए ठीक है।"),
                5: ("Yes. The {c} is a top-class chip from its maker, enough for heavy games.", "हाँ। {c} अपनी कंपनी की सबसे ऊँची श्रेणी की चिप है, भारी गेम के लिए काफ़ी।")}[int(level)][int(hi)].format(c=chip)
        out.append(("game", t(f"Is the {name} good for gaming and BGMI?", f"{name} गेमिंग और BGMI के लिए कैसा है?"), said + t(" This is our reading of the chip, not a test.", " यह चिप देखकर हमारी राय है, टेस्ट नहीं।")))
    if isinstance(s.get("mah"), (int, float)):
        mah = int(s["mah"])
        web, game = (hours(mah, *USES[i][1:]).replace(" घंटे", "") for i in (0, 3))
        charge = t(f" It charges at up to {num(s['w'])} W.", f" चार्जिंग {num(s['w'])} W तक है।") if isinstance(s.get("w"), (int, float)) else ""
        out.append(("battery", t(f"How many hours does the {name} battery last?", f"{name} की बैटरी कितने घंटे चलती है?"),
                    t(f"By our estimate for {"an" if str(mah)[0] == "8" else "a"} {mah:,} mAh battery, about {web} hours of nonstop browsing or {game} hours of heavy games. Most people get through a day.{charge}",
                      f"{mah:,} mAh के हिसाब से हमारा अनुमान: लगातार इंटरनेट पर करीब {web} घंटे, भारी गेम में {game} घंटे। आम इस्तेमाल में दिन निकल जाता है।{charge}")
                    + f' <a href="{"/hi" if hi else ""}/seo/battery-mah-vs-real-runtime.html">{t("How we work it out", "हिसाब देखें")}</a>'))
    ip = re.search(r"IP(\d)(\d)", str(s.get("ip") or ""))
    if ip:
        wet = int(ip[2])
        out.append(("water", t(f"Is the {name} waterproof?", f"क्या {name} वॉटरप्रूफ़ है?"),
                    t(f"It is rated {ip[0]}. " + ("That covers a short dip in fresh water, not the sea or a pool." if wet in (7, 8) else "That covers splashes and rain, not dropping it in water." if wet < 7 else "That covers strong water jets; check the maker’s page for a dip.") + " Water damage is usually outside the warranty.",
                      f"इसकी रेटिंग {ip[0]} है। " + ("यानी साफ़ पानी में थोड़ी देर गिरने तक ठीक है, समुद्र या पूल के लिए नहीं।" if wet in (7, 8) else "यानी छींटे और बारिश तक ठीक है, पानी में गिरने के लिए नहीं।" if wet < 7 else "यानी तेज़ धार झेल सकता है; डुबाने के लिए कंपनी का पेज देखें।") + " पानी से हुई खराबी आम तौर पर वारंटी में नहीं आती।")))
    if isinstance(s.get("sec"), (int, float)):
        years = int(s["sec"])
        end = t(f" Counting from its India announcement, that is until about {int(launch['announced'][:4]) + years}.", f" भारत में घोषणा से गिनें तो करीब {int(launch['announced'][:4]) + years} तक।") if launch else ""
        out.append(("sec", t(f"How long will the {name} get updates?", f"{name} को कितने साल अपडेट मिलेंगे?"), t(f"{years} years of security updates, as the maker promises.{end}", f"कंपनी {years} साल के security update का वादा करती है।{end}")))
    ideas = rivals(row, phones, today)
    if ideas:
        why = {"mah": ("bigger battery", "बड़ी बैटरी"), "sec": ("longer updates", "लंबे अपडेट"), "w": ("faster charging", "तेज़ चार्जिंग"), "chip": ("stronger chip for games", "गेम के लिए तेज़ चिप")}
        seen, bits = set(), []
        for field, p in ideas:
            if p["n"] in seen:
                continue
            seen.add(p["n"])
            value = escape(chip_name(p["s"]["chip"])) if field == "chip" else shown(field, p["s"][field], hi)
            bits.append(f"{why[field][int(hi)]}: {link(p, hi, root)} ({value}, {rupees(p['p'][0])})")
        out.append(("better", t(f"Which phone is better than the {name} at this price?", f"इस दाम में {name} से अच्छा कौन सा फ़ोन है?"),
                    t("It depends on what you need. ", "यह आपकी ज़रूरत पर है। ") + "; ".join(bits[:3]) + t(". Prices are the ones we last saw.", "। दाम वही हैं जो हमने पिछली बार देखे।")))
    return out


def asked(markup: str) -> set[str]:
    heads = " | ".join(re.findall(r"<summary[^>]*>(.*?)</summary>|<h[23][^>]*>([^<]*\?)</h[23]>", markup, re.S) and [a or b for a, b in re.findall(r"<summary[^>]*>(.*?)</summary>|<h[23][^>]*>([^<]*\?)</h[23]>", markup, re.S)])
    return {topic for topic, pattern in ASKED.items() if re.search(pattern, heads, re.I)}


def add(markup: str, row: dict, phones: list[dict], box: dict, launch: dict | None, hi: bool, root: Path, today: date) -> tuple[str, int]:
    from python.answer_first import VERDICT
    from python.iqoo_buyer_pages import short_answer
    route = ("/hi" if hi else "") + row["u"]
    main = markup[markup.find("<main"):]
    known = asked(main)
    items = [(q, a) for topic, q, a in questions(row, phones, box, launch, hi, root, today) if topic not in known]
    # A page with its own reviewed verdict keeps it. The others now open with buy or skip.
    own = VERDICT.search(markup)
    if (own and 'class="cw-answer"' not in markup) or not (own or short_answer(route)):
        line = re.sub(r"<[^>]+>", "", own[1]) if own else verdict(row, phones, hi)
        label = "लें या नहीं?" if hi else "Should you buy it?"
        if 'class="cw-answer"' not in markup:  # nothing under it yet, so say what the phone is
            from python.phone_fact_pages import _summary
            line += " " + escape(_summary(row, hi))
        said = f'<p class="cw-answer cw-verdict"><strong>{label}</strong> {line}</p>'
        for spot in (r'(?=<p class="cw-answer">)', r'(?=<dl class="pc-facts)', r'(?=<nav class="pc-nav)', r"(?<=</h1>)"):
            markup, count = re.subn(spot, lambda _: said, markup, count=1)
            if count:
                break
    if items:
        head = f'{escape(row["n"])}: ' + ("खरीदने से पहले लोग यह पूछते हैं" if hi else "what buyers ask")
        block = f'<section class="cw-faqs" id="buyer-questions"><h2>{head}</h2>' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items) + "</section>"
        start = markup.find('id="pc-overview"')
        at = markup.find('<section class="pc-panel"', start) if start > 0 else -1
        if at < 0:
            found = re.search(r'<section[^>]*id="browse-more"|</main>', markup)
            at = found.start()
        markup = markup[:at] + block + markup[at:]
    return markup.replace("</head>", CSS + "</head>", 1), len(items)


def launches() -> dict:
    rows = json.loads((ROOT / "data/india_product_launch_prices.json").read_text("utf-8"))
    return {r: x for x in rows for r in x["routes"] if r.startswith("/phones/")}


# Pages Google already reads, and the prices each one is about.
BANDS = {"/seo/phones-under-10000.html": (0, 10000), "/answers/5g-mobile-under-20000/": (10000, 20000), "/answers/5g-mobile-under-25000/": (20000, 25000),
         "/answers/5g-mobile-under-30000/": (25000, 30000), "/seo/gaming-phone-buying-guide.html": (30000, 50000), "/compare/": (50000, 10 ** 9)}

# These two pages are not about one budget, so the heading says which phones follow.
MORE = {"/compare/": ("Phones above ₹50,000: buy or skip?", "₹50,000 से ऊपर के फ़ोन: लें या नहीं?"),
        "/seo/gaming-phone-buying-guide.html": ("Phones from ₹30,000 to ₹50,000: buy or skip?", "₹30,000 से ₹50,000 तक के फ़ोन: लें या नहीं?")}


def lead_in(root: Path, phones: list[dict], listed: set[str], today: date) -> int:
    """Links from pages Google opens to phone pages that no such page mentions yet."""
    added, dates = 0, launches()
    recent = sorted((p for p in phones if "#" not in p["u"] and p["u"] in listed and p["u"] in dates and (today - date.fromisoformat(dates[p["u"]]["announced"])).days <= 200),
                    key=lambda p: dates[p["u"]]["announced"], reverse=True)[:12]

    def put(route: str, ident: str, title: str, body: str) -> None:
        nonlocal added
        path = root / route.strip("/")
        path = path / "index.html" if route.endswith("/") else path
        if not path.is_file():
            return
        markup = path.read_text("utf-8")
        if 'http-equiv="refresh"' in markup:
            return
        # On the guides hub the guides come first; twelve launches used to fill its first screen.
        found = None if (route, ident) == ("/guides/", "new-phones") else re.search(r'<section[^>]*id="(?:browse-more|cw-asked)"', markup)
        at = found.start() if found else markup.rindex("</main>")
        box = "container cw-faqs cw-new" if route in ("/", "/hi/") else "cw-faqs cw-new"
        path.write_text((markup[:at] + f'<section class="{box}" id="{ident}"><h2>{title}</h2>{body}</section>' + markup[at:]).replace("</head>", CSS + "</head>", 1), "utf-8")
        added += body.count("<a ")

    for hi in (False, True):
        items = "".join(f"<li>{link(p, hi, root)} · {day(dates[p['u']]['announced'], hi)}. {verdict(priced(p, dates.get(p['u'])), phones, hi)}</li>" for p in recent)
        title = "नए फ़ोन: लें या छोड़ें?" if hi else "New phones: buy or skip?"
        for route in ("/hi/", "/hi/compare/") if hi else ("/answers/", "/guides/"):
            put(route, "new-phones", title, f"<ul>{items}</ul>")
        for route, (low, high) in BANDS.items():
            where = ("/hi" if hi else "") + route
            path = root / where.strip("/")
            path = path / "index.html" if where.endswith("/") else path
            if not path.is_file():
                continue
            main = path.read_text("utf-8")
            chosen = []
            for p in phones:
                url = p["u"]
                if hi and "/hi" + url in listed:
                    url = "/hi" + url
                if "#" in p["u"] or url not in listed or not p.get("p") or not low <= p["p"][0] < high or f'href="{url}' in main:
                    continue
                chosen.append(p)
            chosen.sort(key=lambda p: (dates.get(p["u"], {}).get("announced", ""), p["p"][2]), reverse=True)
            if chosen:
                body = "<p>" + " · ".join(link(p, hi, root) for p in chosen[:24]) + "</p>"
                put(where, "more-phones", (MORE.get(route) or ("More phones at this price: buy or skip?", "इस बजट के और फ़ोन: लें या नहीं?"))[hi], body)
    return added


def publish(root: Path, today: date | None = None) -> dict:
    from python.charger_box_page import collect
    from python.compact_phone_pages import SAME_PHONE
    today = today or date.today()
    phones = json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
    by_route = {p["u"]: p for p in phones}
    rows = phones + [by_route[known] | {"n": name, "u": route} for route, (name, known) in SAME_PHONE.items() if known in by_route and route not in by_route]
    box = {r["phone"]["u"]: (r["state"], r["watts"]) for r in collect(root)}
    dates = launches()
    listed = set(re.findall(r"<loc>https://coupon-world\.in(.*?)</loc>", (root / "sitemap.xml").read_text("utf-8")))
    done = {"pages": 0, "answers": 0}
    for row in rows:
        if "#" in row["u"] or not row.get("s"):
            continue
        for hi in (False, True):
            path = root / (("hi" if hi else "") + row["u"]).strip("/") / "index.html"
            if not path.is_file():
                continue
            markup = path.read_text("utf-8")
            if 'http-equiv="refresh"' in markup or 'id="buyer-questions"' in markup:
                continue
            fresh_page, count = add(markup, priced(row, dates.get(row["u"])), phones, box, dates.get(row["u"]), hi, root, today)
            path.write_text(fresh_page, "utf-8")
            done["pages"] += 1
            done["answers"] += count
    done["links"] = lead_in(root, phones, listed, today)
    return done

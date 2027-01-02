"""Answers to what people type into Google, added to pages Google already indexes.

The questions are 1,222 India search suggestions read on 28 December 2026
(docs/GOOGLE_QUERIES_2026-12-28.md). Google's own guidance is against one thin
page per wording, so each need becomes a section on the page that already owns
the subject. Phone and TV rows come from the recorded specifications and dated
store prices; a row without a fresh price is left out, and an empty table is
never printed.
"""
from __future__ import annotations

import json
import re
from datetime import date
from html import escape, unescape
from pathlib import Path

from python.forum_questions import forum
from python.phone_fact_pages import chip_name, day, num, rupees

MAX_AGE = 30  # days a seen price may be repeated in these tables
CSS = """<style>.cwq{font-feature-settings:"calt" 0;margin:26px 0;color:#142d42;line-height:1.6}.cwq>section{margin:0 0 26px;scroll-margin-top:6rem}.cwq h2{font-size:1.28rem;line-height:1.3;margin:0 0 .5rem;color:#10283f}
.cwq h3{font-size:1.06rem;margin:1.1rem 0 .4rem;color:#10283f}.cwq p{margin:.45rem 0}.cwq a{color:#0b5a8a}.cwq small{color:#465a6d;font-size:.84rem}
.cwq table{width:100%;min-width:0;border-collapse:collapse;table-layout:fixed;background:#fff;font-size:.95rem}.cwq :is(th,td){padding:.55rem .5rem;border:1px solid #d3dfe9;text-align:left;vertical-align:top;white-space:normal;overflow-wrap:anywhere;color:#142d42}
.cwq thead th{background:#eaf1f8}.cwq thead th{width:auto}.cwq thead th:first-child{width:30%}.cwq ul,.cwq ol{padding-left:1.25rem}.cwq li{margin:.3rem 0}
.cwq-wide{overflow-x:auto}.cwq-wide table{min-width:560px}.cwq-wide td{overflow-wrap:normal}
.cwq-ask details{margin:0 0 .5rem;border:1px solid #cbd9e6;border-radius:10px;background:#fff}.cwq-ask summary{padding:.75rem .9rem;font-weight:650;cursor:pointer;color:#10283f}.cwq-ask details p{margin:0;padding:0 .9rem .85rem}
.cwq-nav{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}.cwq-nav a{padding:.5rem .8rem;border:1px solid #b9cbdc;border-radius:999px;background:#fff;text-decoration:none;font-size:.92rem}</style>"""


class Page:
    """One language's view of the recorded facts."""

    def __init__(self, root: Path, hi: bool, today: date):
        self.root, self.hi, self.today = root, hi, today
        known = json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))
        self.phones, self.buds = {p["n"]: p for p in known["phones"]}, {b["n"]: b for b in known["buds"]}
        # A phone may have a cheaper version on file than the one the phone lists show.
        from python.budget_picks import PHONES
        from python.under_30k_picks import checked
        for name, key in PHONES.items():
            phone, row = self.phones.get(name), checked(key)
            if phone and row and phone.get("p") and row[4] >= phone["p"][2] and row[0] < phone["p"][0]:
                self.phones[name] = dict(phone, p=[row[0], row[5], row[4], f"{row[1]} GB RAM / {row[2]} GB"])

    def t(self, en: str, hindi: str) -> str:
        return hindi if self.hi else en

    def fresh(self, phone: dict) -> bool:
        price = phone.get("p")
        return bool(price) and price[1] != "Amazon" and 0 <= (self.today - date.fromisoformat(price[2])).days <= MAX_AGE

    def link(self, item: dict) -> str:
        url = item["u"]
        if self.hi and "#" not in url and (self.root / ("hi" + url) / "index.html").is_file():
            url = "/hi" + url
        return f'<a href="{escape(url, quote=True)}">{escape(item["n"])}</a>'

    def when(self, value: str) -> str:
        number, month, _year = day(value, self.hi).split()
        return f"{number} {month if self.hi else month[:3]}"

    def memory(self, phone: dict) -> str:
        found = re.findall(r"(\d+) ?(GB|TB)", phone["p"][3] or "")
        if len(found) == 2:
            return "/".join(x[0] for x in found) + " GB"
        # Some listings give only the storage; say that much rather than nothing.
        from python.phone_public_price_checks import CATALOGUE_CHECKS
        name = phone["n"].lower()
        size = next((row[2] for key, row in CATALOGUE_CHECKS.items() if row[1] is None and re.sub(r" \d+gb$", "", key.replace("|", " ", 1)) == name), 0)
        return self.t(f"{size} GB storage", f"{size} GB स्टोरेज") if size else ""

    def row(self, phone: dict, extra: str = "") -> str:
        bits = [x for x in (self.memory(phone), extra) if x]
        if phone.get("guide_listing", {}).get("notify"):
            bits.append(self.t("Notify Me only", "सिर्फ़ Notify Me"))
        return f'{self.link(phone)} · {rupees(phone["p"][0])}' + (f' <small>{" · ".join(bits)} · {self.when(phone["p"][2])}</small>' if bits else f' <small>{self.when(phone["p"][2])}</small>')

    def under(self, cap: int, floor: int = 0, test=lambda p: True) -> list[dict]:
        found = [p for p in self.phones.values() if self.fresh(p) and floor <= p["p"][0] < cap and test(p)]
        return sorted(found, key=lambda p: (-p["p"][0], p["n"]))


def table(head, rows) -> str:
    return ("<table><thead><tr>" + "".join(f'<th scope="col">{h}</th>' for h in head) + "</tr></thead><tbody>"
            + "".join(f'<tr><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in rows) + "</tbody></table>")


def section(ident: str, title: str, body: str) -> tuple[str, str, str]:
    return ident, title, body


def out(url: str, words: str) -> str:
    return f'<a href="{escape(url, quote=True)}" rel="nofollow noopener noreferrer">{escape(words)}</a>'


# ---- phones: what each filter means, checked against the recorded sheet
def spec(p, key, default=0):
    value = (p.get("s") or {}).get(key)
    return value if isinstance(value, (int, float)) else default


def text(p, key):
    return str((p.get("s") or {}).get(key) or "")


# Our own grouping of the chips seen under ₹50,000, strongest first; not a benchmark.
CHIPS = ("8s Gen 4", "8500", "8450", "8400", "8350", "7 Gen 4", "7s Gen 4", "7400", "7s Gen 3", "7300", "6 Gen 4", "7200", "6 Gen 3", "1480", "1380")


def chip(p) -> str:
    return re.sub(r"^(?:MediaTek|Samsung) | 5G\b.*$", "", chip_name(text(p, "chip")) or "")


def chip_rank(p) -> int:
    return next((i for i, c in enumerate(CHIPS) if c in text(p, "chip")), 99)


NEEDS = (
    ("8 GB RAM + 256 GB", "8 GB RAM + 256 GB", lambda p: re.match(r"(8|12|16) ?GB RAM / (256|512)", p["p"][3] or "") or re.match(r"(8|12|16)GB/(256|512)", p["p"][3] or ""), lambda p: ""),
    ("7,000 mAh battery or bigger", "7,000 mAh या बड़ी बैटरी", lambda p: spec(p, "mah") >= 7000, lambda p: f'{spec(p, "mah"):,.0f} mAh'),
    ("AMOLED screen", "AMOLED स्क्रीन", lambda p: "AMOLED" in text(p, "panel"), lambda p: ""),
    ("Camera with OIS", "OIS वाला कैमरा", lambda p: text(p, "ois") == "YES", lambda p: f'{spec(p, "main"):.0f} MP' if spec(p, "main") else ""),
    ("Water rating IP68", "पानी से बचाव IP68", lambda p: "IP68" in text(p, "ip"), lambda p: re.sub(r"\s*(?:/|&|,)\s*", ", ", text(p, "ip"))),
    ("45 W charging or faster", "45 W या तेज़ चार्जिंग", lambda p: spec(p, "w") >= 45, lambda p: f'{spec(p, "w"):.0f} W'),
    ("Stronger chip for games", "गेम के लिए तेज़ चिप", lambda p: chip_rank(p) < 99, lambda p: chip(p)),
)


def starts(pg: Page, cap: int, test) -> str:
    """No phone fits: say so, and where the cheapest one with this feature begins."""
    none, above = pg.t("None on our list at this price.", "इस दाम में हमारी सूची में कोई नहीं।"), pg.under(10 ** 7, cap, test)
    return none + (pg.t(" It starts with the ", " सबसे सस्ता: ") + pg.row(above[-1]) if above else "")


def by_need(pg: Page, cap: int, ident="cwq-need", floor=0) -> tuple | None:
    rows = []
    for en, hindi, test, extra in NEEDS:
        found = pg.under(cap, floor, test)
        if "chip" in en:
            found.sort(key=lambda p: (chip_rank(p), p["p"][0]))
        elif "mAh" in en:
            found.sort(key=lambda p: (-spec(p, "mah"), p["p"][0]))
        elif "45 W" in en:
            found.sort(key=lambda p: (-spec(p, "w"), p["p"][0]))
        cell = "<br>".join(pg.row(p, extra(p)) for p in found[:4]) or starts(pg, cap, test)
        rows.append((pg.t(en, hindi), cell))
    if not pg.under(cap):
        return None
    money = rupees(cap)
    if cap <= 10000:
        from python.hindi_under_ten import nearest_5g
        near = "" if pg.hi else nearest_5g(pg.today)  # the Hindi page has its own 5G section
        # nothing here has these features: the useful answer is where each one starts
        return section(ident, pg.t(f"Is there a 7000 mAh, AMOLED or 5G phone under {money}?", f"क्या {money} तक 7000 mAh, AMOLED या IP68 फ़ोन मिलता है?"),
                       pg.t("<p>Not among the phones we could price. This is where each one starts:</p>", "<p>जिन फ़ोन का दाम हमें मिला उनमें नहीं। हर चीज़ इस दाम से शुरू होती है:</p>")
                       + table((pg.t("You want", "क्या चाहिए"), pg.t("Cheapest phone we saw with it", "इसके साथ सबसे सस्ता फ़ोन")),
                               ([("5G", near or pg.row(five[-1]))] if not pg.hi and (five := pg.under(10 ** 7, 0, lambda p: "5G" in p["n"])) else [])
                               + [(pg.t(en, h), pg.row(found[-1])) for en, h, test, _ in NEEDS[:6] if (found := pg.under(10 ** 7, 0, test))]))
    return section(ident, pg.t(f"Phones under {money} with 256 GB, 7000 mAh, AMOLED or IP68", f"{money} तक: 256 GB, 7000 mAh, AMOLED या IP68 वाला कौन सा फ़ोन?"),
                   table((pg.t("You want", "क्या चाहिए"), pg.t("Phones and the price we saw", "फ़ोन और हमारा देखा दाम")), rows)
                   + f'<p><small>{pg.t("RAM/storage and the day we saw the price are beside each phone. The chip order is our own grouping, not a game test.", "हर फ़ोन के साथ RAM/स्टोरेज और दाम देखने की तारीख़ है। चिप का क्रम हमारा अपना है, गेम टेस्ट नहीं।")}</small></p>')


BRANDS = ("vivo", "OPPO", "Samsung", "realme", "Redmi", "POCO", "OnePlus", "Motorola", "iQOO", "Infinix", "Nothing", "Lava", "CMF")


def by_brand(pg: Page, cap: int, only_ois=False, floor=0) -> tuple | None:
    rows, five_g = [], cap >= 20000
    for brand in BRANDS:
        found = [p for p in pg.under(cap, floor or (int(cap * .6) if five_g and not only_ois else 0)) if p["b"] == brand and (not only_ois or text(p, "ois") == "YES")]
        if five_g and not only_ois:
            found = [p for p in found if "5G" in p["n"] + text(p, "net")] or found
        if found:
            rows.append((brand, "<br>".join(pg.row(p, "OIS" if only_ois else "") for p in found[:3])))
    if len(rows) < 2:
        return None
    named, money = ", ".join(r[0] for r in rows[:4]), rupees(cap)
    missing = [b for b in BRANDS[:4] if b not in {r[0] for r in rows}]
    none = pg.t(f'We found no {" or ".join(missing)} phone {"with OIS " if only_ois else ""}and a fresh price in this range.', f'{" और ".join(missing)} का कोई {"OIS वाला " if only_ois else ""}फ़ोन इस दाम में ताज़ा दाम के साथ नहीं मिला।') if missing else ""
    title = (pg.t(f"Camera phones with OIS under {money}, by brand", f"{money} तक OIS कैमरा वाले फ़ोन, कंपनी के हिसाब से") if only_ois else
             pg.t(f"{named}: phones under {money} by brand", f"{money} तक {named} के फ़ोन, कंपनी के हिसाब से"))
    return section("cwq-brand", title, table((pg.t("Brand", "कंपनी"), pg.t("Phones and the price we saw", "फ़ोन और हमारा देखा दाम")), rows)
                   + f'<p><small>{none} {pg.t("Up to three phones a brand, dearest first. Open the phone for its full details and store link.", "हर कंपनी के ज़्यादा से ज़्यादा तीन फ़ोन, महँगा पहले। पूरी जानकारी और दुकान का लिंक फ़ोन के पेज पर है।")}</small></p>')


def budget(cap: int, floor: int = 0):
    def sections(pg):
        if cap == 10000:
            # Keep the same observations as the guide, without changing other pages' rankings.
            from copy import copy
            from python.buyer_tools import guide_phone
            pg = copy(pg)
            pg.phones = {k: guide_phone(p, pg.today, max_age=MAX_AGE) for k, p in pg.phones.items()}
            # A base price below the cap can still fail after a separate mandatory store fee.
            for key, phone in list(pg.phones.items()):
                listing = phone.get("guide_listing")
                if listing and listing["amount"] < cap <= listing["amount"] + (listing["fee"] or 0):
                    del pg.phones[key]
        return by_brand(pg, cap, floor=floor), by_need(pg, cap, floor=floor)
    return sections


def by_budget(pg: Page, ident, title, note, test, order, extra, bands=((0, 15000), (15000, 20000), (20000, 25000), (25000, 30000)), most=3) -> tuple | None:
    rows = []
    for floor, cap in bands:
        found = sorted(pg.under(cap, floor, test), key=order)[:most]
        if found:
            rows.append((pg.t(f"Under {rupees(cap)}", f"{rupees(cap)} तक") if not floor else f"{rupees(floor)}–{rupees(cap)}", "<br>".join(pg.row(p, extra(p)) for p in found)))
    return section(ident, title, table((pg.t("Budget", "बजट"), pg.t("Phones and the price we saw", "फ़ोन और हमारा देखा दाम")), rows) + f"<p><small>{note}</small></p>") if len(rows) > 1 else None


def college(pg):
    from python.budget_picks import COLLEGE
    picked = {name for name, *_ in COLLEGE}  # the page's own picks lead their budget
    ram = lambda p: re.match(r"(8|12|16) ?GB", p["p"][3] or "")
    return (by_budget(pg, "cwq-ram", pg.t("8 GB RAM phones by budget: ₹15,000 to ₹30,000", "8 GB RAM वाले फ़ोन: ₹15,000 से ₹30,000 तक"),
                      pg.t("Physical RAM only. “8 GB + 8 GB” in an advert means 8 GB is real and the rest is borrowed from storage.", "सिर्फ़ असली RAM गिनी है। विज्ञापन में “8 GB + 8 GB” लिखा हो तो असली 8 GB ही है, बाकी स्टोरेज से ली जाती है।"),
                      ram, lambda p: (p["n"] not in picked, p["p"][0]), lambda p: chip(p), bands=((0, 15000), (15000, 20000), (20000, 25000), (25000, 30000)), most=4), forum("college")(pg))


def gaming(pg):
    bands = ((0, 15000), (15000, 20000), (20000, 25000), (25000, 30000), (30000, 40000), (40000, 50000))
    first = by_budget(pg, "cwq-games", pg.t("Gaming phones under ₹15,000, ₹20,000, ₹30,000 and ₹50,000", "₹15,000, ₹20,000, ₹30,000 और ₹50,000 तक के गेमिंग फ़ोन"),
                      pg.t("Strongest chip first in each budget. The order is our own grouping of chips, not a frame-rate test; the tested phones are in the table above.", "हर बजट में तेज़ चिप पहले। यह क्रम हमारा अपना है, गेम टेस्ट नहीं।"),
                      lambda p: chip_rank(p) < 99, lambda p: (chip_rank(p), p["p"][0]), lambda p: chip(p), bands)
    turbo = pg.phones.get("OPPO K13 Turbo 5G", {})
    gone = f' It was sold out on Flipkart on {day(turbo["o"][1], False)}.' if turbo.get("o") else ""
    return first, section("cwq-fan", "Do you need a gaming phone with a fan, triggers or liquid cooling?",
                          "<p>For most people, no. A phone slows down when it gets hot, so cooling helps only in long sessions.</p><ul>"
                          f'<li><strong>Fan inside:</strong> the OPPO K13 Turbo has one. In a BGMI test it ran cooler with the fan on, but used more power. <a href="/answers/gaming-phone-under-30000/">See the numbers</a>.{gone}</li>'
                          "<li><strong>“Liquid” or “vapour” cooling:</strong> this is a sealed plate that spreads heat. It has no moving liquid to refill, and the name alone does not show how well it works.</li>"
                          "<li><strong>Shoulder triggers:</strong> useful if you play shooters with four fingers. Check that your game lets you map them.</li></ul>"
                          "<p>If you also want good photos, pick a phone with OIS on the main camera first and the stronger chip second.</p>")


def video(pg):
    poco = pg.phones.get("POCO X7 Pro 5G", {})
    if "60 fps" not in str((poco.get("x") or {}).get("Rear video")):
        return None
    # realme India, P3 Ultra specs, read 31 Dec 2026: "720P/1080P/4K@60fps".
    if "realme P3 Ultra" not in pg.phones:
        return None
    ultra = pg.link(pg.phones["realme P3 Ultra"])
    return section("cwq-60fps", pg.t("Which phone under ₹30,000 records 4K at 60 fps?", "₹30,000 तक कौन सा फ़ोन 4K 60fps वीडियो बनाता है?"),
                   pg.t(f'<p>The {pg.link(poco)} and the {ultra}. Both makers list rear video up to 4K at 60 fps. Compare the prices on their pages before you choose.</p>'
                        '<p>The CMF Phone 1 stops at 4K 30 fps, and so did the Motorola Edge 60 Fusion and Redmi Note 13 Pro. At 60 fps moving children, sport and traffic look smoother, but files are larger. For family videos in a dim room, 30 fps usually lets in more light.</p>',
                        f'<p>{pg.link(poco)} और {ultra}। दोनों कंपनियाँ पीछे के कैमरे से 4K 60fps तक बताती हैं। लेने से पहले दोनों के पेज पर दाम मिलाएँ।</p>'
                        '<p>CMF Phone 1 में 4K 30fps तक है। Motorola Edge 60 Fusion और Redmi Note 13 Pro में भी इतना ही था। 60fps पर दौड़ते बच्चे और खेल ज़्यादा साफ़ चलते दिखते हैं, पर फ़ाइल बड़ी बनती है। कम रोशनी में 30fps अक्सर बेहतर रहता है, क्योंकि कैमरे को ज़्यादा रोशनी मिलती है।</p>'))


def ois_budget(pg):
    return by_budget(pg, "cwq-ois", pg.t("Camera phones by budget: ₹15,000, ₹20,000, ₹25,000, ₹30,000", "कैमरा फ़ोन: ₹15,000, ₹20,000, ₹25,000 और ₹30,000 में"),
                     pg.t("Only phones whose main camera has OIS on record. OIS steadies your hand; it does not promise good photos on its own.", "सिर्फ़ वे फ़ोन जिनके मुख्य कैमरे में OIS दर्ज है। OIS हाथ का हिलना सँभालता है, अच्छी फ़ोटो की गारंटी नहीं है।"),
                     lambda p: text(p, "ois") == "YES", lambda p: p["p"][0], lambda p: f'{spec(p, "main"):.0f} MP' if spec(p, "main") else "", most=6)


def sony(pg, cap):
    """Only phones whose recorded main camera names the Sony part."""
    rows = []
    for phone in pg.under(cap):
        said = json.dumps({k: phone.get(k) for k in ("s", "x", "le")}, ensure_ascii=False)
        if re.search(r"Sony", said):
            part = re.search(r"Sony (IMX ?\d+|LYT-? ?\d+)", said)
            rows.append((pg.row(phone), "Sony " + part.group(1) if part else pg.t("Sony, part not named", "Sony, नाम नहीं लिखा"),
                         "OIS" if text(phone, "ois") == "YES" else pg.t("No OIS on record", "OIS दर्ज नहीं")))
    return section("cwq-sony", pg.t(f"Which phones under {rupees(cap)} have a Sony camera sensor?", f"{rupees(cap)} तक के किन फ़ोन में Sony कैमरा सेंसर है?"),
                   table((pg.t("Phone and the price we saw", "फ़ोन और हमारा देखा दाम"), pg.t("Main sensor", "मुख्य सेंसर"), "OIS"), rows)
                   + pg.t("<p>These are the ones whose maker or store page names Sony; other phones may use one without saying so. A Sony sensor alone does not make better photos. Software, lens and OIS matter as much, so choose OIS first.</p>",
                          "<p>ये वे फ़ोन हैं जिनके कंपनी या दुकान वाले पेज पर Sony लिखा है; बाकी में भी हो सकता है, बस लिखा नहीं। सिर्फ़ Sony सेंसर से फ़ोटो अच्छी नहीं हो जाती। सॉफ़्टवेयर, लेंस और OIS भी उतने ही ज़रूरी हैं, इसलिए पहले OIS देखें।</p>")) if len(rows) > 1 else None


def camera20(pg):
    return by_brand(pg, 20000, only_ois=True), ois_budget(pg), sony(pg, 20000), video(pg)


def camera30(pg):
    return video(pg), ois_budget(pg), by_brand(pg, 30000, only_ois=True), sony(pg, 30000)


PAIRS = (
    ("Nothing Phone (3a)", "Samsung Galaxy A36 5G", "Take the Nothing for its 2× zoom camera and lower price. Take the Samsung if the phone may get wet: it is rated IP67.",
     "2× ज़ूम कैमरा और कम दाम के लिए Nothing लें। फ़ोन भीग सकता है तो Samsung लें, उसकी रेटिंग IP67 है।"),
    ("Nothing Phone (3a)", "Nothing Phone 4a Pro", "The (3a) is enough for most people. Pay for the 4a Pro only if you want its long-zoom camera and faster chip.",
     "ज़्यादातर लोगों के लिए (3a) काफ़ी है। दूर का ज़ूम और तेज़ चिप चाहिए तभी 4a Pro पर पैसे लगाएँ।"),
    ("Nothing Phone (3a)", "Nothing Phone (3a) Pro", "Same chip, battery and charging. The Pro adds a 3× zoom and a 50 MP selfie camera, so choose it only for photos.",
     "चिप, बैटरी और चार्जिंग एक जैसी है। Pro में 3× ज़ूम और 50 MP सेल्फ़ी कैमरा है, यानी फ़र्क़ सिर्फ़ फ़ोटो का है।"),
    ("POCO X7 Pro 5G", "Nothing Phone (3a)", "Take the POCO for games: its chip is much stronger. Take the Nothing for zoom photos and two more years of security updates.",
     "गेम के लिए POCO लें, उसकी चिप काफ़ी तेज़ है। ज़ूम वाली फ़ोटो और दो साल ज़्यादा अपडेट के लिए Nothing लें।"),
    ("POCO X7 Pro 5G", "POCO X8 Pro", "The X8 Pro is newer and gets six years of security updates against four. The X7 Pro costs far less and is still quick, so most people should buy that.",
     "X8 Pro नया है और उसमें चार की जगह छह साल के security update हैं। X7 Pro काफ़ी सस्ता है और अब भी तेज़ है, इसलिए ज़्यादातर लोग वही लें।"),
    ("POCO X7 Pro 5G", "POCO F7", "The F7 has the bigger battery. If games run well enough on the X7 Pro for you, keep the difference.",
     "F7 की बैटरी बड़ी है। आपके गेम X7 Pro पर ठीक चलते हैं तो बाकी पैसे बचाएँ।"),
    ("POCO X7 Pro 5G", "realme P3 Ultra", "They are close. The POCO has a larger battery and faster charging. Both list the same water ratings.",
     "दोनों पास-पास हैं। POCO में बैटरी बड़ी है और चार्जिंग तेज़ है। पानी से बचाव की रेटिंग दोनों की एक जैसी है।"),
    ("Samsung Galaxy A56 5G", "Samsung Galaxy A57 5G", "The A57 is lighter and rated IP68. It launched at ₹56,999 (8/256 GB). Cameras and battery size are the same on paper, so most people should take the A56.",
     "A57 हल्का है और IP68 रेटिंग वाला है। 8/256 GB का लॉन्च दाम ₹56,999 था। काग़ज़ पर कैमरा और बैटरी एक जैसे हैं, इसलिए ज़्यादातर लोग A56 लें।"),
)


# Rear cameras our sheet lacks, read on in.nothing.tech/products/phone-4a-pro (28 Dec 2026).
LENSES = {"Nothing Phone 4a Pro": ("50 MP + 50 MP 3.5× zoom + ultrawide", "50 MP + 50 MP 3.5× ज़ूम + अल्ट्रावाइड")}


def facing(pg, a, b) -> str:
    price = lambda p: (f'{rupees(p["p"][0])} <small>{pg.memory(p)} · {pg.when(p["p"][2])}</small>' if pg.fresh(p) else pg.t("No fresh price", "ताज़ा दाम नहीं"))
    lens = lambda p: pg.t(*LENSES[p["n"]]) if p["n"] in LENSES else " + ".join(f"{num(spec(p, k))} MP{w}" for k, w in (("main", ""), ("uw", pg.t(" ultrawide", " अल्ट्रावाइड")), ("tele", pg.t(" zoom", " ज़ूम"))) if spec(p, k)) or "–"
    years = lambda p: pg.t(f'{num(spec(p, "sec"))} years', f'{num(spec(p, "sec"))} साल') if spec(p, "sec") else "–"
    rows = [(pg.t("Price seen", "देखा गया दाम"), price), (pg.t("Chip", "चिप"), lambda p: escape(chip(p) or "–")),
            (pg.t("Battery, charging", "बैटरी, चार्जिंग"), lambda p: f'{spec(p, "mah"):,.0f} mAh, {num(spec(p, "w"))} W' if spec(p, "mah") and spec(p, "w") else "–"),
            (pg.t("Rear cameras", "पीछे के कैमरे"), lens), (pg.t("Water rating", "पानी से बचाव"), lambda p: escape(text(p, "ip")) or "–"),
            (pg.t("Security updates", "सिक्योरिटी अपडेट"), years)]
    return table(("", pg.link(a), pg.link(b)), [(label, f(a), f(b)) for label, f in rows])


def compare(pg):
    blocks = []
    for one, two, en, hindi in PAIRS:
        a, b = pg.phones.get(one), pg.phones.get(two)
        if a and b:
            blocks.append(f'<h3>{escape(one)} {pg.t("vs", "या")} {escape(two)}</h3><p>{pg.t(en, hindi)}</p>{facing(pg, a, b)}')
    return (section("cwq-pairs", pg.t("Compare two phones side by side", "दो फ़ोन की खूबियाँ साथ में देखें"),
                    "".join(blocks) + f'<p><small>{pg.t("From makers’ specifications and dated store prices. We have not used these phones ourselves.", "कंपनी की जानकारी और तारीख़ वाले दाम से। हमने ये फ़ोन ख़ुद चलाकर नहीं देखे।")}</small></p>') if blocks else None,)


def a36_size(pg):
    names, rows = ("Samsung Galaxy A36 5G", "Samsung Galaxy A56 5G", "Samsung Galaxy A57 5G"), []
    for name in names:
        p = pg.phones.get(name, {})
        x = p.get("x") or {}
        size, weight = str(x.get("Dimensions") or "").replace(" (H × W × D)", ""), x.get("Weight")
        if size and weight:
            rows.append((pg.link(p), escape(size), escape(weight)))
    if len(rows) < 2:
        return (None,)
    return (section("cwq-size", pg.t("Galaxy A36 vs A56 size and weight, with the A57", "Galaxy A36 और A56 का नाप और वज़न, साथ में A57"),
                    table((pg.t("Phone", "फ़ोन"), pg.t("Height × width × thickness", "ऊँचाई × चौड़ाई × मोटाई"), pg.t("Weight", "वज़न")), rows)
                    + pg.t("<p>In the hand the A36 and A56 feel nearly the same: a few grams and under a millimetre apart. The A57 is the lighter one, and it is rated IP68.</p>",
                           "<p>हाथ में A36 और A56 लगभग एक जैसे लगेंगे: फ़र्क़ कुछ ग्राम और एक मिलीमीटर से कम का है। A57 इनसे हल्का है और उसकी रेटिंग IP68 है।</p>")),)


# ---- TVs
def tv_rows(pg):
    from python.tv_50_live_page import load_50_rows
    from python.tv_dated_prices import tv_dated_prices
    from python.tv_picker import model_route, native_refresh
    seen, found = tv_dated_prices(), []
    for row in load_50_rows():
        price = seen.get(row.get("code"))
        if price and 0 <= (pg.today - date.fromisoformat(price["date"])).days <= MAX_AGE:
            found.append({"n": f'{row["brand"]} {row["code"]}', "u": model_route(row, "hi" if pg.hi else "en"), "p": [price["price"], price["store"], price["date"], ""],
                          "size": int(row["size"]), "hz": native_refresh(row), "panel": {"HVA Panel": "LED", "Direct LED LCD": "LED", "LED LCD": "LED", "4K QLED": "QLED"}.get(row["technology"], row["technology"])})
    return sorted(found, key=lambda r: r["p"][0])


def num_hz(value) -> int:
    found = re.search(r"\d+", str(value or ""))
    return int(found.group()) if found else 0


def tv_cell(pg, r):
    return f'<a href="{escape(r["u"], quote=True)}">{escape(r["n"])}</a> · {rupees(r["p"][0])} <small>{r["size"]}″ · {escape(r["panel"] + " · " if r["panel"] else "")}{pg.when(r["p"][2])}</small>'


def first_price(pg, rows) -> str:
    low = {size: min((r["p"][0] for r in rows if r["size"] == size), default=0) for size in (32, 43, 55)}
    if not all(low.values()):
        return ""
    a, b, c = (rupees(low[s]) for s in (32, 43, 55))
    return pg.t(f"<p>On our list 32 inches starts at {a}, 43 inches at {b} and 55 inches at {c}.</p>", f"<p>हमारी सूची में 32 इंच {a} से, 43 इंच {b} से और 55 इंच {c} से शुरू होता है।</p>")


def tv_budget(pg):
    all_rows, rows = tv_rows(pg), []
    for floor, cap in ((0, 15000), (15000, 20000), (20000, 30000), (30000, 50000), (50000, 100000)):
        found = [r for r in all_rows if floor <= r["p"][0] < cap]
        if found:
            rows.append((pg.t(f"Under {rupees(cap)}", f"{rupees(cap)} तक") if not floor else f"{rupees(floor)}–{rupees(cap)}", "<br>".join(tv_cell(pg, r) for r in found[:5])))
    return section("cwq-tvbudget", pg.t("Best smart TV under ₹15,000, ₹20,000, ₹30,000 and ₹50,000: what you get", "₹15,000, ₹20,000, ₹30,000 और ₹50,000 तक का TV: क्या मिलेगा"),
                   table((pg.t("Budget", "बजट"), pg.t("TVs and the price we saw", "TV और हमारा देखा दाम")), rows)
                   + pg.t('<p>Each row shows the five lowest prices we saw. Want a bigger screen? Prices for <a href="/tvs/75-inch/">75-inch TVs</a> are on their own page.</p>',
                          '<p>हर बजट में सबसे कम दाम वाले पाँच TV हैं। बड़ी स्क्रीन चाहिए तो <a href="/hi/tvs/75-inch/">75 इंच TV के दाम</a> अलग पेज पर हैं।</p>')
                   + first_price(pg, all_rows)) if len(rows) > 2 else None


def tv_ps5(pg):
    # Reliance Digital showed the C6 42-inch as unavailable online on 28 December 2026.
    fast = [r for r in tv_rows(pg) if "42C6" not in r["n"] and (num_hz(r["hz"]) >= 120) and r["size"] >= 42]
    if len(fast) < 2:
        return None
    sony = "https://www.playstation.com/en-in/support/hardware/ps5-4k-resolution-guide/"
    return section("cwq-ps5", pg.t("Which TV is best for PS5?", "PS5 के लिए कौन सा TV लें?"),
                   pg.t(f"<p>Look for a screen that is natively 120 Hz and an HDMI 2.1 port that accepts 4K at 120 Hz. {out(sony, 'Sony’s guide')} shows where to turn it on. On a 60 Hz TV the PS5 still works, only without 120 fps modes.</p>",
                        f"<p>स्क्रीन असल में 120 Hz की हो और HDMI 2.1 पोर्ट 4K 120 Hz ले सके। इसे चालू करने का तरीका {out(sony, 'Sony की गाइड')} में है। 60 Hz TV पर भी PS5 चलता है, बस 120 fps वाला मोड नहीं मिलेगा।</p>")
                   + table((pg.t("Size", "साइज़"), pg.t("120 Hz or faster TVs and the price we saw", "120 Hz या तेज़ TV और हमारा देखा दाम")),
                           [(f"{size}″", "<br>".join(tv_cell(pg, r) for r in fast if r["size"] == size)) for size in sorted({r["size"] for r in fast})])
                   + pg.t("<p>Size: 55 inches suits a sofa about 8 ft away. At a desk, look at a 42-inch OLED; the LG C6 was unavailable online when we looked on 28 December 2026. Check the exact HDMI port on the maker’s page before you buy.</p>",
                          "<p>साइज़: सोफ़े से करीब 8 फ़ुट पर 55 इंच ठीक है। मेज़ के लिए 42 इंच OLED देखें; 28 दिसंबर 2026 को LG C6 ऑनलाइन उपलब्ध नहीं था। लेने से पहले कंपनी के पेज पर सही HDMI पोर्ट देख लें।</p>"))


def size_chart(pg):
    rows = []
    for inch in (32, 40, 42, 43, 48, 50, 55, 65, 75, 85, 98):
        wide, high = inch * 0.8716, inch * 0.4903
        rows.append((f"{inch}″", f"{wide * 2.54:.0f} × {high * 2.54:.0f}", f"{wide:.0f} × {high:.0f}", f"{wide / 12:.1f} × {high / 12:.1f}"))
    return section("cwq-chart", pg.t("TV size chart: width and height in cm, inches and feet", "TV की लंबाई-चौड़ाई: cm, इंच और फ़ुट में"),
                   table((pg.t("TV size", "TV साइज़"), "cm", pg.t("inches", "इंच"), pg.t("feet", "फ़ुट")), rows)
                   + pg.t("<p>Width × height of the picture on a 16:9 screen. The frame adds roughly 1 to 3 cm a side; the stand adds depth. TV sizes are measured corner to corner, so a 55-inch TV is not 55 inches wide.</p>",
                          "<p>यह 16:9 स्क्रीन की चौड़ाई × ऊँचाई है। फ़्रेम हर तरफ़ करीब 1 से 3 cm और बढ़ाता है। TV का साइज़ एक कोने से सामने वाले कोने तक नापा जाता है, इसलिए 55 इंच का TV 55 इंच चौड़ा नहीं होता।</p>"))


def rooms(pg):
    """Room sizes people type, turned into a sofa distance and then a TV size."""
    from python.tv_size_calculator import SIZES, size_for
    relaxed = lambda ft: max([s for s in SIZES if s <= 2 * ft * 12 * 0.23087 / 0.8716] or [32])  # 26 degrees of view, as on the 75-inch page
    ft = pg.t("ft", "फ़ुट")
    rows = []
    for name, sofa in ((pg.t("Bedroom, watching from bed", "बेडरूम, बिस्तर से देखना"), 7), ("10 × 10 " + ft, 8), ("12 × 12 " + ft, 10), (pg.t("12 × 15 or 15 × 15 ft", "12 × 15 या 15 × 15 फ़ुट"), 13), (pg.t("Large hall", "बड़ा हॉल"), 15)):
        small, big = sorted((relaxed(sofa), size_for(sofa)))
        rows.append((name, f"{sofa} {ft}", f"{small}″" if small == big else pg.t(f"{small}″ to {big}″", f"{small}″ से {big}″")))
    return section("cwq-rooms", pg.t("What size TV for a 10×10, 12×12 or 15×15 ft room?", "10×10, 12×12 या 15×15 फ़ुट के कमरे में कितने इंच का TV?"),
                   table((pg.t("Room", "कमरा"), pg.t("Eyes to screen, about", "आँख से स्क्रीन, करीब"), pg.t("TV size", "TV साइज़")), rows)
                   + pg.t("<p>We assume the sofa is against the wall opposite the TV, which leaves about 2 ft less than the room’s length. Measure yours; the distance decides, not the room. Take the smaller size for news, DTH and serials, the bigger one for films, cricket and games.</p>"
                          '<p>Will it fit the wall? See the <a href="/tvs/how-to-choose/#cwq-chart">width and height of every size</a> and <a href="/tvs/how-to-choose/#cwq-wall">how high to mount it</a>.</p>',
                          "<p>हमने माना है कि सोफ़ा TV के सामने वाली दीवार से लगा है, इसलिए दूरी कमरे की लंबाई से करीब 2 फ़ुट कम है। अपनी दूरी नाप लें; साइज़ कमरे से नहीं, दूरी से तय होता है। समाचार, DTH और सीरियल के लिए छोटा साइज़ लें; फ़िल्म, क्रिकेट और गेम के लिए बड़ा।</p>"
                          "<p>भारत में घर के TV ज़्यादातर 32, 43, 50, 55, 65, 75, 85 और 98 इंच में आते हैं। 40, 42 और 48 इंच के मॉडल कम हैं।</p>"))


def panels(pg):
    maker = out("https://www.samsung.com/in/tvs/tv-buying-guide/what-is-qled-oled-and-neo-qled/", pg.t("Samsung India’s explanation", "Samsung India की जानकारी"))
    rows = ((pg.t("LED, “UHD”, “Crystal 4K”", "LED, “UHD”, “Crystal 4K”"), pg.t("Ordinary LED light behind the screen. UHD and 4K only mean the number of pixels", "स्क्रीन के पीछे साधारण LED रोशनी। UHD और 4K सिर्फ़ पिक्सेल की गिनती है"), pg.t("DTH, news, tight budget", "DTH, समाचार, कम बजट")),
            ("QLED", pg.t("LED light plus a quantum-dot layer for richer colour", "LED रोशनी और रंग बेहतर करने वाली quantum dot परत"), pg.t("Bright rooms, colourful films", "रोशनी वाला कमरा, रंगीन फ़िल्में")),
            ("QNED", pg.t("LG’s name for its colour-boosted LED TVs. Some have Mini LED, some do not", "LG का नाम, रंग बेहतर करने वाले LED TV के लिए। कुछ में Mini LED है, कुछ में नहीं"), pg.t("Check the model for “Mini LED”", "मॉडल में “Mini LED” लिखा है या नहीं, देखें")),
            ("Mini LED", pg.t("Thousands of tiny lights that dim in zones, so black looks darker", "हज़ारों छोटी लाइटें जो हिस्सों में मंद होती हैं, इसलिए काला ज़्यादा गहरा"), pg.t("Cricket by day and films at night", "दिन में क्रिकेट, रात में फ़िल्म")),
            ("OLED", pg.t("Every pixel makes its own light and can switch off fully", "हर पिक्सेल अपनी रोशनी देता है और पूरा बंद हो सकता है"), pg.t("Dark rooms, films, PS5", "अँधेरा कमरा, फ़िल्में, PS5")))
    return section("cwq-panels", pg.t("QLED vs OLED vs Mini LED vs QNED vs UHD: which is better?", "QLED, OLED, Mini LED, QNED और UHD: कौन सा बेहतर है?"),
                   pg.t("<p><strong>Short answer:</strong> OLED for a dark room, Mini LED for a bright one, QLED when money is tighter. “4K” and “UHD” are about sharpness, so a TV can be QLED and 4K together.</p>",
                        "<p><strong>सीधा जवाब:</strong> अँधेरे कमरे में OLED, रोशनी वाले कमरे में Mini LED, और कम बजट में QLED। “4K” और “UHD” का मतलब बारीकी है, इसलिए एक ही TV QLED भी हो सकता है और 4K भी।</p>")
                   + table((pg.t("Name on the box", "डिब्बे पर नाम"), pg.t("What it means", "मतलब"), pg.t("Suits", "किसके लिए")), rows) + f"<p><small>{maker}</small></p>")


def fitting(pg):
    croma = out("https://www.croma.com/unboxed/best-stabilisers-for-tvs-in-india", pg.t("Croma’s guide", "Croma की गाइड"))
    rows = [(f"{inch}″", f"{105 - inch * .4903 * 2.54 / 2:.0f} cm") for inch in (43, 55, 65, 75)]
    return section("cwq-wall", pg.t("TV wall mount, height from the floor and stabilizer", "TV दीवार पर कितनी ऊँचाई पर लगाएँ, माउंट और स्टेबलाइज़र"),
                   pg.t("<h3>How high should the TV be?</h3><p>Keep the middle of the screen near your eyes when you sit, about 105 cm from the floor for most sofas. The bottom edge then comes to:</p>",
                        "<h3>TV कितनी ऊँचाई पर लगाएँ?</h3><p>बैठने पर स्क्रीन का बीच आपकी आँखों के पास रहे। ज़्यादातर सोफ़े पर यह फ़र्श से करीब 105 cm होता है। तब नीचे का किनारा यहाँ आएगा:</p>")
                   + table((pg.t("TV size", "TV साइज़"), pg.t("Bottom of the screen above the floor", "फ़र्श से स्क्रीन का निचला किनारा")), rows)
                   + pg.t(f"<p>Our arithmetic. Measure your own seat; in a bedroom, go higher and tilt the TV down.</p><h3>Which wall mount?</h3><p>Match two things on the maker’s page: the VESA hole spacing (for example 200 × 200 mm) and the weight. A fixed mount sits closest to the wall. A swivel one helps if you watch from two places, but needs a strong wall. Ask who drills and what it costs before delivery day.</p>"
                          f"<h3>Does a new TV need a stabilizer?</h3><p>If your voltage is steady, a spike-guard socket is usually enough, because makers list a wide input range; read it on the label at the back. If lights dim or brighten often, buy one made for TVs. The ones in {croma} work from about 90 to 290 V. Match it to your screen size.</p>",
                          f"<p>यह हमारा हिसाब है। अपनी सीट से नाप लें; बेडरूम में थोड़ा ऊपर लगाकर TV नीचे झुकाएँ।</p><h3>कौन सा वॉल माउंट?</h3><p>कंपनी के पेज से दो चीज़ें मिलाएँ: VESA छेदों की दूरी (जैसे 200 × 200 mm) और वज़न। फ़िक्स माउंट दीवार से सटा रहता है। घूमने वाला माउंट दो जगह से देखने में काम आता है, पर दीवार मज़बूत चाहिए। छेद कौन करेगा और कितने पैसे लेगा, यह पहले पूछ लें।</p>"
                          f"<h3>नए TV के साथ स्टेबलाइज़र चाहिए?</h3><p>बिजली ठीक आती है तो spike guard आम तौर पर काफ़ी है, क्योंकि TV चौड़ी वोल्टेज रेंज के लिए बने होते हैं; पीछे के लेबल पर देख लें। बल्ब बार-बार तेज़-मंद होते हैं तो TV वाला स्टेबलाइज़र लें। {croma} वाले करीब 90 से 290 V पर चलते हैं। अपने TV के साइज़ से मिलाएँ।</p>"))


def big_brands(pg):
    if (pg.today - date(2026, 12, 28)).days > MAX_AGE:
        return (None,)
    sam = "https://www.flipkart.com/samsung-vision-ai-189-cm-75-inch-ultra-hd-4k-mini-led-smart-tizen-tv-2026-companion-hdr-pure-spectrum-color-4k-upscaling-booster-knox-security-150-free-channels-dynamic-sound-pack/p/itma455ee5184095"
    sony = "https://www.flipkart.com/sony-bravia-189-cm-75-inch-ultra-hd-4k-led-smart-google-tv/p/itmdf82c6508864e"
    buy = lambda url: f'<a href="{url}" rel="sponsored nofollow noopener noreferrer">Flipkart</a>'
    seen = pg.t("28 Dec 2026", "28 दिसंबर 2026")
    rows = [("Samsung UA75M2EHAULXL", "Mini LED", f"₹97,990 · {buy(sam)} <small>{seen}</small>"), ("Sony KD-75X80J", pg.t("LED, an older series", "LED, पुरानी सीरीज़"), f"₹1,44,991 · {buy(sony)} <small>{seen}</small>")]
    rows += [(f'<a href="{escape(url)}">{name}</a>', kind, f"{price} · Flipkart <small>{seen}</small>") for name, url, kind, price in (
        ("Xiaomi L75MB-APIN", ("/hi" if pg.hi else "") + "/tvs/xiaomi-l75mb-apin/", "QLED", "₹69,999"), ("Xiaomi L75MC-IN", ("/hi" if pg.hi else "") + "/tvs/xiaomi-l75mc-in/", "Mini LED", "₹99,375"))]
    return (section("cwq-75brand", pg.t("75-inch TV price in India: Samsung, Sony and Xiaomi", "75 इंच TV का दाम: Samsung, Sony और Xiaomi"),
                    table((pg.t("TV", "TV"), pg.t("Screen", "स्क्रीन"), pg.t("Price seen", "देखा गया दाम")), rows)
                    + pg.t("<p>We found no 75-inch TV under ₹50,000 from these brands. The cheapest we list was ₹69,999. Prices differ by city only through delivery and installation, so enter your own PIN code before you pay.</p>",
                           "<p>इन कंपनियों का 75 इंच TV हमें ₹50,000 से कम में नहीं मिला। हमारी सूची में सबसे कम दाम ₹69,999 था। पैसे देने से पहले अपना PIN डालकर डिलीवरी और फ़िटिंग का खर्च देख लें।</p>")),)


def forty_two(pg):
    sony = out("https://www.smartprix.com/tvs/sony-bravia-xr-42a90k-42-inch-ultra-hd-4k-ppd1z5ia3axb", "XR-42A90K")
    abroad = out("https://www.samsung.com/au/tvs/oled-tv/s90h-42-inch-4k-smart-tv-qa42s90haexxy/", "S90H")
    return (section("cwq-42brand", pg.t("Is there a 42-inch Samsung or Sony TV, or one under ₹15,000?", "क्या Samsung या Sony का 42 इंच TV मिलता है? और ₹15,000 तक?"),
                    pg.t(f"<ul><li><strong>Samsung:</strong> it sells a 42-inch OLED ({abroad}) in some other countries. We did not find one on Samsung India’s site on 28 December 2026.</li>"
                         f"<li><strong>Sony:</strong> the 42-inch {sony} is an older OLED. Confirm stock and an India warranty before paying.</li>"
                         "<li><strong>Under ₹15,000:</strong> no. Every 42-inch TV on our list is an LG OLED, and the C6 we could price cost over a lakh. At ₹15,000 look at 32 inches; for this size, a <a href=\"/tvs/43-inch/\">43-inch TV</a> is the everyday choice.</li></ul>",
                         f"<ul><li><strong>Samsung:</strong> कुछ दूसरे देशों में 42 इंच OLED ({abroad}) बेचती है। 28 दिसंबर 2026 को Samsung India की साइट पर हमें यह नहीं मिला।</li>"
                         f"<li><strong>Sony:</strong> 42 इंच का {sony} पुराना OLED मॉडल है। पैसे देने से पहले स्टॉक और भारत की वारंटी पक्की करें।</li>"
                         "<li><strong>₹15,000 तक:</strong> नहीं। हमारी सूची के सभी 42 इंच TV LG के OLED हैं, और जिस C6 का दाम मिला वह एक लाख से ऊपर का था। ₹15,000 में 32 इंच देखें; इस साइज़ में रोज़ के लिए <a href=\"/hi/tvs/43-inch/\">43 इंच TV</a> लें।</li></ul>")),)


# ---- chargers and earbuds
def genuine(pg):
    source = out("https://www.samsung.com/ca/support/mobile-devices/galaxy-phone-authentic-charger", "Samsung’s support page")
    t4511 = out("https://www.samsung.com/in/business/mobile-accessories/45w-power-adapter-black-ep-t4511xbegin/", "EP-T4511")
    return (section("cwq-real", "Samsung 25W charger: original or fake? How to check",
                    f"<p>{source} says a real one carries four things. If any is missing, treat it as fake.</p><ol><li>The Samsung logo</li><li>The words “TRAVEL ADAPTER”</li><li>A serial number</li><li>A model code, here EP-T2510</li></ol>"
                    "<p>Then check the seller. Buy from Samsung India, or a listing that names Samsung as the brand and shows the model number, and keep the bill for warranty. A “25W Samsung” charger with no model number at a very low price is the one to avoid.</p>"),
            section("cwq-45w", "Samsung 45W charger or 25W: which one do you need?",
                    table(("", "25 W · EP-T2510", f"45 W · {t4511}"), (("Best for", "Galaxy phones that stop at 25 W", "A36, A56, S25+, S25 Ultra and other 45 W phones"),
                                                                 ("Cable in the box", "No", "Yes, a 5 A USB-C cable"), ("On a 25 W phone", "Full speed", "Same speed, no gain")))
                    + "<p>For 45 W you need both the adapter and a cable marked 5 A; with an ordinary 3 A cable the phone charges slower. For the 25 W adapter any good USB-C to USB-C cable will do.</p>"),
            section("cwq-models", "EP-T2510N or EP-T2510X: which one comes with a cable?",
                    table(("Code on the box", "What you get", "Colours"), (("EP-T2510N", "Adapter only, no cable", f'{out("https://www.samsung.com/in/mobile-accessories/25w-power-adapter-black-ep-t2510nbngin/", "Black")}, {out("https://www.samsung.com/in/mobile-accessories/25w-power-adapter-white-ep-t2510nwngin/", "White")}'),
                                                                        ("EP-T2510X", f'Adapter with a USB-C to USB-C cable. {out("https://www.samsung.com/in/multistore/in_scb/pd.EP-T2510XBNGIN/", "Samsung India packaging contents")}', "Check the listing")))
                    + "<p>Samsung India lists EP-T2510N without a cable and EP-T2510X with a USB-C to USB-C cable. Match the full code on the box to the store listing before paying.</p>"),
            section("cwq-25w-qa", "Samsung 25W charger: common questions",
                    f"<ul><li><strong>How long does a full charge take?</strong> Time varies by model. In GSMArena’s tests on 25 W, the {out('https://www.gsmarena.com/samsung_galaxy_a16_5g-review-2758p3.php', 'Galaxy A16 5G')} took 1 hour 21 minutes and the {out('https://www.gsmarena.com/samsung_galaxy_a35-review-2682p3.php', 'Galaxy A35')} 1 hour 26 minutes.</li>"
                    "<li><strong>Does a cable come in the box?</strong> EP-T2510N has just the adapter and leaflet. EP-T2510X also includes a USB-C to USB-C cable.</li>"
                    f"<li><strong>Will it charge an iPhone?</strong> Yes. {out('https://support.apple.com/en-in/102574', 'Apple')} says a USB-C adapter with USB Power Delivery and at least 18 W fast-charges an iPhone. An iPhone 14 or older needs a USB-C to Lightning cable.</li>"
                    "<li><strong>OnePlus, realme, OPPO or vivo phone?</strong> It will charge, but may not reach the speed the brand advertises. Use the brand’s own charger for that.</li></ul>"))


def apple_20w(pg):
    fast = out("https://support.apple.com/en-in/102574", "Apple")
    forum = out("https://discussions.apple.com/thread/255800617", "answers on Apple’s own forum")
    shop = out("https://www.apple.com/in/shop/product/mhjd3hn/a/20w-usb-c-power-adapter", "Apple India")
    return (section("cwq-real", "Apple 20W charger: original or fake? Can you check the serial number?",
                    f"<p><strong>Not online.</strong> Apple’s coverage page does not verify power adapters, according to {forum}, and a fake can carry a copied number. So a serial number that “fails” there does not prove a fake, and one that looks right proves nothing.</p>"
                    "<ol><li><strong>Reduce counterfeit risk:</strong> Buy from Apple India or confirm the named seller with <a href=\"https://locate.apple.com/in/en/sales\" rel=\"noopener noreferrer\">Apple’s authorised reseller locator</a>.</li>"
                    "<li><strong>Look for the BIS mark</strong> and its R- number on the adapter, and check it in the official <a href=\"https://www.bis.gov.in/bis-apps/?lang=en\" rel=\"noopener noreferrer\">BIS Care app</a>. Check the maker, model and registration status; a copied mark is not proof of authenticity.</li>"
                    "<li><strong>Read the label.</strong> Spelling mistakes, blurred print or a missing 20 W rating are reasons to return it.</li>"
                    "<li><strong>Still unsure?</strong> Take it to an Apple Authorised Service Provider, and stop using it if it gets very hot, buzzes or smells.</li></ol>"),
            section("cwq-cable", "Does the Apple 20W charger come with a cable?",
                    "<p>No, you get only the adapter. Which cable you need depends on the phone:</p>"
                    + table(("Your iPhone", "Cable"), (("iPhone 15 and newer", "USB-C to USB-C. One comes in the phone’s box"), ("iPhone 8 to iPhone 14", "USB-C to Lightning. An old USB-A Lightning cable will not fit this adapter")))),
            section("cwq-20-40", "Apple 20W charger: common questions",
                    f"<ul><li><strong>20 W or 40 W: which one?</strong> For an iPhone 17, 17 Pro or 17 Pro Max, {fast} lists about 20 minutes to 50% with 40 W or more. For the 17e and Air, Apple quotes about 30 minutes to 50% with 20 W or higher. On older models, the required power and time vary; 20 W is reasonable for everyday wired charging.</li>"
                    "<li><strong>What about the iPhone 18 Pro and Duo?</strong> For the fastest quoted wired time, Apple specifies its 40 W Dynamic (60 W max) adapter or comparable 60 W or higher with USB PD 3.2 and AVS. An older 60 W laptop charger may not reach that speed.</li>"
                    "<li><strong>Does it work with an Android phone?</strong> It can charge compatible Android phones over USB-C, but charging speed depends on the phone’s protocol. Do not assume the brand’s fastest mode.</li>"
                    "<li><strong>iPad and AirPods?</strong> Yes to both. A large iPad simply takes longer.</li>"
                    f"<li><strong>What does it cost?</strong> {shop} showed an MRP of ₹2,190 on 31 December 2026. A “new, original” one at a small part of that is a warning sign.</li></ul>"))


def power_bank(pg):
    xiaomi = out("https://www.mi.com/in/product/xiaomi-power-bank-4i-20000mah-33w-sonic-charge/specs/", "Xiaomi India’s specification page")
    return (section("cwq-ports", "Xiaomi Power Bank 4i 20,000 mAh: which port for which device?",
                    table(("Port", "Most it gives", "Use it for"), (("USB-C", "33 W (11 V, 3 A)", "Your main phone"), ("USB-A, each", "22.5 W (10 V, 2.25 A)", "A second phone, or an older cable"), ("Two ports together", "15 W shared (5 V, 3 A)", "Overnight, or earbuds and a watch")))
                    + f"<p><small>From {xiaomi}, read 30 December 2026. Your phone may take less than the port offers.</small></p>"),
            section("cwq-4i-qa", "Xiaomi Power Bank 4i: common questions",
                    "<ul><li><strong>How long does it take to charge fully?</strong> About 6.9 hours on an 18 W (9 V, 2 A) charger and 10.5 hours on a 10 W one, Xiaomi says. It accepts up to 30 W at 12 V / 2.5 A, but Xiaomi has not published a refill time for that mode.</li>"
                    "<li><strong>Is a charger or cable in the box?</strong> Xiaomi says a USB cable is included and the charger is not.</li>"
                    "<li><strong>Can it charge a laptop?</strong> Only if the laptop accepts this bank’s USB-C power mode, up to 30 W at 20 V / 1.5 A. Many laptops need more power or refuse. Confirm the laptop’s own requirements.</li>"
                    "<li><strong>Is there a 67 W version?</strong> This one, model PB2030IN, is 33 W. If a listing says 67 W, it is a different product or a mistake, so match the model code.</li>"
                    "<li><strong>Can it charge a phone while it is being charged?</strong> Xiaomi’s page does not say. Do not count on it.</li>"
                    "<li><strong>Can you leave it in a hot car?</strong> No. Xiaomi’s working range stops at 35 °C.</li></ul>"
                    '<p>Need only one refill a day? A 10,000 mAh bank weighs far less. Not sure what your phone accepts? See <a href="/guides/charger-in-box/">which phones come with a charger, and what they take</a>.</p>'))


def type_c(pg):
    return (section("cwq-typec", "Which Type-C charger should you buy?",
                    table(("Your phone", "Adapter", "Cable"), (("iPhone 15, 16, 17e, Air", '<a href="/accessories/apple-20w-usb-c-adapter/">20 W USB-C PD</a>', "USB-C to USB-C, comes with the phone"),
                                                              ("iPhone 17, 17 Pro, 17 Pro Max", "40 W or more USB-C PD, Apple says", "USB-C to USB-C, comes with the phone"),
                                                              ("iPhone 18 Pro, 18 Pro Max", "60 W USB-C PD 3.2 with AVS, Apple says", "USB-C to USB-C, comes with the phone"),
                                                              ("Galaxy that takes 25 W", '<a href="/accessories/samsung-ep-t2510-25w/">25 W PD with PPS</a>', "USB-C to USB-C, 3 A"),
                                                              ("Galaxy A36, A56, S25 Ultra", "45 W PD with PPS", "USB-C to USB-C, 5 A"),
                                                              ("Galaxy S26 Ultra", "60 W PD with PPS", "USB-C to USB-C, 5 A"),
                                                              ("Google Pixel", "45 W PD", "USB-C to USB-C, comes with the phone"),
                                                              ("OnePlus, OPPO, realme, vivo, Xiaomi", "The one from the box, or the same brand", "The brand’s own cable")))
                    + "<p><strong>Does it matter which charger you use?</strong> Any good USB-C PD charger will charge a USB-C phone safely, because the phone decides how much power to take. The wrong one is only slower. A bigger number does no harm and no good beyond your phone’s own limit.</p>"
                      "<p>A phone with a 5,000 mAh battery does not need a set wattage: look up what the phone accepts. <a href=\"/guides/charger-in-box/\">See which phones come with a charger</a>.</p>"),)


def in_box(pg):
    nothing = out("https://support.nothing.tech/hc/en-us/articles/43193532938513-What-s-included-in-the-box-for-Phone-4a", "Nothing")
    rows = ((pg.t("iPhone 15, 16, 17 and 18", "iPhone 15, 16, 17 और 18"), pg.t("No. A USB-C cable only", "नहीं। सिर्फ़ USB-C केबल")),
            ("Galaxy S25, S26 Ultra", pg.t("No. Samsung India says the travel adapter is not included", "नहीं। Samsung India के मुताबिक travel adapter साथ नहीं आता")),
            ("Galaxy A36, A56", pg.t("No", "नहीं")),
            ("Nothing Phone (4a)", pg.t(f"No. {nothing} lists a cable, a case and a SIM tool", f"नहीं। {nothing} ने केबल, कवर और SIM पिन लिखा है")),
            (pg.t("OnePlus, realme, Redmi, vivo, OPPO", "OnePlus, realme, Redmi, vivo, OPPO"), pg.t("Every phone of theirs in the lists on this page has one", "इस पेज की सूची में इनके हर फ़ोन के साथ है")))
    return (section("cwq-box", pg.t("Does the iPhone 18, Galaxy S25 or Nothing 4a come with a charger?", "iPhone 18, Galaxy S25 या Nothing 4a के साथ चार्जर मिलता है?"),
                    "<ul>" + "".join(f"<li><strong>{name}:</strong> {answer}</li>" for name, answer in rows) + "</ul>"),)


EB_PRICES = {"EB01": "OnePlus Nord Buds 3r", "EB05": "OnePlus Nord Buds 4", "EB06": "OnePlus Nord Buds 4 Pro", "EB12": "OnePlus Buds Pro 3"}


def bud_prices(pg):
    data = json.loads((Path(__file__).resolve().parents[1] / "data/earbud_flipkart_price_rechecks.json").read_text("utf-8"))
    recent = lambda seen: 0 <= (pg.today - date.fromisoformat(seen)).days <= MAX_AGE
    found = {EB_PRICES[k]: (v["price_inr"], v["checked_on"], "Flipkart") for k, v in data.items() if k in EB_PRICES and recent(v["checked_on"])}
    from python.tv_earbuds_workbook_pages import display_name, load_catalogue
    for item in load_catalogue()["records"]:  # a dated Croma price where Flipkart has none
        croma = item["retailers"].get("croma", {}) if item["category"] == "accessories" else {}
        if croma.get("price_inr") and recent(croma["checked_at"][:10]):
            found.setdefault(display_name(item), (round(croma["price_inr"]), croma["checked_at"][:10], "Croma"))
    return found


def launch_prices() -> dict:
    """What each pair cost when it reached India, for models with no recent store price on file."""
    from python.tv_earbuds_workbook_pages import display_name, load_catalogue
    data = json.loads((Path(__file__).resolve().parents[1] / "data/earbud_launch_prices.json").read_text("utf-8"))
    return {display_name(x): data[x["id"]] for x in load_catalogue()["records"] if x["id"] in data}


def bud_price_cell(name: str, prices: dict, launch: dict, pg) -> str:
    if name in prices:
        amount, seen, store = prices[name]
        return f"{rupees(amount)} <small>{store}, {pg.when(seen)}</small>"
    if name in launch:
        row = launch[name]
        return f'{rupees(row["inr"])} <small>{out(row["source"], row["kind"])}, {date.fromisoformat(row["when"] + "-01"):%b %Y}</small>'
    return "–"


def price_in_table(root: Path, pg) -> int:
    """A price beside every pair in the all-model table; each says whether it was seen in a store or is the launch price."""
    path = root / "accessories/earbuds-20/index.html"
    markup, prices, launch, done = path.read_text("utf-8"), bud_prices(pg), launch_prices(), 0
    start = markup.index('<table class="cw-earbud-table">')
    end = markup.index("</table>", start)

    def row(match: re.Match) -> str:
        nonlocal done
        cell = bud_price_cell(unescape(match[2]), prices, launch, pg)
        done += cell != "–"
        return f"{match[1]}{match[2]}</a></th><td>{cell}</td>"

    grid = re.sub(r'(<tr><th scope="row"><a href="#eb\d\d">)(.*?)</a></th>', row, markup[start:end])
    grid = grid.replace('<th scope="col">Model</th>', '<th scope="col">Model</th><th scope="col">Price</th>', 1)
    # realme's India page gives no ANC or IP figure for this pair, so the launch reports are named as the source.
    blank = r'(<a href="#eb08">.*?</a></th><td>.*?</td>)<td>—</td>((?:<td>—</td>){3})<td>—</td>'
    grid, filled = re.subn(blank, r"\1<td>Active ANC · up to 55 dB*</td>\2<td>IP55*</td>", grid, count=1)
    note = ""
    if filled:
        note = ('<p class="cw-launch-note"><small>* From launch reports by ' + out(launch["realme Buds Air 8"]["source"], "Digit") + " and "
                + out("https://gadgets.beebom.com/news/realme-buds-air-8-launched-in-india-key-specs-price-availability", "Beebom") + ", not realme’s India page.</small></p>")
    after = markup.index("</div>", end) + len("</div>")
    path.write_text(markup[:start] + grid + markup[end:after] + note + markup[after:], "utf-8")
    return done


def bud_table(pg, names, first=()):
    prices, launch, rows = bud_prices(pg), launch_prices(), list(first)
    for name in names:
        b = pg.buds.get(name)
        if not b:
            continue
        s = b["s"]
        price = bud_price_cell(name, prices, launch, pg)
        anc = s.get("Claimed ANC depth") or ("No" if "No" in s.get("Noise cancelling (ANC)", "") else "Yes")
        life = f'{s["Earbuds alone, ANC on"]} on' if s.get("Earbuds alone, ANC on") else (s.get("Playback (AAC, 50% volume)", "–").split(" buds")[0].replace("Up to ", "") if "buds only" in s.get("Playback (AAC, 50% volume)", "") else "–")
        rows.append((pg.link(b), price, escape(anc), escape(life), escape(s.get("IP rating", "–").split(" (")[0])))
    return ('<div class="cwq-wide" tabindex="0" role="region" aria-label="Earbuds compared, scroll sideways">' + table(("Earbuds", "Price", "Noise cancelling", "One charge, ANC", "Water"), rows) + "</div>")


def buds_pro(pg):
    names = ("OnePlus Buds Pro 3", "OnePlus Buds 4 (E513A)", "OnePlus Nord Buds 4 Pro", "realme Buds Air 8 Pro", "Apple AirPods 4 with ANC", "Sony WF-1000XM6")
    return (section("cwq-vs", "OnePlus Buds Pro 3 vs Buds 4, Nord Buds 4 Pro, AirPods 4 and Sony XM6",
                    "<ul><li><strong>Buds 4 or Nord Buds 4 Pro:</strong> on one charge with noise cancelling, the maker rates both for as long or longer. The Pro 3 adds wireless charging and a voice-pickup sensor for calls. If you do not need those, compare less expensive options.</li>"
                    "<li><strong>AirPods 4 with ANC:</strong> the better match for an iPhone. They play for a shorter time on one charge.</li>"
                    "<li><strong>Sony WF-1000XM6:</strong> rated longest here with noise cancelling on, and it supports LDAC.</li></ul>" + bud_table(pg, names)
                    + "<p><small>Makers’ figures, not our tests. Peak ANC dB is not an overall noise-isolation score: the frequency, fit and test method matter. A dash means the maker’s page does not say.</small></p>"),
            section("cwq-worth", "Are the OnePlus Buds Pro 3 worth buying?",
                    "<p>Consider them if you want wireless charging and the voice sensor for calls. iPhone users can still use ordinary Bluetooth audio and ANC, but not LHDC Hi-Res. If battery life is your priority, a cheaper pair matches or exceeds the maker’s AAC/ANC figures. Do not buy them for Hi-Res alone.</p>"
                    + ("<p><strong>Compare two stores before you pay.</strong> Croma listed the Midnight Opus pair at ₹7,864 on 21 December 2026; Flipkart had it at ₹12,999 on 28 December. We could not confirm Croma’s delivery, so check your PIN code there first.</p>" if (pg.today - date(2026, 12, 21)).days <= MAX_AGE else "")))


def buds_three(pg):
    prices = bud_prices(pg)
    cost = f' It was {rupees(prices["OnePlus Nord Buds 3r"][0])} on Flipkart on {day(prices["OnePlus Nord Buds 3r"][1], False)}.' if "OnePlus Nord Buds 3r" in prices else ""
    from python.unread_answers_design import SEEN
    _what, last, stock, _url, when = SEEN["/accessories/oneplus-buds-3/"]
    three = f'{rupees(last)} <small>Flipkart, {pg.when(when)}</small>' if stock else f'Sold out <small>last {rupees(last)}, Flipkart, {pg.when(when)}</small>'
    maker = out("https://www.oneplus.in/oneplus-buds-3/specs", "OnePlus")
    gsma = out("https://m.gsmarena.com/oneplus_buds_3_review-amp-61480.php", "GSMArena")
    arena = out("https://www.fonearena.com/blog/415846/oneplus-buds-3-review-feature-packed-anc-earbuds.html", "FoneArena")
    maker_product = out("https://www.oneplus.in/oneplus-buds-3", "India product note")
    return (section("cwq-buds3", "OnePlus Buds 3, Nord Buds 3r or Buds 4?",
                    f"<ul><li><strong>Nord Buds 3r</strong> is a different, cheaper model. It has no active noise cancelling, only noise reduction for calls. It is rated IP55.{cost}</li>"
                    "<li><strong>Buds 3</strong> adds real noise cancelling, up to 49 dB claimed.</li><li><strong>Buds 4</strong> is the newer one, with up to 55 dB claimed.</li></ul>"
                    + bud_table(pg, ("OnePlus Nord Buds 3r", "OnePlus Nord Buds 4", "OnePlus Buds 4 (E513A)", "OnePlus Buds Pro 3"),
                                [("<strong>OnePlus Buds 3</strong> (this page)", three, "49 dB", "6.5 h on", "IP55")])),
            section("cwq-buds3-qa", "Calls, two devices, gaming, water: quick answers",
                    f"<ul><li><strong>How is the mic on calls?</strong> {maker} lists three microphones in each earbud. {gsma} found voices clear, though not the most natural.</li>"
                    f"<li><strong>Can it connect to two devices?</strong> Yes, two at once, for example a phone and a laptop. LHDC quality drops while both are connected, {gsma} notes.</li>"
                    f"<li><strong>Is there a gaming mode?</strong> OnePlus’s {maker_product} limits its 94 ms claim to select OnePlus phones using Pro Gaming mode; {arena} discusses that condition too. Other phones and games have no guaranteed figure. Try your own game before relying on it.</li>"
                    "<li><strong>Is the OnePlus Buds 3 waterproof?</strong> No. IP55 covers sweat, rain and dust on the earbuds. Do not swim or shower with them, and keep the case dry.</li>"
                    "<li><strong>Does it have wireless charging?</strong> No, only USB-C.</li><li><strong>Does it have noise cancelling?</strong> Yes.</li>"
                    "<li><strong>Is it worth buying now?</strong> Only well below its ₹5,499 launch price. The newer Nord Buds 4 and Buds 4 advertise higher peak ANC figures; those are not proof of better real-world isolation.</li></ul>"))


def earbuds(pg):
    prices = bud_prices(pg)
    launch = launch_prices()
    cost = {n: p[0] for n, p in prices.items()} | {n: r["inr"] for n, r in launch.items() if n not in prices}
    bands = ((0, 2000), (2000, 5000), (5000, 10000), (10000, 0))
    rows = []
    for floor, cap in bands:
        found = [f"{pg.link(pg.buds[n])} · {bud_price_cell(n, prices, launch, pg)}" for n, p in sorted(cost.items(), key=lambda x: x[1]) if n in pg.buds and floor <= p and (not cap or p < cap)]
        if found:
            rows.append((f"Under {rupees(cap)}" if not floor else f"{rupees(floor)}–{rupees(cap)}" if cap else f"Above {rupees(floor)}", "<br>".join(found)))
    first = section("cwq-budget", "Best earbuds under ₹2,000, ₹5,000, ₹10,000 and above",
                    table(("Budget", "Earbuds and price"), rows) + "<p>A price with a shop name was seen there on that date. “Launch” prices are what the pair cost when it reached India, so today’s price may differ.</p>"
                    "<p><strong>Noise cancelling under ₹2,000:</strong> the CMF Buds Neo launched at ₹1,999 with it, up to 35 dB claimed. The Nord Buds 3r and Noise ALT Buds(S) reduce noise only on calls.</p>") if len(rows) > 1 else None
    return first, section("cwq-use", "Earbuds for calls, gym, iPhone, sleep and swimming",
                          table(("Use", "What to look for"), (("Calls", "Three microphones per side, or a bone sensor as on the OnePlus Buds Pro 3. Make a test call from a noisy road"),
                                                             ("Gym and running", "IP54 or IP55, and a snug tip. Rinse nothing; wipe sweat off before closing the case"),
                                                             ("iPhone", "AAC support is enough. LHDC and LDAC do nothing on an iPhone"),
                                                             ("Small ears", "Buy a pair with three or four tip sizes and a return window"),
                                                             ("Sleeping", "Earbuds stick out and press on a side-sleeper’s ear. Keep the volume low and use a timer"),
                                                             ("Swimming", "None of the 20 here. IP55 and IPX4 are for sweat and splashes, and Bluetooth barely works under water")))
                          + "<p><strong>Battery draining fast?</strong> Turn off noise cancelling and high-quality audio (LHDC or LDAC) first, clean the metal contacts, and check that both buds charge in the case.</p>")


# ---- everyday questions
def battery_help(pg):
    from python.unread_answers import LAB
    drain = out("https://www.samsung.com/in/support/mobile-devices/what-to-do-when-your-samsung-galaxy-device-battery-drains-faster/", "Samsung India")
    swell = out("https://support.google.com/pixelphone/answer/15738128?hl=en-as", "Google")
    spell = lambda hours: hours.replace(" h", " घंटे").replace(" min", " मिनट") if pg.hi else hours
    rows = [(f"{mah:,} mAh", escape(name), out(url, spell(hours))) for name, (mah, hours, url) in sorted(LAB.items(), key=lambda x: (x[1][0], x[0])) if name in
            {"realme P3", "vivo T4x 5G", "Redmi 15 5G", "realme P4x", "OnePlus N6 5G", "realme P4R 5G", "realme P4s 5G", "vivo T5 Pro 5G"}]
    steps = pg.t(("Turn off Wi-Fi, Bluetooth and location when you do not need them.", "Open Settings → Battery and see which app uses the most. Remove it if you can live without it.",
                  "Stop rarely used apps from running in the background. On a Samsung: Settings → Battery → Background usage limits.", "Turn on power saving and lower the brightness.", "Restart the phone and look for a software update."),
                 ("काम न हो तो Wi-Fi, Bluetooth और लोकेशन बंद करें।", "Settings → Battery में देखें कौन सा ऐप सबसे ज़्यादा बैटरी खा रहा है। ज़रूरी न हो तो हटा दें।",
                  "कम इस्तेमाल वाले ऐप को पीछे चलने से रोकें। Samsung में: Settings → Battery → Background usage limits।", "Power saving चालू करें और स्क्रीन की रोशनी कम रखें।", "फ़ोन रीस्टार्ट करें और सॉफ़्टवेयर अपडेट देखें।"))
    care = pg.t(("Do not charge it. Set it aside.", "Do not press the screen or cover back into place.", "Do not open the phone or pierce the battery.", "Have it replaced at the maker’s service centre, and do not put the old battery in household rubbish."),
                ("फ़ोन चार्ज पर न लगाएँ। उसे अलग रख दें।", "स्क्रीन या कवर दबाकर बंद करने की कोशिश न करें।", "फ़ोन ख़ुद न खोलें और बैटरी में छेद न करें।", "अपनी कंपनी के सर्विस सेंटर में बदलवाएँ। पुरानी बैटरी घर के कूड़े में न डालें।"))
    items = lambda texts: "".join(f"<li>{x}</li>" for x in texts)
    return (section("cwq-drain", pg.t("Is your phone’s battery draining fast? Do these 5 things", "मोबाइल की बैटरी जल्दी ख़त्म होती है? ये 5 काम करें"),
                    f"<ol>{items(steps)}</ol>"
                    + pg.t(f"<p>The first four follow {drain}’s advice. On a Samsung, the Samsung Members app → Support → Phone diagnostics shows the battery’s health.</p><p><strong>When to visit a service centre:</strong> the phone switches off by itself, will not charge properly, or still dies in half a day after all this.</p>",
                           f"<p>पहले चार कदम {drain} की सलाह पर टिके हैं। Samsung फ़ोन में बैटरी की सेहत Samsung Members ऐप → Support → Phone diagnostics में दिखती है।</p><p><strong>सर्विस सेंटर कब जाएँ?</strong> फ़ोन अपने आप बंद हो, ठीक से चार्ज न हो, या ये सब करने के बाद भी आधे दिन में ख़त्म हो जाए।</p>")),
            forum("battery")(pg),
            section("cwq-hours", pg.t("How long do 6000, 7000 and 8000 mAh batteries last?", "6000, 7000 और 8000 mAh बैटरी कितने घंटे चलती है?"),
                    pg.t("<p>One lab, one test: 91mobiles ran each phone from 100% to 20%. A bigger battery did not always last longer.</p>", "<p>एक ही लैब, एक ही टेस्ट: 91mobiles ने 100% से 20% तक चलाया। देखें कि बड़ी बैटरी हर बार ज़्यादा नहीं चली।</p>")
                    + table((pg.t("Battery", "बैटरी"), pg.t("Phone", "फ़ोन"), pg.t("Ran for", "टेस्ट में चला")), rows)
                    + pg.t("<p><strong>10,000 mAh:</strong> such phones exist, but we found no result for one in this test, so we give no hours.</p>", "<p><strong>10,000 mAh:</strong> ऐसे फ़ोन आ गए हैं, पर इस टेस्ट में हमें उनका नतीजा नहीं मिला, इसलिए घंटे नहीं लिखते।</p>")),
            section("cwq-swell", pg.t("Why does a phone battery swell, and what should you do?", "मोबाइल की बैटरी क्यों फूलती है और फूल जाए तो क्या करें?"),
                    pg.t("<p>Batteries weaken with age. Heat, charging habits and heavy use speed that up. A screen or back cover that starts to lift can mean a swollen battery.</p>", "<p>बैटरी समय के साथ कमज़ोर होती है। ज़्यादा गर्मी, चार्जिंग की आदत और बहुत इस्तेमाल इसे तेज़ कर देते हैं। स्क्रीन या पीछे का कवर उठने लगे तो यह बैटरी फूलने का निशान हो सकता है।</p>")
                    + f"<ul>{items(care)}</ul>" + pg.t(f"<p><small>Source: {swell}’s battery help. To prevent it, keep the phone out of the sun and hot cars.</small></p>", f"<p><small>स्रोत: {swell} की बैटरी वाली मदद। बचाव के लिए फ़ोन को धूप और गर्म कार में न छोड़ें।</small></p>")))


def which_phone(pg):
    link = lambda url, words: f'<a href="{url}">{words}</a>'
    rows = (("Camera", link("/answers/camera-sabse-acha-under-30k/", "Under ₹30,000") + " · " + link("/answers/camera-mast-hona-chahiye-20k-tak/", "₹20,000") + " · " + link("/answers/best-camera-phone-under-40000/", "₹40,000"), "OIS, then zoom"),
            ("Gaming, BGMI", link("/answers/gaming-phone-under-30000/", "Under ₹30,000") + " · " + link("/seo/gaming-phone-buying-guide.html", "every budget"), "The chip, then cooling"),
            ("Battery life", link("/answers/7000mah-battery-phone-under-30000/", "Under ₹30,000") + " · " + link("/answers/6000mah-battery-phone-under-20000/", "₹20,000"), "Tested hours, not mAh"),
            ("Video, vlogging", link("/answers/camera-sabse-acha-under-30k/", "4K 60 fps under ₹30,000"), "4K at 60 fps and OIS"),
            ("Long use, security", link("/answers/phone-with-long-updates-under-40000/", "Under ₹40,000"), "Years of security updates"),
            ("College", link("/answers/25000-tak-8gb-ram-mobile-college-use/", "Under ₹25,000"), "8 GB RAM and battery"),
            ("Water and dust", link("/answers/paani-se-bachne-wala-phone-under-30000/", "Under ₹30,000"), "IP68 for a dip, IP64 for splashes"),
            ("Parents", link("/answers/simple-phone-with-good-battery-for-parents/", "Simple phones"), "Big text, loud speaker, long updates"))
    return (section("cwq-which", "Which phone is best for camera, gaming, battery or long use?", table(("You want", "Our picks", "Check first"), rows)),)


def best_hindi(pg):
    """The plainest question of all, answered with one phone for each budget."""
    picks = ((10000, "Samsung Galaxy F05", "कॉल, WhatsApp और UPI", "/hi/seo/phones-under-10000.html"), (10000, "Lava Bold N2 Lite", "कॉल, WhatsApp और UPI", "/hi/seo/phones-under-10000.html"),
             (15000, "Samsung Galaxy F16 5G", "5G और छह साल के अपडेट", "/hi/answers/5g-mobile-under-20000/"), (15000, "POCO M7 Pro 5G", "AMOLED स्क्रीन और OIS कैमरा", "/hi/answers/5g-mobile-under-20000/"),
             (20000, "realme P3", "AMOLED स्क्रीन और 6000 mAh बैटरी", "/hi/answers/5g-mobile-under-20000/"), (25000, "Nothing Phone (3a)", "कैमरा, स्क्रीन और अपडेट, तीनों ठीक", "/hi/answers/5g-mobile-under-25000/"),
             (30000, "Samsung Galaxy A36 5G", "पानी से बचाव और लंबे अपडेट", "/hi/answers/5g-mobile-under-30000/"))
    from python.main_pages import first_in_stock
    rows = [(f"{rupees(cap)} तक", pg.row(phone), f'{why}। <a href="{url}">और फ़ोन देखें</a>') for cap, phone, (why, url) in first_in_stock(pg, picks)]
    return section("cwq-best", "सबसे अच्छा मोबाइल कौन सा है? अपने बजट से देखें",
                   "<p>एक फ़ोन सबके लिए सबसे अच्छा नहीं होता। पहले बजट तय करें, फिर वह बात जो आपके लिए सबसे ज़रूरी है। हम हर बजट में यह लेते:</p>" + table(("बजट", "फ़ोन", "क्यों"), rows)
                   + '<p><strong>गेम खेलते हैं?</strong> <a href="/hi/answers/gaming-phone-under-30000/">गेमिंग फ़ोन</a> देखें। <strong>फ़ोटो ज़रूरी है?</strong> <a href="/hi/answers/camera-sabse-acha-under-30k/">कैमरा फ़ोन</a> देखें।</p>') if len(rows) > 2 else None


def buying(pg):
    return (section("cwq-where", "Should you buy a phone online or from a shop?",
                    table(("", "Amazon or Flipkart", "Shop near you"), (("Price", "Often lower in a sale, plus bank offers", "Ask them to match it; many will come close"),
                                                                       ("Trying it", "You see it only after delivery", "Hold it, take photos, check the screen"),
                                                                       ("If it is faulty", "Read the return rule first. Phones are often replaced, not refunded", "Go back to the same person with the bill")))
                    + "<p>Online, check the seller’s name and film the unboxing. In a shop, open the box there and match the IMEI on the phone, the box and the bill. A no-cost EMI is fine if the total equals the cash price; if a discount disappears when you choose EMI, that is the real cost.</p>"),
            section("cwq-new", "New phone launches: wait or buy now?",
                    '<p>See <a href="/phones/upcoming-india/">phones expected in India with their dates</a>. Wait only if a phone you want has a confirmed date within a few weeks. Otherwise read <a href="/guides/phone-price-now-or-wait/">what prices have been doing since launch</a>.</p>'))


ROUTES = {
    "/seo/phones-under-10000.html": budget(10000), "/answers/5g-mobile-under-20000/": budget(20000), "/answers/5g-mobile-under-25000/": budget(25000, 18000), "/answers/5g-mobile-under-30000/": budget(30000),
    "/answers/25000-tak-8gb-ram-mobile-college-use/": college, "/answers/camera-mast-hona-chahiye-20k-tak/": camera20, "/answers/camera-sabse-acha-under-30k/": camera30,
    "/answers/galaxy-a36-vs-galaxy-a56/": a36_size, "/compare/": compare, "/tvs/": lambda pg: (tv_budget(pg), tv_ps5(pg)), "/tvs/42-inch/": forty_two, "/tvs/75-inch/": big_brands,
    "/guides/charger-in-box/": lambda pg: (forum("charger")(pg), *in_box(pg)), "/tvs/tv-size-calculator/": lambda pg: (rooms(pg), forum("tv")(pg)),
    "/seo/battery-mah-vs-real-runtime.html": battery_help,
}
ENGLISH = {"/seo/gaming-phone-buying-guide.html": gaming, "/tvs/how-to-choose/": lambda pg: (panels(pg), size_chart(pg), fitting(pg)), "/accessories/samsung-ep-t2510-25w/": genuine, "/accessories/apple-20w-usb-c-adapter/": apple_20w, "/accessories/xiaomi-power-bank-4i-20000-33w/": power_bank, "/accessories/": type_c,
           "/accessories/earbuds-20/": earbuds, "/accessories/earbuds-20/eb12/": buds_pro, "/accessories/oneplus-buds-3/": buds_three, "/answers/": which_phone, "/guides/": buying}
HINDI = {"/hi/tvs/tv-size-calculator/": lambda pg: (rooms(pg), forum("tv")(pg), size_chart(pg), panels(pg), fitting(pg)),
         "/hi/compare/": lambda pg: (best_hindi(pg), *compare(pg))}
# The first of these a page has is its own answer; the new sections follow it.
AFTER = ("top-picks", "phone-fit", "fit", "answer-first", "answer-quick", "tv-desk", "tv-42-desk", "tv-angle")


COLLEGE_PAGE = "/answers/25000-tak-8gb-ram-mobile-college-use/"
COLLEGE_LINK = (COLLEGE_PAGE, "For college: 4 phones with 8 GB RAM under ₹25,000", "कॉलेज के लिए: ₹25,000 तक के 4 फ़ोन, 8 GB RAM के साथ")
SIZE_LINKS = (("/tvs/42-inch/", "42-inch TVs", "42 इंच TV"), ("/tvs/43-inch/", "43-inch TVs", "43 इंच TV"), ("/tvs/55-inch/", "55-inch TVs", "55 इंच TV"),
              ("/tvs/65-inch/", "65-inch TVs", "65 इंच TV"), ("/tvs/75-inch/", "75-inch TVs", "75 इंच TV"))
ROOM = ("/tvs/tv-size-calculator/", "Work out the TV size for your room", "अपने कमरे के लिए TV का साइज़ निकालें")
CHARGER = ("/guides/charger-in-box/", "Which phones come with a charger?", "किस फ़ोन के डिब्बे में चार्जर मिलता है?")
BATTERY = ("/seo/battery-mah-vs-real-runtime.html", "How long does a 5000 mAh battery last?", "5000 mAh बैटरी कितने घंटे चलती है?")
# Where a reader of one page would want the other next. Both languages, only pages that exist.
NEXT = {
    **{r: (COLLEGE_LINK,) for r in ("/phones/nothing-phone-3a/", "/phones/vivo-t4x-5g/", "/phones/poco-x7-pro/", "/phones/realme-p3/",
                                  "/seo/physical-ram-vs-virtual-ram.html", "/seo/128gb-vs-256gb-phone-storage.html")},
    COLLEGE_PAGE: (CHARGER, BATTERY), "/guides/charger-in-box/": (BATTERY,), "/seo/battery-mah-vs-real-runtime.html": (CHARGER,),
    "/tvs/tv-size-calculator/": SIZE_LINKS, "/tvs/42-inch/": (ROOM,), "/tvs/75-inch/": (ROOM,),
    # The main pages lead to the four we want read most, where the subject is the same.
    **{f"/answers/5g-mobile-under-{cap}/": (COLLEGE_LINK, CHARGER, BATTERY) for cap in (20000, 25000, 30000)},
    "/answers/camera-sabse-acha-under-30k/": (COLLEGE_LINK, CHARGER), "/answers/camera-mast-hona-chahiye-20k-tak/": (COLLEGE_LINK, CHARGER),
    "/answers/galaxy-a36-vs-galaxy-a56/": (CHARGER, BATTERY), "/seo/phones-under-10000.html": (CHARGER, BATTERY), "/seo/gaming-phone-buying-guide.html": (CHARGER, BATTERY),
    "/compare/": (CHARGER, BATTERY), "/accessories/": (CHARGER, BATTERY), "/accessories/samsung-ep-t2510-25w/": (CHARGER, BATTERY),
    "/answers/": (CHARGER, BATTERY), "/guides/": (COLLEGE_LINK, CHARGER, BATTERY, ROOM), "/": (ROOM,),
}


def file_of(root: Path, route: str) -> Path:
    return root / route.strip("/") / "index.html" if route.endswith("/") else root / route.strip("/")


def link_next(root: Path) -> int:
    done = 0
    for route, links in NEXT.items():
        for hi in (False, True):
            prefix, path = "/hi" if hi else "", file_of(root, ("/hi" if hi else "") + route)
            if not path.is_file():
                continue
            markup = path.read_text("utf-8")
            main = markup[max(markup.find("<main"), 0):]
            found = [f'<a href="{prefix + u}">{escape(hindi if hi else en)}</a>' for u, en, hindi in links
                     if file_of(root, prefix + u).is_file() and f'href="{prefix + u}"' not in main]  # once is enough
            if not found:
                continue
            block = f'<div class="cwq cwq-next"><p><strong>{"आगे देखें" if hi else "See next"}:</strong> {" · ".join(found)}</p></div>'
            if 'http-equiv="refresh"' in markup:
                continue
            ends = [section_end(markup, i) for i in AFTER]
            more = re.search(r'<[a-z]+\b[^>]*id="browse-more"', markup)
            at = next((e for e in ends if e > 0), more.start() if more else markup.rindex("</main>"))
            if '<div class="cwq">' in markup:  # after the new answers, not between them and the picks
                at = max(at, section_end(markup, re.findall(r'<section id="(cwq-[a-z0-9-]+)"', markup)[-1]) + len("</div>"))
            markup = markup[:at] + block + markup[at:]
            path.write_text(markup if ".cwq{" in markup else markup.replace("</head>", CSS + "</head>", 1), "utf-8")
            done += 1
    # Use the same downward rounding and size list as the actual default calculator.
    from python.tv_size_calculator import size_for
    for hi in (False, True):
        path = file_of(root, ("/hi" if hi else "") + "/tvs/tv-size-calculator/")
        if path.is_file():
            examples = [6, 7, 8, 10]
            short = ("<strong>रोज़ के लिए शुरुआती साइज़</strong> • " + ", ".join(
                f"{ft} फ़ुट पर {size_for(ft)} इंच" for ft in examples) + "। फ़िल्मों के लिए जगह हो तो एक साइज़ बड़ा भी मिलाएँ।" if hi else
                "<strong>Everyday starting points</strong> • " + ", ".join(
                f"{size_for(ft)} inches at {ft} ft" for ft in examples) + ". For films, compare the next size if it fits.")
            markup = path.read_text("utf-8")
            path.write_text(markup.replace("</h1>", f'</h1><p class="tv-short-answer">{short}</p>', 1), "utf-8")
    return done


def section_end(markup: str, ident: str) -> int:
    start = re.search(rf'<section\b[^>]*\bid="{ident}"', markup)
    if not start:
        return -1
    depth = 0
    for tag in re.finditer(r"<(/?)section\b", markup[start.start():]):
        depth += -1 if tag.group(1) else 1
        if not depth:
            return markup.index(">", start.start() + tag.start()) + 1
    return -1


def place(markup: str) -> int:
    for ident in AFTER:
        if (at := section_end(markup, ident)) > 0:
            return at
    for mark in (r'<section[^>]*id="cw-asked"', r"<h2[^>]*>(?:Common questions|आम सवाल)", r'<section[^>]*id="browse-more"', r"</article>", r"</main>"):
        if found := re.search(mark, markup):
            return found.start()
    raise ValueError("no place for the answers")


def publish(root: Path, today: date | None = None) -> dict:
    today, done = today or date.today(), {}
    views = {hi: Page(root, hi, today) for hi in (False, True)}
    work = [(r, f, False) for r, f in {**ROUTES, **ENGLISH}.items()] + [("/hi" + r, f, True) for r, f in ROUTES.items() if "/hi" + r not in HINDI] + [(r, f, True) for r, f in HINDI.items()]
    for route, build, hi in work:
        path = root / route.strip("/")
        path = path / "index.html" if route.endswith("/") else path
        if not path.is_file():
            continue
        blocks = [b for b in build(views[hi]) if b]
        if not blocks:
            continue
        markup = path.read_text("utf-8")
        nav = "".join(f'<a href="#{i}">{escape(t)}</a>' for i, t, _ in blocks) if len(blocks) > 1 else ""
        body = "".join(f'<section id="{i}"><h2>{escape(t)}</h2>{b}</section>' for i, t, b in blocks)
        label = "इस पेज के और जवाब" if hi else "More answers on this page"
        block = f'<div class="cwq">{f"<nav class=cwq-nav aria-label={chr(34)}{label}{chr(34)}>{nav}</nav>" if nav else ""}{body}</div>'
        # The charger table is what most visitors to the accessories hub came for.
        at = markup.index("</section>", markup.index("</h1>")) + len("</section>") if route == "/accessories/" else place(markup)
        markup = markup[:at] + block + markup[at:]
        path.write_text(markup.replace("</head>", CSS + "</head>", 1), "utf-8")
        done[route] = len(blocks)
    done["earbuds priced"] = price_in_table(root, views[False])
    link_next(root)
    from python.college_page import publish as publish_college_page
    publish_college_page(root, views)
    return done

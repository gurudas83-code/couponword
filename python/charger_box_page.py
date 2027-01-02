"""One page that answers "does this phone come with a charger?" for India.

The answers were already on file, one phone at a time, each with the page it
was read on. Shoppers ask the question before they pick a phone, so this puts
them in one list, in English and Hindi, and links it from every phone in it.

A phone is listed only when a recorded box list names a charger, or leaves it
out. Anything else stays off the list; silence is never read as a "no".

reserve() writes the empty page early, so the menu, sitemap and link checks
treat it like any other page. fill() runs last, when prices are final.
"""
from __future__ import annotations

import html
import json
import re
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

from python.buyer_tools import PACKS, anchor, box_panel, adapter_example, guide_phone, manual_listing, history
from python.phone_box_protection import DATA, PRIORITY_BOXES, STANDALONE
from python.phone_fact_pages import CSS, NS, SITE, _cards, _shell, day, host, num, rupees
from python.phone_list_facts import _key

ROUTE = "/guides/charger-in-box/"
ADAPTERS = Path(__file__).resolve().parents[1] / "data/box_adapter_watts.json"
esc = lambda v: html.escape(str(v), quote=True)
CHARGER = re.compile(r"\b(?:adapter|adaptor|charger)\b", re.I)
NOT_WALL = re.compile(r"data-transfer|quick switch|wireless|magsafe", re.I)
BANDS = ((0, 15000), (15000, 20000), (20000, 30000), (30000, 10 ** 9))
TAG = "guru07cc-21"
# What to buy for a phone sold without one: page of ours if any, and a store search.
STYLE = ("<style>.pf .pf-table.pf-table{min-width:0;width:100%;table-layout:fixed}.pf .pf-table :is(th,td){white-space:normal;overflow-wrap:break-word}"
         ".pf .pf-table a{display:inline-block;padding:4px 0}.cb-src{display:block!important;font-size:.86rem;font-weight:400}"
         "#cb-find{display:block;width:100%;max-width:26rem;min-height:46px;margin-top:.35rem;padding:.6rem .8rem;border:1px solid #8aa1b5;border-radius:10px;font:inherit}"
         "@media(max-width:600px){.pf .pf-table{font-size:.9rem}.pf .pf-table small{font-size:.8rem}.pf .pf-table :is(th,td){padding:8px 5px}}</style>")
BUY = {"Apple": ("20 W USB-C", "/accessories/apple-20w-usb-c-adapter/", "Apple+20W+USB-C+power+adapter"),
       "Samsung": ("45 W USB-C (PD PPS)", "", "Samsung+45W+charger"),
       "Google": ("45 W USB-C (PD)", "", "Google+45W+USB-C+charger")}

NOTHING_FIRST = "https://www.croma.com/unboxed/cmf-phone-2-pro-will-be-the-first-phone-from-nothing-to-arrive-with-a-charger-in-the-box"
NOTHING_BOX = {"Nothing Phone (3a)": "https://support.nothing.tech/hc/en-us/articles/33045835567377-What-s-included-in-the-box-for-Phone-3a"}
APPLE_FAST = "https://support.apple.com/en-in/102574"


def iphone_need(name: str, hi: bool) -> str:
    """Apple's own fast-charge requirement where 20 W is not enough for it."""
    if re.search(r"iPhone 18 Pro|iPhone Duo", name):
        need = "60 W USB-C (PD 3.2, AVS); 20 W पर भी चार्ज होगा, पर धीमा" if hi else "60 W USB-C (PD 3.2 with AVS) for the fastest charge; 20 W works, slower"
    elif re.search(r"iPhone 17(?!e)", name):
        need = "40 W या ज़्यादा USB-C (PD); 20 W पर भी चार्ज होगा, पर धीमा" if hi else "40 W or more USB-C (PD) for the fastest charge; 20 W works, slower"
    else:
        return ""
    return f'{need}<br><a href="{APPLE_FAST}">Apple</a>'


def _file(root: Path, route: str) -> Path:
    return root / route.strip("/") / "index.html"


def answer(included: list[str], excluded: list[str]) -> tuple[str, str]:
    """("yes", watts) | ("no", "") | ("unlisted", "")"""
    for item in included:
        if CHARGER.search(item) and not NOT_WALL.search(item):
            watts = re.search(r"(\d+)\s?W\b", item)
            return "yes", watts.group(1) if watts else ""
    if any(CHARGER.search(i) and not re.search(r"wireless", i, re.I) for i in excluded):
        return "no", ""
    return "unlisted", ""


# The dated India listing applies to this variant only. Keep the non-Lite N2
# separate from the 3/64 Lite and the 5G edition. No adapter wattage inferred.
INDIA_PACKS = {
    "Infinix Hot 50 5G": ("4/128 GB · Sleek Black · X6720", ["Adaptor", "USB Type-C cable"],
        "https://www.flipkart.com/infinix-hot-50-5g-sleek-black-128-gb/p/itm61d8bc127842c?pid=MOBH45GFYZV4QKF7",
        "Adapter and USB-C cable listed. Adapter wattage unspecified. This is the 4 GB pack.",
        "अडैप्टर और USB-C केबल दर्ज हैं। अडैप्टर की क्षमता नहीं लिखी है। यह 4 GB वाला पैक है।"),
    "Samsung Galaxy F16 5G": ("4/128 GB · Bling Black", ["Data Cable (C to C)"],
        "https://www.flipkart.com/samsung-galaxy-f16-5g-bling-black-128-gb/p/itm98473f83de0f1?pid=MOBH9ASGZWYBDPUD",
        "USB-C to USB-C cable listed. Confirm the wall adapter with the seller.",
        "USB-C से USB-C केबल दर्ज है। अडैप्टर का ज़िक्र नहीं है। विक्रेता से पूछें।"),
    "Lava Yuva 5G": ("4/128 GB · Mystic Green", ["Charger", "USB cable"],
        "https://www.flipkart.com/lava-yuva-5g-mystic-green-128-gb/p/itmb4e1b9f316328",
        "Charger and USB cable listed. The pack list does not specify the adapter rating.",
        "चार्जर और USB केबल दर्ज हैं। बॉक्स सूची में अडैप्टर के वॉट नहीं लिखे हैं।"),
    "Lava Bold N2": ("4/64 GB · Indus Black", ["Travel Adapter", "Data Cable"],
        "https://www.flipkart.com/hi/lava-bold-n2-indus-black-64-gb/p/itm525af7ffb8e2c",
        "Travel adapter and data cable listed. Check the Lite and 5G packs separately.",
        "ट्रैवल अडैप्टर और डेटा केबल दर्ज हैं। Lite और 5G के पैक अलग जाँचें।"),
}


# Manufacturer India pack lists checked 31 Dec 2026. These are pack examples,
# never a price source. Only explicit bundled adapter ratings belong here.
# (RAM/storage GB, model code where supplied, source, adapter watts)
OEM_PACKS = {
    "OPPO A5 5G": ("8/128", "CPH2751", "https://www.oppo.com/in/smartphones/series-a/a5-5g/specs/", ""),
    "OPPO A6x 5G": ("4/64", "CPH2823", "https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/", ""),
    "OPPO K13 5G": ("8/128", "CPH2729", "https://www.oppo.com/in/smartphones/series-k/k13-5g/specs/", ""),
    "OPPO K14x 5G": ("4/64", "CPH2871", "https://www.oppo.com/in/smartphones/series-k/k14x-5g/specs/", ""),
    "vivo T4x 5G": ("8/128", "", "https://www.vivo.com/in/products/param/t4x-5g", ""),
    "vivo V40 Pro": ("8/256", "", "https://www.vivo.com/in/products/param/v40-pro", ""),
    "vivo V60": ("8/256", "", "https://www.vivo.com/in/products/param/v60", ""),
    "vivo V70 Elite": ("8/256", "", "https://www.vivo.com/in/products/param/v70-elite", ""),
    "vivo X200 FE": ("12/256", "", "https://www.vivo.com/in/products/param/x200-fe", ""),
    "vivo X200 Pro": ("16/512", "", "https://www.vivo.com/in/products/param/x200-pro", ""),
    "realme GT 6": ("16/512", "", "https://www.realme.com/in/realme-gt-6/specs", "120"),
    "realme GT 6T": ("8/128", "", "https://www.realme.com/in/realme-gt-6t/specs", "120"),
    "realme GT 7 Pro": ("12/256", "", "https://www.realme.com/in/realme-gt-7-pro/specs", "120"),
}


def oem_pack(phone):
    pack = OEM_PACKS.get(phone["n"])
    if not pack:
        return None
    # A later quote for a different memory option must not inherit this evidence.
    for quote, index in ((phone.get("p"), 3), (phone.get("o"), 2)):
        if quote:
            variant = quote[index] if len(quote) > index else ""
            match = re.fullmatch(r"(\d+)\s*GB(?:\s*RAM)?\s*[/+]\s*(\d+)\s*GB", variant or "", re.I)
            if not match or "/".join(match.groups()) != pack[0]:
                return None
    return pack


def collect(root: Path) -> list[dict]:
    """One row per phone that has a page and a recorded box list."""
    phones = json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
    by_key = {_key(p["n"]): p for p in phones if "#" not in p["u"]}
    by_url = {p["u"]: p for p in by_key.values()}
    packs: dict[str, tuple] = {}

    def add(phone, included, excluded, source):
        if phone and phone["u"] not in packs and str(source).startswith("https://"):
            state, watts = answer(included, excluded)
            packs[phone["u"]] = (phone, state, watts, source)

    for phone in phones:
        if phone["n"] in INDIA_PACKS:
            _, items, url, *_ = INDIA_PACKS[phone["n"]]
            add(phone, items, [], url)
        if phone["n"] in PACKS:
            state, source, *_ = PACKS[phone["n"]]
            if phone["n"] == "Lava Bold N2 Lite" and phone.get("p") and len(phone["p"]) > 3 and not phone["p"][3].startswith("3 GB RAM / 64 GB"):
                continue
            packs[phone["u"]] = phone, state, "", source

    # Nothing's own box lists show a C-C cable and stay silent on an adapter; silence
    # alone is not a "no". Croma reports Nothing India's CEO saying the CMF Phone 2 Pro
    # was the first phone from Nothing with a charger in the box, and these two are older.
    for name in ("Nothing Phone (3a)", "Nothing Phone (3a) Pro"):
        add(by_key.get(_key(name)), ["Nothing Cable (c-c)"], ["Charger"], NOTHING_BOX.get(name, NOTHING_FIRST))

    for route, note in PRIORITY_BOXES.items():
        add(by_url.get(route), [i[0] for i in note["included"]], [], note["source"])
    exact = {key: route for route, (key, *_rest) in STANDALONE.items()}
    notes = json.loads(DATA.read_text("utf-8"))
    # Apple India gives the same box contents across iPhone 16e capacities.
    # Do not infer a match from name prefixes (e.g. Pro vs Pro Max).
    if notes.get("apple|iphone 16e 256gb") == notes.get("apple|iphone 16e iphone se 4") and "apple|iphone 16e 256gb" in notes:
        notes.setdefault("apple|iphone 16e", notes["apple|iphone 16e 256gb"])
    for key, note in notes.items():
        phone = by_url.get(exact.get(key, "")) or by_key.get(_key(key.split("|")[-1] if key.startswith("exact|") else key.replace("|", " ")))
        add(phone, [i[0] for i in note.get("included", [])], [i[0] for i in note.get("excluded", [])], note.get("source"))
    for key, card in _cards(root).items():
        item = card["rows"].get("in_box")
        if item:
            text = str(item["value"])
            add(by_key.get(key), [] if re.search(r"no charger|not included|sold separately", text, re.I) else [text],
                [text] if re.search(r"no charger|not included|sold separately", text, re.I) else [], item.get("source_url") or item.get("source"))
    # Keep existing evidence first, including explicit exclusions.
    for phone in by_key.values():
        pack = oem_pack(phone)
        if pack:
            _, _, url, rating = pack
            add(phone, [f"{rating} W charger" if rating else "Charger", "USB cable"], [], url)
    rows = [{"phone": p, "state": s, "watts": w, "source": u} for p, s, w, u in packs.values()]
    opened = json.loads(ADAPTERS.read_text("utf-8"))["phones"]
    for row in rows:
        found = opened.get(row["phone"]["n"])
        if found and row["state"] == "yes" and not row["watts"]:
            row.update(watts=str(found["watts"]), watts_source=found["source"])
    return sorted(rows, key=lambda r: ((r["phone"].get("p") or [10 ** 9])[0], r["phone"]["n"]))


def _text(count: str, hi: bool) -> tuple[str, str]:
    if hi:
        return (f"किस फ़ोन के डिब्बे में चार्जर मिलता है? {count}फ़ोन की लिस्ट",
                f"भारत में बिकने वाले {count}फ़ोन: किसके डिब्बे में चार्जर आता है, कितने वॉट का, और किसके साथ अलग से खरीदना पड़ेगा।")
    return (f"Which phones come with a charger in India? {count}phones checked",
            f"{count}phones sold in India: which have a charger in the box, how many watts it is, and which need one bought separately.")


def reserve(root: Path) -> None:
    ET.register_namespace("", NS)
    tree = ET.parse(root / "sitemap.xml")
    for hi in (False, True):
        here, other = ("/hi" + ROUTE, ROUTE) if hi else (ROUTE, "/hi" + ROUTE)
        title, description = _text("", hi)
        markup = _shell(hi, here, other, title, description, f"<h1>{esc(title)}</h1><!--cb:body-->", date.today().isoformat(), "Phone box contents in India", [])
        markup = markup.replace(',"additionalType":"https://schema.org/ProductModel"', "")
        _file(root, here).parent.mkdir(parents=True, exist_ok=True)
        _file(root, here).write_text(markup, "utf-8")
        node = ET.SubElement(tree.getroot(), f"{{{NS}}}url")
        ET.SubElement(node, f"{{{NS}}}loc").text = SITE + here
    tree.write(root / "sitemap.xml", encoding="utf-8", xml_declaration=True)


def _link(root: Path, phone: dict, hi: bool) -> str:
    url = "/hi" + phone["u"] if hi and _file(root, "/hi" + phone["u"]).is_file() else phone["u"]
    return f'<a href="{url}">{esc(phone["n"])}</a>'


def short_day(value: str, hi: bool) -> str:
    """"28 Dec 2026": the full month name made every row three lines taller on a phone."""
    number, month, year = day(value, hi).split()
    return f"{number} {month if hi else month[:3]} {year}"


def _sold_out_date(phone, series, today):
    """Reuse a dated sold-out check only for this exact India pack and retailer URL."""
    original = phone["o"][1]
    pack = INDIA_PACKS.get(phone["n"])
    if not pack or len(phone["o"]) < 3:
        return original
    size, colour, *_ = pack[0].split(" · ")
    if size.replace("/", " GB + ") != phone["o"][2]:
        return original
    label = f'{phone["n"]} · {size} · {colour}'
    for row in series:
        if (row["topic"], row["store"], row["item"], row["url"]) != ("5G", "Flipkart", label, pack[2]):
            continue
        last = max((d for d in row["seen"] if original <= d <= today.isoformat()), default=None)
        if last and row.get("availability", {}).get(last) == "sold_out":
            return last
    return original


def _price(phone: dict, hi: bool, series=()) -> str:
    if phone.get("o"):
        gone = short_day(_sold_out_date(phone, series, date.today()), hi)
        return f'स्टॉक ख़त्म<br><small>{gone}</small>' if hi else f'Sold out<br><small>{gone}</small>'
    if phone.get("p") and not 0 <= (date.today()-date.fromisoformat(phone["p"][2])).days <= 7:
        return "दाम फिर जाँचें" if hi else "Recheck price"
    return f'{rupees(phone["p"][0])}<br><small>{short_day(phone["p"][2], hi)}</small>' if phone.get("p") else "–"


def _table(head: list[str], rows: list[list[str]], label: str) -> str:
    body = "".join(f'<tr><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in rows)
    return (f'<div class="pf-scroll" tabindex="0" role="region" aria-label="{esc(label)}"><table class="pf-table"><thead><tr>'
            + "".join(f'<th scope="col">{h}</th>' for h in head) + f"</tr></thead><tbody>{body}</tbody></table></div>")


def _body(root: Path, rows: list[dict], hi: bool, phones=None) -> str:
    t = (lambda en, hin: hin) if hi else (lambda en, hin: en)
    rows = [dict(r, phone=guide_phone(r["phone"])) for r in rows]
    yes = [r for r in rows if r["state"] == "yes"]
    no = [r for r in rows if r["state"] == "no"]
    unclear = [r for r in rows if r["state"] == "unlisted"]
    from scripts.guide_daily import local_phones
    pins = local_phones(hi)
    history_file = Path(__file__).resolve().parents[1] / "data/guide_price_history.json"
    series = json.loads(history_file.read_text("utf-8"))["series"]
    notices = {}
    for name in PACKS:
        listing = manual_listing(name)
        if name in pins or not listing or not listing["notify"]:
            continue
        phone = next((r["phone"] for r in rows if r["phone"]["n"] == name), None)
        if phone and phone.get("p"):
            price = phone["p"]
            if (len(price) < 4 or price[1] != "Flipkart" or price[2] > listing["date"]
                    or price[3] != listing["capacity"]):
                continue
        notices[name] = (t("Notify Me only", "सिर्फ़ Notify Me") + '<br><small>Flipkart · '
                         + esc(listing["variant"]) + ' · ' + short_day(listing["date"], hi) + '</small>')

    def price_cell(phone):
        if phone["n"] in notices:
            return notices[phone["n"]]
        return pins[phone["n"]][1] if phone["n"] in pins else _price(phone, hi, series)

    def oem_label(r):
        pack = OEM_PACKS.get(r["phone"]["n"])
        if pack and pack[2] == r["source"]:
            return f'{pack[0]} GB' + (f' · {pack[1]}' if pack[1] else "")
        return ""

    def model(r):
        phone = r["phone"]
        price = phone.get("p")
        age = (date.today() - date.fromisoformat(price[2])).days if price else None
        amount = price[0] if price and not phone.get("o") and 0 <= age <= 7 else ""
        local = pins.get(phone["n"])
        context = ""
        if local:
            amount = local[0]
            context = ' data-box-pin="110001"'
        elif phone["n"] in notices:
            amount = ""
            context = ' data-box-notice="notify"'
        info = PACKS.get(phone["n"])
        proof = info[3 if hi else 2] if info else ""
        pack = INDIA_PACKS.get(phone["n"])
        if pack and r["source"] == pack[2]:
            checked = "30 Dec 2026" if phone["n"] in ("Infinix Hot 50 5G", "Samsung Galaxy F16 5G", "Lava Yuva 5G") else "29 Dec 2026"
            proof = f"{checked} · {pack[0]} · " + t(pack[3], pack[4])
        if label := oem_label(r):
            proof = t(f"31 Dec 2026 · {label} · The India pack lists a charger and USB cable. Check the exact seller pack.",
                      f"31 दिसंबर 2026 · {label} · भारतीय पैक में चार्जर और USB केबल दर्ज हैं। विक्रेता की सूची भी मिलाएँ।")
        if r["state"] == "unlisted" and r["source"].startswith("https://in.nothing.tech/"):
            proof = t("Nothing India lists a USB-C to USB-C cable. Confirm the adapter for your exact pack.",
                      "Nothing India ने USB-C से USB-C केबल लिखी है। अपने पैक में अडैप्टर की पुष्टि करें।")
        return (f'<span id="{anchor(phone["n"])}" data-box-state="{r["state"]}" data-box-price="{amount}"{context} '
                f'data-box-watts="{esc(r["watts"])}" data-box-proof="{esc(proof)}" data-box-limit="{esc(phone["s"].get("w") or "")}">'
                f'{_link(root, phone, hi)}</span>')
    source = lambda r: f'<a class="cb-src" href="{esc(r["source"])}" rel="nofollow noopener noreferrer" title="{esc(host(r["source"]))}" aria-label="{t("Source", "स्रोत")}: {esc(host(r["source"]))}">{t("Source", "स्रोत")}</a>'
    def pack_label(r):
        if label := oem_label(r):
            return f'<br><small> {esc(label)}</small>'
        pack = INDIA_PACKS.get(r["phone"]["n"])
        return f'<br><small>{esc(pack[0])}</small>' if pack and pack[2] == r["source"] else ""

    brands = sorted({r["phone"]["b"] for r in no if r["state"] == "no"} & set(BUY))
    summary = t(f'{len(rows)} phones checked. Charger listed for {len(yes)}, sold separately for {len(no)}.',
                f'{len(rows)} फ़ोन की जाँच की। {len(yes)} के साथ चार्जर दर्ज है, {len(no)} के साथ अलग लेना होगा।')
    if unclear:
        summary += t(f' No mention in {len(unclear)} box list{"s" if len(unclear) > 1 else ""}.', f' {len(unclear)} की बॉक्स सूची में इसका ज़िक्र नहीं है।')
    out = STYLE + f'<p class="pf-sum">{summary}</p>'
    out += t("<p>Read from the maker’s India page, or a store or news page where the maker does not say; the source link is under each answer. We have not opened the boxes ourselves. Packs can change by seller, so read “In the box” on the listing before you pay.</p>",
             "<p>जानकारी कंपनी के भारत वाले पेज से है; जहाँ कंपनी ने नहीं लिखा, वहाँ दुकान या खबर के पेज से। हर जवाब के नीचे स्रोत का लिंक है। हमने डिब्बे खुद खोलकर नहीं देखे। पैसे देने से पहले लिस्टिंग में “In the box” ज़रूर पढ़ें।</p>")
    out += (f'<p><label>{t("Find your phone", "अपना फ़ोन खोजें")} <input id="cb-find" type="search" autocomplete="off" placeholder="Galaxy A56, iPhone 16"></label> <span id="cb-none" role="status"></span></p>')
    out += box_panel(hi, phones or [r["phone"] for r in rows], {r["phone"]["n"] for r in rows})
    out += f'<h2>{t("Phones sold without a charger", "इन फ़ोन के साथ चार्जर नहीं मिलता")}</h2>'
    buy = []
    for r in no:
        kind = BUY.get(r["phone"]["b"])
        takes = r["phone"]["s"].get("w")
        if r["phone"]["b"] == "Samsung" and takes and takes != 45:
            kind = (f"{num(takes)} W USB-C (PD PPS)",)
        lightning = "iPhone SE" in r["phone"]["n"] or re.search(r"iPhone 1[1-4]\b", r["phone"]["n"])
        advice = (t("20 W USB-C adapter; the cable in the box is USB-C to Lightning", "20 W USB-C अडैप्टर; डिब्बे की केबल USB-C से Lightning है") if kind and lightning else kind[0] if kind else (t(f"USB-C charger, up to {num(w)} W", f"USB-C चार्जर, {num(w)} W तक") if (w := r["phone"]["s"].get("w")) else t("USB-C charger for this phone", "इस फ़ोन का USB-C चार्जर")))
        limit = t(f"Phone up to {num(takes)} W", f"फ़ोन {num(takes)} W तक") if takes else (t("Google asks for a 30 W or bigger PPS charger", "Google 30 W या बड़ा PPS चार्जर माँगता है") if r["phone"]["n"] in ("Google Pixel 10", "Google Pixel 11") else t("Google asks for 45 W PPS or bigger", "Google 45 W या बड़ा PPS चार्जर माँगता है") if r["phone"]["n"] == "Google Pixel 10a" else t("Google does not publish the limit", "Google ने सीमा नहीं बताई"))
        advice = iphone_need(r["phone"]["n"], hi) or advice
        if r["phone"]["n"] in ("Nothing Phone (3a)", "Nothing Phone (3a) Pro"):
            advice += f'<br><a href="{NOTHING_FIRST}">' + t("Croma: Nothing’s first phone with a charger came later", "Croma: चार्जर वाला Nothing का पहला फ़ोन इसके बाद आया") + "</a>"
        if r["phone"]["b"] == "Apple" and not takes:
            limit = t("Apple does not state a limit in watts", "Apple ने वॉट की सीमा नहीं बताई")
        if r["phone"]["n"] == "Samsung Galaxy F05":
            advice += '<br><a href="https://news.samsung.com/in/samsung-launches-galaxy-f05-with-stylish-leather-pattern-design-and-high-resolution-50-mp-dual-camera-in-india">Samsung India · 25 W</a>'
        buy.append([model(r), t("No", "नहीं") + source(r), f"{advice}<br><small>{limit}</small>", price_cell(r["phone"])])
    out += _table([t("Phone", "फ़ोन"), t("Charger in the box", "डिब्बे में चार्जर"), t("What to buy", "क्या खरीदें"), t("Price seen", "देखा गया दाम")], buy, t("Without a charger", "बिना चार्जर"))
    links = []
    for brand in brands:
        label, page, query = BUY[brand]
        if brand == "Apple":
            label = t("20 W USB-C up to the iPhone 16, 17e and Air; 40 W for the iPhone 17 and 17 Pro; 60 W (PD 3.2, AVS) for the 18 Pro", "iPhone 16 तक, 17e और Air के लिए 20 W USB-C; iPhone 17 और 17 Pro के लिए 40 W; 18 Pro के लिए 60 W (PD 3.2, AVS)")
        if brand == "Samsung":
            label = t("match your phone. 25 W for the F05 and S25; 45 W for the A36 and A56; 60 W for the S26 Ultra. All USB-C PD PPS", "अपने फ़ोन से मिलाएँ। F05 और S25 के लिए 25 W; A36 और A56 के लिए 45 W; S26 Ultra के लिए 60 W। सब USB-C PD PPS")
        links.append(f'<li>{brand}: {label}. ' + (f'<a href="{page}">{t("What we checked", "हमारी जाँच")}</a> · ' if page else "")
                     + f'<a href="https://www.amazon.in/s?k={query}&amp;tag={TAG}" rel="sponsored nofollow noopener noreferrer">{t("Search Amazon", "Amazon पर देखें")}</a></li>')
    samsung_45w = "https://www.samsung.com/in/business/mobile-accessories/45w-power-adapter-black-ep-t4511xbegin/"
    out += (f'<h3>{t("Which charger to buy", "कौन सा चार्जर खरीदें")}</h3><ul>{"".join(links)}</ul>'
            + t('<p id="reuse-charger"><strong>Can you reuse your old charger?</strong> '
                'Yes, if it works with your phone and charges fast enough for you. Check both ends of the cable. '
                'For a USB-C phone and an older rectangular USB-A port, use a USB-A to USB-C cable. '
                'A USB-C to USB-C cable needs a USB-C port on the charger.</p>'
                '<p>Fast charging also depends on the charging standard and cable. For up to 45 W on the Galaxy A36 and A56, '
                f'<a href="{samsung_45w}">Samsung India lists a USB PD PPS adapter with a 5 A cable</a>. '
                'The Amazon links are affiliate searches. We have not tested those products.</p>',
                '<p id="reuse-charger"><strong>क्या पुराना चार्जर इस्तेमाल कर सकते हैं?</strong> '
                'हाँ, अगर उससे आपका फ़ोन ठीक से चार्ज होता है और स्पीड आपके लिए काफ़ी है। केबल के दोनों सिरे देखें। '
                'फ़ोन में USB-C और चार्जर में आयताकार USB-A पोर्ट है तो USB-A से USB-C वाली केबल लें। '
                'दोनों सिरों पर USB-C हो तो चार्जर में भी USB-C पोर्ट चाहिए।</p>'
                '<p>तेज़ चार्जिंग के लिए फ़ोन और चार्जर को एक ही तकनीक सपोर्ट करनी चाहिए। सही केबल भी ज़रूरी है। '
                'Galaxy A36 और A56 पर 45 W तक की चार्जिंग के लिए '
                f'<a href="{samsung_45w}">Samsung India का यह USB PD PPS अडैप्टर</a> 5 A केबल के साथ आता है। '
                'Amazon के एफ़िलिएट लिंक खोज के नतीजे दिखाते हैं। हमने ये चार्जर ख़ुद नहीं आज़माए हैं।</p>'))
    out += adapter_example(hi)
    out += history("adapter", hi)
    if unclear:
        title = t("Charger not mentioned in the box list", "बॉक्स की सूची में चार्जर का ज़िक्र नहीं")
        out += f'<h2>{title}</h2>' + _table(
            [t("Phone", "फ़ोन"), t("Box list", "बॉक्स सूची"), t("Phone accepts", "फ़ोन की सीमा"), t("Price seen", "देखा गया दाम")],
            [[model(r), t("Ask seller", "विक्रेता से पूछें") + pack_label(r) + source(r),
              f'{num(r["phone"]["s"]["w"])} W' if r["phone"]["s"].get("w") else "—", price_cell(r["phone"])] for r in unclear], title)
    out += f'<h2>{t("Phones that come with a charger", "इन फ़ोन के डिब्बे में चार्जर मिलता है")}</h2>'
    head = [t("Phone", "फ़ोन"), t("Charger in the box", "डिब्बे का चार्जर"), t("Phone accepts", "फ़ोन लेता है"), t("Price seen", "देखा गया दाम")]
    unstated = t("Yes, watts not stated", "हाँ, वॉट नहीं लिखा")

    def watts_source(r):
        url = r.get("watts_source")
        return "" if not url else (f'<a class="cb-src" href="{esc(url)}" rel="nofollow noopener noreferrer" title="{esc(host(url))}" '
                                   f'aria-label="{t("Adapter watts", "अडैप्टर के वॉट")}: {esc(host(url))}">{t("Watts", "वॉट")}</a>')

    def line(r):
        w = r["phone"]["s"].get("w")
        return [model(r), (f'{t("Yes", "हाँ")}, {r["watts"]} W' if r["watts"] else unstated) + pack_label(r) + source(r) + watts_source(r), t(f"up to {num(w)} W", f"{num(w)} W तक") if w else "–", price_cell(r["phone"])]

    def current(r):
        phone = r["phone"]
        if phone["n"] in notices:
            return ""
        if phone["n"] in pins:
            return pins[phone["n"]][0]
        if (phone.get("p") and not phone.get("o") and
                0 <= (date.today() - date.fromisoformat(phone["p"][2])).days <= 7):
            return phone["p"][0]
        return ""

    for low, high in BANDS:
        group = [line(r) for r in yes if (amount := current(r)) and low <= amount < high]
        if group:
            name = (t(f"Under {rupees(high)}", f"{rupees(high)} से कम") if not low else t(f"Above {rupees(low)}", f"{rupees(low)} से ऊपर") if high > 10 ** 7 else f"{rupees(low)}–{rupees(high)}")
            out += f"<h3>{name}</h3>" + _table(head, group, name)
    group = [line(r) for r in yes if not current(r)]
    if group:
        name = t("Sold out or no recent price", "स्टॉक ख़त्म या नया दाम उपलब्ध नहीं")
        out += f"<h3>{name}</h3>" + _table(head, group, name)
    gap = [r for r in yes if r["watts"] and r["phone"]["s"].get("w") and float(r["watts"]) != float(r["phone"]["s"]["w"])]
    out += f'<h2>{t("Common questions", "आम सवाल")}</h2>'
    if gap:
        g = max(gap, key=lambda r: abs(float(r["watts"]) - float(r["phone"]["s"]["w"])))
        name, a, b = esc(g["phone"]["n"]), g["watts"], num(g["phone"]["s"]["w"])
        out += t(f"<h3>Is the charger’s wattage the phone’s charging speed?</h3><p>Not always. The {name} box lists a {a} W charger, while the phone itself is rated for up to {b} W. The lower of the two is the limit.</p>",
                 f"<h3>क्या चार्जर के वॉट ही फ़ोन की चार्जिंग स्पीड हैं?</h3><p>हमेशा नहीं। {name} के डिब्बे में {a} W का चार्जर लिखा है, जबकि फ़ोन {b} W तक लेता है। दोनों में जो कम है, सीमा वही है।</p>")
    moisture = "https://www.samsung.com/in/support/mobile-devices/my-device-displays-a-water-drop-icon-and-will-not-charge/"
    out += t("<h3>My Galaxy shows a water drop and won’t charge. Do I need a new adapter?</h3>"
             "<p>Unplug the cable first. On supported phones, even high humidity can pause USB charging. "
             "Leave the phone in a well-ventilated place. Once the port is completely dry, restart the phone. "
             "The icon alone doesn’t tell you the charger is faulty. ",
             "<h3>Galaxy पर पानी की बूँद दिख रही है और चार्जिंग बंद है। नया चार्जर लूँ?</h3>"
             "<p>पहले केबल निकालें। नमी पहचानने वाले फ़ोन में हवा की नमी से भी USB चार्जिंग रुक सकती है। "
             "फ़ोन हवादार जगह रखें। पोर्ट पूरी तरह सूख जाए तभी फ़ोन रीस्टार्ट करें। सिर्फ़ इस निशान से चार्जर खराब साबित नहीं होता। ")
    out += f'<a href="{moisture}" rel="noopener noreferrer">Samsung India</a></p>'
    out += t("<h3>My phone is not in the list. Does it have a charger?</h3><p>We have not confirmed it yet, so we leave it out instead of guessing. On the store listing, open “In the box” or “Sales package”. If it says only cable, or nothing about an adapter, ask the seller before you pay.</p>",
             "<h3>मेरा फ़ोन लिस्ट में नहीं है, क्या उसमें चार्जर मिलेगा?</h3><p>उसका जवाब हमें अभी पक्का नहीं मिला, इसलिए अंदाज़ा नहीं लिखा। दुकान की लिस्टिंग में “In the box” या “Sales package” खोलें। वहाँ सिर्फ़ केबल लिखी हो या अडैप्टर का नाम न हो, तो पैसे देने से पहले विक्रेता से पूछें।</p>")
    out += t('<p><a href="/seo/phone-charging-watts-vs-time.html">What watts mean for charging time</a> · <a href="/phones/all/">All phones with filters</a></p>',
             '<p><a href="/hi/seo/phone-charging-watts-vs-time.html">वॉट से चार्ज होने का समय कैसे समझें</a> · <a href="/hi/phones/all/">सभी फ़ोन, फ़िल्टर के साथ</a></p>')
    out += t('<p><a href="/seo/phones-under-10000.html">See phones under ₹10,000</a></p>',
             '<p><a href="/hi/seo/phones-under-10000.html#phone-total">₹10,000 में चार्जर समेत फ़ोन का खर्च देखें</a></p>')
    return out


def fill(root: Path) -> dict:
    rows, linked = collect(root), 0
    phones = json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
    if len(rows) < 50:
        raise RuntimeError(f"Box lists went missing: only {len(rows)} phones")
    for hi in (False, True):
        path = _file(root, ("/hi" if hi else "") + ROUTE)
        markup = path.read_text("utf-8")
        old, new = _text("", hi), _text(f"{len(rows)} ", hi)
        for a, b in zip(old, new):
            markup = b.join(esc(b).join(part.split(esc(a))) for part in markup.split(a)) if esc(a) != a else markup.replace(a, b)
        markup = markup.replace("<!--cb:body-->", _body(root, rows, hi, phones), 1)
        path.write_text(markup, "utf-8")
    for r in rows:
        for hi in (False, True):
            if "#" in r["phone"]["u"]:
                continue  # Never splice a model's answer into the catalogue page.
            jump = anchor(r["phone"]["n"])
            path = _file(root, ("/hi" if hi else "") + r["phone"]["u"])
            if not path.is_file():
                continue
            markup, name = path.read_text("utf-8"), esc(r["phone"]["n"])
            if re.search(r'http-equiv="refresh"', markup) or "</main>" not in markup and "</body>" not in markup:
                continue
            watts = f' ({r["watts"]} W)' if r["watts"] else ""
            if hi:
                says = f"हाँ, डिब्बे की लिस्ट में चार्जर है{watts}।" if r["state"] == "yes" else "नहीं, चार्जर अलग से लेना होगा।" if r["state"] == "no" else "डिब्बे की लिस्ट में चार्जर का नाम नहीं है।"
                block = f'<h2>{name} के डिब्बे में चार्जर मिलता है?</h2><p>{says} <a href="/hi{ROUTE}#{jump}">इस फ़ोन का चार्जर और खर्च जाँचें</a></p>'
            else:
                says = f"Yes, the box list names a charger{watts}." if r["state"] == "yes" else "No, you buy the charger separately." if r["state"] == "no" else "The box list does not name a charger."
                block = f'<h2>Does the {name} come with a charger?</h2><p>{says} <a href="{ROUTE}#{jump}">Check this phone’s charger and cost</a></p>'
            block = f'<section class="cw-topic" id="charger-in-box">{block}</section>'
            at = next((m.start() for m in (re.search(p, markup) for p in (r'<section[^>]*class="browse-more"', r"</article>\s*</main>", r"</main>", r"<footer\b")) if m), -1)
            if at < 0:
                continue
            path.write_text(markup[:at] + block + markup[at:], "utf-8")
            linked += 1
    return {"phones": len(rows), "with": sum(r["state"] == "yes" for r in rows), "linked_pages": linked}

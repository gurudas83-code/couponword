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

from python.phone_box_protection import DATA, PRIORITY_BOXES, STANDALONE
from python.phone_fact_pages import CSS, NS, SITE, _cards, _shell, day, host, num, rupees
from python.phone_list_facts import _key

ROUTE = "/guides/charger-in-box/"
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

    for route, note in PRIORITY_BOXES.items():
        add(by_url.get(route), [i[0] for i in note["included"]], [], note["source"])
    exact = {key: route for route, (key, *_rest) in STANDALONE.items()}
    for key, note in json.loads(DATA.read_text("utf-8")).items():
        phone = by_url.get(exact.get(key, "")) or by_key.get(_key(key.split("|")[-1] if key.startswith("exact|") else key.replace("|", " ")))
        add(phone, [i[0] for i in note.get("included", [])], [i[0] for i in note.get("excluded", [])], note.get("source"))
    for key, card in _cards(root).items():
        item = card["rows"].get("in_box")
        if item:
            text = str(item["value"])
            add(by_key.get(key), [] if re.search(r"no charger|not included|sold separately", text, re.I) else [text],
                [text] if re.search(r"no charger|not included|sold separately", text, re.I) else [], item.get("source_url") or item.get("source"))
    rows = [{"phone": p, "state": s, "watts": w, "source": u} for p, s, w, u in packs.values()]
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


def _price(phone: dict, hi: bool) -> str:
    if phone.get("o"):
        gone = short_day(phone["o"][1], hi)
        return f'स्टॉक ख़त्म<br><small>{gone}</small>' if hi else f'Sold out<br><small>{gone}</small>'
    return f'{rupees(phone["p"][0])}<br><small>{short_day(phone["p"][2], hi)}</small>' if phone.get("p") else "–"


def _table(head: list[str], rows: list[list[str]], label: str) -> str:
    body = "".join(f'<tr><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in rows)
    return (f'<div class="pf-scroll" tabindex="0" role="region" aria-label="{esc(label)}"><table class="pf-table"><thead><tr>'
            + "".join(f'<th scope="col">{h}</th>' for h in head) + f"</tr></thead><tbody>{body}</tbody></table></div>")


def _body(root: Path, rows: list[dict], hi: bool) -> str:
    t = (lambda en, hin: hin) if hi else (lambda en, hin: en)
    yes = [r for r in rows if r["state"] == "yes"]
    no = [r for r in rows if r["state"] != "yes"]
    source = lambda r: f'<a class="cb-src" href="{esc(r["source"])}" rel="nofollow noopener noreferrer" title="{esc(host(r["source"]))}" aria-label="{t("Source", "स्रोत")}: {esc(host(r["source"]))}">{t("Source", "स्रोत")}</a>'
    brands = sorted({r["phone"]["b"] for r in no if r["state"] == "no"} & set(BUY))
    out = STYLE + t(f'<p class="pf-sum">Of the {len(rows)} phones we checked, {len(yes)} list a charger in the box and {len(no)} do not. None of the iPhones or Google Pixels here list one.</p>',
            f'<p class="pf-sum">हमने {len(rows)} फ़ोन की जाँच की। {len(yes)} के डिब्बे की लिस्ट में चार्जर है, {len(no)} में नहीं। यहाँ दिए किसी iPhone या Google Pixel की लिस्ट में चार्जर नहीं है।</p>')
    out += t("<p>Read from the maker’s India page, or a store or news page where the maker does not say; the source link is under each answer. We have not opened the boxes ourselves. Packs can change by seller, so read “In the box” on the listing before you pay.</p>",
             "<p>जानकारी कंपनी के भारत वाले पेज से है; जहाँ कंपनी ने नहीं लिखा, वहाँ दुकान या खबर के पेज से। हर जवाब के नीचे स्रोत का लिंक है। हमने डिब्बे खुद खोलकर नहीं देखे। पैसे देने से पहले लिस्टिंग में “In the box” ज़रूर पढ़ें।</p>")
    out += (f'<p><label>{t("Find your phone", "अपना फ़ोन खोजें")} <input id="cb-find" type="search" autocomplete="off" placeholder="Galaxy A56, iPhone 16"></label> <span id="cb-none" role="status"></span></p>')
    out += f'<h2>{t("Phones sold without a charger", "इन फ़ोन के साथ चार्जर नहीं मिलता")}</h2>'
    buy = []
    for r in no:
        kind = BUY.get(r["phone"]["b"])
        takes = r["phone"]["s"].get("w")
        if r["phone"]["b"] == "Samsung" and takes and takes != 45:
            kind = (f"{num(takes)} W USB-C (PD PPS)",)
        lightning = "iPhone SE" in r["phone"]["n"] or re.search(r"iPhone 1[1-4]\b", r["phone"]["n"])
        advice = (t("20 W USB-C adapter; the cable in the box is USB-C to Lightning", "20 W USB-C अडैप्टर; डिब्बे की केबल USB-C से Lightning है") if kind and lightning else kind[0] if kind else (t(f"USB-C charger, up to {num(w)} W", f"USB-C चार्जर, {num(w)} W तक") if (w := r["phone"]["s"].get("w")) else t("USB-C charger for this phone", "इस फ़ोन का USB-C चार्जर")))
        buy.append([_link(root, r["phone"], hi), (t("No", "नहीं") if r["state"] == "no" else t("Not on the box list", "लिस्ट में नाम नहीं")) + source(r), advice, _price(r["phone"], hi)])
    out += _table([t("Phone", "फ़ोन"), t("Charger in the box", "डिब्बे में चार्जर"), t("What to buy", "क्या खरीदें"), t("Price seen", "देखा गया दाम")], buy, t("Without a charger", "बिना चार्जर"))
    links = []
    for brand in brands:
        label, page, query = BUY[brand]
        links.append(f'<li>{brand}: {label}. ' + (f'<a href="{page}">{t("What we checked", "हमारी जाँच")}</a> · ' if page else "")
                     + f'<a href="https://www.amazon.in/s?k={query}&amp;tag={TAG}" rel="sponsored nofollow noopener noreferrer">{t("Search Amazon", "Amazon पर देखें")}</a></li>')
    out += (f'<h3>{t("Which charger to buy", "कौन सा चार्जर खरीदें")}</h3><ul>{"".join(links)}</ul>'
            + t("<p>Already own a USB-C Power Delivery charger? It will charge these phones; you need the exact type only for the top speed. For 45 W on the Galaxy A36 and A56, Samsung asks for a PD PPS adapter and a 5 A cable. The Amazon links are affiliate searches, not a tested recommendation.</p>",
                "<p>घर में USB-C Power Delivery चार्जर है तो उससे भी ये फ़ोन चार्ज होंगे; सही टाइप सिर्फ़ पूरी स्पीड के लिए चाहिए। Galaxy A36 और A56 पर 45 W के लिए PD PPS अडैप्टर और 5 A केबल लगती है। Amazon के लिंक affiliate खोज हैं, जाँचा हुआ सुझाव नहीं।</p>"))
    out += f'<h2>{t("Phones that come with a charger", "इन फ़ोन के डिब्बे में चार्जर मिलता है")}</h2>'
    head = [t("Phone", "फ़ोन"), t("Charger in the box", "डिब्बे का चार्जर"), t("Phone accepts", "फ़ोन लेता है"), t("Price seen", "देखा गया दाम")]
    unstated = t("Yes, watts not stated", "हाँ, वॉट नहीं लिखा")

    def line(r):
        w = r["phone"]["s"].get("w")
        return [_link(root, r["phone"], hi), (f'{t("Yes", "हाँ")}, {r["watts"]} W' if r["watts"] else unstated) + source(r), t(f"up to {num(w)} W", f"{num(w)} W तक") if w else "–", _price(r["phone"], hi)]

    for low, high in BANDS:
        group = [line(r) for r in yes if r["phone"].get("p") and low <= r["phone"]["p"][0] < high]
        if group:
            name = (t(f"Under {rupees(high)}", f"{rupees(high)} से कम") if not low else t(f"Above {rupees(low)}", f"{rupees(low)} से ऊपर") if high > 10 ** 7 else f"{rupees(low)}–{rupees(high)}")
            out += f"<h3>{name}</h3>" + _table(head, group, name)
    group = [line(r) for r in yes if not r["phone"].get("p")]
    if group:
        name = t("Sold out, or no price on record", "स्टॉक ख़त्म, या दाम दर्ज नहीं")
        out += f"<h3>{name}</h3>" + _table(head, group, name)
    gap = [r for r in yes if r["watts"] and r["phone"]["s"].get("w") and float(r["watts"]) != float(r["phone"]["s"]["w"])]
    out += f'<h2>{t("Common questions", "आम सवाल")}</h2>'
    if gap:
        g = max(gap, key=lambda r: abs(float(r["watts"]) - float(r["phone"]["s"]["w"])))
        name, a, b = esc(g["phone"]["n"]), g["watts"], num(g["phone"]["s"]["w"])
        out += t(f"<h3>Is the charger’s wattage the phone’s charging speed?</h3><p>Not always. The {name} box lists a {a} W charger, while the phone itself is rated for up to {b} W. The lower of the two is the limit.</p>",
                 f"<h3>क्या चार्जर के वॉट ही फ़ोन की चार्जिंग स्पीड हैं?</h3><p>हमेशा नहीं। {name} के डिब्बे में {a} W का चार्जर लिखा है, जबकि फ़ोन {b} W तक लेता है। दोनों में जो कम है, सीमा वही है।</p>")
    out += t("<h3>My phone is not in the list. Does it have a charger?</h3><p>We have not confirmed it yet, so we leave it out instead of guessing. On the store listing, open “In the box” or “Sales package”. If it says only cable, or nothing about an adapter, ask the seller before you pay.</p>",
             "<h3>मेरा फ़ोन लिस्ट में नहीं है, क्या उसमें चार्जर मिलेगा?</h3><p>उसका जवाब हमें अभी पक्का नहीं मिला, इसलिए अंदाज़ा नहीं लिखा। दुकान की लिस्टिंग में “In the box” या “Sales package” खोलें। वहाँ सिर्फ़ केबल लिखी हो या अडैप्टर का नाम न हो, तो पैसे देने से पहले विक्रेता से पूछें।</p>")
    out += t('<p><a href="/seo/phone-charging-watts-vs-time.html">What watts mean for charging time</a> · <a href="/phones/all/">All phones with filters</a></p>',
             '<p><a href="/hi/seo/phone-charging-watts-vs-time.html">वॉट से चार्ज होने का समय कैसे समझें</a> · <a href="/hi/phones/all/">सभी फ़ोन, फ़िल्टर के साथ</a></p>')
    none = json.dumps(t("Not in our list yet.", "यह अभी हमारी लिस्ट में नहीं है।"), ensure_ascii=False)
    out += ("<script>(function(){var q=document.getElementById('cb-find'),n=document.getElementById('cb-none'),r=[].slice.call(document.querySelectorAll('.pf-table tbody tr'));"
            "q.addEventListener('input',function(){var w=q.value.toLowerCase().split(/\\s+/).filter(Boolean),s=0;r.forEach(function(x){var t=x.cells[0].textContent.toLowerCase();"
            "var ok=w.every(function(k){return t.indexOf(k)>-1});x.hidden=!ok;s+=ok});"
            "[].forEach.call(document.querySelectorAll('.pf-scroll'),function(b){var e=!b.querySelector('tbody tr:not([hidden])');b.hidden=e;var h=b.previousElementSibling;if(h&&h.tagName==='H3')h.hidden=e});"
            f"n.textContent=s?'':{none}}})}})()</script>")
    return out


def fill(root: Path) -> dict:
    rows, linked = collect(root), 0
    if len(rows) < 50:
        raise RuntimeError(f"Box lists went missing: only {len(rows)} phones")
    for hi in (False, True):
        path = _file(root, ("/hi" if hi else "") + ROUTE)
        markup = path.read_text("utf-8")
        old, new = _text("", hi), _text(f"{len(rows)} ", hi)
        for a, b in zip(old, new):
            markup = b.join(esc(b).join(part.split(esc(a))) for part in markup.split(a)) if esc(a) != a else markup.replace(a, b)
        markup = markup.replace("<!--cb:body-->", _body(root, rows, hi), 1)
        path.write_text(markup, "utf-8")
    for r in rows:
        for hi in (False, True):
            path = _file(root, ("/hi" if hi else "") + r["phone"]["u"])
            if not path.is_file():
                continue
            markup, name = path.read_text("utf-8"), esc(r["phone"]["n"])
            if re.search(r'http-equiv="refresh"', markup) or "</main>" not in markup and "</body>" not in markup:
                continue
            watts = f' ({r["watts"]} W)' if r["watts"] else ""
            if hi:
                says = f"हाँ, डिब्बे की लिस्ट में चार्जर है{watts}।" if r["state"] == "yes" else "नहीं, चार्जर अलग से लेना होगा।" if r["state"] == "no" else "डिब्बे की लिस्ट में चार्जर का नाम नहीं है।"
                block = f'<h2>{name} के डिब्बे में चार्जर मिलता है?</h2><p>{says} <a href="/hi{ROUTE}">बाकी फ़ोन की लिस्ट देखें</a></p>'
            else:
                says = f"Yes, the box list names a charger{watts}." if r["state"] == "yes" else "No, you buy the charger separately." if r["state"] == "no" else "The box list does not name a charger."
                block = f'<h2>Does the {name} come with a charger?</h2><p>{says} <a href="{ROUTE}">See the list for other phones</a></p>'
            block = f'<section class="cw-topic" id="charger-in-box">{block}</section>'
            at = next((m.start() for m in (re.search(p, markup) for p in (r'<section[^>]*class="browse-more"', r"</article>\s*</main>", r"</main>", r"<footer\b")) if m), -1)
            if at < 0:
                continue
            path.write_text(markup[:at] + block + markup[at:], "utf-8")
            linked += 1
    return {"phones": len(rows), "with": sum(r["state"] == "yes" for r in rows), "linked_pages": linked}

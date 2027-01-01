"""Put the questions people search most at the top of each page's answers.

The questions come from Google's search suggestions for India and are kept in
data/search_questions.json, in the order they were suggested. Search Console has
too few impressions to rank them. Every answer names its page, or uses facts
already on this page. Runs on finished pages, before the compact phone layout.
"""
from __future__ import annotations

import json
import re
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

from python.phone_fact_pages import chip_name, day, num, rupees

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/search_questions.json"
MAX_PRICE_AGE = 30  # days
STYLE = ('<style>#cw-asked{margin-block:1rem}#cw-asked details{border:1px solid #cbd8ea;border-radius:10px;margin:.5rem 0;padding:.65rem .8rem;background:#fff}'
         '#cw-asked summary{cursor:pointer;font-weight:700;color:#10294b}#cw-asked p{margin:.5rem 0 0;color:#203a5c}#cw-asked .cw-asked-from{font-size:.85rem;color:#52657f}#cw-asked .cw-asked-phones{display:flex;flex-wrap:wrap;gap:.5rem}#cw-asked .cw-asked-phones a{border:1px solid #cbd8ea;border-radius:10px;background:#fff;padding:.6rem .8rem;min-height:44px;box-sizing:border-box}</style>')
TEXT = {False: ("Questions people search most", "From Google’s search suggestions in India, read on {}. The ones suggested first come first.", "Specifications on this page"),
        True: ("लोग सबसे ज़्यादा क्या पूछते हैं", "Google के भारत वाले सर्च सुझावों से, {} को देखे गए। जो पहले सुझाए गए, वे पहले हैं।", "इसी पेज के स्पेसिफिकेशन")}


PHONES_HEAD = "Answers by phone model"
# Shown on /answers/. Each question is answered, in these words, on the page it opens.
HUB_QUESTIONS = (("Which 5G phone under ₹20,000 has the best camera?", "/answers/5g-mobile-under-20000/"),
                 ("Which phone under ₹25,000 has the biggest battery?", "/answers/5g-mobile-under-25000/"),
                 ("Which phone is best for a college student under ₹20,000?", "/answers/25000-tak-8gb-ram-mobile-college-use/"),
                 ("Which phones support 120 fps in BGMI?", "/seo/gaming-phone-buying-guide.html"),
                 ("Samsung A36 vs A56: which camera is better?", "/answers/galaxy-a36-vs-galaxy-a56/"))


def hub_questions(root: Path) -> str:
    rows = []
    for question, url in HUB_QUESTIONS:
        path = root / url.strip("/")
        page = (path / "index.html" if url.endswith("/") else path).read_text("utf-8")
        if f"<summary>{escape(question)}</summary>" in page:  # a stale price can drop a question
            rows.append(f'<li><a href="{url}">{escape(question)}</a></li>')
    return f'<section id="hub-questions" aria-labelledby="hub-questions-title"><h2 id="hub-questions-title">Common phone questions</h2><ul>{"".join(rows)}</ul></section>' if rows else ""


def name_links_after_pages(root: Path) -> int:
    """The hub names each answer by that page's own headline, so rewritten pages keep one clear subject each."""
    done = 0
    for prefix in ("", "/hi"):
        path = root / f"{prefix}/answers/index.html".lstrip("/")
        markup = path.read_text("utf-8")

        def rename(match: re.Match) -> str:
            nonlocal done
            page = (root / match[1].strip("/") / "index.html").read_text("utf-8")
            head = re.sub(r"<[^>]+>", "", re.search(r"<h1\b[^>]*>(.*?)</h1>", page, re.S)[1]).strip()
            if head == match[2]:
                return match[0]
            done += 1
            return f'<li data-terms="{match[2]}"><a href="{match[1]}">{head}</a></li>'

        path.write_text(re.sub(rf'<li><a href="({prefix}/answers/[^"/]+/)">([^<]+)</a></li>', rename, markup), "utf-8")
    return done


def load() -> dict:
    data = json.loads(SOURCE.read_text("utf-8"))
    date.fromisoformat(data["seen"])
    groups = [(r, v[lang]) for r, v in data["phones"].items() for lang in ("en", "hi") if lang in v] + list(data["pages"].items())
    for route, items in groups:
        if len({q for q, _, _ in items}) != len(items):
            raise ValueError("Question repeated on " + route)
        for question, answer, url in items:
            if not question.endswith("?") or len(answer) < 12 or (url and not url.startswith("/") and urlsplit(url).scheme != "https"):
                raise ValueError(f"Incomplete answer on {route}: {question}")
    return data


def _versus(row: dict, other: dict, hi: bool, named: dict) -> tuple[str, str] | None:
    """Which differs where, from the two recorded fact sheets. No winner is named."""
    a, b, parts = row.get("s") or {}, other.get("s") or {}, []
    chips = [named.get(p["n"]) or re.sub(r"^(?:MediaTek|Samsung|Google) ", "", chip_name((p.get("s") or {}).get("chip"))) for p in (row, other)]
    if all(chips) and chips[0] != chips[1]:
        parts.append(("प्रोसेसर" if hi else "Processor", *chips))
    for field, en, hindi, shape in (("mah", "Battery", "बैटरी", "{} mAh"), ("w", "Wired charging", "तार से चार्जिंग", "{} W"),
                                    ("inch", "Screen", "स्क्रीन", "{}″"), ("hz", "Refresh rate", "रिफ़्रेश रेट", "{} Hz"),
                                    ("uw", "Ultrawide", "अल्ट्रावाइड", "{} MP"), ("front", "Selfie camera", "सेल्फ़ी कैमरा", "{} MP"),
                                    ("sec", "Security updates", "सिक्योरिटी अपडेट", "{} साल" if hi else "{} years")):
        x, y = a.get(field), b.get(field)
        if isinstance(x, (int, float)) and isinstance(y, (int, float)) and x != y:
            write = lambda v: shape.format(f"{int(v):,}" if field == "mah" else num(v))
            parts.append((hindi if hi else en, write(x), write(y)))
    # A lone IP66 on file is often one of several ratings the maker lists, so it is not compared.
    rated = [re.findall(r"IP\d\dK?", str(x.get("ip") or "")) for x in (a, b)]
    if all(rated) and set(rated[0]) != set(rated[1]) and ["IP66"] not in rated:
        parts.append(("पानी-धूल रेटिंग" if hi else "Water and dust", *("/".join(x) for x in rated)))
    if len(parts) < 2:
        return None
    lines = "; ".join(f"{label}: {x} {'और' if hi else 'against'} {y}" for label, x, y in parts[:6])
    if hi:
        return f'{row["n"]} या {other["n"]}: कौन सा बेहतर है?', f'पहला आँकड़ा {row["n"]} का है, दूसरा {other["n"]} का। {lines}। जो बात आपके लिए सबसे ज़रूरी है, उसी से चुनें।'
    return f'{row["n"]} or {other["n"]}: which is better?', f'Figures for the {row["n"]} come first. {lines}. Choose by the line that matters most to you.'


def _launch(row: dict, launch: dict, first: bool, hi: bool) -> list[list[str]]:
    """Price and launch date, asked before anything else. A launch price is never called today's price."""
    name, seen, parts = row["n"], row.get("p"), []
    if launch["prices"]:
        versions = ", ".join(f"{label} {rupees(amount)}" for label, amount in launch["prices"])
        parts.append(f"लॉन्च पर दाम: {versions}." if hi else f"Launch price: {versions}.")
    if seen and seen[1] != "Amazon":
        sizes = re.findall(r"(\d+) ?(GB|TB)", seen[3] or "")
        variant = f" ({' + '.join(' '.join(x) for x in sizes)})" if sizes else ""
        parts.append(f"हमने आख़िरी बार {seen[1]} पर {rupees(seen[0])}{variant} देखा, {day(seen[2], hi)} को." if hi else
                     f"We last saw {rupees(seen[0])}{variant} at {seen[1]} on {day(seen[2], hi)}.")
    elif row.get("o"):
        amount, gone, version = row["o"]
        parts.append(f"Flipkart पर आख़िरी बार {rupees(amount)} ({version}) लिखा था, पर {day(gone, hi)} को स्टॉक ख़त्म था." if hi else
                     f"Flipkart last listed it at {rupees(amount)} ({version}), but it was sold out on {day(gone)}.")
    parts.append("दाम बदलते रहते हैं, इसलिए ख़रीदने से पहले ऊपर दिए स्टोर लिंक खोलकर देखें." if hi else "Prices change, so open the store links on this page before you buy.")
    price = [f"भारत में {name} का दाम कितना है?" if hi else f"What is the price of the {name} in India?", " ".join(parts).replace(".", "।") if hi else " ".join(parts), launch["source"]]
    out = [price] if len(parts) > 1 else []
    start, sale = (day(launch[k], hi) if launch[k] else "" for k in ("announced", "sale"))
    if start or sale:
        if hi:
            told = f"{start} को लॉन्च हुआ" + (f" और {sale} से बिक्री शुरू हुई।" if sale and sale != start else "।") if start else f"बिक्री {sale} से शुरू हुई।"
        else:
            told = f"It was announced on {start}" + (f" and went on sale in India on {sale}." if sale and sale != start else ".") if start else f"It went on sale in India on {sale}."
        out.insert(0 if first else 1, [f"{name} भारत में कब लॉन्च हुआ?" if hi else f"When was the {name} launched in India?", told, launch["source"]])
    return out


def _budget(limit: int, rows: list[dict], today: date, hi: bool) -> list[list[str]]:
    """Budget questions answered from prices already recorded, with the day each was seen."""
    def fresh(p):
        price = p.get("p")
        return price and price[1] != "Amazon" and price[0] <= limit and (today - date.fromisoformat(price[2])).days <= MAX_PRICE_AGE
    pool = [p for p in rows if fresh(p) and (p.get("s") or {}).get("net", "5G") == "5G" and "5G" in p["n"] + str(p["s"].get("net", ""))]
    show = lambda found: "; ".join(f'{p["n"]} ({rupees(p["p"][0])}, {day(p["p"][2], hi)})' for p in found)
    money, out = rupees(limit), []
    steady = sorted((p for p in pool if p["s"].get("ois") == "YES"), key=lambda p: -p["p"][0])[:4]
    big = sorted((p for p in pool if p["s"].get("mah")), key=lambda p: (-p["s"]["mah"], p["p"][0]))[:3]
    roomy = sorted((p for p in pool if re.search(r"\b(8|12) ?GB\b.*\b256 ?GB\b", p["p"][3] or "")), key=lambda p: p["p"][0])[:4]
    tail = "दाम देखने की तारीख़ साथ है; स्टॉक दुकान पर जाँचें।" if hi else "Each price has the day we saw it; check stock at the store."
    if len(steady) > 1:
        out.append([f"{money} तक सबसे अच्छा कैमरा किस 5G फ़ोन में है?" if hi else f"Which 5G phone under {money} has the best camera?",
                    ("पहले OIS वाला मुख्य कैमरा देखें, उससे कम रोशनी में फ़ोटो कम हिलती है। हमारी लिस्ट में: " if hi else "Start with a main camera that has OIS, which reduces blur in low light. On our list: ") + show(steady) + f". {tail}", ""])
    if len(big) > 1:
        out.append([f"{money} तक सबसे बड़ी बैटरी किस फ़ोन में है?" if hi else f"Which phone under {money} has the biggest battery?",
                    ("सबसे ज़्यादा mAh वाले: " if hi else "The highest capacities we list: ") + "; ".join(f'{p["n"]}, {p["s"]["mah"]:,} mAh ({rupees(p["p"][0])}, {day(p["p"][2], hi)})' for p in big) + f". {tail}", ""])
    if len(roomy) > 1:
        out.append([f"{money} तक 8 GB RAM और 256 GB वाला फ़ोन कौन सा है?" if hi else f"Which phones under {money} have 8 GB RAM and 256 GB storage?",
                    ("इन दामों पर यह वेरिएंट दिखा: " if hi else "We saw this version at these prices: ") + show(roomy) + f". {tail}", ""])
    return out


def _section(items, seen: str, hi: bool, phone: bool, links: str = "", home: str = "", *, suggestion_only: bool = False) -> str:
    head, note, own = TEXT[hi]
    if suggestion_only:
        head = "Questions from Google suggestions"
        note = "India search suggestions observed on {}. These are not measured search volumes."
    if not items:
        head = PHONES_HEAD
    rows = []
    for question, answer, url in items:
        if url:
            name = (("पूरी लिस्ट" if hi else "See the list") if url.startswith("/") else urlsplit(url).hostname.removeprefix("www.").removeprefix("m."))
            source = f'<a href="{escape(url, quote=True)}"' + ("" if url.startswith("/") else ' rel="nofollow noopener noreferrer"') + f">{escape(name)}</a>"
        else:
            source = f'<a href="#pc-specs">{own}</a>' if phone else ""
        rows.append(f"<details><summary>{escape(question)}</summary><p>{escape(answer)}{' ' + source if source else ''}</p></details>")
    return (f'<section id="cw-asked"{" " + home if home else ""} aria-labelledby="cw-asked-title"><h2 id="cw-asked-title">{head}</h2>'
            f'<p class="cw-asked-from">{note.format(day(seen, hi)) if rows else "Pick a phone to see what people ask about it."}</p>{"".join(rows)}{links}</section>')


def _place(markup: str, block: str, phone: bool, last: bool = False) -> str:
    """Phone answers join the questions panel. Elsewhere: ahead of the page's own FAQ, else near the end."""
    main = markup.find("<main")
    end = markup.rfind("</main>")
    if end < 0:
        raise ValueError("no main element")
    at = end
    if not phone and not last:
        for pattern in (r'<section\b[^>]*>\s*<h2[^>]*>[^<]*(?:FAQ|Frequently asked|Quick answers|सवाल)', r'<section[^>]*\bid="browse-more"', r'<section[^>]*(?:feedback|useful)'):
            if found := re.search(pattern, markup[main:end], re.I):
                at = main + found.start()
                break
    markup = markup[:at] + block + markup[at:]
    return markup.replace("</head>", STYLE + "</head>", 1)


def publish(root: Path, today: date | None = None) -> dict:
    data = load()
    today = today or date.today()
    rows = json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
    by_name, by_route = {p["n"]: p for p in rows}, {p["u"]: p for p in rows}
    done = {"phones": 0, "pages": 0, "answers": 0}

    def write(route: str, items: list, hi: bool, phone: bool, links: str = "") -> None:
        path = root / route.lstrip("/")
        path = path / "index.html" if route.endswith("/") else path
        page = path.read_text("utf-8")
        if 'id="cw-asked"' in page or not (items or links):
            return
        path.write_text(_place(page, _section(items, data["seen"], hi, phone, links, 'class="container"' if route == "/" else "", suggestion_only=route == "/accessories/earbuds-20/eb12/"), phone, last=route == "/guides/"), "utf-8")
        done["phones" if phone else "pages"] += 1
        done["answers"] += len(items)

    for route, entry in data["phones"].items():
        row = by_route[route]
        for hi in (False, True):
            where = ("/hi" if hi else "") + route
            if ("hi" if hi else "en") not in entry or not (root / where.strip("/") / "index.html").is_file():
                continue
            pairs = [[*x, ""] for x in (_versus(row, by_name[n], hi, data["chips"]) for n in entry["vs"]) if x]
            asked = entry["hi" if hi else "en"]
            write(where, _launch(row, entry["launch"], entry.get("launch_first", False), hi) + (pairs + asked if entry.get("vs_first") else asked + pairs), hi, True)
    pages = {r: list(v) for r, v in data["pages"].items()}
    for limit in (20000, 25000, 30000):
        for hi in (False, True):
            route = f'{"/hi" if hi else ""}/answers/5g-mobile-under-{limit}/'
            if (root / route.strip("/") / "index.html").is_file():
                pages[route] = _budget(limit, rows, today, hi)
    for hi in (False, True):
        for first, second in (("Samsung Galaxy A27 5G", "Samsung Galaxy A36 5G"), ("Redmi Note 17 Pro 5G", "Redmi Note 17 Pro Max 5G"), ("vivo V80 FE", "vivo V80"),
                              ("Motorola Signature 27", "Samsung Galaxy S26 Ultra")):
            if pair := _versus(by_name[first], by_name[second], hi, data["chips"]):
                pages["/hi/compare/" if hi else "/compare/"].append([*pair, ""])
    for route, items in pages.items():
        write(route, items, route.startswith("/hi/"), False)
    # Hubs send readers to each phone's answers instead of repeating them.
    links = '<p class="cw-asked-phones">' + "".join(f'<a href="{r}#pc-questions">{escape(by_route[r]["n"])}</a>' for r in data["phones"]) + "</p>"
    for route in ("/", "/answers/", "/guides/"):
        write(route, [], False, False, links)
    done["renamed"] = name_links_after_pages(root)
    hub = root / "answers/index.html"
    hub.write_text(hub.read_text("utf-8").replace('<section id="cw-asked"', hub_questions(root) + '<section id="cw-asked"', 1), "utf-8")
    return done

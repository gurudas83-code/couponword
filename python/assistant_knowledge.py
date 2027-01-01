"""Everything the on-site assistant may say, collected from the finished build.

Reads the pages and catalogues that were just published and writes one compact
file, data/assistant_knowledge.json. The browser loads it only when someone
uses the assistant. Unrecorded facts stay unrecorded: nothing is guessed here.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

from python.phone_public_price_checks import SOLD_OUT, sold_out_on

from python.new_phone_intake import launches
from python.phone_list_facts import _key, complete, feed_rows, hand_checked
from python.assistant_glossary import DIFFERENCES, SITE, entries as glossary_entries

ROUTE = "data/assistant_knowledge.json"
MODE = "PUBLISHED_FACTS_ONLY_V1"
CATALOGUES = ("mobile_research_catalogue", "india_sales_eight_research",
              "india_recent_manufacturer_research")
# An outer accordion can contain several FAQs. Only read the innermost answers.
DETAILS = re.compile(r"<details\b[^>]*>\s*<summary\b[^>]*>((?:(?!</summary>).)*)</summary>((?:(?!<details\b).)*?)</details>", re.S)
NOINDEX = re.compile(r'<meta[^>]+name="robots"[^>]+noindex', re.I)
QUESTION = re.compile(r"(\?|？)\s*$")
# Catalogue field -> short key used by the browser.
FIELDS = {
    "chipset": "chip", "gpu": "gpu", "display_type": "panel", "display_inches": "inch",
    "display_refresh_max_hz": "hz", "display_resolution": "res", "rear_camera_system": "cams",
    "rear_main_mp": "main", "rear_ultrawide_mp": "uw", "rear_telephoto_mp": "tele",
    "front_mp": "front", "ois": "ois", "battery_mah_typical": "mah", "wired_charging_max_w": "w",
    "ip_rating": "ip", "security_support_years": "sec", "os_upgrade_generations": "osup",
    "operating_system": "os", "network_support": "net",
}
NUMERIC = {"inch", "hz", "main", "uw", "tele", "front", "mah", "w", "sec", "osup"}


def text(markup: str) -> str:
    plain = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", markup))).strip()
    plain = re.sub(r"\s+([.,।;:)])", r"\1", plain).replace("( ", "(")
    # Link captions such as "Original source" mean nothing once spoken.
    plain = re.sub(r"\s*(?:Original source|Source|Box source|मूल स्रोत|स्रोत|बॉक्स का स्रोत)\s*[.।↗]*\s*$", "", plain)
    return plain.replace(" ↗", "").strip()


def page(output: Path, url: str) -> str:
    route = url.split("#")[0].lstrip("/")
    target = output / route / "index.html" if route.endswith("/") or not route else output / route
    return target.read_text(encoding="utf-8") if target.is_file() else ""


def hindi_url(output: Path, url: str) -> str:
    return "/hi" + url if "#" not in url and page(output, "/hi" + url) else ""


def _short(value: str, limit: int) -> str:
    if len(value) <= limit:
        return value
    cut = value[:limit]
    stop = max(cut.rfind(". "), cut.rfind("। "), cut.rfind("? "))
    return cut[:stop + 1] if stop > limit * .4 else cut.rsplit(" ", 1)[0] + "…"


def questions(markup: str, *, full=False) -> list[list[str]]:
    rows, seen = [], set()
    for question, answer in DETAILS.findall(markup):
        # A trailing link caption ("Motorola India tray specifications") is not part of the answer.
        answer = re.sub(r"([.।])\s*(?:<(?!a\b)[^>]*>\s*)*<a\b[^>]*href=\"https?://[^>]*>[^<]*</a>[.।\s]*((?:<[^>]*>\s*)*)$", r"\1", answer)
        q, a = text(question), text(answer)
        if not QUESTION.search(q) or len(a) < 8 or q in seen or len(q) > 170:
            continue
        seen.add(q)
        rows.append([q, a if full else _short(a, 420)])
    return rows


def _verdict(markup: str) -> str:
    match = re.search(r"<strong>(?:Verdict|फैसला|फ़ैसला):</strong>(.*?)</p>", markup, re.S)
    return text(match.group(1)) if match else ""


def _decisions(markup: str) -> list[list[str]]:
    start = markup.find('class="cw-final-decisions"')
    if start < 0:
        return []
    blocks = re.findall(r"<ul>(.*?)</ul>", markup[start:start + 5000], re.S)[:2]
    return [[text(li) for li in re.findall(r"<li>(.*?)</li>", block, re.S)][:3] for block in blocks]


def _highlights(markup: str) -> list[str]:
    start = markup.find('class="cw-final-highlights"')
    if start < 0:
        return []
    block = markup[start:markup.find("</dl>", start)]
    pairs = re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", block, re.S)
    return [f"{text(a)}: {text(b)}" for a, b in pairs]


def _specifications(output: Path) -> dict[str, dict]:
    cards = {}
    for name in CATALOGUES:
        feed = json.loads((output / "data" / f"{name}.json").read_text(encoding="utf-8"))
        for card in feed["model_cards"]:
            facts = {}
            for field, short in FIELDS.items():
                row = card.get("specifications", {}).get(field)
                value = row.get("value") if isinstance(row, dict) else row
                if value in (None, "", []):
                    continue
                if short in NUMERIC and not isinstance(value, (int, float)):
                    number = re.fullmatch(r"\s*([\d.]+)\s*", str(value))
                    if not number:
                        continue
                    value = float(number.group(1))
                facts[short] = value if short in NUMERIC else str(value).strip()[:140].rstrip(".")
            cards.setdefault(card["model_key"], facts)
    return cards


def _price(markup: str, observations: list, chooser: dict | None) -> list | None:
    """[rupees, store, YYYY-MM-DD, variant] for the newest dated check, else None."""
    start = markup.find('id="cw-dated-phone-prices"')
    if start >= 0:
        # This page has its own reviewed price block; never contradict it.
        block = markup[start:markup.find("</div>", start)]
        for item in re.findall(r"<li>(.*?)</li>", block, re.S):
            amount, day = re.search(r"₹([\d,]+)", item), re.search(r'datetime="(\d{4}-\d\d-\d\d)', item)
            store = re.search(r"<a [^>]*>(.*?)</a>", item, re.S)
            if amount and day and store:
                note = text(re.sub(r"<a .*?</a>", "", item, count=1, flags=re.S))
                variant = re.search(r"\d+\s*GB(?:\s*(?:RAM)?\s*[/+]\s*\d+\s*(?:GB|TB))?", note)
                return [int(amount.group(1).replace(",", "")), re.sub(r"[₹\d,:]+", "", text(store.group(1))).strip(),
                        day.group(1), variant.group(0) if variant else ""]
        return None
    found = []
    for variant in observations or []:
        for offer in variant.get("offers", []):
            if offer.get("price") and offer.get("availability") == "in_stock":
                found.append([int(offer["price"]), str(offer["retailer"]).title(),
                              str(offer["observed_at"])[:10], 
                              re.sub(r"^RAM not stated / ", "", str(variant.get("variant") or "").split(" · ")[0])[:60]])
    if chooser and chooser.get("price") and chooser.get("price_checked"):
        found.append([int(chooser["price"]), chooser.get("retailer") or "", str(chooser["price_checked"])[:10], ""])
    if not found:
        return None
    newest = max(row[2] for row in found)
    return min((row for row in found if row[2] == newest), key=lambda row: row[0])


def _store_checks() -> dict[str, list]:
    """Dated store checks kept for the 5G answers, so lists and phone pages never show an older amount than those answers."""
    from python.fiveg_30000_evidence import OBSERVED
    saved = json.loads((Path(__file__).resolve().parents[1] / "data/under_30000_store_checks.json").read_text(encoding="utf-8"))
    missing = saved["not_at_pin"]
    away = {key for key in missing["keys"] if key not in saved["checks"] or saved["checks"][key]["date"] <= missing["date"]} | set(saved["unavailable"])
    found = {key: [price, "Flipkart", "2026-12-13", f"{ram} GB RAM / {storage} GB"] for key, (price, ram, storage, *_) in OBSERVED.items() if key not in away}
    found |= {key: [c["price"], c["store"], c["date"], f'{c["ram"]} GB RAM / {c["storage"]} GB'] for key, c in saved["checks"].items() if key not in away}
    for key, c in saved["other_phones"].items():
        found[key] = [c["price"], c["store"], c["date"], (f'{c["ram"]} GB RAM / ' if c.get("ram") else "") + f'{c["storage"]} GB']
    return found


def _sheet(markup: str) -> dict[str, str]:
    """Every published specification row on a phone's own page."""
    rows = {}
    for label, value in re.findall(r"<li><span>(.*?)</span>\s*<strong>(.*?)</strong></li>", markup, re.S):
        label, value = text(label), text(value)
        value = re.sub(r",? as listed by [^.;]+", "", value).rstrip(". ")
        if label and value and label not in rows and len(rows) < 45:
            rows[label] = _short(value, 170)
    return rows


def _table(markup: str) -> dict[str, str]:
    start = markup.find("<table")
    tables = re.findall(r"<table[^>]*(?:spec-table|cr-compare-table|eb-table)[^>]*>(.*?)</table>", markup, re.S) if start >= 0 else []
    rows = {}
    body = re.sub(r"<thead.*?</thead>", "", tables[0], flags=re.S) if tables else ""
    for label, value in re.findall(r"<tr><th[^>]*>(.*?)</th>\s*<td[^>]*>(.*?)</td>", body, re.S):
        # Store rows belong to the page's own price table, not to specifications.
        if text(label).lower() not in {"amazon", "flipkart", "croma"}:
            rows[text(label)] = text(value)[:150]
    return rows


def _merge_questions(output: Path, url: str) -> dict:
    result = {}
    english, hindi = questions(page(output, url)), []
    if hindi_url(output, url):
        hindi = questions(page(output, "/hi" + url))
    if english:
        result["qe"] = english[:14]
    if hindi:
        result["qh"] = hindi[:14]
    return result


def _list_rows(output: Path) -> dict[str, dict]:
    """Headline facts and box contents printed on the list of all phones."""
    rows = {}
    for anchor, card in re.findall(r'<article class="repo-phone"[^>]*\bid="([^"]+)"[^>]*>(.*?)</article>', page(output, "/phones/all/"), re.S):
        box = re.search(r"<p>\s*In the box:(.*?)</p>", card, re.S)
        rows[_key(anchor)] = {
            "facts": [(text(a), text(b)) for a, b in re.findall(r"<li><span>(.*?)</span>(.*?)</li>", card, re.S)],
            "box": re.sub(r"[.\s]*(?:Source|Box source)?[.\s]*$", "", text(box.group(1)))[:220] if box else ""}
    return rows


def _news() -> list[dict]:
    """Phones launched or confirmed for India, newest first, then the undated ones."""
    path = Path(__file__).resolve().parents[1] / "data/india_upcoming_phones.json"
    rows = [{"n": m["name"], "d": m.get("launch_date") or "", "w": m.get("launch_window") or "", "u": "/phones/upcoming-india/"}
            for m in json.loads(path.read_text(encoding="utf-8"))["models"]]
    known = {_key(row["n"]) for row in rows}
    rows += [dict(row, w="") for row in launches() if _key(row["n"]) not in known]
    return sorted(rows, key=lambda row: row["d"], reverse=True)


def guide_rows(markup: str) -> list:
    """Some buyer pages answer the heading in a lead paragraph instead of an FAQ."""
    rows = questions(markup, full=True)
    if not rows:
        heading = re.search(r"<h1\b[^>]*>(.*?)</h1>", markup, re.S)
        lead = re.search(r'<p class="(?:cr-answer|answer-lead)">(.*?)</p>', markup, re.S)
        if not lead:
            lead = re.search(r'<section id="answer-quick"[^>]*>\s*<h2>[^<]*</h2>\s*<p>(.*?)</p>', markup, re.S)
        if heading and lead and QUESTION.search(text(heading[1])):
            rows.append([text(heading[1]), text(lead[1])])
    # Only the explanatory paragraph belongs in a spoken answer. Skip the table.
    for section in re.findall(r'<section id="(?:cwq-new|cwq-models)">(.*?)</section>', markup, re.S):
        heading = re.search(r"<h2>(.*?)</h2>", section, re.S)
        paragraph = re.search(r"<p>(.*?)</p>", section, re.S)
        if heading and paragraph and QUESTION.search(text(heading[1])):
            rows.append([text(heading[1]), text(paragraph[1])])
    return rows


def guide_questions(output: Path, conflicts: list | None = None) -> dict:
    """Read only current, public answers. A question that needs page context
    (e.g. 'Do these phones come with a charger?') cannot pick an arbitrary page.
    """
    patterns = ("index.html", "seo/*.html", "guides/index.html", "guides/*/index.html",
                "answers/index.html", "answers/*/index.html", "compare/index.html",
                "tvs/index.html", "tvs/how-to-choose/index.html", "tvs/*-inch/index.html",
                "tvs/tv-size-calculator/index.html", "accessories/index.html",
                "accessories/*/index.html", "accessories/earbuds-20/*/index.html")
    general = {}
    for prefix, bucket in (("", "qe"), ("hi/", "qh")):
        by_question, ambiguous = {}, set()
        for pattern in patterns:
            for path in sorted(output.glob(prefix + pattern)):
                markup = path.read_text(encoding="utf-8")
                if NOINDEX.search(markup) or re.search(r'http-equiv=["\x27]refresh', markup, re.I):
                    continue
                url = "/" + path.relative_to(output).as_posix().removesuffix("index.html")
                for q, a in guide_rows(markup):
                    key = q.casefold().rstrip("?？").strip()
                    if key in by_question and by_question[key][1] != a:
                        ambiguous.add(key)
                    by_question.setdefault(key, [q, a, url])
        if conflicts is not None:
            conflicts.extend(by_question[key][0] for key in sorted(ambiguous))
        general[bucket] = [row for key, row in by_question.items() if key not in ambiguous]
    return general


def adapter_records(output: Path) -> dict:
    """Read only the pack facts printed beside the same model on both guides."""
    def records(route):
        result = {}
        for tag, url in re.findall(r'(<span id="box-[^>]+>)\s*<a href="([^"]+)"', page(output, route)):
            attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
            state = attrs.get("data-box-state")
            if state not in ("yes", "no", "unlisted"):
                continue
            jump = attrs["id"]
            watts = attrs.get("data-box-watts", "") if state == "yes" else ""
            limit = attrs.get("data-box-limit", "")
            key = url[3:] if url.startswith("/hi/") else url
            if key in result or not re.fullmatch(r"box-[a-z0-9-]+", jump):
                raise ValueError(f"Ambiguous charger-guide entry: {key}")
            result[key] = {"state": state, "jump": jump, "watts": watts, "limit": limit}
        return result
    packs = records("/guides/charger-in-box/")
    if not packs or packs != records("/hi/guides/charger-in-box/"):
        raise ValueError("Check charger guide model, inclusion and wattage in both languages")
    return packs


def refresh_guides(output: Path) -> dict:
    """Phone data feeds the page builders. Re-read FAQs only after they finish."""
    from datetime import date
    from python.search_questions import recent_quote
    from python.tv_size_calculator import SIZES, SIZE_FACTOR
    target = output / ROUTE
    knowledge = json.loads(target.read_text(encoding="utf-8"))
    today = date.today()
    packs = adapter_records(output)
    for phone in knowledge["phones"]:
        if phone["u"] in packs:
            phone["pack"] = packs[phone["u"]]
        if phone.get("p"):
            phone["budgetOk"] = recent_quote(phone, today)
    conflicts = []
    knowledge["general"] = guide_questions(output, conflicts)
    knowledge["clarify"] = conflicts
    knowledge["tvSizing"] = {"sizes": SIZES, "factor": SIZE_FACTOR}
    target.write_text(json.dumps(knowledge, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    return {k: len(rows) for k, rows in knowledge["general"].items()}


def collect(output: Path) -> dict:
    data = output / "data"
    directory = json.loads((data / "phone_directory.json").read_text(encoding="utf-8"))["phones"]
    chooser = {row["name"]: row for row in json.loads((data / "phone_chooser.json").read_text(encoding="utf-8"))["phones"]}
    observations = json.loads((data / "retailer_price_observations.json").read_text(encoding="utf-8"))["models"]
    cards = _specifications(output)
    # The list of all phones carries the newest dated store check for each model.
    listed = {}
    for anchor, block in re.findall(r'<article class="repo-phone" id="([^"]+)".*?<p class="repo-price"[^>]*>(.*?)</p>',
                                    re.sub(r"</article>", "</article>\n", page(output, "/phones/all/")).replace("\n", " \n")):
        words = text(block)
        amount, day = re.search(r"₹([\d,]+)", words), re.search(r"\d{4}-\d\d-\d\d", block)
        store = re.search(r"\b(Flipkart|Amazon|Croma|Reliance Digital|Vijay Sales)\b", words)
        variant = re.search(r"\d+ GB RAM / \d+ [GT]B", words)
        if amount and day and store:
            listed[anchor] = [int(amount.group(1).replace(",", "")), store.group(1), day.group(0), variant.group(0) if variant else ""]

    phones, checks = [], _store_checks()
    for key, entry in sorted(directory.items()):
        url = entry["url"]
        own = "#" not in url
        markup = page(output, url) if own else ""
        row = {"n": entry["name"], "b": entry["brand"], "u": url}
        facts = cards.get(key)
        if facts is None:
            wanted = _key(entry["name"])
            facts = next((v for k, v in cards.items() if _key(k.replace("|", " ")) == wanted), {})
        if facts:
            row["s"] = facts
        price = _price(markup, observations.get(key, []), chooser.get(entry["name"]))
        shown = listed.get(re.sub(r"[^a-z0-9]+", "-", entry["name"].lower().replace("+", " plus ")).strip("-"))
        # One rule everywhere: the newest check, the lowest price of that day, and its memory version when known.
        for other in (shown, checks.get(key)):
            if other and (not price or (other[2], -other[0], bool(other[3])) > (price[2], -price[0], bool(price[3]))):
                price = other
        # An amount older than the day the phone was seen sold out is not a price to buy at.
        if key in SOLD_OUT and (not price or price[2] <= sold_out_on(key)):
            price, row["o"] = None, [SOLD_OUT[key][0], sold_out_on(key), "{} GB + {} GB".format(*SOLD_OUT[key][1:3]) if SOLD_OUT[key][1] else f"{SOLD_OUT[key][2]} GB"]
        if price:
            row["p"] = price
        if own:
            hindi = page(output, hindi_url(output, url)) if hindi_url(output, url) else ""
            if hindi:
                row["h"] = 1
            for short, source in (("e", markup), ("i", hindi)):
                if _verdict(source):
                    row["v" + short] = _verdict(source)
                if _highlights(source):
                    row["l" + short] = _highlights(source)
                if any(_decisions(source)):
                    row["d" + short] = _decisions(source)
            if _sheet(markup):
                row["x"] = _sheet(markup)
            row.update(_merge_questions(output, url))
        phones.append(row)

    # Two catalogue keys can name one phone; keep the fuller record.
    unique: dict[str, dict] = {}
    for row in phones:
        name = re.sub(r"\s+", " ", row["n"].lower())
        kept = unique.get(name)
        if kept is None or len(json.dumps(row)) > len(json.dumps(kept)):
            unique[name] = row
    phones = list(unique.values())
    # What a page or feed states in words counts as known: "6,000 mAh typical"
    # answers a battery question, a filter and a comparison alike.
    feed, printed, checked = feed_rows(output, _key), _list_rows(output), hand_checked()
    for row in phones:
        key = _key(row["n"])
        facts = complete(row, printed.get(key, {}).get("facts", []), feed.get(key, []))
        for field, value in checked.get(key, {}).items():
            facts.setdefault(field, value)
        network = facts.get("net") or ("5G" if re.search(r"\b5G\b", row["n"]) else "")
        if network:
            facts["net"] = network
        if facts:
            row["s"] = facts
        box = printed.get(key, {}).get("box")
        if box and not any("box" in label.lower() for label in row.get("x", {})):
            row.setdefault("x", {})["In the box"] = box

    index = json.loads((data / "home_search_index.json").read_text(encoding="utf-8"))
    tvs = []
    for item in index:
        if item["k"] != "tv":
            continue
        markup = page(output, item["u"])
        rows = _table(markup)
        if not rows:
            continue
        tv = {"n": item["n"], "u": item["u"], "s": rows, "t": item.get("t", "")}
        if hindi_url(output, item["u"]):
            tv["h"] = 1
        tv.update(_merge_questions(output, item["u"]))
        tvs.append(tv)

    buds = []
    for path in sorted((output / "accessories").glob("**/index.html")):
        route = "/" + path.parent.relative_to(output).as_posix() + "/"
        if not re.search(r"/(?:eb\d+|oneplus-buds-3)/$", route):
            continue
        markup = path.read_text(encoding="utf-8")
        name = text(re.search(r"<h1[^>]*>(.*?)</h1>", markup, re.S).group(1))
        name = re.sub(r"\s*(?:specifications?|specs|:|—|-\s).*$", "", name, flags=re.I)
        rows = _table(markup)
        if rows:
            buds.append({"n": name, "u": route, "s": rows, **_merge_questions(output, route)})

    terms = []
    for term in glossary_entries():
        if not page(output, term["u"]):
            raise RuntimeError(f"Assistant glossary links a missing page: {term['u']}")
        if hindi_url(output, term["u"]):
            term["h"] = 1
        terms.append(term)
    return {
        "mode": MODE,
        "phones": phones, "tvs": tvs, "buds": buds, "terms": terms,
        "diff": [[a, b, hi, en] for (a, b), (hi, en) in DIFFERENCES.items()],
        "site": [{"id": i, "a": [x.strip().lower() for x in a.split(",")], "hi": hi, "en": en, "u": u}
                 for i, a, hi, en, u in SITE],
        "general": guide_questions(output),
        "news": _news(),
    }


def publish(output: Path) -> dict:
    knowledge = collect(output)
    counts = {key: len(knowledge[key]) for key in ("phones", "tvs", "buds", "terms")}
    counts["phones_with_facts"] = sum("s" in row or "le" in row for row in knowledge["phones"])
    counts["questions"] = (sum(len(r.get(k, [])) for g in ("phones", "tvs", "buds") for r in knowledge[g] for k in ("qe", "qh"))
                           + sum(map(len, knowledge["general"].values())))
    floor = {"phones": 250, "phones_with_facts": 200, "tvs": 50, "buds": 18, "terms": 80, "questions": 500}
    short = {k: counts[k] for k, need in floor.items() if counts[k] < need}
    if short:
        raise RuntimeError(f"Assistant knowledge lost published facts: {short}")
    target = output / ROUTE
    target.write_text(json.dumps(knowledge, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    counts["bytes"] = target.stat().st_size
    return counts

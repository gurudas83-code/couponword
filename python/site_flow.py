"""Final pass that makes the finished pages behave like one site.

* one menu, one breadcrumb line and one English/Hindi switch on every page
* one list of all phones, in both languages, with filters and comparison
* duplicate pages forward to the page we keep; no old address breaks
* a Hindi home page, so Hindi readers are never dropped on an English one

It only rearranges published facts. Specifications, prices and answers are
written by the earlier steps and are not changed here.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

from python.assistant_knowledge import collect
from python.phone_list_facts import _key, complete, feed_rows, fill_sources
from python.retailer_link_registry import affiliate_url

SITE = "https://coupon-world.in"
VERSION = "20261223e"
CSS = f'<link rel="stylesheet" href="/assets/cw-site-nav.css?v={VERSION}">'
JS = f'<script defer src="/assets/cw-site-nav.js?v={VERSION}"></script>'
ALL, ALL_HI = "/phones/all/", "/hi/phones/all/"

# Old address -> the page that answers the same need. Edit here to undo one.
FORWARD = {
    "/seo/best-phone-under-15000-5g.html": "/phones/under-15000/",
    "/seo/best-phone-under-15000-in-india.html": "/phones/under-15000/",
    "/seo/mobile-under-10000-to-15000-5g.html": "/phones/under-15000/",
    "/seo/best-5g-phone-under-15000-8gb-ram-256gb-rom.html": "/phones/under-15000/",
    "/seo/mobiles-under-15000-reliance-digital.html": "/phones/under-15000/",
    "/phones/india-sales-coverage-2026/": ALL,
    "/phones/india-market-demand-q3-2026/": ALL,
    "/seo/india-smartphone-search-demand.html": ALL,
    "/tvs/india-50/": "/tvs/",
    "/guides/wireless-audio-buying-guide/": "/guides/earbuds-buying-guide/",
    "/hi/budgets/": ALL_HI,
}
PHONE_FOLDERS = ("/phones/india-sales-coverage-2026/", "/phones/india-market-demand-q3-2026/",
                 "/phones/new-india-mobiles/")

MENU = {
    "en": (("phones", "Phones", "/phones/"), ("compare", "Compare", "/compare/"), ("tvs", "TVs", "/tvs/"),
           ("earbuds", "Earbuds", "/accessories/earbuds-20/"), ("guides", "Guides", "/guides/"),
           ("answers", "Questions", "/answers/")),
    "hi": (("phones", "फ़ोन", ALL_HI), ("compare", "तुलना", "/hi/compare/"), ("tvs", "टीवी", "/hi/tvs/"),
           ("earbuds", "ईयरबड्स", "/hi/guides/earbuds-buying-guide/"), ("guides", "गाइड", "/hi/guides/phone-budget-guides/"),
           ("answers", "सवाल-जवाब", "/hi/answers/")),
}
TABS = {
    "en": (("All phones", ALL), ("By budget", "/guides/phone-budget-guides/"), ("New", "/phones/new-india-mobiles/"),
           ("Upcoming", "/phones/upcoming-india/"), ("Top 30", "/seo/top-30-phone-research-india.html"),
           ("Compare", "/compare/")),
    "hi": (("सभी फ़ोन", ALL_HI), ("बजट से चुनें", "/hi/guides/phone-budget-guides/"), ("50 पूरे स्पेक्स", "/hi/phones/"),
           ("30 खास फ़ोन", "/hi/seo/top-30-phone-research-india.html"), ("तुलना", "/hi/compare/")),
}
# Pages that carry the phone-section strip besides those listed in TABS.
TAB_PAGES = {"/phones/", "/phones/under-15000/", "/phones/under-25000/", "/hi/phones/under-25000/"}
BUDGETS = ((0, 10000), (10000, 15000), (15000, 20000), (20000, 25000), (25000, 30000), (30000, 40000), (40000, 60000), (60000, 400000))

esc = html.escape


def _file(root: Path, route: str) -> Path:
    path = route.lstrip("/")
    return root / path / "index.html" if route.endswith("/") or not path else root / path


def _route(root: Path, path: Path) -> str:
    return "/" + path.relative_to(root).as_posix().removesuffix("index.html")


def _plain(markup: str) -> str:
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", markup))).strip()


def _is_forward(markup: str) -> bool:
    return bool(re.search(r"http-equiv=[\"']?refresh", markup, re.I))


def _anchors(root: Path) -> dict[str, str]:
    """Model key -> its anchor on the list of all phones."""
    return {_key(i): i for i in re.findall(r'<article class="repo-phone" id="([^"]+)"', _file(root, ALL).read_text("utf-8"))}


def forwards(root: Path, phones: list[dict]) -> dict[str, str]:
    result = {k: v for k, v in FORWARD.items() if _file(root, k).is_file()}
    for path in (root / "hi/budgets").glob("*/index.html"):
        cap = int(path.parent.name)
        match = next((b for b in BUDGETS if b[0] < cap <= b[1]), BUDGETS[-1])
        result[f"/hi/budgets/{cap}/"] = f"{ALL_HI}#budget={match[0]}-{match[1]}"
    def settled(url: str) -> str:
        """Where an address in the phone directory really ends today."""
        old = re.search(r'http-equiv=["\']?refresh["\']?[^>]*url=([^"\'>]+)', _file(root, url.split("#")[0]).read_text("utf-8"), re.I)
        return html.unescape(old.group(1)).removeprefix(SITE) if old else url

    # A short Hindi sheet gives way to the phone's full Hindi page.
    full = {_key(p.parent.name): _route(root, p) for p in sorted((root / "hi/phones").glob("*/index.html"))}
    for path in sorted((root / "hi/phones/model-specs").glob("*/index.html")):
        if _key(path.parent.name) in full:
            result[_route(root, path)] = full[_key(path.parent.name)]
    keep = {_key(row["n"]): settled(row["u"]) for row in phones}
    kept = set(keep.values())
    for folder in PHONE_FOLDERS:
        for path in sorted(_file(root, folder).parent.glob("*/index.html")):
            route, markup = _route(root, path), path.read_text("utf-8")
            if route in kept or _is_forward(markup) or "noindex" not in markup:
                continue
            key = _key(path.parent.name)
            # Only a page may replace a page; a line in the list never does.
            if key in keep and "#" not in keep[key]:
                result[route] = keep[key]
    return result


CARRY = ("buyer-verdict", "buyer-comparison", "india-sales-rank", "india-store-checks", "india-buyer-questions", "buyer-faq")


def carry_over(root: Path, old: str, new: str) -> None:
    """Before a duplicate phone page forwards, move over advice only it had."""
    if "#" in new or not old.startswith("/phones/") or old.count("/") != 4:
        return
    source, target = _file(root, old).read_text("utf-8"), _file(root, new)
    kept = target.read_text("utf-8")
    extra = ""
    # The ₹15,000 pages are laid out by hand; they take only the sales note.
    for name in CARRY if "/under-15000/" not in new else ("india-sales-rank",):
        block = re.search(rf'<section\b[^>]*\bid="{name}"[^>]*>(?:(?!<section\b).)*?</section>', source, re.S)
        if block and f'id="{name}"' not in kept:
            extra += block.group(0)
    if extra:
        at = kept.rfind("</article>") if "</article>" in kept else kept.rfind("</main>")
        target.write_text(kept[:at] + extra + kept[at:], "utf-8")


def _write_forward(root: Path, old: str, new: str) -> None:
    hindi = old.startswith("/hi/")
    canonical = SITE + new.split("#")[0]
    word = "यह पेज यहाँ चला गया है" if hindi else "This page has moved here"
    _file(root, old).write_text(
        f'<!DOCTYPE html><html lang="{"hi-IN" if hindi else "en-IN"}"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{word} | Coupon World</title>'
        f'<meta name="robots" content="noindex,follow"><link rel="canonical" href="{canonical}">'
        f'<meta http-equiv="refresh" content="0; url={esc(new)}"></head>'
        f'<body><h1>{word}</h1><p><a href="{esc(new)}">{canonical.removeprefix("https://")}</a></p></body></html>\n', "utf-8")


# --- one list of all phones -------------------------------------------------
def _attributes(row: dict | None, card: str, feed: list[tuple[str, str]] = ()) -> str:
    printed = [(_plain(a), _plain(b)) for a, b in re.findall(r"<li><span>(.*?)</span>(.*?)</li>", card, re.S)]
    facts = complete(row, printed, list(feed))
    values = {k: facts.get(k) for k in ("mah", "hz", "w", "inch", "chip", "main", "uw", "front", "ip", "sec")}
    if facts.get("ois"):
        values["ois"] = "1" if str(facts["ois"]).lower().startswith("yes") else "0" if str(facts["ois"]).lower().startswith("no") else None
    price = re.search(r'<p class="repo-price"[^>]*>(.*?)</p>', card, re.S)
    if price:
        words = _plain(price.group(1))
        amount, day = re.search(r"₹([\d,]+)", words), re.search(r"\d{4}-\d\d-\d\d", price.group(1))
        if amount:
            values["price"] = int(amount.group(1).replace(",", ""))
            variant = re.search(r"\d+ GB RAM / \d+ [GT]B", words)
            values["price-note"] = " · ".join(filter(None, [variant.group(0) if variant else "", day.group(0) if day else ""]))
    values["words"] = " ".join(str(facts.get(k, "")) for k in ("chip", "panel", "net", "ip")).strip()
    return "".join(f' data-{k}="{esc(str(int(v) if isinstance(v, float) and v.is_integer() else v))}"' for k, v in values.items() if v not in (None, ""))


def _tools(hindi: bool) -> str:
    t = (lambda en, hi: hi) if hindi else (lambda en, hi: en)
    inr = lambda n: f"₹{n:,}" if n < 100000 else "₹" + f"{n // 100000},{n % 100000:05d}"[:-3] + "," + f"{n % 1000:03d}"
    budget = "".join(f'<option value="{a}-{b}">' + (t(f"Under {inr(b)}", f"{inr(b)} से कम") if not a else t(f"Above {inr(a)}", f"{inr(a)} से ऊपर") if b > 300000 else f"{inr(a)} – {inr(b)}") + "</option>" for a, b in BUDGETS)
    needs = (("battery", "6000 mAh or bigger battery", "6000 mAh या बड़ी बैटरी"), ("fast", "45 W or faster charging", "45 W या तेज़ चार्जिंग"),
             ("smooth", "120 Hz or smoother screen", "120 Hz या ज़्यादा स्क्रीन"), ("ois", "Steady camera (OIS)", "OIS वाला कैमरा"),
             ("water", "IP67, IP68 or IP69", "IP67, IP68 या IP69"), ("updates", "5+ years of security updates", "5+ साल सिक्योरिटी अपडेट"))
    sorts = (("price", "Lowest price seen", "कम दाम पहले"), ("mah", "Biggest battery", "बड़ी बैटरी पहले"), ("w", "Fastest charging", "तेज़ चार्जिंग पहले"))
    options = lambda rows: "".join(f'<option value="{k}">{t(en, hi)}</option>' for k, en, hi in rows)
    return (f'<div class="cwl-tools" role="search" aria-label="{t("Filter phones", "फ़ोन छाँटें")}">'
            f'<label class="cwl-wide repo-search">{t("Find a phone", "फ़ोन खोजें")} <input id="repo-query" type="search" placeholder="Galaxy A56, Redmi Note 14, iPhone 17" autocomplete="off"></label>'
            f'<label>{t("Budget", "बजट")} <select id="cwl-budget"><option value="">{t("Any budget", "कोई भी")}</option>{budget}</select></label>'
            f'<label>{t("Must have", "क्या ज़रूरी है")} <select id="cwl-need"><option value="">{t("Anything", "कुछ भी")}</option>{options(needs)}</select></label>'
            f'<label>{t("Sort by", "क्रम")} <select id="cwl-sort"><option value="">{t("Brand", "ब्रांड")}</option>{options(sorts)}</select></label>'
            f'<button type="button" id="cwl-reset">{t("Clear filters", "फ़िल्टर हटाएँ")}</button></div>')


def _hindi_card(card: str, root: Path) -> str:
    for en, hi in (("Processor", "प्रोसेसर"), ("Display", "स्क्रीन"), ("Battery", "बैटरी"), ("Main camera", "मुख्य कैमरा"), ("Network", "नेटवर्क"), ("Source", "स्रोत")):
        card = card.replace(f"<span>{en}</span>", f"<span>{hi}</span>")
    card = re.sub(r"(\d) ?-?inch\b", r"\1 इंच", card)
    card = re.sub(r"<details.*?</details>|<p class=\"cw-launch-price\">.*?</p>", "", card, flags=re.S)

    def price(match: re.Match) -> str:
        block = match.group(0)
        amount, link, day = re.search(r"₹[\d,]+", block), re.search(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', block, re.S), re.search(r"\d{4}-\d\d-\d\d", block)
        variant = re.search(r"\d+ GB RAM / \d+ [GT]B", _plain(block))
        store = re.search(r"\b(Flipkart|Amazon|Croma|Reliance Digital|Vijay Sales|[A-Z]\w+ India)\b", _plain(block))
        if not amount or not day:
            return ""
        parts = [f"<strong>{amount.group(0)}</strong>", variant.group(0) if variant else ""]
        if store:
            parts.append(f'<a rel="nofollow noopener noreferrer" href="{link.group(1)}">{store.group(0)}</a>' if link else store.group(0))
        parts.append(f'<time datetime="{day.group(0)}">{day.group(0)}</time> को देखा')
        return '<p class="repo-price">' + " · ".join(filter(None, parts)) + "। आज का दाम दुकान पर देखें।</p>"

    card = re.sub(r'<p class="repo-price".*?</p>', price, card, flags=re.S)
    card = (card.replace("Sold out: last listed at", "अभी बिक चुका है। पिछली बार लिखा दाम:").replace(" GB storage ·", " GB स्टोरेज ·")
            .replace(">Flipkart listing</a>", ">Flipkart</a>").replace(" Dec 2026</time></p>", " दिसंबर 2026</time></p>"))

    # Phones that so far have only a short Hindi sheet.
    name = re.search(r'id="([^"]+)"', card).group(1)
    sheet = next((r for r in (f"/hi/phones/model-specs/{p.parent.name}/" for p in sorted((root / "hi/phones/model-specs").glob("*/index.html"))) if _key(r.rstrip("/").rsplit("/", 1)[-1]) == _key(name)), "")
    if sheet and not _file(root, "/hi" + (re.search(r'class="repo-open" href="(/phones/[^"#]+)"', card) or ["", "/-/"])[1]).is_file():
        card = re.sub(r"<h3>(?:<a [^>]*>)?([^<]+)(?:</a>)?</h3>", rf'<h3><a href="{sheet}">\1</a></h3>', card, count=1)
        card = re.sub(r'<a class="repo-open" href="[^"]*">[^<]*</a>', f'<a class="repo-open" href="{sheet}">पूरे स्पेक्स देखें →</a>', card, count=1)

    def own(match: re.Match) -> str:
        return f'href="/hi{match.group(1)}"' if _file(root, "/hi" + match.group(1)).is_file() else match.group(0)

    card = re.sub(r'href="(/phones/[^"#]+)"', own, card)
    card = card.replace('>All photos</a>', '>सभी फ़ोटो देखें</a>')
    card = card.replace("Specifications are being checked against the maker's page", "स्पेसिफिकेशन कंपनी के पेज से मिलाए जा रहे हैं")
    card = card.replace("Specifications are being checked against the maker’s page", "स्पेसिफिकेशन कंपनी के पेज से मिलाए जा रहे हैं")
    card = card.replace("Store listing:", "दुकान की लिस्टिंग:").replace("Before bank discounts; verify your PIN and checkout total.", "बैंक छूट से पहले का दाम; अपना PIN और कुल रकम जाँचें।")
    return card.replace("Full specifications →", "पूरे स्पेक्स देखें →").replace("Open in phone search →", "फ़ोन खोज में खोलें →")


def adopt_pages(root: Path, phones: list[dict]) -> dict[str, str]:
    """A phone the directory lists without a page may already have one: use it."""
    found = {}
    for folder in PHONE_FOLDERS:
        for path in sorted(_file(root, folder).parent.glob("*/index.html")):
            if not _is_forward(path.read_text("utf-8")):
                found.setdefault(_key(path.parent.name), _route(root, path))
    detail = {_key(row["n"]): found[_key(row["n"])] for row in phones if "#" in row["u"] and _key(row["n"]) in found}
    target = root / "data/phone_directory.json"
    directory = json.loads(target.read_text("utf-8"))
    for entry in directory["phones"].values():
        if "#" in entry["url"]:
            entry["url"] = detail.get(_key(entry["name"]), entry["url"])
    target.write_text(json.dumps(directory, ensure_ascii=False, separators=(",", ":")) + "\n", "utf-8")
    return detail


def _headline_facts(card: str, row: dict | None, source: str) -> str:
    """Show every known headline fact on the card, in one order, with its source if added by hand."""
    facts, block = (row or {}).get("s", {}), re.search(r'<ul class="repo-facts">(.*?)</ul>', card, re.S)
    if not block or not facts:
        return card
    shown = dict(re.findall(r"<li><span>(.*?)</span>\s*(.*?)</li>", block.group(1), re.S))
    number = lambda v: f"{float(v):g}"
    size = f'{number(facts["inch"])} inch' if facts.get("inch") else ""
    rate = f'{number(facts["hz"])} Hz' if facts.get("hz") else ""
    ready = {"Processor": esc(str(facts.get("chip") or "")), "Display": ", ".join(filter(None, [size, rate])) if size else "",
             "Battery": f'{int(facts["mah"]):,} mAh' if facts.get("mah") else "", "Main camera": f'{number(facts["main"])} MP' if facts.get("main") else "",
             "Network": "5G" if "5G" in str(facts.get("net") or "") else ""}
    if "Processor speed" in shown:
        ready.pop("Processor")
    order = ["Processor", "Processor speed", "Display", "Battery", "Main camera", "Network"]
    lines = {**{k: v for k, v in ready.items() if v}, **shown}
    if set(lines) <= {"Network"}:  # "5G" in a name is not a specification sheet
        return card
    items = "".join(f"<li><span>{k}</span> {lines[k]}</li>" for k in sorted(lines, key=lambda k: order.index(k) if k in order else 9))
    if source:
        host = urlsplit(source).hostname.removeprefix("www.")
        # An Amazon page is a paid link wherever it appears, so it carries our tag and says so.
        amazon = host == "amazon.in"
        link, rel = (affiliate_url(source, "amazon"), "sponsored nofollow noopener noreferrer") if amazon else (source, "nofollow noopener noreferrer")
        items += f'<li><span>Source</span> <a href="{esc(link)}" rel="{rel}">{esc(host)}</a></li>'
    return card.replace(block.group(0), f'<ul class="repo-facts">{items}</ul>', 1)


def _newest_price(card: str, row: dict | None) -> str:
    """Show the newest recorded price, the same one the assistant gives."""
    known = (row or {}).get("p")
    if not known:
        return card
    amount, store, day, variant = known
    old = re.search(r'<p class="repo-price"([^>]*)>(.*?)</p>', card, re.S)
    if old:
        seen, dated = re.search(r"₹([\d,]+)", _plain(old.group(2))), re.search(r"\d{4}-\d\d-\d\d", old.group(2))
        if seen and dated and (dated.group(0), -int(seen.group(1).replace(",", ""))) >= (day, -amount):
            return card
    digits = str(amount)
    shown = digits if len(digits) < 4 else re.sub(r"(?<=\d)(?=(?:\d\d)+$)", ",", digits[:-3]) + "," + digits[-3:]
    text = " · ".join(filter(None, [f"<strong>₹{shown}</strong>", esc(variant), esc(store), f'<time datetime="{day}">{day}</time>',
                                    "Recorded price only. Confirm stock, delivery PIN and final total at the store."]))
    fresh = f'<p class="repo-price"{old.group(1) if old else ""}>{text}</p>'
    return card.replace(old.group(0), fresh, 1) if old else re.sub(r'(<a class="repo-open")', lambda m: fresh + m.group(1), card, count=1)


def phone_lists(root: Path, phones: list[dict], detail: dict[str, str]) -> int:
    path = _file(root, ALL)
    markup = path.read_text("utf-8")
    facts = {_key(row["n"]): row for row in phones}
    feed, sources = feed_rows(root, _key), fill_sources()
    cards = 0

    def tag(match: re.Match) -> str:
        nonlocal cards
        cards += 1
        card = match.group(0)
        row = facts.get(_key(match.group(1)))
        page_url = detail.get(_key(match.group(1)))
        if page_url and 'class="repo-open" href="/#' in card:
            card = re.sub(r"<h3>([^<]+)</h3>", rf'<h3><a href="{page_url}">\1</a></h3>', card, count=1)
            card = re.sub(r'<a class="repo-open" href="/#[^"]*">[^<]*</a>', f'<a class="repo-open" href="{page_url}">Full specifications →</a>', card, count=1)
        card = _headline_facts(_newest_price(card, row), row, sources.get(_key(match.group(1)), ""))
        return card.replace(" data-name=", _attributes(row, card, feed.get(_key(match.group(1)), ())) + " data-name=", 1)

    markup = re.sub(r'<article class="repo-phone" id="([^"]+)".*?</article>', tag, markup, flags=re.S)
    # The homepage total follows the finished list.
    described = cards - markup.count("Specifications are being checked")
    home = _file(root, "/")
    text, found = re.subn(r"(<strong>)\d+(</strong><span>With sourced specifications</span>)", rf"\g<1>{described}\2", home.read_text("utf-8"))
    if found != 1:
        raise RuntimeError("Homepage specification total not found")
    home.write_text(text, "utf-8")
    if cards < 250:
        raise RuntimeError(f"All-phones list lost cards: {cards}")
    note = re.search(r"<p id='ip-reading-note'>.*?</p>", markup, re.S)
    markup = markup.replace(note.group(0), "", 1) if note else markup
    markup = re.sub(r'<nav class="repo-shortcuts".*?</nav>', "", markup, count=1, flags=re.S)
    markup = re.sub(r'<label class="repo-search">.*?</label>', "@@TOOLS@@", markup, count=1, flags=re.S)
    markup = re.sub(r"<h1>.*?</h1>", f"<h1>All {cards} phones in one list</h1>", markup, count=1, flags=re.S)
    markup = re.sub(r'<p class="repo-lead">.*?</p>', '<p class="repo-lead">Pick a budget or a must-have, or type a name. Tick two or three phones to compare them side by side. Specifications come from the makers; a price shows the store and the date we saw it.</p>', markup, count=1, flags=re.S)
    markup = re.sub(r'<script>\(function\(\)\{var q=document\.getElementById\("repo-query"\).*?</script>', f'<script defer src="/assets/cw-phone-list.js?v={VERSION}"></script>', markup, count=1, flags=re.S)
    first = markup.index('<section class="repo-brand"')
    markup = markup[:first] + '<div class="repo-grid cwl-flat" hidden></div>' + markup[first:]
    end = markup.index('<p class="repo-note">')
    markup = markup[:end] + '<button type="button" class="cwl-more" hidden>Show more phones</button>' + (note.group(0) if note else "") + markup[end:]
    if "cw-phone-list.js" not in markup or "@@TOOLS@@" not in markup:
        raise RuntimeError("All-phones page layout changed; site_flow cannot add filters")
    alternates = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{u}">' for l, u in (("en-IN", ALL), ("hi-IN", ALL_HI), ("x-default", ALL)))
    markup = re.sub(r'<link rel="alternate" hreflang=[^>]*>', "", markup).replace("</head>", alternates + "</head>", 1)
    template = markup
    path.write_text(markup.replace("@@TOOLS@@", _tools(False)), "utf-8")

    # Same list in Hindi; model names and figures stay as the source gives them.
    hindi = template.replace("@@TOOLS@@", _tools(True))
    hindi = re.sub(r'<article class="repo-phone".*?</article>', lambda m: _hindi_card(m.group(0), root), hindi, flags=re.S)
    title, lead = f"सभी {cards} फ़ोन एक ही लिस्ट में", "बजट या ज़रूरत चुनें, या फ़ोन का नाम लिखें। दो-तीन फ़ोन पर निशान लगाकर आमने-सामने तुलना करें। स्पेसिफिकेशन कंपनी के पेज से हैं; दाम के साथ दुकान और देखने की तारीख लिखी है।"
    description = f"भारत के {cards} फ़ोन एक जगह: बजट, बैटरी, चार्जिंग और कैमरे से छाँटें और आमने-सामने तुलना करें।"
    hindi = re.sub(r"<html[^>]*>", '<html lang="hi-IN">', hindi, count=1)
    hindi = re.sub(r"<title>.*?</title>", f"<title>{title}: दाम, बैटरी, कैमरा | Coupon World</title>", hindi, count=1, flags=re.S)
    hindi = re.sub(r"<h1>.*?</h1>", f"<h1>{title}</h1>", hindi, count=1, flags=re.S)
    hindi = re.sub(r'<p class="repo-lead">.*?</p>', f'<p class="repo-lead">{lead}</p>', hindi, count=1, flags=re.S)
    hindi = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*', lambda m: m.group(1) + description, hindi)
    hindi = re.sub(r'(<meta (?:name|property)="(?:og:title|twitter:title)" content=")[^"]*', lambda m: m.group(1) + title, hindi)
    hindi = re.sub(r'(<link rel="canonical" href="|<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + SITE + ALL_HI, hindi)
    hindi = re.sub(r'(<meta property="og:locale" content=")[^"]*', r"\g<1>hi_IN", hindi)
    hindi = re.sub(r'<script type="application/ld\+json">.*?</script>', "", hindi, flags=re.S)
    hindi = re.sub(r'<h2>([^<]+)<small>(\d+) phones?</small></h2>', r"<h2>\1<small>\2 फ़ोन</small></h2>", hindi)
    hindi = re.sub(r"<p id='ip-reading-note'>.*?</p>", "<p id='ip-reading-note'><strong>IP रेटिंग:</strong> यह लैब की जाँच है, वॉटरप्रूफ़ होने की गारंटी नहीं।</p>", hindi, count=1, flags=re.S)
    hindi = re.sub(r'<p class="repo-note">.*?</p>', '<p class="repo-note">लिस्ट ब्रांड और मॉडल के नाम के क्रम में है; यह रैंकिंग नहीं है।</p>', hindi, count=1, flags=re.S)
    hindi = hindi.replace('aria-label="Brands"', 'aria-label="ब्रांड"')
    source = _file(root, "/hi/phones/").read_text("utf-8")
    footer, theirs = re.search(r"<footer.*?</footer>", source, re.S), re.search(r"<footer.*?</footer>", hindi, re.S)
    if footer and theirs:
        hindi = hindi.replace(theirs.group(0), footer.group(0))
    target = _file(root, ALL_HI)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(hindi, "utf-8")
    return cards


def hindi_home(root: Path) -> None:
    shell = _file(root, ALL_HI).read_text("utf-8")
    title, description = "Coupon World हिंदी: फ़ोन, टीवी और ईयरबड्स चुनें", "बजट से फ़ोन, कमरे के हिसाब से टीवी और ज़रूरत के हिसाब से ईयरबड्स चुनें। कंपनी के स्पेसिफिकेशन और तारीख वाले दाम, आसान हिंदी में।"
    head = shell[:shell.index("<body")]
    head = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", head, count=1, flags=re.S)
    head = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*', lambda m: m.group(1) + description, head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:title|twitter:title)" content=")[^"]*', lambda m: m.group(1) + title, head)
    head = re.sub(r'(<link rel="canonical" href="|<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + SITE + "/hi/", head)
    head = re.sub(r'<link rel="alternate" hreflang=[^>]*>', "", head)
    head = head.replace("</head>", "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{u}">' for l, u in (("en-IN", "/"), ("hi-IN", "/hi/"), ("x-default", "/"))) + "</head>", 1)
    grid = lambda rows: '<ul class="cwh-grid">' + "".join(f'<li><a href="{u}">{n}</a></li>' for n, u in rows if _file(root, u.split("#")[0]).is_file()) + "</ul>"
    budgets = [("₹10,000 तक", f"{ALL_HI}#budget=0-10000"), ("₹10,000–15,000", f"{ALL_HI}#budget=10000-15000"), ("₹15,000–20,000", f"{ALL_HI}#budget=15000-20000"),
               ("₹20,000–25,000", f"{ALL_HI}#budget=20000-25000"), ("₹25,000–30,000", f"{ALL_HI}#budget=25000-30000"), ("₹30,000–40,000", f"{ALL_HI}#budget=30000-40000")]
    body = (f'<main id="content" class="cwh"><h1>क्या खरीदना है?</h1><p>नाम लिखें या बजट चुनें। स्पेसिफिकेशन कंपनी के पेज से हैं और हर दाम के साथ देखने की तारीख है।</p>'
            f'<form class="cwh-find" role="search" onsubmit="location.href=\'{ALL_HI}#q=\'+encodeURIComponent(this.q.value);return false"><input name="q" type="search" aria-label="फ़ोन खोजें" placeholder="जैसे Galaxy A56"><button>खोजें</button></form>'
            f"<h2>बजट से फ़ोन</h2>{grid(budgets)}"
            f'<h2>ज़रूरत से फ़ोन</h2>{grid([("बड़ी बैटरी", ALL_HI + "#need=battery&sort=mah"), ("तेज़ चार्जिंग", ALL_HI + "#need=fast&sort=w"), ("OIS कैमरा", ALL_HI + "#need=ois"), ("पानी से बचाव", ALL_HI + "#need=water"), ("लंबे अपडेट", ALL_HI + "#need=updates"), ("कॉलेज के लिए", "/hi/answers/25000-tak-8gb-ram-mobile-college-use/"), ("दो फ़ोन की तुलना", "/hi/compare/")])}'
            f'<h2>टीवी</h2>{grid([("सभी टीवी", "/hi/tvs/"), ("32 इंच", "/hi/tvs/32-inch/"), ("43 इंच", "/hi/tvs/43-inch/"), ("55 इंच", "/hi/tvs/55-inch/"), ("65 इंच", "/hi/tvs/65-inch/"), ("कितने इंच का टीवी?", "/hi/tvs/tv-size-calculator/")])}'
            f'<h2>गाइड और सवाल-जवाब</h2>{grid([("डिब्बे में चार्जर मिलेगा?", "/hi/guides/charger-in-box/"), ("स्मार्टफोन कैसे चुनें", "/hi/guides/smartphone-buying-guide/"), ("बजट वाली गाइड", "/hi/guides/phone-budget-guides/"), ("ईयरबड्स गाइड", "/hi/guides/earbuds-buying-guide/"), ("खरीद के सवाल", "/hi/answers/")])}</main>')
    footer = re.search(r"<footer.*?</footer>", shell, re.S).group(0)
    _file(root, "/hi/").write_text(f'{head}<body data-cw-theme="navy-mint"><a class="skip" href="#content">मुख्य सामग्री पर जाएँ</a>{body}{footer}</body></html>\n', "utf-8")


# --- menu, breadcrumb, language ---------------------------------------------
def section(route: str) -> str:
    bare = route.removeprefix("/hi") if route.startswith("/hi/") else route
    if bare.startswith("/compare/"):
        return "compare"
    if bare.startswith("/tvs/"):
        return "tvs"
    if bare.startswith(("/accessories/earbuds-20/", "/accessories/oneplus-buds", "/guides/earbuds")):
        return "earbuds"
    if bare.startswith("/answers/"):
        return "answers"
    if bare.startswith(("/phones/", "/products/", "/seo/top-30", "/seo/india-30", "/seo/apple-iphone")):
        return "phones"
    if bare.startswith(("/guides/", "/seo/")):
        return "guides"
    return ""


def twin(root: Path, route: str, markup: str, anchors: dict[str, str]) -> str:
    """The same page in the other language, or the closest useful one."""
    hindi = route.startswith("/hi/")
    code = "en" if hindi else "hi"
    match = re.search(rf'hreflang="{code}(?:-IN)?" href="{SITE}([^"]*)"', markup)
    for guess in filter(None, (match.group(1) if match else "", route[3:] if hindi else "/hi" + route)):
        target = _file(root, guess)
        if target.is_file() and not _is_forward(target.read_text("utf-8")):
            return guess
    if section(route) == "phones":
        key = _key(route.rstrip("/").rsplit("/", 1)[-1])
        return (ALL if hindi else ALL_HI) + (f"#{anchors[key]}" if key in anchors else "")
    table = {k: u for k, _, u in MENU[code]}
    return table.get(section(route), "/" if hindi else "/hi/")


def _short(name: str) -> str:
    name = re.sub(r"\s*(?:specifications? in India|India: Buying Advice.*|price in India.*|specs.*|के स्पे(?:सिफिकेशन|क्स).*)$", "", name, flags=re.I)
    name = re.split(r"\s[|—–·]\s|: | \? |(?<=\?) ", name)[0].strip()
    return name if len(name) <= 58 else name[:56].rsplit(" ", 1)[0] + "…"


def trail(root: Path, route: str, heading: str, brands: dict[str, str]) -> list[tuple[str, str]]:
    hindi = route.startswith("/hi/")
    t = (lambda en, hi: hi) if hindi else (lambda en, hi: en)
    here = section(route)
    items = [(t("Home", "होम"), "/hi/" if hindi else "/")]
    menu = {k: (n, u) for k, n, u in MENU["hi" if hindi else "en"]}
    bare = route.removeprefix("/hi")
    if bare.startswith("/accessories/") and bare != "/accessories/":
        shelf = "/hi/accessories/" if hindi and _file(root, "/hi/accessories/").is_file() else "/accessories/"
        items.append((t("Accessories", "एक्सेसरीज़"), shelf))
    if here in menu:
        items.append(menu[here])
    if here == "phones" and bare.startswith(("/phones/", "/products/")) and bare not in ("/phones/", "/phones/all/", "/phones/under-15000/", "/phones/under-25000/", "/phones/new-india-mobiles/", "/phones/upcoming-india/"):
        brand = next((b for b in brands if heading.lower().startswith(b.lower())), None)
        if bare.startswith("/phones/under-15000/"):
            items.append(("Under ₹15,000", "/phones/under-15000/"))
        elif brand:
            items.append((brand, f"{ALL_HI if hindi else ALL}#{brands[brand]}"))
    if here == "tvs":
        size = re.search(r"\b(32|42|43|55|65|75)\b", heading) if not re.search(r"-inch/|how-to|calculator", bare) and bare != "/tvs/" else None
        hub = f"{'/hi' if hindi else ''}/tvs/{size.group(1)}-inch/" if size else ""
        if hub and _file(root, hub).is_file():
            items.append((t(f"{size.group(1)}-inch", f"{size.group(1)} इंच"), hub))
    if items[-1][1] != route:
        items.append((_short(heading), route))
    return items


def _bar(route: str, other: str) -> str:
    hindi = route.startswith("/hi/")
    lang, here = ("hi" if hindi else "en"), section(route)
    links = "".join(f'<a href="{u}"{" aria-current=" + chr(34) + ("page" if u == route else "true") + chr(34) if k == here else ""}>{n}</a>' for k, n, u in MENU[lang])
    home = "/hi/" if hindi else "/"
    switch = f'<a class="cwg-l" href="{esc(other)}" lang="{"en" if hindi else "hi"}">{"English" if hindi else "हिंदी"}</a>'
    return (f'<div class="cwg-bar" role="banner"><div class="cwg-in"><a class="cwg-logo" href="{home}" aria-label="Coupon World {"होम" if hindi else "home"}"><b>CW</b>Coupon World</a>'
            f'<a class="cwg-s" data-cwg-search="{lang}" href="/#mobileResearchSearch">{"खोजें" if hindi else "Search"}</a>{switch}'
            f'<nav class="cwg-nav" aria-label="{"मुख्य मेनू" if hindi else "Main menu"}">{links}</nav></div></div>')


def _crumbs(items: list[tuple[str, str]], hindi: bool) -> str:
    parts = [f'<a href="{esc(u)}">{esc(n)}</a>' for n, u in items[:-1]] + [f'<span aria-current="page">{esc(items[-1][0])}</span>']
    return f'<nav class="cwg-crumbs" aria-label="Breadcrumb">{" / ".join(parts)}</nav>'


def _tabs(route: str) -> str:
    hindi = route.startswith("/hi/")
    rows = TABS["hi" if hindi else "en"]
    if route not in TAB_PAGES | {u for _, u in rows}:
        return ""
    return (f'<nav class="cwg-tabs" aria-label="{"फ़ोन सेक्शन" if hindi else "Phone section"}">'
            + "".join(f'<a href="{u}"{" aria-current=" + chr(34) + "page" + chr(34) if u == route else ""}>{n}</a>' for n, u in rows) + "</nav>")


OLD_CRUMB = re.compile(r'<(nav|p|div)\b[^>]*(?:class="[^"]*crumb[^"]*"|aria-label="Breadcrumb")[^>]*>.*?</\1>\s*', re.S)


def strip_old_menu(markup: str) -> str:
    """Remove the page's own menu and breadcrumb, never its headline."""
    start = re.search(r"<body[^>]*>", markup).end()
    stop = markup.find("<h1", start)
    top, rest = markup[start:stop], markup[stop:]
    header = re.search(r"<header\b[^>]*>.*?</header>\s*", top, re.S)
    if header and re.search(r'href="(?:/|\.\./\.\./|\.\./)"', header.group(0)):
        top = top.replace(header.group(0), "", 1)
    top = OLD_CRUMB.sub("", top)
    for nav in re.findall(r"(?s)<nav\b[^>]*>.*?</nav>\s*", top):
        if re.search(r'href="(?:/|\.\./\.\./|\.\./)"', nav):
            top = top.replace(nav, "", 1)
    # A plain "Home / X" paragraph, or a bare "← Home" link, is the same thing.
    top = re.sub(r'<p>\s*<a href="/">(?:Home|होम)</a>\s*(?:/|→|&rarr;|›|&rsaquo;).*?</p>\s*', "", top, flags=re.S)
    return markup[:start] + top + rest


def _structured(markup: str, items: list[tuple[str, str]]) -> str:
    """Search engines get the same path that visitors see."""
    rows = [i for i in items if "#" not in i[1]]
    crumb = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": n, "name": name, "item": SITE + url} for n, (name, url) in enumerate(rows, 1)]}
    done = False

    def visit(node):
        nonlocal done
        if isinstance(node, dict):
            if node.get("@type") == "BreadcrumbList":
                node["itemListElement"] = crumb["itemListElement"]
                done = True
            for value in node.values():
                visit(value)
        elif isinstance(node, list):
            for value in node:
                visit(value)

    def script(match: re.Match) -> str:
        if "BreadcrumbList" not in match.group(2):
            return match.group(0)
        try:
            data = json.loads(match.group(2))
        except ValueError:
            return match.group(0)
        visit(data)
        return match.group(1) + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>"

    markup = re.sub(r'(<script type="application/ld\+json"[^>]*>)(.*?)</script>', script, markup, flags=re.S)
    if not done and len(rows) > 1:
        data = json.dumps({"@context": "https://schema.org", **crumb}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        markup = markup.replace("</head>", f'<script type="application/ld+json">{data}</script></head>', 1)
    return markup


LABELS = {ALL: "All phones, with filters", ALL_HI: "सभी फ़ोन, बजट के हिसाब से", "/phones/under-15000/": "All phones under ₹15,000",
          "/guides/earbuds-buying-guide/": "Earbuds buying guide"}


def relink(root: Path, route: str, markup: str, moved: dict[str, str], hindi_pages: set[str]) -> str:
    """Point links straight at the kept page, and keep Hindi readers in Hindi."""
    def swap(match: re.Match) -> str:
        opening, href, closing, inner = match.groups()
        target = urlsplit(urljoin(SITE + route, html.unescape(href)))
        if target.netloc != "coupon-world.in":
            return match.group(0)
        path = unquote(target.path).replace("/index.html", "/")
        if path in moved:
            new = moved[path]
            if new in LABELS and "<" not in inner:
                inner = LABELS[new]
            return f"{opening}{esc(new)}{closing}{inner}</a>"
        if (route.startswith("/hi/") and "/hi" + path in hindi_pages and path != "/"
                and not re.search(r"English|अंग्रेज़ी|अंग्रेजी", inner) and 'lang="en' not in opening + closing):
            tail = ("?" + target.query if target.query else "") + ("#" + target.fragment if target.fragment else "")
            return f"{opening}{esc('/hi' + path + tail)}{closing}{inner}</a>"
        return match.group(0)

    markup = re.sub(r'(<a\b[^>]*?\bhref=")([^"]*)("[^>]*>)(.*?)</a>', swap, markup, flags=re.S)
    # Several old lists now lead to one page: say it once.
    for label in LABELS.values():
        item = rf"(?:<li>\s*)?<a\b[^>]*>{re.escape(label)}</a>(?:\s*</li>)?"
        markup = re.sub(rf"({item})(?:\s*{item})+", r"\1", markup)
        first = re.search(rf"<li>\s*<a\b[^>]*>{re.escape(label)}</a>\s*</li>", markup)
        if first:
            markup = markup[:first.end()] + re.sub(rf"<li>\s*<a\b[^>]*>{re.escape(label)}</a>\s*</li>", "", markup[first.end():])
    return markup


def plain_words(route: str, markup: str) -> str:
    """Say what a list is for, instead of how our research was organised."""
    if route == "/phones/new-india-mobiles/":
        markup = re.sub(r"<h1([^>]*)>.*?</h1>", r"<h1\1>New phones added to Coupon World</h1>", markup, count=1, flags=re.S)
    if route == "/":
        markup = re.sub(r'href="/hi/phones/"([^>]*)>[^<]*कैटलॉग[^<]*<', rf'href="{ALL_HI}"\1>सभी फ़ोन<', markup)
    if route == "/guides/":
        tv = ('<a class="guide" href="/tvs/how-to-choose/"><h2>TV Buying Guide</h2><p>Match screen size to your room, then check panel type, '
              'native refresh rate, HDMI ports and sound.</p><strong>Read the guide →</strong></a>')
        markup = re.sub(r'<a class="guide"\s+href="[^"]*">\s*<h2>Wireless Audio Buying Guide</h2>.*?</a>', tv, markup, count=1, flags=re.S)
        box = ('<a class="guide" href="/guides/charger-in-box/"><h2>Charger in the box?</h2><p>Which phones come with a charger in India, '
               'and which need one bought separately.</p><strong>See the list →</strong></a>')
        markup = re.sub(r'(<a class="guide"\s)', lambda m: box + m.group(1), markup, count=1)
    if route in ("/compare/", "/hi/compare/"):
        line = (f'<p><a href="{ALL_HI}"><strong>कोई भी दो या तीन फ़ोन चुनकर तुलना करें →</strong></a></p>' if route.startswith("/hi/")
                else f'<p><a href="{ALL}"><strong>Pick any two or three phones and compare them →</strong></a></p>')
        markup = markup.replace("</h1>", "</h1>" + line, 1)
    if route == "/phones/":
        markup = markup.replace('<p class="phone-hub-lead">', f'<p class="phone-hub-lead">These 50 phones have our fullest sheets. ', 1)
        markup = re.sub(r'(<section id="browse-phones".*?</h2>)', rf'\1<p>Looking for another model? <a href="{ALL}">Search and compare every phone →</a></p>', markup, count=1, flags=re.S)
    return markup


def publish(root: Path) -> dict:
    detail = adopt_pages(root, collect(root)["phones"])
    phones = collect(root)["phones"]
    cards = phone_lists(root, phones, detail)
    hindi_home(root)
    moved = forwards(root, phones)
    # Follow chains such as an older forward that points at a page moved today.
    for path in root.rglob("*.html"):
        markup = path.read_text("utf-8")
        old = re.search(r'http-equiv=["\']?refresh["\']?[^>]*url=([^"\'>]+)', markup, re.I)
        if old:
            route, target = _route(root, path), html.unescape(old.group(1)).removeprefix(SITE)
            if target == route:  # an old alias that forwards to itself would reload for ever
                target = next((u for u in (r["u"] for r in phones) if u != route and _key(u.rstrip("/").rsplit("/", 1)[-1]) == _key(path.parent.name)), ALL)
                _write_forward(root, route, target)
            if route not in moved and target.startswith("/"):
                final = moved.get(target, target)
                if final != target:
                    _write_forward(root, route, final)
                moved[route] = final
    for old in list(moved):
        steps = 0
        while moved[old] in moved:
            moved[old] = moved[moved[old]]
            steps += 1
            if steps > 5:
                raise RuntimeError(f"Forwarding loop at {old}")
    anchors = _anchors(root)
    brands = {html.unescape(n).strip(): i for i, n in re.findall(r'<section class="repo-brand" id="([^"]+)"><h2>([^<]+)', _file(root, ALL).read_text("utf-8"))}
    for old, new in moved.items():
        if not _file(root, new.split("#")[0]).is_file():
            raise RuntimeError(f"Forwarding target is missing: {old} -> {new}")
        if not _is_forward(_file(root, old).read_text("utf-8")):
            carry_over(root, old, new)
            _write_forward(root, old, new)
    pages = 0
    hindi_pages = {r for p in (root / "hi").rglob("*.html") if (r := _route(root, p)) not in moved}
    for path in sorted(root.rglob("*.html")):
        route, markup = _route(root, path), path.read_text("utf-8")
        if _is_forward(markup) or not re.search(r"<body\b", markup) or "<h1" not in markup:
            continue
        hindi = route.startswith("/hi/")
        markup = relink(root, route, markup, moved, hindi_pages)
        markup = plain_words(route, strip_old_menu(markup))
        heading = _plain(re.search(r"<h1[^>]*>(.*?)</h1>", markup, re.S).group(1))
        items = trail(root, route, heading, brands) if route not in ("/", "/hi/", "/404.html") else []
        block = _bar(route, twin(root, route, markup, anchors)) + (_crumbs(items, hindi) if items else "") + _tabs(route)
        body = re.search(r'<body[^>]*>\s*(?:<a [^>]*href="#[^"]*"[^>]*>[^<]*</a>\s*)?', markup)
        markup = markup[:body.end()] + block + markup[body.end():]
        markup = markup.replace("</head>", CSS + JS + "</head>", 1)
        if route == "/hi/":
            markup = markup.replace("</head>", '<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebPage","inLanguage":"hi-IN","name":"Coupon World हिंदी","url":"https://coupon-world.in/hi/"}</script></head>', 1)
        if len(items) > 1 and "noindex" not in (re.search(r'<meta[^>]*name="robots"[^>]*>', markup) or [""])[0]:
            markup = _structured(markup, items)
        if route == "/hi/seo/phones-under-30000.html":  # wide table: scroll it, not the page
            markup = re.sub(r"(<table>.*?</table>)", r'<div style="overflow-x:auto">\1</div>', markup, flags=re.S)
        path.write_text(markup, "utf-8")
        pages += 1
    # Site search and sitemap know the new addresses.
    target = root / "data/home_search_index.json"
    rows = json.loads(target.read_text("utf-8"))
    for row in rows:
        row["u"] = moved.get(row["u"], row["u"])
        if _file(root, "/hi" + row["u"].split("#")[0]).is_file() and not row["u"].startswith("/hi"):
            row["h"] = "/hi" + row["u"]
    seen, unique = set(), []
    for row in rows:
        if (row["n"].lower(), row["u"]) not in seen:
            seen.add((row["n"].lower(), row["u"]))
            unique.append(row)
    target.write_text(json.dumps(unique, ensure_ascii=False, separators=(",", ":")) + "\n", "utf-8")
    sitemap = root / "sitemap.xml"
    xml = sitemap.read_text("utf-8")
    xml = re.sub(r"\s*<(?:\w+:)?url>(?:(?!</(?:\w+:)?url>).)*?<(?:\w+:)?loc>https://coupon-world\.in([^<]*)</(?:\w+:)?loc>.*?</(?:\w+:)?url>",
                 lambda m: "" if m.group(1) in moved else m.group(0), xml, flags=re.S)
    prefix = "ns0:" if "<ns0:url>" in xml else ""
    for route in ("/hi/", ALL_HI):
        if f"{SITE}{route}<" not in xml:
            xml = re.sub(rf"</{prefix}urlset>", f"<{prefix}url><{prefix}loc>{SITE}{route}</{prefix}loc></{prefix}url></{prefix}urlset>", xml)
    sitemap.write_text(xml, "utf-8")
    llms = root / "llms.txt"
    if llms.is_file():
        lines = [l for l in llms.read_text("utf-8").splitlines() if not any(f"({SITE}{old})" in l for old in moved)]
        llms.write_text("\n".join(lines) + "\n", "utf-8")
    return {"pages": pages, "phones": cards, "forwarded": len(moved)}

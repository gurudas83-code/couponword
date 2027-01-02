"""Guide pages in the tap-to-open boxes of the TV pages: a short answer on top, one box per subject.

This is a layout step and runs last. It moves the finished parts of a page into boxes and changes
no words, prices or links. Everything stays in the HTML, so search engines and visitors without
script read all of it. A part that no box asks for goes into the last box, so nothing is lost.
Old links such as #answer-compare open the box that holds that part.
"""
from __future__ import annotations

import re
from collections import Counter
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path

VERSION = "20270102a"
RESOURCES = (f'<link rel="stylesheet" href="/assets/page-boxes.css?v={VERSION}">'
             "<script>document.documentElement.classList.add('bx-js')</script>"
             f'<script defer src="/assets/page-boxes.js?v={VERSION}"></script>')
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

# key: (English name, Hindi name)
NAMES = {
    "picks": ("Our picks", "हमारी पसंद"), "models": ("All models", "सभी मॉडल"), "prices": ("Prices & stores", "दाम और दुकानें"),
    "fit": ("Size & distance", "साइज़ और दूरी"), "cost": ("Compare & total cost", "तुलना और कुल खर्च"),
    "desk": ("Will it fit?", "क्या यह जगह पर आएगा?"),
    "brand": ("By brand & feature", "ब्रांड और फ़ीचर से"), "rank": ("Compare all phones", "सभी फ़ोन की तुलना"),
    "specs": ("Full specifications", "पूरे स्पेसिफिकेशन"), "check": ("Before you buy", "ख़रीदने से पहले"),
    "questions": ("Questions answered", "सवाल और जवाब"), "tests": ("Game test results", "गेम टेस्ट के नतीजे"),
    "bgmi": ("BGMI and ₹40,000", "BGMI और ₹40,000"), "battery": ("5000 or 6000 mAh?", "5000 या 6000 mAh?"),
    "steps": ("The 5 steps", "5 स्टेप"), "find": ("Find my phone", "मेरे लिए फ़ोन ढूँढें"),
    "meaning": ("What each spec means", "हर स्पेक का मतलब"), "uses": ("Phones by use", "इस्तेमाल के हिसाब से"),
    "four": ("Compare 4 TVs", "4 TV की तुलना"),
    "video": ("1-minute video", "1 मिनट का वीडियो"),
}
SOURCES = r"~^(Sources|Background sources|स्रोत|इस जवाब के लिए देखे गए स्रोत)"
TV = (("picks", ("#answer-first", r"~^(Three 55-inch|इस्तेमाल के हिसाब से तीन)")),
      ("desk", ("#tv-desk", "#tv-42-desk")), ("cost", ("#cw-42-compare",)), ("prices", ("#tv42-prices",)),
      ("models", (r"~(\d-inch models|इंच के मॉडल)$",)),
      ("fit", (r"~^(How big is a|\d+ इंच स्क्रीन कितनी)", "#mp-room", "#mp-43v55", "=intro")),
      ("check", (r"~(What to check before|खरीदने से पहले क्या देखें)", "#mp-power")),
      ("questions", ("#hub-questions", "#cwq-42brand", "#mp-120", "#mp-ps5", r"~^(Frequently|Quick questions|FAQ|अक्सर)", "#buyer-basics", "#cw-asked")))
TV75 = (("fit", ("#answer-first", r"~^(How big is a|\d+ इंच स्क्रीन कितनी)", r"~^(Check your room|कमरे का साइज़)")),
        ("four", (r"~^(Check the full model|नीचे चार मॉडल)", "#tv-75-choices")), ("prices", ("#cwq-75brand", "#cw-front-prices")),
        *(box for box in TV if box[0] in ("models", "check", "questions")))
CHECK = (".answer-lead", ".answer-step", "#answer-requirements", "#answer-method", "#more-research", "#answer-checks", SOURCES)
ASKED = ("#picks-bands", "#buy-or-wait", "#answer-faq", ".answer-faq", "#buyer-basics", "#cw-asked")
FIVE_G = (("picks", ("#top-picks",)), ("rank", (".cw-once", "#answer-compare")), ("specs", ("#picks-specs",)),
          ("brand", ("#cwq-brand", "#cwq-need", "#more-phones")), ("check", CHECK), ("questions", ASKED))
GAMING = (("rank", ("#answer-compare", ".amoled-guide")), ("tests", ("#answer-tests", "#answer-extra")),
          ("bgmi", ("#from-phone-for-bgmi-under-30000", "#from-gaming-phone-under-40000")), ("check", CHECK), ("questions", ASKED))
BATTERY = (("prices", ("#cw-front-prices",)), ("rank", ("#answer-compare", r"~(6 phones at a glance|6 फोन एक नज़र)")),
           ("battery", ("#from-5000mah-battery-phone-under-20000", "#from-6000mah-battery-phone-under-20000")),
           ("check", CHECK), ("questions", ASKED))
UNDER_10 = (("picks", ("#top-picks",)), ("prices", ("#cw-front-prices", "#budget-band", "#phone-total", ".cw-history", "#cw-indexed-price-reference")),
            ("brand", ("#cwq-brand", "#cwq-need")),
            ("check", (".note", ".decision-support", "#section-1", "#section-2", "#section-3", ".action", "#phone-open-box", r"~^पैसे देने से पहले", SOURCES)),
            ("questions", ("#five-g-under-ten", "#4g-or-5g", "#buy-or-wait", "#buyer-basics", "#cw-asked", r"~(असली कितनी है|4G फ़ोन लेना|कितनी जगह चाहिए)")))
GUIDE = (("steps", ("#steps",)), ("find", ("#chooser",)), ("meaning", ("#specs", "#see-the-difference")),
         ("uses", ("#uses", "#examples")), ("check", ("#before-you-pay", "#from-5g-phone-india-checklist", "#from-phone-build-reliability-guide")),
         ("video", (".bg-video",)), ("questions", ("#faq", SOURCES)))

# address: (boxes, the parts that make the short answer, a section whose opening lines are the answer)
PAGES = {
    "/tvs/42-inch/": (TV, (".ten-answer",), ""), "/tvs/55-inch/": (TV, (), "answer-first"), "/tvs/65-inch/": (TV, (), ""),
    "/tvs/32-inch/": (TV, (), ""), "/tvs/43-inch/": (TV, (), "answer-first"), "/tvs/75-inch/": (TV75, (), "answer-first"),
    "/answers/5g-mobile-under-25000/": (FIVE_G, (), "top-picks"),
    "/answers/5g-mobile-under-30000/": (FIVE_G, ("#answer-quick",), ""),
    "/answers/gaming-phone-under-30000/": (GAMING, ("#answer-quick",), ""),
    "/answers/phone-under-20k-camera-achha-but-battery-more-important/": (BATTERY, ("#answer-quick",), ""),
    "/seo/phones-under-10000.html": (UNDER_10, (".ten-answer",), "top-picks"),
    "/guides/smartphone-buying-guide/": (GUIDE, (".bg-lead",), ""),
}
# Sections inside #top-picks that have a box of their own.
PULL = ("#picks-specs", "#picks-bands", "#buy-or-wait", "#phone-total", "#phone-open-box", "#five-g-under-ten", "#4g-or-5g", ".cw-history")
# The boxes replace these lists of jump links.
OLD_JUMPS = (".cwq-nav", ".answer-rail", ".answer-toc", ".contents", ".bg-jump")
KEEP_BELOW = (".cwq-next", ".answer-related", ".related", "#browse-more", ".cw-related", ".page-feedback", "<nav", "<footer")
SEAT = {32: "4–5", 42: "4–6", 43: "5–7", 55: "7–9", 65: "9–10", 75: "10–12"}  # the distances these pages and the size calculator give


class _Top(HTMLParser):
    """The outermost elements of a piece of HTML, with their exact place in the text."""

    def __init__(self, markup: str):
        super().__init__(convert_charrefs=False)
        self.lines, self.stack, self.found = [0], [], []
        for line in markup.split("\n"):
            self.lines.append(self.lines[-1] + len(line) + 1)
        self.markup = markup
        self.feed(markup)
        self.close()
        if self.stack:
            raise ValueError(f"Unclosed element: {self.stack[:3]}")

    def _at(self) -> int:
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def handle_starttag(self, tag, attrs):
        start = self._at()
        if not self.stack:
            self.found.append([tag, dict(attrs), start, start + len(self.get_starttag_text())])
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        if not self.stack:
            start = self._at()
            self.found.append([tag, dict(attrs), start, start + len(self.get_starttag_text())])

    def handle_endtag(self, tag):
        if tag in VOID or not self.stack:
            return
        if self.stack[-1] != tag:
            raise ValueError(f"</{tag}> closes <{self.stack[-1]}>")
        self.stack.pop()
        if not self.stack:
            self.found[-1][3] = self.markup.index(">", self._at()) + 1


def plain(markup: str) -> str:
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(style|script)\b.*?</\1>", "", markup, flags=re.S))).split())


class Part:
    def __init__(self, tag: str, attrs: dict, markup: str):
        self.tag, self.markup, self.id = tag, markup, attrs.get("id") or ""
        self.classes = set((attrs.get("class") or "").split())
        heading = re.search(r"<h2\b.*?</h2>", markup, re.S)
        self.title = plain(heading[0]) if heading else ""
        self.loose = False

    def fits(self, want: str) -> bool:
        kind, name = want[0], want[1:]
        return {"#": self.id == name, ".": name in self.classes, "<": self.tag == name,
                "=": name == "intro" and self.loose, "~": bool(self.title and re.search(name, self.title))}[kind]


def split(markup: str) -> list[Part]:
    parts, at = [], 0
    for tag, attrs, start, end in _Top(markup).found:
        if plain(markup[at:start]):
            raise ValueError(f"Text outside an element: {plain(markup[at:start])[:80]}")
        parts.append(Part(tag, attrs, markup[start:end]))
        at = end
    if plain(markup[at:]):
        raise ValueError(f"Text outside an element: {plain(markup[at:])[:80]}")
    return parts


def inside(part: Part) -> tuple[str, str]:
    start = part.markup.index(">") + 1
    return part.markup[:start], part.markup[start:part.markup.rindex("</")]


def pull(part: Part) -> list[Part]:
    """Take the sections that have their own box out of the picks."""
    out = []
    opening, body = inside(part)
    for child in split(body):
        if any(child.fits(want) for want in PULL):
            body = body.replace(child.markup, "", 1)
            out.append(child)
    return [Part(part.tag, {"id": part.id, "class": " ".join(part.classes)}, f"{opening}{body}</{part.tag}>"), *out]


def lift(part: Part) -> tuple[str, Part]:
    """The opening lines of a section, and the section without them."""
    opening, body = inside(part)
    wrap = part.markup.startswith('<div class="cwq">')
    if wrap:
        said, rest = lift(split(body)[0])
        return said, Part(part.tag, {"id": part.id}, f"{opening}{rest.markup}</div>")
    taken = ""
    for child in split(body):
        if child.tag not in ("h2", "p"):
            break
        taken += child.markup
        body = body.replace(child.markup, "", 1)
    if not taken:
        raise ValueError(f"No opening lines in #{part.id}")
    return taken, Part(part.tag, {"id": part.id, "class": " ".join(part.classes)}, f"{opening}{body}</{part.tag}>")


def parts_of(body: str) -> list[Part]:
    """Page parts in order: a heading keeps the paragraphs, lists and cards that follow it."""
    flat = []
    for part in split(body):
        if part.tag == "article" and not part.id:
            flat += split(inside(part)[1])
        else:
            flat.append(part)
    out, group = [], None
    for part in flat:
        if part.tag == "div" and part.classes == {"cwq"}:
            group = None
            opening, content = inside(part)
            for child in split(content):  # each question on its own, still in the block's style
                whole = Part(child.tag, {"id": child.id, "class": " ".join(child.classes)}, opening + child.markup + "</div>")
                out.append(whole)
        elif part.id == "top-picks":
            group = None
            out += pull(part)
        elif part.tag == "h2":
            group = Part("div", {}, part.markup)
            out.append(group)
        elif group and part.tag in ("p", "ul", "ol", "h3", "table", "form") or group and "tv-grid" in part.classes:
            group.markup += part.markup
        else:
            if part.tag not in ("style", "script", "link"):
                group = None
            part.loose = part.tag == "p" and not part.classes
            if part.loose:
                part.title = plain(part.markup)
            out.append(part)
    return out


TV_SIZES = (32, 42, 43, 55, 65, 75)


def screen(inch: int) -> tuple[int, int]:
    """Width and height of a 16:9 picture in whole centimetres."""
    return round(inch * 2.54 * .87158), round(inch * 2.54 * .49026)


def picture(route: str, hi: bool) -> str:
    """Our own scale drawing of this TV size, made by scripts/draw_tv_sizes.py."""
    size = re.search(r"/tvs/(\d+)-inch/", route)
    if not size:
        return ""
    inch = int(size[1])
    wide, tall = screen(inch)
    alt = (f"{inch} इंच TV का नाप: स्क्रीन {wide} सेमी चौड़ी और {tall} सेमी ऊँची, 165 सेमी के इंसान के बगल में; {SEAT[inch]} फ़ुट दूर बैठें" if hi else
           f"{inch}-inch TV size in cm: the picture is {wide} cm wide and {tall} cm tall, drawn beside a 165 cm adult; sit {SEAT[inch]} ft away")
    return (f'<figure class="bx-size"><img src="/assets/tv-size/{inch}-inch-tv-size-in-cm{"-hindi" if hi else ""}.webp" width="1200" height="900" '
            f'loading="lazy" decoding="async" alt="{alt}"></figure>')


def facts(route: str, hi: bool, parts: list[Part]) -> str:
    size = re.search(r"/tvs/(\d+)-inch/", route)
    if not size:
        return ""
    from python.tv_buyer_boxes import icon
    inch = int(size[1])
    count = sum(p.markup.count("<article") for p in parts if "tv-grid" in p.markup)
    wide, tall = screen(inch)
    cells = (("Screen", "स्क्रीन", f"{inch}″", "corner to corner", "कोने से कोने तक"),
             ("Distance", "दूरी", f"{SEAT[inch]} {'फ़ुट' if hi else 'ft'}", "usual seat", "बैठने की जगह"),
             ("Space", "नाप", f"{wide} × {tall}", "cm, picture only", "सेमी, सिर्फ़ स्क्रीन"),
             ("Smart", "मॉडल", str(count), "on this page", "इस पेज पर"))
    label = {"Smart": "Models", "Space": "Size"}
    return '<dl class="bx-facts">' + "".join(
        f"<div><dt>{icon(key)}{hindi if hi else label.get(key, key)}</dt><dd>{value}<small>{note_hi if hi else note}</small></dd></div>"
        for key, hindi, value, note, note_hi in cells) + "</dl>"


def boxes(markup: str, route: str, hi: bool) -> str:
    groups, answer, lifted = PAGES[route]
    begin = re.search(r"<main\b[^>]*>", markup)
    end = markup.rindex("</main>")
    body = markup[begin.end():end]
    article = re.search(r"<article(?: class=\"bg\")?>", body)
    shell = article[0] if article and re.match(r"\s*<article(?: class=\"bg\")?>", body) else ""
    parts = parts_of(body)

    top, below, tail, first, says = [], [], [], [], []
    held = {key: [] for key, _ in groups}
    last = groups[-1][0]
    if lifted and not any(p.fits(want) for p in parts for want in answer):
        for n, part in enumerate(parts):
            if part.id == lifted:
                said, parts[n] = lift(part)
                says.append(said)
    strip = facts(route, hi, parts)
    for part in parts:
        if any(part.fits(want) for want in OLD_JUMPS):
            continue
        if part.tag in ("style", "link"):
            first.append(part.markup)
        elif part.tag == "script":
            tail.append(part.markup)
        elif part.tag == "h1" or part.classes & {"eyebrow", "bg-eyebrow", "byline", "bg-byline", "cwg-share", "cw-actions"}:
            top.append(part)
        elif any(part.fits(want) for want in answer):
            says.append(part.markup)
        elif any(part.fits(want) for want in KEEP_BELOW):
            below.append(part.markup)
        elif part.loose and not says:
            says.append(part.markup)
        else:
            key = next((k for k, wants in groups if any(part.fits(w) for w in wants)), last)
            held[key].append((next((n for n, w in enumerate(dict(groups)[key]) if part.fits(w)), 99), part.markup))
    if not says:
        raise ValueError(f"No short answer found on {route}")

    head = "".join(p.markup for p in top if "eyebrow" in " ".join(p.classes)) + "".join(p.markup for p in top if p.tag == "h1")
    dates = "".join(p.markup for p in top if p.classes & {"byline", "bg-byline"})
    share = "".join(p.markup for p in top if p.classes & {"cwg-share", "cw-actions"})
    used = [key for key, _ in groups if held[key]]
    name = lambda key: escape(NAMES[key][hi])
    label = "इस पेज के हिस्से" if hi else "Parts of this page"
    nav = (f'<nav class="bx-nav" id="bx-boxes" aria-label="{label}">' + "".join(
        f'<a class="bx-tap" href="#bx-{key}" aria-controls="bx-{key}"><span>{name(key)}</span></a>' for key in used) + "</nav>")
    close = "बंद करें ×" if hi else "Close ×"
    panels = "".join(
        f'<section class="bx-panel" id="bx-{key}" aria-labelledby="bx-{key}-title"><div class="bx-head"><h2 id="bx-{key}-title" tabindex="-1">{name(key)}</h2>'
        f'<a class="bx-close" href="#bx-boxes">{close}</a></div>' + "".join(m for _, m in sorted(held[key], key=lambda x: x[0])) + "</section>"
        for key in used)
    page = ("".join(first) + f'<div class="bx-top">{head}</div>{strip}<div class="bx-short">{"".join(says)}</div>'
            f'<div class="bx-share">{share}</div>{picture(route, hi)}{nav}{panels}<div class="bx-below">{"".join(b for b in below if not b.startswith("<footer"))}{dates}{"".join(b for b in below if b.startswith("<footer"))}</div>' + "".join(tail))
    if shell:
        page = shell + page + "</article>"
    return markup[:begin.end()] + page + markup[end:]


def words(markup: str) -> Counter:
    return Counter(plain(markup[re.search(r"<main\b[^>]*>", markup).end():markup.rindex("</main>")]).split())


def lost(before: str, after: str) -> Counter:
    """Words of the old page that are missing from the new one, apart from the old jump lists."""
    body = before[re.search(r"<main\b[^>]*>", before).end():before.rindex("</main>")]
    jumps = sum((Counter(plain(p.markup).split()) for p in parts_of(body) if any(p.fits(w) for w in OLD_JUMPS)), Counter())
    return words(before) - words(after) - jumps


def publish(root: Path) -> int:
    done = 0
    for route in PAGES:
        for hi in (False, True):
            here = ("/hi" if hi else "") + route
            path = root / here.strip("/")
            path = path / "index.html" if route.endswith("/") else path
            before = path.read_text("utf-8")
            after = boxes(before, route, hi)
            if gone := lost(before, after):
                raise RuntimeError(f"Words lost on {here}: {list(gone)[:12]}")
            after = after.replace("<body ", "<body data-bx ", 1).replace("</head>", RESOURCES + "</head>", 1)
            if "/assets/tv-size/" in after:  # let Google show the drawing at full width
                after = re.sub(r'(<meta name="robots" content="index, ?follow)(")', r"\1,max-image-preview:large\2", after, count=1)
            if "<body data-bx " not in after:
                raise RuntimeError(f"Body tag changed: {here}")
            path.write_text(after, "utf-8")
            done += 1
    return done

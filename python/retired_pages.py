"""Weak duplicate pages forward to the best page; four sourced old listings become full pages.

Runs on the finished artifact. Every link on the site, and in the search and assistant
data, is moved to the new address in the same step, so nobody is sent through a forward.
The addresses stay reachable as noindex forwards; nothing here goes into the sitemap
except the four completed listings.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

SITE = "https://coupon-world.in"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
esc = lambda v: html.escape(str(v), quote=True)

# ₹20,000 questions whose phone table was 80-90% the same as the kept page.
SAME_TABLE = {slug: "/answers/5g-mobile-under-20000/" for slug in (
    "gaming-phone-under-20k", "redmi-nahi-chahiye-20k-ke-andar", "fast-charging-phone-under-20000", "120hz-display-phone-under-20000")}

# Old one-line shop listings: the last part of the address is enough to name each one.
EARBUDS, AUDIO, WATCH, OTHER = "/accessories/earbuds-20/", "/guides/earbuds-buying-guide/", "/accessories/", "/accessories/"
BRAND = "/phones/all/#brand-"
LISTINGS = {
    # The same phone has a full page.
    "b0ft3dxjm3": "/phones/lava-agni-4/", "b0gwldwkf3": "/phones/oneplus-nord-ce-6-5g/", "b0gpwrynm1": "/phones/realme-c83-5g/",
    "b0gm69xm7r": "/phones/samsung-galaxy-a06-5g/", "b0gl1jfk48": "b0gl1wghjx", "b0hg9w5l2v": "b0hg9sz7hd",
    # No page for that phone: the brand's phones, with specifications and filters.
    "b0h2x1z2kp": BRAND + "motorola", "b0fhggw5pj": BRAND + "motorola", "b0g47yzjh6": BRAND + "nothing", "b0dmp3t6qw": BRAND + "oppo",
    "b0fslc6gsl": BRAND + "realme", "b0f7m1338h": BRAND + "redmi", "b0cyq3d6vj": BRAND + "samsung",
    # Sound.
    "b0gdqctyfb": EARBUDS, "realme-buds-t100-42": EARBUDS, "apple-airpods-54": EARBUDS, "b0cz3zpd8b": EARBUDS,
    "boat-rockerz-450-headphones-29": AUDIO, "b0d73sqrm1": AUDIO, "jbl-tune-510bt-headphones-58": AUDIO, "sony-wireless-headphones-25": AUDIO,
    "boat-stone-bluetooth-speaker-36": AUDIO, "boult-audio-bluetooth-speaker-33": AUDIO, "b09b8xjdw5": AUDIO,
    # Watches, TV stick, power bank and computer accessories.
    "fire-boltt-ninja-smartwatch-24": WATCH, "noise-colorfit-smartwatch-53": WATCH, "b0fncpkfp6": WATCH, "fire-tv-stick-4k-34": "/tvs/",
    "mi-power-bank-10000mah-37": OTHER, "class-10-9": OTHER, "hp-wireless-mouse-28": OTHER, "b01n4ev2tl": OTHER, "b0dm69148r": OTHER, "a9-a9-60": OTHER,
    # Nothing on the site is about these; the home page has the search.
    "asus-gaming-laptop-41": "/", "dell-inspiron-laptop-55": "/", "kindle-paperwhite-39": "/",
}

GUIDE = ("/guides/smartphone-buying-guide/", "How to choose a phone in three steps")
UNDER_10 = ("/seo/phones-under-10000.html", "Phones under ₹10,000")
# Listings with a full maker sheet and no other page for the phone.
COMPLETE = {
    "b0gl1wghjx": dict(
        name="Lava Bold N2", checked="2026-09-30", title="Lava Bold N2 4G: specs, battery and who should buy it",
        description="Lava Bold N2 (4 GB + 64 GB) in India: maker specifications, battery, update years, who it suits and what to check before you buy.",
        answer="The Lava Bold N2 suits calls, WhatsApp and YouTube on a tight budget. It is a 4G phone with 4 GB of physical RAM, 64 GB of storage and a 5,000 mAh battery. Skip it if you need 5G or play heavy games.",
        buy=("You want a simple phone for a parent or a first-time user.", "You watch videos on long days. Lava claims 615 minutes of YouTube playback on one charge."),
        skip=("You need 5G. Look at a 5G phone from the under ₹15,000 list instead.", "You keep a phone for many years. Lava states two years of security updates from launch."),
        notes=("The “4 GB + 4 GB” on the box means 4 GB of real RAM. The other 4 GB is borrowed from storage and does not work like real RAM.",
               "Do not mix it up with the Bold N2 Lite, which has 3 GB of real RAM, or the Bold N2 5G, which is a different phone."),
        links=(("/phones/under-15000/lava-bold-n2-5g/", "Lava Bold N2 5G"), UNDER_10, GUIDE), rival=("b0gpxty8v5", "Lava Bold N2 Lite")),
    "b0gpxty8v5": dict(
        name="Lava Bold N2 Lite", checked="2026-09-30", title="Lava Bold N2 Lite 4G: specs, RAM and who should buy it",
        description="Lava Bold N2 Lite (3 GB + 64 GB) in India: maker specifications, battery, update years, who it suits and what to check before you buy.",
        answer="The Lava Bold N2 Lite is for very basic use: calls, messages and light video. It has 3 GB of physical RAM, 64 GB of storage, a 6.75-inch 90 Hz HD+ screen and a 5,000 mAh battery. Take a phone with 4 GB of RAM or more if you switch between apps.",
        buy=("You need a low-cost second phone or a phone for calls.", "You want a large screen for reading. Lava lists 6.75 inches."),
        skip=("You use many apps together. 3 GB of real RAM fills up quickly.", "You want a sharp screen. This one is HD+, not Full HD+."),
        notes=("The “3 GB + 4 GB” figure counts 4 GB borrowed from storage. Compare phones on the 3 GB of real RAM.",
               "Lava claims 566 minutes of YouTube playback. That is the maker’s own test, not ours."),
        links=(UNDER_10, ("/phones/samsung-galaxy-f05/", "Samsung Galaxy F05"), GUIDE), rival=("b0gl1wghjx", "Lava Bold N2")),
    "b0hg9sz7hd": dict(
        name="Lava Virat V1", checked="2026-10-05", title="Lava Virat V1 4G: specs, charger and who should buy it",
        description="Lava Virat V1 4G (4 GB + 64 GB) in India: maker specifications, charger in the box, update years, who it suits and what to check first.",
        answer="The Lava Virat V1 is a basic 4G phone for calls, payments and video, with 4 GB of physical RAM, 64 GB of storage and a 5,000 mAh battery. Buy the separate Virat V1 5G instead if your area has 5G or you plan to keep the phone for long.",
        buy=("You want a charger in the box. Lava lists a 10 W charger and a Type-C cable.", "You want a large, simple phone. The screen is 6.75 inches at 90 Hz."),
        skip=("You need fast charging. 10 W is slow for a 5,000 mAh battery.", "You want 5G. This model does not list it; the Virat V1 5G is a different phone."),
        notes=("Read the full name before you pay. Lava sells the Virat V1, Virat V1 5G and Virat V1 Pro 5G.",
               "The “4 GB + 4 GB” figure counts 4 GB borrowed from storage. The real RAM is 4 GB."),
        links=(("/phones/under-15000/lava-virat-v1-5g/", "Lava Virat V1 5G"), ("/phones/under-15000/lava-virat-v1-pro-5g/", "Lava Virat V1 Pro 5G"), GUIDE), rival=("b0gl1wghjx", "Lava Bold N2")),
    "oneplus-nord-ce-30": dict(
        name="OnePlus Nord CE 5G (2021)", checked="2026-12-08", title="OnePlus Nord CE 5G (2021): specs and should you still buy it",
        description="OnePlus Nord CE 5G from 2021: full maker specifications, whether it still makes sense in India, and which newer Nord to compare it with.",
        answer="Do not buy the original OnePlus Nord CE 5G as a new phone today. It came out in 2021 with Android 11, a Snapdragon 750G and a 4,500 mAh battery. It only makes sense used, at a low price; for a new phone, compare the Nord CE 6.",
        buy=("You already own one and want to check its exact specifications.", "You are offered a clean used unit and want a light phone. It weighs 170 g and has a 3.5 mm headphone jack."),
        skip=("You want new Android versions. The phone launched on Android 11 in 2021.", "You want fast charging and a big battery. It has 4,500 mAh and 30 W."),
        notes=("Nord CE, Nord CE4 and Nord CE 6 are different phones. Match the full name on the bill.",
               "On a used phone, check the battery health, the screen for burn-in and the IMEI on the box."),
        links=(("/phones/oneplus-nord-ce-6-5g/", "OnePlus Nord CE 6 5G"), ("/phones/oneplus-nord-ce4/", "OnePlus Nord CE4"), ("/phones/oneplus-nord-ce-6-lite-5g/", "OnePlus Nord CE 6 Lite 5G"), GUIDE), rival=None),
}


def _file(root: Path, route: str) -> Path:
    path = root / route.split("#")[0].lstrip("/")
    return path / "index.html" if route.split("#")[0].endswith("/") else path


def _forwarded(path: Path) -> bool:
    return 'http-equiv="refresh"' in path.read_text("utf-8")


def _listing(root: Path, tail: str) -> str:
    """The address of the one listing whose folder ends with this text."""
    found = [p for p in (root / "products").glob(f"*{tail}") if (p / "index.html").is_file()]
    if len(found) != 1:
        raise RuntimeError(f"Listing not found, or more than one: {tail} ({len(found)})")
    return f"/products/{found[0].name}/"


def forwards(root: Path) -> dict[str, str]:
    from python.tv_50_live_page import load_50_rows
    from python.tv_picker import weak_hindi_routes

    moved = {}
    for slug, target in SAME_TABLE.items():
        moved[f"/answers/{slug}/"] = target
        moved[f"/hi/answers/{slug}/"] = "/hi" + target
    moved.update({"/tvs/india-20/tv21/": "/tvs/", "/tvs/india-20/tv22/": "/tvs/"})
    moved.update(weak_hindi_routes(load_50_rows()))
    for tail, target in LISTINGS.items():
        moved[_listing(root, tail)] = target if target.startswith("/") else _listing(root, target)
    return moved


def _sheet(markup: str) -> str:
    table = re.search(r'<table class="spec-table">.*?</table>', markup, re.S)
    if not table:
        raise RuntimeError("A listing to complete has no specification table")
    return table.group(0)


def complete(root: Path) -> list[str]:
    """Turn each sourced listing into a page that answers a buyer."""
    done = []
    for tail, d in COMPLETE.items():
        route = _listing(root, tail)
        path = _file(root, route)
        markup, name = path.read_text("utf-8"), d["name"]
        start, end = re.search(r"<main\b[^>]*>", markup), markup.rfind("</main>")
        image = re.search(r'<div class="media">.*?</div>', markup, re.S)
        media = re.sub(r'alt="[^"]*"', f'alt="{esc("Phone illustration, not a photo of the " + name)}"', image.group(0), count=1) if image and "/categories/" in image.group(0) else image.group(0) if image else ""
        when = date_words(d["checked"])
        bullets = lambda rows: "".join(f"<li>{esc(x)}</li>" for x in rows)
        links = "".join(f'<li><a href="{esc(url)}">{esc(label)}</a></li>' for url, label in d["links"] if _file(root, url).is_file())
        if d["rival"]:
            links = f'<li><a href="{_listing(root, d["rival"][0])}">{esc(d["rival"][1])}</a></li>' + links
        source = re.search(r'Source: <a [^>]*>.*?</a>', markup, re.S)
        body = (f'<article class="hero">{media}<div><h1>{esc(name)}</h1><p class="byline">Specifications checked: <time datetime="{d["checked"]}">{when}</time></p>'
                f'<p class="cw-answer"><strong>Short answer:</strong> {esc(d["answer"])}</p></div></article>'
                f'<section id="buyer-verdict"><h2>Who should buy the {esc(name)}, and who should skip it?</h2><h3>Buy it if</h3><ul>{bullets(d["buy"])}</ul><h3>Skip it if</h3><ul>{bullets(d["skip"])}</ul></section>'
                f'<section id="specifications"><h2>{esc(name)} specifications</h2><div class="spec-table-wrap">{_sheet(markup)}</div>'
                f'<p>{source.group(0) + ". " if source else ""}These figures come from the maker. We have not used this phone ourselves.</p></section>'
                f'<section><h2>Check before you pay</h2><ul>{bullets(d["notes"])}<li>Check today’s price, stock, seller and warranty on the store page. We do not have a current price for this phone.</li></ul></section>'
                f'<section><h2>Compare with</h2><ul>{links}</ul></section>')
        fresh = markup[:start.end()] + body + markup[end:]
        fresh = re.sub(r"<title>.*?</title>", f"<title>{esc(d['title'])}</title>", fresh, count=1, flags=re.S)
        for key in ("description", "og:description", "twitter:description"):
            fresh = re.sub(rf'(<meta (?:name|property)="{key}" content=")[^"]*', lambda m: m.group(1) + esc(d["description"]), fresh, count=1)
        for key in ("og:title", "twitter:title"):
            fresh = re.sub(rf'(<meta (?:name|property)="{key}" content=")[^"]*', lambda m: m.group(1) + esc(d["title"]), fresh, count=1)
        fresh = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="index,follow">', fresh, count=1)
        # No current offer is claimed, so this is a page about a phone, not a Product for sale.
        schema = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebPage", "name": d["title"], "description": d["description"], "url": SITE + route, "inLanguage": "en-IN", "dateModified": d["checked"],
             "about": {"@type": "Thing", "name": name}, "isPartOf": {"@type": "WebSite", "name": "Coupon World", "url": SITE + "/"}},
            {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": SITE + u} for i, (n, u) in enumerate((("Home", "/"), ("Phones", "/phones/"), (name, route)), 1)]}]}
        fresh = re.sub(r'<script type="application/ld\+json">.*?</script>', "", fresh, flags=re.S)
        fresh = fresh.replace("</head>", f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>' + "</head>", 1)
        fresh = re.sub(r'(<nav class="cwg-crumbs".*?<span aria-current="page">).*?(</span></nav>)', lambda m: m.group(1) + esc(name) + m.group(2), fresh, count=1, flags=re.S)
        path.write_text(fresh, "utf-8")
        for url, _ in d["links"][:2]:  # the phones it is compared with link back to it
            other = _file(root, url)
            if url.startswith("/phones/") and other.is_file():
                near = other.read_text("utf-8")
                near = near if route in near else re.sub(r'(id="browse-more-title">.*?<h3>More [^<]*</h3><ul>.*?)(</ul>)', lambda m: f'{m.group(1)}<li><a href="{route}">{esc(name)}</a></li>{m.group(2)}', near, count=1, flags=re.S)
                other.write_text(near, "utf-8")
        done.append(route)
    ET.register_namespace("", NS)
    tree = ET.parse(root / "sitemap.xml")
    listed = {n.text for n in tree.getroot().iter(f"{{{NS}}}loc")}
    for route, d in zip(done, COMPLETE.values()):
        if SITE + route not in listed:
            node = ET.SubElement(tree.getroot(), f"{{{NS}}}url")
            ET.SubElement(node, f"{{{NS}}}loc").text = SITE + route
            ET.SubElement(node, f"{{{NS}}}lastmod").text = d["checked"]
    tree.write(root / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    return done


def date_words(day: str) -> str:
    year, month, date = day.split("-")
    return f'{int(date)} {"January February March April May June July August September October November December".split()[int(month) - 1]} {year}'


LINK = re.compile(r'(<a\b[^>]*?\bhref=")([^"]+)("[^>]*>)(.*?)(</a>)', re.S)


def _key(href: str) -> str:
    """One spelling for a site address, however the link was written."""
    href = re.sub(r"^https://(?:www\.)?coupon-world\.in", "", html.unescape(href))
    return re.sub(r"^(?:\.\./)+", "/", href).split("#")[0].split("?")[0]


def relink(markup: str, here: str, moved: dict[str, str]) -> str:
    """Point old links at the new page. A link from a page to itself becomes plain text."""
    def swap(m: re.Match) -> str:
        target = moved.get(_key(m.group(2)))
        if not target:
            return m.group(0)
        if target.split("#")[0] == here and "#" not in target:
            return "" if re.search(r"→|पूरी जानकारी|Full specs", m.group(4)) else m.group(4)
        return m.group(1) + esc(target) + re.sub(r'\s(?:data-tv-spec|aria-haspopup)="[^"]*"', "", m.group(3)) + m.group(4) + m.group(5)
    return LINK.sub(swap, markup)


def _drop_repeats(markup: str) -> str:
    """Two old links in one list may now share a target: keep the first."""
    def tidy(m: re.Match) -> str:
        seen, out = set(), []
        for item in re.split(r"(?=<li\b)", m.group(0)):
            link = re.search(r'href="([^"]+)"', item)
            if item.startswith("<li") and link and item.count("<a ") == 1:
                if link.group(1) in seen:
                    out.append("</ul>" if item.rstrip().endswith("</ul>") else "")
                    continue
                seen.add(link.group(1))
            out.append(item)
        return "".join(out)
    return re.sub(r"<ul>(?:(?!</?ul\b).)*</ul>", tidy, markup, flags=re.S)


def prune_lists(markup: str, moved: dict[str, str]) -> tuple[str, int, int]:
    """A list for search engines names live pages only, and counts what it names."""
    counts = (0, 0)

    def tidy(node) -> bool:
        nonlocal counts
        changed = False
        for child in node.values() if isinstance(node, dict) else node if isinstance(node, list) else ():
            changed |= tidy(child)
        if isinstance(node, dict) and node.get("@type") == "ItemList":
            rows = node.get("itemListElement") or []
            where = lambda e: e.get("url") or (e["item"] if isinstance(e.get("item"), str) else (e.get("item") or {}).get("url", ""))
            kept = [e for e in rows if _key(str(where(e))) not in moved]
            if len(kept) != len(rows):
                counts, changed = (len(rows), len(kept)), True
                for i, entry in enumerate(kept, 1):
                    entry["position"] = i
                node["itemListElement"] = kept
                if "numberOfItems" in node:
                    node["numberOfItems"] = len(kept)
        return changed

    def block(m: re.Match) -> str:
        data = json.loads(m.group(2))
        return m.group(1) + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + m.group(3) if tidy(data) else m.group(0)
    return re.sub(r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)', block, markup, flags=re.S), *counts


def publish(root: Path) -> dict:
    from python.site_flow import _write_forward

    completed = complete(root)
    moved = forwards(root)
    for old, new in moved.items():
        target = _file(root, new)
        if not target.is_file() or _forwarded(target) or new in moved:
            raise RuntimeError(f"Forwarding target is not a page: {old} -> {new}")
        if "#" in new and f'id="{new.split("#")[1]}"' not in target.read_text("utf-8"):
            raise RuntimeError(f"Forwarding target has no such section: {new}")
        _write_forward(root, old, new)
    changed = 0
    for path in root.rglob("*.html"):
        markup = path.read_text("utf-8")
        if 'http-equiv="refresh"' in markup:
            old = re.search(r'content="0; url=([^"]+)"', markup)
            target = moved.get(_key(old.group(1))) if old else None
            if target:  # an older forward that pointed at a page retired here
                _write_forward(root, "/" + path.relative_to(root).as_posix().removesuffix("index.html"), target)
            continue
        here = "/" + path.relative_to(root).as_posix().removesuffix("index.html")
        fresh = re.sub(r'<section class="cr-guidance"><h2>New Acerpure Luxone research</h2>.*?</section>', "", markup, flags=re.S)
        if here in ("/answers/", "/hi/answers/"):  # the hub names each answer once; a retired one leaves the list
            fresh = re.sub(r'<li[^>]*><a href="([^"]+)">[^<]*</a></li>', lambda m: "" if _key(m.group(1)) in moved else m.group(0), fresh)
            fresh, before, after = prune_lists(fresh, moved)
            if before:
                fresh = re.sub(rf"\b{before}(?= (?:buying guides|buying questions|आम सवालों|सवालों))", str(after), fresh)
        fresh = relink(prune_lists(fresh, moved)[0], here, moved)
        if fresh != markup:
            path.write_text(_drop_repeats(fresh), "utf-8")
            changed += 1
    data = 0
    for path in (root / "data").glob("*.json"):
        if path.name == "mobile_query_answer_coverage.json":  # one record per question, retired ones included
            continue
        raw = path.read_text("utf-8")
        fresh = raw
        for old, new in moved.items():
            fresh = fresh.replace(f'"{old}"', f'"{new}"').replace(f'"{SITE}{old}"', f'"{SITE}{new}"')
        if fresh != raw:
            json.loads(fresh)
            path.write_text(fresh, "utf-8")
            data += 1
    return {"forwards": len(moved), "completed": completed, "pages_relinked": changed, "data_files": data}

"""Post-build "keep browsing" block for phone pages (English and Hindi).

Phone pages had few links to each other, so a visitor reaching one model had
nowhere obvious to go next. This adds one small block to every indexable
phone page: other phones from the same maker, the matching budget page when a
dated price is on record, and the two main buying guides. It only links to
pages that exist in the build and are indexable, and it never adds prices,
specs or claims of its own.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

MARK = 'id="browse-more"'
MAX_SAME_BRAND = 5

# (upper limit, English route, Hindi route, English label, Hindi label)
BUDGETS = (
    (10000, "/seo/phones-under-10000.html", "/hi/seo/phones-under-10000.html", "Phones under ₹10,000", "₹10,000 तक के फोन"),
    (15000, "/phones/under-15000/", "/hi/seo/phones-under-15000.html", "Phones under ₹15,000", "₹15,000 तक के फोन"),
    (20000, "/seo/phones-under-20000.html", "/hi/seo/phones-under-20000.html", "Phones under ₹20,000", "₹20,000 तक के फोन"),
    (25000, "/phones/under-25000/", None, "Phones under ₹25,000", "₹25,000 तक के फोन"),
    (30000, "/seo/phones-under-30000.html", "/hi/seo/phones-under-30000.html", "Phones under ₹30,000", "₹30,000 तक के फोन"),
    (50000, "/seo/phones-under-50000.html", "/hi/seo/phones-under-50000.html", "Phones under ₹50,000", "₹50,000 तक के फोन"),
)
GUIDES = (
    ("/guides/smartphone-buying-guide/", "/hi/guides/smartphone-buying-guide/",
     "Smartphone buying guide", "फोन खरीदने से पहले की गाइड"),
    ("/seo/battery-mah-vs-real-runtime.html", "/hi/seo/battery-mah-vs-real-runtime.html",
     "Battery: mAh vs real runtime", "बैटरी: mAh और असली चलने का समय"),
)
# Names whose first word is not the maker people browse by.
BRAND_ALIASES = {"apple": "Apple", "iphone": "Apple", "galaxy": "Samsung", "redmi": "Redmi",
                 "xiaomi": "Xiaomi", "poco": "POCO", "moto": "Motorola", "motorola": "Motorola"}


BRANDS = {"Apple", "Samsung", "Google", "iQOO", "Motorola", "Nothing", "OnePlus", "OPPO", "POCO",
          "realme", "Redmi", "Xiaomi", "vivo", "CMF", "Lava", "Infinix", "Tecno", "Honor"}


def _file(root: Path, route: str) -> Path:
    path = root / route.lstrip("/")
    return path / "index.html" if route.endswith("/") else path


def _indexable(root: Path, route: str | None) -> bool:
    if not route:
        return False
    path = _file(root, route)
    if not path.is_file():
        return False
    head = path.read_text(encoding="utf-8", errors="ignore")[:6000]
    robots = re.search(r'<meta name="robots" content="([^"]*)"', head)
    return not (robots and "noindex" in robots.group(1))


def _name(page: str) -> str | None:
    match = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)
    if not match:
        return None
    text = html.unescape(re.sub(r"<[^>]+>", " ", match.group(1)))
    text = re.sub(r"\s+", " ", text).strip()
    text = re.split(r"\s(?:specifications in India|India:|के स्पेसिफिकेशन|price in India)|:|\s[–—|-]\s", text, maxsplit=1, flags=re.I)[0]
    return text.strip(" :") or None


def _brand(name: str) -> str:
    first = name.split()[0]
    return BRAND_ALIASES.get(first.casefold(), first)


def _prices(root: Path) -> dict[str, int]:
    """English phone route -> dated reference price, where the build has one."""
    try:
        from python.phone_chooser import collect
        return {p["url"]: p["price"] for p in collect(root) if p.get("url") and p.get("price")}
    except Exception:  # The block still works without a price band.
        return {}


def _phones(root: Path, hindi: bool) -> list[tuple[str, str, str]]:
    base = root / ("hi/phones" if hindi else "phones")
    out = []
    for page in sorted(base.glob("*/index.html")):
        slug = page.parent.name
        if slug.startswith("under-") or slug in {"upcoming-india", "compare"}:
            continue
        route = f"/{'hi/' if hindi else ''}phones/{slug}/"
        if not _indexable(root, route):
            continue
        name = _name(page.read_text(encoding="utf-8", errors="ignore"))
        # Hub pages under /phones/ (repository, market reports) are not models.
        if name and _brand(name) in BRANDS:
            out.append((route, name, _brand(name)))
    return out


def block(route: str, name: str, brand: str, siblings, price: int | None, root: Path, hindi: bool) -> str:
    links = []
    # Start after this phone and wrap round, so every page of a large brand is
    # linked from somewhere instead of the same first five each time.
    family = [s for s in siblings if s[2] == brand]
    at = next((i for i, s in enumerate(family) if s[0] == route), -1)
    same = [s for s in family[at + 1:] + family[:max(at, 0)] if s[0] != route][:MAX_SAME_BRAND]
    if same:
        title = f"{brand} के और फोन" if hindi else f"More {brand} phones"
        links.append((title, [(r, n) for r, n, _ in same]))
    if len(same) < 3:
        # Small brands: the next phones in the list, so the page is not a dead end.
        at = next((i for i, s in enumerate(siblings) if s[0] == route), 0)
        others = [s for s in siblings[at + 1:] + siblings[:at] if s[2] != brand][:4]
        if others:
            links.append(("दूसरी कंपनियों के फोन" if hindi else "Other phones to look at",
                          [(r, n) for r, n, _ in others]))
    explore = []
    if price:
        for limit, en, hi_route, en_label, hi_label in BUDGETS:
            target = hi_route if hindi else en
            if price < limit and _indexable(root, target):
                explore.append((target, hi_label if hindi else en_label))
                break
    for en, hi_route, en_label, hi_label in GUIDES:
        target = hi_route if hindi else en
        if _indexable(root, target):
            explore.append((target, hi_label if hindi else en_label))
    if explore:
        links.append(("बजट और खरीदने की गाइड" if hindi else "Budgets and buying guides", explore))
    if not links:
        return ""
    heading = "और फोन देखें" if hindi else "Keep browsing"
    parts = [f'<section class="browse-more" {MARK} aria-labelledby="browse-more-title">'
             f'<h2 id="browse-more-title">{heading}</h2>']
    for title, items in links:
        parts.append(f"<h3>{html.escape(title)}</h3><ul>"
                     + "".join(f'<li><a href="{html.escape(r, quote=True)}">{html.escape(n)}</a></li>' for r, n in items)
                     + "</ul>")
    parts.append("</section>")
    return "".join(parts)


def apply(root: Path) -> int:
    root = Path(root)
    prices = _prices(root)
    changed = 0
    for hindi in (False, True):
        phones = _phones(root, hindi)
        for route, name, brand in phones:
            path = _file(root, route)
            page = path.read_text(encoding="utf-8")
            if MARK in page:
                continue
            english = route.replace("/hi/", "/", 1)
            section = block(route, name, brand, phones, prices.get(english), root, hindi)
            if not section:
                continue
            anchor = page.find('<section class="page-feedback"')
            if anchor < 0:
                anchor = page.rfind("</main>")
            if anchor < 0:
                continue
            path.write_text(page[:anchor] + section + page[anchor:], encoding="utf-8")
            changed += 1
    return changed


# --- Guides and answers ---------------------------------------------------

def _title(page: str) -> str | None:
    match = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)
    if not match:
        return None
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", match.group(1)))).strip() or None


def _listing(root: Path, routes) -> list[tuple[str, str]]:
    out = []
    for route in routes:
        if not _indexable(root, route):
            continue
        title = _title(_file(root, route).read_text(encoding="utf-8", errors="ignore"))
        if title:
            out.append((route, title))
    return out


def _rotated(items, route, count):
    at = next((i for i, item in enumerate(items) if item[0] == route), -1)
    return [item for item in items[at + 1:] + items[:max(at, 0)] if item[0] != route][:count]


def _insert(path: Path, section: str) -> bool:
    page = path.read_text(encoding="utf-8")
    if MARK in page:
        return False
    anchor = page.find('<section class="page-feedback"')
    if anchor < 0:
        anchor = page.rfind("</main>")
    if anchor < 0:
        return False
    path.write_text(page[:anchor] + section + page[anchor:], encoding="utf-8")
    return True


def _section(hindi: bool, groups) -> str:
    heading = "और पढ़ें" if hindi else "Keep reading"
    parts = [f'<section class="browse-more" {MARK} aria-labelledby="browse-more-title">'
             f'<h2 id="browse-more-title">{heading}</h2>']
    for title, items in groups:
        if items:
            parts.append(f"<h3>{html.escape(title)}</h3><ul>"
                         + "".join(f'<li><a href="{html.escape(r, quote=True)}">{html.escape(n)}</a></li>' for r, n in items)
                         + "</ul>")
    return "".join(parts) + "</section>"


def _budget(route: str) -> int | None:
    match = re.search(r"(\d{2})k\b|(\d{5})", route)
    if not match:
        return None
    return int(match.group(1)) * 1000 if match.group(1) else int(match.group(2))


def apply_guides(root: Path) -> int:
    """Guide pages link to other guides; answers link to same-budget answers."""
    root = Path(root)
    changed = 0
    for hindi in (False, True):
        prefix = "/hi" if hindi else ""
        guides = _listing(root, sorted(f"{prefix}/seo/{p.name}" for p in (root / prefix.lstrip("/") / "seo").glob("*.html")))
        for route, _ in guides:
            groups = [("और गाइड" if hindi else "More buying guides", _rotated(guides, route, 6))]
            changed += _insert(_file(root, route), _section(hindi, groups))
        answers = _listing(root, sorted(f"{prefix}/answers/{p.parent.name}/"
                                        for p in (root / prefix.lstrip("/") / "answers").glob("*/index.html")
                                        if p.parent.name not in {"coverage"}))
        for route, _ in answers:
            budget = _budget(route)
            if not budget:
                continue
            same = [a for a in answers if _budget(a[0]) == budget]
            nearby = _rotated(same, route, 6)
            if not nearby:
                continue
            title = (f"₹{budget:,} तक के और सवाल" if hindi else f"More questions under ₹{budget:,}")
            changed += _insert(_file(root, route), _section(hindi, [(title, nearby)]))
    return changed

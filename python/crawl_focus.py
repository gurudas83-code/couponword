"""Crawl-budget focus for Google Search Console "Discovered - not indexed".

GSC export 2026-12-14: 325 sitemap URLs were discovered but never crawled.
This step narrows what we ask Google to crawl so the strongest pages get
crawled first. Every change is reversible by editing the lists below.

1. Overlapping ₹15k landing pages -> noindex,follow. The canonical ₹15k
   destination is /phones/under-15000/ (the full researched hub).
2. Thin per-SKU earbud stubs under /accessories/earbuds-20/ebNN/ ->
   noindex,follow. The /accessories/earbuds-20/ hub keeps the content.
3. (Research hub /seo/india-smartphone-search-demand.html stays indexable by contract.)
4. Hindi (/hi/) leaf pages stay live, indexable and hreflang-linked, but are
   held out of the sitemap until their English twins start indexing. Set
   HOLD_HINDI_FROM_SITEMAP = False to release them.
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

SITE = "https://coupon-world.in"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"

CANONICAL_15K_HUB = "/phones/under-15000/"

NOINDEX_ROUTES = (
    "/seo/mobiles-under-15000-5g.html",
    "/seo/best-phone-under-15000-5g.html",
    "/seo/best-phone-under-15000-in-india.html",
    "/seo/mobile-under-10000-to-15000-5g.html",
    "/seo/best-5g-phone-under-15000-8gb-ram-256gb-rom.html",
    "/seo/mobiles-under-15000-reliance-digital.html",
    # GSC crawled-not-indexed: thin guides with no supporting pages
    "/guides/smartwatch-buying-guide/",  # no smartwatch research pages remain
    "/guides/wireless-audio-buying-guide/",  # overlaps /guides/earbuds-buying-guide/
)
# Spam-risk review 14 Dec 2026 (all 11 were "Discovered - never crawled" in GSC):
# ₹20k answers whose phone table is 80-100% the same list as a kept page
# (/answers/5000mah-battery-phone-under-20000/, /answers/6000mah-battery-phone-under-20000/,
# /answers/5g-mobile-under-20000/), two TV stubs whose 20 siblings are already noindex,
# and the ₹15k compare page whose full table already sits on /phones/under-15000/.
SPAM_RISK_ROUTES = (
    "/answers/gaming-phone-under-20k/",
    "/answers/redmi-nahi-chahiye-20k-ke-andar/",
    "/answers/fast-charging-phone-under-20000/",
    "/answers/120hz-display-phone-under-20000/",
    "/hi/answers/gaming-phone-under-20k/",
    "/hi/answers/redmi-nahi-chahiye-20k-ke-andar/",
    "/hi/answers/fast-charging-phone-under-20000/",
    "/hi/answers/120hz-display-phone-under-20000/",
    "/tvs/india-20/tv21/",
    "/tvs/india-20/tv22/",
    "/phones/under-15000/compare/",
)
NOINDEX_ROUTES = NOINDEX_ROUTES + SPAM_RISK_ROUTES
# eb12 stays indexable: Google had already indexed it (owner's Valid export, 18 Dec 2026).
NOINDEX_PATTERNS = (re.compile(r"^/accessories/earbuds-20/eb(?!12/)\d+/$"),)

HOLD_HINDI_FROM_SITEMAP = False  # off: site contracts keep /hi/ in the sitemap
HINDI_SITEMAP_KEEP = ("/hi/", "/hi/compare/")

_ROBOTS = re.compile(r'<meta\s+name=["\']robots["\'][^>]*>', re.I)
_NOINDEX = '<meta name="robots" content="noindex,follow">'


def _file_for(root: Path, route: str) -> Path:
    rel = route.lstrip("/")
    return root / rel / "index.html" if route.endswith("/") else root / rel


def _routes(root: Path) -> list[str]:
    routes = list(NOINDEX_ROUTES)
    for page in root.rglob("index.html"):
        route = "/" + page.parent.relative_to(root).as_posix() + "/"
        if any(p.match(route) for p in NOINDEX_PATTERNS):
            routes.append(route)
    return routes


def apply_noindex(root: Path) -> list[str]:
    """Mark low-value duplicates noindex,follow. Links stay crawlable."""
    changed = []
    for route in _routes(root):
        page = _file_for(root, route)
        if not page.is_file():
            continue
        html = page.read_text(encoding="utf-8")
        if _ROBOTS.search(html):
            new = _ROBOTS.sub(_NOINDEX, html, count=1)
        else:
            new = html.replace("</head>", _NOINDEX + "</head>", 1)
        if new != html:
            page.write_text(new, encoding="utf-8")
        changed.append(route)
    return changed


def trim_sitemap(root: Path) -> int:
    """Hold /hi/ leaf pages out of the sitemap (pages remain live)."""
    if not HOLD_HINDI_FROM_SITEMAP:
        return 0
    ET.register_namespace("", NS)
    path = root / "sitemap.xml"
    tree = ET.parse(path)
    urlset = tree.getroot()
    removed = 0
    for node in list(urlset):
        loc = node.find(f"{{{NS}}}loc")
        if loc is None or not loc.text:
            continue
        route = loc.text.replace(SITE, "", 1)
        if route.startswith("/hi/") and route not in HINDI_SITEMAP_KEEP:
            urlset.remove(node)
            removed += 1
    tree.write(path, encoding="utf-8", xml_declaration=True)
    return removed

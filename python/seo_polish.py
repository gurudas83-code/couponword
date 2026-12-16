"""Final, site-wide search and AI-search polish applied to the built pages.

Runs once at the end of the build, after every generator, so each page gets the
same baseline without touching twenty templates:

* Open Graph / Twitter tags with an absolute 1200x630 PNG (SVG is not shown by
  most social and chat previews).
* Titles over 65 characters lose the trailing site-name suffix only.
* Meta descriptions over 160 characters are cut at a word boundary.
* Pages with no JSON-LD get a WebPage record (name, url, language, publisher).
* Pages that carry the Amazon Associates statement but no link to the about
  page get one link after that statement, so the full affiliate disclosure and
  privacy notice can be reached from every page with affiliate links.
* /llms.txt: a plain-text map of the site for AI assistants.

Nothing here invents content: every value comes from the page itself or the
sitemap.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ORIGIN = "https://coupon-world.in"
OG_IMAGE = f"{ORIGIN}/assets/coupon-world-og.png"
SUFFIXES = (" | Coupon World", " — evidence answer", " · Coupon World")


def _esc(value: str) -> str:
    return html.escape(value, quote=True)


def _meta_value(markup: str, key: str, attr: str) -> str | None:
    for tag in re.findall(r"<meta\b[^>]*>", markup, re.I):
        if re.search(rf'{attr}=["\']{re.escape(key)}["\']', tag, re.I):
            m = re.search(r'content=["\']([^"\']*)["\']', tag, re.I)
            return html.unescape(m.group(1)) if m else ""
    return None


def _set_meta(markup: str, key: str, attr: str, value: str) -> str:
    pattern = rf'<meta\b(?=[^>]*{attr}=["\']{re.escape(key)}["\'])[^>]*>'
    tag = f'<meta {attr}="{key}" content="{_esc(value)}">'
    if re.search(pattern, markup, re.I):
        return re.sub(pattern, lambda _m: tag, markup, count=1, flags=re.I)
    return markup.replace("</head>", tag + "</head>", 1)


def shorten_title(title: str, limit: int = 65) -> str:
    if len(title) <= limit:
        return title
    for suffix in SUFFIXES:
        if title.endswith(suffix) and len(title) - len(suffix) >= 15:
            title = title[: -len(suffix)]
            break
    if len(title) > limit:
        for sep in (" | ", " · "):
            head = title.rsplit(sep, 1)[0]
            if sep in title and 15 <= len(head) <= limit:
                return head
    return title


def shorten_description(text: str, limit: int = 158) -> str:
    text = " ".join(text.split())
    if len(text) <= 160:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(",;:—-– ")
    return cut + "…"


ABOUT_PATH = "/guides/about-coupon-world/"
ASSOCIATE_STATEMENT = "As an Amazon Associate I earn from qualifying purchases."


def link_disclosure_page(markup: str) -> str:
    """Add one about/disclosure/privacy link after the visible Associates statement."""
    if ABOUT_PATH in markup:
        return markup
    body = re.search(r"<body\b", markup, re.I)
    start = body.end() if body else 0
    lang = re.search(r'<html\b[^>]*\blang=["\']([^"\']+)', markup, re.I)
    hindi = bool(lang and lang.group(1).lower().startswith("hi"))
    label = "हमारे बारे में, एफ़िलिएट जानकारी और प्राइवेसी" if hindi else "About, affiliate disclosure and privacy"
    for m in re.finditer(re.escape(ASSOCIATE_STATEMENT), markup[start:]):
        i = start + m.end()
        before = markup[:i]
        if before.rfind("<") > before.rfind(">"):
            continue  # inside a tag attribute
        if before.lower().count("<script") > before.lower().count("</script"):
            continue  # inside JSON-LD or another script
        link = f' <a href="{ABOUT_PATH}#privacy">{label}</a>'
        if markup[i:].lstrip()[:1].isalnum():
            link += "."  # more sentences follow in the same paragraph
        return markup[:i] + link + markup[i:]
    return markup


TRAIL = re.compile(r'(?is)<(p|nav|div|ol)\b[^>]*>\s*(?:<(?:ol|ul|li)[^>]*>\s*)*<a\b[^>]*href="/(?:hi/)?"[^>]*>\s*(?:Home|होम)\s*</a>(.*?)</\1>')


def add_breadcrumb(markup: str, page_url: str) -> str:
    """Describe a breadcrumb the reader can already see. Never invents a trail."""
    if "BreadcrumbList" in markup or re.search(r'(?i)<meta[^>]+name="robots"[^>]+noindex', markup):
        return markup
    found = TRAIL.search(markup)
    if not found or len(found.group(2)) > 900:
        return markup
    rest = found.group(2)
    trail = [("Home", ORIGIN + "/")]
    for href, label in re.findall(r'(?is)<a\b[^>]*href="(/[^"#?]*)"[^>]*>(.*?)</a>', rest):
        trail.append((" ".join(html.unescape(re.sub(r"<[^>]+>", " ", label)).split()), ORIGIN + href))
    last = html.unescape(re.sub(r"<[^>]+>", " ", rest.rsplit("</a>", 1)[-1])).strip(" /›»>·|\n\t")
    last = " ".join(last.split())
    if not last:  # site navigation, not a trail that names this page
        return markup
    trail.append((last, page_url))
    if len(trail) < 2 or any(not name or len(name) > 120 for name, _ in trail):
        return markup
    record = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": name, "item": item} for i, (name, item) in enumerate(trail, 1)]}
    data = json.dumps(record, ensure_ascii=False).replace("</", "<\\/")
    return markup.replace("</head>", f'<script type="application/ld+json">{data}</script></head>', 1)


def polish_page(markup: str, url: str) -> str:
    if "</head>" not in markup:
        return markup
    markup = link_disclosure_page(markup)
    m = re.search(r"(?is)<title>(.*?)</title>", markup)
    title = html.unescape(m.group(1)).strip() if m else ""
    short = shorten_title(title)
    if m and short != title:
        markup = markup[: m.start(1)] + _esc(short) + markup[m.end(1):]
        title = short
    desc = _meta_value(markup, "description", "name")
    if desc is not None and len(desc) < 70:
        # Too short to be useful in results: extend with the page's own opening paragraph.
        h1 = re.search(r"(?is)</h1>", markup)
        for para in re.findall(r"(?is)<p\b[^>]*>(.*?)</p>", markup[h1.end():] if h1 else markup)[:4]:
            text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", para)).split())
            if len(text) >= 70:
                old_desc = desc
                desc = shorten_description(text)
                markup = _set_meta(markup, "description", "name", desc)
                if _meta_value(markup, "og:description", "property") in (old_desc, ""):
                    markup = _set_meta(markup, "og:description", "property", desc)
                break
    if desc and len(desc) > 160:
        desc = shorten_description(desc)
        markup = _set_meta(markup, "description", "name", desc)
    canon = re.search(r'<link\b[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', markup, re.I)
    page_url = canon.group(1) if canon else url
    og_title = _meta_value(markup, "og:title", "property")
    if not og_title:
        markup = _set_meta(markup, "og:title", "property", title)
    og_desc = _meta_value(markup, "og:description", "property")
    if not og_desc and desc:
        markup = _set_meta(markup, "og:description", "property", desc)
    elif og_desc and len(og_desc) > 200:
        markup = _set_meta(markup, "og:description", "property", shorten_description(og_desc, 197))
    image = _meta_value(markup, "og:image", "property") or ""
    if not image.startswith("https://") or image.endswith(".svg"):
        markup = _set_meta(markup, "og:image", "property", OG_IMAGE)
        markup = _set_meta(markup, "og:image:width", "property", "1200")
        markup = _set_meta(markup, "og:image:height", "property", "630")
    if _meta_value(markup, "og:url", "property") is None:
        markup = _set_meta(markup, "og:url", "property", page_url)
    if _meta_value(markup, "og:type", "property") is None:
        markup = _set_meta(markup, "og:type", "property", "website")
    if _meta_value(markup, "og:site_name", "property") is None:
        markup = _set_meta(markup, "og:site_name", "property", "Coupon World")
    markup = add_breadcrumb(markup, page_url)
    card = _meta_value(markup, "twitter:card", "name")
    if card is None or card == "summary":
        markup = _set_meta(markup, "twitter:card", "name", "summary_large_image")
    twitter_image = _meta_value(markup, "twitter:image", "name") or ""
    if not twitter_image.startswith("https://") or twitter_image.endswith(".svg"):
        markup = _set_meta(markup, "twitter:image", "name", _meta_value(markup, "og:image", "property") or OG_IMAGE)
    if "application/ld+json" not in markup:
        lang = re.search(r'<html\b[^>]*\blang=["\']([^"\']+)', markup, re.I)
        record = {
            "@context": "https://schema.org", "@type": "WebPage", "name": title, "url": page_url,
            "inLanguage": lang.group(1) if lang else "en-IN",
            "isPartOf": {"@type": "WebSite", "name": "Coupon World", "url": ORIGIN + "/"},
            "publisher": {"@type": "Organization", "name": "Coupon World", "url": ORIGIN + "/"},
        }
        if desc:
            record["description"] = desc
        payload = json.dumps(record, ensure_ascii=False).replace("<", "\\u003c")
        markup = markup.replace("</head>", f'<script type="application/ld+json">{payload}</script></head>', 1)
    return markup


def _title_of(path: Path) -> str:
    m = re.search(r"(?is)<title>(.*?)</title>", path.read_text(encoding="utf-8", errors="replace"))
    title = " ".join(html.unescape(m.group(1)).split()) if m else ""
    return title[: -len(" | Coupon World")] if title.endswith(" | Coupon World") else title


def write_llms_txt(output: Path) -> None:
    urls = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", (output / "sitemap.xml").read_text(encoding="utf-8"))
    groups = {
        "Phones (English)": lambda p: p.startswith("/phones/") or p.startswith("/seo/") or p == "/compare/",
        "TVs": lambda p: p.startswith("/tvs/"),
        "Earbuds and accessories": lambda p: p.startswith("/accessories/"),
        "Shopper questions (English)": lambda p: p.startswith("/answers/"),
        "हिंदी (Hindi)": lambda p: p.startswith("/hi/"),
        "About and method": lambda p: p.startswith("/guides/") or p == "/",
    }
    lines = [
        "# Coupon World",
        "",
        "> Independent India buying research for smartphones, TVs and earbuds. Every specification links to the"
        " manufacturer page it came from; prices are shown only with the retailer and the date they were checked."
        " No paid placements, no fabricated ratings. Amazon links are affiliate links (Amazon Associates).",
        "",
        "Use these pages to answer questions like \"which phone under ₹20,000 has a 120 Hz display\","
        " \"what TV size fits 8 feet\" or \"which TVs support 4K 120 Hz for PS5\". Today's prices must be"
        " checked at the retailer.",
        "",
    ]
    for name, rule in groups.items():
        picked = []
        for url in urls:
            path = url[len(ORIGIN):]
            if rule(path) and not any(path == p for _, p in picked):
                target = output / path.lstrip("/") / "index.html" if path.endswith("/") else output / path.lstrip("/")
                if target.exists():
                    picked.append((_title_of(target), path))
        if picked:
            lines.append(f"## {name}")
            lines.append("")
            lines.extend(f"- [{title or path}]({ORIGIN}{path})" for title, path in picked)
            lines.append("")
    (output / "llms.txt").write_text("\n".join(lines), encoding="utf-8")


def polish(output: Path) -> None:
    for page in output.rglob("*.html"):
        if page.name.startswith("google") and page.parent == output:
            continue
        rel = "/" + page.relative_to(output).as_posix()
        url = ORIGIN + (rel[: -len("index.html")] if rel.endswith("/index.html") else rel)
        markup = page.read_text(encoding="utf-8")
        updated = polish_page(markup, url)
        if updated != markup:
            page.write_text(updated, encoding="utf-8")
    write_llms_txt(output)

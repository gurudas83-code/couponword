"""Page-by-page audit of the built site against Google Search and AI-search needs.

Every HTML page in the build is checked (sitemap pages and noindex pages).
Output: a JSON report and a CSV with one row per URL, the checks it fails and a
score. AI-search engines (ChatGPT search, Claude, Perplexity, Copilot) read the
same signals as Google plus: a clear answer near the top, explicit dates,
structured data and crawler access.

    python scripts/page_seo_ai_audit.py --root public --out reports/page_audit
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ORIGIN = "https://coupon-world.in"
TAG = "tag=guru07cc-21"
AI_BOTS = ("OAI-SearchBot", "Claude-SearchBot", "PerplexityBot", "Bingbot")

# check id -> (severity, what it means). Severity: critical blocks indexing or
# compliance, major hurts ranking or AI citation, minor is polish.
CHECKS = {
    "title": ("major", "Title present, 15-65 characters"),
    "description": ("major", "Meta description 70-160 characters"),
    "h1": ("major", "Exactly one H1"),
    "canonical": ("critical", "Canonical points to this page's own https URL"),
    "lang": ("minor", "<html lang> set"),
    "hreflang": ("minor", "hreflang targets exist and link back"),
    "og": ("minor", "og:title, og:description, absolute og:image"),
    "schema": ("major", "Valid JSON-LD structured data"),
    "date": ("major", "Visible updated/reviewed/checked date"),
    "words": ("major", "At least 300 words of visible text"),
    "answer_first": ("major", "A direct answer paragraph (25+ words) near the top"),
    "headings": ("minor", "At least two H2 sections"),
    "links_out": ("minor", "At least 3 internal links"),
    "links_in": ("major", "Linked from at least one other page"),
    "img_alt": ("minor", "Every image has an alt attribute (empty for decorative)"),
    "affiliate": ("critical", "Amazon links tagged, rel sponsored, Associates statement"),
    "size": ("minor", "HTML under 150 KB"),
    "clean": ("critical", "No fake claims, placeholders or leaked notes"),
    "sitemap": ("critical", "Indexable page is in sitemap; noindex page is not"),
}
FAKE = re.compile(r"(?i:best seller|only \d+ left|hurry|limited stock|\d(?:\.\d)? ?★|\b\d+ (?:ratings|reviews)\b|lorem|\bTBD\b|\{\{|\}\}|\bundefined\b|\bNaN\b)|\bDo not claim that\b")
DATE = re.compile(r"(?i)(updated|reviewed|checked|last|snapshot|observed|record|अपडेट|जाँच|जांच|समीक्षा|दिनांक|रिकॉर्ड|देखा गया)[^<]{0,60}?(20\d\d-\d\d-\d\d|\d{1,2} (?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* 20\d\d|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d{1,2},? 20\d\d)")


def text_of(fragment: str) -> str:
    fragment = re.sub(r"(?is)<(script|style|noscript|template)\b.*?</\1>", " ", fragment)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def url_for(root: Path, path: Path) -> str:
    rel = "/" + path.relative_to(root).as_posix()
    if rel.endswith("/index.html"):
        rel = rel[: -len("index.html")]
    return ORIGIN + rel


def meta(markup: str, key: str, attr: str = "name") -> str:
    for tag in re.findall(r"<meta\b[^>]*>", markup, re.I):
        if re.search(rf'{attr}=["\']{re.escape(key)}["\']', tag, re.I):
            m = re.search(r'content=["\']([^"\']*)["\']', tag, re.I)
            return html.unescape(m.group(1)).strip() if m else ""
    return ""


def internal_targets(url: str, markup: str) -> set[str]:
    out = set()
    for href in re.findall(r'<a\b[^>]*href=["\']([^"\'#]+)', markup, re.I):
        full = urljoin(url, html.unescape(href))
        parts = urlsplit(full)
        if parts.netloc in ("coupon-world.in", "www.coupon-world.in") and not parts.path.startswith("/assets/"):
            out.add(ORIGIN + parts.path)
    return out


def audit(root: Path) -> dict:
    sitemap = set(re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", (root / "sitemap.xml").read_text(encoding="utf-8")))
    pages = {}
    for path in sorted(root.rglob("*.html")):
        if path.name.startswith("google") and path.parent == root:
            continue
        pages[url_for(root, path)] = path.read_text(encoding="utf-8", errors="replace")
    inbound = defaultdict(set)
    for url, markup in pages.items():
        for target in internal_targets(url, markup):
            if target != url:
                inbound[target].add(url)
    hreflang = {url: dict(re.findall(r'<link\b[^>]*rel=["\']alternate["\'][^>]*hreflang=["\']([^"\']+)["\'][^>]*href=["\']([^"\']+)', m, re.I))
                for url, m in pages.items()}
    rows = []
    for url, markup in pages.items():
        robots = meta(markup, "robots").lower()
        indexable = "noindex" not in robots
        head_end = markup.lower().find("</head>")
        body = markup[head_end:] if head_end > 0 else markup
        text = text_of(body)
        words = len(text.split())
        fails = []
        title = html.unescape((re.search(r"(?is)<title>(.*?)</title>", markup) or [None, ""])[1]).strip()
        if not 15 <= len(title) <= 65:
            fails.append("title")
        desc = meta(markup, "description")
        if not 70 <= len(desc) <= 160:
            fails.append("description")
        if len(re.findall(r"<h1[\s>]", markup, re.I)) != 1:
            fails.append("h1")
        canon = re.search(r'<link\b[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', markup, re.I)
        if indexable and (not canon or canon.group(1).rstrip("/") != url.rstrip("/")):
            fails.append("canonical")
        if not re.search(r"<html\b[^>]*\blang=[\"'][a-z]", markup, re.I):
            fails.append("lang")
        alts = hreflang.get(url, {})
        for lang, target in alts.items():
            back = hreflang.get(target)
            if target != url and (back is None or url not in back.values()):
                fails.append("hreflang")
                break
        image = meta(markup, "og:image", "property")
        if not (meta(markup, "og:title", "property") and meta(markup, "og:description", "property") and image.startswith("https://")):
            fails.append("og")
        blocks = re.findall(r'(?is)<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', markup)
        types = []
        try:
            for block in blocks:
                data = json.loads(block)
                for item in (data.get("@graph", [data]) if isinstance(data, dict) else data):
                    t = item.get("@type") if isinstance(item, dict) else None
                    types.extend(t if isinstance(t, list) else [t] if t else [])
        except (ValueError, AttributeError):
            types = []
        if not types:
            fails.append("schema")
        # Dates are often wrapped in <time>/<strong>, so look in the visible text as well as the markup.
        h1_text = text_of(body[: (re.search(r"</h1>", body, re.I) or re.search(r"$", body)).end()])
        near_top = text[len(h1_text): len(h1_text) + 400] if h1_text and text.startswith(h1_text[:20]) else text[:600]
        # A dated eyebrow just above the H1 counts as a byline too.
        byline_date = re.search(r"\b\d{1,2} (?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* 20\d\d\b|\b20\d\d-\d\d-\d\d\b", h1_text[-160:] + " " + near_top, re.I)
        if not (DATE.search(body) or DATE.search(text) or byline_date or re.search(r"<time\b[^>]*datetime=", body, re.I)) and '"dateModified"' not in markup:
            fails.append("date")
        if words < 300:
            fails.append("words")
        h1_at = re.search(r"</h1>", body, re.I)
        after = body[h1_at.end(): h1_at.end() + 6000] if h1_at else body[:6000]
        paragraphs = [text_of(p) for p in re.findall(r"(?is)<p\b[^>]*>(.*?)</p>", after)[:4]]
        if not any(len(p.split()) >= 25 for p in paragraphs):
            fails.append("answer_first")
        if len(re.findall(r"<h2[\s>]", body, re.I)) < 2:
            fails.append("headings")
        out = internal_targets(url, markup) - {url}
        if len(out) < 3:
            fails.append("links_out")
        if url != ORIGIN + "/" and not inbound.get(url):
            fails.append("links_in")
        imgs = re.findall(r"<img\b[^>]*>", body, re.I)
        if any(not re.search(r'\balt=["\']', i, re.I) for i in imgs):  # alt="" is valid for decorative images
            fails.append("img_alt")
        amazon = re.findall(r'<a\b[^>]*href=["\']https://(?:www\.)?amazon\.in[^"\']*["\'][^>]*>', markup, re.I)
        if amazon and (any(TAG not in html.unescape(a) or "sponsored" not in a for a in amazon)
                       or "As an Amazon Associate I earn from qualifying purchases" not in markup):
            fails.append("affiliate")
        if len(markup.encode()) > 150_000:
            fails.append("size")
        fake = FAKE.search(text)
        if fake:
            fails.append("clean")
        in_sitemap = url in sitemap
        if indexable != in_sitemap:
            fails.append("sitemap")
        applicable = [c for c in CHECKS if not (c == "canonical" and not indexable)]
        score = round(100 * (1 - len(set(fails)) / len(applicable)))
        rows.append({
            "url": url, "indexable": indexable, "in_sitemap": in_sitemap, "score": score,
            "fails": sorted(set(fails), key=list(CHECKS).index),
            "critical": [f for f in set(fails) if CHECKS[f][0] == "critical"],
            "title": title, "title_len": len(title), "description_len": len(desc), "words": words,
            "schema_types": sorted(set(map(str, types))), "amazon_links": len(amazon),
            "inbound_links": len(inbound.get(url, ())), "kb": round(len(markup.encode()) / 1024),
            "clean_match": text[max(0, fake.start() - 60): fake.end() + 60] if fake else "",
        })
    robots_txt = (root / "robots.txt").read_text(encoding="utf-8") if (root / "robots.txt").exists() else ""
    site = {
        "ai_search_bots_allowed": [b for b in AI_BOTS if re.search(rf"User-agent:\s*{b}\s*\nAllow: /", robots_txt)],
        "llms_txt": (root / "llms.txt").exists(),
        "sitemap_urls": len(sitemap),
        "pages_checked": len(rows),
        "indexable_pages": sum(r["indexable"] for r in rows),
    }
    summary = defaultdict(int)
    for r in rows:
        if r["indexable"]:
            for f in r["fails"]:
                summary[f] += 1
    return {"site": site, "checks": CHECKS, "indexable_failures": dict(summary), "pages": rows}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("public"))
    parser.add_argument("--out", type=Path, default=Path("reports/page_audit"))
    parser.add_argument("--fail-on-critical", action="store_true")
    args = parser.parse_args(argv)
    report = audit(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.with_suffix(".json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    with args.out.with_suffix(".csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["url", "indexable", "in_sitemap", "score", "fails", "critical", "title_len", "description_len", "words", "schema_types", "amazon_links", "inbound_links", "kb"])
        for r in sorted(report["pages"], key=lambda r: (not r["indexable"], r["score"], r["url"])):
            w.writerow([r["url"], r["indexable"], r["in_sitemap"], r["score"], " ".join(r["fails"]), " ".join(r["critical"]),
                        r["title_len"], r["description_len"], r["words"], " ".join(r["schema_types"]), r["amazon_links"], r["inbound_links"], r["kb"]])
    idx = [r for r in report["pages"] if r["indexable"]]
    print(f"PAGE AUDIT: {len(report['pages'])} pages, {len(idx)} indexable, mean score {sum(r['score'] for r in idx) / max(1, len(idx)):.0f}")
    print("site:", json.dumps(report["site"]))
    print("indexable failures:", json.dumps(dict(sorted(report["indexable_failures"].items(), key=lambda x: -x[1]))))
    critical = [r["url"] for r in idx if r["critical"]]
    print("pages with critical issues:", len(critical))
    for r in idx:
        if r["critical"]:
            print("  CRITICAL", r["url"], r["critical"], r.get("clean_match") or "")
    return 1 if (args.fail_on_critical and critical) else 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Publish source-backed India launch prices, independently of current store quotes."""
from datetime import date
from functools import lru_cache
import html
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
ROUTE = re.compile(r"/(?:hi/)?(?:phones|tvs|accessories)/(?:[a-z0-9-]+/)+")
CATALOGUES = {
    "phones": ("/phones/", "/hi/phones/"),
    "tvs": ("/tvs/", "/hi/tvs/"),
    "accessories": ("/accessories/", "/hi/accessories/", "/accessories/earbuds-20/", "/hi/accessories/earbuds-20/"),
}
HEADING = re.compile(r"<h[234]\b[^>]*>.*?</h[234]>", re.S | re.I)
LINK = re.compile(r"""<a\b[^>]*\bhref\s*=\s*["']([^"']+)["']""", re.I)


def load_prices(path=None):
    rows = json.loads((path or ROOT / "data/india_product_launch_prices.json").read_text(encoding="utf-8"))
    seen = set()
    anchors = set()
    for row in rows:
        routes = row["routes"]
        key = row.get("phone_anchor")
        if key is not None:
            if not re.fullmatch(r"[a-z0-9-]+", key) or key in anchors:
                raise ValueError("Invalid or duplicate phone catalogue anchor")
            anchors.add(key)
        if (not routes and not key) or any(not ROUTE.fullmatch(r) or r in seen for r in routes) or len(set(routes)) != len(routes):
            raise ValueError("Invalid or duplicate India launch-price route")
        if not row["model"].strip() or not row["brand"].strip():
            raise ValueError("Model and source publisher are required")
        source = urlsplit(row["source"])
        if source.scheme != "https" or not source.hostname or source.username:
            raise ValueError("Use a direct HTTPS brand source or brand-issued announcement")
        if date.fromisoformat(row["announced"]) > date.today():
            raise ValueError("Future India launch date")
        if not row["variants"] or any(
            type(p["inr"]) is not int or p["inr"] <= 0 or not p["label"].strip()
            for p in row["variants"]
        ) or len({p["label"] for p in row["variants"]}) != len(row["variants"]):
            raise ValueError("Use positive integer INR and unique exact variants")
        seen.update(routes)
    return rows


def inr(amount):
    s = str(amount)
    if len(s) <= 3:
        return "₹" + s
    head, tail = s[:-3], s[-3:]
    groups = []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return "₹" + ",".join(groups + [tail])


def snippet(row, hindi, *, compact=False):
    esc = html.escape
    title = "भारत की लॉन्च कीमत" if hindi else "India launch price"
    label = "ब्रांड की घोषणा" if hindi else "Brand announcement"
    note = "आज की दुकान या ऑफ़र की कीमत नहीं।" if hindi else "Not a current store or offer price."
    amounts = " · ".join(esc(p["label"]) + " " + inr(p["inr"]) for p in row["variants"])
    if compact:
        return (f'<p class="cw-launch-price">{title}: {amounts} · '
                f'<a href="{esc(row["source"], quote=True)}">{row["announced"]}</a></p>')
    return (f'<p class="cw-launch-price"><strong>{title}:</strong> {amounts}. '
            f'<a href="{esc(row["source"], quote=True)}">{esc(row["brand"])}: {label} ({row["announced"]})</a>. {note}</p>')


@lru_cache(maxsize=1)
def catalogue_launch_rows():
    return {r["phone_anchor"]: r for r in load_prices() if r.get("phone_anchor")}


def catalogue_snippet(anchor):
    row = catalogue_launch_rows().get(anchor)
    return snippet(row, False) if row else ""


def publish_launch_prices(output):
    rows = load_prices()
    by_route = {route: row for row in rows for route in row["routes"]}
    touched = 0

    def update(route, callback):
        nonlocal touched
        file = output / route.strip("/") / "index.html"
        if not file.is_file():
            return
        before = file.read_text(encoding="utf-8")
        if 'class="cw-launch-price"' in before:
            return
        after = callback(before)
        if before != after:
            file.write_text(after, encoding="utf-8")
            touched += 1

    for route, row in by_route.items():
        update(route, lambda s: re.sub(r"</h1\s*>", lambda m: m[0] + snippet(row, route.startswith("/hi/")),
                                     s, count=1, flags=re.I))
    for routes in CATALOGUES.values():
        for route in routes:
            hindi = route.startswith("/hi/")

            def with_card_price(m):
                hit = next((by_route[urlsplit(html.unescape(href)).path]
                            for href in LINK.findall(m[0])
                            if urlsplit(html.unescape(href)).netloc in ("", "coupon-world.in", "www.coupon-world.in")
                            and urlsplit(html.unescape(href)).path in by_route), None)
                return m[0] + (snippet(hit, hindi, compact=True) if hit else "")

            update(route, lambda s: HEADING.sub(with_card_price, s))
    return touched

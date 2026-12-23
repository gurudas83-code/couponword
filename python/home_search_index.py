"""Small name -> page index behind the homepage search suggestions.

Contains only pages that exist in this build. No prices, ratings or stock.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROUTE = "data/home_search_index.json"
GUIDE_GLOBS = ("seo/*.html", "guides/*/index.html", "answers/*/index.html", "phones/under-*/index.html")
TITLE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.I | re.S)
NOINDEX = re.compile(r'<meta[^>]+name="robots"[^>]+noindex', re.I)
REFRESH = re.compile(r'http-equiv=["\']?refresh', re.I)
# Exact pages published outside the phone directory feed.
STANDALONE = (("vivo X500 Pro", "/phones/vivo-x500-pro/"),)
# Earbuds whose own page answers more than the shared list does.
OWN_PAGE = {"OnePlus Buds Pro 3": "/accessories/earbuds-20/eb12/"}
EXTRA_TERMS = ((re.compile(r"\b(?:fold|flip|razr)", re.I), "foldable folding"),)


def _file(output: Path, url: str) -> Path:
    path = url.split("#")[0].lstrip("/")
    return output / path / "index.html" if path.endswith("/") or not path else output / path


def entries(output: Path) -> list[dict]:
    rows, seen = [], set()

    def add(name: str, url: str, kind: str, terms: str = "") -> None:
        key = (kind, name.lower())
        if key in seen or not _file(output, url).is_file():
            return
        seen.add(key)
        row = {"n": name, "u": url, "k": kind}
        if terms:
            row["t"] = terms
        rows.append(row)

    directory = json.loads((output / "data/phone_directory.json").read_text(encoding="utf-8"))["phones"]
    phones = [(v["name"], v["url"]) for v in directory.values()] + list(STANDALONE)
    for name, url in sorted(phones, key=lambda x: x[0].lower()):
        add(name, url, "phone", " ".join(t for pattern, t in EXTRA_TERMS if pattern.search(name)))

    from python.tv_50_live_page import load_50_rows
    from python.tv_picker import model_route, use_tags
    for row in load_50_rows():
        add(f'{row["brand"]} {row["model"]}', model_route(row), "tv",
            f'{row["size"]} inch {row["size"]}inch {row.get("panel", "")} {" ".join(use_tags(row))}'.lower())

    research = json.loads((output / "data/assistant_category_research.json").read_text(encoding="utf-8"))["records"]
    earbuds = output / "accessories/earbuds-20/index.html"
    page = html.unescape(earbuds.read_text(encoding="utf-8")) if earbuds.is_file() else ""
    for row in research:
        if row["category"] == "tvs":
            continue
        name = row["model"] if row["model"].lower().startswith(row["brand"].lower()) else f'{row["brand"]} {row["model"]}'
        kind = "earbuds" if row["category"] == "earbuds" else "accessory"
        noise = " ".join(str(s["value"]) for s in row["specifications"] if "ANC" in s["label"])
        terms = "noise cancelling anc" if noise and not re.search(r"\bno\b", noise, re.I) else ""
        url = "/accessories/earbuds-20/" if kind == "earbuds" and row["model"] in page else "/accessories/"
        add(name, OWN_PAGE.get(name, url), kind, terms)

    for pattern in GUIDE_GLOBS:
        for path in sorted(output.glob(pattern)):
            markup = path.read_text(encoding="utf-8")
            heading = TITLE.search(markup)
            if not heading or NOINDEX.search(markup) or REFRESH.search(markup):
                continue
            name = html.unescape(re.sub(r"<[^>]+>", " ", heading.group(1)))
            name = re.sub(r"\s+", " ", name).strip()
            url = "/" + path.relative_to(output).as_posix().removesuffix("index.html")
            add(name, url, "guide")
    return rows


def write(output: Path) -> int:
    rows = entries(output)
    if sum(r["k"] == "phone" for r in rows) < 200:
        raise RuntimeError("Homepage search index lost most phone pages")
    target = output / ROUTE
    target.write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    return len(rows)

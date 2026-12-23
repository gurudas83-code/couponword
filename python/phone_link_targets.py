"""Send links that name one phone to that phone's page, in the page's own language.

Two faults were found on indexed pages on 23 December 2026:

* ranking tables on English pages opened the Hindi page of a phone;
* some links searched the home page for "name + price + date", which matches
  nothing, so the visitor landed on an empty result.

Only links whose text or query is exactly one known phone are changed.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import quote_plus, unquote_plus

from python.phone_list_facts import _key

LINK = re.compile(r'(<a\b[^>]*?\bhref=")([^"]+)("[^>]*>)(.*?)(</a>)', re.S)
SEARCH = re.compile(r"^(?:/hi)?/?#mobileResearchSearch\?q=(.+)$")
PRICE_TAIL = re.compile(r"\s*·\s*₹.*$", re.S)


def targets(root: Path) -> dict[str, dict[str, str]]:
    rows = json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
    page = (root / "hi/phones/all/index.html").read_text("utf-8")
    found: dict[str, dict[str, str]] = {}
    for row in rows:
        key, own = _key(row["n"]), row["u"]
        old = f"/hi/phones/model-specs/{key}/"
        if row.get("h") and "#" not in own and (root / f"hi{own}index.html").exists():
            hindi = "/hi" + own
        elif (root / old.lstrip("/") / "index.html").exists():
            hindi = old
        else:
            slug = own.rstrip("/").split("/")[-1].split("#")[-1]
            hindi = f"/hi/phones/all/#{slug}" if f'id="{slug}"' in page else own
        found[key] = {"en": own, "hi": hindi}
    return found


def retarget(markup: str, language: str, phones: dict[str, dict[str, str]], route: str = "") -> tuple[str, int]:
    changed = 0

    def one(match: re.Match) -> str:
        nonlocal changed
        start, href, middle, text, end = match.groups()
        address, new = html.unescape(href), None
        query = SEARCH.match(address)
        if query:
            phone = phones.get(_key(PRICE_TAIL.sub("", unquote_plus(query.group(1))).strip()))
            new = phone and phone[language]
            if new == route:  # a page's own search button must not lead back to itself
                new = "/#mobileResearchSearch?q=" + quote_plus(PRICE_TAIL.sub("", unquote_plus(query.group(1))))
                if new == address:
                    return match.group(0)
        elif language == "en" and re.match(r"/hi/phones/(?!all/)[^#?]+/$", address) and not re.search("[\u0900-\u097f]", text):
            phone = phones.get(_key(address.rstrip("/").split("/")[-1]))
            new = phone and phone["en"]
        if not new or new == address:
            return match.group(0)
        changed += 1
        return f"{start}{html.escape(new, quote=True)}{middle}{text}{end}"

    body = re.search(r"<main\b.*</main>", markup, re.S)
    if not body:
        return markup, 0
    return markup[:body.start()] + LINK.sub(one, body.group(0)) + markup[body.end():], changed


def publish(root: Path) -> dict:
    phones, links, pages = targets(root), 0, 0
    for path in sorted(root.rglob("*.html")):
        markup = path.read_text("utf-8")
        if "mobileResearchSearch?q=" not in markup and "/hi/phones/" not in markup:
            continue
        language = "hi" if path.relative_to(root).parts[0] == "hi" else "en"
        new, count = retarget(markup, language, phones, "/" + path.relative_to(root).as_posix().removesuffix("index.html"))
        if count:
            path.write_text(new, "utf-8")
            links, pages = links + count, pages + 1
    return {"links": links, "pages": pages}

#!/usr/bin/env python3
"""List the product pages that have waited longest for a fresh look at the maker's page.

Reads the built site and data/page_rechecks.json. Makes no network calls.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path

LEDGER = Path(__file__).resolve().parents[1] / "data/page_rechecks.json"
RESULTS = ("same", "fixed", "gone", "unread")
KINDS = ("phone", "tv", "accessory")
# Hubs and guides inside the product folders, not one product.
HUBS = re.compile(r"/tvs/(?:\d+-inch|how-to-choose|tv-size-calculator|india-\d+)/|/accessories/earbuds-20/$")
OTHER_SITES = re.compile(r"https://(?:[\w-]+\.)*(?:amazon|flipkart|croma|reliancedigital|vijaysales|coupon-world|youtube|youtu|google|linksredirect|wikimedia|wa|creativecommons|github)\.")


def ledger(path: Path = LEDGER) -> dict:
    pages = json.loads(path.read_text(encoding="utf-8"))["pages"]
    for address, line in pages.items():
        if not re.fullmatch(r"/(phones|tvs|accessories)/[a-z0-9/-]+/", address):
            raise ValueError(f"{address}: not a product page address")
        if date.fromisoformat(str(line.get("checked"))) > date.today():
            raise ValueError(f"{address}: checked is in the future")
        if line.get("result") not in RESULTS:
            raise ValueError(f"{address}: result must be one of {', '.join(RESULTS)}")
        if not str(line.get("source") or "").startswith("https://"):
            raise ValueError(f"{address}: give the https page that was opened")
        if line["result"] == "fixed" and not line.get("note"):
            raise ValueError(f"{address}: say in note what was corrected")
    return pages


def products(root: Path) -> list[dict]:
    """Every product with its own page, with the newest date in its structured data."""
    directory = json.loads((root / "data/phone_directory.json").read_text(encoding="utf-8"))["phones"]
    addresses = {(row["url"], "phone") for row in directory.values() if "#" not in row["url"]}
    for folder, pattern, kind in (("tvs", "*/index.html", "tv"), ("accessories", "**/index.html", "accessory")):
        for page in (root / folder).glob(pattern):
            address = "/" + page.relative_to(root).as_posix().removesuffix("index.html")
            if address != f"/{folder}/" and not HUBS.search(address):
                addresses.add((address, kind))
    found = []
    for address, kind in sorted(addresses):
        page = root / address.strip("/") / "index.html"
        text = page.read_text(encoding="utf-8") if page.is_file() else ""
        if not text or 'http-equiv="refresh"' in text:
            continue
        links = [u for u in re.findall(r'<a\b[^>]*href="(https://[^"]+)"', text) if not OTHER_SITES.match(u)]
        dates = re.findall(r'"dateModified":\s*"(\d{4}-\d\d-\d\d)', text)
        found.append({"kind": kind, "page": address, "dated": max(dates, default="0000-00-00"),
                      "maker": links[0] if links else "find the maker's India page"})
    return found


def queue(root: Path, pages: dict | None = None) -> list[dict]:
    pages = ledger() if pages is None else pages
    rows = products(root)
    for row in rows:
        row["rechecked"] = pages.get(row["page"], {}).get("checked", "")
    return sorted(rows, key=lambda r: (r["rechecked"], r["dated"], r["page"]))


def pick(rows: list[dict], limit: int) -> list[dict]:
    """A fair share for each kind, so 300 phones do not hold back TVs and earbuds."""
    kinds = [k for k in KINDS if any(r["kind"] == k for r in rows)]
    lanes = {k: [r for r in rows if r["kind"] == k] for k in kinds}
    chosen, order = [], ["phone", "tv", "phone", "accessory", "phone"]
    while len(chosen) < limit and any(lanes.values()):
        for kind in order:
            if lanes.get(kind) and len(chosen) < limit:
                chosen.append(lanes[kind].pop(0))
    return chosen


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("public"))
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    rows = queue(args.root)
    never = sum(not r["rechecked"] for r in rows)
    print(f"{len(rows)} product pages; {never} not read again yet")
    for row in pick(rows, args.limit):
        print(f'{row["kind"]:9} {row["page"]}  page date {row["dated"]}  last recheck {row["rechecked"] or "never"}  {row["maker"]}')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

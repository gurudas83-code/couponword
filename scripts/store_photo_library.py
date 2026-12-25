"""Write docs/STORE_PHOTO_LIBRARY.md: which listed phones have our own photo, and which still need one.

Run after a build: python scripts/store_photo_library.py --root public
"""
import argparse
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from python.owner_phone_photos import load


def library(root: Path) -> str:
    own = load(ROOT)
    ours = {row["url"] for row in own.values()}
    page = (root / "phones/all/index.html").read_text("utf-8")
    other, none, shown = [], [], []
    for card in re.findall(r'<article class="repo-phone".*?</article>', page, re.S):
        found = re.search(r'<h3><a href="([^"]+)">([^<]+)', card)
        if not found:
            continue
        route, name = found[1], html.unescape(found[2])
        target = root / route.strip("/") / "index.html"
        both = card + (target.read_text("utf-8") if target.is_file() else "")
        used = set(re.findall(r'src="(/assets/phone-photos/[^"]+)"', both))
        (shown if used & ours else other if used else none).append((name, route))
    rows = "\n".join(f'| {r["name"]} | {1 + len(r.get("closeups", []))} | ' + ", ".join(
        f'`{Path(v["url"]).name}`' for v in (r, *r.get("closeups", []))) + " |" for r in sorted(own.values(), key=lambda r: r["name"].casefold()))
    listed = lambda items: "\n".join(f"- [{n}](https://coupon-world.in{u})" for n, u in items) or "- None"
    return (f"# Store photo library\n\nMade by `scripts/store_photo_library.py`. Files are in `assets/phone-photos/`; "
            f"the record is `data/owner_phone_photos.json`.\n\n## Our own photos: {len(own)} phones\n\n"
            f"| Phone | Photos | Files |\n| --- | --- | --- |\n{rows}\n\n"
            f"## Licensed photo now, ours would be better: {len(other)}\n\n{listed(other)}\n\n"
            f"## No real photo yet: {len(none)}\n\n{listed(none)}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT / "public")
    text = library(parser.parse_args().root)
    (ROOT / "docs/STORE_PHOTO_LIBRARY.md").write_text(text, "utf-8")
    print("\n".join(line for line in text.splitlines() if line.startswith("## ")))

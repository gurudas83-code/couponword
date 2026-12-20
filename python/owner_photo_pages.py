"""Place Coupon World's own in-store phone photos on pages that lack a model photo.

Photos are taken by the site owner in retail stores; captions say so. A generic
illustration figure on the same page is replaced, never shown alongside.
"""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "data" / "owner_photo_pages.json"
CAPTION = "In-store photo taken by Coupon World · colour shown is one of the India options"
CAPTION_HI = "यह फ़ोटो Coupon World ने स्टोर में ख़ुद ली है · दिखाया गया रंग भारत में मिलने वाले रंगों में से एक है"
_ILLUSTRATION = re.compile(r'<figure><img src="/assets/new-mobile-art/[a-z0-9-]+\.svg"[^>]*><figcaption>[^<]*</figcaption></figure>')


def figure(photo: str, name: str, hindi: bool = False) -> str:
    from PIL import Image
    with Image.open(ROOT / photo.lstrip("/")) as im:
        w, h = im.size
    return ('<figure class="cw-owner-photo" style="margin:1rem 0;max-width:560px">'
            f'<img src="{escape(photo, quote=True)}" width="{w}" height="{h}" loading="lazy" decoding="async" '
            f'style="width:100%;height:auto;display:block;border-radius:12px" alt="'
            + (f'{escape(name, quote=True)} की स्टोर में ली गई फ़ोटो' if hindi else f'In-store photo of {escape(name, quote=True)}')
            + f'"><figcaption>{CAPTION_HI if hindi else CAPTION}</figcaption></figure>')


def inject(output: Path) -> int:
    rows = json.loads(REGISTRY.read_text(encoding="utf-8"))
    done = 0
    for route, row in rows.items():
        page = output / route.strip("/") / "index.html"
        photo = row["photo"]
        if not page.is_file() or not (ROOT / photo.lstrip("/")).is_file():
            raise ValueError("owner photo page or asset missing: " + route)
        html = page.read_text(encoding="utf-8")
        if photo in html:
            continue
        fig = figure(photo, row["name"], hindi=bool(re.search(r'<html[^>]+lang="hi', html)))
        replace = row.get("replace_img")
        if replace:
            pattern = re.compile(r'<img src="' + re.escape(replace) + r'"[^>]*>')
            html, n = pattern.subn(fig.replace("\\", "\\\\"), html, count=1)
            if not n:
                raise ValueError("placeholder image not found for owner photo: " + route)
        elif _ILLUSTRATION.search(html):
            html = _ILLUSTRATION.sub(fig, html, count=1)
        else:
            html, n = re.subn(r"(</h1>)", r"\1" + fig.replace("\\", "\\\\"), html, count=1)
            if not n:
                raise ValueError("no h1 for owner photo: " + route)
        page.write_text(html, encoding="utf-8")
        done += 1
    return done

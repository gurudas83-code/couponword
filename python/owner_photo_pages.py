"""Place Coupon World's own in-store phone photos on pages that lack a model photo.

Photos are taken by the site owner in retail stores; captions say so. A generic
illustration figure on the same page is replaced, never shown alongside.
"""
from __future__ import annotations

import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
from python.owner_phone_photos import detail_assignments
CAPTION = "In-store photo taken by Coupon World · colour shown is one of the India options"
CAPTION_HI = "यह फ़ोटो Coupon World ने स्टोर में ख़ुद ली है · दिखाया गया रंग भारत में मिलने वाले रंगों में से एक है"
_ILLUSTRATION = re.compile(r'<figure><img src="/assets/new-mobile-art/[a-z0-9-]+\.svg"[^>]*><figcaption>[^<]*</figcaption></figure>')


def figure(photo: str, name: str, hindi: bool = False, w: int = 1200, h: int = 1200) -> str:
    return ('<figure class="cw-owner-photo" style="margin:1rem 0;max-width:560px">'
            f'<img src="{escape(photo, quote=True)}" width="{w}" height="{h}" loading="lazy" decoding="async" '
            f'style="width:100%;height:auto;display:block;border-radius:12px" alt="'
            + (f'{escape(name, quote=True)} की स्टोर में ली गई फ़ोटो' if hindi else f'In-store photo of {escape(name, quote=True)}')
            + f'"><figcaption>{CAPTION_HI if hindi else CAPTION}</figcaption></figure>')


def gallery(row: dict, hindi: bool) -> str:
    """Lightweight original photos, with click-through access at full size."""
    views = []
    for image in (dict(row, url=row["photo"]), *row["closeups"]):
        url = escape(image["url"], quote=True)
        alt = escape(row["name"] + " — " + image["alt_hi" if hindi else "alt"], quote=True)
        views.append(
            f'<a href="{url}"><img src="{url}" alt="{alt}" width="{image["width"]}" '
            f'height="{image["height"]}" loading="lazy" decoding="async" '
            'style="display:block;width:100%;height:auto;border-radius:12px"></a>'
        )
    label = "बड़ा देखने के लिए फ़ोटो पर टैप करें।" if hindi else "Select a photo to enlarge it."
    return ('<figure id="phone-photos" class="cw-owner-gallery" style="margin:1rem 0;max-width:36rem;scroll-margin-top:6rem">'
            '<div style="display:grid;grid-template-columns:3fr 2fr;gap:8px;align-items:start">'
            + "".join(views) + f'</div><figcaption>© Coupon World · {label}</figcaption></figure>')


def inject(output: Path) -> int:
    rows = detail_assignments(ROOT)
    done = 0
    for route, row in rows.items():
        page = output / route.strip("/") / "index.html"
        photo = row["photo"]
        if not page.is_file() or not (ROOT / photo.lstrip("/")).is_file():
            raise ValueError("owner photo page or asset missing: " + route)
        html = page.read_text(encoding="utf-8")
        marker = 'id="phone-photos"' if row.get("closeups") else photo
        if marker in html:
            continue
        hindi = bool(re.search(r'<html[^>]+lang="hi', html))
        fig = gallery(row, hindi) if row.get("closeups") else figure(photo, row["name"], w=row["width"], h=row["height"], hindi=hindi)
        replace = row.get("replace_img")
        if replace:
            pattern = re.compile(r'<img src="' + re.escape(replace) + r'"[^>]*>')
            if row.get("closeups"):
                pattern = re.compile(r'<figure[^>]*>\s*' + pattern.pattern + r'(?:(?!</figure>).)*</figure>', re.DOTALL)
            html, n = pattern.subn(lambda _: fig, html, count=1)
            if not n:
                raise ValueError("placeholder image not found for owner photo: " + route)
        elif row.get("closeups"):
            # Keep the price and verdict hero in place when the route has no old figure.
            html, n = re.subn(r'(<section id="buyer-variants")', lambda m: fig + m[1], html, count=1)
            if not n:  # A newly added phone's page has no variants section.
                html, n = re.subn(r"(</h1>)", lambda m: m[1] + fig, html, count=1)
            if not n:
                raise ValueError("no place for owner gallery: " + route)
        elif _ILLUSTRATION.search(html):
            html = _ILLUSTRATION.sub(fig, html, count=1)
        else:
            html, n = re.subn(r"(</h1>)", r"\1" + fig.replace("\\", "\\\\"), html, count=1)
            if not n:
                raise ValueError("no h1 for owner photo: " + route)
        page.write_text(html, encoding="utf-8")
        done += 1
    return done

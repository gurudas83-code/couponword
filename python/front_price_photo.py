"""Only exact owner photos or properly credited existing local licensed photos."""
from functools import lru_cache
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]

@lru_cache(maxsize=1)
def photos():
    from python.owner_phone_photos import load
    registry = {}
    for f in ("mobile_model_photos.json", "mobile_intake_model_photos.json"):
        for key, row in json.loads((ROOT / "data" / f).read_text(encoding="utf-8")).items():
            source = urlsplit(row.get("source", ""))
            licence = urlsplit(row.get("license_url", ""))
            if source.hostname == "commons.wikimedia.org" and licence.hostname == "creativecommons.org":
                if all(k in row for k in ("url", "author", "license", "width", "height")):
                    registry[key] = row
    for key, row in load(ROOT).items():
        registry[key] = dict(url=row["url"], width=row["width"], height=row["height"],
                             owner=True, in_store=row.get("in_store", True))
    return registry


def photo(key, label, *, hindi=False, root=ROOT):
    row = photos().get(key, {})
    url = row.get("url", "")
    if not re.fullmatch(r"/assets/phone-photos/[a-z0-9.-]+\.(?:jpg|jpeg|webp|png)", url) or not (root / url.lstrip("/")).is_file():
        return ""
    if row.get("owner"):
        if row["in_store"]:
            credit = "Coupon World की असली स्टोर फ़ोटो" if hindi else "In-store photo by Coupon World"
        else:
            credit = "Coupon World की फ़ोटो" if hindi else "Photo by Coupon World"
    else:
        credit = (f'<a href="{escape(row["source"])}">{escape(row["author"])}</a> · '
                  f'<a href="{escape(row["license_url"])}">{escape(row["license"])}</a> · '
                  + ("आकार बदला गया" if hindi else "resized"))
    note = "रंग अलग हो सकता है" if hindi else "shown colour may differ"
    alt = f"{label} की असली मॉडल फ़ोटो" if hindi else f"Photo of {label}"
    return (f'<figure class="cw-front-photo"><img src="{url}" alt="{escape(alt)}" width="{int(row["width"])}" '
            f'height="{int(row["height"])}" loading="lazy" decoding="async">'
            f'<figcaption>{credit} · {note}</figcaption></figure>')

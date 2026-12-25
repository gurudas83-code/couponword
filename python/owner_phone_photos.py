"""One exact-model registry for Coupon World's own phone photos."""
from functools import lru_cache
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "data/owner_phone_photos.json"
ABOUT = "https://coupon-world.in/guides/about-coupon-world/"


@lru_cache(maxsize=8)
def load(root: Path = ROOT) -> dict:
    rows = json.loads((root / REGISTRY).read_text(encoding="utf-8"))
    files, routes = set(), set()
    for key, row in rows.items():
        if not re.fullmatch(r"[a-z0-9+ -]+\|[a-z0-9+ -]+", key) or not row["name"].strip():
            raise ValueError(f"Invalid owner phone photo: {key}")
        closeups = row.get("closeups", [])
        if closeups and (len(closeups) not in (1, 2) or not (row.get("catalogue_photo") or row.get("recent_page") or row.get("detail_routes"))):
            raise ValueError(f"Expected one or two close-ups for a photo that has a page: {key}")
        for image in [row, *closeups]:
            path = image["url"]
            if (not re.fullmatch(r"/assets/phone-photos/[a-z0-9-]+\.(?:jpg|jpeg|png|webp)", path)
                    or path in files or not (root / path.lstrip("/")).is_file()
                    or any(type(image[k]) is not int or image[k] <= 0 for k in ("width", "height"))
                    or (closeups and not all(image.get(k, "").strip() for k in ("alt", "alt_hi")))):
                raise ValueError(f"Invalid owner phone photo: {key} {path}")
            files.add(path)
        for route, opts in row.get("detail_routes", {}).items():
            if (not re.fullmatch(r"/(?:hi/)?(?:phones|products)/(?:[a-z0-9-]+/)+", route)
                    or route in routes or set(opts) - {"replace_img"}):
                raise ValueError(f"Invalid owner phone detail route: {route}")
            routes.add(route)
    return rows


def owner_assets(root: Path = ROOT) -> dict:
    return {k: (row["url"].rsplit("/", 1)[1], row["width"], row["height"])
            for k, row in load(root).items()}


def detail_assignments(root: Path = ROOT) -> dict:
    return {route: {"photo": row["url"], "name": row["name"], "width": row["width"], "height": row["height"], **{k: row[k] for k in ("alt", "alt_hi", "closeups") if k in row}, **opts}
            for row in load(root).values() for route, opts in row.get("detail_routes", {}).items()}


def catalogue_photos(root: Path = ROOT) -> dict:
    return {k: {"url": row["url"], "source": ABOUT, "author": row.get("author", "Coupon World"),
                "license": "Coupon World original photo", "license_url": ABOUT, "owner_photo": True,
                "width": row["width"], "height": row["height"],
                **{field: row[field] for field in ("alt", "alt_hi", "closeups") if field in row}}
            for k, row in load(root).items() if row.get("catalogue_photo")}

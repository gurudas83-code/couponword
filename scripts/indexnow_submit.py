"""Tell IndexNow search engines (Bing, Yandex, Seznam, Naver) which pages changed.

Two steps around a Pages deploy:

  prepare  (before upload)  hash every sitemap page in the artifact, compare with
                            the manifest that is live right now, write the new
                            manifest into the artifact and the changed URLs to a
                            file outside it.
  submit   (after deploy)   POST those changed URLs to api.indexnow.org.

Only URLs listed in sitemap.xml are ever submitted, so noindex pages never leak.
Network failures are reported but never fail the deploy.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

HOST = "coupon-world.in"
ORIGIN = f"https://{HOST}"
KEY = "c4de64799d6b2f35f3dc7fb21247aa55"
KEY_LOCATION = f"{ORIGIN}/{KEY}.txt"
MANIFEST = "data/indexnow-manifest.json"
ENDPOINT = "https://api.indexnow.org/indexnow"
MAX_URLS = 10000


def sitemap_urls(root: Path) -> list[str]:
    xml = (root / "sitemap.xml").read_text(encoding="utf-8")
    return [url for url in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml) if url.startswith(ORIGIN + "/")]


def page_file(root: Path, url: str) -> Path:
    path = url[len(ORIGIN):]
    if path.endswith("/"):
        return root / path.lstrip("/") / "index.html"
    return root / path.lstrip("/")


def build_manifest(root: Path) -> dict[str, str]:
    manifest = {}
    for url in sitemap_urls(root):
        target = page_file(root, url)
        if target.is_file():
            manifest[url] = hashlib.sha256(target.read_bytes()).hexdigest()
    return manifest


def changed_urls(current: dict[str, str], previous: dict[str, str] | None) -> list[str]:
    if previous is None:
        return sorted(current)
    return sorted(url for url, digest in current.items() if previous.get(url) != digest)


def payload(urls: list[str]) -> dict:
    return {"host": HOST, "key": KEY, "keyLocation": KEY_LOCATION, "urlList": urls[:MAX_URLS]}


def fetch_live_manifest() -> dict[str, str] | None:
    try:
        with urlopen(Request(f"{ORIGIN}/{MANIFEST}", headers={"User-Agent": "CouponWorldIndexNow/1.0"}), timeout=20) as res:
            data = json.loads(res.read().decode("utf-8"))
        return data.get("pages") if isinstance(data, dict) else None
    except (URLError, OSError, ValueError) as exc:
        print(f"IndexNow: no live manifest ({exc}); every sitemap URL counts as changed")
        return None


def prepare(root: Path, out: Path) -> list[str]:
    current = build_manifest(root)
    urls = changed_urls(current, fetch_live_manifest())
    target = root / MANIFEST
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"pages": current}, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    out.write_text(json.dumps(urls) + "\n", encoding="utf-8")
    print(f"IndexNow: {len(current)} sitemap pages, {len(urls)} new or changed")
    return urls


def submit(urls_file: Path) -> int:
    urls = json.loads(urls_file.read_text(encoding="utf-8")) if urls_file.exists() else []
    if not urls:
        print("IndexNow: nothing changed, nothing submitted")
        return 0
    body = json.dumps(payload(urls)).encode("utf-8")
    request = Request(ENDPOINT, data=body, method="POST",
                      headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": "CouponWorldIndexNow/1.0"})
    try:
        with urlopen(request, timeout=30) as res:
            print(f"IndexNow: submitted {min(len(urls), MAX_URLS)} URLs, HTTP {res.status}")
    except (URLError, OSError) as exc:
        # 200/202 = accepted; 403 = key not yet live; 422 = URL/host mismatch. Never block a deploy.
        print(f"::warning::IndexNow submit failed: {exc}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("prepare", "submit"))
    parser.add_argument("--root", type=Path, default=Path("public"))
    parser.add_argument("--urls-file", type=Path, default=Path("indexnow-urls.json"))
    args = parser.parse_args(argv)
    if args.step == "prepare":
        prepare(args.root, args.urls_file)
        return 0
    return submit(args.urls_file)


if __name__ == "__main__":
    sys.exit(main())

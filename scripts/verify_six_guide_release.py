"""Read-only receipt and six-page verification after Pages deploys."""
import json
import os
import re
from pathlib import Path
from time import sleep
from urllib.error import HTTPError
from urllib.request import Request, urlopen

if __package__:
    from .guide_daily import DATA, ROUTES
else:
    from guide_daily import DATA, ROUTES

ORIGIN = "https://coupon-world.in/"
ROOT = Path("public")
TRIES = 10


def main_text(body):
    main = re.search(rb"<main\b[^>]*>(.*?)</main>", body, re.S)
    if not main:
        return b""
    content = re.sub(rb"<(script|style)\b.*?</\1>", b"", main[1], flags=re.S)
    return b" ".join(re.sub(rb"<[^>]+>", b" ", content).split())


def compare(route, expected, body):
    if route == DATA:
        return "" if json.loads(body) == json.loads(expected) else "receipt differs"
    canonical = ('rel="canonical" href="' + ORIGIN + route + '"').encode()
    if canonical not in body or len(re.findall(rb"<h1\b", body)) != 1:
        return "canonical or H1"
    evidence = rb'<details id="six-guide-check".*?</details>'
    if re.findall(evidence, expected, re.S) != re.findall(evidence, body, re.S):
        return "price evidence differs"
    # A guide with no matched API rows still needs this build's visible answers.
    visible = main_text(body)
    if not visible or visible != main_text(expected):
        return "guide text differs"
    return ""


def verify(fetch):
    checks = {}
    if (ROOT / DATA).is_file():
        checks[DATA] = (ROOT / DATA).read_bytes()
    for name in ROUTES:
        checks[name.removesuffix("index.html")] = (ROOT / name).read_bytes()
    release = os.environ.get("GITHUB_RUN_ID", "local")
    issues = {}
    for attempt in range(TRIES):
        for route, expected in list(checks.items()):
            url = ORIGIN + route
            try:
                # Use a release-specific cache key, as for the other Pages checks.
                body = fetch(f"{url}?run={release}-{attempt}" if attempt % 2 == 0 else url)
                issue = compare(route, expected, body)
            except HTTPError as exc:
                issue = f"HTTP {exc.code}"
            except (OSError, ValueError, KeyError) as exc:
                issue = type(exc).__name__
            if issue:
                if issues.get(route) != issue:
                    print("SIX_GUIDE_WAIT", route, issue, flush=True)
                issues[route] = issue
                continue
            if route == DATA:
                value = json.loads(expected)
                print("SIX_GUIDE_LIVE", route, value["day"], value["attempts"], len(value["history"]))
            else:
                print("SIX_GUIDE_LIVE", route, "OK")
            del checks[route]
        if not checks:
            return
        if attempt < TRIES - 1:
            sleep(8)
    raise SystemExit("Live guide or receipt mismatch: " + ", ".join(f"{k} ({issues[k]})" for k in checks))


def read(url):
    headers = {"User-Agent": "CouponWorldReleaseMonitor/1.0", "Cache-Control": "no-cache"}
    with urlopen(Request(url, headers=headers), timeout=12) as response:
        return response.read(4_000_000)


if __name__ == "__main__":
    verify(read)

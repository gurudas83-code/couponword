"""Read-only receipt and six-page verification after Pages deploys."""
import json
import re
from pathlib import Path
from time import sleep
from urllib.request import Request, urlopen

from guide_daily import DATA, ROUTES

ORIGIN = "https://coupon-world.in/"
ROOT = Path("public")


def verify(fetch):
    checks = {}
    if (ROOT / DATA).is_file():
        checks[DATA] = (ROOT / DATA).read_bytes()
    for name in ROUTES:
        checks[name.removesuffix("index.html")] = (ROOT / name).read_bytes()
    for attempt in range(4):
        for route, expected in list(checks.items()):
            url = ORIGIN + route
            try:
                body = fetch(url + "?cw_verify=" + str(attempt))
                if route == DATA:
                    value = json.loads(body)
                    if value != json.loads(expected):
                        continue
                    print("SIX_GUIDE_LIVE", route, value["day"], value["attempts"], len(value["history"]))
                else:
                    canonical = ('rel="canonical" href="' + url + '"').encode()
                    if canonical not in body or len(re.findall(rb"<h1\b", body)) != 1:
                        continue
                    evidence = rb'<details id="six-guide-check".*?</details>'
                    if re.findall(evidence, expected, re.S) != re.findall(evidence, body, re.S):
                        continue
                    print("SIX_GUIDE_LIVE", route, "OK")
                del checks[route]
            except (OSError, ValueError, KeyError):
                continue
        if not checks:
            return
        if attempt < 3:
            sleep(10)
    raise SystemExit("Live guide or receipt mismatch: " + ", ".join(checks))


def read(url):
    with urlopen(Request(url, headers={"Cache-Control": "no-cache"}), timeout=8) as response:
        return response.read(4_000_000)


if __name__ == "__main__":
    verify(read)

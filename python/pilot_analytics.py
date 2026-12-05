"""Use the existing first-party site's GA4 property on reviewed entry pages only."""
from pathlib import Path
import re

PILOT_PAGES = (
    "seo/india-30-phone-price-watch.html",
    "phones/under-15000/index.html",
    "tvs/tv-size-calculator/index.html",
    "hi/tvs/tv-size-calculator/index.html",
)
STARTER = "/assets/pilot-analytics.js"
GA_CONFIG = re.compile(r"""gtag\(\s*['"]config['"]\s*,\s*['"](G-[A-Z0-9]{6,20})['"]""")


def inject(output: Path) -> None:
    """Only the compiled site is changed; the homepage tag stays as-is."""
    props = set(GA_CONFIG.findall((output / "index.html").read_text(encoding="utf-8")))
    if len(props) != 1:
        raise ValueError("Expected one configured homepage GA4 property")
    ga_id = props.pop()
    tag = f'<script defer src="{STARTER}?v=1" data-cw-ga-id="{ga_id}"></script>'
    for route in PILOT_PAGES:
        page = output / route
        markup = page.read_text(encoding="utf-8")
        if tag in markup:
            continue
        if markup.count("</head>") != 1 or STARTER in markup or "googletagmanager.com/gtag/" in markup:
            raise ValueError("Unexpected or duplicate analytics setup: " + route)
        page.write_text(markup.replace("</head>", tag + "\n</head>", 1), encoding="utf-8")

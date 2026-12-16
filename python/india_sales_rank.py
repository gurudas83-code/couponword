"""Counterpoint's published India best-seller ranks, shown on the matching phone pages.

Source: Counterpoint Research, "Top 5 Smartphone Models Share For 8 Countries",
India, Q3 2026 (July-September), checked 14 December 2026. Counterpoint publishes
only the top five; nothing below rank 5 is inferred here.
"""
from __future__ import annotations

from html import escape
from pathlib import Path

from .india_top5_buyers import enhance, read_data

SOURCE = "https://counterpointresearch.com/en/insights/top-5-smartphone-model-share-8-countries"
CHECKED = "14 December 2026"

# route -> (rank, sales share %, model name as Counterpoint lists it)
RANKS = {
    "/phones/india-sales-coverage-2026/oppo-a6x-5g/": (1, 4, "OPPO A6X 5G"),
    "/phones/under-15000/oppo-a6x-5g/": (1, 4, "OPPO A6X 5G"),
    "/phones/india-sales-coverage-2026/vivo-y11-5g/": (2, 3, "vivo Y11 5G"),
    "/phones/india-sales-coverage-2026/vivo-y31-5g/": (3, 3, "vivo Y31 5G"),
    "/phones/apple-iphone-17/": (4, 3, "Apple iPhone 17 5G"),
    "/hi/phones/apple-iphone-17/": (4, 3, "Apple iPhone 17 5G"),
    "/phones/india-sales-coverage-2026/vivo-y21-5g/": (5, 3, "vivo Y21 5G"),
}


def note(route: str) -> str:
    rank, share, model = RANKS[route]
    link = f'<a href="{SOURCE}" rel="noopener noreferrer">Counterpoint</a>'
    if route.startswith("/hi/"):
        text = (f"भारत में बिक्री रैंक: {link} की Q3 2026 (जुलाई–सितंबर) सबसे ज़्यादा बिकने वाले फ़ोन की सूची में "
                f"No. {rank}, बिक्री में {share}% हिस्सा ({escape(model)})। यह बाज़ार की रैंकिंग है, "
                f"हमारी सिफ़ारिश या टेस्ट का नतीजा नहीं। जाँचा: 14 दिसंबर 2026।")
    else:
        text = (f"India sales rank: No. {rank} in {link}'s best-selling smartphones for Q3 2026 "
                f"(July–September), with {share}% of sales ({escape(model)}). This is a market ranking, "
                f"not our recommendation or a test result. Checked {CHECKED}.")
    return f'<p class="india-sales-rank" id="india-sales-rank">{text}</p>'


def apply(root: Path) -> list[str]:
    """Insert the rank line after the first paragraph under each page's single h1."""
    entries = read_data()
    done = []
    for route in RANKS:
        page = root / route.strip("/") / "index.html"
        if not page.is_file():
            continue
        html = page.read_text(encoding="utf-8")
        if route in entries:
            updated = enhance(route, html, note(route), entries)
            if updated != html:
                page.write_text(updated, encoding="utf-8")
                done.append(route)
            continue
        if 'id="india-sales-rank"' in html or html.count("</h1>") != 1:
            continue
        # After the first paragraph under the h1, so the lead/price line stays first.
        cut = html.find("</p>", html.index("</h1>"))
        if cut < 0:
            continue
        cut += len("</p>")
        page.write_text(html[:cut] + note(route) + html[cut:], encoding="utf-8")
        done.append(route)
    return done

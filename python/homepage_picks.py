"""Homepage "start here" block: source-checked phones by budget and TVs by size.

Selection is rule-based and stated on the page (not a ranking):
  phones  official manufacturer evidence + a model page + a dated price reference;
          up to two per budget band, most documented fields first, brands varied.
  TVs     every catalogue TV that passes the documented gaming rule, plus links
          to each screen-size guide.
Prices are shown only with retailer and date. No ratings, urgency or stock claims.
"""
from __future__ import annotations

import html
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from python.phone_research_pages import model_title, slug_for

BANDS = (
    ("Up to ₹20,000", 0, 20000),
    ("₹20,000 – ₹30,000", 20001, 30000),
    ("Above ₹30,000", 30001, 10**9),
)
MARKER = "<!-- CW_HOME_PICKS -->"
RECENT_MARKER = "<!-- CW_HOME_RECENT_CARDS -->"
RECENT_DEFAULT = '<p id="mobileResearchNewCount">Open a model to see its specifications and sources.</p>'
RECENT_FEEDS = ("india_sales_eight_research", "india_recent_manufacturer_research")
TV_PREVIEW_COUNT = 4


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def spec(card: dict, key: str):
    item = card.get("specifications", {}).get(key)
    return item.get("value") if isinstance(item, dict) else None


def chipset(card: dict) -> str | None:
    value = str(spec(card, "chipset") or "").replace("®", "").replace("™", "").strip().rstrip(".")
    return value if re.search(r"(?i)snapdragon|dimensity|helio|exynos|tensor|bionic|\bA\d{2}\b|unisoc|kirin", value) else None


def reference(card: dict) -> tuple[int, str, str] | None:
    ref = card.get("research_budget_reference") or {}
    price, retailer = ref.get("reference_price_inr"), ref.get("retailer")
    day = re.search(r"\d{4}-\d{2}-\d{2}", str(ref.get("checked_at") or ""))
    if not (isinstance(price, int) and retailer and day):
        return None
    y, m, d = day.group(0).split("-")
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    return price, retailer, f"{int(d)} {months[int(m) - 1]} {y}"


def amazon_link(card: dict) -> str | None:
    for link in card.get("retailer_search_links", []):
        # The build tags every amazon.in href afterwards (python.affiliate_links).
        if link.get("retailer") == "Amazon" and link.get("url", "").startswith("https://www.amazon.in/"):
            return link["url"]
    return None


def pick_phones(cards: list[dict], pages: set[str]) -> list[tuple[str, list[dict]]]:
    eligible = [c for c in cards if c.get("status") == "OFFICIAL_VERIFIED" and slug_for(c) in pages
                and reference(c) and amazon_link(c)]
    eligible.sort(key=lambda c: (-len(c.get("specifications", {})), slug_for(c)))
    groups = []
    for label, low, high in BANDS:
        band = [c for c in eligible if low <= reference(c)[0] <= high]
        chosen = []
        for c in band:  # one per brand first, then fill
            if len(chosen) < 2 and c["brand"] not in {x["brand"] for x in chosen}:
                chosen.append(c)
        for c in band:
            if len(chosen) < 2 and c not in chosen:
                chosen.append(c)
        if chosen:
            groups.append((label, chosen))
    return groups


def phone_card(card: dict, band: str = "") -> str:
    slug, name = slug_for(card), f'{card["brand"]} {card["model"]}'
    price, retailer, day = reference(card)
    ref = card.get("research_budget_reference") or {}
    ram, storage = ref.get("ram_gb"), ref.get("storage_gb")
    variant = f" for {ram} GB + {storage} GB" if isinstance(ram, int) and isinstance(storage, int) else ""
    facts = []
    if chipset(card):
        facts.append(chipset(card))
    size, hz = spec(card, "display_inches"), spec(card, "display_refresh_max_hz")
    if size:
        # Same unit style as the rest of the site ("6.7-inch"); value unchanged.
        facts.append(f'{size}-inch display' + (f", {hz} Hz" if hz else ""))
    if spec(card, "battery_mah_typical"):
        facts.append(f'{spec(card, "battery_mah_typical")} mAh')
    if spec(card, "rear_main_mp"):
        facts.append(f'{spec(card, "rear_main_mp")} MP main camera')
    badge = f'<span class="cw-pick-band">{esc(band)}</span>' if band else ""
    return (
        f'<article class="cw-pick">{badge}<h4><a href="/phones/{esc(slug)}/">{esc(name)}</a></h4>'
        f'<ul>{"".join(f"<li>{esc(f)}</li>" for f in facts)}</ul>'
        f'<p class="cw-pick-price">₹{price:,}{esc(variant)} on {esc(retailer)} · price checked {esc(day)}</p>'
        f'<a class="cw-pick-cta" href="{esc(amazon_link(card))}" rel="sponsored nofollow">Check today\'s price on Amazon ↗</a>'
        f'<a class="cw-pick-more" href="/phones/{esc(slug)}/">Full specifications</a></article>'
    )


def recent_phones(output: Path, *, today: date | None = None) -> tuple[str, int]:
    """Pre-render the same sourced intake, without a second client-side sort."""
    today = today or datetime.now(timezone.utc).date()
    cutoff = today - timedelta(days=365)
    selected = {}
    for name in RECENT_FEEDS:
        feed = json.loads((output / "data" / (name + ".json")).read_text(encoding="utf-8"))
        for card in feed["model_cards"]:
            if card.get("market_intake") is not True or not card.get("source_urls"):
                continue
            launch = card.get("india_launch_date")
            if launch and not cutoff <= date.fromisoformat(launch) <= today:
                continue
            route = card.get("detail_url") or ""
            if not re.fullmatch(r"/phones/[a-z0-9-]+/(?:[a-z0-9-]+/)?", route):
                continue
            if not (output / route.strip("/") / "index.html").is_file():
                continue
            key = card["model_key"]
            if key in selected:
                raise RuntimeError(f"Duplicate homepage phone identity: {key}")
            selected[key] = card
    cards = sorted(selected.values(), key=lambda c: c["model_key"])
    cards.sort(key=lambda c: (bool(c.get("recent_source_intake")), c.get("research_checked_at") or ""), reverse=True)
    lines = []
    for card in cards[:6]:
        details = card.get("specifications") or {}
        fact = ""
        for field, label in (("battery_mah_typical", "Battery"), ("battery_capacity_description", "Battery"),
                             ("battery_and_charging", "Battery and charging"), ("chipset", "Processor")):
            entry = details.get(field) or {}
            value = entry.get("value")
            if value in (None, "") or not str(entry.get("source_url") or "").startswith("https://"):
                continue
            value = f"{value} mAh" if field == "battery_mah_typical" and isinstance(value, (int, float)) else str(value)
            value = value if len(value) <= 95 else value[:92].rstrip() + "…"
            fact = f'<p><strong>{label}:</strong> {esc(value)}</p>'
            break
        availability = ('<p>Launch price: ₹1,34,999 (12 GB + 256 GB), checked 16 Dec 2026.</p>'
                        if card["detail_url"] == "/phones/new-india-mobiles/motorola-signature-27/" else "")
        lines.append(
            f'<article class="mobile-research-result-card cw-home-recent-brief" data-mobile-model-card="{esc(card["model_key"])}">'
            f'<h3><a class="research-model-name-link" href="{esc(card["detail_url"])}">{esc(model_title(card))}</a></h3>{fact}{availability}</article>'
        )
    return "".join(lines), len(cards)


def tv_cards() -> list[str]:
    from python.tv_50_live_page import load_50_rows
    from python.tv_picker import model_route, shop_urls, use_tags
    rows = [r for r in load_50_rows() if "gaming" in use_tags(r)]
    cards = []
    for r in rows:
        name = f'{r["brand"]} {r["model"]}'
        # Same unit style as the rest of the site ("120 Hz"); values unchanged.
        refresh = re.sub(r"(\d)Hz\b", r"\1 Hz", str(r.get("refresh")))
        hdmi = re.sub(r"(\d)Hz\b", r"\1 Hz", str(r.get("hdmi", "")))
        cards.append(
            f'<article class="cw-pick"><h4><a href="{esc(model_route(r))}">{esc(name)}</a></h4>'
            f'<ul><li>{esc(r["size"])}-inch</li><li>Native refresh {esc(refresh)}</li>'
            f'<li>{esc(hdmi if hdmi.upper().startswith("HDMI") else "HDMI: " + hdmi)}</li></ul>'
            f'<a class="cw-pick-cta" href="{esc(shop_urls(r)["amazon"])}" rel="sponsored nofollow">Check today\'s price on Amazon ↗</a>'
            f'<a class="cw-pick-more" href="{esc(model_route(r))}">Full specifications</a></article>'
        )
    return cards


STYLE = (
    "<style>.cw-picks{margin:32px auto}.cw-picks h2{margin:0 0 4px}.cw-picks .cw-picks-rule{color:#5b6473;font-size:.9rem;margin:0 0 16px}"
    ".cw-picks h3{margin:20px 0 10px;font-size:1.05rem}.cw-pick-grid{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(220px,1fr))}"
    ".cw-pick{border:1px solid #dfe3ea;border-radius:12px;padding:14px;background:#fff;display:flex;flex-direction:column;gap:6px}"
    ".cw-pick-band{align-self:flex-start;font-size:.75rem;font-weight:700;color:#0f766e;background:#e6f4f1;border-radius:999px;padding:2px 10px}.cw-pick h4{margin:0;font-size:1rem}.cw-pick ul{margin:0;padding-left:18px;font-size:.9rem}"
    ".cw-pick-price{font-size:.82rem;color:#5b6473;margin:0}.cw-pick-cta{display:block;text-align:center;background:#0f766e;color:#fff;border-radius:8px;"
    "padding:10px 12px;font-weight:600;text-decoration:none;margin-top:auto}.cw-pick-more{font-size:.85rem;text-align:center}"
    ".cw-size-row{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}.cw-size-row a{border:1px solid #0f766e;border-radius:999px;padding:6px 14px;"
    "text-decoration:none;color:#0f766e;font-weight:600}.cw-pick-more-tvs{margin:12px 0}.cw-pick-more-tvs>summary{cursor:pointer;font-weight:650;margin-bottom:10px}</style>"
)


def block(output: Path) -> str:
    catalogue = json.loads((output / "data/mobile_research_catalogue.json").read_text(encoding="utf-8"))
    pages = {p.name for p in (output / "phones").iterdir() if (p / "index.html").exists()}
    groups = pick_phones(catalogue["model_cards"], pages)
    phones = ('<h3>Phones by budget</h3><div class="cw-pick-grid">'
              + "".join(phone_card(c, label) for label, cards in groups for c in cards) + "</div>")
    sizes = [p.name for p in sorted((output / "tvs").glob("*-inch")) if (p / "index.html").exists()]
    size_row = "".join(f'<a href="/tvs/{esc(s)}/">{esc(s.split("-")[0])}″ TVs</a>' for s in
                       sorted(sizes, key=lambda s: int(s.split("-")[0])))
    tvs = tv_cards()
    first, other = tvs[:TV_PREVIEW_COUNT], tvs[TV_PREVIEW_COUNT:]
    more = (f'<details class="cw-pick-more-tvs"><summary>Show {len(other)} more gaming TVs</summary>'
            f'<div class="cw-pick-grid">{"".join(other)}</div></details>') if other else ""
    return (
        STYLE
        + '<section class="container cw-picks" id="startHere" aria-labelledby="startHereTitle">'
        '<h2 id="startHereTitle">Start here: source-checked phones and TVs</h2>'
        '<p>Picked by a fixed rule, not a ranking. No one paid to be here.</p>'
        '<details class="cw-picks-how"><summary>How these are picked</summary><p class="cw-picks-rule">Phones with a manufacturer-verified spec sheet and a dated price check, '
        'up to two per budget, most documented specs first; TVs that meet our documented gaming rule (native 120 Hz+ and HDMI 2.1 '
        'or a 4K 120 Hz input). This is not a ranking and no one paid for placement. Prices below are dated checks, not live prices; Amazon shows today\'s price.</p></details>'
        f'{phones}'
        '<h3>TVs: choose by screen size</h3>'
        f'<div class="cw-size-row">{size_row}</div>'
        f'<h3>Gaming TVs for PS5 / Xbox</h3><div class="cw-pick-grid">{"".join(first)}</div>{more}'
        '<p><a href="/tvs/">Open the full TV catalogue →</a></p>'
        '<p class="cw-picks-rule">As an Amazon Associate I earn from qualifying purchases. '
        '<a href="/guides/about-coupon-world/">How we research and earn</a></p>'
        "</section>"
    )


def tidy_late_blocks(markup: str, output: Path) -> str:
    """Fold blocks that earlier steps append before </main> into the guides section.

    Those steps also serve their own pages and tests, so they stay unchanged.
    The same routes remain linked from the homepage, once each.
    """
    for pattern in (
        r'<section class="container premium-panel"><h2>Current phones under ₹15,000</h2>.*?</section>',
        r'<section class="comparison-discovery" id="cw-comparison-guide-entry">.*?</section>',
        r'<section class="container"><h2><a href="/answers/">.*?</section>',
    ):
        markup = re.sub(pattern, "", markup, flags=re.S)
    answers = ('<a href="/answers/">Answers to buying questions</a>'
               if (output / "answers/index.html").is_file() else "")
    return markup.replace("<!-- CW_HOME_ANSWERS_LINK -->", answers, 1)


def inject(output: Path) -> None:
    index = output / "index.html"
    markup = index.read_text(encoding="utf-8")
    if 'id="startHere"' in markup or MARKER not in markup:
        if MARKER not in markup:
            raise RuntimeError("homepage marker for start-here block not found")
        return
    if markup.count(RECENT_MARKER) != 1 or markup.count(RECENT_DEFAULT) != 1:
        raise RuntimeError("homepage recent-phone markers moved")
    cards, count = recent_phones(output)
    count_label = (f"{count} recently added phones in the searchable catalogue. "
                   "Open a model to see its specifications and sources.") if count else "Browse the linked phone research collections."
    markup = markup.replace(RECENT_MARKER, cards, 1).replace(
        RECENT_DEFAULT, f'<p id="mobileResearchNewCount">{count_label}</p>', 1)
    # Answer routes are generated after early publication-policy validation.
    # Keep this shortcut in the rendered homepage, only when the target exists.
    hindi_5g_guide = "/hi/answers/5g-mobile-under-30000/"
    budget_group = '<div class="cw-budget-extra" aria-label="More phone budget answers">'
    if (output / hindi_5g_guide.strip("/") / "index.html").is_file() and hindi_5g_guide not in markup:
        shortcut = f'<a href="{hindi_5g_guide}" lang="hi">₹30,000 से कम के 5G फ़ोन · हिंदी →</a>'
        markup = markup.replace(budget_group, budget_group + "\n            " + shortcut, 1)
    markup = tidy_late_blocks(markup, output)
    index.write_text(markup.replace(MARKER, block(output), 1), encoding="utf-8")
    from python.home_search_index import write as write_search_index
    print("Homepage search index:", write_search_index(output), "entries")

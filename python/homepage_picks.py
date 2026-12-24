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
from python.homepage_store_prices import LINK_ONLY, render as home_price_details
from python.front_price_photo import photo as front_photo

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

# Exact public listing prices seen on 24 Dec. These are not stock, PIN,
# checkout, fee or bank-offer checks, and do not enter the API-offer feed.
HOME_LISTING_DAY = "2026-12-24"
HOME_LISTING_DAYS = {"samsung|galaxy f05": "2026-12-20"}  # not seen again since
HOME_LISTINGS = {
    "samsung|galaxy f05": (6499, 4, 64, "Twilight Blue", "samsung-galaxy-f05-twilight-blue-64-gb/p/itm84a914081ab93", "MOBH4GTXZ9ZRQ3SU"),
    "oneplus|n6 lite": (16988, 4, 64, "Midnight Hype", "oneplus-n6-lite-midnight-hype-64-gb/p/itm5e0f509abf90e", "MOBHRHH6UVYFMRZM"),
    "samsung|galaxy f70e 5g": (17999, 4, 128, "Spotlight Blue", "samsung-galaxy-f70e-5g-spotlight-blue-128-gb/p/itmfe8b93b7695f6", "MOBHQGZQYHNBZHNW"),
    "vivo|t5x 5g": (27999, 6, 128, "Cosmic Green", "vivo-t5x-5g-cosmic-green-128-gb/p/itm7da8aa253e72b", "MOBHQC8ZMRCP62TS"),
    "samsung|galaxy f36 5g": (24499, 8, 128, "Black", "samsung-galaxy-f36-5g-black-128-gb/p/itma26d01a0d3111", "MOBHMWFXHYJFFFWG"),
    "samsung|galaxy a56 5g": (34247, 8, 128, "Awesome Olive", "samsung-galaxy-a56-5g-awesome-olive-128-gb/p/itm81265b7c9602c", "MOBH9RNG5SA9ADHS"),
    "oneplus|13": (68768, 16, 512, "Black Eclipse", "oneplus-13-black-eclipse-512-gb/p/itmb4659fd2a037f", "MOBHAXYUZ7QPYKCQ"),
}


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


def india_day(stamp) -> date | None:
    """Calendar day in India for a saved check; stored times are often in UTC."""
    text = str(stamp or "")
    try:
        moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return date.fromisoformat(text[:10]) if re.match(r"\d{4}-\d{2}-\d{2}", text) else None
    if len(text) > 10 and moment.tzinfo:
        moment = moment.astimezone(timezone(timedelta(hours=5, minutes=30)))
    return moment.date()


def freshest_prices(output: Path) -> dict:
    """Cheapest in-stock exact variant from each phone's newest saved store check.

    Reads the two observation files already published with this build. Amazon
    amounts are left out: that programme needs an authorised price source.
    """
    found: dict = {}

    def add(key, offer, variant):
        memory = re.match(r"(\d+)GB RAM / (\d+)GB\b", str(variant or ""))
        day = india_day(offer.get("observed_at"))
        price, store = offer.get("price"), str(offer.get("retailer") or "").lower()
        if (store != "flipkart" or offer.get("availability") != "in_stock" or not memory or not day
                or offer.get("conditional_price") or type(price) not in (int, float) or price <= 0):
            return
        row = (day, -int(price), store.title(), int(memory.group(1)), int(memory.group(2)))
        if key not in found or row[:2] > found[key][:2]:
            found[key] = row

    def read(name):
        path = output / "data" / name
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}

    for key, configs in (read("retailer_price_observations.json").get("models") or {}).items():
        for config in configs:
            for offer in config.get("offers", []):
                add(key, offer, config.get("variant"))
    for key, stores in (read("india_daily_price_watch_snapshot.json").get("stores") or {}).items():
        for store in (stores or {}).values():
            for offer in (store or {}).get("offers", []):
                add(key, offer, offer.get("variant"))
    return found


def with_fresh_price(card: dict, fresh: dict) -> dict:
    """The same card with its dated reference replaced by a newer exact-variant check."""
    newer, ref = fresh.get(card["model_key"]), card.get("research_budget_reference") or {}
    old = re.search(r"\d{4}-\d{2}-\d{2}", str(ref.get("checked_at") or ""))
    if not newer or (old and newer[0] <= date.fromisoformat(old.group(0))):
        return card
    day, price, store, ram, storage = newer
    return dict(card, research_budget_reference=dict(
        reference_price_inr=-price, retailer=store, checked_at=day.isoformat(), ram_gb=ram, storage_gb=storage))


def with_exact_home_listing(card: dict) -> dict:
    """Replace a stale visible store/configuration reference, not recent offers."""
    listing = HOME_LISTINGS.get(card["model_key"])
    ref = card.get("research_budget_reference") or {}
    if not listing or not ref:
        return card
    price, ram, storage, color, path, pid = listing
    if (ref.get("retailer"), ref.get("ram_gb"), ref.get("storage_gb")) != ("Flipkart", ram, storage):
        return card
    seen_on = HOME_LISTING_DAYS.get(card["model_key"], HOME_LISTING_DAY)
    if checked_day(card) >= seen_on:  # the card already has this check or a newer one
        return card
    return dict(card, research_budget_reference={
        "reference_price_inr": price, "retailer": "Flipkart", "checked_at": seen_on,
        "ram_gb": ram, "storage_gb": storage, "home_verified_color": color,
        "home_verified_source": f"https://www.flipkart.com/{path}?pid={pid}",
    })


def checked_day(card: dict) -> str:
    return re.search(r"\d{4}-\d{2}-\d{2}", str(card["research_budget_reference"]["checked_at"])).group(0)


def amazon_link(card: dict) -> str | None:
    for link in card.get("retailer_search_links", []):
        # The build tags every amazon.in href afterwards (python.affiliate_links).
        if link.get("retailer") == "Amazon" and link.get("url", "").startswith("https://www.amazon.in/"):
            return link["url"]
    return None


def pick_phones(cards: list[dict], pages: set[str]) -> list[tuple[str, list[dict]]]:
    eligible = [c for c in cards if c.get("status") == "OFFICIAL_VERIFIED" and slug_for(c) in pages
                and reference(c) and amazon_link(c)]
    # Newest store check first, then documented depth, then a stable tie-break.
    eligible.sort(key=lambda c: (-date.fromisoformat(checked_day(c)).toordinal(),
                                 -len(c.get("specifications", {})), slug_for(c)))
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
    source = ""
    if ref.get("home_verified_source"):
        source = (f'<small>{esc(ref["home_verified_color"])} · '
                  f'<a href="{esc(ref["home_verified_source"])}">Exact Flipkart listing</a></small>')
    base = (f'<p class="cw-pick-price"><strong class="cw-front-amount">₹{price:,}</strong><span class="cw-front-store-note">{esc(variant.strip())} on {esc(retailer)} · price checked {esc(day)}</span></p>'
            if retailer not in LINK_ONLY else "")
    evidence = home_price_details(card["model_key"], variant=(ram, storage), slug=slug,
                                  route=f"/phones/{slug}/", primary=(retailer, price))
    return (
        f'<article class="cw-pick">{badge}<h4><a href="/phones/{esc(slug)}/">{esc(name)}</a></h4>'
        f'{base}{source}{evidence}'
        + front_photo(card["model_key"], name)
        + f'<ul>{"".join(f"<li>{esc(f)}</li>" for f in facts)}</ul>'
        f'<a class="cw-pick-cta" href="{esc(amazon_link(card))}" rel="sponsored nofollow">Check today\'s price on Amazon ↗</a>'
        f'<a class="cw-pick-more" href="/phones/{esc(slug)}/">Full specifications</a></article>'
    )


def recent_phones(output: Path, *, today: date | None = None) -> tuple[str, int]:
    """Pre-render the same sourced intake, without a second client-side sort."""
    from urllib.parse import urlencode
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
        lines.append(
            f'<article class="mobile-research-result-card cw-home-recent-brief" data-mobile-model-card="{esc(card["model_key"])}">'
            f'<h3><a class="research-model-name-link" href="{esc(card["detail_url"])}">{esc(model_title(card))}</a></h3>'
            + home_price_details(card["model_key"], route=card["detail_url"], slug=slug_for(card), amazon=amazon_link(card) or "https://www.amazon.in/s?" + urlencode({"k": model_title(card), "tag": "guru07cc-21"}), today=today)
            + front_photo(card["model_key"], model_title(card), root=output) + fact + "</article>"
        )
    return "".join(lines), len(cards)


def tv_cards() -> list[str]:
    from python.tv_50_live_page import load_50_rows
    from python.tv_picker import model_route, shop_urls, use_tags
    from python.tv_retailer_quotes import retailer_quotes
    from urllib.parse import urlsplit
    rows = [r for r in load_50_rows() if "gaming" in use_tags(r)]
    cards = []
    for r in rows:
        name = f'{r["brand"]} {r["model"]}'
        # Same unit style as the rest of the site ("120 Hz"); values unchanged.
        refresh = re.sub(r"(\d)Hz\b", r"\1 Hz", str(r.get("refresh")))
        refresh = re.sub(r"(Hz) native\b", r"\1", refresh)  # the label already says "Native refresh"
        hdmi = re.sub(r"(\d)Hz\b", r"\1 Hz", str(r.get("hdmi", "")))
        quote = retailer_quotes(r)
        shops = shop_urls(r)
        sources = [("Flipkart", r["code"], quote["flipkart_price"], quote["flipkart"], quote["date"], "Delivery not checked")] if quote.get("flipkart_price") else []
        for store, label in (("flipkart", "Flipkart"), ("croma", "Croma")):
            if store == "flipkart" and sources:
                continue
            if urlsplit(shops[store]).path.startswith("/search"):
                continue
            sources.append((label, r["code"], None, shops[store], datetime.now(timezone.utc).date().isoformat(), "Price not verified"))
        evidence = home_price_details("tv:"+r["code"], route=model_route(r), others=sources)
        cards.append(
            f'<article class="cw-pick"><h4><a href="{esc(model_route(r))}">{esc(name)}</a></h4>{evidence}'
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
    ".cw-home-store-evidence{margin:.25rem 0;overflow-wrap:anywhere;color:#243246}.cw-home-store-evidence summary{padding:.7rem 0;min-height:44px;cursor:pointer;font-weight:650}.cw-home-store-evidence li{margin:.25rem 0}.cw-pick-price{font-size:.82rem;color:#5b6473;margin:0}.cw-pick-cta{display:block;text-align:center;background:#0f766e;color:#fff;border-radius:8px;"
    "padding:10px 12px;font-weight:600;text-decoration:none;margin-top:auto}.cw-pick-more{font-size:.85rem;text-align:center}"
    ".cw-size-row{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}.cw-size-row a{border:1px solid #0f766e;border-radius:999px;padding:6px 14px;"
    "text-decoration:none;color:#0f766e;font-weight:600}.cw-pick-more-tvs{margin:12px 0}.cw-pick-more-tvs>summary{cursor:pointer;font-weight:650;margin-bottom:10px}</style>"
)


def block(output: Path) -> str:
    catalogue = json.loads((output / "data/mobile_research_catalogue.json").read_text(encoding="utf-8"))
    pages = {p.name for p in (output / "phones").iterdir() if (p / "index.html").exists()}
    fresh = freshest_prices(output)
    groups = pick_phones([with_exact_home_listing(with_fresh_price(c, fresh)) for c in catalogue["model_cards"]], pages)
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
        'up to two per budget, newest price checks first and then most documented specs; TVs that meet our documented gaming rule (native 120 Hz+ and HDMI 2.1 '
        'or a 4K 120 Hz input). This is not a ranking and no one paid for placement. Prices below are dated checks, not live prices. Check your own PIN and retailer checkout.</p></details>'
        f'{phones}'
        '<h3>TVs: choose by screen size</h3>'
        f'<div class="cw-size-row">{size_row}</div>'
        f'<h3>Gaming TVs for PS5 / Xbox</h3><div class="cw-pick-grid">{"".join(first)}</div>{more}'
        '<p><a href="/tvs/">Open the full TV catalogue →</a></p>'
        '<p class="cw-picks-rule">As an Amazon Associate I earn from qualifying purchases. '
        '<a href="/guides/about-coupon-world/">How we research and earn</a></p>'
        "</section>"
    )


def brand_row(output: Path) -> str:
    """Links to each brand's list, with the count that page itself shows."""
    page = output / "phones/all/index.html"
    if not page.is_file():
        return ""
    brands = re.findall(r'id="(brand-[a-z0-9-]+)".*?<h2>([^<]+?)\s*<small>(\d+) phones?</small></h2>',
                        page.read_text(encoding="utf-8"), re.S)
    brands.sort(key=lambda b: (-int(b[2]), b[1].lower()))
    total = sum(int(b[2]) for b in brands)
    links = "".join(f'<a href="/phones/all/#{esc(a)}">{esc(html.unescape(n))} <small>{c}</small></a>'
                    for a, n, c in brands if int(c) >= 4)
    links += f'<a class="cw-brand-all" href="/phones/all/">All {total} phones, {len(brands)} brands</a>'
    return f'<h3>Phones by brand</h3><nav class="cw-brand-row" aria-label="Phones by brand">{links}</nav>'


FULL_COMPARISONS = (
    ("Samsung Galaxy A36 5G", "Samsung Galaxy A56 5G", "/answers/galaxy-a36-vs-galaxy-a56/"),
    ("vivo X500 Pro", "iPhone 18 Pro", "/compare/vivo-x500-pro-vs-iphone-18-pro/"),
)


def comparison_section(output: Path) -> str:
    """Written comparisons first, then same-budget pairs opened in the compare tool."""
    from urllib.parse import quote_plus
    cards = [(a, b, url, "Full comparison") for a, b, url in FULL_COMPARISONS
             if (output / url.strip("/") / "index.html").is_file()]
    catalogue = json.loads((output / "data/mobile_research_catalogue.json").read_text(encoding="utf-8"))
    pages = {p.name for p in (output / "phones").iterdir() if (p / "index.html").exists()}
    fresh = freshest_prices(output)
    for _, pair in pick_phones([with_exact_home_listing(with_fresh_price(c, fresh)) for c in catalogue["model_cards"]], pages):
        if len(pair) == 2:
            names = [f'{c["brand"]} {c["model"]}' for c in pair]
            cards.append((*names, "/#mobileResearchSearch?q=" + quote_plus(" vs ".join(names)), "Specs side by side"))
    if not cards:
        return ""
    tiles = "".join(f'<a class="cw-versus" href="{esc(url)}"><span>{esc(a)}</span><i>vs</i><span>{esc(b)}</span>'
                    f'<small>{esc(label)}</small></a>' for a, b, url, label in cards)
    return ('<section class="container cw-comparisons" id="homeCompare" aria-labelledby="homeCompareTitle">'
            '<div class="section-heading"><div><h2 id="homeCompareTitle">Compare two phones</h2>'
            '<p>Two written comparisons, and pairs from the same budget that open side by side.</p></div>'
            '<a class="btn btn-ghost" href="/compare/">Compare any phones</a></div>'
            f'<div class="cw-versus-grid">{tiles}</div></section>')


def upcoming_row(output: Path, *, today: date | None = None) -> str:
    """Phones not launched in India yet. No prices and no guessed dates."""
    today = today or datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
    source = Path(__file__).resolve().parent.parent / "data/india_upcoming_phones.json"
    if not source.is_file() or not (output / "phones/upcoming-india/index.html").is_file():
        return ""
    models = [m for m in json.loads(source.read_text(encoding="utf-8"))["models"]
              if not m.get("launch_date") or date.fromisoformat(m["launch_date"]) > today]
    items = "".join(f'<li><a href="/phones/upcoming-india/">{esc(m["name"])}</a> <span>{esc(m["launch_label"])}</span></li>'
                    for m in models[:4])
    return f'<h3>Coming soon to India</h3><ul class="cw-upcoming-row">{items}</ul>' if items else ""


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


HINDI_SHORTCUTS = (
    ("/hi/phones/", "फ़ोन कैटलॉग"),
    ("/hi/answers/", "खरीद के सवाल"),
    ("/hi/guides/phone-budget-guides/", "बजट गाइड"),
    ("/hi/tvs/tv-size-calculator/", "TV साइज़ कैलकुलेटर"),
)


def hindi_shortcuts(output: Path) -> str:
    """Emit ordinary HTML links only after all their generated routes exist."""
    for path, _ in HINDI_SHORTCUTS:
        if not (output / path.strip("/") / "index.html").is_file():
            raise RuntimeError(f"Missing homepage Hindi shortcut target: {path}")
    links = "".join(
        f'<li><a class="cw-chip-link" href="{path}" hreflang="hi-IN">{label}</a></li>'
        for path, label in HINDI_SHORTCUTS
    )
    return ('<section class="cw-hindi-shortcuts" id="hindi-shortcuts" lang="hi" '
            'aria-labelledby="hindi-shortcuts-title">'
            '<h2 id="hindi-shortcuts-title">हिंदी में खोजें</h2>'
            f'<ul>{links}</ul></section>')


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
    # Say how many phones each button opens, so the two add up to the count above.
    for name, old, new in (("india_recent_manufacturer_research", "See all new phones", "See {} new phones"),
                           ("india_sales_eight_research", "See phones from India market reports", "See {} phones from market reports")):
        source = output / "data" / f"{name}.json"
        if source.is_file() and markup.count(old) == 1:
            found = len(json.loads(source.read_text(encoding="utf-8"))["model_cards"])
            markup = markup.replace(old, new.format(found), 1)
    # Answer routes are generated after early publication-policy validation.
    # Keep this shortcut in the rendered homepage, only when the target exists.
    hindi_5g_guide = "/hi/answers/5g-mobile-under-30000/"
    budget_group = '<div class="cw-budget-extra" aria-label="More phone budget answers">'
    if (output / hindi_5g_guide.strip("/") / "index.html").is_file() and hindi_5g_guide not in markup:
        shortcut = f'<a href="{hindi_5g_guide}" lang="hi">₹30,000 से कम के 5G फ़ोन · हिंदी →</a>'
        markup = markup.replace(budget_group, budget_group + "\n            " + shortcut, 1)
    markup = tidy_late_blocks(markup, output)
    for marker, content in (("<!-- CW_HOME_HINDI_SHORTCUTS -->", hindi_shortcuts(output)),
                            ("<!-- CW_HOME_BRANDS -->", brand_row(output)),
                            ("<!-- CW_HOME_COMPARE -->", comparison_section(output)),
                            ("<!-- CW_HOME_UPCOMING -->", upcoming_row(output))):
        if markup.count(marker) != 1:
            raise RuntimeError("homepage marker moved: " + marker)
        markup = markup.replace(marker, content, 1)
    index.write_text(markup.replace(MARKER, block(output), 1), encoding="utf-8")
    from python.home_search_index import write as write_search_index
    print("Homepage search index:", write_search_index(output), "entries")

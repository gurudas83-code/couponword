"""Give a TV page the tap-to-open boxes of the phone pages, and join it to every other TV.

The words live in data/tv_buyer_boxes/<page>.json. Names, links, dated prices, sizes and the
order of the TV chain come from the catalogue at build time, so a changed price or a new TV
reaches the page by itself. In that file:
  {tv:CODE} is a link with the last dated price, {n:CODE} only the link, {p:CODE} only the price.
Everything is in the HTML, so search engines read it without opening a box.
"""
from __future__ import annotations

import json
import math
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

from python.compact_phone_pages import PATHS as PHONE_PATHS, RESOURCES as PHONE_RESOURCES
from python.phone_fact_pages import day, rupees

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/tv_buyer_boxes"
VERSION = "20261230"
RESOURCES = (PHONE_RESOURCES + f'<link rel="stylesheet" href="/assets/tv-boxes.css?v={VERSION}">'
             f'<script defer src="/assets/tv-boxes.js?v={VERSION}"></script>')
PATHS = PHONE_PATHS | {
    "Screen": "M3 4h18v13H3Z M8 21h8 M12 17v4", "Distance": "M3 12h18 M6 8l-4 4 4 4 M18 8l4 4-4 4",
    "Sound": "M4 9v6h4l5 4V5L8 9Z M16 9a4 4 0 0 1 0 6 M18.5 6.500a8 8 0 0 1 0 11",
    "Gaming": "M7 7h10a5 5 0 0 1 5 5v2a3 3 0 0 1-5.500 2h-9A3 3 0 0 1 2 14v-2a5 5 0 0 1 5-5Z M8 10v4 M6 12h4 M16 11v.2 M18 13v.2",
    "Space": "M3 9V5h4 M21 9V5h-4 M3 15v4h4 M21 15v4h-4 M8 12h8", "Smart": "M4 4h6v6H4Z M14 4h6v6h-6Z M4 14h6v6H4Z M14 14h6v6h-6Z",
    "Ports": "M4 8h16v5l-3 3H7l-3-3Z M8 11h8", "Weight": "M6 9h12l2 11H4Z M12 9a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z",
    "room": "M3 12h18 M6 8l-4 4 4 4 M18 8l4 4-4 4",
}
# TVs whose page is not in the main catalogue.
EXTRA = {"TCL-C655": ("TCL C655 QLED 43", "/tvs/tcl-c655-43/", 43, "QLED")}
TOKEN = re.compile(r"\{(tv|n|p):([A-Z0-9-]+)\}")


def icon(name: str) -> str:
    return ('<svg aria-hidden="true" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="{PATHS[name]}"/></svg>')


def catalogue() -> list[dict]:
    """Every TV with a page: one entry for each address, smallest screen first."""
    from python.tv_50_live_page import load_50_rows
    from python.tv_dated_prices import tv_dated_prices
    from python.tv_picker import model_route, panel
    prices, seen = tv_dated_prices(), {}
    for row in load_50_rows():
        if model_route(row).startswith("/tvs/india-20/"):
            continue  # these addresses now forward to the TV hub
        name = re.sub(r"\s*\([^)]*\)$", "", f'{row["brand"]} {row["model"]}') if row.get("code") else f'{row["brand"]} {row["model"]}'
        size = int(row["size"])
        if not re.search(rf"\b{size}\b|{size}(?=[A-Z])", name):
            name += f" {size}"
        seen.setdefault(model_route(row), {"code": row.get("code"), "name": name, "url": model_route(row), "size": size,
                                           "panel": panel(row), "price": prices.get(row.get("code")), "row": row})
    for code, (name, url, size, kind) in EXTRA.items():
        seen.setdefault(url, {"code": code, "name": name, "url": url, "size": size, "panel": kind, "price": None, "row": {}})
    return sorted(seen.values(), key=lambda t: (t["size"], t["name"].casefold(), t["url"]))


def short_day(value: str) -> str:
    """28 Dec: the page's own check date gives the year."""
    return " ".join(w[:3] if w.isalpha() else w for w in day(value).split()[:2])


def money(tv: dict) -> str:
    seen = tv.get("price")
    if not seen:
        return ""
    gone = ", not available then" if seen.get("available_at_check") is False else ""
    return f'{rupees(seen["price"])} at {escape(seen["store"])} on {day(seen["date"])}{gone}'


def link(tv: dict) -> str:
    return f'<a href="{escape(tv["url"], quote=True)}">{escape(tv["name"])}</a>'


def fill(words: str, tvs: dict) -> str:
    """Replace the tokens. An unknown model stops the build; a missing price is said, never guessed."""
    def one(match):
        kind, tv = match[1], tvs[match[2]]
        price = money(tv)
        if kind == "n":
            return link(tv)
        if kind == "p":
            return price or "no recent price on file"
        return f'{link(tv)}, {price}' if price else link(tv)
    return TOKEN.sub(one, words)


def screen(inches: float) -> tuple[float, float]:
    """Width and height in cm of a 16:9 picture."""
    return inches * 2.54 * 16 / math.hypot(16, 9), inches * 2.54 * 9 / math.hypot(16, 9)


def view(inches: float, feet: float) -> float:
    return math.degrees(2 * math.atan(screen(inches)[0] / 2 / (feet * 30.48)))


def panel_box(key: str, title: str, body: str) -> str:
    return (f'<section class="pc-panel" id="pc-{key}" aria-labelledby="pc-{key}-heading"><div class="pc-head">'
            f'<h2 id="pc-{key}-heading" tabindex="-1">{escape(title)}</h2><a href="#pc-overview" class="pc-close" aria-label="Close: {escape(title)}">Close ×</a></div>'
            f'{body}<a href="#pc-overview" class="pc-back">↑ Back to the top of this TV</a></section>')


def specs_box(d: dict) -> str:
    out = []
    for title, rows in d["specs"]:
        lines = "".join(f'<li><span>{escape(a)}</span><strong>{escape(b)} <a class="spec-source-mark" href="{escape(d["maker_url"], quote=True)}" target="_blank" rel="noopener noreferrer" title="Maker source" aria-label="Maker source: {escape(a, quote=True)}">↗</a></strong></li>' for a, b in rows)
        out.append(f'<section class="spec-group"><h3 class="spec-group-title">{escape(title)}</h3><ul class="spec-rows">{lines}</ul></section>')
    return (f'<p>Every line below is from <a href="{escape(d["maker_url"], quote=True)}" target="_blank" rel="noopener noreferrer">LG India’s page for {d["code"]}</a>, '
            f'read on {day(d["checked"])}.</p><div class="spec-sheet">{"".join(out)}</div>'
            '<h3>What these facts mean</h3><p>ALLM does not mean the TV supports 120 Hz or VRR gaming; native refresh rate is listed separately.</p>'
            '<h3>What LG’s page does not say</h3><p>Panel type (IPS or VA), brightness, input lag, RAM, storage and running power use. We leave these out instead of guessing.</p>')


def advice_box(d: dict, tvs: dict) -> str:
    return f'''<div class="tb-two"><div class="tb-yes"><h3>Buy it if</h3><ul><li>You sit 5 to 7 ft from the screen.</li><li>You want 4K at 43 inches for DTH, cricket, YouTube and films.</li><li>You want a pointer remote in the box.</li><li>You will connect a set-top box, a soundbar and a console: it has three HDMI ports.</li></ul></div>
<div class="tb-no"><h3>Do not buy it if</h3><ul><li>You sit 8 ft or farther. Look at {fill("{n:55P6L}", tvs)}.</li><li>You want 120 fps on PS5 or Xbox. Look at {fill("{n:55C6K}", tvs)}.</li><li>You watch dark films at night. Look at {fill("{n:OLED42C6PLA}", tvs)} or the Mini LED {fill("{n:L55MC-FSMIN}", tvs)}.</li><li>You need Google Play apps. Look at {fill("{n:AR43UDGGU2875BD}", tvs)}.</li></ul></div></div>
<h3>UT80 or the newer LG UA82?</h3><p>{fill(next(a for g in d["questions"] for q, a in g["items"] if "newer LG UA82" in q), tvs)} <a href="https://www.lg.com/in/tv-soundbars/4k-uhd-tvs/43ua82006la/" target="_blank" rel="noopener noreferrer">LG India: 43UA82006LA</a></p>
<h3>Before you buy</h3><ul><li>Measure the viewing distance and wall width first; see the <a href="/tvs/tv-size-calculator/">TV size calculator</a>.</li><li>For PS5 or Xbox at 4K 120 Hz you need native 120 Hz and an HDMI 2.1 input; this TV has neither listed.</li><li>Count HDMI ports for a set-top box, soundbar (eARC) and console.</li><li>Match the full model code, stand or wall mount, warranty and installation charge on the bill.</li></ul>
<h3>Not yet verified</h3><ul><li>Independent performance testing</li><li>Current India price and verified in-stock offer</li><li>Retailer-specific warranty and delivery eligibility</li></ul>'''


def price_box(d: dict, tvs: dict, stores: str) -> str:
    size = tvs[d["code"]]["size"]
    near = sorted((t for t in tvs.values() if t["price"] and t["size"] in {32, size, 55} and t["code"] != d["code"]), key=lambda t: t["price"]["price"])
    near = [t for t in near if t["size"] == size] + [t for t in near if t["size"] == 32][:1] + [t for t in near if t["size"] == 55][:3]
    rows = "".join(f'<tr><td>{link(t)}<br><small>{t["size"]}-inch · {escape(t["panel"] or "panel type not confirmed")}</small></td><td><strong>{rupees(t["price"]["price"])}</strong><br><small>{escape(t["price"]["store"])}, {short_day(t["price"]["date"])}</small></td></tr>' for t in near)
    return (f'<p><strong>We have no recent confirmed price for this TV.</strong> Croma showed it out of stock on 17 November 2026. Check today’s price in the stores below.</p>{stores}'
            f'<h3>What similar money buys</h3><table><thead><tr><th>TV</th><th>Price we saw</th></tr></thead><tbody>{rows}</tbody></table>'
            '<p>These are dated prices, not today’s offers.</p>'
            '<h3>Before you pay</h3><ul><li>Match 43UT80506LA in the product title.</li><li>Ask for the wall bracket and fitting charge.</li><li>Count a bank discount only when it shows in the order total.</li><li>Do not accept an open box at the full price.</li></ul>')


def room_box(d: dict, tvs: dict) -> str:
    r, size = d["room"], tvs[d["code"]]["size"]
    notes = {4: "Close. Fine for 4K films, large for daily TV", 5: "Best for films and games", 6: "Best for everyday TV", 7: "Good for DTH and news", 8: "Small. Choose 50 or 55 inches", 10: "Too small. Choose 65 inches"}
    rows = "".join(f'<tr class="{"tb-best" if f in (5, 6, 7) else ""}"><td>{f} ft ({f * 0.3048:.1f} m)</td><td>{view(size, f):.0f}°</td><td>{n}</td></tr>' for f, n in notes.items())
    w, h = screen(size)
    bigger = "".join(f"<tr><td><strong>{s}″</strong><br><small>{screen(s)[0]:.0f} × {screen(s)[1]:.0f} cm</small></td><td>{seat}</td><td>{see}</td></tr>" for s, seat, see in (
        (32, "4 to 5 ft", fill("{n:UA32H4500FUXXL}", tvs)), (43, "5 to 7 ft", "This TV"), (50, "6 to 8 ft", fill("{n:QA50QEF1AU}", tvs)),
        (55, "7 to 9 ft", fill("{n:55P6L}", tvs)), (65, "8 to 11 ft", fill("{n:65Q6C}", tvs)), (75, "10 to 12 ft", fill("{n:L75MB-APIN}", tvs))))
    drawing = (f'<figure class="tb-room"><svg viewBox="0 0 340 150" role="img" aria-label="Sofa 5 to 7 feet from a {size}-inch TV that is {r["body_w"]} cm wide">'
               '<rect x="8" y="34" width="8" height="70" rx="2" fill="#0c2a5b"/><rect x="16" y="98" width="26" height="22" rx="3" fill="#c7d2e4"/>'
               '<path d="M16 38 L250 66 L16 100Z" fill="#dbe8ff"/><rect x="160" y="28" width="90" height="92" rx="8" fill="#12824c" opacity=".14"/>'
               '<path d="M22 134H250" stroke="#175ed4" stroke-width="2"/><path d="M28 129l-6 5 6 5M244 129l6 5-6 5" fill="none" stroke="#175ed4" stroke-width="2"/>'
               '<rect x="252" y="64" width="16" height="56" rx="6" fill="#51698f"/><rect x="216" y="94" width="50" height="26" rx="6" fill="#51698f"/><circle cx="236" cy="66" r="10" fill="#0c0d10"/><rect x="226" y="77" width="20" height="24" rx="7" fill="#0c0d10"/>'
               f'<text x="8" y="22" font-size="13" fill="#0c0d10">{size}″ TV</text><text x="160" y="22" font-size="13" fill="#0c0d10">Best seat: 5–7 ft</text><text x="276" y="138" font-size="12" fill="#0c0d10">1.5–2.1 m</text></svg></figure>')
    return f'''<p><strong>Sit about 5 to 7 ft (1.5 to 2.1 m) away.</strong> Keep about {math.ceil(r["body_w"] + 10)} cm of width free, and a table at least 100 cm wide and 30 cm deep.</p>{drawing}
<h3>How it looks from your seat</h3><table><thead><tr><th>Seat</th><th>View</th><th>Good for</th></tr></thead><tbody>{rows}</tbody></table><p>About 30° suits mixed viewing and 40° suits films, <a href="https://www.whathifi.com/advice/how-to-calculate-the-right-viewing-distance-for-your-tv" rel="nofollow noopener">What Hi-Fi? explains</a>. “View” is how much of your sight the screen fills, calculated by us from its width.</p>
<h3>Space this TV needs</h3><ul class="tb-list"><li><span>Picture</span><strong>{w:.0f} × {h:.0f} cm</strong></li><li><span>Body on the wall</span><strong>{r["body_w"]} × {r["body_h"]} × {r["depth"]} cm</strong></li><li><span>On a table, with stand</span><strong>{r["body_w"]} × {r["stand_h"]} × {r["stand_d"]} cm</strong></li><li><span>Stand width</span><strong>{r["feet"]} cm</strong></li><li><span>Cabinet opening, our advice</span><strong>{math.ceil(r["body_w"] + 10)} × {math.floor(r["stand_h"] + 5)} cm or more</strong></li><li><span>Centre of the screen</span><strong>100 to 110 cm from the floor</strong></li></ul>
<h3>Smaller or bigger?</h3><table><thead><tr><th>Size</th><th>Seat</th><th>Look at</th></tr></thead><tbody>{bigger}</tbody></table><p><a href="/tvs/tv-size-calculator/">Check your own room size</a></p>'''


def choose_box(d: dict, ordered: list[dict], tvs: dict) -> str:
    from python.tv_picker import fields
    needs = "".join(f'<li><h4>{escape(ask)}</h4><p><strong>{fill(pick, tvs)}.</strong> {fill(why, tvs)}</p></li>' for ask, pick, why in d["needs"])
    chosen = [tvs[d["code"]]] + [tvs[c] for c in d["compare"]]
    facts = [fields(t["row"]) for t in chosen]
    line = lambda label, cells: f"<tr><th>{label}</th>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"
    table = ('<table class="tb-compare"><thead>' + line("", ["This TV" if i == 0 else link(t) for i, t in enumerate(chosen)]) + "</thead><tbody>"
             + "".join(line(label, [escape(str(f.get(label) or "Not confirmed")) for f in facts]) for label in ("Panel", "Resolution", "Refresh", "HDR", "OS", "HDMI", "Sound"))
             + line("Last price seen", [money(t) or "No recent price" for t in chosen]) + "</tbody></table>")
    groups = []
    for size in sorted({t["size"] for t in ordered}):
        items = "".join(f'<li>{"<strong>" + escape(t["name"]) + "</strong> (this TV)" if t["code"] == d["code"] else link(t)} <small>{escape(" · ".join(x for x in (t["panel"], rupees(t["price"]["price"]) + " on " + short_day(t["price"]["date"]) if t["price"] else "") if x))}</small></li>'
                        for t in ordered if t["size"] == size)
        groups.append(f'<details{" open" if size == tvs[d["code"]]["size"] else ""}><summary>{size}-inch TVs ({sum(t["size"] == size for t in ordered)})</summary><ul>{items}</ul></details>')
    return (f'<h3>Tell us what you need</h3><p>Find your line, as you would tell a shopkeeper. Each answer opens another TV.</p><ol class="tb-needs">{needs}</ol>'
            f'<h3>This TV beside five other 43-inch TVs</h3>{table}'
            f'<h3>All {len(ordered)} TVs, by size</h3>{"".join(groups)}'
            '<p><a href="/tvs/how-to-choose/">TV buying guide</a> · <a href="/tvs/43-inch/">Compare 43-inch TVs</a> · <a href="/tvs/">Compare all TVs</a> · <a href="/phones/">Phones</a> · <a href="/guides/about-coupon-world/">Read our disclosure</a></p>')


def source_line(items: list) -> str:
    parts = [f'<a href="{escape(url, quote=True)}"{"" if url.startswith("/") else " target=_blank rel=\"noopener noreferrer\""}>{escape(name)}</a>' if url else escape(name) for name, url in items]
    return f'<p class="tb-src">Sources: {" · ".join(parts)}</p>'


def questions_box(d: dict, tvs: dict) -> str:
    total = sum(len(g["items"]) for g in d["questions"])
    groups = []
    for i, g in enumerate(d["questions"]):
        items = "".join(f'<div class="tb-q"><h4>{escape(q)}</h4><p>{fill(a, tvs)}</p></div>' for q, a in g["items"])
        groups.append(f'<details{" open" if not i else ""}><summary>{escape(g["title"])} ({len(g["items"])})</summary>{items}{source_line(g["source"])}</details>')
    return (f'<p>{total} short answers about this TV and 43-inch TVs.</p>'
            '<label class="pc-search tb-find" hidden>Search these questions<input type="search" autocomplete="off" placeholder="Try: PS5, remote, 8 feet"></label><p class="tb-count" role="status"></p>'
            + "".join(groups))


def ring(ordered: list[dict], code: str) -> str:
    """Previous and next TV by size. The last leads to the first, so a reader can walk through all of them."""
    at = next(i for i, t in enumerate(ordered) if t["code"] == code)
    before, after = ordered[at - 1], ordered[(at + 1) % len(ordered)]
    return (f'<nav class="tb-ring" aria-label="Next and previous TV"><a href="{before["url"]}"><small>← Previous TV</small>{escape(before["name"])}</a>'
            f'<span>TV {at + 1} of {len(ordered)}</span><a href="{after["url"]}"><small>Next TV →</small>{escape(after["name"])}</a></nav>')


def render(d: dict, old: str) -> str:
    ordered = catalogue()
    tvs = {t["code"]: t for t in ordered if t["code"]}
    stores = re.search(r'<section id="tv-detail-retailers".*?</section>', old, re.S)
    if not stores:
        raise ValueError(f'{d["route"]}: the store links are missing')
    art = re.search(r'<img src="(/assets/tv-illustrations/[^"]+)"', old)
    tiles = "".join(f'<dl class="pc-facts pc-n4" aria-label="Key facts">' + "".join(
        f'<div><dt>{icon(a)}{escape(a)}</dt><dd>{escape(b)}<small>{escape(c)}</small></dd></div>' for a, b, c in d["tiles"][n:n + 4]) + "</dl>" for n in (0, 4))
    total = sum(len(g["items"]) for g in d["questions"])
    boxes = (("specs", "Full specifications", "specs"), ("prices", "Price & stores", "bag"), ("advice", "Should you buy it?", "advice"),
             ("room", "Distance & space", "room"), ("choose", "Compare & other TVs", "choose"), ("questions", f"{total} questions answered", "questions"))
    controls = "".join(f'<a class="pc-tap" href="#pc-{k}" aria-controls="pc-{k}">{icon(i)}<span>{escape(t)}</span></a>' for k, t, i in boxes)
    quick = "".join(f'<li><a href="{tvs[c]["url"]}"><small>{escape(label)}</small><b>{escape(tvs[c]["name"])}</b><span>{(rupees(tvs[c]["price"]["price"]) + " · " + short_day(tvs[c]["price"]["date"])) if tvs[c]["price"] else "See details"}</span></a></li>' for label, c in d["quick"])
    share = quote(f'{d["name"]}\nhttps://coupon-world.in{d["route"]}?utm_source=whatsapp&utm_medium=share', safe="")
    body = {"specs": specs_box(d), "prices": price_box(d, tvs, stores[0]), "advice": advice_box(d, tvs), "room": room_box(d, tvs),
            "choose": choose_box(d, ordered, tvs), "questions": questions_box(d, tvs)}
    picture = f'<figure class="tb-art"><img src="{art[1]}" alt="Illustration, not a photo of the {escape(d["name"])}" width="68" height="68" decoding="async"><figcaption>Illustration</figcaption></figure>' if art else ""
    return (f'<main class="cr-shell pc-page tb-page" id="content"><div class="pc-top pc-plain" id="pc-overview"><div class="pc-name">{picture}<p>India · {escape(tvs[d["code"]]["row"]["brand"])} · {d["code"]}</p>'
            f'<h1>{re.sub(r"(\d+-inch)", r'<span class="tb-keep">\1</span>', escape(d["name"]))}</h1><p>{escape(d["line"])}</p><p class="tb-job">{escape(d["job"])}</p>'
            f'<div class="pc-actions"><a class="pc-buy" href="#pc-prices" aria-controls="pc-prices">{icon("bag")}See stores</a>'
            f'<a class="cwg-share" href="https://wa.me/?text={share}" aria-label="Share on WhatsApp" title="Share on WhatsApp" target="_blank" rel="noopener nofollow">{icon("share")}<span>WhatsApp</span></a></div></div></div>'
            f'{tiles}<section class="tb-short" aria-labelledby="tb-short"><h2 id="tb-short">Should you buy the LG 43UT80506LA?</h2><p class="tb-y">{fill(d["short"]["yes"], tvs)}</p><p class="tb-n">{fill(d["short"]["no"], tvs)}</p><p>{fill(d["short"]["price"], tvs)}</p></section>'
            f'<nav class="pc-nav" aria-label="Explore this TV">{controls}</nav>'
            + "".join(panel_box(k, t, body[k]) for k, t, _ in boxes)
            + f'<section class="tb-quick"><h2>Not this one? Try these</h2><ul>{quick}</ul></section>{ring(ordered, d["code"])}'
            f'<p class="tb-date">Checked against LG India’s page on <time datetime="{d["checked"]}">{day(d["checked"])}</time>. We have not tested this TV.</p></main>')


def publish(root: Path) -> int:
    done = 0
    for path in sorted(SOURCE.glob("*.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        page = root / d["route"].strip("/") / "index.html"
        html = page.read_text(encoding="utf-8")
        old = re.search(r"<main\b.*?</main>", html, re.S)
        html = html[:old.start()] + render(d, old[0]) + html[old.end():]
        title, words = escape(d["title"]), escape(d["description"], quote=True)
        html = re.sub(r"<title>.*?</title>", lambda _: f"<title>{title}</title>", html, count=1, flags=re.S)
        html = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + title, html, count=1)
        html = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + words, html)
        html = html.replace("</head>", RESOURCES + "</head>", 1)
        html = re.sub(r"<body\b", '<body data-pc="1"', html, count=1)
        page.write_text(html, encoding="utf-8")
        done += 1
    return done

"""Body of /guides/phone-budget-guides/: budget x priority finder, budget facts table, guide index.

Every number on the page is computed from the phones already published in the
build (python.phone_chooser.collect). A fact that is not recorded is counted as
unknown, never as a pass, and prices are dated observations, never today's price.
The finder is a filter with a stated order, not a ranking.
"""
from __future__ import annotations

import html
import re
import json
from datetime import datetime
from pathlib import Path

from python.phone_chooser import collect

# (floor, cap or None, chip label, guide link)
BANDS = (
    (0, 10000, "Under ₹10k", "/seo/phones-under-10000.html"),
    (10000, 15000, "₹10k–15k", "/seo/phones-under-15000.html"),
    (15000, 20000, "₹15k–20k", "/seo/phones-under-20000.html"),
    (20000, 25000, "₹20k–25k", "/phones/under-25000/"),
    (25000, 30000, "₹25k–30k", "/seo/phones-under-30000.html"),
    (30000, 40000, "₹30k–40k", "/seo/phones-under-50000.html"),
    (40000, 50000, "₹40k–50k", "/seo/phones-under-50000.html"),
    (50000, None, "₹50k+", "/phones/"),
)
DEFAULT_BAND, DEFAULT_PRIORITY = "15000", "allround"

CHECK_LABELS = {
    "five_g": "5G", "amoled": "AMOLED/OLED", "hz120": "120 Hz+", "battery": "5,000 mAh+",
    "charging": "33 W+ charging", "ois": "OIS camera", "ip": "IP54+", "updates": "4+ yrs updates",
}
# priority id -> (chip label, checks applied, guide link, guide label)
PRIORITIES = {
    "allround": ("All-rounder", ("five_g", "battery"), "/guides/smartphone-buying-guide/", "smartphone buying guide"),
    "camera": ("Camera", ("ois", "amoled"), "/seo/camera-phone-buying-guide.html", "camera guide"),
    "battery": ("Battery", ("battery", "charging"), "/seo/battery-phone-buying-guide.html", "battery guide"),
    "gaming": ("Gaming", ("hz120", "charging", "amoled"), "/seo/gaming-phone-buying-guide.html", "gaming guide"),
    "display": ("Display", ("amoled", "hz120"), "/seo/phone-display-buying-guide.html", "display guide"),
    "longterm": ("Keep 4–5 years", ("updates", "ip"), "/seo/phone-software-support-guide.html", "software support guide"),
}
TABLE_CHECKS = ("five_g", "amoled", "hz120", "battery", "charging", "ois")

FAQ = [
    ("Is a bigger battery always better?",
     "No. Capacity (mAh) is one specification. Real battery life also depends on the chip, screen brightness, refresh rate, network and how you use the phone. Treat 5,000 mAh as a starting point for Android, not a promise."),
    ("Is more RAM always faster?",
     "Not by itself. Compare physical RAM, the chipset, storage speed and software. Ignore 'virtual RAM' in a headline: it borrows storage and is much slower than real RAM."),
    ("Does 5G guarantee faster internet?",
     "No. 5G confirms a capability. Coverage, your operator's bands, plan, signal and congestion still decide the speed. For Jio and Airtel, look for bands n28 and n78 on the maker's specification page."),
    ("How long will a phone receive updates?",
     "Check the manufacturer's India commitment for the exact model. Look for at least 4 years of security updates if you plan to keep the phone for a long time."),
    ("Why are the prices on this page dated?",
     "Each price is what a store listed on the date shown. Prices change with colour, seller, PIN code, bank offers and time, so always confirm today's price and the exact RAM/storage variant before paying."),
    ("Why is a phone I like missing from the finder?",
     "The finder only lists phones with a dated price inside the budget you picked and at least three recorded facts. A phone that fails a check you need is hidden. A fact we have not recorded shows as '?' and never counts as a pass."),
    ("Is the finder a ranking of the best phones?",
     "No. It is a filter. Phones that pass your checks are ordered by how many checks are confirmed, then by fewer unknowns, then by lower dated price. Nothing was tested in our hands, and no store pays for position."),
]


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def check(check_id: str, facts: dict):
    """True / False / None (not recorded). Same rules as assets/cw-guide-hub.js."""
    if check_id in ("five_g", "amoled", "ois"):
        return facts.get(check_id)
    if check_id == "hz120":
        return None if facts.get("refresh_hz") is None else facts["refresh_hz"] >= 120
    if check_id == "battery":
        return None if facts.get("battery_mah") is None else facts["battery_mah"] >= 5000
    if check_id == "charging":
        return None if facts.get("charging_w") is None else facts["charging_w"] >= 33
    if check_id == "ip":
        ip = facts.get("ip") or ""
        digits = ip[2:]
        if not (len(digits) == 2 and digits.isdigit()):
            return None
        return int(digits[0]) >= 5 and int(digits[1]) >= 4
    if check_id == "updates":
        return None if facts.get("security_years") is None else facts["security_years"] >= 4
    return None


def in_band(phone: dict, floor: int, cap: int | None) -> bool:
    price = phone.get("price")
    return bool(price) and price >= floor and (cap is None or price < cap)


def shortlist(phones: list[dict], floor: int, cap: int | None, priority: str):
    checks = PRIORITIES[priority][1]
    passed, failed = [], 0
    for phone in phones:
        if not in_band(phone, floor, cap):
            continue
        results = [check(c, phone["facts"]) for c in checks]
        if False in results:
            failed += 1
            continue
        passed.append((phone, results.count(True), results.count(None)))
    passed.sort(key=lambda item: (-item[1], item[2], item[0]["price"], item[0]["name"].casefold()))
    return passed, failed


def readable(iso: str | None) -> str:
    try:
        return datetime.strptime(str(iso), "%Y-%m-%d").strftime("%-d %b %Y")
    except ValueError:
        return str(iso or "")


def result_card(phone: dict, checks) -> str:
    rows = []
    for c in checks:
        r = check(c, phone["facts"])
        cls, mark = ("yes", "✓") if r is True else ("no", "✕") if r is False else ("unk", "?")
        rows.append(f'<li class="ck-{cls}"><span aria-hidden="true">{mark}</span> {esc(CHECK_LABELS[c])}'
                    + (' <small>not recorded</small>' if r is None else '') + '</li>')
    link = (f'<a href="{esc(phone["url"])}">Full specifications →</a>' if phone.get("url")
            else f'<a href="/?q={esc(phone["name"])}#mobileResearchSearch">Open in phone search →</a>')
    chipset = phone["facts"].get("chipset") or ""
    chip = f'<p class="hub-r-chip">{esc(chipset)}</p>' if chipset and not re.fullmatch(r"[\d.\s]*GHz", chipset, re.I) else ""
    seen = f' on {esc(readable(phone["price_checked"]))}' if phone.get("price_checked") else ""
    return (f'<article class="hub-r"><h3>{esc(phone["name"])}</h3>{chip}'
            f'<p class="hub-r-price">₹{phone["price"]:,} <small>seen at {esc(phone.get("retailer") or "a store")}{seen}</small></p>'
            f'<ul class="hub-checks">{"".join(rows)}</ul>{link}</article>')


def finder(phones: list[dict]) -> str:
    band_chips = "".join(
        f'<button type="button" data-band="{floor}" data-cap="{cap or ""}" data-guide="{guide}" '
        f'aria-pressed="{str(str(floor) == DEFAULT_BAND).lower()}">{esc(label)}</button>'
        for floor, cap, label, guide in BANDS)
    priority_chips = "".join(
        f'<button type="button" data-priority="{key}" aria-pressed="{str(key == DEFAULT_PRIORITY).lower()}">{esc(label)}</button>'
        for key, (label, *_rest) in PRIORITIES.items())
    floor, cap, label, guide = next(b for b in BANDS if str(b[0]) == DEFAULT_BAND)
    passed, failed = shortlist(phones, floor, cap, DEFAULT_PRIORITY)
    checks = PRIORITIES[DEFAULT_PRIORITY][1]
    cards = "".join(result_card(p, checks) for p, _, _ in passed[:6])
    status = (f"{len(passed)} phone{'' if len(passed) == 1 else 's'} with a dated price in {label} pass every {PRIORITIES[DEFAULT_PRIORITY][0].lower()} check"
              + (f" ({failed} other{'' if failed == 1 else 's'} fail{'s' if failed == 1 else ''} at least one)" if failed else "") + ".")
    return f'''<section class="hub-finder" id="finder" aria-labelledby="finder-title">
  <h2 id="finder-title">Find your shortlist in two taps</h2>
  <p class="hub-muted">Pick a budget and what matters most. We apply the checks from our guides to {len(phones)} phones with recorded specifications and show the ones with a dated price in your range.</p>
  <div class="hub-step"><h3><span>1</span> Budget</h3><div class="hub-chips" role="group" aria-label="Budget">{band_chips}</div></div>
  <div class="hub-step"><h3><span>2</span> What matters most</h3><div class="hub-chips" role="group" aria-label="Priority">{priority_chips}</div></div>
  <p class="hub-status" id="hub-status" aria-live="polite">{esc(status)}</p>
  <div id="hub-results"><div class="hub-r-grid">{cards}</div></div>
  <p class="hub-next" id="hub-next">Next: <a href="{guide}">{esc(label)} budget guide</a> · <a href="{PRIORITIES[DEFAULT_PRIORITY][2]}">{esc(PRIORITIES[DEFAULT_PRIORITY][3])}</a> · <a href="/compare/">compare two phones</a></p>
  <details class="hub-how"><summary>How the finder decides</summary><p>A phone is shown when its dated price is inside your budget (lower limit included, upper limit excluded) and no check fails. Results are ordered by checks confirmed, then fewer unknowns ('?'), then lower dated price. An unrecorded fact never counts as a pass. This is a filter, not a test result or a ranking.</p></details>
</section>'''


def budget_table(phones: list[dict]) -> str:
    rows = []
    for floor, cap, label, guide in BANDS:
        group = [p for p in phones if in_band(p, floor, cap)]
        cells = []
        for c in TABLE_CHECKS:
            results = [check(c, p["facts"]) for p in group]
            known = [r for r in results if r is not None]
            yes = sum(1 for r in known if r)
            if not known:
                cells.append('<td class="hub-na">—</td>')
                continue
            pct = round(100 * yes / len(known))
            cells.append(f'<td><span class="hub-meter" style="--p:{pct}%"></span>{yes}<small>/{len(known)}</small></td>')
        rows.append(f'<tr><th scope="row"><a href="{guide}">{esc(label)}</a></th><td>{len(group)}</td>{"".join(cells)}</tr>')
    head = "".join(f'<th scope="col">{esc(CHECK_LABELS[c])}</th>' for c in TABLE_CHECKS)
    return f'''<section id="what-you-get" aria-labelledby="what-you-get-title">
  <h2 id="what-you-get-title">What each budget actually gets you</h2>
  <p class="hub-muted">Counted from phones in our research with a dated price in each range. “7/9” means 7 of the 9 phones where we recorded that fact have it; phones without the fact recorded are left out of that count, not counted as “no”.</p>
  <div class="hub-table-wrap"><table class="hub-table"><thead><tr><th scope="col">Budget</th><th scope="col">Phones</th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>
</section>'''


def faq_section():
    items = "".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FAQ)
    schema = {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    return (f'<section class="hub-faq" id="faq" aria-labelledby="hub-faq-title"><h2 id="hub-faq-title">Common phone-buying questions</h2>{items}</section>', schema)


def first_sentence(text: str) -> str:
    return text.split(". ")[0].rstrip(".") + "."


def guide_index(pages: list[dict]) -> str:
    groups = [("By budget", pages[:5]), ("By priority", pages[5:11]), ("Specs and decisions", pages[11:])]
    cols = []
    for title, items in groups:
        links = "".join(f'<li><a href="/seo/{p["slug"]}.html">{esc(p["title"])}</a><span>{esc(first_sentence(p["intro"]))}</span></li>'
                        for p in items)
        cols.append(f'<div><h3>{esc(title)}</h3><ul>{links}</ul></div>')
    return f'<section id="all-guides" aria-labelledby="all-guides-title"><h2 id="all-guides-title">All 20 guides</h2><div class="hub-index">{"".join(cols)}</div></section>'


def hub_content(pages: list[dict], destination: Path, updated: str, budget_cards: str, readable_date) -> tuple[str, dict]:
    phones = collect(Path(destination))
    priced = [p for p in phones if p.get("price")]
    dates = sorted(p["price_checked"] for p in priced if p.get("price_checked"))
    price_span = (f" Prices on this page were seen between {readable(dates[0])} and {readable(dates[-1])}." if dates else "")
    priority_cards = "".join(
        f'<a class="guide-card priority-guide-card" href="{link}"><span class="guide-card-kicker">{esc(label)}</span>'
        f'<h3>{esc(head)}</h3><p>{esc(text)}</p><span>See {esc(guide_label)} →</span></a>'
        for label, head, text, link, guide_label in (
            ("Camera", "Photos and video", "OIS on the main camera matters more than megapixels. Check low-light and video evidence for the exact India variant.", "/seo/camera-phone-buying-guide.html", "camera guide"),
            ("Battery", "Long days", "Separate mAh capacity from tested runtime, charging speed and whether a charger is in the box.", "/seo/battery-phone-buying-guide.html", "battery guide"),
            ("Gaming", "Games without heat", "Start with the game, graphics setting and session length, then the chipset, cooling and 120 Hz screen.", "/seo/gaming-phone-buying-guide.html", "gaming guide"),
            ("Display", "Reading and streaming", "Compare panel type, brightness, size and refresh rate together, for the light you use the phone in.", "/seo/phone-display-buying-guide.html", "display guide"),
            ("Updates", "Keeping it 4–5 years", "Check the maker's India update promise, IP rating, RAM and storage for the long run.", "/seo/phone-software-support-guide.html", "support guide"),
            ("5G", "Network in India", "A 5G label is not enough. Check bands n28 and n78 for Jio and Airtel on the maker's page.", "/seo/5g-phone-india-checklist.html", "5G checklist"),
        ))
    faq_html, faq_schema = faq_section()
    content = f'''<div class="hub">
<section class="hub-hero">
  <p class="eyebrow">COUPON WORLD · INDIA PHONE BUYING GUIDES</p>
  <h1>Phone buying guides for every budget in India</h1>
  <p class="lead">Pick your budget and the one thing you care about most. We turn that into a short, source-linked list of phones and tell you exactly what to check before you pay.</p>
  <div class="hub-cta"><a class="button" href="#finder">Find my shortlist</a><a class="button button-secondary" href="/compare/">Compare two phones</a></div>
  <ul class="hub-stats" aria-label="About this research">
    <li><strong>{len(phones)}</strong><span>phones with recorded specs</span></li>
    <li><strong>{len(priced)}</strong><span>with a dated India price</span></li>
    <li><strong>20</strong><span>buying guides</span></li>
    <li><strong>0</strong><span>paid placements</span></li>
  </ul>
  <p class="byline">Page updated <time datetime="{updated}">{esc(readable_date(updated))}</time>.{esc(price_span)} No hands-on testing is claimed.</p>
</section>
<nav class="hub-jump" aria-label="On this page"><a href="#finder">Finder</a><a href="#what-you-get">What each budget gets</a><a href="#budget-answers">Top 3 by budget</a><a href="#priority-title">By priority</a><a href="#before-you-pay">Before you pay</a><a href="#faq">FAQ</a><a href="#all-guides">All guides</a></nav>
{finder(phones)}
{budget_table(phones)}
<section aria-labelledby="budget-ladder-title"><h2 id="budget-ladder-title">Budget guides</h2><p class="hub-muted">Each guide opens on the phones with a saved price in that range. Lower limit included, upper limit excluded.</p><div class="guide-grid budget-guide-grid">{budget_cards}</div></section>
<section aria-labelledby="priority-title"><h2 id="priority-title">Choose by what matters most</h2><p class="hub-muted">The right phone depends on how you use it, not on a universal “best” badge.</p><div class="guide-grid priority-guide-grid">{priority_cards}</div></section>
<section class="hub-steps" aria-labelledby="hub-answer-title"><h2 id="hub-answer-title">How to choose in 4 steps</h2><ol>
  <li><strong>Set a strict budget.</strong> Include the exact RAM/storage variant and any charger or case you still need.</li>
  <li><strong>Pick one main priority.</strong> A camera-first shortlist is different from a gaming-first or battery-first one.</li>
  <li><strong>Check the evidence.</strong> Maker specs, independent tests and store listings answer different questions.</li>
  <li><strong>Verify before paying.</strong> Recheck today’s price, seller, warranty, delivery PIN and exact configuration.</li>
</ol></section>
<section class="hub-pay" id="before-you-pay" aria-labelledby="pay-title"><h2 id="pay-title">Before you pay: a 60-second check</h2><div class="hub-pay-grid">
  <div><h3>Identity</h3><p>Model name, India variant, physical RAM, storage and 4G/5G match what you chose.</p></div>
  <div><h3>Experience</h3><p>Screen readability, camera tests, gaming heat and battery workload, not just headline numbers.</p></div>
  <div><h3>Ownership</h3><p>Update promise, brand warranty, service centre in your city and charger in the box.</p></div>
  <div><h3>Offer</h3><p>Seller, colour, storage, bank or exchange conditions and delivery PIN, right before checkout.</p></div>
</div><p class="hub-muted">Want the full 10-point list? Use the <a href="/guides/smartphone-buying-guide/#before-you-pay">smartphone buying guide checklist</a>.</p></section>
{faq_html}
<section class="hub-method" aria-labelledby="method-title"><h2 id="method-title">How we label evidence</h2><dl>
  <div><dt>Maker specification</dt><dd>What the brand says the phone has, linked to its page.</dd></div>
  <div><dt>Independent test</dt><dd>A measured unit under stated conditions.</dd></div>
  <div><dt>Store observation</dt><dd>A dated listing. Not a promise of today’s price or stock.</dd></div>
</dl><p class="hub-muted">Unknowns stay visible and we do not name unsupported winners. Prepared with AI assistance against saved research; read our <a href="/seo/phone-research-evidence-method.html">evidence method</a> and <a href="/guides/about-coupon-world/">about and corrections</a> pages. Update guidance: <a href="https://support.google.com/android/answer/7680439?hl=en" rel="noopener noreferrer" target="_blank">Google Android Help</a>.</p></section>
{guide_index(pages)}
</div>
<noscript><style>.hub-chips button{{pointer-events:none;opacity:.6}}</style></noscript>
<script defer src="/assets/cw-guide-hub.js?v=20261208"></script>'''
    return content, faq_schema

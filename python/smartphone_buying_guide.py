"""/guides/smartphone-buying-guide/: a step-by-step guide with a working phone checker.

The guide explains each spec in plain words with simple 'good for most people'
levels, then applies the same checks to real phones from the site's feeds
(data/phone_chooser.json). Recorded facts only: an unrecorded fact is shown
as "not recorded", never guessed, and results are filters, not a ranking.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from python.phone_chooser import publish_chooser_data

SITE = "https://coupon-world.in"
ROUTE = "/guides/smartphone-buying-guide/"
UPDATED = "2026-12-08"

# The checks the guide teaches; the browser checker (assets/cw-phone-chooser.js) uses the same ids.
CHECKS = [
    ("five_g", "5G", "Supports 5G"),
    ("amoled", "AMOLED/OLED", "AMOLED or OLED screen"),
    ("hz120", "120 Hz", "Screen refresh 120 Hz or more"),
    ("battery", "5,000 mAh+", "Battery 5,000 mAh or more"),
    ("charging", "33 W+", "Charging 33 W or faster"),
    ("ois", "OIS", "OIS on the main camera"),
    ("ip", "IP rating", "Dust/water rating IP54 or better"),
    ("updates", "4+ yrs updates", "4 or more years of security updates"),
]
EXAMPLES = (
    ("Redmi 13 5G", "/products/redmi-13-5g-hawaiian-blue-8gb-ram-128gb-storage-b0f1n8b7z4/"),
    ("Redmi Note 13 5G", "/products/redmi-note-13-5g-69/"),
    ("Redmi Note 15 5G", "/products/redmi-note-15-5g-glacier-blue-8gb-ram-128gb-storage-b0g5g7lcjq/"),
    ("Samsung Galaxy M16 5G", "/products/samsung-galaxy-m16-5g-38/"),
    ("Samsung Galaxy A56 5G", None),
    ("Apple iPhone 17e", "/products/apple-iphone-17e-256-gb-black-15-40-cm-6-1-super-retina-xdr-display-a1-b0gqvl6stn/"),
)
SPEC_TABLE = [
    ("Processor (chipset)", "The phone's brain. It decides how fast apps open and how well games run.",
     "A recent mid-range chip (for example Dimensity 7000-series or Snapdragon 6/7-series) for daily use",
     "Gaming: a higher-tier chip plus good cooling", "A very old or unnamed chip on the spec sheet"),
    ("RAM (physical)", "Short-term memory for open apps. 'Virtual RAM' borrows storage and is much slower.",
     "6 GB; 8 GB if you keep many apps open", "Heavy gaming or multitasking: 8–12 GB",
     "4 GB or less on a new phone; ads that add virtual RAM to the headline number"),
    ("Storage", "Space for apps, photos, videos and WhatsApp media.",
     "128 GB", "Lots of photos/video: 256 GB, or check for a microSD slot", "64 GB on a new phone"),
    ("Display type", "AMOLED/OLED shows deeper blacks and is easier to read outdoors than LCD.",
     "AMOLED or OLED", "Movies and outdoor use: higher peak brightness (nits)", "LCD in a phone above ₹20,000"),
    ("Refresh rate", "How many times per second the screen updates. Higher feels smoother when you scroll.",
     "90–120 Hz", "Gaming: 120–144 Hz", "60 Hz on a new phone"),
    ("Battery", "Capacity in mAh. Real battery life also depends on the chip, screen and software.",
     "5,000 mAh or more for Android", "Heavy use: 6,000 mAh+", "Below 4,500 mAh on an Android phone"),
    ("Charging", "Wired charging speed in watts (W). Check whether a charger is in the box.",
     "33 W or more", "Little time to charge: 45 W+", "Charger not included and no fast charging"),
    ("Main camera", "Megapixels alone don't decide photo quality. OIS (optical image stabilisation) keeps night photos and video steadier.",
     "OIS on the main camera", "Zoom photos: a real telephoto lens; group shots: an ultrawide", "A big MP number with no OIS and only 'depth' or 'macro' extra cameras"),
    ("5G and network", "In India, Jio 5G uses bands n28, n78 and n258; Airtel 5G uses n78 among others.",
     "5G with bands n28 and n78", "Check your operator's bands on the maker's page", "5G phone without n78"),
    ("Software updates", "How long the maker promises Android and security updates. Longer means safer for longer.",
     "4 years of security updates", "Keeping the phone 4–5+ years: 6–7 years", "No published update promise"),
    ("Water and dust (IP)", "IP54 = splashes; IP67/IP68 = can survive being dropped in water (per the maker's test).",
     "IP54 or better", "Outdoor work or monsoon: IP67/IP68", "No IP rating at all on a costly phone"),
]
USES = [
    ("Everyday use (calls, UPI, WhatsApp, YouTube)", "Battery, 6 GB RAM, 128 GB storage, updates", "everyday"),
    ("Camera", "OIS on the main camera, AMOLED screen, ultrawide", "camera"),
    ("Gaming", "Higher-tier chip, 120 Hz+, 8 GB RAM, fast charging", "gaming"),
    ("Long battery life", "5,000 mAh+ (6,000+ for heavy use), 33 W+ charging", "battery"),
    ("Keep it 4–5 years", "4+ years of security updates, IP rating, 8 GB RAM, 256 GB", "longterm"),
]
CHECKLIST = [
    "Exact variant: colour, RAM and storage match what you chose",
    "Physical RAM (not 'virtual RAM') and storage on the listing",
    "5G bands include n28 and n78 (for Jio/Airtel)",
    "Charger in the box, or the price of a compatible charger",
    "Update promise on the maker's website",
    "Warranty: brand warranty, not only seller warranty",
    "Return or replacement window and who handles it",
    "Seller rating and that it ships from a known store",
    "Today's final price after bank offers and exchange",
    "Nearest service centre for the brand in your city",
]
FAQ = [
    ("How much RAM is enough in 2026?", "For most people 6 GB of physical RAM is enough; choose 8 GB if you keep many apps open or play games. Ignore 'virtual RAM' in the headline: it uses storage and is much slower."),
    ("Is 128 GB storage enough?", "128 GB is fine for most buyers. If you shoot a lot of video or keep years of WhatsApp media, choose 256 GB or a phone with a microSD slot."),
    ("Is more megapixels a better camera?", "No. Processing, sensor size and OIS matter more. A 50 MP main camera with OIS is usually more useful than a 108 MP camera without it."),
    ("Which 5G bands do I need in India?", "Jio 5G uses n28, n78 and n258, and Airtel 5G uses n78 among other bands, so look for n28 and n78 on the maker's specification page."),
    ("How long should a phone get updates?", "Look for at least 4 years of security updates. Some makers now promise 6–7 years; the promise is on the maker's website, not always on the box."),
    ("Does a 5,000 mAh battery always last a day?", "Usually on Android, but real battery life depends on the chip, screen, network and how you use the phone. Treat mAh as a starting point."),
]
SOURCES = [
    ("Jio: bands on which Jio 5G is available (n28, n78, n258)", "https://www.jio.com/help/faq/mobile/jio-true-5g/about-5g/what-are-the-bands-on-which-jio-5g-is-available.html"),
    ("Business Insider India: 5G bands used by Airtel and Jio", "https://www.businessinsider.in/business/telecom/news/these-are-the-5g-bands-supported-by-airtel-and-jio/articleshow/94814497.cms"),
    ("Coupon World: how we collect and check specifications", "/seo/phone-research-evidence-method.html"),
]


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def check_result(check: str, facts: dict):
    """True / False / None (not recorded) for one guide check on one phone."""
    if check == "five_g":
        return facts.get("five_g")
    if check == "amoled":
        return facts.get("amoled")
    if check == "hz120":
        return None if facts.get("refresh_hz") is None else facts["refresh_hz"] >= 120
    if check == "battery":
        return None if facts.get("battery_mah") is None else facts["battery_mah"] >= 5000
    if check == "charging":
        return None if facts.get("charging_w") is None else facts["charging_w"] >= 33
    if check == "ois":
        return facts.get("ois")
    if check == "ip":
        ip = facts.get("ip")
        if not ip:
            return None
        digits = ip[2:]
        return digits.isdigit() and int(digits[0]) >= 5 and int(digits[1]) >= 4
    if check == "updates":
        return None if facts.get("security_years") is None else facts["security_years"] >= 4
    return None


def example_cards(phones: list[dict], destination: Path) -> str:
    by_name = {p["name"].casefold(): p for p in phones}
    cards = []
    for name, product in EXAMPLES:
        phone = by_name.get(name.casefold())
        if not phone:
            continue
        rows = []
        for cid, short, _ in CHECKS:
            result = check_result(cid, phone["facts"])
            mark, cls, word = (("✓", "yes", "Yes") if result else ("✕", "no", "No")) if result is not None else ("?", "unk", "Not recorded")
            rows.append(f'<li class="ck-{cls}"><span aria-hidden="true">{mark}</span> {esc(short)} <small>{word}</small></li>')
        f = phone["facts"]
        facts = " · ".join(x for x in (f.get("chipset"), f"{f['battery_mah']:,} mAh" if f.get("battery_mah") else None,
                                        f"{f['refresh_hz']} Hz" if f.get("refresh_hz") else None) if x)
        links = []
        if phone.get("url"):
            links.append(f'<a href="{esc(phone["url"])}">Full specifications</a>')
        if product and (destination / product.strip("/") / "index.html").is_file():
            links.append(f'<a href="{esc(product)}">Product page</a>')
        stores = "".join(
            f'<a class="bg-store" href="{esc(r["url"])}" target="_blank" rel="nofollow sponsored noopener noreferrer">'
            f'{esc(("Go to " if r["direct"] else "") + r["retailer"])} ↗</a>' for r in phone.get("retail") or [])
        met = sum(1 for cid, _, _ in CHECKS if check_result(cid, f) is True)
        known = sum(1 for cid, _, _ in CHECKS if check_result(cid, f) is not None)
        cards.append(f'<article class="bg-example"><h3>{esc(phone["name"])}</h3><p class="bg-example-facts">{esc(facts)}</p>'
                     f'<p class="bg-example-score">Meets {met} of the {known} checks we could confirm</p>'
                     f'<ul class="bg-checks">{"".join(rows)}</ul><p class="bg-example-links">{" · ".join(links)}</p>'
                     f'<p class="bg-stores">{stores}</p></article>')
    return "".join(cards)


def page(phones: list[dict], destination: Path) -> str:
    steps = "".join(f'<li><strong>{t}</strong> {d}</li>' for t, d in (
        ("Fix your budget.", "Decide the most you will pay, including any charger or case."),
        ("Pick your main use.", "Camera, gaming, battery or simply everyday use. This decides which specs matter."),
        ("Tick your must-haves.", "5G, AMOLED, 120 Hz, OIS, IP rating, fast charging or long updates."),
        ("Check the shortlist.", "Use the checker below: every phone shows which checks it meets."),
        ("Verify before you pay.", "Exact variant, warranty, return window and today's price on the store page.")))
    budget_chips = "".join(f'<button type="button" data-budget="{v}" aria-pressed="{"true" if v == "25000" else "false"}">{esc(l)}</button>'
                           for v, l in (("10000", "Up to ₹10k"), ("15000", "₹15k"), ("20000", "₹20k"), ("25000", "₹25k"),
                                        ("30000", "₹30k"), ("40000", "₹40k"), ("60000", "₹60k"), ("", "Any budget")))
    use_chips = "".join(f'<button type="button" data-use="{u}" aria-pressed="{"true" if u == "everyday" else "false"}">{esc(l.split(" (")[0])}</button>'
                        for l, _, u in USES)
    must = "".join(f'<label><input type="checkbox" value="{cid}"> {esc(label)}</label>' for cid, _, label in CHECKS)
    chooser = (
        '<section class="bg-chooser" id="chooser" aria-labelledby="chooser-title">'
        '<h2 id="chooser-title">Find phones that match: 3 quick steps</h2>'
        '<p class="bg-muted">Answer three questions. We apply this guide\'s checks to the phones in our research and show what each one meets.</p>'
        f'<div class="bg-step"><h3><span>1</span> Your budget</h3><div class="bg-chips" data-group="budget">{budget_chips}</div></div>'
        f'<div class="bg-step"><h3><span>2</span> Main use</h3><div class="bg-chips" data-group="use">{use_chips}</div></div>'
        f'<div class="bg-step"><h3><span>3</span> Must-haves <small>(your main use ticks a few; change them freely)</small></h3><div class="bg-must">{must}</div></div>'
        '<p class="bg-status" id="bg-status" aria-live="polite">Loading phones…</p>'
        '<div class="bg-results" id="bg-results"></div>'
        '<noscript><p>The checker needs JavaScript. <a href="/phones/">Browse phone specifications</a> instead.</p></noscript>'
        '</section>')
    spec_rows = "".join(f'<tr><th scope="row">{esc(a)}</th><td>{esc(b)}</td><td>{esc(c)}</td><td>{esc(d)}</td><td>{esc(e)}</td></tr>'
                        for a, b, c, d, e in SPEC_TABLE)
    use_rows = "".join(f'<tr><th scope="row">{esc(l)}</th><td>{esc(m)}</td>'
                       f'<td><a href="#chooser" data-preset="{u}">Use this in the checker</a></td></tr>' for l, m, u in USES)
    checklist = "".join(f'<li><label><input type="checkbox"> {esc(x)}</label></li>' for x in CHECKLIST)
    faq = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in FAQ)
    sources = "".join(f'<li><a href="{esc(u)}"{" target=_blank rel=\"noopener noreferrer\"" if u.startswith("http") else ""}>{esc(l)}</a></li>'
                      for l, u in SOURCES)
    body = f'''<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/guides/">Buying guides</a> / Smartphone buying guide</nav>
<article class="bg">
<p class="bg-eyebrow">BUYING GUIDE · INDIA · UPDATED {esc(UPDATED)}</p>
<h1>Smartphone buying guide: choose the right phone in 5 steps</h1>
<p class="bg-lead">Start with your budget and how you use your phone, then check a few specs that actually matter. This guide tells you what each spec means, what level is enough, and lets you apply the checks to real phones.</p>
<nav class="bg-jump" aria-label="On this page"><a href="#steps">5 steps</a><a href="#chooser">Phone checker</a><a href="#specs">What each spec means</a><a href="#uses">By use</a><a href="#before-you-pay">Before you pay</a><a href="#examples">Examples</a><a href="#faq">FAQ</a></nav>
<section id="steps" class="bg-steps"><h2>The 5 steps</h2><ol>{steps}</ol></section>
{chooser}
<section id="specs"><h2>What each spec means, and how much is enough</h2>
<p class="bg-muted">"Good for most people" is our editorial guide, not a test result. Always confirm the exact figure on the maker's page.</p>
<div class="bg-table-wrap"><table class="bg-table"><thead><tr><th scope="col">Spec</th><th scope="col">What it means</th><th scope="col">Good for most people</th><th scope="col">Choose more if</th><th scope="col">Red flag</th></tr></thead><tbody>{spec_rows}</tbody></table></div></section>
<section id="uses"><h2>Match the phone to your use</h2><div class="bg-table-wrap"><table class="bg-table"><thead><tr><th scope="col">If you mainly want</th><th scope="col">Focus on</th><th scope="col"></th></tr></thead><tbody>{use_rows}</tbody></table></div></section>
<section id="before-you-pay" class="bg-before"><h2>Before you pay: 10-point checklist</h2><p class="bg-muted">Tick each item on the store page. Print this page or keep it open while you shop.</p><ol>{checklist}</ol></section>
<section id="examples"><h2>The checks applied to six phones</h2>
<p class="bg-muted">The same eight checks, using what each maker has published. "Not recorded" means we have not confirmed that fact yet; it is not counted for or against the phone. This is not a ranking.</p>
<div class="bg-examples">{example_cards(phones, destination)}</div>
<p class="bg-muted">Store links: "Go to" opens a product page we matched to this exact phone; the others open a search for the model on that store, so confirm the variant there. As an Amazon Associate we earn from qualifying purchases.</p></section>
<section id="faq"><h2>Frequently asked questions</h2>{faq}</section>
<section><h2>Sources</h2><ul>{sources}</ul><p class="bg-muted">Phone facts in the checker come from each phone's research record on Coupon World, where every specification links to the maker's page.</p></section>
</article>'''
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": "Smartphone buying guide: choose the right phone in 5 steps", "url": SITE + ROUTE,
         "dateModified": UPDATED, "inLanguage": "en-IN",
         "publisher": {"@type": "Organization", "name": "Coupon World", "url": SITE + "/"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Buying guides", "item": SITE + "/guides/"},
            {"@type": "ListItem", "position": 3, "name": "Smartphone buying guide", "item": SITE + ROUTE}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]}
    title = "Smartphone buying guide India: choose in 5 steps"
    description = ("How to choose a smartphone in India: what RAM, storage, battery, display, camera, 5G bands and updates "
                   "you need, a 10-point checklist, and a checker that applies it to real phones.")
    return f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | Coupon World</title><meta name="description" content="{esc(description)}">
<link rel="canonical" href="{SITE + ROUTE}"><meta name="robots" content="index,follow,max-snippet:-1">
<meta property="og:type" content="article"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{SITE + ROUTE}">
<link rel="stylesheet" href="/assets/phone-guides.css?v=compact-catalogue-20261205"><link rel="stylesheet" href="/assets/cw-buying-guide.css?v=20261208-stores">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False).replace("<", "\\u003c")}</script>
<script defer src="/assets/pilot-analytics.js?v=site-20261206" data-cw-ga-id="G-921WL91ZGW"></script>
<script defer src="/assets/cw-phone-chooser.js?v=20261208-stores"></script></head>
<body><header><nav aria-label="Main navigation"><a href="/">Coupon World</a><a href="/phones/">Phone specifications</a><a href="/guides/">Buying guides</a><a href="/compare/">Compare</a><a href="/#mobileResearchSearch">Search phones</a></nav></header>
<main id="main" class="bg-main">{body}</main>
<footer><p>Editorial guide based on manufacturer specifications. No hands-on testing or live price is claimed. As an Amazon Associate I earn from qualifying purchases. <a href="/guides/about-coupon-world/">About and privacy</a></p></footer></body></html>'''


def homepage_block() -> str:
    """The same checker, opened from the homepage."""
    return ('<section class="container bg-home" id="phone-checker"><h2>Not sure which phone to buy?</h2>'
            '<p>Answer 3 quick questions — budget, main use and must-haves — and see which phones meet each check, '
            'using what the makers have published.</p>'
            '<p><a class="bg-home-cta" href="/guides/smartphone-buying-guide/#chooser">Start the 3-step phone checker →</a> '
            '<a href="/guides/smartphone-buying-guide/#specs">What each spec means</a></p></section>')


def publish_buying_guide(destination: Path) -> None:
    phones = publish_chooser_data(destination)
    target = destination / ROUTE.strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page(phones, destination), encoding="utf-8")
    home = destination / "index.html"
    text = home.read_text(encoding="utf-8")
    if 'id="phone-checker"' not in text and "</main>" in text:
        home.write_text(text.replace("</main>", homepage_block() + "</main>", 1), encoding="utf-8")
    print(f"Smartphone buying guide rebuilt with checker over {len(phones)} phones")

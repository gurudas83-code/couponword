"""Render the curated phone-guide collection; never generate offers or scores."""
import html
import json
import re
from datetime import datetime
from math import isfinite
from pathlib import Path
from urllib.parse import urlencode, urlsplit

from python.page_feedback import markup as feedback_markup
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://coupon-world.in'
HUB = '/guides/phone-budget-guides/'
BUDGET_BANDS = (
    (0, 10000, "Basic calls, messaging and light apps", "कॉल, मैसेज और हल्के ऐप"),
    (10000, 15000, "Daily use, battery and fewer compromises", "दैनिक उपयोग और बैटरी"),
    (15000, 20000, "Balanced display, camera and performance", "डिस्प्ले, कैमरा और प्रदर्शन"),
    (20000, 30000, "Stronger all-rounders and gaming options", "ऑलराउंडर और गेमिंग"),
    (30000, 50000, "Premium cameras, displays and sustained performance", "प्रीमियम कैमरा, डिस्प्ले और प्रदर्शन"),
)


def budget_band_label(floor, cap, hindi=False):
    if not floor:
        return f"₹{cap:,} से कम" if hindi else f"Under ₹{cap:,}"
    return f"₹{floor:,} से ₹{cap:,} से कम" if hindi else f"₹{floor:,} to under ₹{cap:,}"


def budget_band_cards(hindi=False):
    prefix = "/hi" if hindi else ""
    return "".join(
        f'<a class="guide-card budget-guide-card" href="{prefix}/seo/phones-under-{cap}.html#budget-band">'
        f'<span class="guide-card-kicker">{esc(budget_band_label(floor, cap, hindi))}</span>'
        f'<h3>{esc(hi if hindi else en)}</h3>'
        f'<span>{"इस बजट के फ़ोन देखें →" if hindi else "See phones in this range →"}</span></a>'
        for floor, cap, en, hi in BUDGET_BANDS
    )

def esc(value):
    return html.escape(str(value), quote=True)

def budget_examples(destination, guide, hindi=False):
    from python.phone_research_pages import eligible, model_title, slug_for, summary_fields
    match = re.fullmatch(r"phones-under-(\d+)", guide["slug"])
    if not match:
        return budget_lane_widgets(destination, guide, hindi)
    cap = int(match[1])
    catalogue = json.loads((Path(destination) / "data/mobile_research_catalogue.json").read_text(encoding="utf-8"))
    selected = []
    for card in catalogue["model_cards"]:
        ref = card.get("research_budget_reference") or {}
        price = ref.get("reference_price_inr")
        if eligible(card) and isinstance(price, (int, float)) and 0 < price < cap and ref.get("checked_at"):
            selected.append(card)
    selected.sort(key=lambda c: model_title(c).casefold())
    if not selected:
        return budget_lane_widgets(destination, guide, hindi)
    heading = "शोध शुरू करने के लिए मॉडल" if hindi else "Models to start researching"
    note = ("पुरानी कीमत के प्रमाण पर आधारित उदाहरण; नाम के क्रम में, प्रदर्शन रैंकिंग नहीं। आज की कीमत और सटीक RAM/स्टोरेज विक्रेता पर जाँचें। वास्तविक बैटरी रनटाइम और कैमरा गुणवत्ता सिर्फ इन आँकड़ों से तय नहीं होते।" if hindi else
            "Examples with dated budget evidence, in alphabetical order, not a performance ranking. Confirm today’s price and exact RAM/storage at the retailer. Prices do not affect performance scores, and the specifications below cannot tell you real battery runtime or camera quality.")
    parts = []
    for card in selected[:6]:
        title = model_title(card)
        path = ("/hi" if hindi else "") + "/phones/" + slug_for(card) + "/"
        facts = " · ".join(f"{esc(k)}: {esc(v)}" for k,v in summary_fields(card, 3, hindi))
        ref = card["research_budget_reference"]
        date_label = "बजट प्रमाण की जाँच" if hindi else "Budget evidence checked"
        iso = re.search(r"\d{4}-\d{2}-\d{2}", str(ref["checked_at"]))
        date = esc(readable_check_date(ref["checked_at"]))
        if iso:
            date = f'<time datetime="{iso.group(0)}">{date}</time>'
        parts.append(f'<li><h3><a href="{path}">{esc(title)}</a></h3><p>{facts}</p><p>{date_label}: {date}.</p></li>')
    return f'<section class="budget-examples"><h2>{heading}</h2><p>{note}</p><ul>'+"".join(parts)+'</ul></section>' + budget_lane_widgets(destination, guide, hindi)


def readable_check_date(value) -> str:
    """'IST 2026-11-03 16:09:56' or '2026-11-21' -> '3 Nov 2026'; anything else unchanged."""
    match = re.search(r"(\d{4}-\d{2}-\d{2})", str(value))
    if not match:
        return str(value)
    try:
        return datetime.strptime(match.group(1), "%Y-%m-%d").strftime("%-d %b %Y")
    except ValueError:
        return str(value)


def _observed_phone_rows(destination):
    """Read the existing saved observations; no API calls or fresh-price claims."""
    catalogue = json.loads((Path(destination) / "data/mobile_research_catalogue.json").read_text(encoding="utf-8"))
    cards = catalogue.get("model_cards") or []
    by_key = {c.get("model_key"): c for c in cards}
    path = Path(destination) / "data/retailer_price_observations.json"
    payload = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    observed = []
    for model_key, rows in (payload.get("models", {}) if isinstance(payload, dict) else {}).items():
        card = by_key.get(model_key)
        if not card:
            continue
        for row in rows if isinstance(rows, list) else []:
            for offer in row.get("offers", []) if isinstance(row, dict) else []:
                if not isinstance(offer, dict) or offer.get("availability") not in {"in_stock", "available", "instock"}:
                    continue
                try:
                    price = float(offer.get("price"))
                except (TypeError, ValueError):
                    continue
                if not isfinite(price) or price <= 0:
                    continue
                retailer = str(offer.get("retailer", "")).lower()
                product_id = str(offer.get("retailer_product_id", "")).strip()
                if retailer == "amazon" and product_id:
                    link = f"https://www.amazon.in/dp/{product_id}?tag=guru07cc-21"
                else:
                    link = str(offer.get("product_url", ""))
                if link:
                    observed.append((price, offer, row, card, link))
    return observed


def budget_band_preview(destination, guide, hindi=False, *, feature_guide=False):
    """Render only the matching price band at the guide's stable fragment."""
    from python.phone_research_pages import model_title, slug_for
    band = next((b for b in BUDGET_BANDS if guide.get("slug") == f"phones-under-{b[1]}"), None)
    if not band:
        return ""
    floor, cap, _, _ = band
    label = budget_band_label(floor, cap, hindi)
    prefix = "/hi" if hindi else ""
    candidates = []
    for price, offer, row, card, link in _observed_phone_rows(destination):
        if not floor <= price < cap or offer.get("currency") != "INR":
            continue
        if not all(type(row.get(k)) is int and row[k] > 0 for k in ("ram_gb", "storage_gb")):
            continue
        try:
            checked = datetime.fromisoformat(str(offer.get("observed_at", "")).replace("Z", "+00:00"))
            if checked.tzinfo is None:
                continue
            url = urlsplit(link)
        except (ValueError, TypeError):
            continue
        if url.scheme != "https" or url.hostname not in {"www.amazon.in", "amazon.in", "www.flipkart.com", "flipkart.com", "www.croma.com", "croma.com"}:
            continue
        candidates.append((checked, price, offer, row, card, link))
    # Latest exact variant of a model within this band first. Ordering is not a score.
    candidates.sort(key=lambda item: (-item[0].timestamp(), item[1], model_title(item[4]).casefold()))
    cards, seen = [], set()
    amazon_shown = False
    for checked, price, offer, row, card, link in candidates:
        key = card["model_key"]
        if key in seen:
            continue
        seen.add(key)
        store = esc(str(offer["retailer"]).title())
        amazon_shown |= urlsplit(link).hostname in {"amazon.in", "www.amazon.in"}
        slug = slug_for(card)
        path = f"{prefix}/phones/{slug}/"
        # Only link a published model page; English generation can precede it.
        if not (Path(destination) / path.lstrip("/") / "index.html").is_file():
            from python.phone_research_pages import EDITORIAL_MODEL_KEYS, eligible
            if key not in EDITORIAL_MODEL_KEYS or not eligible(card):
                path = f"{prefix}/phones/"
        variant = f'{row["ram_gb"]} GB RAM / {row["storage_gb"]} GB'
        if row.get("color"):
            variant += " · " + str(row["color"])
        display_price = f"{price:,.0f}" if price.is_integer() else f"{price:,.2f}"
        card_cta = f"{store} पर देखें" if hindi else f"Check on {store}"
        cards.append(
            f'<article class="budget-lane-card" data-budget-price="{price:g}">'
            f'<h3><a href="{path}">{esc(model_title(card))}</a></h3>'
            f'<p><strong>₹{display_price}</strong> · {store}</p>'
            f'<p class="budget-lane-meta">{esc(variant)} · {"जाँच" if hindi else "checked"} '
            f'<time datetime="{checked.date().isoformat()}">{esc(readable_check_date(checked.date()))}</time></p>'
            f'<a class="budget-lane-cta" href="{esc(link)}" rel="sponsored nofollow noopener noreferrer" target="_blank">{card_cta}</a></article>'
        )
        if len(cards) == 6:
            break
    if not cards:
        cards.append('<p class="note">' + (
            'इस रेंज में सटीक वेरिएंट की कोई दर्ज कीमत अभी नहीं मिली। इसका मतलब यह नहीं कि बाज़ार में फ़ोन नहीं हैं।'
            if hindi else 'No saved price for an exact variant in this range. This does not mean no phones are available in India.'
        ) + '</p>')
    note = ('ये तारीख़ वाली कीमतें हैं, वर्तमान ऑफ़र या रैंकिंग नहीं। आज की कीमत और स्टॉक विक्रेता पर जाँचें।'
            if hindi else 'Saved prices, not live offers or rankings. Check today’s price and stock with the retailer.')
    disclosure = ""
    if feature_guide:
        note += ' This price-band list does not apply the feature checklist below.'
        if amazon_shown:
            disclosure = '<p class="affiliate-disclosure">As an Amazon Associate I earn from qualifying purchases.</p>'
    return (
        f'<section class="budget-lanes" id="budget-band" tabindex="-1" style="scroll-margin-top:6rem" '
        f'data-budget-floor="{floor}" data-budget-cap="{cap}" aria-labelledby="budget-band-title">'
        f'<h2 id="budget-band-title">{esc(label)}</h2><p>{note}</p>'
        f'<div class="budget-lane-grid">{"".join(cards)}</div>{disclosure}</section>'
    )


def budget_lane_widgets(destination, guide, hindi=False):
    """Show budget slots from the saved retailer observations, with gates visible."""
    from python.phone_research_pages import model_title, slug_for
    caps = (10000, 15000, 20000, 25000, 30000, 35000, 40000, 50000, 70000)
    budget_match = re.fullmatch(r"phones-under-(\d+)", str(guide.get("slug", "")))
    if budget_match:
        caps = (int(budget_match[1]),)
    observed = _observed_phone_rows(destination)
    guide_slug = str(guide.get("slug", "")).casefold()
    focus_terms = ("gaming", ("chipset", "processor", "snapdragon", "dimensity", "gpu")) if "gaming" in guide_slug else ("camera", ("camera", "ois", "telephoto", "periscope")) if "camera" in guide_slug else ("battery", ("battery", "charging", "mah")) if "battery" in guide_slug or "charging" in guide_slug else ("5g", ("5g", "network")) if "5g" in guide_slug else ("phone", ())
    def relevance(card):
        text = json.dumps(card.get("specifications", {}), ensure_ascii=False).casefold()
        return sum(text.count(term) for term in focus_terms[1])
    items = []
    prefix = "/hi" if hindi else ""
    previous_pick = None
    def seen_date(value):
        try:
            return datetime.fromisoformat(str(value).replace("Z", "+00:00")).strftime("%-d %b %Y")
        except ValueError:
            return str(value)[:10] or ("हाल में" if hindi else "recently")
    for cap in caps:
        candidates = [row for row in observed if row[0] < cap]
        if candidates:
            price, offer, row, card, link = sorted(candidates, key=lambda item: (relevance(item[3]), item[0]), reverse=True)[0]
            if previous_pick == (card.get("model_key"), price):
                continue
            previous_pick = (card.get("model_key"), price)
            store = str(offer.get("retailer") or "").strip().title() or ("दुकान" if hindi else "the retailer")
            slug = slug_for(card)
            detail = f'{prefix}/phones/{slug}/' if (Path(destination) / "phones" / slug / "index.html").is_file() else f'{prefix}/phones/'
            items.append(f'<article class="budget-lane-card"><p class="budget-lane-cap">{(f"₹{cap:,} से कम") if hindi else (f"Under ₹{cap:,}")}</p><h3><a href="{detail}">{esc(model_title(card))}</a></h3><p><strong>₹{price:,.0f}</strong> {("· " + esc(store) + " पर स्टॉक में दिखा") if hindi else ("· in stock on " + esc(store))}</p><p class="budget-lane-meta">{esc(re.sub(r"\s*·\s*SKU\s+\S+", "", str(row.get("variant", "Exact variant"))))} · {"देखा गया" if hindi else "seen"} {esc(seen_date(offer.get("observed_at", "")))}</p><a class="budget-lane-cta" href="{esc(link)}" rel="sponsored nofollow noopener noreferrer" target="_blank">{(esc(store) + " पर देखें") if hindi else ("Open on " + esc(store))}</a></article>')
        else:
            items.append(f'<article class="budget-lane-card budget-lane-empty"><p class="budget-lane-cap">{(f"₹{cap:,} से कम") if hindi else (f"Under ₹{cap:,}")}</p><h3>No observed phone in this lane</h3><p>Search the documented 232-phone catalogue and confirm today’s exact offer.</p><a href="{prefix}/#mobileResearchSearch">Search documented phones</a></article>')
    heading = "बजट के हिसाब से हाल में दिखी कीमतें" if hindi else "Recently seen phone prices by budget"
    if budget_match:
        cap_label = f"₹{caps[0]:,}"
        heading = f"{cap_label} से कम के दर्ज फोन मूल्य" if hindi else f"Observed phone prices below {cap_label}"
    return f'<section class="budget-lanes" aria-labelledby="budget-lanes-title"><h2 id="budget-lanes-title">{esc(heading)}</h2><p>{"ये कीमतें किसी तारीख़ पर दुकान की साइट पर स्टॉक में दिखी थीं। आज की कीमत, वेरिएंट और डिलीवरी खरीदने से पहले दोबारा जाँचें।" if hindi else "These prices were seen in stock on the store’s site on the date shown. Prices change, so check the version, price and delivery before you buy."}</p><div class="budget-lane-grid">' + "".join(items) + '</div></section>'


def decision_support(guide):
    """Add query-shaped prompts without inventing rankings or measurements."""
    slug = guide["slug"]
    if "camera" in slug:
        questions = [
            "Which camera module and shooting mode matches your photos?",
            "Is the low-light, video or stabilisation evidence from a comparable test?",
            "Does the India RAM/storage variant match the model being discussed?",
        ]
        links = '<a href="/seo/camera-megapixels-vs-quality.html">megapixels versus image quality</a> · <a href="/phones/under-25000/">camera options under ₹25,000</a>'
    elif "gaming" in slug:
        questions = [
            "Which game, graphics preset and session length matter to you?",
            "Was FPS measured during a sustained session, with heat or throttling context?",
            "Does the tested configuration match the India variant and physical RAM?",
        ]
        links = '<a href="/phones/under-25000/">gaming options under ₹25,000</a> · <a href="/seo/compare-phones-exact-variants.html">exact-variant comparison checklist</a>'
    elif "battery" in slug or "charging" in slug:
        questions = [
            "Does the runtime test resemble your own workload and network use?",
            "Are brightness, refresh rate, software version and test unit visible?",
            "Are battery capacity, charging protocol and included charger verified separately?",
        ]
        links = '<a href="/phones/under-25000/">battery options under ₹25,000</a> · <a href="/seo/phone-research-evidence-method.html">evidence and limitations</a>'
    elif "compare" in slug:
        questions = [
            "Are both phones the same India region, RAM and storage configuration?",
            "Which requirement is mandatory and which is only a preference?",
            "Are the tests comparable, or is the result an unknown rather than a winner?",
        ]
        links = '<a href="/compare/">open the comparison workspace</a> · <a href="/phones/">browse source-linked models</a>'
    else:
        questions = [
            "What is your strict budget and which requirement cannot be relaxed?",
            "Is the exact India RAM/storage variant documented?",
            "Which missing evidence should you verify before buying?",
        ]
        links = '<a href="/phones/under-25000/">under-₹25,000 guide</a> · <a href="/phones/">source-linked phone specifications</a>'
    items = "".join(f"<li>{esc(item)}</li>" for item in questions)
    return f'<section class="decision-support" aria-labelledby="decision-support-title"><h2 id="decision-support-title">Questions to answer before choosing</h2><p>Use these checks to turn the guide into a shortlist. If a test is missing, we treat it as unknown, not as a good or a bad result.</p><ul>{items}</ul><p>Continue with {links}.</p></section>'


def render_phone_guides(destination):
    data = json.loads((ROOT / 'data/phone-guides.json').read_text(encoding="utf-8"))
    pages = data['pages']
    if len(pages) != 20 or len({p['slug'] for p in pages}) != 20:
        raise ValueError('curated guide set must have 20 distinct topics')
    def document(title, description, path, content, schema):
        return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)} | Coupon World</title><meta name="description" content="{esc(description)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{BASE+path}"><link rel="alternate" hreflang="en-IN" href="{BASE+path}"><link rel="alternate" hreflang="hi-IN" href="{BASE}/hi{path}"><link rel="alternate" hreflang="x-default" href="{BASE+path}"><meta property="og:type" content="article"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{BASE+path}"><meta property="og:image" content="{BASE}/assets/coupon-world-og.svg"><meta name="twitter:card" content="summary"><meta name="twitter:title" content="{esc(title)}"><link rel="stylesheet" href="/assets/phone-guides.css?v=20261104"><link rel="stylesheet" href="/assets/page-feedback.css?v=20261112"><script async src="https://www.googletagmanager.com/gtag/js?id=G-921WL91ZGW"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-921WL91ZGW");</script><script defer src="/assets/discovery-analytics.js?v=20261104"></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')}</script></head><body><a class="skip" href="#content">Skip to content</a><header><nav aria-label="Main navigation"><a class="brand" href="/">CW <span>Coupon World<small>Find your next phone</small></span></a><a href="{HUB}">Phone guides</a><a href="/hi{path}" lang="hi">हिंदी</a><a href="/#mobileResearchSearch">Find a phone ↗</a></nav></header><main id="content">{content}{feedback_markup("buying_guide")}</main><script defer src="/assets/page-feedback.js?v=20261112"></script><footer><a href="{HUB}">All phone buying guides</a> · <a href="/guides/smartphone-buying-guide/">Standard Buying Guide</a><p>As an Amazon Associate I earn from qualifying purchases. Retailer search links do not confirm a current price, stock or delivery. We may earn commission from qualifying purchases through tagged Amazon links.</p></footer></body></html>'''
    def cards(items):
        return '<div class="guide-grid">'+''.join(f'<a class="guide-card" href="/seo/{p["slug"]}.html"><h3>{esc(p["title"])}</h3><p>{esc(p["intro"])}</p><span>Read guide →</span></a>' for p in items)+'</div>'
    for i,p in enumerate(pages):
        path=f'/seo/{p["slug"]}.html'
        query='/?'+urlencode({'q':p['query']})+'#mobileResearchSearch'
        sections=''.join(f'<section id="section-{n}"><h2>{esc(s["heading"])}</h2><p>{esc(s["text"])}</p></section>' for n,s in enumerate(p['sections'],1))
        toc='<nav class="contents" aria-label="On this page">'+''.join(f'<a href="#section-{n}">{esc(s["heading"])}</a>' for n,s in enumerate(p['sections'],1))+'</nav>'
        amazon='https://www.amazon.in/s?'+urlencode({'k':p['query'],'tag':'guru07cc-21'})
        related=[pages[(i+j)%len(pages)] for j in (1,5,11)]
        evidence_links = ''
        if 'camera' in p['slug']:
            evidence_links = '<li><a href="https://www.phonearena.com/phones/benchmarks/camera" rel="noopener noreferrer" target="_blank">PhoneArena original camera tests and methodology</a></li>'
        elif any(term in p['slug'] for term in ('battery', 'gaming', 'charging')):
            ledger = json.loads((ROOT / 'data/mobile_independent_test_evidence.json').read_text(encoding="utf-8"))
            review = ledger['models'][1]['metrics'][0]['source_url']
            evidence_links = '<li><a href="'+esc(review)+'" rel="noopener noreferrer" target="_blank">Notebookcheck Galaxy A56 review — original lab test context</a></li>'
        content=f'''<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{HUB}">Phone guides</a> / Guide</nav><article><div class="eyebrow">THE PHONE EDIT / BUYING GUIDE</div><h1>{esc(p['title'])}</h1><p class="lead">{esc(p['intro'])}</p><p class="byline">By {esc(data['editor'])} · Updated <time datetime="{data['updated']}">{esc(readable_check_date(data['updated']))}</time></p><aside class="note"><strong>Research, with the limits visible.</strong><p>This is an editorial buying guide based on saved research, not a hands-on review or a live-offer list. Budget references are dated. No current price, stock or performance winner is certified here.</p></aside><section class="quick-answer" aria-label="Quick answer"><h2>{esc(p["reader_question"])}</h2><p>{esc(p["quick_answer"])}</p></section>{budget_band_preview(destination, p)}{decision_support(p)}{toc}{sections}{budget_examples(destination, p)}<section class="action"><h2>Turn the guide into a shortlist</h2><p>Open the existing research tool with “{esc(p['query'])}”. Add your budget, physical RAM, storage or excluded brand. Inspect each source and any missing information, then compare up to three matching phones. No condition is silently relaxed.</p><a class="button" href="{esc(query)}">Explore matching research ↗</a> <a class="button" href="/compare/">Compare exact variants ↗</a><p><a href="{esc(amazon)}" rel="sponsored nofollow noopener noreferrer" target="_blank">Search Amazon (affiliate link)</a> · Confirm the selected variant and current offer at the retailer.</p></section><section><h2>Sources and how to verify</h2><p>Follow the specification sources on each research card for the exact model. Independent measurements retain their original source, tested unit and conditions. A research checking date does not imply that a lab test or retailer price was measured that day.</p><ul><li><a href="/guides/smartphone-buying-guide/">Standard smartphone buying checklist</a></li><li><a href="/seo/phone-research-evidence-method.html">Coupon World evidence method and limitations</a></li><li><a href="/phones/">Curated phone specifications with original sources</a></li>{evidence_links}</ul></section></article><section class="related"><h2>Continue your research</h2>{cards(related)}</section>'''
        article={'@context':'https://schema.org','@graph':[{'@type':'Article','headline':p['title'],'description':p['intro'],'dateModified':data['updated'],'datePublished':data['updated'],'author':{'@type':'Organization','name':data['editor']},'publisher':{'@type':'Organization','name':'Coupon World'},'mainEntityOfPage':BASE+path},{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Home','item':BASE+'/'},{'@type':'ListItem','position':2,'name':'Phone guides','item':BASE+HUB},{'@type':'ListItem','position':3,'name':p['title'],'item':BASE+path}]}]}
        target=destination/path.lstrip('/');target.parent.mkdir(parents=True,exist_ok=True)
        sentences=[s.strip().rstrip('.')+'.' for s in p['intro'].split('. ') if s.strip()]
        description=sentences[0]
        for sentence in sentences[1:]:
            if len(description)>=110 or len(description)+1+len(sentence)>160: break
            description+=' '+sentence
        target.write_text(document(p['title'],description,path,content,article),encoding='utf-8')
    hub=destination/HUB.lstrip('/')
    hub.mkdir(parents=True,exist_ok=True)
    hub_updated = datetime.now().date().isoformat()
    budget_cards = budget_band_cards()
    priority_cards = ''.join([
        '<a class="guide-card priority-guide-card" href="/seo/camera-phone-buying-guide.html"><span class="guide-card-kicker">Camera</span><h3>Choose for photos and video</h3><p>Check camera hardware, stabilisation, low-light evidence and the exact India variant.</p><span>See camera guide →</span></a>',
        '<a class="guide-card priority-guide-card" href="/seo/battery-phone-buying-guide.html"><span class="guide-card-kicker">Battery</span><h3>Choose for long days</h3><p>Separate mAh capacity from tested runtime, charging speed and your own network use.</p><span>See battery guide →</span></a>',
        '<a class="guide-card priority-guide-card" href="/seo/gaming-phone-buying-guide.html"><span class="guide-card-kicker">Gaming</span><h3>Choose for games</h3><p>Start with the game, graphics setting, session length and heat—not only the chipset name.</p><span>See gaming guide →</span></a>',
        '<a class="guide-card priority-guide-card" href="/seo/phone-display-buying-guide.html"><span class="guide-card-kicker">Display</span><h3>Choose for reading and streaming</h3><p>Compare brightness, panel, size, refresh rate and viewing conditions together.</p><span>See display guide →</span></a>',
    ])
    content = f'''<section class="guide-hub-hero">
      <div class="eyebrow">COUPON WORLD / INDIA PHONE BUYING LAB</div>
      <h1>Phone buying guides for every budget in India</h1>
      <p class="lead">Tell us your budget and the one thing you care about most—camera, battery, gaming, display or software support. These guides turn that starting point into a clear shortlist without pretending that one specification proves the whole phone.</p>
      <div class="hub-hero-actions"><a class="button" href="/phones/">Browse source-linked phone specifications ↗</a><a class="button button-secondary" href="/#mobileResearchSearch">Search the research catalogue ↗</a></div>
      <p class="byline">20 practical guides · source-linked research · last editorial update <time datetime="{hub_updated}">{esc(readable_check_date(hub_updated))}</time></p>
    </section>
    <section class="quick-answer hub-answer" aria-labelledby="hub-answer-title">
      <h2 id="hub-answer-title">The short answer: choose in this order</h2>
      <ol class="decision-steps">
        <li><strong>Set a strict budget.</strong><span>Include the exact RAM/storage variant and any charger or case you still need.</span></li>
        <li><strong>Pick one main priority.</strong><span>A camera-first shortlist is different from a gaming-first or battery-first shortlist.</span></li>
        <li><strong>Check the evidence.</strong><span>Manufacturer specs, independent tests and retailer observations answer different questions.</span></li>
        <li><strong>Verify before payment.</strong><span>Recheck today’s price, seller, warranty, delivery PIN and exact configuration.</span></li>
      </ol>
    </section>
    <section aria-labelledby="budget-ladder-title"><h2 id="budget-ladder-title">Start with your budget</h2><p class="section-intro">Pick your range to open matching phone variants first. The lower limit is included; the upper limit is excluded. Verify today’s listing separately.</p><div class="guide-grid budget-guide-grid">{budget_cards}</div></section>
    <section aria-labelledby="priority-title"><h2 id="priority-title">Then choose what matters most</h2><p class="section-intro">The right shortlist depends on how you use the phone, not on a universal “best” badge.</p><div class="guide-grid priority-guide-grid">{priority_cards}</div></section>
    <section class="hub-checklist" aria-labelledby="checklist-title"><h2 id="checklist-title">A 60-second check before you compare</h2><div class="checklist-grid"><div><h3>Identity</h3><p>Model name, India region, physical RAM, storage and 4G/5G variant must match.</p></div><div><h3>Experience</h3><p>Look at screen readability, camera tests, gaming heat and battery workload—not just headline numbers.</p></div><div><h3>Ownership</h3><p>Check update commitment, warranty, service availability, charger in the box and repair support.</p></div><div><h3>Offer</h3><p>Match seller, colour, storage, exchange or bank conditions and delivery PIN before checkout.</p></div></div></section>
    <section class="hub-howto" aria-labelledby="howto-title"><h2 id="howto-title">How to use Coupon World</h2><div class="howto-row"><div><span>01</span><h3>Read the guide</h3><p>Use the plain-language answer to decide which evidence you need.</p></div><div><span>02</span><h3>Open matching models</h3><p>Follow the source links and keep exact variants visible.</p></div><div><span>03</span><h3>Compare, then verify</h3><p>Use retailer pages only for the final price, stock and delivery check.</p></div></div></section>
    <section class="hub-faq" aria-labelledby="hub-faq-title"><h2 id="hub-faq-title">Common phone-buying questions</h2>
      <details><summary>Is a bigger battery always better?</summary><p>No. Capacity is one specification. Runtime also depends on display brightness, refresh rate, network, software and workload.</p></details>
      <details><summary>Is more RAM always faster?</summary><p>Not by itself. Compare physical RAM, chipset, storage speed, software behaviour and the exact variant.</p></details>
      <details><summary>Does 5G guarantee faster internet?</summary><p>No. It confirms a capability category. Coverage, operator bands, plan, signal and congestion still matter.</p></details>
      <details><summary>How long will a phone receive updates?</summary><p>Check the manufacturer’s India commitment for the exact model. Android notes that update timing varies by device, manufacturer and carrier.</p></details>
    </section>
    <section class="hub-method" aria-labelledby="method-title"><h2 id="method-title">What our evidence labels mean</h2><p><strong>Manufacturer specification</strong> describes what the brand says the device has. <strong>Independent test</strong> describes a measured unit under stated conditions. <strong>Retailer observation</strong> records a dated listing and is not a guarantee of today’s price or stock.</p><p>We keep unknowns visible, avoid unsupported winners and link to the source behind a claim. For update guidance, see <a href="https://support.google.com/android/answer/7680439?hl=en" rel="noopener noreferrer" target="_blank">Google Android Help</a>; for a practical lifestyle-led buying flow, see <a href="https://www.samsung.com/in/smartphones/buying-guide/" rel="noopener noreferrer" target="_blank">Samsung India’s buying guide</a>.</p></section>
    <p class="hub-note">Prepared with AI assistance against saved research. No hands-on testing is claimed. Dates and retailer observations should be rechecked before purchase.</p>
    <section><h2>Explore all 20 guides</h2>'''
    for title,items in [('Budget guides',pages[:5]),('Priority guides',pages[5:11]),('Specification and decision guides',pages[11:])]:
        content+=f'<h3 class="guide-group-title">{title}</h3>{cards(items)}'
    content+='</section>'
    hub_schema={'@context':'https://schema.org','@graph':[
        {'@type':'CollectionPage','name':'Smartphone Budget and Buying Guides in India','url':BASE+HUB,'description':'Source-linked phone buying guides for Indian budgets, camera, battery, gaming, display, software and exact-variant comparisons.','dateModified':hub_updated,'mainEntity':{'@type':'ItemList','numberOfItems':len(pages),'itemListElement':[{'@type':'ListItem','position':i+1,'name':p['title'],'url':BASE+'/seo/'+p['slug']+'.html'} for i,p in enumerate(pages)]}},
        {'@type':'FAQPage','mainEntity':[{'@type':'Question','name':'Is a bigger battery always better?','acceptedAnswer':{'@type':'Answer','text':'No. Capacity is one specification; runtime also depends on display, network, software and workload.'}},{'@type':'Question','name':'Is more RAM always faster?','acceptedAnswer':{'@type':'Answer','text':'Not by itself. Compare physical RAM, chipset, storage speed, software and exact variant.'}},{'@type':'Question','name':'Does 5G guarantee faster internet?','acceptedAnswer':{'@type':'Answer','text':'No. Coverage, operator bands, plan, signal and congestion still matter.'}},{'@type':'Question','name':'How long will a phone receive updates?','acceptedAnswer':{'@type':'Answer','text':'Check the manufacturer commitment for the exact model; update timing varies by device, manufacturer and carrier.'}}]}
    ]}
    (hub/'index.html').write_text(document('Phone Buying Guides India: Budget, Camera & Battery','Choose an India phone by budget and priority with source-linked guides for camera, battery, gaming, display, software and exact variants.',HUB,content,hub_schema),encoding='utf-8')

    sitemap=destination/'sitemap.xml'
    ns='http://www.sitemaps.org/schemas/sitemap/0.9';ET.register_namespace('',ns)
    tree=ET.parse(sitemap);root=tree.getroot();existing={x.text for x in root.findall(f'{{{ns}}}url/{{{ns}}}loc')}
    for path in [HUB]+[f'/seo/{p["slug"]}.html' for p in pages]:
        if BASE+path in existing:continue
        node=ET.SubElement(root,f'{{{ns}}}url');ET.SubElement(node,f'{{{ns}}}loc').text=BASE+path;ET.SubElement(node,f'{{{ns}}}lastmod').text=data['updated']
    tree.write(sitemap,encoding='utf-8',xml_declaration=True)


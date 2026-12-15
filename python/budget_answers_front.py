"""Publish answers from the same pre-existing browser evidence-ordering path."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from html import escape
import json
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import quote, urlsplit

from python.phone_research_pages import clean_title

ROOT = Path(__file__).resolve().parents[1]
HUB = "/guides/phone-budget-guides/"
BANDS = ((10000, 15000), (15000, 20000), (20000, 25000),
         (25000, 30000), (30000, 35000), (10000, 20000))
PRIMARY_ROUTES = {
    (10000, 15000): ("phones/under-15000/index.html", "hi/seo/phones-under-15000.html"),
    (15000, 20000): ("hi/seo/phones-under-20000.html",),
    (20000, 25000): ("phones/under-25000/index.html",),
    (25000, 30000): ("seo/phones-under-30000.html",),
}
# Do not replace a specialist search answer with generic, differently
# configured phones just because they have the same cap.
SPECIALTY_ROUTES = {
    "seo/phones-under-15000.html": ((10000, 15000),
        "top 3 phones from 10000 to below 15000 8gb ram 128gb storage 6000 mah",
        "8 GB RAM · 128 GB storage · at least 6,000 mAh"),
    "seo/phones-under-20000.html": ((15000, 20000),
        "top 3 5g phones from 15000 to below 20000", "5G required"),
}
BUDGET_ENTRY = """<style>
body[data-cw-theme] .cw-rank-original-hero h1{color:#fff}
.cw-rank-answer{border:1px solid #cfdfe8;background:#f1f8f7;border-radius:14px;padding:clamp(12px,2vw,22px);margin:1rem 0;scroll-margin-top:5.5rem;color:#17324a}
.cw-rank-answer h2,.cw-rank-answer h3{line-height:1.24;margin:.15rem 0 .45rem}
.cw-rank-answer p{margin:.32rem 0;line-height:1.4}
.cw-rank-answer .cw-rank-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.55rem;list-style:none;margin:.55rem 0;padding:0}
.cw-rank-answer .cw-rank-grid li{min-width:0;overflow-wrap:anywhere;color:#17324a;background:white;border:1px solid #d7e1e8;border-radius:12px;padding:.7rem}
.cw-rank-answer .cw-rank-grid p{font-size:.9rem}
.cw-rank-answer .cw-rank-grid h3,.cw-rank-answer .cw-rank-grid h4{font-size:1rem;margin:.12rem 0;font-weight:800}
.cw-rank-answer .cw-rank-formula{margin:.65rem 0}
.cw-rank-answer summary{cursor:pointer;font-weight:750}
.cw-rank-nav{display:flex;flex-wrap:wrap;gap:.25rem .85rem}
.cw-rank-nav a{display:inline-block;padding-block:.18rem}
.cw-rank-bands>.cw-rank-answer{display:none}
.cw-rank-bands>.cw-rank-answer:first-child,.cw-rank-bands>.cw-rank-answer:target{display:block}
.cw-rank-bands:has(>.cw-rank-answer:target)>.cw-rank-answer:not(:target){display:none}
@media(max-width:760px){.cw-rank-answer .cw-rank-grid{grid-template-columns:1fr}}
</style>"""


def h(x): return escape(str(x), quote=True)


def q(lo, hi):
    return f"top 3 phones from {lo} to below {hi}"


def fragment(lo, hi):
    return f"top-{lo // 1000}-{hi // 1000}"


def band_label(lo, hi, hindi=False):
    if hindi:
        return f"₹{lo:,} से ₹{hi:,} से कम"
    return f"₹{lo:,} to under ₹{hi:,}"


def search_link(query):
    return "/#mobileResearchSearch?q=" + quote(query, safe="")


def valid_link(url):
    try:
        value = urlsplit(str(url))
        return value.scheme == "https" and bool(value.hostname) and not value.username and not value.password
    except ValueError:
        return False


HINDI_FACT_LABELS = {"Battery capacity": "बैटरी", "Display technology": "डिस्प्ले", "Chipset": "चिपसेट",
                     "Main camera": "मुख्य कैमरा", "Refresh rate": "रिफ्रेश रेट", "Wired charging": "चार्जिंग"}


def summary(lo, hi, picks, asof, hindi=False, nested=False, *, intent="", query=""):
    label = band_label(lo, hi, hindi)
    name = ("दस्तावेज़ों के आधार पर पहले विकल्प" if hindi else "Research shortlist") + " · " + label
    heading, card_heading = ("h3", "h4") if nested else ("h2", "h3")
    cards = []
    for pick in picks:
        rank, price = pick["rank"], pick["price"]
        if not lo <= price < hi:
            raise ValueError("The existing ranker returned a price outside its requested band")
        spec_items = []
        for fact in pick["facts"]:
            label = HINDI_FACT_LABELS.get(fact["label"], fact["label"]) if hindi else fact["label"]
            spec = h(f'{label}: {fact["value"]}')
            if valid_link(fact["source"]):
                spec = f'<a href="{h(fact["source"])}">{spec}</a>'
            spec_items.append(spec)
        specs = " · ".join(spec_items)
        amount = f'₹{price:,}'
        if valid_link(pick.get("referenceUrl")):
            amount = f'<a href="{h(pick["referenceUrl"])}">{amount}</a>'
        if hindi:
            reason = f'{pick["order"]["total"]} स्पेसिफिकेशन के स्रोत उपलब्ध।'
            observed = f'{amount} दर्ज मूल्य · {h(pick["checked"])}'
        else:
            reason = f'{pick["order"]["total"]} source-linked specs in the record.'
            observed = f'{amount} saved reference · {h(pick["checked"])}'
        if sum(other["order"] == pick["order"] for other in picks) > 1:
            reason += (" प्रमाण बराबर होने पर नाम का क्रम।" if hindi else " Equal coverage is ordered by model name.")
        if pick.get("expires"):
            observed += f' · {"मान्य सीमा" if hindi else "Eligibility expires"} {h(pick["expires"])} IST'
        cards.append(f'<li data-rank="{rank}" data-reference-price="{price:g}" data-model-key="{h(pick["model_key"])}">'
                     f'<{card_heading}>#{rank} {h(clean_title(pick["name"]))}</{card_heading}>'
                     f'<p><strong>{pick["ram"]} GB RAM / {pick["storage"]} GB</strong> · {observed}</p>'
                     f'<p><strong>{"यह क्रम क्यों" if hindi else "Why here"}:</strong> {h(reason)}</p>'
                     + (f'<p>{specs}</p>' if specs else '') + '</li>')
    pre = ((intent + ". ") if intent else "") + ("यह तारीख़ वाले रिकॉर्ड की सूची है, आज का स्टॉक या प्रदर्शन रैंकिंग नहीं।"
           if hindi else "Ordered by documented evidence, not tested performance. Current price and stock are unverified.")
    pre += (f' सूची की तारीख़: {asof} IST · 3 में से {len(picks)} विकल्प।' if hindi
            else f' List as of {asof} IST · {len(picks)} of 3 picks.')
    content = ('<ol class="cw-rank-grid">' + ''.join(cards) + '</ol>') if cards else (
        '<p>' + ("इस दायरे में सटीक भारत वेरिएंट का पर्याप्त तारीख़ वाला मूल्य प्रमाण नहीं मिला।"
                if hindi else "No exact India variant passed every requirement and the saved-price gate. This does not mean no phone is sold in this range. Try the next budget up or the phone search below.") + '</p>')
    formula = ("सूची में सिर्फ़ वे फोन हैं जिनका सटीक भारत RAM/स्टोरेज वेरिएंट और इस बजट के अंदर तारीख़ वाला मूल्य दर्ज है। फिर क्रम: खोजे गए मॉडल से सटीक मिलान, माँगे गए फीचर के ज़्यादा स्रोत वाले स्पेक्स, कुल ज़्यादा स्रोत वाले स्पेक्स, और बराबरी पर मॉडल का नाम। कीमत से सिर्फ़ तय होता है कि फोन सूची में आए या नहीं, क्रम नहीं।"
               if hindi else "Only phones with an exact India RAM/storage version and a dated price inside this range are listed. They are then ordered by: an exact match to the model searched, more source-linked specs for the feature asked about, more source-linked specs overall, and model name if still tied. Price decides who is listed, not the order.")
    return (f'<section class="cw-rank-answer" id="{fragment(lo,hi)}" aria-labelledby="{fragment(lo,hi)}-title">'
            f'<{heading} id="{fragment(lo,hi)}-title">{h(name)}</{heading}><p>{h(pre)}</p>{content}'
            f'<details class="cw-rank-formula"><summary>{"क्रम कैसे तय हुआ" if hindi else "How this order was decided"}</summary><p>{h(formula)}</p></details>'
            f'<p><a href="{h(search_link(query or q(lo,hi)))}">{"नए दस्तावेज़ित विकल्प और तुलना" if hindi else "Compare these picks and check retailer options"} →</a></p></section>')


def archive_copy(answer, hindi=False):
    """₹25k hub only: show the older saved-price shortlist as dated records.

    The four reviewed picks above are the buying guidance, so this archive drops
    the #rank labels and the shopping link. Picks, prices, dates and sources stay.
    """
    out = re.sub(r'<p><a href="/#mobileResearchSearch\?q=[^"]*">[^<]*</a></p>(?=</section>)', '', answer, count=1)
    out = re.sub(r'(<h[34]>)#\d+ ', r'\1', out)
    out = re.sub(r' data-rank="\d+"', '', out)
    out = out.replace('<ol class="cw-rank-grid">', '<ul class="cw-rank-grid">', 1).replace('</ol>', '</ul>', 1)
    if hindi:
        out = re.sub(r'(<h[23] id="[^"]+-title">)[^<]*·', r'\1पुराने दर्ज मूल्य ·', out, count=1)
        out = re.sub(r'(</h[23]><p>)[^<]*(</p>)',
                     r'\1पुरानी सूची: हर फोन के आगे लिखी तारीख़ पर दर्ज मूल्य। यह रैंकिंग या ख़रीद की सलाह नहीं है; आज का मूल्य और स्टॉक जाँचा नहीं गया। मौजूदा विकल्पों के लिए ऊपर की तुलना देखें।\2', out, count=1)
        out = out.replace('<strong>यह क्रम क्यों:</strong>', '<strong>स्रोत:</strong>')
        out = out.replace('<summary>क्रम कैसे तय हुआ</summary>', '<summary>ये रिकॉर्ड कैसे चुने गए</summary>', 1)
    else:
        out = re.sub(r'(<h[23] id="[^"]+-title">)[^<]*·', r'\1Earlier saved-price records ·', out, count=1)
        out = re.sub(r'(</h[23]><p>)[^<]*(</p>)',
                     r'\1Archive: prices saved on the date shown beside each phone. This is not a ranking or buying advice; current price and stock are unverified. For current picks, use the comparison above.\2', out, count=1)
        out = out.replace('<strong>Why here:</strong>', '<strong>Sources:</strong>')
        out = out.replace('<summary>How this order was decided</summary>', '<summary>How these records were selected</summary>', 1)
    if '#mobileResearchSearch' in out or re.search(r'<h[34]>#\d', out):
        raise RuntimeError("₹25k archive copy still carries a rank or shopping link")
    return out


def insert_first_answer(markup, answer):
    # Put the answer before explanatory copy, not in a JS-only area.
    # This guide already starts with reviewed buyer choices. Keep the legacy
    # evidence-count ranking accessible as methodology, not as top buying advice.
    if 'id="u15-buyer-guide"' in markup:
        return markup.replace('<h2 id="u15-catalogue">', '<details class="cw-u15-research-order">'
                              '<summary>See the evidence-ordered research shortlist</summary>'
                              + answer + '</details><h2 id="u15-catalogue">', 1)
    if 'id="u25-buyer-guide"' in markup:
        label = ("पुरानी कीमतों पर आधारित रिसर्च देखें" if '<html lang="hi-IN"' in markup
                 else "See the earlier saved-price research")
        heading = re.search(r'<h2 id="u25-check">', markup)
        if not heading:
            raise RuntimeError("No buyer checklist on the ₹25,000 budget guide")
        archive = archive_copy(answer, '<html lang="hi-IN"' in markup)
        section = '<details class="cw-u25-research-order"><summary>' + label + '</summary>' + archive + '</details>'
        return markup[:heading.start()] + section + markup[heading.start():]
    where = re.search(r"</h1\s*>", markup, re.I)
    if not where:
        raise RuntimeError("No heading for budget answer")
    return markup[:where.end()] + answer + markup[where.end():]


def publish(destination: Path):
    queries = [q(*band) for band in BANDS] + [row[1] for row in SPECIALTY_ROUTES.values()]
    node = shutil.which("node") or shutil.which("nodejs")
    if not node:
        raise RuntimeError("Node is needed to render the existing budget shortlist engine")
    proc = subprocess.run([node, str(ROOT / "scripts/render_budget_answer_snapshot.cjs"),
                           str(destination), json.dumps(queries)], capture_output=True,
                          text=True, encoding="utf-8", timeout=20)
    if proc.returncode:
        raise RuntimeError(f"Budget shortlist build failed: {proc.stderr[:1000]}")
    snapshots = json.loads(proc.stdout)
    asof = datetime.now(timezone(timedelta(hours=5, minutes=30))).date().isoformat()
    def decorate(page, transform):
        original = page.read_text(encoding="utf-8")
        result = transform(original).replace("</head>", BUDGET_ENTRY + "</head>", 1)
        page.write_text(result, encoding="utf-8")
    for prefix in ("", "hi/"):
        hi = bool(prefix)
        hub = destination / prefix / "guides/phone-budget-guides/index.html"
        def nav_label(band):
            if band == (10000, 20000):
                return "पूरा ₹10,000–₹20,000" if hi else "Whole ₹10,000–₹20,000 range"
            return band_label(*band, hi)
        nav = "".join(f'<a href="#{fragment(*band)}">{h(nav_label(band))}</a>' for band in BANDS)
        groups = "".join(summary(*band, snapshots[q(*band)], asof, hi, nested=True) for band in BANDS)
        title = "बजट के सीधे जवाब" if hi else "Top 3 to research in each budget"
        block = (f'<section id="budget-answers" aria-labelledby="budget-answers-title"><h2 id="budget-answers-title">{title}</h2>'
                 f'<nav class="cw-rank-nav" aria-label="{title}">{nav}</nav><div class="cw-rank-bands">{groups}</div></section>')
        if hi:
            decorate(hub, lambda src: src.replace("<h2>सभी 20 गाइड</h2>", block + "<h2>सभी 20 गाइड</h2>", 1))
        else:
            decorate(hub, lambda src: src.replace('<section aria-labelledby="priority-title">', block + '<section aria-labelledby="priority-title">', 1))
    for band, routes in PRIMARY_ROUTES.items():
        for route in routes:
            for localized in (route,) if route.startswith("hi/") else (route, "hi/" + route):
                path = destination / localized
                if path.is_file():
                    decorate(path, lambda src: insert_first_answer(src, summary(*band, snapshots[q(*band)], asof, localized.startswith("hi/"))))
    def specialize(src, answer):
        src = src.replace('<article class="hero">', '<article class="hero cw-rank-original-hero">', 1)
        src = re.sub(r'(<p class="crumb"><a href="/">Home</a>).*?</p>',
                     r'\1 › <a href="/guides/phone-budget-guides/">Phone guides</a></p>', src, count=1)
        if '</article>' not in src or 'cw-rank-original-hero' not in src:
            raise RuntimeError("Specialty guide layout changed")
        return insert_first_answer(src, answer)
    for route, (band, query, intent) in SPECIALTY_ROUTES.items():
        answer = summary(*band, snapshots[query], asof, intent=intent, query=query)
        decorate(destination / route, lambda src: specialize(src, answer))
    return {f"{lo}-{hi}": len(snapshots[q(lo,hi)]) for lo,hi in BANDS}

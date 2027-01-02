"""Display-only source and dated retailer checks for the existing ₹30k 5G answer."""
from decimal import Decimal
from html import escape as esc
import re
from urllib.parse import urlsplit

from python.answer_editorial import METRICS, fmt, metric_value

FLIPKART = "https://www.flipkart.com/"
F70E = "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70e-5g-spotlight-blue-128gb-sm-e076bdbbins/"
F70PRO = "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70-pro-5g-alpha-black-128gb-sm-e476bzkbins/"
F16 = "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f16-5g-green-128gb-sm-e166pzghins/"
M17E = "https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m17e-5g-blitz-blue-128gb-sm-m076blbbins/"
RENO12_LAUNCH = "https://www.oppo.com/in/newsroom/press/oppo-india-launches-reno12-5g-series/"
F70E_LAUNCH = "https://news.samsung.com/in/samsung-india-unveils-galaxy-f70e-5g-with-showstopper-camera-ultra-smooth-display-premium-leather-finish"

# The selected retailer listing body (not the URL slug) matched each variant.
# All prices are base listing observations before the displayed protection fee.
OBSERVED = {
    "poco|x7 pro": (23999, 8, 256, "Obsidian Black", "poco-x7-pro-5g-obsidian-black-256-gb/p/itm83a82908d7dbb?pid=MOBH7YZ9PPS9ZCNF"),
    "realme|p3": (16999, 8, 128, "Space Silver", "realme-p3-5g-space-silver-128-gb/p/itm69060f73d27e8"),
    "realme|narzo 100x 5g midnight": (23290, 6, 128, "Flash Orange", "realme-100x-5g-midnight-black-128-gb/p/itmefbadbb2007d5"),
    "samsung|galaxy f16 5g": (15499, 8, 128, "Glam Green", "samsung-galaxy-f16-5g-glam-green-128-gb/p/itm05d1354ab28a9"),
    "samsung|galaxy f70e 5g": (18999, 6, 128, "Spotlight Blue", "samsung-galaxy-f70e-5g-spotlight-blue-128-gb/p/itm61c2a75f6c91f"),
    "samsung|galaxy m17e 5g": (19900, 6, 128, "Blitz Blue", "samsung-galaxy-m17e-5g-blitz-blue-128-gb/p/itm94d52438549d6"),
    "samsung|galaxy m47 5g": (27699, 6, 128, "Rogue Red", "samsung-m47-5g-rogue-red-128-gb/p/itmab3bf5b70cbf3"),
    "samsung|galaxy f70 pro 5g": (37999, 6, 128, "Alpha Black", "samsung-galaxy-f70-pro-5g-alpha-black-128-gb/p/itm37bbb9ed78024"),
}


def newest(key):
    """(price, RAM, storage, colour, link, YYYY-MM-DD): the 13 Dec row unless a later check is on file."""
    from python.phone_public_price_checks import CATALOGUE_CHECKS, checked_on
    from python.under_30k_picks import checked
    price, ram, storage, colour, path = OBSERVED[key]
    found = [(price, ram, storage, colour, FLIPKART + path, "2026-12-13")]
    if later := checked(key):
        found.append((*later[:4], later[6], later[4]))
    if key in CATALOGUE_CHECKS:
        price, ram, storage, colour, pid = CATALOGUE_CHECKS[key]
        found.append((price, ram, storage, colour, f"https://www.flipkart.com/-/p/-?pid={pid}", checked_on(key)))
    return max(found, key=lambda row: row[5])


def seen_day(value, hi=False):
    year, month, day = value.split("-")
    en = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
    hindi = ("जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर")
    return f"{int(day)} {(hindi if hi else en)[int(month) - 1]} {year}"


MAKER_EXACT = {
    "samsung|galaxy f16 5g": F16,
    "samsung|galaxy f70e 5g": F70E,
    "samsung|galaxy f70 pro 5g": F70PRO,
    "samsung|galaxy m17e 5g": M17E,
}
VERIFIED_CELLS = {
    ("samsung|galaxy f70e 5g", "security"): (6, F70E_LAUNCH),
    ("samsung|galaxy f70e 5g", "charging"): (25, F70E_LAUNCH),
    ("samsung|galaxy f70e 5g", "battery"): (6000, F70E),
    ("samsung|galaxy f70e 5g", "panel"): ("PLS LCD", F70E),
    # OPPO India launch release spec table: "3 years of OS updates and 4 years of security updates".
    ("oppo|reno12", "security"): (4, RENO12_LAUNCH),
    ("nothing|phone 3a", "chip"): ("Qualcomm Snapdragon 7s Gen 3", "https://nothing.community/en/d/27793-phone-3a-and-3a-pro-are-here"),
}


def link(url, label, retail=False):
    rel = ' rel="sponsored nofollow noreferrer"' if retail else ""
    return f'<a href="{esc(url, quote=True)}"{rel}>{esc(label)}</a>'


def hindi_buyer_picks(model_urls=None):
    """Compare the exact dated candidates without claiming measured performance."""
    picks = (
        ("realme|narzo 100x 5g midnight", "realme NARZO 100x 5G",
         "https://www.realme.com/in/realme-narzo-100x-5g/specs",
         "8,000 mAh की बैटरी क्षमता। समझौता: HD+ LCD स्क्रीन और लगभग 224 ग्राम वज़न।"),
        ("poco|x7 pro", "POCO X7 Pro 5G", "/hi/phones/poco-x7-pro/",
         "ज़्यादा बारीक 1.5K AMOLED स्क्रीन, Dimensity 8400-Ultra और 90 W तक वायर्ड चार्जिंग।"),
    )
    cards = []
    for key, model, specs, tradeoff in picks:
        price, ram, storage, colour, url, _ = newest(key)
        specs = (model_urls or {}).get(key, specs)
        cards.append(f'<article><h3>{link(specs, model)}</h3><p><strong>₹{price:,}</strong> · '
                     f'{ram}/{storage} GB · {esc(colour)}</p><p>{esc(tradeoff)}</p>'
                     + ("" if model_urls else f'<p>{link(url, model + " Flipkart पर देखें", retail=True)}</p>')
                     + "</article>")
    difference = newest(picks[1][0])[0] - newest(picks[0][0])[0]
    day = seen_day(min(newest(key)[5] for key, *_ in picks), True)
    return ('<section class="buyer-decision-rail" style="display:block" aria-label="₹20,000 से ₹30,000 के बीच के विकल्प">'
            f'<h2>इन दो फ़ोनों के दाम में ₹{difference:,} का फ़र्क है</h2>'
            f'<p>{day} को दर्ज Flipkart दाम, अलग शुल्क और डिलीवरी से पहले। '
            'दोनों के exact RAM और स्टोरेज variants अलग हैं—एक की कीमत दूसरे पर लागू न करें। बैटरी क्षमता और चार्जिंग वॉट निर्माता के आँकड़े हैं, हमारे टेस्ट नहीं।</p>'
            + '<div class="amoled-decisions">' + "".join(cards) + '</div>'
            + '<p><strong>कम खर्च करना है?</strong> '
              + link((model_urls or {}).get("realme|p3", "https://www.realme.com/in/realme-p3-5g/specs"), "realme P3 5G") + " "
              '8/128 GB Space Silver उसी जाँच में ₹16,999 पर दिखा। '
              '<a href="#answer-compare">पूरी तुलना देखें</a> या '
              '<a href="/hi/seo/phones-under-20000.html">₹20,000 से कम के फ़ोन देखें</a>।</p></section>')


# Quality-only ratings for the rechecked in-budget variants. Prices are used
# only as the eligibility filter; they never change a quality score.
QUALITY_SCORES = {
    "samsung|galaxy f16 5g": {
        "total": 6.10, "confidence": "Medium",
        "breakdown": "1.10/2.00 · 0.95/1.50 · 0.70/1.50 · 0.78/1.25 · 1.20/1.25 · 0.42/0.75 · 0.48/0.75 · 0.25/0.50 · 0.22/0.50",
        "strength": "AMOLED display और Samsung की 6 साल security-update policy verified.",
        "tradeoff": "Dimensity 6300, 25 W charging और camera hardware में premium evidence सीमित.",
    },
    "realme|p3": {
        "total": 7.05, "confidence": "Medium",
        "breakdown": "1.38/2.00 · 1.18/1.50 · 0.78/1.50 · 0.98/1.25 · 0.72/1.25 · 0.46/0.75 · 0.48/0.75 · 0.34/0.50 · 0.73/0.50",
        "strength": "Snapdragon 6 Gen 4 5G, AMOLED, 6000 mAh और 45 W charging verified.",
        "tradeoff": "Update policy और camera/connectivity details की पुष्टि सीमित.",
    },
    "samsung|galaxy f70e 5g": {
        "total": 5.55, "confidence": "Medium",
        "breakdown": "1.05/2.00 · 0.78/1.50 · 0.68/1.50 · 0.80/1.25 · 1.20/1.25 · 0.45/0.75 · 0.48/0.75 · 0.25/0.50 · 0.26/0.50",
        "strength": "6000 mAh battery और 6 साल security support verified.",
        "tradeoff": "LCD panel, Dimensity 6300 और 25 W charging इसे display/performance में सीमित करते हैं.",
    },
    "samsung|galaxy m17e 5g": {
        "total": 5.30, "confidence": "Low",
        "breakdown": "1.05/2.00 · 0.75/1.50 · 0.65/1.50 · 0.58/1.25 · 1.20/1.25 · 0.43/0.75 · 0.40/0.75 · 0.24/0.50 · 0.20/0.50",
        "strength": "6000 mAh और 6 साल security policy verified.",
        "tradeoff": "Charging, camera और connectivity के कुछ exact facts उपलब्ध नहीं.",
    },
    "realme|narzo 100x 5g midnight": {
        "total": 6.05, "confidence": "Medium",
        "breakdown": "1.02/2.00 · 0.76/1.50 · 0.60/1.50 · 1.05/1.25 · 0.58/1.25 · 0.38/0.75 · 0.42/0.75 · 0.20/0.50 · 0.24/0.50",
        "strength": "8000 mAh और 45 W charging verified; battery-capacity priority के लिए मजबूत.",
        "tradeoff": "HD+ LCD, लगभग 224 g weight और Dimensity 6300 performance limits.",
    },
    "poco|x7 pro": {
        "total": 8.15, "confidence": "Medium",
        "breakdown": "1.85/2.00 · 1.38/1.50 · 1.08/1.50 · 1.12/1.25 · 0.62/1.25 · 0.55/0.75 · 0.48/0.75 · 0.38/0.50 · 0.69/0.50",
        "strength": "Dimensity 8400-Ultra, 1.5K AMOLED, 90 W charging और 8/256 GB verified.",
        "tradeoff": "Software-update policy, India-band detail और hands-on camera/battery evidence पूरी तरह स्पष्ट नहीं.",
    },
    "samsung|galaxy m47 5g": {
        "total": 7.15, "confidence": "Medium",
        "breakdown": "1.35/2.00 · 1.15/1.50 · 0.72/1.50 · 1.00/1.25 · 1.20/1.25 · 0.45/0.75 · 0.50/0.75 · 0.30/0.50 · 0.48/0.50",
        "strength": "AMOLED, Snapdragon 6 Gen 3, 6000 mAh, 45 W और 6 साल support verified.",
        "tradeoff": "6/128 GB configuration और camera/test evidence POCO से कम विस्तृत.",
    },
}

def quality_ranking(rows, hi, *, name_for, phone_url):
    """Render the Coupon World 10-point quality ranking for exact variants."""
    if hi:
        return hindi_quality_ranking(rows, name_for=name_for, phone_url=phone_url)
    eligible = [c for c in rows
                if c.get("model_key") in QUALITY_SCORES
                and OBSERVED.get(c.get("model_key"), (999999,))[0] < 30000]
    eligible.sort(key=lambda c: QUALITY_SCORES[c["model_key"]]["total"], reverse=True)
    if not eligible:
        return ""
    if hi:
        heading = "Coupon World quality ranking: 10 में"
        intro = ("यह quality-first ranking है। कीमत केवल ₹30,000 eligibility filter है; "
                 "price, discount, brand popularity और affiliate benefit rating में शामिल नहीं हैं। "
                 "जहाँ evidence अधूरा है, confidence अलग दिखाया गया है।")
        headers = ["Rank", "फोन और exact variant", "Coupon World rating", "Score breakdown", "Verified strength", "Trade-off", "दर्ज कीमत"]
    else:
        heading = "Coupon World quality ranking: out of 10"
        intro = ("This is a quality-first ranking. Price is only the ₹30,000 eligibility filter; "
                 "price, discount, brand popularity and affiliate benefit do not affect the rating. "
                 "Incomplete evidence is shown through a separate confidence field.")
        headers = ["Rank", "Phone and exact variant", "Coupon World rating", "Score breakdown", "Verified strength", "Trade-off", "Listed price"]
    th = "".join(f"<th scope='col'>{esc(x)}</th>" for x in headers)
    trs = []
    for rank, card in enumerate(eligible, 1):
        key = card["model_key"]
        score = QUALITY_SCORES[key]
        price, ram, storage, colour, url, _ = newest(key)
        product = link(phone_url(card), name_for(card)) if phone_url(card) else esc(name_for(card))
        product += f"<br><small>{ram}/{storage} GB · {esc(colour)}</small>"
        price_link = link(url, f"₹{price:,} · Flipkart", retail=True)
        rating = f"{score['total']:.2f}/10<br><small>confidence: {esc(score['confidence'])}</small>"
        row = [str(rank), product, rating, esc(score["breakdown"]), esc(score["strength"]), esc(score["tradeoff"]), price_link]
        trs.append("<tr>" + "".join(f"<td>{x}</td>" for x in row) + "</tr>")
    caption = ("रेटिंग अधिकतम 10 है; breakdown का क्रम Performance · Display · Camera · "
               "Battery/charging · Software/updates · Build/usability · Connectivity · Audio/extras · Storage/configuration."
               if hi else
               "Maximum rating is 10; breakdown order is Performance · Display · Camera · Battery/charging · Software/updates · Build/usability · Connectivity · Audio/extras · Storage/configuration.")
    return (f'<section id="quality-ranking" class="answer-numbers"><h2>{esc(heading)}</h2>'
            f'<p>{esc(intro)}</p><div class="table-wrap" tabindex="0" role="region" aria-label="{esc(heading)}">'
            f'<table class="answer-glance quality-ranking"><caption>{esc(caption)}</caption>'
            f'<thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'
            f'<p><small>{"हर sub-score verified specification evidence पर आधारित है; missing evidence को अनुमान से नहीं भरा गया है। यह hands-on test ranking नहीं है।" if hi else "Each sub-score uses verified specification evidence; missing evidence is not invented. This is not a hands-on test ranking."}</small></p></section>')

def price_cell(card, hi):
    match = OBSERVED.get(card["model_key"])
    if match:
        price, ram, storage, colour, url, seen = newest(card["model_key"])
        date, store = seen_day(seen), "Flipkart"
        status = ("फिर जाँचा" if hi else "Rechecked") if price < 30000 else ("इस जाँच में बजट से ऊपर" if hi else "Above budget at check")
    else:
        r = card.get("research_budget_reference") or {}
        price, ram, storage, url, store = (r.get(k) for k in ("reference_price_inr", "ram_gb", "storage_gb", "source_url", "retailer"))
        parsed = urlsplit(url or "")
        date_match = re.search(r"\d{4}-\d{2}-\d{2}", r.get("checked_at") or "")
        if (not all(type(x) is int and x > 0 for x in (price, ram, storage)) or not date_match or
                r.get("live_offer") is not False or parsed.scheme != "https" or
                parsed.hostname not in {"www.flipkart.com", "www.reliancedigital.in"} or not store):
            return "सटीक कीमत की पुष्टि नहीं" if hi else "Exact price not confirmed"
        date, colour = date_match[0], ""
        status = "पुराना रिकॉर्ड, दोबारा नहीं जाँचा" if hi else "Saved reference, not rechecked"
    variant = f"{ram}/{storage} GB" + (f" · {colour}" if colour else "")
    price_label = f"₹{price:,} · {store}"
    price_html = esc(price_label) if hi else link(url, price_label, True)
    return f'{price_html}<br><small>{esc(variant)}<br>{esc(date)} · {esc(status)}</small>'


def comparison(rows, cols, *, hi, spec, maker_url, name_for, phone_url, caption=None):
    heads = [("फ़ोन / स्पेक्स" if hi else "Phone / specs"),
             *[(METRICS[c][2] if hi else METRICS[c][1]) for c in cols],
             ("वेरिएंट की दर्ज कीमत" if hi else "Dated variant price")]
    table_head = "".join(f'<th scope="col">{esc(h)}</th>' for h in heads)
    table_rows = []
    for card in rows:
        key = card["model_key"]
        data = card.get("specifications") or {}
        model_source = MAKER_EXACT.get(key) or next(
            (data[METRICS[c][0]]["source_url"] for c in cols
             if maker_url(data.get(METRICS[c][0], {}).get("source_url"))), None)
        url = phone_url(card)
        name = name_for(card)
        phone = link(url, name) if url else esc(name)
        if model_source and not hi:
            phone += "<br><small>" + link(model_source, "Manufacturer specs") + "</small>"
        cells = [
            link(source, label) if source and not hi else esc(label)
            for _, _, label, source in comparison_facts(card, cols, hi, spec, maker_url)
        ]
        cells.append(price_cell(card, hi))
        table_rows.append(f'<tr><th scope="row">{phone}</th>' + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
    caption = caption or ("मॉडल और स्रोत। चार्जिंग वॉट के क्रम में पुराना शोध रिकॉर्ड; यह आज के बजट में उपलब्ध फ़ोनों की रैंकिंग नहीं है।"
               if hi else "Models and sources. Saved research in charging-watt order, not a ranking of phones available within budget today.")
    return (f'<div class="table-wrap" tabindex="0" role="region" aria-label="{heads[0]}"><table class="answer-glance" data-variant-price-evidence>'
            f'<caption>{esc(caption)}</caption><thead><tr>{table_head}</tr></thead><tbody>{"".join(table_rows)}</tbody></table></div>')

def hindi_price_groups(rows):
    """Separate rechecked prices from research references, without changing eligibility."""
    checked, older, above = [], [], []
    for card in rows:
        seen = OBSERVED.get(card["model_key"])
        (older if seen is None else checked if seen[0] < 30000 else above).append(card)
    return sorted(checked, key=lambda card: newest(card["model_key"])[0]), older, above


def hindi_budget_addendum(above, phone_url=None):
    if not above:
        return ""
    out = []
    for card in above:
        price, ram, storage, colour, url, seen = newest(card["model_key"])
        offer = link(url, f"₹{price:,} · Flipkart", True)
        source = MAKER_EXACT.get(card["model_key"])
        name = card["model_key"].split("|", 1)[1]
        label = "Samsung Galaxy F70 Pro 5G" if card["model_key"] == "samsung|galaxy f70 pro 5g" else name
        if phone_url:
            model = link(phone_url(card), label)
            offer = esc(f"₹{price:,} · Flipkart")
        else:
            model = link(source, label) if source else esc(label)
        out.append(f"<li>{model} · {ram}/{storage} GB · {esc(colour)}: {offer} ({seen_day(seen, True)})। यह वेरिएंट ₹30,000 से ऊपर था।</li>")
    return '<div id="above-budget"><h3>बजट से ऊपर की जाँची गई लिस्टिंग</h3><ul>' + "".join(out) + "</ul></div>"


# Use the same nine quality criteria and ceilings as the existing rubric.
HI_CRITERIA = (
    "परफॉर्मेंस", "डिस्प्ले", "कैमरा", "बैटरी और चार्जिंग",
    "सॉफ़्टवेयर और अपडेट", "बनावट और इस्तेमाल", "कनेक्टिविटी",
    "ऑडियो और अतिरिक्त फ़ीचर", "RAM और स्टोरेज",
)


def hindi_score_components(score):
    """Show the existing sub-scores, bounded by their published point limits."""
    parts = [tuple(map(Decimal, pair.split("/"))) for pair in score["breakdown"].split(" · ")]
    if len(parts) != len(HI_CRITERIA) or sum(ceiling for _, ceiling in parts) != Decimal(10):
        raise ValueError("The quality rubric must contain nine criteria worth 10 points")
    return tuple((name, min(max(raw, Decimal(0)), ceiling), ceiling)
                 for name, (raw, ceiling) in zip(HI_CRITERIA, parts))


def hindi_quality_ranking(rows, *, name_for, phone_url):
    ranked = []
    for card in rows:
        key = card["model_key"]
        observed, score = OBSERVED.get(key), QUALITY_SCORES.get(key)
        if observed and score and observed[0] < 30000:
            parts = hindi_score_components(score)
            ranked.append((sum(value for _, value, _ in parts), card, observed, score, parts))
    ranked.sort(key=lambda item: (-item[0], item[1]["model_key"]))
    if not ranked:
        return ""
    items = []
    for rank, (total, card, (_, ram, storage, colour, _), score, parts) in enumerate(ranked, 1):
        label = name_for(card)
        pid = f"quality-score-{rank}"
        scores = "".join(f"<dt>{esc(name)}</dt><dd>{value:.2f} / {maximum:.2f}</dd>"
                         for name, value, maximum in parts)
        confidence = {"Medium": "मध्यम", "Low": "कम"}.get(score["confidence"], score["confidence"])
        items.append(
            f'<tr><td>{rank}</td><th scope="row">{link(phone_url(card), label)}'
            f'<br><small>{ram}/{storage} GB · {esc(colour)}</small></th>'
            f'<td><strong>{total:.2f}/10</strong> '
            f'<button type="button" class="cw-score-info" popovertarget="{pid}"'
            f' aria-label="{esc(label, quote=True)}: स्कोर का हिसाब">ⓘ</button>'
            f'<div popover id="{pid}" class="cw-score-panel" role="region" aria-label="{esc(label, quote=True)} का स्कोर">'
            f'<button type="button" popovertarget="{pid}" popovertargetaction="hide" aria-label="स्कोर का हिसाब बंद करें">×</button>'
            f'<p><strong>{esc(label)}</strong></p><dl>{scores}'
            f'<dt><strong>कुल</strong></dt><dd><strong>{total:.2f} / 10.00</strong></dd></dl>'
            f'<small>सबूत पर भरोसा: {esc(confidence)}</small></div></td></tr>'
        )
    return (
        '<div id="quality-ranking" role="region" aria-labelledby="quality-ranking-title">'
        '<style>'
        '.cw-score-info{font:inherit;font-weight:700;border:1px solid currentColor;border-radius:50%;'
        'color:#17455a;background:#fff;min-width:2rem;min-height:2rem;padding:0;cursor:pointer}'
        '.cw-score-info:focus-visible,.cw-score-panel button:focus-visible{outline:3px solid #0b5265;outline-offset:3px}'
        '.cw-score-panel{box-sizing:border-box;width:min(24rem,calc(100vw - 2rem));max-height:calc(100dvh - 2rem);'
        'overflow:auto;margin:auto;padding:1rem;border:1px solid #7794a0;border-radius:.8rem;'
        'background:#fff;color:#142d38;box-shadow:0 5px 30px #0e2b3d33}'
        '.cw-score-panel p{margin:.1rem 2rem .65rem 0}.cw-score-panel button{float:right;font-size:1.25rem;'
        'background:#fff;color:#142d38;border:1px solid #7794a0;border-radius:.4rem;cursor:pointer;min-width:2rem;min-height:2rem}'
        '.cw-score-panel dl{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:.4rem .8rem;margin:.6rem 0}'
        '.cw-score-panel dd{margin:0;text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}'
        '.cw-score-panel::backdrop{background:#0d263330}'
        '#quality-ranking .quality-ranking{min-width:0;overflow-wrap:anywhere}'
        '#quality-ranking .quality-ranking :is(th,td){padding:.45rem}'
        '</style>'
        '<h3 id="quality-ranking-title">Coupon World स्कोर: 10 में</h3>'
        '<p>स्कोर का हिसाब देखने के लिए ⓘ दबाएँ। कुल नौ हिस्सों के अंकों का जोड़ है। '
        'हर हिस्से के अंक उसकी तय सीमा तक ही गिने गए हैं। दाम से स्कोर नहीं बदलता; यह हमारे फ़ोन टेस्ट का नतीजा नहीं है।</p>'
        '<div class="table-wrap" tabindex="0" role="region" aria-label="Coupon World स्कोर">'
        '<table class="answer-glance quality-ranking"><thead><tr>'
        '<th scope="col">क्रम</th><th scope="col">फ़ोन और वेरिएंट</th><th scope="col">कुल अंक</th>'
        '</tr></thead><tbody>' + "".join(items) + '</tbody></table></div></div>'
    )


def dedicated_specs_path(key):
    slug = re.sub(r"[^a-z0-9]+", "-", key.casefold()).strip("-")
    return f"/hi/phones/model-specs/{slug}/"


def comparison_facts(card, cols, hi, spec, maker_url):
    key = card["model_key"]
    data = card.get("specifications") or {}
    for c in cols:
        value, source = VERIFIED_CELLS.get(
            (key, c), (metric_value(card, c, spec), data.get(METRICS[c][0], {}).get("source_url")))
        reno12 = hi and c == "charging" and key == "oppo|reno12"
        if reno12:
            value, source = 80, RENO12_LAUNCH
        if key in MAKER_EXACT and c in {"security", "battery", "panel"} and (key, c) not in VERIFIED_CELLS:
            source = MAKER_EXACT[key]
        label = fmt(c, value, hi) if value is not None else ("पुष्टि नहीं" if hi else "Not confirmed")
        if reno12:
            label += " SUPERVOOC"
        yield c, value, label, source if value is not None and maker_url(source) else None


def hindi_model_detail(card, cols, *, spec, maker_url, name_for):
    """Publish just the evidence for this model, not a new buying-guide variant."""
    key = card["model_key"]
    title = name_for(card)
    evidence = {}
    facts = []
    for c, _, value, source in comparison_facts(card, cols, True, spec, maker_url):
        field = METRICS[c][2]
        facts.append(f'<tr><th scope="row">{esc(field)}</th><td>{esc(value)}</td></tr>')
        if source:
            evidence.setdefault(source, []).append(field)
    maker = MAKER_EXACT.get(key)
    if maker and maker not in evidence:
        evidence[maker] = ["मॉडल"]
    sources = "".join(f'<li>{link(url, " / ".join(fields))}</li>' for url, fields in evidence.items())
    source_block = f"<h2>स्पेक्स के मूल स्रोत</h2><ul>{sources}</ul>" if sources else ""
    price = price_cell(card, True)
    if key in OBSERVED:
        purchase = newest(key)[4]
    else:
        purchase = (card.get("research_budget_reference") or {}).get("source_url")
        parsed = urlsplit(purchase or "")
        if parsed.scheme != "https" or parsed.hostname not in {"www.flipkart.com", "www.reliancedigital.in"}:
            purchase = None
    retailer = f'<p>{link(purchase, "विक्रेता का मूल रिकॉर्ड", retail=True)}</p>' if purchase else ""
    path = dedicated_specs_path(key)
    return (f'<!doctype html><html lang="hi-IN"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(title)} के स्पेक्स | Coupon World</title>'
            f'<meta name="description" content="{esc(title, quote=True)} के दर्ज भारतीय स्पेक्स, वेरिएंट और मूल स्रोत।">'
            '<meta name="robots" content="noindex,follow">'
            f'<link rel="canonical" href="https://coupon-world.in{path}">'
            '<link rel="stylesheet" href="/assets/phone-guides.css">'
            '<link rel="stylesheet" href="/assets/query-answers.css"></head><body>'
            '<main id="main"><nav aria-label="Breadcrumb"><a href="/">Coupon World</a> / '
            '<a href="/hi/answers/5g-mobile-under-30000/#answer-compare">₹30,000 से कम के 5G फ़ोन</a></nav>'
            f'<h1>{esc(title)} के स्पेक्स</h1><div class="table-wrap"><table>'
            f'<caption>भारतीय मॉडल की दर्ज जानकारी</caption><tbody>{"".join(facts)}</tbody></table></div>'
            f'<h2>वेरिएंट और दर्ज दाम</h2><p>{price}</p>{retailer}{source_block}</main></body></html>')


def hindi_conclusion(model_urls):
    return ('<section id="coupon-world-conclusion"><h2>Coupon World का निष्कर्ष</h2><p>'
            'तेज़ परफॉर्मेंस और AMOLED स्क्रीन के लिए '
            + link(model_urls["poco|x7 pro"], "POCO X7 Pro 5G") + ' देखें। '
            'बड़ी बैटरी सबसे ज़रूरी है तो '
            + link(model_urls["realme|narzo 100x 5g midnight"], "realme NARZO 100x 5G") + ' देखें। '
            'कम खर्च में AMOLED चाहिए तो '
            + link(model_urls["realme|p3"], "realme P3 5G") + ' देखें।</p></section>')

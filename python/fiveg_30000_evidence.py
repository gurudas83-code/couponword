"""Display-only source and dated retailer checks for the existing ₹30k 5G answer."""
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
}


def link(url, label, retail=False):
    rel = ' rel="sponsored nofollow noreferrer"' if retail else ""
    return f'<a href="{esc(url, quote=True)}"{rel}>{esc(label)}</a>'


def hindi_buyer_picks():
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
        price, ram, storage, colour, path = OBSERVED[key]
        retailer = (FLIPKART + "realme-narzo-100x-5g-flash-orange-128-gb/p/itm66836fc8ecc5e"
                    if key == "realme|narzo 100x 5g midnight" else FLIPKART + path)
        cards.append(f'<article><h3>{link(specs, model)}</h3><p><strong>₹{price:,}</strong> · '
                     f'{ram}/{storage} GB · {esc(colour)}</p><p>{esc(tradeoff)}</p>'
                     f'<p>{link(retailer, model + " Flipkart पर देखें", retail=True)}</p></article>')
    difference = OBSERVED[picks[1][0]][0] - OBSERVED[picks[0][0]][0]
    return ('<section class="buyer-decision-rail" style="display:block" aria-label="₹20,000 से ₹30,000 के बीच के विकल्प">'
            f'<h2>इन दो फ़ोनों के दाम में ₹{difference:,} का फ़र्क है</h2>'
            '<p>13 दिसंबर 2026 को दर्ज Flipkart दाम, अलग शुल्क और डिलीवरी से पहले। '
            'दोनों के exact RAM और स्टोरेज variants अलग हैं—एक की कीमत दूसरे पर लागू न करें। बैटरी क्षमता और चार्जिंग वॉट निर्माता के आँकड़े हैं, हमारे टेस्ट नहीं।</p>'
            + '<div class="amoled-decisions">' + "".join(cards) + '</div>'
            + '<p><strong>कम खर्च करना है?</strong> '
              '<a href="https://www.realme.com/in/realme-p3-5g/specs">realme P3 5G</a> '
              '8/128 GB Space Silver उसी जाँच में ₹16,999 पर दिखा। '
              '<a href="#answer-compare">पूरी तुलना देखें</a> या '
              '<a href="/hi/seo/phones-under-20000.html">₹20,000 से कम के फ़ोन देखें</a>।</p></section>')


def price_cell(card, hi):
    match = OBSERVED.get(card["model_key"])
    if match:
        price, ram, storage, colour, path = match
        date, store, url = "13 Dec 2026", "Flipkart", FLIPKART + path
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
    return f'{link(url, f"₹{price:,} · {store}", True)}<br><small>{esc(variant)}<br>{esc(date)} · {esc(status)}</small>'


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
        if model_source:
            phone += "<br><small>" + link(model_source, "कंपनी के स्पेक्स" if hi else "Manufacturer specs") + "</small>"
        cells = []
        for c in cols:
            value, source = VERIFIED_CELLS.get((key, c), (metric_value(card, c, spec), data.get(METRICS[c][0], {}).get("source_url")))
            reno12_charging = hi and c == "charging" and key == "oppo|reno12"
            if reno12_charging:
                value, source = 80, RENO12_LAUNCH
            if key in MAKER_EXACT and c in {"security", "battery", "panel"} and (key, c) not in VERIFIED_CELLS:
                source = MAKER_EXACT[key]
            label = fmt(c, value, hi) if value is not None else ("पुष्टि नहीं" if hi else "Not confirmed")
            if reno12_charging:
                label += " SUPERVOOC"
            cells.append(link(source, label) if value is not None and maker_url(source) else esc(label))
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
    return sorted(checked, key=lambda card: OBSERVED[card["model_key"]][0]), older, above


def hindi_budget_addendum(above):
    if not above:
        return ""
    out = []
    for card in above:
        price, ram, storage, colour, path = OBSERVED[card["model_key"]]
        offer = link(FLIPKART + path, f"₹{price:,} · Flipkart", True)
        source = MAKER_EXACT.get(card["model_key"])
        name = card["model_key"].split("|", 1)[1]
        label = "Samsung Galaxy F70 Pro 5G" if card["model_key"] == "samsung|galaxy f70 pro 5g" else name
        model = link(source, label) if source else esc(label)
        out.append(f"<li>{model} · {ram}/{storage} GB · {esc(colour)}: {offer} (13 दिसंबर 2026)। यह वेरिएंट ₹30,000 से ऊपर था।</li>")
    return '<div id="above-budget"><h3>बजट से ऊपर की जाँची गई लिस्टिंग</h3><ul>' + "".join(out) + "</ul></div>"

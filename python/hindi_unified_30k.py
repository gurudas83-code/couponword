"""A shared bilingual buyer ranking, using dated exact-SKU prices only for eligibility."""
from datetime import date as calendar_date
from html import escape as esc
import re
from urllib.parse import urlsplit

from python import under_30k_picks as picks
from python.fiveg_30000_evidence import OBSERVED, VERIFIED_CELLS, link, newest, seen_day

# Editorial chipset classes, not benchmark scores. Everything uses the same
# thresholds; scores are not inherited from the prior seven-row ranking.
CHIPS = (
    (("8450", "8400"), 250, "ऊपरी परफॉर्मेंस श्रेणी"),
    (("7400",), 205, "तेज़ मिड-रेंज श्रेणी"),
    (("7300", "7200", "6 gen 4"), 180, "मिड-रेंज श्रेणी"),
    (("6 gen 3", "1330"), 155, "मिड-रेंज की शुरुआती श्रेणी"),
    (("6300",), 120, "बुनियादी 5G श्रेणी"),
)
# Exact OEM values already checked independently; not cross-region specs.
OVERRIDES = {
    ("realme|p3", "display_resolution"): "2400 x 1080",
    ("realme|p3", "rear_main_mp"): 50,
    ("oppo|reno12", "wired_charging_max_w"): 80,
    # Read on the makers' India pages on 23 Dec 2026: poco.in/x7pro-spec,
    # mi.com/in/product/redmi-note-15-5g, iqoo.com/in/products/z11x and vivo's India launch release.
    ("poco|x7 pro", "security_support_years"): 4,
    ("redmi|redmi note 15 5g", "security_support_years"): 6,
    ("redmi|redmi note 15 5g", "ois"): "yes",
    ("iqoo|z11x", "security_support_years"): 4,
    ("vivo|t4x 5g", "security_support_years"): 3,
    # Camera facts already on each phone's own page (phone_spec_completeness_reviews.json).
    ("samsung|galaxy m47 5g", "rear_ultrawide_mp"): 5,
    ("samsung|galaxy m17 5g", "rear_ultrawide_mp"): 5,
    ("samsung|galaxy f16 5g", "rear_ultrawide_mp"): 5,
    ("samsung|galaxy f16 5g", "rear_main_mp"): 50,
    ("samsung|galaxy f16 5g", "ois"): "no",
    ("realme|p4x", "rear_main_mp"): 50,
    ("vivo|t5x 5g", "ois"): "no",
    ("nothing|phone 2a", "ois"): "yes",
    # Read on 31 Dec 2026: samsung.com/in SM-E166P page, 91mobiles P4x page, Croma M17e launch note.
    ("samsung|galaxy f16 5g", "display_resolution"): "1080 x 2340",
    ("samsung|galaxy f16 5g", "display_refresh_max_hz"): 90,
    ("realme|p4x", "display_resolution"): "1080 x 2400",
    ("samsung|galaxy m17e 5g", "wired_charging_max_w"): 25,
}
# Feed field -> the short key used in data/phone_fact_fills.json.
FILLED = {"security_support_years": "sec", "ois": "ois", "display_refresh_max_hz": "hz",
          "wired_charging_max_w": "w", "rear_main_mp": "main"}
NAMES = {"poco|x7 pro": "POCO X7 Pro 5G", "realme|p3": "realme P3 5G",
         "realme|p4x": "realme P4x 5G", "vivo|t4x 5g": "vivo T4x 5G"}


def price_observation(card):
    key = card["model_key"]
    newer = picks.checked(key)
    if newer:
        return newer
    if key in OBSERVED:
        amount, ram, storage, colour, url, seen = newest(key)
        return amount, ram, storage, colour, seen_day(seen), "Flipkart", url
    r = card.get("research_budget_reference") or {}
    amount, ram, storage, url = (r.get(x) for x in
                                ("reference_price_inr", "ram_gb", "storage_gb", "source_url"))
    when = re.search(r"\d{4}-\d{2}-\d{2}", r.get("checked_at") or "")
    dest = urlsplit(url or "")
    exact = (
        (dest.hostname == "www.flipkart.com" and (re.search(r"/p/itm[a-z0-9]+/?$", dest.path)
                                                  or dest.path == "/-/p/-" and re.fullmatch(r"pid=MOB[A-Z0-9]{13}", dest.query)))
        or (dest.hostname == "www.reliancedigital.in" and dest.path.startswith("/product/"))
        or (dest.hostname == "www.amazon.in" and re.search(r"/dp/[A-Z0-9]{10}(?:/|$)", dest.path))
    )
    if not (all(type(x) is int and x > 0 for x in (amount, ram, storage)) and when and exact
            and r.get("live_offer") is False and dest.scheme == "https"):
        return None
    shop = {"www.flipkart.com": "Flipkart", "www.reliancedigital.in": "Reliance Digital",
            "www.amazon.in": "Amazon"}[dest.hostname]
    return amount, ram, storage, "", when[0], shop, url


def confirmed(card, maker_url):
    """Reader for maker-page facts, then the hand-checked fills where the maker is silent."""
    from python.phone_list_facts import _key, hand_checked
    from python.phone_repository import SAME_PHONE, phone_name
    key = card["model_key"]
    specs = card.get("specifications") or {}
    title = phone_name(card)
    filled = hand_checked().get(_key(SAME_PHONE.get(title, title))) or {}

    def val(field):
        if (key, field) in OVERRIDES:
            return OVERRIDES[key, field]
        metric = {"wired_charging_max_w": "charging", "security_support_years": "security",
                  "battery_mah_typical": "battery", "display_type": "panel"}.get(field)
        if (key, metric) in VERIFIED_CELLS:
            return VERIFIED_CELLS[key, metric][0]
        fact = specs.get(field) or {}
        value = fact.get("value") if maker_url(fact.get("source_url")) else None
        return filled.get(FILLED.get(field)) if value in (None, "") else value

    return val


def score_components(card, observation, maker_url, *, hi=True):
    t = lambda hindi, english: hindi if hi else english
    val = confirmed(card, maker_url)

    def number(field):
        v = val(field)
        return v if type(v) in (int, float) and v >= 0 else 0

    def tier(v, classes):
        return next((mark for threshold, mark in classes if v >= threshold), 0)

    chip = str(val("chipset") or "")
    performance, char = next(((mark, label) for needles, mark, label in CHIPS
                              if any(n in chip.casefold() for n in needles)), (0, "श्रेणी अपुष्ट"))

    if not hi:
        char = {250: "Upper performance tier", 205: "Fast mid-range tier", 180: "Mid-range tier",
                155: "Entry mid-range tier", 120: "Basic 5G tier"}.get(performance, "Tier unconfirmed")

    panel = str(val("display_type") or "")
    panel_mark = 60 if "amoled" in panel.casefold() else 35 if "lcd" in panel.casefold() else 0
    pixels = re.findall(r"\d+", str(val("display_resolution") or ""))
    short_side = min(map(int, pixels)) if len(pixels) == 2 else 0
    hz = number("display_refresh_max_hz")
    screen = panel_mark + tier(short_side, ((1200, 60), (1080, 50), (720, 30))) + tier(hz, ((120, 30), (90, 20), (60, 10)))
    display_note = " · ".join(x for x in (panel or t("पैनल अपुष्ट", "Panel unconfirmed"),
                                         t(f"{short_side}px छोटी साइड", f"{short_side}px on the short side") if short_side else t("रिज़ॉल्यूशन अपुष्ट", "Resolution unconfirmed"),
                                         f"{hz:g} Hz" if hz else t("Hz अपुष्ट", "Refresh rate unconfirmed")) if x)
    main = number("rear_main_mp")
    ois = str(val("ois") or "").casefold()
    ultra = number("rear_ultrawide_mp")
    camera = (50 if main else 0) + (60 if ois == "yes" else 0) + (40 if ultra else 0)
    camera_note = " · ".join((t(f"{main:g} MP मुख्य कैमरा", f"{main:g} MP main camera") if main else t("मुख्य कैमरा अपुष्ट", "Main camera unconfirmed"),
                             "OIS" if ois == "yes" else t("OIS नहीं", "No OIS") if ois == "no" else t("OIS अपुष्ट", "OIS unconfirmed"),
                             t("अल्ट्रावाइड", "Ultrawide") if ultra else t("अल्ट्रावाइड के अंक नहीं", "No ultrawide points")))
    battery, watts, years = (number(f) for f in ("battery_mah_typical", "wired_charging_max_w", "security_support_years"))
    _, ram, storage, *_ = observation
    return (
        (t("प्रोसेसर", "Processor"), performance, 250, (chip + " · " if chip else "") + char),
        (t("डिस्प्ले", "Display"), screen, 150, display_note),
        (t("कैमरा", "Camera"), camera, 150, camera_note),
        (t("बैटरी क्षमता", "Battery capacity"), tier(battery, ((8000,150),(7000,135),(6500,120),(6000,100),(5500,85),(5000,70),(4000,50))), 150,
         t(f"{battery:g} mAh, टेस्ट का रनटाइम नहीं", f"{battery:g} mAh, not measured runtime") if battery else t("क्षमता अपुष्ट", "Capacity unconfirmed")),
        (t("वायर्ड चार्जिंग", "Wired charging"), tier(watts, ((90,100),(80,90),(44,65),(25,45),(15,25))), 100,
         t(f"{watts:g} W अधिकतम", f"{watts:g} W maximum") if watts else t("वॉटेज अपुष्ट", "Wattage unconfirmed")),
        (t("सिक्योरिटी अपडेट", "Security updates"), tier(years, ((6,100),(5,85),(4,70),(3,50),(2,35),(1,20))), 100,
         t(f"लॉन्च से {years:g} साल", f"{years:g} year(s) from launch") if years else t("निर्माता की अवधि अपुष्ट", "Manufacturer support period unconfirmed")),
        (t("असली RAM", "Physical RAM"), tier(ram, ((8,60),(6,45),(4,30),(3,20))), 60, f"{ram} GB"),
        (t("स्टोरेज", "Storage"), tier(storage, ((256,40),(128,30),(64,15))), 40, f"{storage} GB"),
    )


def ranking_data(rows, maker_url, *, hi=True):
    ranked, above = [], []
    for card in rows:
        observed = price_observation(card)
        if not observed:
            continue
        if observed[0] >= 30000:
            above.append((card, observed))
            continue
        parts = score_components(card, observed, maker_url, hi=hi)
        ranked.append((sum(x[1] for x in parts), card, observed, parts))
    ranked.sort(key=lambda row: (-row[0], row[1]["model_key"]))
    return ranked, above


def name(card, name_for):
    return NAMES.get(card["model_key"], name_for(card))


def display_date(value):
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        value = calendar_date.fromisoformat(value).strftime("%d %b %Y")
    return value


def price_html(observed, hi=True, key=""):
    return picks.store_cell(observed, hi=hi, key=key)


STYLES = """
<style>
#answer-compare:has(#quality-ranking){scroll-margin-top:5rem}
#quality-ranking .cw-unified-table{width:100%;min-width:0;table-layout:fixed;border-collapse:collapse}
#quality-ranking .cw-unified-table :is(td,th){padding:.43rem .33rem;overflow-wrap:anywhere;vertical-align:top}
#quality-ranking .cw-unified-table th:first-child{width:3rem}
#quality-ranking .cw-unified-table th:nth-child(3){width:24%}
#quality-ranking .cw-unified-table th:nth-child(4){width:24%}
#quality-ranking .cw-unified-table small{display:block;font-size:.76rem;line-height:1.35}
#quality-ranking .cw-unified-table tbody th{text-align:left}
#quality-ranking .cw-recommended-flag{margin-top:.18rem;font-weight:700}
#coupon-world-conclusion .cw-pick-price{display:inline-block;white-space:nowrap}
#quality-ranking .cw-mark{white-space:nowrap;font-variant-numeric:tabular-nums}
#quality-ranking .cw-score-info{cursor:pointer;color:#17455a;background:#fff;border:1px solid currentColor;
border-radius:50%;width:1.8rem;height:1.8rem;padding:0;font:inherit}
#quality-ranking .cw-score-info:focus-visible,.cw-score-panel button:focus-visible{outline:3px solid #0b5265;outline-offset:2px}
.cw-score-panel{box-sizing:border-box;width:min(25rem,calc(100vw - 2rem));max-height:calc(100dvh - 2rem);
overflow:auto;margin:auto;padding:1rem;border:1px solid #7794a0;border-radius:.8rem;background:#fff;color:#142d38;box-shadow:0 5px 30px #0e2b3d33}
.cw-score-panel p{margin:.1rem 2rem .65rem 0}.cw-score-panel button{float:right;font-size:1.25rem;
background:#fff;color:#142d38;border:1px solid #7794a0;border-radius:.4rem;cursor:pointer;min-width:2rem;min-height:2rem}
.cw-score-panel dl{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:.42rem .7rem;margin:.6rem 0}
.cw-score-panel dd{margin:0;text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.cw-score-panel dt small{display:block;color:#42555c}.cw-score-panel::backdrop{background:#0d263330}
#quality-ranking .cw-recommended-row{background:#eaf6ef}
#quality-ranking .cw-budget-pick-row{background:#fff4da}
#quality-ranking .cw-more-phones{margin:.7rem 0;border:1px solid #c1d8cb;border-radius:.55rem}
#quality-ranking .cw-more-phones>summary{padding:.65rem .8rem;cursor:pointer;font-weight:700;color:#17455a;background:#edf6f1;border-radius:.5rem}
#quality-ranking .cw-more-phones>summary:focus-visible{outline:3px solid #0b5265;outline-offset:2px}
#quality-ranking .cw-more-phones:not([open]) .cw-hide-more,
#quality-ranking .cw-more-phones[open] .cw-show-more{display:none}
#coupon-world-conclusion{padding:.75rem 1rem;background:#eaf6ef;border-inline-start:.3rem solid #2d6854;border-radius:.45rem}
@media(max-width:600px){
 #quality-ranking .cw-unified-table th:first-child{width:2rem}
 #quality-ranking .cw-unified-table th:nth-child(3){width:26%}
 #quality-ranking .cw-unified-table th:nth-child(4){width:23%}
 #quality-ranking .cw-mark{display:block}
}
</style>"""


def mark(n):
    return f"{n / 100:.2f}"


def recommendation(ranked):
    # A documented under-budget exact record with a differentiated overall
    # balance; older-only entries may rank higher but not be today’s offer.
    return next((row for row in ranked if row[1]["model_key"] == "poco|x7 pro"), ranked[0])


def ranking_table(ranked, *, name_for, phone_url, maker_url, hi=True):
    t = lambda hindi, english: hindi if hi else english
    winner_key = recommendation(ranked)[1]["model_key"]
    lines = []
    for order, (total, card, observed, parts) in enumerate(ranked, 1):
        _, ram, storage, colour, *_ = observed
        title = name(card, name_for)
        pid = f"quality-score-{order}"
        endorsed = card["model_key"] == winner_key
        budget_pick = card["model_key"] == "realme|p3"
        choice = (f'<small class="cw-recommended-flag">{t("Coupon World की पसंद", "Coupon World pick")}</small>' if endorsed else
                  f'<small class="cw-recommended-flag">{t("कम बजट में बेस्ट", "Best on a lower budget")}</small>' if budget_pick else "")
        row_class = (' class="cw-recommended-row"' if endorsed else
                     ' class="cw-budget-pick-row"' if budget_pick else "")
        evidence = "".join(f'<dt>{esc(label)}<small>{esc(reason)}</small></dt><dd>{mark(points)} / {mark(maximum)}</dd>'
                           for label, points, maximum, reason in parts)
        colour_note = f" · {esc(colour)}" if colour else ""
        lines.append(
            f'<tr{row_class}><td>{order}</td><th scope="row">{link(phone_url(card), title)}'
            f'<small>{ram}/{storage} GB{colour_note}</small> {choice}{picks.skip_reasons(card, observed, confirmed(card, maker_url), hi=hi)}</th><td>{price_html(observed, hi, card["model_key"])}</td>'
            f'<td><strong class="cw-mark">{mark(total)}/10</strong> <button type="button" class="cw-score-info"'
            f' popovertarget="{pid}" aria-label="{esc(title, quote=True)}: {t("स्कोर का हिसाब", "score breakdown")}">ⓘ</button>'
            f'<div popover id="{pid}" class="cw-score-panel" role="region" aria-label="{esc(title, quote=True)}{t(" का स्कोर", " score")}">'
            f'<button type="button" popovertarget="{pid}" popovertargetaction="hide" aria-label="{t("स्कोर का हिसाब बंद करें", "Close score breakdown")}">×</button>'
            f'<p><strong>{esc(title)}</strong></p><dl>{evidence}<dt><strong>{t("कुल", "Total")}</strong></dt>'
            f'<dd><strong>{mark(total)} / 10.00</strong></dd></dl></div></td></tr>'
        )
    def table(entries, label):
        return (
            f'<table class="cw-unified-table" aria-label="{label}">'
            f'<thead><tr><th scope="col">{t("रैंक", "Rank")}</th><th scope="col">{t("फ़ोन और वेरिएंट", "Phone and variant")}</th>'
            f'<th scope="col">{t("दाम", "Price")}</th><th scope="col">{t("कुल अंक", "Score")}</th></tr></thead><tbody>'
            + "".join(entries) + '</tbody></table>'
        )

    limit = 5
    rest = ""
    show_more = t(f"बाकी {len(lines)-limit} फ़ोन देखें (रैंक {limit+1}–{len(lines)})",
                  f"Show {len(lines)-limit} more phones (ranks {limit+1}–{len(lines)})")
    if len(lines) > limit:
        rest = (
            '<details id="ranking-more-phones" class="cw-more-phones"><summary>'
            f'<span class="cw-show-more">{show_more}</span>'
            f'<span class="cw-hide-more">{t("बाकी फ़ोन छिपाएँ", "Hide remaining phones")}</span></summary>'
            + table(lines[limit:], t(f"रैंक {limit + 1} से {len(lines)}", f"Ranks {limit + 1} to {len(lines)}")) + '</details>'
        )
    return STYLES + '<div id="quality-ranking">' + table(lines[:limit], t("पहले पाँच फ़ोन", "First five phones")) + rest + '</div>'


def above_budget(above, *, name_for, phone_url, hi=True):
    rows = [f'<li>{link(phone_url(card), name(card, name_for))} · {price_html(obs, hi)}</li>'
            for card, obs in above]
    return (f'<div id="above-budget"><h3>{"पिछली जाँच में बजट से ऊपर" if hi else "Above budget at our last check"}</h3><ul>' + "".join(rows) + '</ul></div>') if rows else ""


def quick_answer(ranked, name_for, *, hi=True):
    if not ranked:
        return ""
    def brief(row):
        total, card, observation, _ = row
        return f'{name(card, name_for)} ({mark(total)}/10{" · " + shown if (shown := picks.amount(observation)) else ""})'
    budget = next((row for row in ranked if row[1]["model_key"] == "realme|p3"), None)
    result = f'इस सूची में {brief(ranked[0])} सबसे आगे है।' if hi else f'{brief(ranked[0])} leads this ranking.'
    if budget and budget is not ranked[0]:
        result += f' कम बजट में हमारी पसंद {brief(budget)} है।' if hi else f' Our lower-budget pick is {brief(budget)}.'
    if hi:
        result = (
            "भारी गेम खेलते हैं तो गेम वाले विकल्प से शुरू करें; कॉल, WhatsApp और YouTube के लिए "
            "सबसे तेज़ चिप ज़रूरी नहीं। कई साल चलाना है तो लॉन्च से बचे सुरक्षा अपडेट देखें। "
            "कैमरा पहले है तो दुकान में उसी रोशनी में फ़ोटो और चलता हुआ वीडियो मिलाएँ; सिर्फ़ MP देखकर न चुनें। "
            + result
        )
        away = picks.load()["not_at_pin"]
        candidates = [ranked[0], budget] if budget and budget is not ranked[0] else [ranked[0]]
        unavailable = [
            name(row[1], name_for) for row in candidates
            if row[1]["model_key"] in away["keys"] and row[2][4] == away["date"]
            and picks.fresh(away["date"])
        ]
        if unavailable:
            result += (
                f' {", ".join(unavailable)} का उस लिस्टिंग में PIN {away["pin"]} पर '
                f'{picks.readable(away["date"])} को स्टॉक नहीं था। अपने PIN पर स्टॉक और कुल दाम देखकर ही चुनें।'
            )
    return result


def top_picks(ranked, *, name_for, phone_url, hi=True):
    return picks.picks_html(ranked, name=lambda card: name(card, name_for), phone_url=phone_url, hi=hi)

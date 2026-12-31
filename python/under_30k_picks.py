"""Clear picks, store checks and "skip it if" lines for the under-30,000 5G page.

An amount is printed only while its check is at most a week old. Otherwise the
reader gets a link to the exact store page: no old number, no guess.
"Skip it if" uses confirmed specifications only; a missing fact is never a fault.
"""
from __future__ import annotations

import json
import re
from datetime import date
from html import escape
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "under_30000_store_checks.json"
FRESH_DAYS = 7
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

# key: (role, why, skip, charger), each as (English, Hindi). Order is the order on the page.
PICKS = (
    ("poco|x7 pro",
     ("Fast performance", "तेज़ परफ़ॉर्मेंस"),
     ("Dimensity 8400-Ultra chip, a 1.5K AMOLED screen, a 50 MP camera with OIS and 90 W charging.",
      "Dimensity 8400-Ultra चिप, 1.5K AMOLED स्क्रीन, OIS वाला 50 MP कैमरा और 90 W चार्जिंग।"),
     ("you want security updates for longer than four years.", "आपको चार साल से ज़्यादा security update चाहिए।"),
     ("90 W charger and a case are in the box.", "90 W का चार्जर और कवर डिब्बे में मिलते हैं।")),
    ("samsung|galaxy m47 5g",
     ("Six years of updates", "छह साल के अपडेट"),
     ("Six years of security updates from launch, a Super AMOLED screen, OIS and a 6,000 mAh battery.",
      "लॉन्च से छह साल के security update, Super AMOLED स्क्रीन, OIS और 6,000 mAh की बैटरी।"),
     ("you play heavy games for hours, or want a sharper ultrawide than its 5 MP one.",
      "आप घंटों भारी गेम खेलते हैं, या 5 MP से अच्छा ultrawide कैमरा चाहिए।"),
     ("Samsung sells the fast charger separately, so add its cost.", "तेज़ चार्जर Samsung अलग से बेचता है, उसका खर्च भी जोड़ें।")),
    ("realme|p4x",
     ("Big battery with a quick chip", "बड़ी बैटरी, तेज़ चिप"),
     ("7,000 mAh battery, 45 W charging, Dimensity 7400 Ultra chip and a 144 Hz screen.",
      "7,000 mAh बैटरी, 45 W चार्जिंग, Dimensity 7400 Ultra चिप और 144 Hz स्क्रीन।"),
     ("you want an AMOLED screen; this one is LCD.", "आपको AMOLED स्क्रीन चाहिए; इसमें LCD है।"),
     ("The store page lists a charger in the box.", "दुकान के पेज पर डिब्बे में चार्जर लिखा है।")),
    ("vivo|t5x 5g",
     ("Rough use and water", "पानी और धूल में इस्तेमाल"),
     ("Rated IP68 and IP69, with a 7,200 mAh battery and a Dimensity 7400-Turbo chip.",
      "IP68 और IP69 रेटिंग, 7,200 mAh बैटरी और Dimensity 7400-Turbo चिप।"),
     ("you want an AMOLED screen, OIS or an ultrawide camera; it has none of them.",
      "आपको AMOLED स्क्रीन, OIS या ultrawide कैमरा चाहिए; इसमें तीनों नहीं हैं।"),
     ("Charger and case are in the box.", "चार्जर और कवर डिब्बे में मिलते हैं।")),
    ("realme|p3",
     ("AMOLED on a small budget", "कम बजट में AMOLED"),
     ("AMOLED 120 Hz screen, Snapdragon 6 Gen 4 chip, 8 GB RAM and a 6,000 mAh battery with 45 W charging.",
      "AMOLED 120 Hz स्क्रीन, Snapdragon 6 Gen 4 चिप, 8 GB RAM और 45 W चार्जिंग वाली 6,000 mAh बैटरी।"),
     ("you play demanding games often; the POCO’s chip is a class above.", "आप अक्सर भारी गेम खेलते हैं; POCO की चिप इससे ऊपर की है।"),
     ("45 W charger is in the box.", "45 W का चार्जर डिब्बे में मिलता है।")),
)


def load() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8"))


def checked(key: str):
    """The newest store check of this phone, in the shape the ranking uses."""
    row = load()["checks"].get(key)
    if not row:
        return None
    return row["price"], row["ram"], row["storage"], row["variant"], row["date"], row["store"], row["url"]


def as_date(value: str) -> date:
    value = value.strip()
    if value[:4].isdigit():
        return date.fromisoformat(value[:10])
    day, month, year = value.split()
    return date(int(year), MONTHS.index(month) + 1, int(day))


def fresh(value: str, today: date | None = None) -> bool:
    return 0 <= ((today or date.today()) - as_date(value)).days <= FRESH_DAYS


def readable(value: str) -> str:
    seen = as_date(value)
    return f"{seen.day} {MONTHS[seen.month - 1]} {seen.year}"


def amount(observed, today: date | None = None) -> str:
    return f"₹{observed[0]:,}" if fresh(observed[4], today) else ""


def pin_note(key: str, seen: str, hi: bool) -> str:
    """Said beside a dated price whose listing could not be delivered to the PIN we checked."""
    away = load()["not_at_pin"]
    if key not in away["keys"] or seen != away["date"]:
        return ""
    return (f"<br>PIN {away['pin']} पर तब स्टॉक नहीं था; अपने PIN पर देख लें" if hi else
            f"<br>Not in stock for PIN {away['pin']} then; check your PIN")


def store_cell(observed, *, hi: bool, key: str = "", today: date | None = None) -> str:
    price, _, _, _, seen, store, url = observed
    text = amount(observed, today)
    note = f"{store}<br>{readable(seen)}" if text else escape(store)
    gone = load()["unavailable"].get(key)
    if not text and gone and fresh(gone["date"], today):
        note = f"{escape(gone['store'])}<br>" + ("ऑनलाइन स्टॉक नहीं था, " if hi else "out of stock online, ") + readable(gone["date"])
    if text:
        note += pin_note(key, seen, hi)
    label = text or ("यहाँ दाम देखें" if hi else "Check price here")
    return (f'<a href="{escape(url, quote=True)}" rel="sponsored nofollow noreferrer">{label}</a>'
            f'<small class="cw-dated-store">{note}</small>')


# oppo.com/in K13 Turbo specs, read 23 Dec 2026: 50 MP main and 2 MP monochrome only.
OTHER_SKIPS = {
    "oppo|k13 turbo": ("you want an ultrawide camera; the second one is a 2 MP monochrome.",
                       "आपको अल्ट्रावाइड कैमरा चाहिए; दूसरा कैमरा सिर्फ़ 2 MP का मोनोक्रोम है।"),
}


def skip_reasons(card: dict, observed, value, *, hi: bool, limit: int = 2) -> str:
    """At most two confirmed limits, the ones buyers notice first."""
    number = lambda f: value(f) if type(value(f)) in (int, float) else None
    pixels = [int(x) for x in re.findall(r"\d+", str(value("display_resolution") or ""))]
    chip, panel = str(value("chipset") or ""), str(value("display_type") or "")
    short = min(pixels) if len(pixels) == 2 else None
    ram, storage = observed[1], observed[2]
    watts, battery, years, main = (number(f) for f in ("wired_charging_max_w", "battery_mah_typical", "security_support_years", "rear_main_mp"))
    found = []
    def add(test, en, hindi):
        if test:
            found.append(hindi if hi else en)
    add(ram <= 4, f"you keep many apps open ({ram} GB RAM)", f"आप कई ऐप साथ चलाते हैं ({ram} GB RAM)")
    add("6300" in chip, "you play heavy games (basic chip)", "आप भारी गेम खेलते हैं (साधारण चिप)")
    add(short and short < 1000, "you want a Full HD screen", "आपको Full HD स्क्रीन चाहिए")
    add(watts and watts <= 25, f"you need fast charging ({watts:g} W at most)" if watts else "", f"आपको तेज़ चार्जिंग चाहिए (ज़्यादा से ज़्यादा {watts:g} W)" if watts else "")
    add("lcd" in panel.casefold(), "you want an AMOLED screen", "आपको AMOLED स्क्रीन चाहिए")
    add(storage <= 64, "64 GB would fill up fast for you", "64 GB आपको कम पड़ेगा")
    add(battery and battery <= 5000, f"you want more than {battery:,} mAh" if battery else "", f"आपको {battery:,} mAh से बड़ी बैटरी चाहिए" if battery else "")
    add(battery and 5000 < battery < 6000, f"you want a 6,000 mAh or bigger battery" if battery else "", "आपको 6,000 mAh या बड़ी बैटरी चाहिए")
    add(str(value("ois") or "").casefold() == "no", "you shoot often in low light (no OIS)", "आप कम रोशनी में ज़्यादा फ़ोटो लेते हैं (OIS नहीं)")
    add(years and years <= 4, f"you want updates beyond {years:g} years" if years else "", f"आपको {years:g} साल से ज़्यादा अपडेट चाहिए" if years else "")
    written = {**OTHER_SKIPS, **{key: skip for key, _, _, skip, _ in PICKS}}.get(card["model_key"])
    if written:
        text = written[1 if hi else 0].rstrip("।.")
    elif found:
        text = (" या " if hi else ", or ").join(found[:limit])
    else:
        return ""
    return f'<small class="cw-skip"><b>{"न लें अगर" if hi else "Skip it if"}</b> {escape(text)}{"।" if hi else "."}</small>'


CSS = """<style>
#top-picks .cw-pick{border:1px solid #c1d8cb;border-inline-start:.35rem solid #2d6854;border-radius:.6rem;background:#fff;color:#142d38;padding:.8rem 1rem;margin:.8rem 0}
#top-picks .cw-pick h3{margin:.1rem 0 .3rem;font-size:1.2rem;line-height:1.3}
#top-picks .cw-role{margin:0;font-size:.85rem;font-weight:700;color:#1d5a45}
#top-picks .cw-pick p{margin:.35rem 0}
#top-picks .cw-pick-price{display:flex;flex-wrap:wrap;gap:.2rem .7rem;align-items:center;margin:.5rem 0}
#top-picks .cw-pick-price a{font-size:1.15rem;font-weight:700;min-height:44px;display:inline-flex;align-items:center}
#top-picks .cw-pick-price small br{display:block}
#top-picks .cw-pick-price small{color:#42555c}
#quality-ranking .cw-unified-table .cw-skip{margin-top:.35rem;color:#42555c;font-weight:400;font-size:.8rem}
@media(max-width:600px){
#quality-ranking .cw-unified-table :is(th,td):first-child:not([scope=row]){width:2.7rem!important;min-width:0!important}
#quality-ranking .cw-unified-table thead th:first-child{font-size:.8rem;white-space:nowrap}
#quality-ranking .cw-unified-table thead th:nth-child(2){width:auto!important}
#quality-ranking .cw-unified-table thead th:nth-child(3){width:5.4rem!important}
#quality-ranking .cw-unified-table thead th:nth-child(4){width:4.5rem!important}
}
</style>"""


def picks_html(ranked, *, name, phone_url, hi: bool) -> str:
    rows = {card["model_key"]: (card, observed) for _, card, observed, _ in ranked}
    cards = []
    for key, role, why, skip, charger in PICKS:
        if key not in rows:
            continue
        card, observed = rows[key]
        n = 1 if hi else 0
        colour = f" · {escape(observed[3])}" if observed[3] and amount(observed) else ""
        cards.append(
            f'<article class="cw-pick" data-model-key="{escape(key, quote=True)}"><p class="cw-role">{escape(role[n])}</p>'
            f'<h3><a href="{escape(phone_url(card), quote=True)}">{escape(name(card))}</a></h3>'
            f'<div class="cw-pick-price">{store_cell(observed, hi=hi, key=key)}<small>{observed[1]}/{observed[2]} GB{colour}</small></div>'
            f'<p>{escape(why[n])}</p><p><strong>{"न लें अगर" if hi else "Skip it if"}</strong> {escape(skip[n])}</p>'
            f'<p><strong>{"असली खर्च:" if hi else "Real cost:"}</strong> {escape(charger[n])}</p></article>')
    head = "₹30,000 से कम में हमारी 5 पसंद" if hi else "Our five picks under ₹30,000"
    note = ("हर फ़ोन अलग ज़रूरत के लिए है। हमने इन्हें ख़ुद चलाकर नहीं देखा; पसंद कंपनी के बताए स्पेक्स से है; जहाँ कंपनी चुप है, वहाँ 91mobiles जैसी साइट से। "
            "जहाँ दाम नहीं लिखा, वहाँ लिंक से आज का दाम देखें और ₹30,000 से कम हो तभी लें।" if hi else
            "Each one suits a different need. We have not used these phones ourselves; the picks come from the makers’ specifications, or from sites such as 91mobiles where a maker is silent. "
            "Where no amount is shown, open the link for today’s price and make sure it is still under ₹30,000.")
    return CSS + f'<section id="top-picks"><h2>{head}</h2><p>{note}</p>{"".join(cards)}</section>'

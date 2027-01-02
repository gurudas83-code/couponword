"""Small buyer tools. Inputs stay in the browser. No change to the offer/ranking pipeline."""
from __future__ import annotations

import re
import json
from pathlib import Path
from datetime import date, timedelta
from html import escape

from python.tv_retailer_quotes import retailer_quotes

ASSETS = '<link rel="stylesheet" href="/assets/buyer-tools.css?v=2"><script defer src="/assets/buyer-tools.js?v=4"></script>'

# Reviewed 29 December 2026. A phone's input rating is NOT an adapter rating.
# Lava is the Nilgiri Blue 3/64 pack, not the Kolar Gold listing.
PACKS = {
    "Samsung Galaxy F05": ("no", "https://www.flipkart.com/x/p/itm84a914081ab93?pid=MOBH4GTXZ9ZRQ3SU",
        "30 Dec 2026 · SM-E055FDBDINS · Twilight Blue 4/64 GB. Flipkart lists a USB-C to USB-C cable. Budget separately for a wall adapter. The phone accepts up to 25 W.",
        "30 दिसंबर 2026 · SM-E055FDBDINS · Twilight Blue 4/64 GB। Flipkart पर USB-C से USB-C केबल दर्ज है। अडैप्टर का खर्च अलग रखें। फ़ोन की सीमा 25 W है।"),
    "Redmi A3x": ("yes", "https://www.mi.com/in/product/redmi-a3x/specs/",
        "29 Dec 2026 · Xiaomi India lists an adapter and USB Type-C cable. The phone supports up to 10 W.",
        "29 दिसंबर 2026 · Xiaomi India की सूची में अडैप्टर और USB Type-C केबल हैं। फ़ोन 10 W तक लेता है।"),
    "Lava Bold N2 Lite": ("yes", "https://www.flipkart.com/lava-bold-n2-lite-nilgiri-blue-64-gb/p/itm7556929e81999?pid=MOBHNSAGMSGG9AN2",
        "30 Dec 2026 · LZG411 · Flipkart lists a charger and Type-C cable for Nilgiri Blue 3/64 GB. Check the pack if the seller or colour differs.",
        "30 दिसंबर 2026 · LZG411 · Flipkart पर Nilgiri Blue 3/64 GB के साथ चार्जर और Type-C केबल दर्ज हैं। दूसरे रंग या विक्रेता का पैक जाँचें।"),
}


def anchor(name):
    return "box-" + re.sub("[^a-z0-9]+", "-", name.lower().replace("+", " plus ")).strip("-")


def manual_listing(name, observed=None, today=None, *, max_age=7):
    """Only a like-for-like general listing can supply a dated fee or stock notice."""
    from python.phone_public_price_checks import CATALOGUE_CHECKS
    key = {"Samsung Galaxy F05": "samsung|galaxy f05", "Redmi A3x": "redmi|a3x",
           "Samsung Galaxy F16 5G": "samsung|galaxy f16 5g", "Lava Bold N2 Lite": "lava|bold n2 lite"}.get(name)
    if not key or key not in CATALOGUE_CHECKS:
        return None
    _, ram, size, colour, pid = CATALOGUE_CHECKS[key]
    label = f"{name} · {ram}/{size} GB · {colour}"
    for row in json.loads((Path(__file__).resolve().parents[1] / "data/guide_price_history.json").read_text("utf-8"))["series"]:
        if (row["store"], row["id"], row["item"]) != ("Flipkart", pid, label):
            continue
        as_of = today or date.today()
        stamp = max((d for d in row["seen"] if d <= as_of.isoformat()), default=None)
        if not stamp or (as_of - date.fromisoformat(stamp)).days > max_age:
            return None
        if observed and (observed[1:4] != (ram, size, colour) or observed[5:] != ("Flipkart", row["url"])
                         or observed[4] > stamp):
            return None
        if not row["url"].endswith("?pid=" + pid):
            continue
        return dict(date=stamp, amount=row["seen"][stamp], variant=label.split(" · ", 1)[1],
                    url=row["url"], pid=pid,
                    capacity=f"{ram} GB RAM / {size} GB",
                    notify=row.get("availability", {}).get(stamp) == "notify_only",
                    fee=row.get("protect_fees", {}).get(stamp), seller=row.get("sellers", {}).get(stamp, ""))


def guide_phone(phone, today=None, *, max_age=7):
    """Use the exact dated Flipkart pack in guide tables only. Leave the catalogue alone."""
    price = phone.get("p")
    if not price or phone.get("o") or len(price) < 4 or price[1] != "Flipkart":
        return phone
    listing = manual_listing(phone["n"], today=today, max_age=max_age)
    if not listing or price[2] > listing["date"] or price[3] != listing["capacity"]:
        return phone
    return dict(phone, p=[listing["amount"], price[1], listing["date"], *price[3:]],
                guide_listing=listing)


def history(topic, hi):
    """Never interpolate missing days or merge different variants or merchants."""
    from python.tv_dated_prices import format_tv_price
    doc = json.loads((Path(__file__).resolve().parents[1] / "data/guide_price_history.json").read_text("utf-8"))
    today = date.today()
    blocks = []
    for series in doc["series"]:
        if series["topic"] != topic:
            continue
        if topic == "budget" and hi and series["id"] == "MOBHNSAGKCHVH7ST":
            # The Hindi comparison covers Nilgiri Blue only. Gold is a separate English store card.
            continue
        checks = sorted((date.fromisoformat(d), v) for d, v in series["seen"].items())
        checks = [(d, v) for d, v in checks if 0 <= (today-d).days < 90]
        if not checks:
            continue
        show = lambda v: "₹" + format_tv_price(v)
        name = escape(series["item"] + " · " + series["store"])
        if series.get("availability", {}).get(str(checks[-1][0])) == "unavailable":
            name += " · डिलीवरी उपलब्ध नहीं थी" if hi else " · delivery unavailable at check"
        if series.get("availability", {}).get(str(checks[-1][0])) == "sold_out":
            name += " · आख़िरी जाँच में स्टॉक नहीं था" if hi else " · sold out at last check"
        status = series.get("availability", {}).get(str(checks[-1][0]))
        if status == "notify_only":
            name += " · सिर्फ़ Notify Me दिखा" if hi else " · Notify Me only"
        if status == "stock_alert":
            name += " · सिर्फ़ स्टॉक अलर्ट" if hi else " · stock alert only"
        if status == "offline_only":
            name += " · ऑनलाइन उपलब्ध नहीं था" if hi else " · unavailable online"
        url = escape(series["url"])
        lines = []
        for window in (30, 90):
            hits = [(d, v) for d, v in checks if (today-d).days < window]
            if not hits:
                continue
            prices = [v for d, v in hits]
            low, high = min(prices), max(prices)
            spread = show(low) if low == high else show(low) + " – " + show(high)
            lines.append((f"{window} दिन • {len(hits)} जाँच • " if hi else f"{window} days • {len(hits)} {'check' if len(hits) == 1 else 'checks'} • ") + spread)
        dates = ", ".join(f'<time datetime="{d}">{d}</time>' for d, _ in checks[-6:])
        blocks.append(f'<tr data-dated-price-row><th scope="row"><a href="{url}" rel="nofollow noopener noreferrer">{name}</a>'
                      + f'<br><small>{dates}</small></th><td>' + "<br>".join(lines) + "</td></tr>")
    if not blocks:
        return ""
    title = "30 और 90 दिन में दर्ज दाम" if hi else "Prices observed over 30 and 90 days"
    hint = ("सिर्फ़ दर्ज तारीखों के दाम हैं। बिना जाँच वाले दिनों का अनुमान नहीं लगाया है। स्टॉक और आपके PIN का दाम अलग हो सकता है।" if hi else
            "These ranges use recorded dates only. Missing days are not estimated. Stock and checkout prices can vary.")
    return f'<details class="cw-history"><summary>{title}</summary><p>{hint}</p>' + '<table class="cw-observed"><tbody>' + "".join(blocks) + "</tbody></table></details>"


def adapter_example(hi):
    if not 0 <= (date.today() - date(2027, 1, 2)).days <= 7:
        return ""
    url = "https://www.croma.com/samsung-25w-type-c-fast-charger-adapter-only-support-pd-3-pps-black-/p/306615"
    link = f'<a href="{url}" rel="nofollow noopener noreferrer">Croma · Samsung 25 W · 306615</a>'
    return (f'<p class="cw-small">{link} • 2 जनवरी 2027 को PIN 110001 पर Samsung EP-T251NBNGIN (USB-C PD PPS) ₹999 का दिखा। डिलीवरी का अनुमान 4 जनवरी था। केबल शामिल नहीं है। भुगतान से पहले पैक का कोड और डिलीवरी शुल्क मिलाएँ।</p>' if hi else
            f'<p class="cw-small">{link} • Samsung EP-T251NBNGIN (USB-C PD PPS) was ₹999 for PIN 110001 on 2 Jan 2027. Croma estimated delivery on 4 Jan. No cable included. Check the pack code and shipping fee before paying.</p>')


def box_panel(hi, phones, confirmed):
    def t(en, hin):
        return hin if hi else en
    rest = sorted((p for p in phones if p["n"] not in confirmed), key=lambda p: p["n"])
    pending = "".join(f'<option value="{escape(p["n"])}"></option>' for p in rest)
    return (ASSETS + '<div class="cw-buyer" id="box-result" hidden><div id="box-match"></div>'
            '<div class="cw-inputs">'
            f'<label>{t("Phone price (₹)", "फ़ोन का दाम (₹)")}<input id="cb-phone" type="number" inputmode="numeric" min="1"></label>'
            f'<label>{t("Extra adapter / cable (₹)", "अलग अडैप्टर या केबल (₹)")}<input id="cb-extra" min="0" inputmode="numeric" type="number" placeholder="{t("Enter 0 if reusing", "पुराना चले तो 0 भरें")}"></label></div>'
            '<output id="cb-total" aria-live="polite"></output>'
            + t("<small>Phone and charger subtotal. Add delivery and any separate store fee at checkout.</small>",
                "<small>यह फ़ोन और चार्जर का जोड़ है। डिलीवरी और अलग स्टोर फ़ीस चेकआउट पर जोड़ें।</small>") + '</div>'
            f'<datalist id="cb-pending">{pending}</datalist>'
            + (f'<p class="cw-small">{t(f"All {len(phones)} model names are searchable. For {len(rest)} the pack is still unverified.", f"सभी {len(phones)} मॉडल के नाम खोज सकते हैं। इनमें {len(rest)} के बॉक्स की पुष्टि बाकी है।")}</p>' if rest else ""))


def budget_tools(observations):
    options = []
    for name, row in observations.items():
        if name not in PACKS:
            continue
        amount, ram, storage, _, checked, *_ = row
        # An expired observation is never prefilled as a current quote.
        age = (date.today() - date.fromisoformat(checked)).days
        preset = str(int(amount)) if 0 <= age <= 7 else ""
        listing = manual_listing(name, row)
        if listing and listing["notify"]:
            preset = ""
            checked += " · Flipkart पर सिर्फ़ Notify Me दिखा। "
        options.append(f'<option data-amount="{preset}" data-date="{escape(checked)}" data-box="{PACKS[name][0]}" value="{anchor(name)}">{escape(name)} · {ram}/{storage} GB</option>')
    if not options:
        return ""
    return ASSETS + f"""<section class="cw-buyer" id="phone-total">
<h3>चार्जर, फ़ीस और डिलीवरी समेत क्या फ़ोन ₹10,000 से कम है?</h3>
<p>कार्ड, कैशबैक और एक्सचेंज की छूट न घटाएँ। चेकआउट पर अलग से लगी फ़ीस जोड़ें। दाम में शामिल हो तो उसे दोबारा न जोड़ें।</p>
<label>फ़ोन चुनें<select id="bp-model">{''.join(options)}</select></label>
<p id="bp-proof"></p><div id="bp-example">{adapter_example(True)}</div>
<div class="cw-inputs">
<label>फ़ोन (₹)<input id="bp-phone" type="number" inputmode="numeric" min="1"></label>
<label>अलग चार्जर (₹)<input id="bp-extra" type="number" inputmode="numeric" min="0" placeholder="पुराना चले तो 0"></label>
<label>स्टोर फ़ीस (₹)<input id="bp-store-fee" type="number" inputmode="numeric" min="0" placeholder="न लगे तो 0"></label>
<label>डिलीवरी (₹)<input id="bp-delivery" type="number" inputmode="numeric" min="0" placeholder="मुफ़्त हो तो 0"></label>
</div><output id="bp-total" aria-live="polite"></output>
<p><a id="bp-link" href="/hi/guides/charger-in-box/">इस फ़ोन के डिब्बे की जानकारी देखें</a></p>
<details id="4g-or-5g"><summary>माता-पिता, पढ़ाई या वीडियो के लिए कौन सा फ़ोन?</summary>
<p>कॉल, WhatsApp और UPI के लिए घर पर अपने SIM का 4G नेटवर्क जाँचें। Galaxy F05 में अलग अडैप्टर और स्टोर फ़ीस भी जोड़ें। पढ़ाई के वीडियो या बहुत फ़ोटो रखनी हों तो Redmi A3x के 128 GB काम आ सकते हैं, बशर्ते आपके PIN पर स्टॉक मिले। ज़्यादा स्टोरेज का मतलब बेहतर कैमरा नहीं है।</p>
<p>5G ज़रूरी हो तो स्टॉक में मौजूद सही वेरिएंट का कुल दाम देखें। ऊपर दिया 5G विकल्प इस बजट से ऊपर है।</p></details>
{history("budget", True)}
</section>"""


def price_note(name, hi):
    if name == "Samsung Galaxy F16 5G" and hi:
        return ('<p class="cw-pack">Bling Black 4/128 GB में केबल दर्ज है। अडैप्टर की पुष्टि करें। '
                '<a href="/hi/guides/charger-in-box/#box-samsung-galaxy-f16-5g">बॉक्स सूची देखें</a></p>')
    if name not in PACKS:
        return ""
    prefix = "/hi" if hi else ""
    label = "डिब्बे की सूची देखें" if hi else "Check box contents"
    return (f'<p class="cw-pack">{PACKS[name][3 if hi else 2]} '
            f'<a href="{prefix}/guides/charger-in-box/#{anchor(name)}">{label}</a></p>')


def guide_tv_quote(item, series, today=None):
    """Use only matching public observations, never a PIN quote or another screen size."""
    q = retailer_quotes(item)
    url = q.get("flipkart", "")
    if not url or q.get("pin") or q.get("available_at_check") is False:
        return q
    cutoff = (today or date.today()).isoformat()
    for row in series:
        if (row.get("topic") not in ("TV", "calculator") or row.get("store") != "Flipkart"
                or row.get("size") != item["size"] or row.get("item") != f'{item["brand"]} {item["code"]}'
                or row.get("url") != url or not url.endswith("?pid=" + row["id"])):
            continue
        stamp = max((d for d in row["seen"] if q.get("date", "") <= d <= cutoff), default=None)
        if stamp:
            if row.get("availability", {}).get(stamp) in ("sold_out", "notify_only", "unavailable", "offline_only"):
                return dict(q, available_at_check=False)
            return dict(q, date=stamp, flipkart_price=row["seen"][stamp],
                        protect_fee=row.get("protect_fees", {}).get(stamp))
    return q


def tv_cost(hi):
    def t(en, hin):
        return hin if hi else en
    source = "https://www.samsung.com/in/tvs/uhd-4k-tv/ue81a-43-inch-crystal-4k-uhd-smart-tv-ua43ue81afulxl/"
    series = json.loads((Path(__file__).resolve().parents[1] / "data/guide_price_history.json").read_text("utf-8"))["series"]
    q = guide_tv_quote({"brand": "Samsung", "code": "UA43UE81AFULXL", "size": 43}, series)
    price = ""
    notes = ""
    if q.get("flipkart", "").endswith("pid=TVSHBCDQGHZKDQHN"):
        fee = q.get("protect_fee")
        if fee is not None:
            subtotal = q["flipkart_price"] + fee
            notes = t(f"Flipkart showed a separate ₹{fee} Protect Promise Fee, bringing the subtotal to ₹{subtotal:,} before delivery. ",
                      f"Flipkart की ₹{fee} Protect Promise फ़ीस जोड़कर ₹{subtotal:,} बनते हैं। डिलीवरी अलग जाँचें। ")
        if fee is not None and q["date"] in ("2026-12-30", "2026-12-31", "2027-01-01", "2027-01-02"):
            notes += t("The installer offers one wall mount or one table stand at no extra charge. Confirm with the seller. ",
                       "इंस्टॉलेशन में वॉल माउंट या टेबल स्टैंड में से एक मुफ़्त लिखा है। विक्रेता से पुष्टि करें। ")
    if q.get("flipkart_price") and q.get("available_at_check") is not False and timedelta(0) <= date.today() - date.fromisoformat(q["date"]) <= timedelta(days=7):
        price = ('<table class="cw-observed"><tbody><tr data-dated-price-row><th scope="row">'
                 f'<a href="{escape(q["flipkart"])}" rel="sponsored nofollow noopener noreferrer">Samsung UA43UE81AFULXL · Flipkart</a>'
                 f'<br><time datetime="{q["date"]}">{q["date"]}</time></th><td>₹{q["flipkart_price"]:,}<br>'
                 + notes + t("Recheck stock for your PIN.", "अपने PIN पर स्टॉक जाँचें।") + "</td></tr></tbody></table>")
    d = "/hi" if hi else ""
    labels = [t("TV (₹)", "TV (₹)"), t("Stand or mount (₹)", "स्टैंड या माउंट (₹)"), t("Installation & delivery (₹)", "फ़िटिंग व डिलीवरी (₹)"), t("Soundbar (₹)", "साउंडबार (₹)"), t("Store fees (₹)", "स्टोर फ़ीस (₹)")]
    fields = "".join(f'<label>{label}<input type="number" inputmode="numeric" id="tv-bill-{i}" min="{int(i == 0)}" placeholder="{t("Price", "दाम") if not i else "0"}"></label>' for i, label in enumerate(labels))
    return ASSETS + f"""<section class="cw-buyer" id="cw-42-compare">
<h2>{t("42-inch OLED or 43-inch LED for the same space?", "उसी जगह पर 42 इंच OLED लें या 43 इंच LED?")}</h2>
<p>{t("For DTH and everyday viewing, compare the 43-inch LED first. For a console, check the exact 4K input mode on the 42-inch OLED.", "DTH और रोज़ के कार्यक्रमों के लिए 43 इंच LED से तुलना शुरू करें। गेमिंग के लिए 42 इंच OLED पर सही 4K इनपुट मोड जाँचें।")}</p>
<p>LG OLED42C6PLA · 93.2 cm<br><a href="{source}">Samsung UA43UE81AFULXL</a> · 96.75 cm</p>
{price}
<p>{t("Between two cabinets 100 cm apart, total width left is 6.8 cm and 3.25 cm respectively, before ventilation. Check the manual and stand separately.", "100 सेमी चौड़ी जगह में क्रम से कुल 6.8 और 3.25 सेमी बचते हैं। ये वेंटिलेशन से पहले के नाप हैं। स्टैंड और हवा की जगह मैनुअल से जाँचें।")}</p>
<p><a href="{d}/tvs/43-inch/">{t("Compare 43-inch alternatives", "43 इंच के दूसरे मॉडल देखें")}</a></p>
<details><summary>{t("Try a spreadsheet on 42 and 48 inches", "42 और 48 इंच पर अक्षर कैसे जाँचें?")}</summary>
<p>{t("Open the same 4K sheet at 100%, 125% and 150% scaling on both screens. Measure 60, 75 and 90 cm from eye to screen. Read the centre and the last column without leaning. Then try subtitles and a dark scene in daylight. This is a shop test you can do, not a hands-on score.", "दोनों स्क्रीन पर एक ही 4K शीट 100%, 125% और 150% स्केलिंग पर खोलें। आँख से स्क्रीन की 60, 75 और 90 सेमी दूरी नापें। बिना झुके बीच और आख़िरी कॉलम पढ़ें। दिन में सबटाइटल और गहरे रंग का सीन भी देखें। यह दुकान में ख़ुद करने का टेस्ट है।")}</p></details>
<details><summary>{t("What will installation and sound cost in total?", "लगाने और साउंडबार के साथ कितना खर्च होगा?")}</summary>
<p>{t("Use your checkout quote. Blank extras count as zero. Skip anything bundled with the TV.", "चेकआउट का दाम भरें। खाली अतिरिक्त खर्च शून्य माने जाएँगे। जो चीज़ दाम में शामिल है उसे दोबारा न जोड़ें।")}</p>
<div class="cw-inputs">{fields}</div><output id="tv-all-in" aria-live="polite"></output></details>
{history("TV", hi)}
</section>"""

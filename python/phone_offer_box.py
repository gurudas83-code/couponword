"""What a buyer can really save on this phone, said plainly at the top of its price panel.

There is no coupon code on file for any phone, so the box says that first and
never shows an empty "copy" button. Amounts come only from the bank terms in
data/india_store_offer_notes.json, each with its minimum order, channel and last
day. An offer leaves the page after that day, at build time and in the browser.
"""
from __future__ import annotations

import re
from datetime import date, datetime, time, timedelta
from html import escape

from python.product_launch_prices import inr
from python.product_store_offer_notes import IST, load

# The bank terms on oneplus.in and mi.com were opened again on this day and still matched our rows.
CHECKED = "2026-12-25"
# (store, sale, last day, source)
SALE = ("Flipkart", "Year End Sale", "2026-12-30",
        "https://www.digit.in/news/mobile-phones/flipkart-year-end-sale-2026-nothing-phone-4a-to-poco-x8-pro-max-android-smartphones-worth-checking-out-under-rs-50000.html")
WHERE = {
    "oneplus": ("Works on OnePlus.in, Amazon and at big stores such as Croma and Reliance Digital, not on Flipkart. A 3-month EMI does not count.",
                "OnePlus.in, Amazon और Croma, Reliance Digital जैसी बड़ी दुकानों पर मिलता है, Flipkart पर नहीं। 3 महीने की EMI पर नहीं मिलता।"),
    "mi": ("Works only at Xiaomi’s authorised sellers.", "सिर्फ़ Xiaomi के अधिकृत विक्रेताओं पर मिलता है।"),
}


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _day(value: str, hi: bool) -> str:
    from python.phone_fact_pages import day
    return day(value, True) if hi else f"{date.fromisoformat(value):%-d %b %Y}"


def _expiry(value: str) -> int:
    return int(datetime.combine(date.fromisoformat(value) + timedelta(days=1), time.min, IST).timestamp())


def offers(name: str, today: date) -> list[dict]:
    rows = (load().get(("phone", _slug(name))) or {}).get("bank", [])
    return [r for r in rows if date.fromisoformat(r["start"]) <= today <= date.fromisoformat(r["end"])]


PAY = {"credit-emi": ("credit card EMI", "क्रेडिट कार्ड EMI"), "card-emi": ("card EMI", "कार्ड EMI"), "emi": ("EMI", "EMI"),
       "credit-full": ("credit card, paid in full", "क्रेडिट कार्ड से पूरा भुगतान")}


def _offer(row: dict, hi: bool) -> str:
    amounts = {v["discount"] for v in row["variants"]}
    money = inr(max(amounts))
    if len(amounts) > 1:
        money = f"{money} तक" if hi else f"up to {money}"
    link = f'<a href="{escape(row["url"], quote=True)}" rel="nofollow noopener noreferrer">{"शर्तें" if hi else "terms"}</a>'
    return (f'<li data-cw-bank-expiry="{_expiry(row["end"])}"><strong>{money} {"की छूट" if hi else "off"}</strong> · '
            f'{row["issuer"]} {PAY[row["payment"]][int(hi)]} · {link}</li>')


def _limits(rows: list[dict], price, hi: bool) -> str:
    """Minimum order, where it works and the last day, once for all the offers above it."""
    minimum: dict[str, int] = {}
    for v in (v for r in rows for v in r["variants"]):
        minimum[v["variant"]] = max(v["minimum"], minimum.get(v["variant"], 0))
    each = ", ".join(f"{escape(k)}: {inr(v)}" for k, v in minimum.items())
    end = min(r["end"] for r in rows)
    note = ""
    if price and price[1] != "Amazon" and price[0] < min(minimum.values()):
        note = (f' {escape(price[1])} पर हमारा देखा {inr(price[0])} का दाम इससे कम है, इसलिए वहाँ यह छूट नहीं लगेगी।' if hi else
                f' The {inr(price[0])} we saw on {escape(price[1])} is below that minimum, so this offer would not apply there.')
    where = WHERE[rows[0]["scope"]][int(hi)]
    if hi:
        return f'<p><strong>कम से कम ऑर्डर:</strong> {each}।{note}</p><p><strong>कहाँ:</strong> {where} आख़िरी दिन <time datetime="{end}">{_day(end, hi)}</time>।</p>'
    return f'<p><strong>Minimum order:</strong> {each}.{note}</p><p><strong>Where:</strong> {where} Last day <time datetime="{end}">{_day(end, hi)}</time>.</p>'


def box(row: dict, hi: bool, today: date | None = None) -> str:
    today = today or datetime.now(IST).date()
    found, price = offers(row["n"], today), row.get("p")
    seen = f'<time datetime="{CHECKED}">{_day(CHECKED, hi)}</time>'
    code = ("<strong>कूपन कोड:</strong> इस फ़ोन का कोई चालू कोड हमारे पास नहीं है।" if hi else
            "<strong>Coupon code:</strong> we have no working code for this phone.")
    items, limits = [], ""
    if found:
        code += " नीचे की छूट बिना कोड के मिलती है।" if hi else " The savings below need no code."
        items, limits = [_offer(r, hi) for r in found], _limits(found, price, hi)
        how = ("<strong>कैसे मिलेगा:</strong> पैसे देते समय ऊपर लिखा कार्ड और तरीका चुनें। कुल दाम घटा दिखे, तभी आगे बढ़ें, और EMI लें तो ब्याज व फ़ीस भी जोड़ें।" if hi else
               "<strong>How to get it:</strong> choose the card and method above when you pay. Go ahead only once the total drops, and add interest and fees if you take EMI.")
        head = f"बचत का सीधा हिसाब · {seen} को जाँचा" if hi else f"Ways to save · checked {seen}"
    else:
        store, sale, last, source = SALE
        if price and price[1] == store and today <= date.fromisoformat(last):
            end = f'<time datetime="{last}">{_day(last, hi)}</time>'
            items = [f'<li data-cw-bank-expiry="{_expiry(last)}">' + (
                f'<strong>{store} {sale}</strong> {end} तक है। कार्ड की छूट हर फ़ोन पर अलग है; इस फ़ोन की रकम हमने पक्की नहीं की है। <a href="{source}" rel="nofollow noopener noreferrer">Digit</a>' if hi else
                f'<strong>{store} {sale}</strong> runs until {end}. Card discounts differ by phone; we have not confirmed an amount for this one. <a href="{source}" rel="nofollow noopener noreferrer">Digit</a>') + "</li>"]
        how = ("<strong>छूट कैसे देखें:</strong> दुकान के पेज पर “Bank offers” खोलें और अपना कार्ड मिलाएँ। छूट वही मानें जो ऑर्डर के कुल दाम में घटी दिखे।" if hi else
               "<strong>How to check:</strong> open “Bank offers” on the store page and look for your card. Count only a discount that shows in the order total.")
        head = "कूपन और बैंक छूट" if hi else "Coupons and bank offers"
    return (f'<div role="group" class="pc-offers{" pc-saves" if found else ""}" aria-label="{"कूपन और बैंक छूट" if hi else "Coupons and bank offers"}"><h3>{head}</h3><p>{code}</p>'
            + (f'<ul>{"".join(items)}</ul>' if items else "") + limits + f"<p>{how}</p></div>")

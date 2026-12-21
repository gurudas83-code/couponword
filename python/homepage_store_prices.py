"""Homepage-only dated listings. Match RAM/storage, identify colour, never net offers."""
from datetime import date, datetime
from functools import lru_cache
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
import json
import re

from python.product_launch_prices import inr, load_prices
from python.product_store_offer_notes import load as saved_notes, IST, PAYMENT

FILE = Path(__file__).resolve().parents[1] / "data" / "homepage_store_prices.json"
HOSTS = {
    "Flipkart": "www.flipkart.com", "Croma": "www.croma.com",
    "BigBasket": "www.bigbasket.com", "Reliance Digital": "www.reliancedigital.in",
    "Vijay Sales": "www.vijaysales.com", "LG India": "www.lg.com", "OnePlus India": "www.oneplus.in", "vivo India": "shop.vivo.com",
}
LINK_ONLY = {"Amazon", "BigBasket", "Croma", "Reliance Digital", "Vijay Sales"}
PATH_HINTS = {
    "Flipkart": "/p/", "Croma": "/p/", "BigBasket": "/pd/",
    "Reliance Digital": "/product/", "Vijay Sales": "/p/", "LG India": "/in/tv-soundbars/", "OnePlus India": "/oneplus-n6-lite", "vivo India": "/in/product/",
}


def memory(value):
    m = re.search(r"(\d+)\s*(?:GB)?\s*(?:RAM)?\s*[/+]\s*(\d+)\s*GB\b", str(value or ""), re.I)
    return tuple(map(int, m.groups())) if m else None


@lru_cache(maxsize=1)
def records():
    rows = json.loads(FILE.read_text(encoding="utf-8"))
    for key, record in rows.items():
        for r in record.get("stores", []):
            store, variant, amount, url, day, status = r
            u = urlsplit(url)
            if (u.scheme != "https" or u.netloc != HOSTS.get(store) or PATH_HINTS[store] not in u.path
                    or not variant or (amount is not None and (type(amount) is not int or amount <= 0))
                    or (amount is None and not status)):
                raise ValueError(f"Invalid homepage evidence for {key}: {store}")
            date.fromisoformat(day)
        for r in record.get("launch", []):
            variant, amount, url, qualifier = r
            if not variant or type(amount) is not int or amount <= 0 or urlsplit(url).scheme != "https":
                raise ValueError(f"Invalid launch evidence for {key}")
        for r in record.get("exchange", []):
            store, url, qualifier = r
            if urlsplit(url).netloc != HOSTS.get(store) or urlsplit(url).scheme != "https":
                raise ValueError(f"Invalid exchange source for {key}")
    return rows


@lru_cache(maxsize=1)
def manufacturer_rows():
    return {path: r for r in load_prices() for path in r["routes"]}


def render(key, *, variant=None, slug="", route="", amazon="", primary=None, others=(), today=None):
    """More buying evidence for a card, independent of its original dated quote."""
    today = today or datetime.now(IST).date()
    record = records().get(key, {})
    tv = key.startswith("tv:")
    matched = lambda label: tv or variant is None or memory(label) == variant
    raw = list(others) + list(record.get("stores", []))
    evidence = saved_notes().get(("tv" if tv else "phone", key[3:] if tv else slug), {})
    for r in evidence.get("prices", []):
        raw.append((r["store"], r["variant"], r["amount"], r["url"], r["checked"], f'PIN {r["pin"]}'))
    kept, visible, seen = [], [], set()
    quoted_stores = {primary[0]} if primary else set()
    for store, label, amount, url, day, status in sorted(raw, key=lambda r: r[4], reverse=True):
        if store in LINK_ONLY:
            amount = None
            status = "Check the linked store; price not displayed here."
        if (store not in HOSTS or not matched(label) or date.fromisoformat(day) > today
                or (store, amount) == primary or (store, str(amount), label.casefold()) in seen):
            continue
        seen.add((store, str(amount), label.casefold()))
        quoted_stores.add(store)
        value = inr(amount) if amount is not None else "Check price at store"
        extra = f" · {escape(status)}" if status else ""
        if amount is not None:
            visible.append(f'<li><strong class="cw-front-amount">{value}</strong> · <a href="{escape(url)}">{escape(store)}</a>'
                           f'<span class="cw-front-store-note">{escape(label)} · <time datetime="{day}">{day}</time>{extra}</span></li>')
        else:
            kept.append(f'<li><a href="{escape(url)}">{escape(store)}</a> · {value} · {escape(label)} · '
                        f'<time datetime="{day}">{day}</time>{extra}</li>')

    launch = list(record.get("launch", []))
    row = manufacturer_rows().get(route)
    if row and not launch:
        launch = [(v["label"], v["inr"], row["source"], "") for v in row["variants"]]
    launch_lines = [f'<li><strong>India launch:</strong> <strong class="cw-front-amount">{inr(amount)}</strong> · {escape(label)} · '
                    f'<a href="{escape(url)}">Manufacturer announcement</a>'
                    + (f' · {escape(q)}' if q else "") + '</li>'
                    for label, amount, url, q in launch if matched(label)]

    bank = []
    for b in evidence.get("bank", []):
        if not (date.fromisoformat(b["start"]) <= today <= date.fromisoformat(b["end"])):
            continue
        for v in b["variants"]:
            if not matched(v["variant"]):
                continue
            from datetime import time, timedelta
            deadline = int(datetime.combine(date.fromisoformat(b["end"])+timedelta(days=1), time.min, IST).timestamp())
            exclusions = ""
            if b["scope"] == "oneplus" and b["issuer"] == "HDFC":
                exclusions = " · online 3-month EMI excluded"
            if b["scope"] == "oneplus" and b["issuer"] == "ICICI":
                exclusions = " · Amazon Pay ICICI and corporate/business cards excluded"
            bank.append(f'<li data-cw-bank-expiry="{deadline}"><strong>Bank:</strong> <strong class="cw-front-amount">{inr(v["discount"])}</strong> · '
                        f'{escape(b["issuer"])} {escape(PAYMENT[b["payment"]][0])} · minimum {inr(v["minimum"])} '
                        f'· verify participating stores · through {b["end"]} IST{exclusions} · <a href="{escape(b["url"])}">Terms</a></li>')
    exchange = [f'<li><strong>Exchange:</strong> <a href="{escape(url)}">{escape(store)} device quote</a> · '
                f'Depends on the old model, condition and delivery PIN; no amount included. {escape(qualifier)}</li>'
                for store, url, qualifier in record.get("exchange", [])]
    for merchant in ("Flipkart", "Croma"):
        if merchant not in quoted_stores:
            kept.append(f"<li>{merchant}: no price displayed for this configuration.</li>")
    if amazon:
        kept.append(f'<li><a href="{escape(amazon)}" rel="sponsored nofollow">Check price on Amazon</a> · price not verified here</li>')
    else:
        kept.append('<li>Amazon: check the retailer link; no price verified here.</li>')
    if not launch_lines:
        launch_lines.append('<li>India launch price for this configuration: not verified.</li>')
    bank_html = ('<li class="cw-conditional-bank"><ul>' + "".join(bank) + "</ul></li>"
                 if bank else "<li>Bank offer: not verified here.</li>")
    if not exchange:
        exchange.append('<li>Exchange: no quote verified; check with the store for your old device.</li>')
    front = '<ul class="cw-front-store-list" aria-label="Dated retailer prices">' + "".join(visible) + "</ul>" if visible else ""
    return (front + '<details class="cw-home-store-evidence"><summary>Other store prices, launch &amp; offers</summary>'
            '<ul>' + "".join(kept+launch_lines) + bank_html + "".join(exchange) + '</ul>'
            '<small>Dated listings, not checkout totals. Choose one eligible bank offer; no stacking or automatic deduction.</small></details>')

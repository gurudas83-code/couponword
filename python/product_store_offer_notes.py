"""Exact dated merchant listings and limited-time bank terms, not offer rankings."""
from datetime import date, datetime, time, timedelta
from functools import lru_cache
from html import escape as esc
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from python.product_launch_prices import inr

FILE = Path(__file__).resolve().parents[1] / "data/india_store_offer_notes.json"
IST = ZoneInfo("Asia/Kolkata")
ROUTE = re.compile(r"/(?:phones|tvs|accessories)/(?:[a-z0-9-]+/)+")
BANK_SCOPES = {"oneplus": "www.oneplus.in", "mi": "www.mi.com"}
STORE_HOSTS = {"Croma": "www.croma.com"}
PAYMENT = {
    "credit-emi": ("credit card EMI", "क्रेडिट कार्ड EMI"),
    "card-emi": ("credit/debit card EMI", "क्रेडिट/डेबिट कार्ड EMI"),
    "credit-full": ("credit card, full payment", "क्रेडिट कार्ड से पूरा भुगतान"),
    "emi": ("eligible EMI, not full payment", "योग्य EMI, पूरा भुगतान नहीं"),
}

def _source(value, hostname, prefix):
    url = urlsplit(value)
    return (url.scheme == "https" and url.netloc == hostname and
            url.path.startswith(prefix) and not url.query and not url.fragment)

def _positive(value):
    return type(value) is int and value > 0

@lru_cache(maxsize=1)
def load():
    data = json.loads(FILE.read_text(encoding="utf-8"))
    notes = {}
    seen = set()
    for section in ("prices", "bank"):
        for row in data[section]:
            kind, key, detail = map(row.get, ("kind", "key", "detail"))
            if kind not in ("phone", "tv", "earbuds") or not re.fullmatch(r"[A-Za-z0-9-]+", key or ""):
                raise ValueError("Exact catalogue key required")
            if detail is not None and not ROUTE.fullmatch(detail):
                raise ValueError("Invalid existing detail route")
            card = notes.setdefault((kind, key), {"detail": detail, "prices": [], "bank": []})
            if card["detail"] != detail:
                raise ValueError("Conflicting exact detail route")
            if section == "prices":
                host = STORE_HOSTS.get(row["store"])
                if not host or not _source(row["url"], host, "/") or not re.search(r"/p/\d+$", urlsplit(row["url"]).path):
                    raise ValueError("Only verified retailer product URLs are allowed")
                if not _positive(row["amount"]) or not row["variant"].strip() or not re.fullmatch(r"[1-9]\d{5}", row["pin"]):
                    raise ValueError("Positive INR, exact variant and observed delivery PIN required")
                date.fromisoformat(row["checked"])
                signature = (section, kind, key, row["store"], row["variant"])
            else:
                scope, terms = row["scope"], row["url"]
                prefix = "/terms-and-conditions/" if scope == "oneplus" else "/in/support/terms/"
                if scope not in BANK_SCOPES or not _source(terms, BANK_SCOPES[scope], prefix):
                    raise ValueError("First-party bank terms URL required")
                if row["issuer"] not in {"HDFC", "ICICI"} or row["payment"] not in PAYMENT:
                    raise ValueError("Bank and payment eligibility required")
                if not (date.fromisoformat(row["start"]) <= date.fromisoformat(row["end"])):
                    raise ValueError("Invalid bank-offer window")
                variants = row["variants"]
                if not variants or len({v["variant"] for v in variants}) != len(variants) or any(
                    not v["variant"].strip() or not _positive(v["discount"]) or
                    not _positive(v["minimum"]) or v["discount"] >= v["minimum"]
                    for v in variants
                ):
                    raise ValueError("Each variant requires a valid benefit and minimum order value")
                signature = (section, kind, key, row["issuer"], scope, row["payment"])
            if signature in seen:
                raise ValueError("Duplicate product note")
            seen.add(signature)
            card[section].append(row)
    return notes

def notes_html(kind, key, *, hindi=False, today=None, compact=False):
    card = load().get((kind, key))
    if not card:
        return ""
    today = today or datetime.now(IST).date()
    def t(en, hi):
        return hi if hindi else en
    listings = []
    for r in card["prices"]:
        if date.fromisoformat(r["checked"]) > today:
            continue
        unavailable = ""
        if kind == "tv" and r.get("available_at_check") is False:
            unavailable = t(" · Unavailable then", " · तब उपलब्ध नहीं था")
        if compact:
            listings.append(
                f'<p class="cw-extra-listing">{inr(r["amount"])} · '
                f'<a href="{esc(r["url"])}">{esc(r["store"])}</a> · '
                f'<time datetime="{r["checked"]}">{r["checked"]}</time> · PIN {r["pin"]}{unavailable}</p>'
            )
            continue
        listings.append(
            f'<p class="cw-extra-listing"><strong>{t("Store listing", "दुकान की लिस्टिंग")}: '
            f'{inr(r["amount"])}</strong> · {esc(r["variant"])} · '
            f'<a href="{esc(r["url"])}">{esc(r["store"])}</a> · '
            f'<time datetime="{r["checked"]}">{r["checked"]}</time> · PIN {r["pin"]}{unavailable}. '
            f'{t("Before bank discounts; verify your PIN and checkout total.", "बैंक छूट से पहले। अपना PIN और चेकआउट का कुल जाँचें।")}</p>'
        )
    if compact:
        return "".join(listings)
    bank = []
    for r in card["bank"]:
        start, end = (date.fromisoformat(r[k]) for k in ("start", "end"))
        if not start <= today <= end:
            continue
        terms = (
            t("OnePlus.in, Amazon India and eligible retail stores", "OnePlus.in, Amazon India और योग्य रिटेल स्टोर")
            if r["scope"] == "oneplus" else
            t("Eligible Xiaomi channels only; check the terms", "सिर्फ़ Xiaomi के योग्य बिक्री चैनल; शर्तें देखें")
        )
        if r["scope"] == "mi" and r["issuer"] == "ICICI":
            terms += t("; Amazon Pay ICICI card excluded", "; Amazon Pay ICICI कार्ड शामिल नहीं")
        variants = "".join(
            f'<li>{esc(v["variant"])}: <b>{inr(v["discount"])}</b> · '
            f'{t("minimum transaction", "न्यूनतम लेनदेन")} {inr(v["minimum"])}</li>'
            for v in r["variants"]
        )
        deadline = int(datetime.combine(end + timedelta(days=1), time.min, IST).timestamp())
        bank.append(
            f'<li data-cw-bank-expiry="{deadline}"><strong>{r["issuer"]} · '
            f'{esc(PAYMENT[r["payment"]][1 if hindi else 0])}</strong> · {esc(terms)}.'
            f'<ul>{variants}</ul><a href="{esc(r["url"])}">'
            f'{t("Bank-offer terms", "बैंक ऑफर की शर्तें")}</a> · '
            f'{t("Valid through", "ऑफर की आखिरी तारीख")} <time datetime="{end}">{end}</time> IST</li>'
        )
    bank_html = (
        f'<details class="cw-conditional-bank"><summary><strong>{t("Bank offers (conditional)", "बैंक ऑफर (शर्तों के साथ)")}</strong></summary>'
        f'<p>{t("These benefits are separate from listed prices. Select the offer at payment and check fees; offers are not added together.", "ये फायदे लिस्टिंग के भाव से अलग हैं। भुगतान पर ऑफर चुनें और शुल्क देखें। छूटों को जोड़ा नहीं गया है।")}</p>'
        f'<ul>{"".join(bank)}</ul></details>'
    ) if bank else ""
    return "".join(listings) + bank_html

def publish_details_and_expiry(output):
    # Existing exact detail routes only. No new URLs, sitemap, ranking, or JSON-LD.
    for (kind, key), card in load().items():
        if not (route := card["detail"]):
            continue
        for path in (route, "/hi" + route):
            file = output / path.strip("/") / "index.html"
            if not file.is_file():
                continue
            content = file.read_text(encoding="utf-8")
            if "<meta http-equiv=\"refresh\"" in content or 'class="cw-product-store-notes"' in content:
                continue
            block = notes_html(kind, key, hindi=path.startswith("/hi/"))
            if block:
                label = "दर्ज कीमत और बैंक ऑफर" if path.startswith("/hi/") else "Store prices and bank offers"
                insertion = f'<section class="cw-product-store-notes" aria-label="{label}"><h2>{label}</h2>{block}</section>'
                hit = "</main>" if "</main>" in content else "</body>"
                file.write_text(content.replace(hit, insertion + hit, 1), encoding="utf-8")

    # Re-check validity on any cached/static page, not just on the day it was built.
    paths = ("/phones/all/", "/tvs/", "/hi/tvs/") + tuple(
        r for card in load().values() if card["detail"] and card["bank"]
        for r in (card["detail"], "/hi" + card["detail"])
    )
    script = '<script defer src="/assets/expire-bank-offers.js"></script>'
    for route in set(paths):
        file = output / route.strip("/") / "index.html"
        if file.is_file():
            content = file.read_text(encoding="utf-8")
            if "data-cw-bank-expiry=" in content and script not in content:
                file.write_text(content.replace("</head>", script + "</head>", 1), encoding="utf-8")

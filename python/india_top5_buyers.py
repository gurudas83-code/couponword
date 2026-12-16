"""Buyer-facing India launch and store evidence for five existing detail URLs."""
from __future__ import annotations

from datetime import date
from html import escape
import json
from pathlib import Path
import re

from .phone_page_guides import rupees

DATA = Path(__file__).resolve().parents[1] / "data" / "india_top5_evidence.json"
BOX_UNKNOWN = ("Box contents not verified for this India pack. Check the exact listing for "
               "the charger, cable, case and screen protector before you order.")
OPPO_ROUTE = "/phones/india-sales-coverage-2026/oppo-a6x-5g/"
APPLE_ROUTE = "/phones/apple-iphone-17/"
RANK = re.compile(r'<p class="india-sales-rank" id="india-sales-rank">.*?</p>', re.S)
Y11_OLD_CAMERA = ("13 MP per vivo India&#x27;s camera row; the same page&#x27;s aperture and "
                  "scene-mode rows say 50 MP, so the main-camera resolution is unconfirmed")
STYLE = ('<style id="cw-top5-buyer-style">.cw-top5-lead,.cw-top5-buy,.cw-top5-faq{margin:1rem 0}'
         '.cw-top5-lead{border-left:4px solid #26755e;padding:.6rem .85rem}'
         '.cw-top5-lead p,.cw-top5-buy p{margin:.45rem 0}'
         '.cw-top5-buy a,.cw-top5-faq a{overflow-wrap:anywhere}'
         '.cw-top5-buy ul{padding-inline-start:1.3rem}.cw-top5-buy li{margin:.38rem 0}'
         '.cw-top5-price{padding:.8rem 1rem;border:1px solid #9fbbb0;border-radius:.55rem;margin:.65rem 0 1rem}'
         '.cw-top5-price p,.cw-top5-price ul{margin:.4rem 0}.cw-top5-buy details{margin:.65rem 0}'
         '.cw-top5-faq details{padding:.5rem 0;border-block-end:1px solid #8ba69b}'
         '.cw-top5-faq summary{cursor:pointer;font-weight:650}'
         '.cw-top5-lead #india-sales-rank{font-weight:700}'
         '@media print{.cw-top5-faq details:not([open])>*:not(summary){display:block!important}'
         '.cw-top5-faq details::details-content{content-visibility:visible!important}}</style>')


def link(url: str, title: str) -> str:
    return f'<a href="{escape(url, quote=True)}">{escape(title)}</a>'


def read_data() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8"))


def _shops(record: dict) -> str:
    return "<ul>" + "".join(f"<li>{link(url, title)}</li>"
                             for title, url in record["stores"]) + "</ul>"


def _price_snapshot(record: dict) -> str:
    snap = record["price_check"]
    day = date.fromisoformat(snap["date"])
    checked = f"{day.day} {day:%b %Y}"
    prices = "".join(f'<li>{link(url, label)}: <strong>{rupees(amount)}</strong></li>'
                     for label, amount, url in snap["prices"])
    offer = snap.get("offer")
    terms = (escape(offer["text"]) + " " + link(offer["url"], offer["label"]) + "."
             if offer else "No exact-variant bank offer or coupon confirmed.")
    return ('<div class="cw-top5-price" id="india-price-snapshot">'
            f'<p><strong>Public listing prices</strong> · <time datetime="{day.isoformat()}">{checked} IST</time></p>'
            f'<ul>{prices}</ul><p>{escape(snap["comparison"])}</p>'
            f'<p><strong>Offers:</strong> {terms}</p>'
            '<p>Delivery, stock and final checkout price depend on your PIN and seller.</p></div>')


def _faq(record: dict) -> str:
    return ('<section class="cw-top5-faq" id="india-buyer-questions"><h2>Questions before you buy</h2>'
            + "".join(f"<details><summary>{q}</summary><p>{answer}</p></details>"
                      for q, answer in record["faqs"])
            + "</section>")


def enhance(route: str, html: str, rank_note: str, entries: dict) -> str:
    """Enhance only declared routes, preserving their documents and SEO metadata."""
    record = entries.get(route)
    if record is None or 'id="cw-top5-buyer-lead"' in html:
        return html
    if html.count("</h1>") != 1:
        raise ValueError(f"Top Five buyer page must have one H1: {route}")
    html = RANK.sub("", html, count=1)
    lead = (STYLE + '<div class="cw-top5-lead" id="cw-top5-buyer-lead">'
            + rank_note + f'<p><strong>Why consider it:</strong> {escape(record["hook"])}</p>'
            + f'<p><strong>Coupon World’s pick:</strong> {escape(record["pick"])}</p>'
            + '<p>' + link('#price' if route == APPLE_ROUTE else '#india-store-checks', 'Prices and store links')
            + ' · ' + link('#faq' if route == APPLE_ROUTE else '#india-buyer-questions', 'Buyer questions')
            + '</p></div>')
    html = html.replace("</h1>", "</h1>" + lead, 1)

    if route == APPLE_ROUTE:
        # The existing price card, comparison widget, full specs, licensed image
        # and original FAQ remain the source of truth for this flagship guide.
        retail = ('<div class="cw-top5-buy" id="india-store-checks">'
                  '<h3>Retailer prices and offers</h3>' + _price_snapshot(record)
                  + '<details><summary>Other store links</summary>' + _shops(record)
                  + '</details></div>')
        expr = r'(<section class="guide-price" id="price">.*?)(</section>)'
        html, n = re.subn(expr, lambda m: m[1].replace("7 Dec 2026", record["price_check"]["apple_price_checked"])
                          + retail + m[2], html, count=1, flags=re.S)
        if n != 1:
            raise ValueError(f"Missing price section: {route}")
        expr = r'(<section class="guide-faq" id="faq">.*?)(</section>)'
        extras = ('<details><summary>Which storage should I choose, 256 GB or 512 GB?</summary>'
                  '<p>Choose 256 GB for typical apps and photos. Prefer 512 GB if you shoot lots of 4K'
                  ' video or keep large downloads offline; storage cannot be expanded.</p></details>'
                  '<details><summary>What changed from the iPhone 16?</summary><p>The iPhone 17'
                  ' adds adaptive 120 Hz ProMotion and starts with 256 GB rather than 128 GB. If the'
                  ' iPhone 16 already meets your needs, compare prices before upgrading. '
                  + link(record["launchurl"], 'Apple India launch announcement') + '.</p></details>')
        html, n = re.subn(expr, lambda m: m[1].replace("checked 7 December 2026", "checked 16 December 2026")
                          + extras + m[2], html, count=1, flags=re.S)
        if n != 1:
            raise ValueError(f"Missing FAQ section: {route}")
        return html

    launch = '; '.join(f'{variant}: {amount}' for variant, amount in record["launchprices"])
    buy = ('<section class="cw-top5-buy" id="india-store-checks"><h2 id="commerce-title">Coupon World buying details</h2>'
           + _price_snapshot(record)
           + '<details><summary>India launch prices and other store links</summary>'
           + f'<p>{escape(record["launch"])} {link(record["launchurl"], "Launch source")}.</p>'
           + f'<p><strong>Historical launch prices:</strong> {escape(launch)}. These are not today’s offers.</p>'
           + _shops(record) + f'<p>{escape(record["storecaveat"])}</p>'
           + '<p>' + link(record["gallery"], 'See official model photos') + '.</p></details></section>')
    marker = '<section id="buyer-verdict">'
    if html.count(marker) != 1:
        raise ValueError(f"Missing buyer-verdict section: {route}")
    html = html.replace(marker, buy + marker, 1)

    box = ('OPPO India lists a charger, cable, SIM tool, case and quick guide. '
           'Actual seller packs can differ; the linked Flipkart pack does not list the case.'
           if route == OPPO_ROUTE else
           'vivo India lists a charger, USB cable, case, applied film, SIM tool, quick guide '
           'and warranty card. Verify the exact seller pack before ordering.')
    html = html.replace(BOX_UNKNOWN, box + ' ' + link(record["oem"], 'India box contents') + '.', 1)
    if route.endswith('/vivo-y11-5g/'):
        corrected = ('13 MP main, corroborated by vivo’s launch announcement and India product overview. '
                     'The isolated 50 MP text in the technical sheet conflicts with those sources. '
                     + link(record["launchurl"], 'vivo launch announcement')
                     + ' · ' + link(record["gallery"], 'vivo product overview'))
        html = html.replace(Y11_OLD_CAMERA, corrected, 1)
    # Keep any separate shipment-report evidence. Only qualify the exact old
    # Counterpoint lead as a prior quarter instead of rewriting its source.
    html = html.replace('Counterpoint · India sales Top 5, Q2 2026.',
                        'Earlier market evidence: Counterpoint · India sales Top 5, Q2 2026.', 1)
    commerce = r'<section class="cr-commerce" aria-labelledby="commerce-title">.*?</section>'
    html, n = re.subn(commerce, lambda _match: _faq(record), html, count=1, flags=re.S)
    if n != 1:
        raise ValueError(f"Missing original commerce section: {route}")
    return html

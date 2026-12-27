"""Attach current, permitted Cuelinks offers to existing canonical model pages."""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date, datetime
from html import escape, unescape
import json
import os
from pathlib import Path
import re
from urllib.error import URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from scripts.sitemap_canonical_audit import PageMetadata
from zoneinfo import ZoneInfo

from scripts.cuelinks_phone_deals import strip_urgency

ORIGIN = "https://coupon-world.in"
ENDPOINT = "https://developers.cuelinks.com/pub_api/v3"
MAX_PAGES = 40
MODEL_PATH = re.compile(r"/(?:hi/)?phones/(?:under-15000/|new-india-mobiles/)?[a-z0-9-]+/")
H1 = re.compile(r"<h1\b[^>]*>(.*?)</h1\s*>", re.I | re.S)
MODEL_HEADING = re.compile(
    r"^(.+?)\s+(?:specifications in india|के स्पेसिफिकेशन|[—–-]\s*complete specifications"
    r"|price in india|technical specifications)(?:\b|$)", re.I
)
# Unknown variant/model suffixes must never attach to the corresponding base.
SUFFIX = re.compile(
    r"\s+(?:pro|max|plus|ultra|lite|neo|prime|edge|air|play|power|"
    r"4g|5g|lte|fe|se|gt|mini|fold|flip|fusion|edition|[0-9]{1,2}[a-z]?)(?:\s|$)"
)
ACCESSORY = re.compile(
    r"\b(?:case|cover|protector|charger|earbuds?|keyboard|repair|"
    r"replacement|tempered glass|back panel|recharge|insurance)\b", re.I
)
BANK = re.compile(r"\b(?:bank|card|emi)\b", re.I)
NAMED_BANK = re.compile(
    r"\b(?:HDFC|ICICI|SBI|Axis|Kotak|IDFC(?:\s+FIRST)?|HSBC|Citibank|Citi|"
    r"IndusInd|Federal|RBL|AU Small Finance|Bank of Baroda|YES Bank|"
    r"Standard Chartered|IDBI|DBS|Punjab National Bank|Canara|Union Bank|"
    r"American Express|Amex|BOB|Jio SBI)\b", re.I
)
BANK_VALUE = re.compile(r"(?:\b\d+(?:\.\d+)?\s*%|(?:₹|\b(?:Rs\.?|INR))\s*[\d,]+)", re.I)
BANK_ACTION = re.compile(r"\b(?:cashback|discount|cash back|off|savings?)\b", re.I)
# Require an explicit relation, e.g. "10% off on HDFC Bank cards", not a
# retailer markdown that happens to share a paragraph with unrelated EMI.
BANK_CONNECTOR = re.compile(
    r"\b(?:on|with|using|via|when (?:you )?(?:pay|using)|for|by)"
    r"(?:\s+(?:an?|the|eligible|selected?|participating))?\s*$", re.I
)
BANK_VERB = re.compile(r"\b(?:get|receive|save|avail|qualify for|earn)\b", re.I)


def normalize(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(value or "").lower().replace("+", " plus ")).strip()


def model_pages(output: Path) -> dict[str, list[tuple[Path, bool]]]:
    """Scan existing public model pages, preserving their indexing policy."""
    pages = defaultdict(list)
    candidates = [*output.glob("phones/**/index.html"), *output.glob("hi/phones/**/index.html")]
    for path in sorted(candidates):
        route = "/" + path.parent.relative_to(output).as_posix() + "/"
        if not MODEL_PATH.fullmatch(route):
            continue
        html = path.read_text(encoding="utf-8")
        metadata = PageMetadata()
        metadata.feed(html)
        if metadata.redirect or metadata.canonicals != [ORIGIN + route]:
            continue
        heading = H1.search(html)
        if not heading:
            continue
        heading = unescape(re.sub(r"<[^>]*>", "", heading.group(1))).strip()
        matched = MODEL_HEADING.match(heading)
        # Bespoke flagship routes use bespoke headings. A literal route+heading
        # equivalence still identifies these two reviewed public phone pages.
        slug = normalize(route.strip("/").rsplit("/", 1)[-1])
        if matched:
            label = normalize(matched.group(1))
        elif heading and slug in {"iphone 18 pro", "vivo x500 pro"} and normalize(heading).startswith(slug):
            label = slug
        elif "/new-india-mobiles/" in route and slug == normalize(heading):
            label = slug
        else:
            continue
        if not label or len(label.split()) < 2 or "</main>" not in html:
            continue
        pages[label].append((path, route.startswith("/hi/")))
    return dict(pages)


def catalogue_aliases(output: Path, names: set[str]) -> dict[str, str]:
    """Include unpublished catalogue siblings so base variants remain protected."""
    aliases = {}
    for filename in ("mobile_research_catalogue", "india_sales_eight_research",
                     "india_recent_manufacturer_research"):
        path = output / "data" / (filename + ".json")
        if not path.is_file():
            continue
        for row in json.loads(path.read_text(encoding="utf-8")).get("model_cards", []):
            if not isinstance(row, dict):
                continue
            model = normalize(row.get("model") or row.get("display_name"))
            brands = [normalize(brand) for brand in str(row.get("brand") or "").split("/")]
            brand = [b for b in brands if b]
            if not brand or not model:
                continue
            identities = {model} if any(model.startswith(b + " ") for b in brand) else set()
            identities.update(b + " " + model for b in brand if not model.startswith(b + " "))
            public = sorted(identities & names)
            identity = public[0] if len(public) == 1 else min(identities, key=lambda s: (len(s), s))
            for alias in identities:
                if alias and len(alias.split()) >= 2:
                    if alias in aliases and aliases[alias] != identity:
                        aliases[alias] = ""
                    else:
                        aliases[alias] = identity
    aliases.update({name: name for name in names})
    return aliases


def matcher(aliases: dict[str, str]) -> re.Pattern:
    ordered = sorted(aliases, key=lambda s: (-len(s), s))
    return re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, ordered)) + r")(?!\w)"
                      if ordered else r"(?!)")


def exact_model(row: dict, aliases: dict[str, str], pattern: re.Pattern) -> str | None:
    title = str(row.get("title") or "")
    if ACCESSORY.search(title):
        return None
    labels = set()
    for line in (title, row.get("description"), row.get("terms")):
        line = normalize(line)
        for token in pattern.finditer(line):
            identity = aliases[token.group()]
            if not identity or SUFFIX.match(line[token.end():]):
                return None
            # Explicitly negated eligibility cannot be promoted as a match.
            if re.search(r"(?:except|exclude|excludes|not valid (?:on|for)|not applicable (?:on|to))\s*$",
                         line[:token.start()]):
                return None
            labels.add(identity)
    if len(labels) != 1:
        return None
    label = labels.pop()
    # A model in fine print only is not proof this promotion applies to it.
    if not any(aliases[token.group()] == label
               for text in (title, row.get("description")) for token in pattern.finditer(normalize(text))):
        return None
    return label


def api_get(key: str, path: str, **params) -> dict:
    query = "?" + urlencode(params) if params else ""
    request = Request(ENDPOINT + path + query, headers={
        "Authorization": "Token " + key, "Accept": "application/json",
        "User-Agent": "CouponWorld-Cuelinks/1.0",
    })
    with urlopen(request, timeout=12) as response:
        value = json.load(response)
    if not isinstance(value, dict):
        raise ValueError("Unexpected Cuelinks response")
    return value


def fetch_live_offers(key: str, today: date, get=api_get) -> list[dict]:
    """Load the complete validity-date feed or fail closed, not a partial page."""
    page = 1
    rows = {}
    while page <= MAX_PAGES:
        batch = get(key, "/offers", valid_on=today.isoformat(), per_page=500, page=page)
        data, meta = batch.get("data"), batch.get("meta")
        if not isinstance(data, list) or not isinstance(meta, dict) or "next_page" not in meta:
            raise ValueError("Missing Cuelinks pagination")
        for row in data:
            if isinstance(row, dict) and type(row.get("id")) is int:
                rows[row["id"]] = row
        next_page = meta["next_page"]
        if next_page is None:
            return list(rows.values())
        if type(next_page) is not int or next_page != page + 1:
            raise ValueError("Invalid Cuelinks page sequence")
        page = next_page
    raise ValueError("Full Cuelinks offer feed exceeded its safe page budget")


def valid_offer(row: dict, today: date) -> bool:
    try:
        start, end = (date.fromisoformat(row[key]) for key in ("start_date", "end_date"))
        link = urlsplit(row.get("tracking_url") or "")
        host = link.hostname or ""
        return (
            start <= today <= end and row.get("status") == "live" and
            type(row.get("campaign_id")) is int and isinstance(row.get("title"), str) and
            bool(row["title"].strip()) and link.scheme == "https" and link.username is None and
            link.password is None and link.port in (None, 443) and
            (host in {"linksredirect.com", "clnk.in"} or host.endswith(".clnk.in"))
        )
    except (KeyError, TypeError, ValueError):
        return False


def allowed_offer(row: dict, campaign: dict) -> bool:
    if (campaign.get("id") != row.get("campaign_id") or
            campaign.get("access_status") not in {"open", "approved"}):
        return False
    # The campaign detail endpoint returns 404 for a paused or deleted
    # campaign. Its linked country must include India for this storefront.
    countries = campaign.get("countries")
    if not isinstance(countries, list) or not any(
        isinstance(country, dict) and (country.get("id") == 252 or country.get("iso") == "IN")
        for country in countries
    ):
        return False
    media = campaign.get("media")
    if not isinstance(media, dict):
        return False
    allowed = {normalize(v) for v in (media.get("allowed") or [])}
    disallowed = {normalize(v) for v in (media.get("disallowed") or [])}
    kind = "coupons" if str(row.get("coupon_code") or "").strip() else "deals"
    return (kind in allowed or kind[:-1] in allowed) and not ({kind, kind[:-1]} & disallowed)


def verified_bank_terms(row: dict) -> str:
    """Keep source eligibility text intact; do not calculate unconditional prices."""
    qualified = []
    for part in (row.get("terms"), row.get("description"), row.get("title")):
        for clause in re.split(r"(?<=[.!?;])\s+|[\r\n]+", str(part or "").strip()):
            bank, amount = NAMED_BANK.search(clause), BANK_VALUE.search(clause)
            if not bank or not amount or not BANK.search(clause):
                continue
            if amount.start() < bank.start():
                bridge = clause[amount.end():bank.start()]
                related = BANK_ACTION.search(bridge) and BANK_CONNECTOR.search(bridge)
            else:
                bridge = clause[bank.end():amount.start()]
                related = BANK_VERB.search(bridge) and BANK_ACTION.search(clause[amount.end():])
            if related and clause not in qualified:
                qualified.append(clause)
    return " ".join(qualified)


def render_offer_card(row: dict, hindi: bool) -> str:
    esc = lambda value: escape(str(value or "").strip())
    title = strip_urgency(row["title"]) or ("ऑफ़र देखें" if hindi else "See the offer")
    description = strip_urgency(row.get("description"))
    terms = str(row.get("terms") or "").strip()
    code = str(row.get("coupon_code") or "").strip()
    merchant = esc(row.get("campaign_name"))
    kind = ("कूपन कोड" if hindi else "Coupon code") if code else ("डील" if hindi else "Deal")
    date_label = "अंतिम तारीख" if hindi else "Ends"
    terms_label = "ऑफ़र की शर्तें" if hindi else "Offer terms"
    cta = "स्टोर पर ऑफ़र देखें" if hindi else "Check offer at store"
    bank = verified_bank_terms(row)
    details = ("<p>" + esc(description) + "</p>") if description and description != title else ""
    if terms and terms != bank:
        details += f"<details><summary>{terms_label}</summary><p>{esc(terms)}</p></details>"
    if bank:
        label = "बैंक ऑफ़र" if hindi else "Bank offer"
        details += f'<div class="cuelinks-bank-offer"><h4>{label}</h4><p>{esc(bank)}</p></div>'
    return (
        f'<article data-cuelinks-offer-id="{row["id"]}" data-offer-expiry="{esc(row["end_date"])}">'
        f'<h3>{esc(title)}</h3><p>{merchant} · {kind} · {date_label} {esc(row["end_date"])} (IST)</p>'
        + (f'<p><strong>{esc(code)}</strong></p>' if code else "")
        + details
        + f'<p><a href="{esc(row["tracking_url"])}" rel="sponsored nofollow noopener">{cta} ↗</a></p></article>'
    )


def offer_section(rows: list[dict], today: date, hindi: bool) -> str:
    heading = "इस फ़ोन के ऑफ़र और कूपन" if hindi else "Offers and coupon codes for this phone"
    message = (
        "Cuelinks फ़ीड की जाँच: {date} (IST)। स्टोर पर मॉडल, स्टॉक, ऑफ़र की शर्तें और अंतिम कीमत जाँचें। पात्र खरीद से हमें कमीशन मिल सकता है।"
        if hindi else
        "Cuelinks feed checked: {date} (IST). Verify the exact variant, stock, offer terms and checkout price at the store. We may earn a commission from qualifying purchases."
    ).format(date=today.isoformat())
    return (
        f'<section id="model-cuelinks-offers" aria-label="{heading}"><h2>{heading}</h2>'
        f'<p>{message}</p>' + "".join(render_offer_card(row, hindi) for row in rows) +
        '</section><script>(()=>{const s=document.getElementById("model-cuelinks-offers");'
        'const fmt=new Intl.DateTimeFormat("en-CA",{timeZone:"Asia/Kolkata",year:"numeric",month:"2-digit",day:"2-digit"});'
        'const parts=Object.fromEntries(fmt.formatToParts(new Date()).map(p=>[p.type,p.value]));'
        'const today=parts.year+"-"+parts.month+"-"+parts.day;'
        's.querySelectorAll("[data-offer-expiry]").forEach(card=>{if(card.dataset.offerExpiry<today)card.remove()});'
        'if(!s.querySelector("article"))s.remove()})();</script>'
    )


def publish_model_offers(output: Path, *, today: date | None = None, get=api_get, directory=False) -> dict:
    """Build-only publishing: the already-scheduled Pages workflow owns refreshes."""
    today = today or datetime.now(ZoneInfo("Asia/Kolkata")).date()
    key = os.environ.get("CUELINKS_API_KEY")
    pages = model_pages(output)
    aliases = catalogue_aliases(output, set(pages))
    pattern = matcher(aliases)
    stats = Counter(catalogue_model_identities=len(set(aliases.values()) - {""}),
                    canonical_models=len(pages),
                    canonical_model_pages=sum(map(len, pages.values())))
    grouped = defaultdict(list)
    campaign = {}
    unmatched = []
    state = "no_credentials"
    feed = []
    if key:
        try:
            rows = feed = fetch_live_offers(key, today, get)
            state = "complete"
            stats["feed_offers"] = len(rows)
        except (URLError, TimeoutError, ValueError, OSError):
            state, rows = "feed_unavailable", []
        for row in rows:
            if not valid_offer(row, today):
                stats["invalid_or_inactive"] += 1
                continue
            label = exact_model(row, aliases, pattern)
            if not label or label not in pages:
                if not label:
                    stats["unmatched_or_ambiguous_including_nonphone"] += 1
                if label:
                    stats["model_without_canonical_page"] += 1
                    unmatched.append({"offer_id": row["id"], "reason": "no_canonical_model_page"})
                continue
            cid = row["campaign_id"]
            if cid not in campaign:
                try:
                    campaign[cid] = get(key, f"/campaigns/{cid}").get("data") or {}
                except (URLError, TimeoutError, ValueError, OSError):
                    campaign[cid] = {}
            if not isinstance(campaign[cid], dict) or not allowed_offer(row, campaign[cid]):
                stats["campaign_not_verified_or_disallowed"] += 1
                unmatched.append({"offer_id": row["id"], "reason": "campaign_not_verified_or_disallowed"})
                continue
            grouped[label].append(row)
    for label, rows in sorted(grouped.items()):
        rows.sort(key=lambda row: (row["end_date"], row["id"]))
        stats["matched_model_offers"] += len(rows)
        stats["bank_offers"] += sum(bool(verified_bank_terms(row)) for row in rows)
        for path, hindi in pages[label]:
            html = path.read_text(encoding="utf-8")
            if 'id="model-cuelinks-offers"' in html:
                raise RuntimeError("Duplicate Cuelinks model section")
            path.write_text(html.replace("</main>", offer_section(rows, today, hindi) + "</main>", 1),
                            encoding="utf-8")
            stats["updated_canonical_pages"] += 1
            metadata = PageMetadata()
            metadata.feed(html)
            if any("noindex" in re.split(r"[,\s]+", directive) for directive in metadata.robots):
                stats["updated_noindex_pages"] += 1
    if directory:
        from scripts.cuelinks_coupon_directory import publish
        phone_ids = {row["id"] for matches in grouped.values() for row in matches}
        n, deferred = publish(output, [row for row in feed if row["id"] not in phone_ids],
                              today, state, campaign,
                              lambda cid: get(key, f"/campaigns/{cid}").get("data") or {})
        stats.update(coupon_directory_offers=n, coupon_campaign_checks_deferred=deferred)
    report = {"status": state, "date_ist": today.isoformat(), **stats,
              "matched_models": sorted(grouped), "unattached_offer_ids": unmatched}
    print("CUELINKS MODEL OFFERS:", json.dumps(report, ensure_ascii=False))
    if step_summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(step_summary, "a", encoding="utf-8") as summary:
            summary.write("### Cuelinks model-offer alignment\n\n")
            summary.write(f"Feed status: {state}; date: {today.isoformat()} IST.\n\n")
            for label, count in stats.items():
                summary.write(f"- {label.replace('_', ' ')}: {count}\n")
    return report

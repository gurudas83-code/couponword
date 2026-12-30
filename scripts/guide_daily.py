"""One shared PIN-specific QuickCommerce comparison for six existing guides."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from html import escape
import json
import os
from pathlib import Path
import re
import sys
from time import sleep
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "python")]
from python.phone_public_price_checks import CATALOGUE_CHECKS

IST = ZoneInfo("Asia/Kolkata")
REPO = "gurudas83-code/couponword"
WORKFLOW = ".github/workflows/public-pages-artifact.yml"
FIRST = date(2026, 12, 28)
ACTIVATION = "Enable six-guide daily checks with 30 shared calls"
LIMIT = 30
PIN = "110001"
DATA = "data/six_guide_prices.json"
ROUTES = {
    "hi/seo/phones-under-10000.html": "budget",
    "hi/guides/charger-in-box/index.html": "charger",
    "guides/charger-in-box/index.html": "charger",
    "hi/tvs/42-inch/index.html": "desk",
    "tvs/42-inch/index.html": "desk",
    "hi/tvs/tv-size-calculator/index.html": "size",
}


@dataclass(frozen=True)
class Target:
    name: str
    topics: tuple
    code: str = ""
    croma: str = ""
    phone: tuple = ()

    @property
    def label(self):
        if self.phone:
            ram, size, color, _ = self.phone
            return f"{self.name} · {ram}/{size} GB · {color}"
        return self.name + " " + self.code


def phone(key, name, budget=False):
    topics = ("budget", "charger") if budget else ("charger",)
    return Target(name, topics, phone=CATALOGUE_CHECKS[key][1:])


# All six pages share this set. Never use the full catalogue or a URL as input.
TARGETS = (
    phone("samsung|galaxy f05", "Samsung Galaxy F05", True),
    phone("redmi|a3x", "Redmi A3x", True),
    phone("lava|bold n2 lite", "Lava Bold N2 Lite", True),
    Target("LG", ("desk", "size"), "OLED42C6PLA"),
    Target("Samsung", ("desk", "size"), "UA43UE81AFULXL"),
    Target("LG", ("desk", "size"), "OLED48C6PLA", "322607"),
    Target("Samsung 25W", ("charger",), "EP-T251NBNGIN", "306615"),
    Target("LG", ("desk",), "OLED42C54LA"),
    Target("TCL", ("size",), "55C6K"),
    Target("LG", ("size",), "OLED55C6PLA"),
    Target("Sony", ("size",), "K-55XR35M2"),
    phone("poco|m7 5g", "POCO M7 5G"),
    phone("samsung|galaxy f16 5g", "Samsung Galaxy F16 5G"),
    phone("samsung|galaxy a56 5g", "Samsung Galaxy A56 5G"),
)


def plan():
    seen = set()
    for target in TARGETS:
        for store in ("Flipkart", "Amazon", "Croma"):
            if store == "Croma" and not target.croma:
                continue
            key = (store, target.croma if store == "Croma" else target.label.casefold())
            if key not in seen and len(seen) < LIMIT:
                seen.add(key)
                yield target, store


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def read_json(url, headers=None):
    with build_opener(NoRedirect()).open(Request(url, headers=headers or {}), timeout=12) as response:
        return json.loads(response.read(2_000_000))


def first_run(env, day, reader=read_json):
    """Fail closed unless this serialized job owns the day, even after a failed deploy."""
    event = "push" if day == FIRST else "schedule"
    run = env.get("GITHUB_RUN_ID", "")
    if (day < FIRST or not run.isdecimal() or env.get("GITHUB_ACTIONS") != "true"
            or env.get("GITHUB_REPOSITORY") != REPO or env.get("GITHUB_REF") != "refs/heads/main"
            or env.get("GITHUB_WORKFLOW") != "Build public GitHub Pages artifact"
            or env.get("GITHUB_EVENT_NAME") != event or env.get("GITHUB_RUN_ATTEMPT") != "1"):
        return False
    if day == FIRST:
        payload = json.loads(Path(env["GITHUB_EVENT_PATH"]).read_text("utf-8"))
        if payload.get("head_commit", {}).get("message", "").split("\n")[0] != ACTIVATION:
            return False
    start = datetime.combine(day, time(), IST).astimezone(timezone.utc)
    end = start + timedelta(days=1, seconds=-1)
    interval = "..".join(t.strftime("%Y-%m-%dT%H:%M:%SZ") for t in (start, end))
    query = urlencode(dict(branch="main", event=event, created=interval, per_page=100))
    headers = {"Accept": "application/vnd.github+json"}
    if env.get("CW_RUNS_READ_TOKEN"):
        headers["Authorization"] = "Bearer " + env["CW_RUNS_READ_TOKEN"]
    result = reader(f"https://api.github.com/repos/{REPO}/actions/runs?{query}", headers)
    runs = result["workflow_runs"]
    if not runs or result["total_count"] != len(runs):
        return False
    eligible = []
    for row in runs:
        if row["path"] != WORKFLOW or row["event"] != event or row["head_branch"] != "main":
            continue
        if day == FIRST and row["head_commit"]["message"].split("\n")[0] != ACTIVATION:
            continue
        if datetime.fromisoformat(row["created_at"]).astimezone(IST).date() != day:
            continue
        eligible.append(int(row["id"]))
    return bool(eligible) and min(eligible) == int(run)


def words(s):
    return " ".join(re.findall("[a-z0-9]+", str(s).lower()))


def identity(target, store, item):
    label = words(item.get("name", ""))
    pid = str(item.get("id") or item.get("item_id") or "")
    if not label or not re.fullmatch(r"[A-Za-z0-9_-]{5,40}", pid):
        return False
    if re.search(r"\b(case|cover|remote|replacement|tempered|renewed|refurbished|compatible|protector|skin|spare|preowned|combo|open box|for)\b", label):
        return False
    if target.phone:
        ram, size, color, expected = target.phone
        if store == "Flipkart" and pid != expected:
            return False
        if not label.startswith(words(target.name) + " ") or words(color) not in label:
            return False
        suffix = label[len(words(target.name)):]
        if re.match(r" (?:pro|plus|max|lite|ultra|5g|4g|power|prime|neo)\b", suffix):
            return False
        detail = label + " " + words(item.get("quantity", ""))
        if set(re.findall(r"\b(\d+) *gb\b", detail)) != {str(ram), str(size)}:
            return False
        return bool(re.search(rf"\b{ram} *gb *ram\b", detail))
    if store == "Croma" and pid != target.croma:
        return False
    if words(target.name).split()[0] not in label.split():
        return False
    code = words(target.code).replace(" ", "")
    title = label + " " + words(item.get("model_code", ""))
    if target.croma == "306615" and re.search(r"\bep *t\d", title) and code not in title.replace(" ", ""):
        return False
    if re.search(r"\b" + " *".join(code) + r"\b", title):
        return True
    # Only the two previously reviewed India item IDs may use short Croma titles.
    if store == "Croma" and not item.get("model_code"):
        if pid == "322607":
            return bool(re.search(r"\b48 *inch", label) and "oled" in label and "2026" in label
                        and "filmmaker" in label and "ambient" in label)
        if pid == "306615":
            return bool(re.search(r"\b25 *w\b", label) and "adapter only" in label
                        and "pps" in label and "black" in label)
    return False


def observation(target, store, payload):
    if not isinstance(payload, dict) or payload.get("status") != "success":
        raise ValueError("provider")
    data = payload.get("data")
    if not isinstance(data, dict) or data.get("platform", store) != store:
        raise ValueError("platform")
    items = data.get("items" if store == "Croma" else "products")
    if not isinstance(items, list):
        raise ValueError("schema")
    for item in items:
        if not isinstance(item, dict) or not identity(target, store, item):
            continue
        if type(item.get("available")) is not bool or item.get("currency", "INR") != "INR":
            continue
        record = dict(model=target.label, store=store,
                      id=str(item.get("id") or item["item_id"]), stock=item["available"])
        if not item["available"]:
            return record
        if any(item.get(k) for k in ("coupon_required", "card_required", "exchange_required",
                                      "conditional_price", "bank_required", "membership_required")):
            continue
        if re.search(r"\b(coupon|exchange|card|bank|cashback|emi|effective|membership)\b",
                     words(" ".join(str(item.get(k, "")) for k in ("name", "price_type", "price_basis")))):
            continue
        price = item.get("offer_price")
        if store == "Croma" and price is None:
            price = item.get("price")
        low, high = (500, 5000) if target.croma == "306615" else ((2000, 80000) if target.phone else (8000, 400000))
        if type(price) in (int, float) and low <= price <= high and int(price) == price:
            return dict(record, price=int(price))
    return None


def now():
    return datetime.now(IST)


def collect(day, client, previous, clock=now, pause=sleep, checkpoint=lambda receipt: None):
    if previous.get("day") == str(day) or client.pincode != PIN:
        return previous
    result = dict(day=str(day), pin=PIN, attempts=0, state="complete", stores={}, history=list(previous.get("history", [])))
    consecutive = 0
    for target, store in plan():
        if result["attempts"] >= LIMIT:
            break
        at = clock().astimezone(IST)
        if at.date() != day or at.time() >= time(23, 59):
            result["state"] = "day_boundary"
            break
        item = store == "Croma"
        query = target.label.replace(" · ", " ")
        if target.phone:
            ram, size, color, _ = target.phone
            query = f"{target.name} {ram}GB RAM {size}GB {color}"
        params = {"item_id": target.croma} if item else {"q": query}
        stats = result["stores"].setdefault(store, dict(attempts=0, priced=0, unavailable=0, missed=0, errors=0))
        result["attempts"] += 1
        stats["attempts"] += 1
        checkpoint(result)  # Count failures, refusal and timeouts before touching the network.
        try:
            data, stamp = client.fetch_observation("item" if item else "search", store, **params)
            if isinstance(data, dict) and data.get("status") != "success":
                stats["errors"] += 1
                result["state"] = "provider_refused"
                break
            checked = datetime.fromisoformat(stamp)
            if not checked.tzinfo or checked.astimezone(IST).date() != day:
                raise ValueError("time")
            hit = observation(target, store, data)
            if hit:
                result["history"].append(dict(hit, checked=checked.isoformat()))
            stats["missed" if not hit else ("priced" if hit["stock"] else "unavailable")] += 1
            consecutive = 0
            if isinstance(data.get("credits_remaining"), (int, float)) and data["credits_remaining"] < 1:
                result["state"] = "quota"
                break
        except (OSError, ValueError, TypeError, KeyError) as err:
            consecutive += 1
            stats["errors"] += 1
            result["state"] = "partial"
            if isinstance(err, HTTPError) and err.code in (401, 402, 403, 429):
                result["state"] = "http_" + str(err.code)
                break
            if consecutive >= 2:
                result["state"] = "provider_errors"
                break
        pause(0.45)
    checkpoint(result)
    return result


def clean(raw, at):
    """Retain only fixed fields and registered listing identities across deploys."""
    if not isinstance(raw, dict) or raw.get("pin") != PIN:
        return {}
    day = date.fromisoformat(raw["day"])
    if not 0 <= (at.date() - day).days < 90:
        return {}
    valid_states = {"complete", "partial", "provider_refused", "day_boundary", "quota", "provider_errors",
                    "http_401", "http_402", "http_403", "http_429", "no_key", "guard_failed"}
    status = raw["state"]
    if status not in valid_states:
        return {}
    valid = {(t.label, s): t for t, s in plan()}
    stores = {}
    for store, numbers in raw["stores"].items():
        if store in ("Flipkart", "Amazon", "Croma"):
            stores[store] = {k: int(numbers[k]) for k in ("attempts", "priced", "unavailable", "missed", "errors")}
    n = sum(v["attempts"] for v in stores.values())
    if n != raw["attempts"] or not 0 <= n <= LIMIT:
        return {}
    history = []
    for row in raw["history"][-90*LIMIT:]:
        t = valid.get((row["model"], row["store"]))
        if not t or type(row["stock"]) is not bool or not re.fullmatch(r"[A-Za-z0-9_-]{5,40}", row["id"]):
            continue
        if row["store"] == "Croma" and row["id"] != t.croma:
            continue
        if row["store"] == "Flipkart" and t.phone and row["id"] != t.phone[-1]:
            continue
        stamp = datetime.fromisoformat(row["checked"])
        if (not stamp.tzinfo or stamp > at or stamp.astimezone(IST).date() > day
                or not 0 <= (at.date() - stamp.astimezone(IST).date()).days < 90):
            continue
        item = {k: row[k] for k in ("model", "store", "id", "stock", "checked")}
        if row["stock"]:
            if type(row.get("price")) is not int or not 0 < row["price"] <= 400000:
                continue
            item["price"] = row["price"]
        history.append(item)
    return dict(day=str(day), pin=PIN, state=status, attempts=n, stores=stores, history=history)


def read_published_receipt(url):
    """Read the static Pages file with the same headers as the release monitor."""
    return read_json(url, {"User-Agent": "CouponWorldReleaseMonitor/1.0", "Cache-Control": "no-cache"})


def restore(path, at, reader=read_published_receipt, seed=Path(__file__).with_name("six_guide_receipt_seed.json")):
    """Recover checked history after a cold CDN or an unrelated Pages build.

    The seed contains public observations from runs 52342933282 and 52390721251.
    Never add counters across snapshots, or count a cached answer as a new check.
    """
    rows = {}
    latest = {}
    for source, load in (
        ("seed", lambda: json.loads(seed.read_text("utf-8"))),
        ("cache", lambda: json.loads(path.read_text("utf-8"))),
        ("site", lambda: reader("https://coupon-world.in/" + DATA)),
    ):
        try:
            receipt = clean(load(), at)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            print("SIX_GUIDE_WATCH snapshot unavailable", source, type(exc).__name__, getattr(exc, "code", ""))
            continue
        if not receipt:
            continue
        if (receipt["day"], receipt["attempts"]) > (latest.get("day", ""), latest.get("attempts", 0)):
            latest = receipt
        for row in receipt["history"]:
            checked = datetime.fromisoformat(row["checked"]).astimezone(IST)
            key = (checked.date(), row["model"], row["store"], row["id"])
            if key not in rows or checked > datetime.fromisoformat(rows[key]["checked"]):
                rows[key] = row
    if latest:
        latest["history"] = sorted(rows.values(), key=lambda r: datetime.fromisoformat(r["checked"]))
    return latest


def run(path, env=os.environ):
    at = now()
    day = at.date()
    previous = restore(path, at)
    result = previous
    state = "restore_only"
    reservation = path.with_name("six-guide-" + str(day) + ".lock")
    try:
        if previous.get("day") == str(day):
            state = "already_checked"
        elif first_run(env, day):
            if not env.get("QUICKCOMMERCE_API_KEY"):
                result = dict(day=str(day), pin=PIN, attempts=0, stores={}, state="no_key",
                              history=previous.get("history", []))
                state = "no_key"
            else:
                from quickcommerce_flipkart_adapter import QuickCommerceFlipkartConnector
                client = QuickCommerceFlipkartConnector(pincode=PIN, opener=build_opener(NoRedirect()).open)
                with reservation.open("x", encoding="utf-8") as handle:
                    handle.write(env["GITHUB_RUN_ID"])
                result = collect(day, client, previous,
                                 checkpoint=lambda r: path.write_text(json.dumps(r), encoding="utf-8"))
                state = result["state"]
    except FileExistsError:
        print("SIX_GUIDE_WATCH locked, no repeated calls")
        return
    except (OSError, KeyError, ValueError, TypeError, AttributeError):
        state = "guard_failed"
        if reservation.exists():
            print("SIX_GUIDE_WATCH stopped after reservation, check job receipt")
            return
        result = dict(day=str(day), pin=PIN, attempts=0, stores={}, state=state, history=previous.get("history", []))
    path.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    counters = {k: v for k, v in result.items() if k != "history"}
    print("SIX_GUIDE_WATCH", state, json.dumps(counters))
    if env.get("GITHUB_STEP_SUMMARY"):
        with Path(env["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as out:
            print("### SIX_GUIDE_WATCH", state, file=out)
            print("Receipt totals for its IST day. Restores do not add calls.", file=out)
            print("\n\n```json", json.dumps(counters, indent=2), "```", sep="\n", file=out)


def fresh_rows(receipt, topic, at):
    allowed = {t.label for t in TARGETS if topic in t.topics}
    rows = {}
    for row in receipt["history"]:
        stamp = datetime.fromisoformat(row["checked"]).astimezone(IST)
        if row["model"] in allowed and timedelta(0) <= at - stamp < timedelta(hours=36):
            key = (row["model"], row["store"])
            if key not in rows or stamp > datetime.fromisoformat(rows[key]["checked"]):
                rows[key] = row
    return rows


def local_phones(hi, path=None, at=None):
    """Read the same sanitized, dated phone observations for both comparison tables."""
    path = path or os.getenv("CW_GUIDE_WATCH")
    if not path:
        return {}
    at = at or now()
    try:
        receipt = clean(json.loads(Path(path).read_text("utf-8")), at)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}
    if not receipt:
        return {}
    rows = fresh_rows(receipt, "charger", at)
    by_name = {}
    for target in TARGETS:
        if not target.phone:
            continue
        matches = [r for r in rows.values() if r["model"] == target.label]
        if not matches:
            continue
        row = min(matches, key=lambda r: (not r["stock"], r.get("price", 0)))
        stamp = datetime.fromisoformat(row["checked"]).astimezone(IST)
        ram, storage, colour, pid = target.phone
        status = ("स्टॉक में नहीं" if hi else "Out of stock")
        if row["stock"]:
            status = f'₹{row["price"]:,}'
        detail = f'{row["store"]} · PIN {PIN} · {ram}/{storage} GB · {colour} · {stamp:%d-%m-%Y %H:%M} IST'
        by_name[target.name] = (row.get("price", ""), f'{status}<br><small>{escape(detail)}</small>', pid)
    return by_name


def apply_budget(markup, receipt, at):
    """Update exact presets only. Never infer today's stock from yesterday's price."""
    from python.buyer_tools import anchor
    rows = fresh_rows(receipt, "budget", at)
    for target in TARGETS:
        if "budget" not in target.topics:
            continue
        current = [r for r in rows.values() if r["model"] == target.label]
        if not current:
            continue
        choices = [r for r in current if r["stock"] and r["price"] < 10000]
        best = min(choices, key=lambda r: r["price"]) if choices else None
        tag = re.compile(r'<option data-amount="[^"]*" data-date="[^"]*"(?=[^>]* value="' +
                         re.escape(anchor(target.name)) + r'")')
        amount, source = "", ""
        if not best:
            source = f"PIN {PIN} पर ₹10,000 से कम का उपलब्ध दाम नहीं मिला। "
        if best:
            amount = str(best["price"])
            stamp = datetime.fromisoformat(best["checked"]).astimezone(IST)
            source = f'{best["store"]} · PIN {PIN} · {stamp:%d-%m-%Y %H:%M} IST'
        markup = tag.sub(lambda _: f'<option data-amount="{amount}" data-date="{source}"', markup)
        article = f'<article class="cw-pick" data-pick="{target.name}">'
        if not choices:
            label = "इस PIN पर जाँची गई दुकानों में ₹10,000 से कम का उपलब्ध दाम नहीं मिला।"
            # Keep the original dated evidence and links accessible for other PINs.
            pattern = re.escape(article) + r".*?</article>"
            markup = re.sub(pattern, lambda m: '<details class="cw-budget-away"><summary>' +
                            target.name + " · " + label + "</summary>" + m.group() + "</details>",
                            markup, count=1, flags=re.S)
        else:
            label = f'{source} · ₹{int(amount):,} · बजट में रहने के लिए फ़ीस समेत अतिरिक्त खर्च ₹{9999-int(amount):,} तक रखें।'
            markup = markup.replace(article, article + '<p><strong>' + label + '</strong></p>', 1)
    if rows:
        markup = markup.replace("नीचे तीन 4G फ़ोन बजट के अंदर हैं और एक 5G फ़ोन थोड़ा ऊपर।",
                                "दुकान पर दाम और उपलब्धता बदलती है। चार्जर और डिलीवरी जोड़कर ही बजट जाँचें।")
    return markup


def render(receipt, topic, hi, at):
    from python.tv_dated_prices import format_tv_price
    rows = fresh_rows(receipt, topic, at)
    blocks = []
    prices = {}
    for (label, store), row in rows.items():
        stamp = datetime.fromisoformat(row["checked"]).astimezone(IST)
        amount = "स्टॉक में नहीं" if hi else "Out of stock"
        if row["stock"]:
            amount = "₹" + format_tv_price(row["price"])
            if topic == "budget" and row["price"] >= 10000:
                amount += " · बजट से बाहर"
            prices.setdefault(label, []).append(row["price"])
        prev = [r for r in receipt["history"] if r["model"] == label and r["store"] == store
                and r["id"] == row["id"] and r["stock"]]
        ranges = []
        for window in (30, 90):
            values = [r["price"] for r in prev if (at.date()-datetime.fromisoformat(r["checked"]).astimezone(IST).date()).days < window]
            if len(values) < 2:
                continue
            unit = "दिन" if hi else "days"
            count = "जाँच" if hi else "checks"
            spread = "₹" + format_tv_price(min(values))
            if min(values) != max(values):
                spread += " – ₹" + format_tv_price(max(values))
            ranges.append(f"{window} {unit} · {len(values)} {count} · {spread}")
        meta = "<br>".join([stamp.strftime("%d-%m-%Y %H:%M IST")] + ranges)
        blocks.append(f'<p>{escape(label)}<br>{store} · <strong>{amount}</strong><br><small>{meta}</small></p>')
    if not blocks:
        return ""
    title = "PIN 110001 के लिए दर्ज दाम और स्टॉक" if hi else "Prices and stock observed for PIN 110001"
    hint = ("QuickCommerce से मिले दाम हैं। बैंक ऑफ़र, एक्सचेंज, फ़ीस और डिलीवरी अलग हैं। अपने PIN पर दुकान में दोबारा जाँचें।" if hi else
            "QuickCommerce observations. Bank offers, trade-ins, fees and delivery are separate. Recheck at the store for your PIN.")
    if topic == "budget":
        picks = [label for label, v in prices.items() if min(v) < 10000]
        hint += (" ₹10,000 से नीचे मिले फ़ोन दाम — " + ", ".join(picks) + "। चार्जर, फ़ीस और डिलीवरी कुल खर्च में जोड़ें।"
                 if picks else " इन जाँचों में ₹10,000 से कम का उपलब्ध विकल्प नहीं मिला।")
    return ('<details id="six-guide-check" class="cw-history"><summary>' + title + '</summary><p>'
            + escape(hint) + "</p>" + "".join(blocks) + "</details>")


def publish(output, at=None):
    path = os.getenv("CW_GUIDE_WATCH")
    if not path:
        return
    at = at or now()
    try:
        receipt = clean(json.loads(Path(path).read_text("utf-8")), at)
    except (OSError, ValueError, KeyError, TypeError):
        return
    if not receipt:
        return
    (output / DATA).write_text(json.dumps(receipt, ensure_ascii=False), encoding="utf-8")
    count = 0
    for name, topic in ROUTES.items():
        page = output / name
        content = page.read_text("utf-8")
        fragment = render(receipt, topic, name.startswith("hi/"), at)
        if fragment and 'id="six-guide-check"' not in content and "</main>" in content:
            # Put the evidence beside its decision, not after the page footer.
            if topic == "budget":
                content = apply_budget(content, receipt, at)
            anchor = {
                "budget": '<section id="top-picks">',
                "charger": '</datalist>',
                "size": '<p id="cw-listings" aria-live="polite"></p>',
                "desk": '<section class="cw-buyer" id="cw-42-compare">',
            }[topic]
            if anchor in content:
                content = content.replace(anchor, anchor + fragment, 1)
            else:
                content = content.replace("</main>", fragment + "</main>", 1)
            page.write_text(content, encoding="utf-8")
            count += 1
    print("SIX_GUIDE_WATCH receipt pages", count)


if __name__ == "__main__":
    run(Path(sys.argv[1]))

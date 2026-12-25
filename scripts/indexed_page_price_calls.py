#!/usr/bin/env python3
"""One hand-started, capped price check for the products on the indexed pages.

One Flipkart or Amazon search per product at PIN 110001. Prints the matching listings to
the run log for review; it writes nothing to the site or the catalogue.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from quickcommerce_flipkart_adapter import QuickCommerceFlipkartConnector

# (search text, words every matching title must contain)
TARGETS = (
    ("POCO X7 Pro 5G", "x7 pro"), ("Sony BRAVIA 8 II 55 K-55XR80M2", "xr80m2"), ("OnePlus Buds Pro 3", "buds pro 3"),
    ("Samsung Galaxy M47 5G", "m47"), ("realme P4x 5G", "p4x"), ("vivo T5x 5G", "t5x"), ("realme P3 5G", "p3"),
    ("Nothing Phone 3a", "3a"), ("Infinix Hot 70 Pro 5G", "hot 70 pro"), ("OnePlus N6 5G", "n6"),
    ("POCO M7 Pro 5G", "m7 pro"), ("vivo T4x 5G", "t4x"), ("Samsung Galaxy M17e 5G", "m17e"),
    ("Samsung Galaxy F16 5G", "f16"), ("Lava Bold N2 Lite", "bold n2 lite"), ("Samsung Galaxy A36 5G", "a36"),
    ("Samsung Galaxy A56 5G", "a56"),
    ("Samsung Galaxy F70e 5G", "f70e"), ("OnePlus N6 Lite", "n6 lite"), ("Samsung Galaxy F36 5G", "f36"),
    ("OnePlus 13", "13"), ("Samsung Galaxy A37 5G", "a37"), ("realme 16 5G", "16"), ("realme 16T 5G", "16t"),
    ("vivo V70 FE", "v70 fe"), ("Motorola Signature 27", "signature 27"), ("vivo X500 Pro Max", "x500 pro max"),
    ("Samsung UA32H4500FUXXL", "ua32h4500"), ("Motorola 32HDGQMDDAQ", "32hdgq"), ("TCL 32S5K", "32s5k"),
    ("LG OLED42C6PLA", "42c6"), ("Samsung UA43UE81AFULXL", "ue81"), ("Xiaomi A Series 2025 43 inch Full HD TV", "43"),
    ("Sony BRAVIA 2 II K-43S22M2", "43s22m2"), ("Xiaomi S Mini LED 55 L55MC-IN", "l55mc"),
    ("Xiaomi FX Mini LED Fire TV 55", "fx mini"), ("Samsung QA55QN80HAULXL", "55qn80h"),
    ("Samsung QA55QEF6AULXL", "55qef6"), ("TCL 55C6K", "55c6k"), ("TCL 55P6L", "55p6l"), ("LG OLED55C6PLA", "55c6"),
    ("LG OLED55G6PLA", "55g6"), ("Samsung QN90F 55 inch", "qn90f"), ("Xiaomi X Pro QLED 2025 55 inch", "x pro"),
    ("Samsung Vision AI M2EH 55 inch", "m2eh"), ("Sony BRAVIA 2 II K-55S25M2", "55s25m2"),
    ("Sony BRAVIA 3 II K-55XR35M2", "55xr35m2"), ("Hisense 55E75Q", "55e75q"),
    ("Xiaomi S Mini LED 75 L75MC-IN", "l75mc"), ("Xiaomi 75 inch L75MB-APIN", "l75mb"),
    ("OnePlus Nord Buds 3r", "nord buds 3r"), ("realme Buds Air 8", "buds air 8"), ("OnePlus Buds 4", "buds 4"),
    ("OnePlus Buds 3", "buds 3"), ("realme NARZO 100 Lite 5G", "narzo 100 lite"),
    ("Samsung Galaxy A17 5G 6GB 128GB", "a17"), ("Redmi 15 5G 8GB 256GB", "redmi 15 5g"), ("iQOO Z10x 5G 6GB 128GB", "z10x"),
)
PAID_STOP = (401, 402, 403, 429)


def matches(title: str, words: str) -> bool:
    return bool(re.search(r"(?<![a-z0-9])" + re.escape(words) if words[0].isalpha() else re.escape(words), title.lower()))


def run(client, start: int, limit: int, pause=time.sleep, platform: str = "Flipkart", picks=()) -> int:
    calls = failed = 0
    for number, (query, words) in ([(n, TARGETS[n - 1]) for n in picks][:limit]
                                     or list(enumerate(TARGETS, 1))[start - 1:start - 1 + limit]):
        calls += 1
        try:
            payload, seen = client.fetch_observation("search", platform, q=query)
            items = payload["data"]["products"]
        except Exception as error:  # one failure is reported; two in a row or a refusal stop the run
            code = error.code if isinstance(error, HTTPError) else ""
            print(f"FAIL {number} {query} {type(error).__name__} {code}", flush=True)
            failed += 1
            if code in PAID_STOP or failed > 1:
                break
            pause(2)
            continue
        failed = 0
        hits = [x for x in items if isinstance(x, dict) and matches(f"{x.get('name')} {x.get('quantity')}", words)]
        print(f"ASK {number} {platform} {query} | {len(items)} listings, {len(hits)} match | {seen[:16]}", flush=True)
        for x in hits or items[:4]:
            print("  " + ("HIT " if hits else "OTHER ") + json.dumps(
                [x.get("id"), x.get("name"), x.get("quantity"), x.get("offer_price"), x.get("available")], ensure_ascii=False), flush=True)
        pause(1)
    print(f"CALLS {calls}", flush=True)
    return calls


def show_item(client, platform: str, item_id: str) -> None:
    """One call for one exact listing; prints its short text fields for review."""
    payload, seen = client.fetch_observation("item", platform, item_id=item_id)
    data = payload.get("data", payload)
    item = data.get("product", data) if isinstance(data, dict) else {}
    fields = {k: (v if not isinstance(v, str) else v[:220]) for k, v in item.items()
              if isinstance(v, (str, int, float, bool)) and "image" not in k.lower()}
    nested = sorted(k for k, v in item.items() if isinstance(v, (dict, list)))
    print(f"ITEM {platform} {item_id} | {seen[:16]} | " + json.dumps(fields, ensure_ascii=False), flush=True)
    for k in nested:
        if "image" not in k.lower():
            print(f"  NEST {k} " + json.dumps(item[k], ensure_ascii=False)[:500], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--max-calls", type=int, required=True)
    parser.add_argument("--platform", choices=("Flipkart", "Amazon"), default="Flipkart")
    parser.add_argument("--item", default="", help="check this one listing ID instead of searching")
    parser.add_argument("--picks", default="", help="comma-separated product numbers instead of a range")
    args = parser.parse_args()
    if args.item:
        if not re.fullmatch(r"[A-Z0-9]{10,16}", args.item):
            parser.error("item must be a store listing ID")
        show_item(QuickCommerceFlipkartConnector(pincode="110001"), args.platform, args.item)
        raise SystemExit
    if not (1 <= args.start <= len(TARGETS) and 1 <= args.max_calls <= len(TARGETS)):
        parser.error(f"start and max-calls must be 1..{len(TARGETS)}")
    run(QuickCommerceFlipkartConnector(pincode="110001"), args.start, args.max_calls, platform=args.platform,
        picks=[int(n) for n in args.picks.split(",") if n.strip()])

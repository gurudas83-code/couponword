"""List phones with missing headline specs, most useful first. Reads a finished build.

python scripts/spec_gaps.py --root public --limit 10
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from python.phone_list_facts import FILLS, _key  # noqa: E402

HEADLINE = ("mah", "w", "hz", "inch", "main", "front", "chip")
EXTRA = ("ip", "ois", "sec")
# Apple and Google do not publish these, so a blank is the honest answer.
NOT_PUBLISHED = {"Apple": {"mah", "w", "hz", "sec"}, "Google": {"w"}}


def gaps(root: Path, today: date | None = None) -> list[dict]:
    today = today or date.today()
    fills = json.loads(FILLS.read_text("utf-8"))
    recent = {_key(n) for n, t in fills.get("tried", {}).items() if date.fromisoformat(t["checked"]) > today - timedelta(days=30)}
    rows = []
    for phone in json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]:
        known, silent = phone.get("s") or {}, NOT_PUBLISHED.get(phone["b"], set())
        missing = [f for f in HEADLINE if f not in known and f not in silent]
        if missing and _key(phone["n"]) not in recent:
            rows.append({"name": phone["n"], "missing": missing, "also": [f for f in EXTRA if f not in known and f not in silent], "priced": bool(phone.get("p"))})
    return sorted(rows, key=lambda r: (-r["priced"], -len(r["missing"]), r["name"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("public"))
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    found = gaps(args.root)
    print(len(found), "phones still miss a headline spec")
    for row in found[:args.limit]:
        print(json.dumps(row, ensure_ascii=False))

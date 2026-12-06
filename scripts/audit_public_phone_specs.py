"""Audit distinct India phone entries in the same feeds as public search."""
import argparse
from collections import Counter
import json
from pathlib import Path

FEEDS = ("mobile_research_catalogue", "india_sales_eight_research",
         "india_recent_manufacturer_research", "india_18_budget_phone_research")
FIELDS = {
    "chipset": ("chipset",), "graphics": ("gpu",),
    "display": ("display_type", "display_type_description", "display_resolution", "display_resolution_description"),
    "refresh_rate": ("display_refresh_max_hz", "display_refresh_description"),
    "rear_camera": ("rear_main_mp", "rear_camera_system"), "front_camera": ("front_mp", "front_camera_system"),
    "battery": ("battery_mah_typical", "battery_capacity_description", "battery_and_charging"),
    "charging": ("wired_charging_max_w", "charging_description", "battery_and_charging"),
    "memory_variant": ("india_variant_description",),
    "operating_system": ("operating_system", "launch_android"),
    "updates": ("security_support_years", "security_update_policy", "os_upgrade_generations"),
    "ingress_protection": ("ip_rating",),
}

def audit(root):
    cards = {}
    for name in FEEDS:
        payload = json.loads((root / "data" / (name + ".json")).read_text(encoding="utf-8"))
        for card in [*payload["model_cards"], *payload.get("current_review_cards", [])]:
            prior = cards.get(card["model_key"], {})
            specs = {**prior.get("specifications", {}), **card.get("specifications", {})}
            cards[card["model_key"]] = {**prior, **card, "specifications": specs}
    status = Counter()
    gaps = []
    counts = Counter()
    for key, card in sorted(cards.items()):
        specs = card["specifications"]
        def present(fields):
            return any(isinstance(specs.get(f), dict) and specs[f].get("value") not in (None, "", [], {}) and
                       str(specs[f].get("source_url", "")).startswith("https://") for f in fields)
        missing = [name for name, keys in FIELDS.items() if not present(keys)]
        counts.update(name for name in FIELDS if name not in missing)
        gpu = specs.get("gpu") if "graphics" not in missing else None
        if gpu:
            status[gpu.get("precision", "existing_spec") + ":" + gpu.get("source_kind", "existing_source")] += 1
        if missing:
            gaps.append({"model_key":key,"model":card["model"],"missing_fields":missing,
                         "known_chipset":specs.get("chipset", {}).get("value"),
                         "research_leads":card.get("source_urls", [])[:3]})
    return {"model_entries":len(cards), "sourced_coverage":dict(counts), "graphics_provenance":dict(status),
            "verification_queue":gaps}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    result = audit(args.root)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key:value for key,value in result.items() if key != "verification_queue"}, ensure_ascii=False))

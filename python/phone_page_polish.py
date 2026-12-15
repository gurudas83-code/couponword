"""Presentation-only India launch notes and exact-page spec cleanup."""

from html import escape

_A3X = "https://www.mi.com/in/product/redmi-a3x/specs/"
_A06_LAUNCH = (
    "https://news.samsung.com/in/samsung-india-launches-galaxy-a06-5g-kaam-ka-5g-"
    "with-superfast-connectivity-powerful-performance-at-an-affordable-price"
)

_LAUNCH = {
    "redmi|a3x": (
        "Reported India launch prices",
        "₹6,999 (3 GB / 64 GB) and ₹7,999 (4 GB / 128 GB)",
        "https://www.gadgets360.com/mobiles/news/redmi-a3x-price-india-launch-availability-features-specifications-6349352",
        "India launch coverage",
    ),
    "samsung|galaxy a06 5g": (
        "Samsung India launch prices",
        "₹10,499 (4 GB / 64 GB), ₹11,499 (4 GB / 128 GB) and ₹12,999 (6 GB / 128 GB)",
        _A06_LAUNCH,
        "Samsung India launch announcement",
    ),
    "samsung|galaxy f70 pro 5g": (
        "Reported India launch list price",
        "from ₹25,999 (6 GB / 128 GB), before limited launch offers",
        "https://www.gadgets360.com/mobiles/news/samsung-galaxy-f70-pro-5g-price-in-india-launch-sale-features-specifications-11858452",
        "India launch coverage",
    ),
    "lava|virat v1 pro 5g": (
        "Lava’s advertised special launch price",
        "₹13,999 for the Virat V1 Pro 5G; launch offer terms applied",
        "https://www.youtube.com/watch?v=itsFg2L-MhA",
        "Lava Mobiles launch announcement",
    ),
}


def launch_note(model_key: str) -> str:
    record = _LAUNCH.get(model_key)
    if not record:
        return ""
    label, value, url, source = map(escape, record)
    return (
        f'<p class="mobile-fact-note" id="india-launch-price"><strong>{label}:</strong> {value}. '
        f'<a href="{url}" rel="noopener noreferrer">{source}</a>. '
        + ('Historical reference only.</p>' if model_key == 'samsung|galaxy a06 5g' else
           'Historical reference only; current price and stock are not confirmed here.</p>')
    )


def covered_unknowns(model_key: str) -> set[str]:
    return {
        "redmi|a3x": {"ois"},  # The camera row still explicitly says Xiaomi did not specify it.
        "samsung|galaxy a06 5g": {"os upgrade promise"},  # Samsung India announced four generations.
    }.get(model_key, set())


def clean_sheet(model_key: str, rows: list[dict]) -> list[dict]:
    """Consolidate verified duplicate presentation, not source records or scores."""
    def row(key, label, value, source):
        return dict(key=key, label=label, value=value, source=source, source_label="India source")

    if model_key == "redmi|a3x":
        duplicates = {
            "Display resolution", "Display size", "Display details", "Refresh rate", "Display protection",
            "Battery and charging", "Wired charging", "Operating system", "Security updates",
            "Software / security support", "OS and security updates",
        }
        return [r for r in rows if r["label"] not in duplicates] + [
            row("display_type_description", "Display details",
                "6.71-inch Dot Drop, 1650 × 720 (268 ppi), up to 90 Hz in supported apps; "
                "500 nits, 1500:1 contrast, 8-bit colour and DC dimming. Corning Gorilla Glass (grade not specified).",
                _A3X),
            row("battery_capacity_description", "Battery capacity", "5,000 mAh typical", _A3X),
            row("wired_charging_max_w", "Wired charging", "Up to 10 W", _A3X),
            row("operating_system", "Software and support",
                "Android 14 at launch; two major Android upgrades and three years of security updates stated by Xiaomi.", _A3X),
        ]
    if model_key in {"samsung|galaxy a06 5g", "samsung|galaxy f70 pro 5g"}:
        f70 = model_key == "samsung|galaxy f70 pro 5g"
        size = next((r for r in rows if r["label"] == "Display size"), None)
        value = ("6.7-inch FHD+ Super AMOLED, up to 120 Hz" if f70 else
                 "6.7-inch HD+ PLS LCD, up to 90 Hz")
        out = [
            r for r in rows if (not size or r["label"] not in {"Display size", "Display details", "Refresh rate", "Display technology"})
            and r["key"] != "rated_battery_f70pro_buyer"
        ]
        if size:
            out.append(row("display_type_description", "Display details", value, size["source"]))
        if not f70:
            out.append(row("os_upgrade_generations", "OS upgrade promise",
                           "Four generations of OS upgrades announced at launch.", _A06_LAUNCH))
        else:
            out = [dict(r, value="6,000 mAh typical") if r["label"] == "Battery capacity" else r for r in out]
        return out
    if model_key == "lava|virat v1 pro 5g":
        # Keep one canonical row for each fact family. The underlying evidence
        # remains source-linked; only repeated presentation rows are removed.
        labels = {r["label"] for r in rows}
        drop = {"Processor", "Storage", "OS"}
        if "Dimensions/weight" in labels:
            drop.update({"Weight", "Dimensions (H × W × D)"})
        if "Durability" in labels:
            drop.add("Ingress protection")
        if "Software / security support" in labels:
            drop.add("Support")
        if "GPU" in labels:
            drop.add("Integrated GPU")
        if "Connectivity" in labels:
            drop.update({"Bluetooth", "Wi-Fi", "USB OTG", "SIM and microSD slot", "Connectivity/security"})
        conflict = ("Up to 1 TB via microSD; launch material calls the second position "
                    "shared/hybrid, but listing fields and hands-on reporting conflict, "
                    "so the exact tray layout is unconfirmed.")
        out = []
        for r in rows:
            if r["label"] in drop:
                continue
            if r["label"] in {"Expandable storage", "SIM and microSD slot"}:
                r = dict(r, value=conflict)
            out.append(r)
        return out
    return rows

"""Prepare source-linked phone GPU facts without changing commercial evidence."""
from datetime import date
from functools import lru_cache
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "phone_graphics_evidence.json"
DETAIL_EVIDENCE = "PHONE_GRAPHICS_REVIEW"
CHIPMAKERS = {"www.mediatek.com", "www.qualcomm.com", "docs.qualcomm.com",
              "www.unisoc.com", "semiconductor.samsung.com"}
DEVICE_MAKERS = {"apple.com", "samsung.com", "google.com", "oppo.com", "vivo.com", "iqoo.com",
                 "oneplus.in", "oneplus.com", "realme.com", "motorola.in", "motorola.com", "motorolanews.com",
                 "mi.com", "po.co", "infinixmobiles.in", "infinixmobility.com",
                 "lavamobiles.com", "tecno-mobile.com", "tecno.com", "tecno.in", "tecno-mobile.in", "nothing.tech", "cmf.tech",
                 "karbonnmobiles.com", "hmd.com", "nubia.com", "honor.com"}

def _host(url):
    try:
        p = urlsplit(str(url or ""))
        if p.scheme == "https" and not p.username and not p.password and not p.port:
            return p.hostname or ""
    except ValueError:
        pass
    return ""

def _device_source(url):
    host = _host(url)
    return any(host == domain or host.endswith("." + domain) for domain in DEVICE_MAKERS)

@lru_cache(maxsize=1)
def _sources():
    records = json.loads(SOURCE.read_text(encoding="utf-8"))
    date.fromisoformat(records["checked_on"])
    for key, row in records["platforms"].items():
        host = _host(row["source_url"])
        kind = row["source_kind"]
        accepted = (host in CHIPMAKERS if kind == "chipmaker" else
                    host == "www.notebookcheck.net" if kind == "independent_lab" else
                    _device_source(row["source_url"]) if kind == "phone_manufacturer" else False)
        if (not accepted or row["precision"] not in {"family_only", "model"} or not row["value"]):
            raise ValueError(f"Unverified graphics evidence: {key}")
    for key, row in records["model_platforms"].items():
        source = row["source_url"]
        retail = (row.get("source_kind") == "exact_retailer_listing" and _host(source) == "www.flipkart.com"
                  and re.search(r"/p/itm[a-z0-9]+$", urlsplit(source).path))
        if row["platform"] not in records["platforms"] or not (_device_source(source) or retail):
            raise ValueError(f"Unverified model-to-platform link: {key}")
    for key, row in records.get("model_gpus", {}).items():
        url = row["source_url"]
        device = row["source_kind"] == "phone_manufacturer" and _device_source(url)
        hands_on = (key == "tecno|pova curve 5g" and row["source_kind"] == "independent_lab"
                    and url == "https://www.gsmarena.com/tecno_pova_curve_hands_on-review-2845.php")
        if not (device or hands_on) or row["precision"] not in {"family_only", "model"} or not row["value"]:
            raise ValueError(f"Unverified exact phone GPU source: {key}")
    return records

def platform_key(text):
    """Remove presentation terms only; refuse fuzzy generations or custom suffixes."""
    raw = str(text or "").casefold()
    if re.search(r"\b(?:varies|variant-specific|depends|varies by region)\b", raw):
        return ""
    raw = raw.translate(str.maketrans({"®":"", "™":"", "–":"-", "‑":"-"}))
    raw = raw.lstrip(" :").split(";")[0].split(",")[0].split("|")[0]
    raw = re.sub(r"\s*\(.*?\)", "", raw)
    raw = re.sub(r"^flagship\s+", "", raw)
    raw = re.sub(r"^(?:mediatek|qualcomm|samsung|google)\s+", "", raw)
    raw = re.sub(r"^snapdragon(?=\d)", "snapdragon ", raw)
    raw = re.sub(r"\s+(?:octa[ -]core(?: processor)?|5g|processor|mobile platform|chipset|flagship|for india)$", "", raw.strip(" ."))
    raw = re.sub(r"\s+(?:5g|mobile platform)$", "", raw)
    raw = re.sub(r"\s+", " ", raw).strip(" .")
    return raw

def graphics_for(card):
    """Prefer existing device-level evidence, then exact, sourced chipset cross-reference."""
    specs = card.get("specifications") or {}
    oem_gpu = specs.get("gpu") or {}
    if isinstance(oem_gpu, dict) and oem_gpu.get("value") and _host(oem_gpu.get("source_url")):
        return oem_gpu

    records = _sources()
    # The generic S24 and S24+ entries lack a market-specific SoC pairing.
    # Do not inherit the Snapdragon-only S24 Ultra GPU via a series page.
    if card.get("model_key") in {"samsung|galaxy s24", "samsung|galaxy s24 plus"}:
        return None
    chip = specs.get("chipset") or {}
    device_source = chip.get("source_url") if isinstance(chip, dict) else None
    key = platform_key(chip.get("value")) if isinstance(chip, dict) and _device_source(device_source) else ""
    # Use an explicitly reviewed exact model when the catalogue only had a CPU
    # speed or no processor evidence. Never overwrite an existing different chipset.
    override = records["model_platforms"].get(card.get("model_key"))
    if override and (not key or (not re.match(r"^(?:snapdragon|dimensity|tensor|exynos|helio|unisoc)\b", key))):
        key, device_source = override["platform"], override["source_url"]
    row = records.get("model_gpus", {}).get(card.get("model_key")) or records["platforms"].get(key)
    if not row:
        return None
    return {
        "label":"GPU", "value":row["value"], "source_url":row["source_url"],
        "checked_at":records["checked_on"], "source_kind":row["source_kind"],
        "precision":row["precision"], "chipset_source_url":device_source if row["source_url"] != device_source else None,
        "chipset_source_kind":"phone_manufacturer" if _device_source(device_source) else "exact_retailer_listing",
        "evidence_status":DETAIL_EVIDENCE, "applicability":"MODEL_SHARED",
    }

def enrich(card):
    """Only add display evidence; preserve other specs, eligibility and source ranking."""
    result = graphics_for(card)
    if result is None:
        return card
    existing = (card.get("specifications") or {}).get("gpu")
    if existing is result:
        return card
    card.setdefault("specifications", {})["gpu"] = result
    # The optional market feed rejects a field missing from its explicit source
    # registry. Keep that check; add only the reviewed GPU evidence URL.
    if card.get("market_intake"):
        urls = card.setdefault("source_urls", [])
        if result["source_url"] not in urls:
            urls.append(result["source_url"])
    if "missing_specifications" in card:
        card["missing_specifications"] = [key for key in card["missing_specifications"] if key != "gpu"]
    if "available_specification_fields" in card and "GPU" not in card["available_specification_fields"]:
        card["available_specification_fields"].append("GPU")
    return card

def display_label(spec):
    return {"chipmaker":"Chipset manufacturer", "independent_lab":"Independent hardware check"}.get(spec.get("source_kind"), "Manufacturer source")

def short_gpu(spec, hindi=False):
    text = str(spec.get("value") or "")
    if spec.get("precision") == "family_only":
        text += " (मॉडल नंबर प्रकाशित नहीं)" if hindi else " (model number not listed)"
    return text

#!/usr/bin/env python3
"""Publish manufacturer-linked Indian Q3 2026 shipment-signal research.

The Omdia report names device families supporting shipments, NOT a unit-
ranked list of India's ten best-selling models. Missing identities become
a research intake, never canonical variant/price/ranking admissions.
"""
from __future__ import annotations
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from python.category_research_pages import SITE, esc, doc, schema

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "india_q3_2026_sales_priority_models.json"
CATALOGUE = ROOT / "data" / "mobile_research_catalogue.json"
ROUTE = "/phones/india-market-demand-q3-2026/"
REPORT_HOST = "omdia.tech.informa.com"
OFFICIAL_HOSTS = {
 "Samsung":"samsung.com", "vivo":"vivo.com", "Redmi":"mi.com",
 "OPPO":"oppo.com", "Apple":"apple.com", "POCO":"mi.com"
}


def display_name(row):
    brand=str(row.get("brand") or "").strip(); model=str(row.get("model") or "").strip()
    return model if model.casefold().startswith(brand.casefold()+" ") else (brand+" "+model).strip()

def _identity(model):
    return (str(model.get("brand") or "").lower(), str(model.get("model") or "").lower())

def validate():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    cards = catalogue["model_cards"]
    card_ids = {str(c["model_key"]).lower() for c in cards}
    if len(cards) != 232:
        raise ValueError("Original research catalogue changed: refuse promotion")
    if data.get("mode") != "RESEARCH_PRIORITY_SHIPMENT_DRIVERS_NO_MODEL_SALES_RANK":
        raise ValueError("Unapproved market-signal mode")
    if data.get("source_period") != "2026-Q3" or data.get("original_primary_catalogue_model_count") != 232:
        raise ValueError("Incorrect source period or core catalogue denominator")
    report = urlsplit(data.get("sales_evidence_url", ""))
    if report.scheme != "https" or report.hostname != REPORT_HOST:
        raise ValueError("Missing original Omdia market source")
    rows = data.get("models")
    if not isinstance(rows, list) or len(rows) != 10:
        raise ValueError("Exactly 10 editorial reference model rows required")
    seen=set()
    existing=missing=0
    for row in rows:
        key=str(row.get("repository_model_key") or "")
        expected="|".join(_identity(row))
        if key != expected or key in seen:
            raise ValueError("Duplicate or mismatched model identity: " + key)
        seen.add(key)
        exists = key in card_ids
        status = "EXISTING_232_MODEL" if exists else "NEW_SOURCE_REVIEWED_INTAKE_ONLY"
        if row.get("repository_snapshot_status") != status:
            raise ValueError("Mismatch vs original source catalogue: " + key)
        existing+=int(exists);missing+=int(not exists)
        official = urlsplit(row.get("official_spec_url") or "")
        host=OFFICIAL_HOSTS.get(row["brand"])
        if official.scheme!="https" or not host or not (official.hostname==host or
           (official.hostname or "").endswith("."+host)):
            raise ValueError("Non-manufacturer source for " + key)
        specs=row.get("specs")
        if not isinstance(specs,list) or len(specs)<5:
            raise ValueError("No meaningful official specifications for " + key)
        if any(not x.get("label") or not x.get("value") or x.get("source_url")!=row["official_spec_url"] for x in specs):
            raise ValueError("Invalid source provenance for " + key)
        if row.get("merchant_offer_eligible") is not False or row.get("price_inr") is not None or row.get("stock") is not None or row.get("performance_score") is not None:
            raise ValueError("Sales reference promoted to commerce/performance")
        if not row.get("notes"):
            raise ValueError("Regional/family scope not disclosed")
    if existing!=4 or missing!=6:
        raise ValueError(f"Reconciliation changed: {existing} already present, {missing} new")
    return data

def slug(model):
    return re.sub(r"[^a-z0-9]+","-",model["repository_model_key"].replace("|","-")).strip("-")

def model_route(row):
    return ROUTE+slug(row)+"/"

def _detail(row):
    title=display_name(row)
    route=model_route(row)
    facts="".join('<div class="cr-fact"><dt>'+esc(f["label"])+
      '</dt><dd>'+esc(f["value"])+
      ' <a href="'+esc(f["source_url"])+'" rel="noopener noreferrer" target="_blank">Manufacturer source</a></dd></div>'
      for f in row["specs"])
    from python.spec_sheet import render as render_spec_sheet
    entries = [{"key": "", "label": fact["label"], "value": fact["value"], "source": fact["source_url"],
                "source_label": "Manufacturer source"} for fact in row["specs"]]
    # This research page has its own editorial source. Include the audited
    # rated battery only when both exact model identity and OEM URL match.
    from python.phone_spec_completeness_reviews import source_manifest
    reviewed = source_manifest()["models"].get(row["repository_model_key"], {}).get("fields", {})
    rated = reviewed.get("battery_rated_mah")
    if rated and not rated.get("status") and rated.get("source_url") == row["official_spec_url"]:
        if not any(e["label"].casefold() == rated["label"].casefold() for e in entries):
            entries.append({"key": "battery_rated_mah", "label": rated["label"], "value": rated["value"],
                            "source": rated["source_url"], "source_label": "Manufacturer source"})
    if row["repository_model_key"] == "poco|x8 5g":
        # The Q3 record uses a global technical sheet, but the India phone has
        # a different battery. This display override does not change the feed.
        entries = [e for e in entries if e["label"] != "Battery"]
        entries.append({"key": "battery_mah_typical", "label": "Battery capacity (India)",
                        "value": "9,000 mAh on the Indian model.",
                        "source": "https://www.poco.in/product-details/X8",
                        "source_label": "POCO India"})
    sheet = render_spec_sheet(entries)
    variant_sheet = ""
    # The market report is series-level. Display exact retail evidence separately
    # and never mix it into the manufacturer-sourced section or other variants.
    if row["repository_model_key"] == "poco|x8 5g":
        scoped_url = "https://www.flipkart.com/poco-x8/p/itmf2e6bc9e517e0"
        scoped_rows = []
        for field in ("usb_otg", "sim_type"):
            fact = reviewed.get(field, {})
            if (fact.get("source_kind") == "exact_india_listing"
                    and fact.get("source_url") == scoped_url and not fact.get("status")):
                scoped_rows.append({"key": field, "label": fact["label"], "value": fact["value"],
                                    "source": scoped_url, "source_label": "Reviewed India retailer listing"})
        if scoped_rows:
            variant_sheet = '<h2>India variant: Fiery Orange 6 GB / 128 GB</h2>' + render_spec_sheet(scoped_rows)
    status="Also in our main phone list" if row["repository_snapshot_status"]=="EXISTING_232_MODEL" else "New addition, specs from the maker"
    body=f'''<p class="cr-crumb"><a href="/">Home</a> / <a href="/phones/">Phones</a> /
<a href="{ROUTE}">India Q3 2026 market research</a> / {esc(title)}</p>
<article class="cr-detail"><p class="cr-eyebrow">Model-level market research · {esc(status)}</p>
<h1>{esc(title)}</h1>
<p class="cr-lead">Industry analysts named this phone (or its series) among the models behind India smartphone shipments in Q3 2026. That is not a bestseller rank, and it does not tell you which RAM/storage version sold.</p>
<h2>Manufacturer-sourced technical facts</h2>{sheet}
<p><a href="{esc(row["official_spec_url"])}" target="_blank" rel="noopener noreferrer">View original maker specifications</a></p>
{variant_sheet}
<h2>Important model and sales limitations</h2><p>{esc(row["notes"])}</p>
<ul><li>The market report names a model or series, not a colour, RAM/storage version or sales rank</li>
<li>This page shows no live price, stock, buy link or performance score</li>
<li>Manufacturer claims are not independent measurements of battery life, camera quality or gaming</li>
<li>Check the exact Indian model and the seller's terms before you buy</li></ul>
<p>Sales source: <a href="{esc(row["source_report_url"])}" target="_blank" rel="noopener noreferrer">Omdia India Q3 2026 report</a></p>
<p><a href="{ROUTE}">Back to India Q3 2026 market research</a> · <a href="/phones/">Browse phone specifications</a></p>
</article>'''
    if row["repository_model_key"] == 'redmi|redmi a7':
        body = body.replace("</h1>", '</h1><section id="buyer-verdict"><h2>Who should buy the Redmi A7?</h2>\n<p><strong>Consider it for basic 4G use if you need a large HD+ screen and a charger in the India box.</strong> Xiaomi lists 5,200 mAh typical, 15 W incoming charging, and 7.5 W wired reverse charging. Reverse charging supplies another device, not faster charging of the phone.</p>\n<h3 id="buyer-variants">Which India version?</h3><p>Xiaomi India lists 3 GB + 64 GB. Virtual memory uses part of the built-in storage; it is not extra physical RAM.</p>\n<h3 id="buyer-comparison">Redmi A7 or Redmi 15A 5G?</h3><p>The <a href="/phones/india-market-demand-q3-2026/redmi-redmi-15a-5g/">Redmi 15A 5G</a> is the option here for 5G or more storage. It also has a larger listed 6,300 mAh typical battery, but both list 15 W incoming charging.</p>\n<details><summary>Is this the Redmi A7 Pro 5G?</summary><p>No. This is the Redmi A7 4G, not either version of the separately named A7 Pro.</p></details>\n<p><a href="https://www.mi.com/in/product/redmi-a7/specs/">Xiaomi India A7 technical specs</a> · <a href="https://www.mi.com/in/product/redmi-a7/">Xiaomi India A7 box details</a> · <a href="https://www.mi.com/in/product/redmi-15a-5g/specs/">Xiaomi India Redmi 15A specs</a>.</p></section>', 1)
    if row["repository_model_key"] == 'samsung|galaxy a07 5g':
        body = body.replace("</h1>", '</h1><section id="buyer-verdict"><h2>Who should buy the Galaxy A07 5G?</h2>\n<p><strong>Consider it if you want 5G and a 6,000 mAh typical battery in a phone with a published software-support policy.</strong> Its 120 Hz screen is HD+, not Full HD+.</p>\n<h3 id="buyer-variants">Which India version?</h3><p>Choose 4 GB + 128 GB if your use is light or 6 GB + 128 GB if you switch apps often. Both have the same internal storage.</p>\n<h3 id="buyer-comparison">Galaxy A07 5G or Galaxy A17 5G?</h3><p>Compare the <a href="/phones/india-market-demand-q3-2026/samsung-galaxy-a17-5g/">Galaxy A17 5G</a> for the FHD+ Super AMOLED panel and stabilized main camera. The A07 has a larger listed typical capacity; capacity alone does not predict runtime.</p>\n<details><summary>Is this the Galaxy A07 LTE?</summary><p>No. This page covers the SM-A076B 5G family, not the separately listed Galaxy A07 LTE.</p></details>\n<p><a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a07-5g-black-128gb-sm-a076bzkcins/">Samsung India A07 5G</a> · <a href="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a07-5g-black-128gb-sm-a076bzkbins/buy/">Samsung India variant selector</a> · <a href="https://www.samsung.com/in/business/smartphones/galaxy-a/galaxy-a17-5g-blue-128gb-sm-a176bzbminu/">Samsung India A17 5G</a>.</p></section>', 1)
    if row["repository_model_key"] == 'samsung|galaxy a17 5g':
        body = body.replace("</h1>", '</h1><section id="buyer-verdict"><h2>Who should buy the Galaxy A17 5G?</h2>\n<p><strong>Consider it for a stabilized 50 MP main camera and a sharper FHD+ Super AMOLED screen.</strong> The panel is rated up to 90 Hz, not the 120 Hz of the A27 5G.</p>\n<h3 id="buyer-variants">Which India version?</h3><p>Samsung India announced 6 GB + 128 GB, 8 GB + 128 GB and 8 GB + 256 GB. Pick 256 GB if you keep large offline files; the two 8 GB models have the same physical RAM.</p>\n<h3 id="buyer-comparison">Galaxy A17 5G or Galaxy A27 5G?</h3><p>Compare the <a href="/phones/india-market-demand-q3-2026/samsung-galaxy-a27-5g/">A27 5G</a> if you want 120 Hz. Both list optical stabilization on the main camera; the other rear lenses are not why the main-camera OIS claim applies.</p>\n<details><summary>Does OIS apply to the 5 MP ultrawide?</summary><p>The India launch describes OIS on the 50 MP main camera. Do not infer OIS on the ultrawide or macro camera.</p></details>\n<p><a href="https://www.samsung.com/in/business/smartphones/galaxy-a/galaxy-a17-5g-blue-128gb-sm-a176bzbminu/">Samsung India A17 exact specifications</a> · <a href="https://news.samsung.com/in/samsung-launches-stylish-galaxy-a17-5g-with-ai-innovations-enhanced-durability-and-ois-enabled-no-shake-camera">Samsung India A17 launch configurations</a> · <a href="https://news.samsung.com/in/samsung-galaxy-a27-5g-a-smartphone-built-for-a-young-users">Samsung India A27</a>.</p></section>', 1)
    if row["repository_model_key"] == 'samsung|galaxy a27 5g':
        body = body.replace("</h1>", '</h1><section id="buyer-verdict"><h2>Who should buy the Galaxy A27 5G?</h2>\n<p><strong>Consider it if you want a 120 Hz Super AMOLED display and a 50 MP main camera with OIS.</strong> The 5 MP ultrawide is a separate camera, and its megapixel figure is not a promise of low-light quality.</p>\n<h3 id="buyer-variants">Which India version?</h3><p>India launch options were 6 GB + 128 GB, 8 GB + 128 GB and 8 GB + 256 GB. More RAM does not always mean more storage; select the exact combination.</p>\n<h3 id="buyer-comparison">Is it worth choosing over the A17 5G?</h3><p>Choose the <a href="/phones/samsung-galaxy-a27-5g/">A27 5G main guide</a> if 120 Hz matters to you; the <a href="/phones/india-market-demand-q3-2026/samsung-galaxy-a17-5g/">A17 5G</a> has a 90 Hz panel and still gets a stabilized main camera.</p>\n<details><summary>Does the launch list prove which version sold most?</summary><p>No. It establishes the offered configurations, not which one shipped or is available to your PIN code today.</p></details>\n<p><a href="https://news.samsung.com/in/samsung-galaxy-a27-5g-a-smartphone-built-for-a-young-users">Samsung India A27 features</a> · <a href="https://news.samsung.com/in/samsung-galaxy-a27-5g-launches-in-india-at-inr-28999-with-cashback-and-zero-down-payment-emi-schemes">Samsung India A27 launch variants</a> · <a href="https://www.samsung.com/in/business/smartphones/galaxy-a/galaxy-a17-5g-blue-128gb-sm-a176bzbminu/">Samsung India A17 specifications</a>.</p></section>', 1)
    if row["repository_model_key"] == 'vivo|y11 5g':
        body = body.replace("</h1>", '</h1><section id="buyer-verdict"><h2>Who should buy the vivo Y11 5G?</h2>\n<p><strong>Consider it if you want 5G and a 6,500 mAh typical battery and can live with 15 W charging.</strong> The 120 Hz option does not make the HD+ screen Full HD+.</p>\n<h3 id="buyer-variants">Which India version?</h3><p>The maker lists 4 GB + 64 GB and 4 GB + 128 GB. Pick 128 GB for more local storage; it does not increase physical RAM.</p>\n<h3 id="buyer-comparison">Y11 5G or Y21 5G?</h3><p>See the <a href="/phones/india-market-demand-q3-2026/vivo-y21-5g/">Y21 5G</a> if quicker top-ups matter: it lists 44 W and the same 6,500 mAh typical capacity. Neither number is a tested recharge or runtime estimate here.</p>\n<details><summary>Does the 128 GB version have extra physical RAM?</summary><p>No. Both listed versions have 4 GB; extended RAM uses storage.</p></details>\n<p><a href="https://www.vivo.com/in/products/param/y11-5g/">vivo India Y11 specifications</a> · <a href="https://www.vivo.com/in/products/param/y21-5g">vivo India Y21 specifications</a>.</p></section>', 1)
    if row["repository_model_key"] == 'vivo|y21 5g':
        body = body.replace("</h1>", '</h1><section id="buyer-verdict"><h2>Who should buy the vivo Y21 5G?</h2>\n<p><strong>Consider it if you want the same 6,500 mAh typical capacity as vivo\'s Y11 5G, with 44 W instead of 15 W charging.</strong> Its 1600 × 720 resolution remains HD+, even at higher refresh.</p>\n<h3 id="buyer-variants">Which India version?</h3><p>vivo lists India 128 GB configurations with 4 GB, 6 GB or 8 GB physical RAM. Its India store also identifies a 4 GB + 64 GB SKU. Choose the exact memory and storage pairing rather than the family name.</p>\n<h3>Where to compare it</h3><p>See our <a href="/phones/india-sales-coverage-2026/vivo-y21-5g/#buyer-comparison">Y21 5G buying comparison</a> before choosing a version. A similarly named Y21d in another region is a different model.</p>\n<details><summary>Does 44 W tell me how long a full charge takes?</summary><p>No. It is the supported charging power; conditions and the supplied or compatible charger affect actual charging time.</p></details>\n<p><a href="https://www.vivo.com/in/products/param/y21-5g">vivo India Y21 parameters</a> · <a href="https://shop.vivo.com/in/product/10360">vivo India Y21 exact store options</a> · <a href="https://www.vivo.com/in/products/param/y11-5g/">vivo India Y11 specifications</a>.</p></section>', 1)
    if row["repository_model_key"] == 'poco|x8 5g':
        body = body.replace("</h1>", '</h1><section id="buyer-verdict"><h2>Who should buy the POCO X8 5G?</h2><p><strong>Consider it if you want a large listed battery in a 5G phone and can live with a large screen.</strong> The exact India listings reviewed say 9,000 mAh. POCO’s 8,340 mAh figure is for the global model; it is not the India listing’s capacity.</p><h3 id="buyer-variants">Which India version?</h3><p>The India listings reviewed are 6 GB + 128 GB, 8 GB + 128 GB and 8 GB + 256 GB. The 8 GB + 128 GB option adds physical memory without increasing storage. Do not assume the globally listed 12 GB variant is sold in India.</p><h3 id="buyer-comparison">What else should you compare?</h3><p>The <a href="/phones/poco-x7-pro/">X7 Pro 5G</a> is an alternative if the included 90 W adapter in its reviewed India 8 GB + 256 GB pack matters more to you than the X8’s larger listed battery. That X7 Pro listing specifies 6,550 mAh. Capacity and adapter ratings are not measured times.</p><details><summary>Why do some lists quote 8,340 mAh?</summary><p>That is the figure on POCO’s global X8 specification page. The linked Indian 6 GB + 128 GB and 8 GB + 256 GB listings give 9,000 mAh. Do not treat global RAM, package or battery details as Indian configurations.</p></details><p><strong>Box contents (Black, 6 GB + 128 GB):</strong> The <a href="https://www.flipkart.com/poco-x8-black-128-gb/p/itm10ec9973956cf">reviewed India listing</a> lists the phone, adapter, USB-C cable, SIM tool, case, quick-start guide and warranty card. It does not give the adapter wattage; 67 W is the phone’s listed charging power.</p><p><a href="https://www.flipkart.com/product/p/itme5971a702d6f4">Flipkart India X8 6 GB + 128 GB</a> · <a href="https://www.flipkart.com/poco-x8-black-128-gb/p/itmf4de4d1131ca6">Flipkart India X8 8 GB + 128 GB</a> · <a href="https://www.flipkart.com/poco-x8-5g-black-256-gb/p/itm54d793f4001d7">Flipkart India X8 8 GB + 256 GB</a> · <a href="https://www.po.co/global/product/poco-x8/specs/">POCO global X8 specifications</a> · <a href="https://www.flipkart.com/poco-x7-pro-5g-nebula-green-256-gb/p/itm8f21ab157cc72">Flipkart India X7 Pro 8 GB + 256 GB</a>.</p></section>', 1)
    if row["repository_model_key"] == 'apple|iphone 17':
        body = body.replace('</h1>', '</h1>' + '<section id="buyer-verdict"><h2>Who should buy the iPhone 17?</h2>\n<p>Choose the base iPhone 17 if you want Apple’s adaptive display up to 120 Hz without paying for a dedicated long-zoom camera. Its 2× framing comes from the main sensor.</p>\n<h3 id="buyer-variants">Which India variant?</h3><p>Choose 256 GB for lighter local storage or 512 GB if you regularly keep large videos on the phone. Apple lists both India capacities.</p>\n<h3 id="buyer-comparison">What else should you compare?</h3><p>The <a href="/phones/apple-iphone-17-pro/">iPhone 17 Pro</a> adds a separate stabilized 4× camera for distant subjects. If you primarily frame at 1× and 2×, the base model already covers those options.</p>\n<details><summary>Does the market report show today’s sales rank?</summary><p>No. It is a historical shipment signal. Use the <a href="/phones/apple-iphone-17/">main iPhone 17 guide</a> for the model’s full buying context.</p></details>\n<p><a href="https://support.apple.com/en-in/125089">India manufacturer specifications</a> · <a href="https://support.apple.com/en-in/125090">Comparison source</a>.</p></section>', 1)
    if row["repository_model_key"] == 'redmi|redmi 15a 5g':
        body = body.replace('</h1>', '</h1>' + '<section id="buyer-verdict"><h2>Who should buy the Redmi 15A 5G?</h2>\n<p>Consider it for everyday 5G and a maker-published update policy in an entry-level phone. Xiaomi India lists four years of Android updates and six years of security updates. The 6.9-inch display is HD+, not Full HD+.</p>\n<h3 id="buyer-variants">Which India variant?</h3><p>The India options are 4 GB + 64 GB, 4 GB + 128 GB and 6 GB + 128 GB. Choose 128 GB if you want room for more offline media and the 6 GB variant if you regularly switch among apps.</p>\n<h3 id="buyer-comparison">What else should you compare?</h3><p>Compare the <a href="/phones/india-sales-coverage-2026/vivo-y21-5g/">vivo Y21 5G</a> if quicker top-ups are more important. vivo lists 44 W, compared with 15 W on the Redmi; these are supported powers, not recharge time tests.</p>\n<details><summary>Is 7.5 W the regular charging speed?</summary><p>No. Xiaomi lists up to 7.5 W for wired reverse charging another device. Its supported input and bundled adapter are both 15 W.</p></details>\n<p><a href="https://www.mi.com/in/product/redmi-15a-5g/specs/">India manufacturer specifications</a> · <a href="https://www.vivo.com/in/products/param/y21-5g">Comparison source</a>.</p></section>', 1)
    if row["repository_model_key"] == "oppo|reno16 5g":
        from python.phone_buyer_rollout import RENO16_NOTE, render as render_buyer
        from python.phone_public_price_checks import listing_price
        buyer_content = render_buyer(RENO16_NOTE, title, [], sheet, "", model_key=row["repository_model_key"])
        prefix, rest = body.split('<h1>', 1)
        _, rest = rest.split('</h1>', 1)
        market = rest.split('<h2>Important model and sales limitations</h2>', 1)[1]
        body = (prefix + f'<h1>{esc(title)} India: Specs, Variants &amp; Buying Guide</h1>'
                + listing_price(row["repository_model_key"]) + buyer_content + '<h2>India market research and limitations</h2>'
                + '<p>Omdia named this phone or its series among Q3 2026 shipment drivers. This is not a bestseller rank or proof that a specific variant sold.</p>'
                + market)
    content=doc(title+(" India buying guide and market research" if row["repository_model_key"] == "oppo|reno16 5g" else " India model research"),
      "India model-level manufacturer facts and Q3 2026 shipment-signal research for "+title+". No ranked sales figures or live prices.",
      route,body,schema(title,route,"phones"))
    # Non-indexable until certified editorial status/variant review. The
    # substantive category hub stays indexable with the original market source.
    content = content.replace('name="robots" content="index,follow"',
      'name="robots" content="noindex,follow"',1)
    from python.india_missing_eight_pages import INDEXABLE_KEYS, _route as coverage_route
    if row["repository_model_key"] in INDEXABLE_KEYS:
        # One indexable page per phone: the sales-coverage page is canonical.
        content = content.replace(f'rel="canonical" href="https://coupon-world.in{route}"',
            f'rel="canonical" href="https://coupon-world.in{coverage_route(row["repository_model_key"])}"', 1)
    return content

def _hub(data):
    rows=data["models"]
    items=[]
    for row in rows:
        state="Specifications from manufacturer"
        summary="".join('<div class="cr-fact"><dt>'+esc(f["label"])+
             '</dt><dd>'+esc(f["value"])+'</dd></div>' for f in row["specs"][:3])
        items.append('<article class="cr-card"><div class="cr-card-head"><span class="cr-tag">'+
            esc(row["brand"])+'</span><span class="cr-check">'+esc(state)+'</span></div><h3>'+
            '<a href="'+model_route(row)+'">'+esc(display_name(row))+
            '</a></h3><p class="cr-muted">Industry report: '+esc(row["market_report_name"])+
            '</p><dl class="cr-facts">'+summary+
            '</dl><p>'+esc(row["notes"])+'</p><div class="cr-card-foot">'+
            '<a href="'+model_route(row)+'">Inspect research</a> · '+
            '<a href="'+esc(row["official_spec_url"])+
            '" target="_blank" rel="noopener noreferrer">Maker source</a></div></article>')
    body=f'''<p class="cr-crumb"><a href="/">Home</a> / <a href="/phones/">Phones</a> / India market coverage</p>
<section class="cr-hero"><p class="cr-eyebrow">2026 Q3 · India smartphone shipment signals</p>
<h1>Phones in India’s Q3 2026 shipment report</h1>
<p>{esc(data["ranking_disclosure"])}</p>
<p>These ten research entries cover phones or families mentioned as shipment drivers. The report does not rank these ten models by units sold.</p>
<p>Primary source: <a href="{esc(data["sales_evidence_url"])}" target="_blank" rel="noopener noreferrer">Omdia, 19 October 2026</a>.</p></section>
<section><h2>The ten model-level research references</h2>
<p>Listed by manufacturer group, not sales position. Models cited as families/series are identified explicitly.</p>
<div class="cr-grid">{''.join(items)}</div></section>
<section class="cr-guidance"><h2>How to use this research</h2>
<p>Use the manufacturer links to compare specifications. Confirm the India variant, price and stock with the retailer before buying.</p>
<p>See the existing <a href="/phones/">phone specification library</a> and <a href="/guides/phone-budget-guides/">budget research guides</a>.</p></section>'''
    return doc("India sales-report model coverage, Q3 2026",
        "Research-backed coverage check for ten smartphone model families named by Omdia for India Q3 2026 shipments; not a unit-ranked Top 10.",
        ROUTE,body,schema("India smartphone market coverage Q3 2026",ROUTE,"phones"))

def publish_sales_priority(destination):
    data=validate()
    out=destination/ROUTE.lstrip("/")
    out.mkdir(parents=True,exist_ok=True)
    (out/"index.html").write_text(_hub(data),encoding="utf-8")
    for row in data["models"]:
        p=out/slug(row)
        p.mkdir(parents=True,exist_ok=True)
        (p/"index.html").write_text(_detail(row),encoding="utf-8")
    ns="http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns)
    path=destination/"sitemap.xml"
    tree=ET.parse(path);root=tree.getroot()
    url=SITE+ROUTE
    if url in {str(el.text) for el in root.findall(f"{{{ns}}}url/{{{ns}}}loc")}:
        raise ValueError("Duplicate market research sitemap entry")
    el=ET.SubElement(root,f"{{{ns}}}url")
    ET.SubElement(el,f"{{{ns}}}loc").text=url
    tree.write(path,encoding="utf-8",xml_declaration=True)
    print("India Q3 2026 market coverage: 10 model research pages, 6 new intake models")
    return url

"""Manually reviewed India buyer notes for the Nord 4-style rollout.

Only named, source-checked models opt in. No price, stock, scoring or
recommendation-engine claims are generated from these editorial cards.
"""
from __future__ import annotations

from html import escape

ONEPLUS = "https://www.oneplus.in/13r/specs"
SAMSUNG = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a36-5g-awesome-white-128gb-sm-a366ezajins/"
SAMSUNG_VARIANTS = "https://www.samsung.com/in/smartphones/galaxy-a36/buy/"
NOTHING = "https://nothing.community/d/27793/5"
NOTHING_SPECS = "https://in.nothing.tech/products/phone-3a"
IQOO = "https://www.iqoo.com/in/product/productDetails?id=64"
IQOO_PARAMS = "https://www.iqoo.com/in/products/param/neo10"

BUYER_NOTES = {
    "oppo|find x9 5g": {
        "fit": "Consider it if you want a 6.59-inch 120 Hz display, a 7,025 mAh typical battery and a dedicated telephoto camera.",
        "tradeoff": "These specifications do not establish battery life, camera quality or sustained gaming performance. Compare independent tests if those decide your purchase.",
        "source": "https://www.oppo.com/in/smartphones/series-find-x/find-x9/specs/",
        "variants_source": "https://www.oppo.com/in/smartphones/series-find-x/find-x9/specs/",
        "variants": (
            ("12 GB + 256 GB", "The lower-capacity India configuration; OPPO lists LPDDR5X RAM and UFS 4.1 storage."),
            ("16 GB + 512 GB", "Twice the storage and more RAM; useful only if your apps or offline files need the extra capacity."),
        ),
        "facts": (("battery_rated_mah", "Rated battery capacity", "6,840 mAh rated (25.65 Wh) for India model CPH2797; this is capacity, not measured screen time.", "https://www.oppo.com/in/smartphones/series-find-x/find-x9/specs/"),),
        "faq": ("Does 7,025 mAh tell me how long the battery lasts?", "No. It is OPPO’s typical capacity figure. Battery runtime depends on use and needs independent testing.", "https://www.oppo.com/in/smartphones/series-find-x/find-x9/specs/"),
    },
    "nothing|phone 3a": {
        "fit": "Consider it if you want a dedicated 2× portrait camera and the Glyph lights.",
        "tradeoff": "Skip it if wireless charging matters. Charging is wired, up to 50 W.",
        "source": NOTHING_SPECS, "variants_source": NOTHING,
        "variants": (
            ("8 GB + 128 GB", "Choose this if you mostly stream and keep few large apps offline."),
            ("8 GB + 256 GB", "Same RAM, twice the storage for downloads and video."),
        ),
        "facts": (("india_configurations", "India RAM and storage", "8 GB + 128 GB or 8 GB + 256 GB at launch.", NOTHING),),
        "faq": ("Is this the same as the Phone (3a) Pro?", "No. This page covers the standard Phone (3a), with a 2× telephoto camera.", NOTHING),
    },
    "samsung|galaxy a36 5g": {
        "fit": "Consider it if you plan to keep your phone for several years: Samsung promises six OS generations and six years of security updates.",
        "tradeoff": "Look elsewhere for a dedicated zoom lens. Samsung lists a 50 MP main camera, an 8 MP ultrawide and a 5 MP macro.",
        "source": SAMSUNG, "variants_source": SAMSUNG_VARIANTS,
        "variants": (
            ("8 GB + 128 GB", "The smaller option if you do not keep many large files offline."),
            ("8 GB or 12 GB + 256 GB", "More space for apps and video. Choose 12 GB only if you need the extra RAM."),
        ),
        "facts": (("india_configurations", "India RAM and storage", "8 GB + 128 GB, 8 GB + 256 GB or 12 GB + 256 GB in Samsung India’s buying tool.", SAMSUNG_VARIANTS),),
        "faq": ("Is the ultrawide 12 MP?", "No. It is 8 MP; 12 MP is the front camera.", SAMSUNG),
    },
    "oneplus|13r": {
        "fit": "Consider it for the Snapdragon 8 Gen 3 and a dedicated 50 MP 2× telephoto camera.",
        "tradeoff": "It weighs 206 g. The front camera records up to 1080p at 30 fps, so skip it if you specifically need 4K selfie video.",
        "source": ONEPLUS, "variants_source": ONEPLUS,
        "variants": (
            ("12 GB + 256 GB", "UFS 4.0. Start here if you do not keep a large offline library."),
            ("16 GB + 512 GB", "Also UFS 4.0; the upgrade is capacity, not a different storage standard."),
        ),
        "facts": (
            ("front_video", "Front video recording", "Up to 1080p at 30 fps.", ONEPLUS),
            ("telephoto_zoom", "Telephoto optical zoom", "2× optical zoom on the dedicated 50 MP camera.", ONEPLUS),
        ),
        "faq": ("What does the 6,000 mAh rating mean?", "OnePlus lists 6,000 mAh typical and 5,860 mAh rated. Neither is a screen-time result.", ONEPLUS),
    },
    "iqoo|neo 10": {
        "fit": "Consider it if gaming and charging matter: Snapdragon 8s Gen 4, a 7,000 mAh typical battery and up to 120 W wired charging.",
        "tradeoff": "Look elsewhere for a dedicated telephoto camera or if you prefer a lighter phone. iQOO lists a main camera and ultrawide, and a weight of 206 g.",
        "source": IQOO_PARAMS, "variants_source": IQOO,
        "variants": (
            ("8 GB + 128 GB", "iQOO’s UFS 4.1 footnote does not cover this configuration."),
            ("8 GB or 12 GB + 256 GB; 16 GB + 512 GB", "iQOO confirms UFS 4.1 for both storage capacities."),
        ),
        "facts": (("bypass_charging", "Bypass charging", "iQOO lists a bypass mode that prioritizes powering the phone during supported gaming use.", IQOO),),
        "faq": ("Is its battery 6,800 or 7,000 mAh?", "Both are manufacturer figures: 6,800 mAh rated and 7,000 mAh typical, expressed at the equivalent single-cell voltage.", IQOO),
    },
    "oneplus|12": {
        "fit": "Consider it if you want a dedicated 3× optical zoom camera and wireless charging.",
        "tradeoff": "If you mainly carry your phone one-handed, compare it with a lighter option first: OnePlus lists 220 g.",
        "source": "https://www.oneplus.in/12/specs", "variants_source": "https://www.oneplus.in/12/specs",
        "variants": (
            ("12 GB + 256 GB", "Pick this if you do not maintain a large offline library."),
            ("16 GB + 512 GB", "The extra storage is useful for long video clips and large games."),
        ),
        "facts": (("telephoto_optical_zoom", "Telephoto optical zoom", "3× on the dedicated 64 MP lens.", "https://www.oneplus.in/12/specs"),),
        "faq": ("Does it charge wirelessly?", "OnePlus lists up to 50 W AIRVOOC wireless charging with compatible equipment.", "https://www.oneplus.in/12/specs"),
    },
    "oneplus|13": {
        "fit": "Consider it for Snapdragon 8 Elite performance and fast wired and wireless charging.",
        "tradeoff": "If you want 1 TB in a different finish, check the listing carefully. OnePlus India specifies 1 TB with Black Eclipse.",
        "source": "https://www.oneplus.in/13/specs", "variants_source": "https://www.oneplus.in/13/specs",
        "variants": (
            ("12 GB + 256 GB", "Start here for streaming, apps and ordinary photo storage."),
            ("16 GB + 512 GB", "Pick this if you keep large games or shoot and retain lots of video."),
            ("24 GB + 1 TB", "Listed for Black Eclipse; useful for a large offline library."),
        ),
        "facts": (("india_top_finish", "1 TB India finish", "24 GB RAM / 1 TB storage is listed for Black Eclipse.", "https://www.oneplus.in/13/specs"),),
        "faq": ("Is the storage type the same across variants?", "OnePlus India lists UFS 4.0 for the 256 GB, 512 GB and 1 TB options.", "https://www.oneplus.in/13/specs"),
    },
    "samsung|galaxy a56 5g": {
        "fit": "Consider it if your priorities are long software support and an ultrawide camera for group photos.",
        "tradeoff": "Choose a different model if you want dedicated optical zoom. Samsung lists a main, ultrawide and macro camera, not a telephoto.",
        "source": "https://www.samsung.com/in/business/smartphones/galaxy-a/galaxy-a56-5g-awesome-lightgray-256gb-sm-a566ezahins/",
        "variants_source": "https://www.samsung.com/in/smartphones/galaxy-a56/buy/",
        "variants": (
            ("8 GB + 128 GB", "Consider this if you do not store many large apps or videos locally."),
            ("8 GB or 12 GB + 256 GB", "Choose 256 GB for more space, and 12 GB RAM only if you need the extra headroom."),
        ),
        "facts": (("india_configurations", "India RAM and storage", "8 GB + 128 GB, 8 GB + 256 GB or 12 GB + 256 GB.", "https://www.samsung.com/in/smartphones/galaxy-a56/buy/"),),
        "faq": ("What update support does Samsung promise?", "Up to six generations of OS upgrades and up to six years of security updates.", "https://www.samsung.com/in/business/smartphones/galaxy-a/galaxy-a56-5g-awesome-lightgray-256gb-sm-a566ezahins/"),
    },
}


def _source(url: str, label: str) -> str:
    return f'<a href="{escape(url)}" rel="noopener noreferrer">{escape(label)}</a>'


def render(note: dict, title: str, retail_links: list[str], spec_sheet: str, photo: str, exact_variants: str = "") -> str:
    """Insert a purchase-first layout before the existing sources and related navigation."""
    cards = "".join(
        f'<div class="mobile-fact-card"><h3>{escape(label)}</h3><p>{escape(detail)}</p></div>'
        for label, detail in note["variants"]
    )
    question, answer, faq_source = note["faq"]
    return f'''<section class="cw-decision-lens" aria-labelledby="buyer-verdict"><div class="mobile-fact-note">
<h2 id="buyer-verdict">Who should buy the {escape(title)}?</h2>
<p><strong>{escape(note["fit"])}</strong> {escape(note["tradeoff"])} {_source(note["source"], "Original source")}.</p>
<p><a href="#buyer-variants">Choose a variant</a> · <a href="#buyer-retailers">Open retailer searches</a> · <a href="#specifications">See full specs</a></p>
</div></section>
{photo}
<section id="buyer-variants"><h2>Choose an India variant</h2><div class="mobile-fact-grid">{cards}</div>
<p class="mobile-fact-small">{_source(note["variants_source"], "India manufacturer source")}.</p>{exact_variants}</section>
<section id="buyer-retailers"><h2>Retailer search links</h2>
<p>{("This page shows no prices or stock claims. Retailer searches may list other models; match the exact RAM and storage configuration before deciding." if title == "OPPO Find X9 5G" else "No verified current price is shown here. Match the RAM and storage on the retailer’s page.")}</p>
<p class="mobile-fact-links">{" · ".join(retail_links)}</p></section>
<section id="specifications"><h2>Specifications and original sources</h2>{spec_sheet}</section>
<section><h2>Buyer FAQ</h2><details><summary>{escape(question)}</summary><p>{escape(answer)} {_source(faq_source,"Original source")}.</p></details></section>'''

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
}


def _source(url: str, label: str) -> str:
    return f'<a href="{escape(url)}" rel="noopener noreferrer">{escape(label)}</a>'


def render(note: dict, title: str, retail_links: list[str], spec_sheet: str, photo: str) -> str:
    """Insert a purchase-first layout before the existing sources and related navigation."""
    cards = "".join(
        f'<div class="mobile-fact-card"><h3>{escape(label)}</h3><p>{escape(detail)}</p></div>'
        for label, detail in note["variants"]
    )
    question, answer, faq_source = note["faq"]
    return f'''<section class="cw-decision-lens" aria-labelledby="buyer-verdict"><div class="mobile-fact-note">
<h2 id="buyer-verdict">Who should buy the {escape(title)}?</h2>
<p><strong>{escape(note["fit"])}</strong> {escape(note["tradeoff"])} {_source(note["source"], "Original source")}.</p>
<p><a href="#buyer-variants">Choose a variant</a> · <a href="#buyer-retailers">Check retailer listings</a> · <a href="#specifications">See full specs</a></p>
</div></section>
{photo}
<section id="buyer-variants"><h2>Choose an India variant</h2><div class="mobile-fact-grid">{cards}</div>
<p class="mobile-fact-small">{_source(note["variants_source"], "India manufacturer source")}.</p></section>
<section id="buyer-retailers"><h2>Check today’s price and stock</h2>
<p>No verified current price is shown here. Match the RAM and storage on the retailer’s page.</p>
<p class="mobile-fact-links">{" · ".join(retail_links)}</p></section>
<section id="specifications"><h2>Specifications and original sources</h2>{spec_sheet}</section>
<section><h2>Buyer FAQ</h2><details><summary>{escape(question)}</summary><p>{escape(answer)} {_source(faq_source,"Original source")}.</p></details></section>'''

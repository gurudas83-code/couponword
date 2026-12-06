"""Buyer-first editorial layout for one existing 5G budget route."""
from html import escape
from pathlib import Path

from python.page_feedback import markup as feedback_markup

PAGE = "mobiles-under-15000-5g.html"
REVIEWED = "2026-12-06"
MOTO_4GB = "https://www.motorola.in/smartphones-moto-g37-power/p?idsku=703"
MOTO_8GB = "https://www.motorola.in/smartphones-moto-g37-power/p?idsku=665"
M7_STORE = "https://www.flipkart.com/poco-m7-5g-satin-black-128-gb/p/itm6bd5e3075275f"
G64_STORE = "https://www.flipkart.com/motorola-g64-5g-pearl-blue-128-gb/p/itm68710cef5104b"
# Only a previously reviewed model photo. Do not depict other models with it.
PHOTO = "/assets/phone-photos/poco-m7-pro-5g.jpg"
PHOTO_CREDIT = "https://commons.wikimedia.org/wiki/File:Poco_M7_Pro_5G.jpg"

STYLE = """<style>
.cw5-wrap{max-width:1160px;margin:auto;padding:clamp(12px,3vw,26px);box-sizing:border-box}
.cw5-hero{padding:clamp(14px,3vw,30px);background:#122b44;color:#f1fbff;border-radius:16px;margin:0 0 16px}
body[data-cw-theme] .cw5-hero h1,.cw5-hero h1{color:#fff;font-size:clamp(1.63rem,4.2vw,3rem);line-height:1.1;margin:.25em 0 .35em;max-width:25ch}
.cw5-kicker{color:#a9f3d7;font-size:.76rem;font-weight:800;letter-spacing:.085em;text-transform:uppercase;margin:0}
.cw5-hero p:not(.cw5-kicker){font-size:.94rem;line-height:1.42;margin:.35rem 0 .75rem;max-width:68ch}
.cw5-hero .cw5-jumps{display:flex;flex-wrap:wrap;gap:.4rem}
.cw5-hero .cw5-jumps a{display:flex;align-items:center;text-decoration:none;min-height:38px;box-sizing:border-box;padding:.3rem .6rem;border-radius:8px;background:#e1faf0;color:#153847;font-weight:800;font-size:.83rem}
.cw5-wrap :focus-visible{outline:3px solid #0d7462;outline-offset:3px}
.cw5-hero :focus-visible{outline-color:#fff}
.cw5-picks,.cw5-more{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.cw5-more{grid-template-columns:repeat(2,minmax(0,1fr));margin-bottom:14px}
.cw5-panel{margin:0 0 18px;padding:0;border:0;background:transparent;box-shadow:none}
.cw5-panel>h2{font-size:1.36rem;line-height:1.25;margin:.4em 0}
.cw5-card{min-width:0;border:1px solid #d5e0e9;border-radius:14px;background:#fff;padding:13px;scroll-margin-top:16px;overflow-wrap:anywhere}
.cw5-card:target{box-shadow:0 0 0 3px #007368}
.cw5-card h3{font-size:1.13rem;line-height:1.22;margin:.35rem 0}
.cw5-card p{font-size:.91rem;line-height:1.45;margin:.35rem 0}
.cw5-role{color:#0a635a;font-weight:800;font-size:.74rem;text-transform:uppercase;letter-spacing:.04em}
.cw5-config{color:#405369}
.cw5-price{font-weight:850;color:#182f47}
.cw5-store{display:inline-flex;align-items:center;min-height:40px;box-sizing:border-box;padding:.35rem .62rem;border-radius:8px;background:#114e49;font-size:.86rem;font-weight:800;text-decoration:none;margin-top:.25rem}
.cw5-wrap .cw5-card .cw5-store{color:#fff}
.cw5-detail{margin-left:8px}
.cw5-wrap .cw5-media{float:right;margin:0 0 5px 7px;width:58px;text-align:center}
.cw5-media img{display:block;width:100%;height:102px;object-fit:contain}
.cw5-media a{font-size:.64rem}
.cw5-bottom{padding:12px 14px;margin:12px 0}
.cw5-bottom summary{cursor:pointer;font-weight:800}
.cw5-bottom ul{padding-left:18px}
.cw5-note{color:#405369;font-size:.9rem;margin:.45rem 0}
.cw5-skip{position:absolute;left:8px;top:8px;transform:translateY(-150%);padding:8px;background:#fff;z-index:5}
.cw5-skip:focus{transform:none}
@media(max-width:740px){.cw5-picks,.cw5-more{grid-template-columns:minmax(0,1fr)}}
</style>"""


def h(value):
    return escape(str(value), quote=True)


def render_body(models, links, destination: Path, title: str) -> str:
    g37 = dict(models["g37"], config="4GB/64GB", maker=MOTO_4GB)
    specs = dict(models, g37=g37)
    cards = [
        ("g37", "Battery capacity", "7,000 mAh on the 4/64 GB variant.", "64 GB storage is the compromise. Motorola listed the 8/128 GB variant at ₹22,999.",
         "₹14,999", "Motorola · 6 Dec · PIN and checkout not confirmed", MOTO_4GB, "Check 4/64 GB on Motorola"),
        ("m7pro", "Display + camera hardware", "120 Hz AMOLED and optical stabilisation on the main camera.",
         "5,110 mAh versus 7,000 mAh on the Moto; this is capacity, not a runtime comparison.",
         "₹14,999", "Reliance Digital · 6 Dec · PIN and checkout not confirmed", models["m7pro"]["retailer"], "Check 6/128 GB at Reliance"),
        ("m7", "Lower-budget research pick", "6 GB physical RAM and 128 GB storage.", "LCD instead of AMOLED. Confirm today’s price and stock before shortlisting.",
         "₹12,499 reference", "Dated research, not a checked checkout price", M7_STORE, "Check 6/128 GB on Flipkart"),
        ("g64", "More RAM to research", "8 GB physical RAM with a 6,000 mAh battery and OIS.",
         "This is an older listing; today’s price and stock are not verified here.",
         "Current price unverified", "", G64_STORE, "Check 8/128 GB on Flipkart"),
        ("p4lite", "Another large battery to research", "7,000 mAh typical battery and a display rated up to 144 Hz.",
         "13 MP main camera and 4 GB RAM. We could not verify a purchase listing below ₹15,000 for this exact variant.",
         "Below-budget price unverified", "", "", ""),
    ]
    photo = ""
    if (destination / PHOTO.lstrip("/")).is_file():
        photo = (f'<figure class="cw5-media"><img src="{PHOTO}" alt="POCO M7 Pro 5G model photo" width="312" height="650" decoding="async" loading="lazy">'
                 f'<figcaption><a href="{PHOTO_CREDIT}">Photo: Morekar</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a></figcaption></figure>')
    def make(row):
        key, role, plus, limit, price, basis, store, store_label = row
        x = specs[key]
        dialog = f"cw5-spec-{key}"
        official = ('https://www.realme.com/in/realme-p4-lite-5g/specs' if key == "p4lite" else x["maker"])
        thumb = photo if key == "m7pro" else ""
        if store:
            cta = f'<a class="cw5-store" href="{h(store)}">{h(store_label)}</a>'
        else:
            cta = f'<a class="cw5-store" href="{h(official)}">See realme specifications</a>'
        return f'''<article class="cw5-card" id="pick-{key}" tabindex="-1">{thumb}<p class="cw5-role">{h(role)}</p>
<h3>{h(x["name"])}</h3><p class="cw5-config">{h(x["config"])} · 5G</p>
<p class="cw5-price">{h(price)}</p>{f'<p class="cw5-note">{h(basis)}</p>' if basis else ""}
<p><strong>Why consider it:</strong> {h(plus)}</p><p><strong>Trade-off:</strong> {h(limit)}</p>
{cta} <button class="phone-popup-trigger cw5-detail" type="button" data-phone-dialog="{dialog}" aria-haspopup="dialog">Full specs</button>
<dialog id="{dialog}" class="phone-spec-dialog" aria-labelledby="{dialog}-title"><form method="dialog"><button type="submit">Close</button></form><div class="dialog-inner">
<h3 id="{dialog}-title">{h(x["name"])}</h3><dl class="dialog-facts"><dt>Exact variant</dt><dd>{h(x["config"])} · 5G</dd>
<dt>Battery</dt><dd>{h(x["battery"])}</dd><dt>Processor</dt><dd>{h(x["chip"])}</dd><dt>Display</dt><dd>{h(x["display"])}</dd><dt>Camera</dt><dd>{h(x["camera"])}</dd></dl>
<a href="{h(official)}">Manufacturer specifications / product page</a></div></dialog></article>'''
    rendered = [make(row) for row in cards]
    related = "".join(f'<li><a href="/seo/{h(name)}">{h(label)}</a></li>' for name, label, _, _ in links if name != PAGE)
    feedback = feedback_markup("under15k_5g").replace("Was this page useful?", "Did this help you choose a phone?").replace(
        "One-click feedback helps us improve sources, comparisons and missing information. No account or message is required.",
        "Feedback is sent only if you allow analytics. No account or message is required."
    )
    return f'''<a class="cw5-skip" href="#buyer-content">Skip to phone choices</a>
<header class="top"><div class="cw5-wrap"><a href="/">Coupon World</a> · <a href="/guides/phone-budget-guides/">Buying guides</a></div></header>
<main class="cw5-wrap" id="buyer-content"><div class="cw5-hero"><p class="cw5-kicker">India · 5G shortlist</p>
<h1>{h(title)}</h1><p>Pick the feature you’ll notice every day. Compare the exact variant and check delivery before paying.</p>
<nav class="cw5-jumps" aria-label="Choose a phone priority"><a href="#pick-g37">Battery</a><a href="#pick-m7pro">Display + camera</a><a href="#pick-m7">Lower budget</a></nav></div>
<section class="cw5-panel" aria-labelledby="cw5-picks-title"><h2 id="cw5-picks-title">Start with what matters to you</h2><div class="cw5-picks">{"".join(rendered[:3])}</div></section>
<section class="cw5-panel" aria-labelledby="cw5-more-title"><h2 id="cw5-more-title">Two more phones to research</h2><div class="cw5-more">{"".join(rendered[3:])}</div></section>
<section class="cw5-bottom"><h2>Before you pay</h2><p>Match the RAM, storage and colour on the seller’s page. Check your PIN, fees, stock and any bank or exchange conditions. These are use-case suggestions, not lab-tested winners.</p>
<p><a href="/compare/">Open the phone comparison tool</a> · <a href="/phones/under-15000/">Browse the wider ₹15,000 shortlist</a></p></section>
{feedback}<details class="cw5-bottom"><summary>Related buying guides</summary><ul>{related}</ul></details>
</main><footer class="cw5-wrap"><a href="/guides/about-coupon-world/#privacy">About this research and privacy</a> · Product evidence reviewed <time datetime="{REVIEWED}">6 Dec 2026</time>.</footer>
<script defer src="/assets/page-feedback.js?v=20261112"></script>'''

"""Complete buyer page for the Motorola Signature 27 (India).

One answer per question: each buyer question is answered either in a section
or in the FAQ, never in both. Prices are dated observations, not live offers.
Third-party test figures always name the outlet that measured them.
"""
from __future__ import annotations

from html import escape

from python.category_research_pages import SITE
from python.spec_sheet import render as render_spec_sheet

CHECKED = "2026-12-16"
CHECKED_TEXT = "16 December 2026"
TITLE = "Motorola Signature 27 Price in India, Specs & Buyer Questions"
DESCRIPTION = ("Motorola Signature 27 price in India is ₹1,34,999 (12 GB + 256 GB) and ₹1,49,999 (16 GB + 512 GB). "
               "Offers, full specs, test results and rivals.")

MOTO = "https://www.motorola.in/smartphones-motorola-signature-27/p?skuId=780"
MOTO_BUY = "https://www.motorola.in/smartphones-motorola-signature-27/p?skuId=777"
MOTO_BLOG = "https://www.motorola.com/in/blogs/articles/motorola-signature-27"
MOTO_GLOBAL = "https://www.motorola.com/us/en/motorola-signature/motorola-signature-2027"
SHEET_PDF = "https://www.xavierstuder.com/wp-content/uploads/2026/11/motorola-signature-27-tech-specs.pdf"
FLIPKART = "https://www.flipkart.com/motorola-signature-27/p/itm64cdc336ec84b?pid=MOBHTFFHAK7DAATQ"
FLIPKART_512 = "https://1.www.flipkart.com/motorola-signature-27-pantone-capulet-olive-512-gb/p/itme2cec6a54a936"
INDIA_LAUNCH_RELEASE = ("https://www.uniindia.com/press-releases/motorola-sets-a-new-flagship-standard-with-launch-"
                        "of-motorola-signature-27-featuring-its-most-advanc/272436")
RELIANCE = "https://www.reliancedigital.in/sections/moto-signature-27"
SALE_NOTE = ("https://english.punjabkesari.com/business/motorola-signature-27-goes-on-sale-with-dxomarks-best-2026-"
             "camera-gemini-ai-snapdragon-8-elite-gen-6-and-brightest-display")
R91 = "https://www.91mobiles.com/reviews/motorola-signature-27-review/"
DIGIT = ("https://www.digit.in/reviews/mobile-phones/motorola-signature-27-review-a-flagship-with-an-exceptional-"
         "display-and-versatile-cameras.html")
DIGIT_VS = ("https://www.digit.in/news/mobile-phones/motorola-signature-27-vs-samsung-galaxy-s26-ultra-vs-vivo-x500-pro-"
            "price-in-india-cameras-processor-battery-and-more-compared.html")


def _a(url: str, text: str) -> str:
    return f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{escape(text)}</a>'


def _table(label_id: str, head: tuple, rows: tuple, min_width: str) -> str:
    top = "".join(f'<th scope="col">{escape(x)}</th>' for x in head)
    body = "".join(
        f'<tr><th scope="row">{escape(row[0])}</th>' + "".join(f"<td>{escape(x)}</td>" for x in row[1:]) + "</tr>"
        for row in rows)
    return (f'<div class="cr-scroll" role="region" aria-labelledby="{label_id}" tabindex="0">'
            f'<table class="cr-compare-table" style="min-width:{min_width}"><thead><tr>{top}</tr></thead><tbody>{body}</tbody></table></div>')


# (key, label, value, source, source label). Keys steer the shared spec sheet
# into its groups; each fact appears once.
SPECS = (
    ("chipset", "Chipset", "Qualcomm Snapdragon 8 Elite Extreme Gen 6 (2 nm)", MOTO, "Maker source"),
    ("gpu", "GPU", "Qualcomm Adreno (model number not listed)", MOTO, "Maker source"),
    ("memory_storage_description", "RAM and storage", "12 GB + 256 GB or 16 GB + 512 GB; LPDDR5X and UFS 4.1", MOTO, "Maker source"),
    ("memory_boost", "RAM Boost", "Borrows storage as virtual memory: up to 12 GB on the 12 GB model, up to 8 GB on the 16 GB model", SHEET_PDF, "Motorola technical sheet"),
    ("memory_card", "Memory card slot", "None; storage cannot be expanded", "https://www.91mobiles.com/motorola-signature-27-price-in-india", "Published India spec listing"),
    ("chipset_cooling", "Processor cooling", "ArcticMesh with an 8,384 mm² vapour chamber", SHEET_PDF, "Motorola technical sheet"),
    ("display_type_description", "Display", "6.8-inch (6.78-inch) tandem LTPO AMOLED", MOTO, "Maker source"),
    ("display_resolution", "Resolution", "2772 × 1272 (1.5K), about 450 ppi", FLIPKART, "Exact Flipkart listing"),
    ("display_refresh_description", "Refresh rate", "Up to 120 Hz", SHEET_PDF, "Motorola technical sheet"),
    ("display_brightness", "Peak brightness", "Up to 12,000 nits claimed, at 1% average pixel level", MOTO, "Maker source"),
    ("display_hdr", "HDR and colour", "Dolby Vision, HDR10+, 100% DCI-P3", SHEET_PDF, "Motorola technical sheet"),
    ("display_glass", "Screen glass", "Corning Gorilla Glass Ceramic 3", MOTO, "Maker source"),
    ("rear_camera_system", "Main camera", "50 MP Sony LYTIA L910, f/1.6, 3.5° OIS", SHEET_PDF, "Motorola technical sheet"),
    ("rear_telephoto", "Telephoto camera", "200 MP periscope, 3× optical, OIS, up to 100× digital", SHEET_PDF, "Motorola technical sheet"),
    ("rear_ultrawide_note", "Ultrawide camera", "50 MP, f/2.0, 122° view, autofocus; also used for macro", SHEET_PDF, "Motorola technical sheet"),
    ("camera_evs", "Extra camera sensor", "EVS Action Sensor for moving subjects", MOTO_BLOG, "Maker source"),
    ("front_camera_system", "Front camera", "50 MP, f/1.9, autofocus", SHEET_PDF, "Motorola technical sheet"),
    ("video_recording", "Video recording", "8K at 30 fps; 4K at 30/60 fps; 4K slow motion at 120 fps; Dolby Vision", SHEET_PDF, "Motorola technical sheet"),
    ("battery_capacity_description", "Battery", "7,000 mAh typical; 6,790 mAh rated; silicon-carbon", MOTO_GLOBAL, "Maker source"),
    ("charging_description", "Wired and wireless charging", "90 W wired; 50 W wireless", MOTO, "Maker source"),
    ("reverse_charging", "Reverse charging", "5 W wireless; about 4.5 W wired", MOTO, "Maker source"),
    ("operating_system", "Software", "Android 17 at launch", MOTO, "Maker source"),
    ("software_support", "Update promise", "Seven OS upgrades and up to seven years of security updates from global launch", MOTO_BLOG, "Maker source"),
    ("sim", "SIM", "One physical SIM plus eSIM, per Motorola", MOTO, "Maker source"),
    ("network_support", "Mobile network", "5G, 4G VoLTE", FLIPKART, "Exact Flipkart listing"),
    ("wifi", "Wi-Fi", "Wi-Fi 8 compatible", MOTO_BLOG, "Maker source"),
    ("navigation", "Navigation", "GPS, NavIC, GLONASS, Galileo, BeiDou, QZSS", SHEET_PDF, "Motorola technical sheet"),
    ("usb", "USB", "USB-C, USB 3.2 Gen 2, DisplayPort 1.4; no 3.5 mm jack", MOTO, "Maker source"),
    ("uwb_connectivity", "NFC and UWB", "Both listed", MOTO, "Maker source"),
    ("audio", "Audio", "Stereo speakers tuned by Bang & Olufsen, Dolby Atmos, five microphones", MOTO, "Maker source"),
    ("dimensions", "Size", "162.01 × 77.04 × 7.99 mm", SHEET_PDF, "Motorola technical sheet"),
    ("weight", "Weight", "227 g", MOTO, "Maker source"),
    ("ingress_protection", "Water and dust", "IP68 and IP69", MOTO, "Maker source"),
    ("durability", "Build", "Aluminium frame; MIL-STD-810H tested", MOTO, "Maker source"),
    ("colour_options", "Colours", "PANTONE Coal Smoke and PANTONE Capulet Olive", MOTO, "Maker source"),
    ("biometrics", "Unlocking", "Ultrasonic in-display fingerprint reader and face unlock", SALE_NOTE, "Motorola sale announcement"),
)


def spec_entries() -> list[dict]:
    return [dict(key=k, label=l, value=v, source=s, source_label=n) for k, l, v, s, n in SPECS]


# Questions that no section above answers. Plain text: the same words feed the
# visible FAQ and its structured data.
FAQ = (
    ("Is the Motorola Signature 27 available on Amazon?",
     "Amazon is not one of the sellers Motorola named for the launch. The named sellers are Flipkart, motorola.in, Reliance Digital and other retail stores. If you find it on Amazon, check who the seller is and whether the Motorola India warranty applies."),
    ("Should I buy it now or wait?",
     "Motorola's launch offers run from 16 December 2026 to 14 January 2027, so you do not need to rush on day one. You can use that time to see it in a store and to compare the exchange value of your old phone."),
    ("Which is better to buy, 256 GB or 512 GB?",
     "256 GB is enough if you stream and back up your photos. The 512 GB model costs ₹15,000 more and also has 16 GB of RAM. There is no memory card slot, so pick 512 GB if you record a lot of 4K or 8K video."),
    ("Does it work with Jio and Airtel 5G?",
     "It is a 5G phone, and Motorola's global technical sheet includes bands n28 and n78, which are used in India. That sheet also says bands vary by market, and we have not seen a separate band list for the India model."),
    ("Does the Motorola Signature 27 have eSIM?",
     "Yes. Motorola lists one physical SIM plus eSIM. Flipkart's table says dual nano SIM, so check the SIM tray details with the seller if you need two physical SIM cards."),
    ("Does it support wireless charging, and does it have Qi2 magnets?",
     "It supports wireless charging up to 50 W, but that needs a compatible charger sold separately. The phone has no built-in magnets. 91mobiles found a magnetic ring in the case that comes in the box."),
    ("Can I take it swimming?",
     "No. IP68 here means a lab test in fresh water up to 1.5 metres deep for 30 minutes, and IP69 covers hot, high-pressure water jets. Motorola says the phone is not waterproof and its warranty does not cover damage beyond those ratings."),
    ("Does it have a headphone jack?",
     "No. Use USB-C or wireless earphones, or a USB-C adapter."),
    ("Does it come with ads or unwanted apps?",
     "91mobiles found Adobe Scan and LinkedIn as the pre-installed third-party apps. Digit reported no bloatware apart from Motorola's own apps."),
    ("How many years of updates will it get?",
     "Motorola promises seven OS upgrades and up to seven years of security updates. The security period is counted from the global launch, not from the day you buy it."),
    ("Does it support a stylus?",
     "Yes, it works with the moto pen ultra, which is sold separately."),
    ("What is GrapheneOS support on this phone?",
     "GrapheneOS is a privacy-focused version of Android. Motorola has announced support for it, but Digit said it was not available yet when it reviewed the phone. Do not buy it only for that feature today."),
    ("What warranty does it have in India?",
     "The Flipkart listing states one year on the phone and six months on accessories in the box."),
    ("Is the 100× zoom optical?",
     "No. The optical zoom is 3×. Anything beyond that uses cropping and software, and 100× is the digital limit."),
    ("Is 12,000 nits its real brightness?",
     "Not across the whole screen. Motorola measured it in a lab with only 1% of the screen lit. Digit measured a peak of 4,340 nits in its own test, which is still very bright for outdoor use."),
    ("What is the SAR value of the Motorola Signature 27?",
     "We have not found a published India SAR value for this model. You can dial *#07# on the phone to see it. India's limit is 1.6 W/kg."),
)


def _quick() -> str:
    return f"""
<section aria-labelledby="signature27-quick"><h2 id="signature27-quick">Motorola Signature 27 at a glance</h2>
<p><strong>The Motorola Signature 27 launched in India at ₹1,34,999 for 12 GB + 256 GB and ₹1,49,999 for 16 GB + 512 GB.</strong> Its first sale started on 16 December 2026 at 12 noon.</p>
<p>It is a strong pick if you want long battery life, photos of moving subjects and a very bright screen. Think twice if you mostly play heavy games for hours, take a lot of selfies or want a light phone.</p>
<nav aria-label="On this page"><p><a href="#signature27-price">Price and offers</a> · <a href="#buyer-verdict">Who should buy</a> · <a href="#buyer-variants">Full specs</a> · <a href="#signature27-standout">Camera</a> · <a href="#signature27-performance">Performance and heating</a> · <a href="#signature27-battery">Battery</a> · <a href="#buyer-comparison">Compare rivals</a> · <a href="#signature27-faq">Questions</a></p></nav></section>"""


def _price(search_links: list[dict]) -> str:
    amazon = next(x["url"] for x in search_links if x["retailer"] == "amazon")
    flipkart = next(x["url"] for x in search_links if x["retailer"] == "flipkart")
    croma = next(x["url"] for x in search_links if x["retailer"] == "croma")
    table = _table("signature27-price", ("Price detail", "12 GB + 256 GB", "16 GB + 512 GB"), (
        ("Launch price", "₹1,34,999", "₹1,49,999"),
        ("With eligible ₹10,000 bank discount or exchange bonus", "₹1,24,999", "₹1,39,999"),
        ("Advertised EMI with eligible 24-month no-cost plan", "₹5,625 a month", "₹6,250 a month"),
        ("Flipkart, Capulet Olive · 16 December", "₹1,34,999 listed", "₹1,49,999 listed; out of stock at this check"),
    ), "0")
    return f"""
<section aria-labelledby="signature27-price"><h2 id="signature27-price">What is the Motorola Signature 27 price in India?</h2>
{table}
<p>The Flipkart row is a <time datetime="{CHECKED}">{CHECKED_TEXT}</time> snapshot for Capulet Olive, not a live price or a stock check for every colour or PIN code. Confirm the amount and delivery at checkout.</p>
<h3>How do the offers work?</h3>
<ul>
<li><strong>Bank offer or exchange bonus:</strong> Motorola’s advertised effective prices assume an eligible card discount or exchange bonus, not both. Any value for your old phone is a separate, device-specific quote.</li>
<li><strong>Flipkart:</strong> Check which card discount appears for your variant at checkout. We could not confirm the reported ₹14,000 card offer on the public listing.</li>
<li><strong>Buyback:</strong> Motorola advertises up to 70% of the purchase price. Read the time limits and phone-condition rules before you count on it.</li>
</ul>
<h3>Where can you buy it?</h3>
<ul>
<li>{_a(FLIPKART, "Check the 256 GB model on Flipkart")}</li>
<li>{_a(FLIPKART_512, "Check the 512 GB Capulet Olive model on Flipkart")}</li>
<li><a href="{escape(flipkart, quote=True)}" target="_blank" rel="noopener noreferrer nofollow">Search Flipkart</a> for other colours and sellers</li>
<li>{_a(MOTO_BUY, "Check Motorola India’s store")}</li>
<li>{_a(RELIANCE, "Check Reliance Digital")}</li>
<li><a href="{escape(croma, quote=True)}" target="_blank" rel="noopener noreferrer nofollow">Search Croma</a></li>
<li><a href="{escape(amazon, quote=True)}" target="_blank" rel="noopener noreferrer nofollow sponsored">Search Amazon</a> (not a named launch seller)</li>
</ul>
<p>The Amazon link is an affiliate link. As an Amazon Associate I earn from qualifying purchases. {_a(INDIA_LAUNCH_RELEASE, "Motorola’s India launch and offer announcement")}.</p></section>"""


def _verdict() -> str:
    return f"""
<section id="buyer-verdict"><h2>Who should buy the Motorola Signature 27?</h2>
<h3>Buy it if</h3><ul><li>You photograph children, pets or sports.</li><li>You want a big battery with fast wired and wireless charging.</li><li>You use your phone outdoors in strong sunlight.</li><li>You plan to keep one phone for many years.</li></ul>
<h3>Skip it if</h3><ul><li>You play demanding games for long sessions.</li><li>Selfies matter most to you.</li><li>You find 227 g too heavy.</li><li>You want the best value. The older Signature launched at less than half this price.</li></ul>
</section>"""


def _camera() -> str:
    return f"""
<section aria-labelledby="signature27-standout"><h2 id="signature27-standout">How good is the Motorola Signature 27 camera?</h2>
<p><strong>The rear cameras are its best feature, and the selfie camera is the weak spot.</strong> The main camera and the zoom camera each have their own job, and an extra sensor helps when the subject is moving.</p>
<dl class="cr-detail-facts">
<div><dt>EVS Action Sensor: the subject moves</dt><dd>In Action Shot, it tracks quick changes in light to reduce blur. Try it on a running child or a dog shaking off water. It does not take the photo by itself, and it cannot promise a sharp shot.</dd></div>
<div><dt>OIS: your hand moves</dt><dd>It steadies the main and zoom cameras, which helps in low light. It cannot freeze a moving subject.</dd></div>
<div><dt>200 MP zoom camera</dt><dd>91mobiles saw 3× in standard Photo mode and 3.5× in Portrait. Digit found 10× photos held up reasonably well, but 6× portraits of people looked softer.</dd></div>
<div><dt>50 MP front camera</dt><dd>91mobiles found selfies too warm, slightly overexposed and short on detail.</dd></div>
</dl>
<p>At night, Digit called the results balanced, while 91mobiles noticed some glow around lights and some grain. DXOMARK has given the phone its Gold label, but that does not mean it wins in every kind of photo. {_a(MOTO_BLOG, "How EVS works")} · {_a(R91, "Photo samples at 91mobiles")}.</p></section>"""


def _performance() -> str:
    table = _table("signature27-performance", ("Test", "Digit", "91mobiles"), (
        ("AnTuTu", "4,862,503", "4,884,800"),
        ("Geekbench, one core", "3,178", "3,938"),
        ("Geekbench, all cores", "11,195", "11,275"),
        ("CPU stress run", "Fell to 40% of peak", "7% drop in a five-minute CPU run"),
        ("Call of Duty: Mobile", "117–118 fps", "Held 120 fps"),
        ("Other games", "Genshin Impact 60 fps; BGMI capped at 60 fps", "48.1 fps average over a 30-minute session"),
        ("Temperature in games", "Not reported", "Rose 4.8°C, close to 40°C at the front"),
    ), "460px")
    return f"""
<section aria-labelledby="signature27-performance"><h2 id="signature27-performance">Is it good for gaming, and does it heat up?</h2>
<p><strong>It is extremely fast in short bursts, but it can slow down under long, heavy load.</strong> For daily use, photo editing and casual games, you will not need more speed. If you play one game for hours, look for a test of that game first.</p>
<details><summary>See benchmark, gaming and heating results</summary>
{table}
<p>The two outlets used different test setups, so compare each column on its own. Games run at 90 Hz by default, and you can raise the limit for each game in Game Engine. Digit said 120 fps for BGMI was promised in a later update. Coupon World did not perform these tests.</p>
<p>{_a(DIGIT, "Digit’s full test")} · {_a(R91, "91mobiles’ full test")}</p></details></section>"""


def _battery() -> str:
    return f"""
<section aria-labelledby="signature27-battery"><h2 id="signature27-battery">How long does the battery last, and is a charger included?</h2>
<p><strong>It lasted one and a half to two days for 91mobiles, and the India listing includes a 90 W charger.</strong></p>
<ul>
<li><strong>Battery life:</strong> 91mobiles got about 6.5 hours of screen use and 15.1 hours in the PCMark test. The vivo X500 Pro lasted longer in the same test, at 16.3 hours, with a smaller battery.</li>
<li><strong>Wired charging:</strong> Digit measured about 60 minutes from 0% to 100%. 91mobiles measured about 50 minutes from 20% to 100% with Charge Boost off. These are different tests, not interchangeable full-charge times.</li>
<li><strong>Wireless charging:</strong> Motorola advertises up to 50 W wireless charging with a compatible charger sold separately. Its up-to-80-minute 0–100% claim is for markets outside India, not an India test.</li>
<li><strong>Charger:</strong> Flipkart’s India listing names the 90 W adapter in the box. One Motorola footnote says the charger is sold separately, so check the box details on your order.</li>
<li><strong>Two battery numbers:</strong> 7,000 mAh typical and 6,790 mAh rated describe the same phone. Motorola defines the rated figure as the minimum guaranteed capacity under controlled conditions.</li>
</ul></section>"""


def _compare() -> str:
    # These two routes are published later in the build, so they use full URLs.
    table = _table("buyer-comparison", ("Feature", "Signature 27", "Galaxy S26 Ultra", "vivo X500 Pro", "iPhone 18 Pro"), (
        ("Listed price", "₹1,34,999 (256 GB)", "₹1,46,999 (256 GB)", "₹1,49,999 (256 GB)", "₹1,64,900 (256 GB)"),
        ("Screen", "6.8-inch, 120 Hz", "6.9-inch, 120 Hz", "6.36-inch, 144 Hz", "6.3-inch, 120 Hz"),
        ("Zoom camera", "200 MP, 3×", "10 MP, 3× and 50 MP, 5×", "64 MP, 3.5×", "48 MP, 4×"),
        ("Battery", "7,000 mAh", "5,000 mAh", "6,510 mAh", "Not published by Apple"),
        ("Wired charging", "90 W", "60 W", "90 W", "About 50% in 15 minutes (Apple claim)"),
        ("OS updates promised", "Seven upgrades", "Seven upgrades", "Five upgrades", "Not checked"),
        ("Weight", "227 g", "214 g", "192–197 g", "211 g"),
        ("Pick it for", "Battery, action photos", "S Pen, longer optical zoom", "Smaller size, portraits", "Video and Apple devices"),
    ), "780px")
    return f"""
<section aria-labelledby="buyer-comparison"><h2 id="buyer-comparison">Motorola Signature 27 vs Galaxy S26 Ultra, vivo X500 Pro and iPhone 18 Pro</h2>
<p><strong>The Signature 27 has the lowest listed price and the largest battery where capacity is published. It is also the heaviest of the four.</strong></p>
{table}
<p>These are listed prices checked between 4 and 16 December 2026, before bank offers. Card offers can bring the Samsung and vivo close to the Motorola. {_a(DIGIT_VS, "Price and spec comparison at Digit")}. Read our pages on the <a href="/phones/samsung-galaxy-s26-ultra/">Galaxy S26 Ultra</a>, <a href="{SITE}/phones/vivo-x500-pro/">vivo X500 Pro</a> and <a href="{SITE}/phones/iphone-18-pro/">iPhone 18 Pro</a>.</p>
<h3>Is it worth upgrading from the first Motorola Signature?</h3>
<p>Only if you need the bigger battery or better zoom. The <a href="/phones/motorola-signature/">first Signature</a> launched at ₹59,999 in January 2026. It is 41 g lighter at 186 g and has a faster 165 Hz screen, but its battery is 5,200 mAh and its zoom camera is 50 MP.</p>
<p>If you want a larger screen for documents, look at the foldable <a href="/phones/new-india-mobiles/vivo-x-fold6/">vivo X Fold6</a> instead.</p></section>"""


def _faq() -> str:
    rows = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in FAQ)
    return f'\n<section aria-labelledby="signature27-faq"><h2 id="signature27-faq">More questions buyers ask</h2>{rows}</section>'


def _checked() -> str:
    return f"""
<section><h2>What we could not confirm</h2><ul>
<li><strong>Bluetooth version:</strong> Flipkart says 7.0 and 91mobiles says 6.3, so we do not list one.</li>
<li><strong>India 5G band list and SAR value:</strong> we found no separate figures for the India model.</li>
<li><strong>Stock near you:</strong> enter your PIN code on the store’s page.</li></ul></section>
<section><h2>How we checked this page</h2>
<p>Specifications, prices and offers last checked {CHECKED_TEXT}. Specs come from Motorola and the exact India listing. Test results belong to the outlets named beside them. We have not used this phone ourselves.</p>
<p>{_a(MOTO, "Motorola India product page")} · {_a(SHEET_PDF, "Motorola technical sheet")}</p></section>"""


def body(card: dict) -> str:
    sheet = render_spec_sheet(spec_entries())
    return (
        _quick() + _price(card["retailer_search_links"]) + _verdict()
        + f'\n<section id="specifications" aria-labelledby="buyer-variants"><h2 id="buyer-variants">Motorola Signature 27 full specifications</h2>{sheet}</section>'
        + _camera() + _performance() + _battery() + _compare() + _faq() + _checked()
    )

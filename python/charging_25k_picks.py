"""Dated under-₹25k charging shortlist, without measured time claims."""
from html import escape as esc

QUERY = "fast charging phone under 25000"
DIRECT = (
    "In the 13 December 2026 Flipkart check, the realme P3 Pro 5G (80 W) was ₹20,999 and the POCO X7 Pro 5G (90 W, 256 GB) was ₹23,999. The realme P3 5G (45 W) was ₹16,999, ₹4,000 less than the Pro. All three records list a matching adapter. Check the same variant’s current delivered price before deciding.",
    "80 W चाहिए तो यहाँ realme P3 Pro 5G कम दाम पर दिखा: ₹20,999। 256 GB स्टोरेज और 90 W चाहिए तो POCO X7 Pro 5G ₹23,999 पर था। 45 W काफ़ी है तो ₹16,999 का realme P3 5G, Pro से ₹4,000 कम था। तीनों के बॉक्स में उसी रेटिंग का अडैप्टर दर्ज है।",
)
LEAD = (
    "A higher wattage is a maximum, not the time it takes to charge. Compare what comes in the box before paying more.",
    "ज़्यादा वॉट का मतलब तय चार्जिंग समय नहीं है। दाम बढ़ाने से पहले देखें कि सही चार्जर और केबल बॉक्स में हैं या नहीं।",
)
META = (
    "Compare 45 W, 80 W and 90 W phones under ₹25,000 by dated India variant price, in-box adapter and battery capacity.",
    "₹25,000 से कम में 45 W, 80 W और 90 W चार्जिंग वाले फ़ोनों के सही वेरिएंट, बॉक्स का अडैप्टर और तारीख़ वाले दाम मिलाएँ।",
)
ROWS = (
    ("realme P3 Pro 5G", "8/128 GB · Nebula Glow", 20999, "80 W SUPERVOOC", "6,000 mAh", "80 W",
     "https://www.realme.com/in/realme-p3-pro/specs",
     "https://www.flipkart.com/realme-p3-pro-5g-nebula-glow-128-gb/p/itme2d563c696f88"),
    ("POCO X7 Pro 5G", "8/256 GB · Obsidian Black", 23999, "90 W HyperCharge", "6,550 mAh", "90 W",
     "https://www.mi.com/global/support/faq/details/KA-522489/",
     "https://www.flipkart.com/poco-x7-pro-5g-obsidian-black-256-gb/p/itm83a82908d7dbb?pid=MOBH7YZ9PPS9ZCNF"),
    ("realme P3 5G", "8/128 GB · Space Silver", 16999, "45 W", "6,000 mAh", "45 W",
     "https://www.realme.com/in/realme-p3-5g/specs",
     "https://www.flipkart.com/realme-p3-5g-space-silver-128-gb/p/itm69060f73d27e8"),
)


def compare(hi, history):
    def l(en, hindi):
        return hindi if hi else en
    def link(url, title, retail=False):
        rel = ' rel="sponsored nofollow noreferrer"' if retail else ''
        return f'<a href="{esc(url,quote=True)}"{rel}>{esc(title)}</a>'
    headers = (l("India phone and variant","फ़ोन और भारतीय वेरिएंट"), l("Maker-rated wired charging","फ़ोन की अधिकतम वायर्ड चार्जिंग"),
               l("Adapter listed in box","बॉक्स में दर्ज अडैप्टर"),l("Typical battery","सामान्य बैटरी क्षमता"),l("Dated Flipkart price","तारीख़ वाला Flipkart दाम"))
    rows = []
    for name, variant, price, max_input, capacity, adapter, maker, listing in ROWS:
        adapter_link = link(listing,adapter,True) if name.startswith("POCO") else link(maker,adapter)
        buyer_specs = {
            "realme P3 Pro 5G": "/hi/phones/under-25000/#u25-p3pro",
            "POCO X7 Pro 5G": "/hi/phones/poco-x7-pro/",
            "realme P3 5G": "/hi/phones/model-specs/realme-p3/",
        }
        phone = (link(buyer_specs[name],name) + f' · <small>{link(maker,"निर्माता स्रोत")}</small>'
                 if hi else link(maker,name))
        rows.append(f'<tr><th scope="row">{phone}<br><small>{esc(variant)}</small></th>'
                    f'<td>{esc(max_input)}</td><td>{adapter_link}</td><td>{esc(capacity)}</td>'
                    f'<td>{link(listing,f"₹{price:,} · Flipkart",True)}</td></tr>')
    title = l("Phone rating and the charger you actually get","फ़ोन कितने वॉट लेता है, बॉक्स में क्या मिलता है?")
    note = l("Base Flipkart prices observed on 13 December 2026, before fees, delivery and conditional offers. Stock and final totals for your PIN are not verified. The POCO battery and box are for the India variant.",
             "13 दिसंबर 2026 को Flipkart पर दिखे फ़ोन के दाम। शुल्क, डिलीवरी और शर्त वाली छूट अलग हैं। स्टॉक या आपके PIN का कुल दाम नहीं जाँचा गया। POCO की बैटरी और बॉक्स भारतीय वेरिएंट के हैं।")
    guide = l("If quick top-ups are what matter, compare 20% to 80% with the supplied charger and cable, at similar temperatures and with the screen off. The charger label is an output rating, not a measurement of what reaches the battery. The same USB-C plug does not guarantee the same charging protocol.",
              "जल्दी चार्ज करना है तो एक जैसे टेस्ट में 20% से 80% का समय मिलाएँ। बॉक्स वाला अडैप्टर और केबल इस्तेमाल करें। USB-C प्लग एक जैसा हो सकता है, चार्जिंग का तरीका नहीं।")
    archive = l("Older specification records, not a price shortlist","पुराने स्पेक्स देखें, ये आज की कीमतों की सूची नहीं")
    return (f'<section id="answer-compare" class="answer-numbers"><h2>{esc(title)}</h2><p>{esc(note)}</p>'
            f'<div class="table-wrap" tabindex="0" role="region" aria-label="{esc(title,quote=True)}"><table class="answer-glance" data-charging-25k>'
            '<thead><tr>'+"".join(f'<th scope="col">{esc(x)}</th>' for x in headers)+'</tr></thead><tbody>'
            +"".join(rows)+f'</tbody></table></div><p>{esc(guide)}</p>'
            f'<details class="answer-price-archive"><summary>{esc(archive)}</summary>{history}</details></section>')

"""Dated exact-variant choices for the Samsung-preferred battery guide."""
from html import escape as esc

QUERY = "samsung preferred but battery more important under 25k"
TITLE_HI = "₹25,000 से कम: Samsung पसंद है, पर बैटरी पहले"
DIRECT = (
    "Choose Galaxy F70e 5G if you want Samsung. realme P3 5G saves ₹2,000 at the same stated 6,000 mAh and lists a 45 W adapter. For the largest stated capacity here, the 8,000 mAh NARZO 100x 5G costs ₹4,291 more than the F70e. None of those figures measures hours of use.",
    "Samsung ही लेना है तो Galaxy F70e 5G देखें। उतनी ही 6,000 mAh क्षमता वाला realme P3 5G ₹2,000 कम में दिखा और कंपनी बॉक्स में 45 W अडैप्टर बताती है। सबसे बड़ी 8,000 mAh क्षमता चाहिए तो NARZO 100x 5G, F70e से ₹4,291 महँगा था। ये बैटरी के आँकड़े हैं, चलने के घंटों का टेस्ट नहीं।",
)
LEAD = (
    "Compare what the exact phone and its charger would cost before paying extra for battery capacity or sticking with one brand.",
    "ब्रांड तय करने से पहले फ़ोन और चार्जर का कुल खर्च मिलाएँ। बड़ी बैटरी के लिए कितना ज़्यादा देना पड़ेगा, वह नीचे साफ़ दिखता है।",
)
META = (
    "Compare Galaxy F70e, realme P3 and NARZO 100x under ₹25,000 by dated India variant price, battery capacity and in-box charging adapter.",
    "₹25,000 से कम में Galaxy F70e, realme P3 और NARZO 100x की बैटरी, बॉक्स के चार्जर और सही भारतीय वेरिएंट के दर्ज दाम मिलाएँ।",
)
ROWS = (
    ("Galaxy F70e 5G", "6/128 GB · Spotlight Blue", 18999, "6,000 mAh · 25 W",
     "Flipkart lists a USB-C cable, no adapter", "Flipkart की सूची में USB-C केबल है, अडैप्टर नहीं",
     "Samsung's security date: 31 Jan 2032; HD+ LCD", "Samsung के मुताबिक 31 जनवरी 2032 तक सिक्योरिटी अपडेट; HD+ LCD",
     "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70e-5g-spotlight-blue-128gb-sm-e076bdbbins/",
     "https://www.flipkart.com/samsung-galaxy-f70e-5g-spotlight-blue-128-gb/p/itm61c2a75f6c91f"),
    ("realme P3 5G", "8/128 GB · Space Silver", 16999, "6,000 mAh · 45 W",
     "realme India lists the 45 W adapter", "realme India के मुताबिक 45 W अडैप्टर बॉक्स में",
     "FHD+ AMOLED; ₹2,000 less than the F70e before fees", "FHD+ AMOLED; शुल्क से पहले F70e से ₹2,000 कम",
     "https://www.realme.com/in/realme-p3-5g/specs",
     "https://www.flipkart.com/realme-p3-5g-space-silver-128-gb/p/itm69060f73d27e8"),
    ("realme NARZO 100x 5G", "6/128 GB · Flash Orange", 23290, "8,000 mAh · 45 W",
     "realme India lists an adapter; in-box wattage not specified", "realme India ने अडैप्टर लिखा है; बॉक्स वाले अडैप्टर के वॉट अलग से नहीं बताए",
     "HD+ LCD; about 224 g. Capacity is not runtime.", "HD+ LCD; लगभग 224 ग्राम। क्षमता से चलने का समय तय नहीं होता।",
     "https://www.realme.com/in/realme-narzo-100x-5g/specs",
     "https://www.flipkart.com/realme-narzo-100x-5g-flash-orange-128-gb/p/itm66836fc8ecc5e"),
)
SAMSUNG_CHARGING = ("https://news.samsung.com/in/"
    "samsung-india-unveils-galaxy-f70e-5g-with-showstopper-camera-ultra-smooth-display-premium-leather-finish")


ARCHIVE_SPECS = {
    "samsung|galaxy a06 5g light": "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-gray-64gb-sm-a066bzadins/",
    "samsung|galaxy f06 5g bahama": "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f06-bahama-blue-64gb-sm-e066bzbdins/",
    "samsung|galaxy f16 5g": "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f16-5g-green-128gb-sm-e166pzghins/",
    "realme|narzo 100x 5g midnight": ROWS[2][8],
    "realme|p4r 5g": "https://www.realme.com/in/realme-p4r-5g/specs",
    "realme|narzo 100 lite 5g frost": "https://www.realme.com/in/realme-narzo-100-lite-5g/specs",
    "iqoo|z11 lite 5g": "https://shop.iqoo.com/in/product/2077",
}


def comparison(hi, archive):
    h = int(hi)
    def l(en, hindi):
        return (en, hindi)[h]
    def link(url, label, retail=False):
        rel = ' rel="sponsored nofollow noreferrer"' if retail else ""
        return f'<a href="{esc(url, quote=True)}"{rel}>{esc(label)}</a>'
    heads = (l("Exact India variant","सही भारतीय वेरिएंट"), l("Battery / max. charging","बैटरी / अधिकतम चार्जिंग"),
             l("Adapter in the box?","बॉक्स में अडैप्टर?"), l("Trade-off","फ़ैसले की बात"), l("Dated phone price","तारीख़ वाला फ़ोन दाम"))
    body = []
    for name, variant, price, watts, box, boxhi, trade, tradehi, maker, listing in ROWS:
        charge = link(SAMSUNG_CHARGING, watts) if name == "Galaxy F70e 5G" else esc(watts)
        body.append(f'<tr><th scope="row">{link(maker, name)}<br><small>{esc(variant)}</small></th>'
                    f'<td>{charge}</td><td>{esc(l(box,boxhi))}</td><td>{esc(l(trade,tradehi))}</td>'
                    f'<td>{link(listing, f"₹{price:,} · Flipkart", True)}</td></tr>')
    heading = l("Same battery, different total cost","बैटरी बराबर है, कुल खर्च नहीं")
    note = l("Flipkart base prices seen on 13 December 2026, before fees or delivery. The F70e costs ₹18,999 plus an adapter only if you need one. Check the final price for your PIN; stock, bank discounts and delivery were not verified.",
             "13 दिसंबर 2026 को Flipkart पर दिखे फ़ोन के दाम, शुल्क और डिलीवरी से पहले। F70e के ₹18,999 में अडैप्टर का खर्च तभी जोड़ें जब आपके पास सही अडैप्टर न हो। अपने PIN पर आखिरी रकम देखें; स्टॉक, बैंक छूट और डिलीवरी की पुष्टि नहीं हुई।")
    historical = l("Saved specifications, not today’s shortlist","पुराने स्पेक्स देखें, ये आज की खरीद सूची नहीं")
    excluded = l("The Galaxy F70 Pro 5G 6/128 GB Alpha Black was ₹37,999 at the 13 December check, so it is not recommended under ₹25,000.",
                 "Galaxy F70 Pro 5G 6/128 GB Alpha Black 13 दिसंबर की जाँच में ₹37,999 पर था, इसलिए यह ₹25,000 की शॉर्टलिस्ट में नहीं है।")
    compare = (f'<section class="answer-numbers" id="answer-compare"><h2>{heading}</h2><p>{note}</p>'
               f'<div class="table-wrap" tabindex="0" role="region" aria-label="{heading}"><table class="answer-glance" data-battery-shortlist>'
               '<thead><tr>'+"".join(f'<th scope="col">{esc(x)}</th>' for x in heads)
               +'</tr></thead><tbody>'+"".join(body)+'</tbody></table></div>'
               f'<p>{excluded}</p><details class="answer-price-archive"><summary>{historical}</summary>{archive}</details></section>')
    return compare


def faq(html, hi):
    if hi:
        return html.replace("ये Samsung के बाद दिखाए गए हैं ताकि आप देख सकें कि बैटरी का फ़ायदा ब्रांड बदलने लायक है या नहीं।",
                            "एक ही क्षमता में खर्च कम हो सकता है, या बजट में बड़ी क्षमता मिल सकती है। दोनों फ़ायदे ऊपर अलग दिखाए हैं।")
    return html.replace(esc("They're shown after Samsung so you can see if the battery gain is worth switching."),
                        "One alternative saves money at the same capacity; the other buys more capacity. Neither is a runtime guarantee.")


def next_step(hi):
    prefix = "/hi" if hi else ""
    if hi:
        return ('<section class="answer-step"><h2>किस बात के लिए बजट बढ़ाएँ?</h2>'
                '<p>सिर्फ़ बड़ी mAh संख्या के लिए बजट मत बढ़ाएँ। अगर चार्जर के लिए अलग खर्च है तो पहले उसे जोड़ें; '
                'और अगर घंटों का फ़र्क जानना है तो दोनों मॉडल का एक जैसे इस्तेमाल वाला बैटरी टेस्ट देखें।</p>'
                f'<p><a href="{prefix}/answers/samsung-phone-under-25000/">सिर्फ़ Samsung के विकल्प</a> · '
                f'<a href="{prefix}/phones/under-25000/">₹25,000 की गाइड और कैलकुलेटर</a></p></section>')
    return ('<section class="answer-step"><h2>When is it worth stretching the budget?</h2>'
            '<p>Don’t pay more just for a bigger mAh number. Add the charger cost only if you need one. '
            'Use a like-for-like battery test if you want to compare hours of use.</p>'
            '<p><a href="/answers/samsung-phone-under-25000/">Samsung-only options</a> · '
            '<a href="/phones/under-25000/">₹25,000 guide and calculator</a></p></section>')

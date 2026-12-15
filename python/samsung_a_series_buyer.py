"""Buyer copy and exact model scope for the A06-format Samsung follow-up."""
from html import escape

# Dates are those of Samsung India's release, not a new spec/price check
# or an assumed support start date.
MODELS = {
    "samsung|galaxy a27 5g": {
        "slug": "samsung-galaxy-a27-5g", "name": "Galaxy A27 5G",
        "date": ("2026-06-30", "30 Jun 2026", "30 जून 2026"),
        "launch": "https://news.samsung.com/in/samsung-galaxy-a27-5g-launches-in-india-at-inr-28999-with-cashback-and-zero-down-payment-emi-schemes",
        "spec": "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a27-5g-black-128gb-sm-a276bzkgins/",
        "ip": "IP64", "pick": "8 GB + 128 GB",
        "pick_reason": ("More physical RAM than 6 GB + 128 GB without paying for extra storage. If you need two SIMs and keep lots of files offline, compare 8 GB + 256 GB: the memory card shares the second SIM slot.",
                        "6 GB + 128 GB से असली RAM ज़्यादा है, स्टोरेज उतना ही। दो SIM लगानी हैं और बहुत फ़ाइलें रखते हैं, तो 8 GB + 256 GB देखें। मेमोरी कार्ड दूसरी SIM की जगह लेता है।"),
        "what": ("Consider it for 120 Hz Full HD+ AMOLED and expandable storage. The 5 MP ultrawide has fewer pixels than the A36’s 8 MP ultrawide. Samsung announced up to six Android/One UI upgrades and up to six years of security updates from the initial global launch, not from purchase.",
                 "120 Hz Full HD+ AMOLED और मेमोरी कार्ड चाहिए तो देखें। इसका 5 MP अल्ट्रावाइड A36 के 8 MP वाले से कम रिज़ोल्यूशन का है। Samsung ने शुरुआती ग्लोबल लॉन्च से छह तक Android/One UI अपग्रेड और छह साल तक सुरक्षा अपडेट बताए हैं, खरीद की तारीख़ से नहीं।"),
        "variants": "6 GB + 128 GB, 8 GB + 128 GB, 8 GB + 256 GB",
        "rival": ("samsung-galaxy-a36-5g", "Galaxy A36 5G", "45 W चार्जिंग या 8 MP अल्ट्रावाइड चाहिए तो A36 देखें।"),
    },
    "samsung|galaxy a35 5g": {
        "slug": "samsung-galaxy-a35-5g", "name": "Galaxy A35 5G",
        "date": ("2024-03-14", "14 Mar 2024", "14 मार्च 2024"),
        "launch": "https://news.samsung.com/in/samsung-launches-galaxy-a55-5g-and-galaxy-a35-5g-with-flagship-like-camera-innovations-and-samsung-knox-vault-protection",
        "spec": "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a35-5g-awesome-navy-128gb-sm-a356ezkjins/",
        "ip": "IP67", "pick": "8 GB + 128 GB",
        "pick_reason": ("Both versions have 8 GB of RAM. Start with 128 GB if that holds your apps and you can use the shared microSD slot for media. Choose 256 GB for more space if you need two SIMs or store many large files internally.",
                        "दोनों में 8 GB RAM है। ऐप्स के लिए 128 GB काफ़ी है और फ़ोटो-वीडियो कार्ड पर रख सकते हैं तो 128 GB लें। दो SIM चाहिए या बहुत बड़ी फ़ाइलें अंदर रखनी हैं तो 256 GB देखें।"),
        "what": ("Consider it for the 50 MP main camera with OIS and a microSD slot for offline media. It charges at up to 25 W and the compatible wall adapter is sold separately. At launch Samsung announced up to four Android upgrades and five years of security updates, not from the day you buy it.",
                 "50 MP मुख्य कैमरे में OIS और फ़ोटो-वीडियो के लिए मेमोरी कार्ड चाहिए तो देखें। 25 W तक चार्जिंग है। उपयुक्त वॉल चार्जर अलग मिलता है। Samsung ने लॉन्च पर चार तक Android अपग्रेड और पाँच साल के सुरक्षा अपडेट बताए थे, खरीद से पाँच नए साल नहीं।"),
        "variants": "8 GB + 128 GB, 8 GB + 256 GB",
        "rival": ("samsung-galaxy-a36-5g", "Galaxy A36 5G", "45 W चार्जिंग या लॉन्च पर घोषित लंबा सपोर्ट चाहिए तो A36 देखें।"),
    },
    "samsung|galaxy a36 5g": {
        "slug": "samsung-galaxy-a36-5g", "name": "Galaxy A36 5G",
        "date": ("2025-03-03", "3 Mar 2025", "3 मार्च 2025"),
        "launch": "https://news.samsung.com/in/samsung-india-launches-galaxy-a56-5g-galaxy-a36-5g-featuring-awesome-intelligence-all-new-design-and-enhanced-durability",
        "spec": "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a36-5g-awesome-black-128gb-sm-a366ezkjins/",
        "ip": "IP67", "pick": "8 GB + 128 GB",
        "pick_reason": ("Start here for streaming and normal app use. Choose 8 GB + 256 GB for more offline files or larger apps. The 12 GB + 256 GB option adds RAM, not storage, compared with 8 GB + 256 GB.",
                        "स्ट्रीमिंग और रोज़ के ऐप्स के लिए 8 GB + 128 GB से शुरू करें। बड़ी ऐप्स या ज़्यादा ऑफ़लाइन फ़ाइलें हों तो 8 GB + 256 GB देखें। 12 GB + 256 GB में RAM ज़्यादा है, स्टोरेज नहीं।"),
        "what": ("Consider it for a longer update promise and up to 45 W wired charging with compatible equipment. Samsung announced six Android upgrades and six years of security updates at launch. The rear ultrawide is 8 MP, not 12 MP, and the wall adapter is separate.",
                 "लंबा अपडेट सपोर्ट और सही चार्जर के साथ 45 W तक चार्जिंग चाहिए तो देखें। Samsung ने लॉन्च पर छह Android अपग्रेड और छह साल के सुरक्षा अपडेट बताए थे। पीछे का अल्ट्रावाइड 8 MP है, 12 MP नहीं। वॉल चार्जर अलग है।"),
        "variants": "8 GB + 128 GB, 8 GB + 256 GB, 12 GB + 256 GB",
        "rival": ("samsung-galaxy-a35-5g", "Galaxy A35 5G", "मेमोरी कार्ड ज़रूरी है तो A35 का साझा SIM/microSD स्लॉट देखें।"),
    },
}
ROUTES = frozenset(f'{lang}/phones/{model["slug"]}/' for lang in ("", "/hi") for model in MODELS.values())

def launch_line(model, hi=False):
    iso, en, hindi = model["date"]
    label = "भारत में लॉन्च की घोषणा" if hi else "India launch announcement"
    return f'<p class="mobile-fact-small"><a href="{escape(model["launch"])}">{label}</a>: <time datetime="{iso}">{hindi if hi else en}</time>.</p>'

def checked_line(date_string, date_label, hi=False):
    label = "Samsung India के स्पेक जाँचे" if hi else "Samsung India specs checked"
    return f'<p class="mobile-fact-small">{label}: <time datetime="{escape(date_string)}">{escape(date_label)}</time>{"।" if hi else "."}</p>' if date_string else ""

def pick_line(model, hi=False):
    label = "Coupon World की पसंद" if hi else "Coupon World’s pick"
    return f'<p class="mobile-fact-note"><strong>{label}: {escape(model["pick"])}.</strong> {escape(model["pick_reason"][int(hi)])}</p>'

def hindi_buyer(model):
    slug, rival, reason = model["rival"]
    return (f'<section class="cw-decision-lens" id="buyer-verdict"><h2>{escape(model["name"])} किसके लिए है?</h2>'
            f'<p>{escape(model["what"][1])} <a href="{escape(model["spec"])}">मूल स्रोत</a>।</p>'
            + launch_line(model, True) +
            f'<h3>कौन-सा भारतीय वेरिएंट लें?</h3><p>RAM + स्टोरेज के लॉन्च विकल्प: {escape(model["variants"])}।</p>'
            + pick_line(model, True) +
            f'<h3 id="buyer-comparison">खरीदने से पहले तुलना करें</h3><p><a href="/hi/phones/{escape(slug)}/">{escape(rival)}</a>। {escape(reason)}</p></section>')

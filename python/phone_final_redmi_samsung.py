"""Final buyer layout for the selected Redmi variants and Galaxy A27 routes."""

import re
from html import escape

from python.phone_final_flagships import _stores_class
from python.phone_final_g45 import grab, highlights, replace_once, section, sourced
from python.phone_final_next import faq

MI = "https://www.mi.com/in/product/"
A3 = MI+"redmi-a3x/specs/"
R13 = MI+"redmi-13-5g/specs/"
N13 = MI+"redmi-note-13-5g/specs/"
P13 = MI+"redmi-note-13-pro-5g/specs/"
N14 = MI+"redmi-note-14-5g/specs/"
N14P = MI+"redmi-note-14-pro-5g/specs/"
A27 = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a27-5g-black-128gb-sm-a276bzkgins/"
A27L = "https://news.samsung.com/in/samsung-galaxy-a27-5g-launches-in-india-at-inr-28999-with-cashback-and-zero-down-payment-emi-schemes"
A36 = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a36-5g-awesome-lavender-128gb-sm-a366elvjins/"
A35 = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a35-5g-awesome-navy-128gb-sm-a356ezkjins/"
SMART = "https://infinixmobiles.in/collections/smartphones/products/smart-20"
P4 = "https://www.realme.com/in/realme-p4-lite-5g/specs"
A27_BOX = "https://www.flipkart.com/samsung-galaxy-a27-5g-black-128-gb/p/itmd163cb888aa71"
FK13 = "https://www.flipkart.com/redmi-13-5g-orchid-pink-128-gb/p/itmde242bdffbf34"
FKN13 = "https://www.flipkart.com/redmi-note-13-5g-stealth-black-128-gb/p/itmc3c15b49fe943"
FKP13 = "https://www.flipkart.com/redmi-note-13-pro-5g-midnight-black-128-gb/p/itmad37bc9476b25"
FKN14 = "https://www.flipkart.com/redmi-note-14-5g-ivy-green-128-gb/p/itm11a447d125328"
DATA = {
"redmi-13-5g": dict(src=R13, identity="2406ERN9CI", exact=FK13, exact_variant="8 GB + 128 GB", network="5G", variants="6 GB + 128 GB / 8 GB + 128 GB",
    verdict=("A sharp LCD and 33 W in the box make this worth a look if you can share the second SIM slot with microSD.", "शार्प LCD और बॉक्स में 33 W चार्जर चाहिए तो यह ठीक है, बशर्ते दूसरी SIM और मेमोरी कार्ड में एक चुन सकें।"),
    facts=[("6.79-inch FHD+ LCD, up to 120 Hz","6.79 इंच FHD+ LCD, 120 Hz तक"),("5,030 mAh typical","5,030 mAh सामान्य क्षमता"),("108 MP main + 2 MP macro","108 MP मुख्य + 2 MP मैक्रो"),("Snapdragon 4 Gen 2 AE","Snapdragon 4 Gen 2 AE")],
    buy=[("You read on a large FHD+ screen and do not need the black levels of AMOLED.","बड़ी FHD+ स्क्रीन पर पढ़ते हैं और AMOLED वाली गहरी काली स्क्रीन जरूरी नहीं।"),("You want 128 GB UFS 2.2 without buying 8 GB of RAM.","8 GB RAM लिए बिना 128 GB UFS 2.2 स्टोरेज चाहिए।")],
    skip=[("You need two SIMs and a memory card in use together.","दो SIM और मेमोरी कार्ड एक साथ चलाने हैं।"),("You need an ultrawide for group photos; the second lens is a macro.","ग्रुप फोटो के लिए अल्ट्रावाइड चाहिए; दूसरा लेंस मैक्रो है।")],
    rivals=[("redmi-note-13-5g","Redmi Note 13 5G",N13,("Compare for AMOLED and a separate ultrawide.","AMOLED और अलग अल्ट्रावाइड के लिए देखें।")),("realme-p4-lite-5g","realme P4 Lite 5G",P4,("Compare its larger battery if the lower-resolution screen suits you.","कम रिज़ॉल्यूशन की स्क्रीन ठीक है तो उसकी बड़ी बैटरी से तुलना करें।"))],
    faqs=[(("Can two SIMs and microSD be used together?","क्या दो SIM और मेमोरी कार्ड साथ चलेंगे?"),("No. The second SIM position and microSD share a slot.","नहीं। दूसरी SIM और microSD का स्लॉट एक ही है।")), (("Is a charger included?","क्या बॉक्स में चार्जर है?"),("Xiaomi India lists a 33 W adapter in the standard pack.","हाँ। Xiaomi India स्टैंडर्ड पैक में 33 W अडैप्टर बताता है।")), (("Can the phone be submerged?","क्या फोन पानी में डुबा सकते हैं?"),("No. IP53 covers dust and water spray at specified angles in a lab test, not immersion.","नहीं। IP53 में धूल और तय कोणों से पानी की फुहार की लैब जाँच है, डुबाने की नहीं।"))]),
"redmi-a3x": dict(src=A3, network="4G", variants="3 GB + 64 GB / 4 GB + 128 GB",
    verdict=("A basic 4G phone for calls, messages and a separate memory card, not a fast-charging or 5G option.","कॉल, मैसेज और अलग मेमोरी कार्ड के लिए साधारण 4G फोन है। तेज़ चार्जिंग या 5G के लिए नहीं।"),
    facts=[("6.71-inch HD+, up to 90 Hz","6.71 इंच HD+, 90 Hz तक"),("5,000 mAh typical, up to 10 W wired","5,000 mAh सामान्य क्षमता, 10 W तक"),("8 MP main + 5 MP front","8 MP मुख्य + 5 MP फ्रंट"),("Octa-core, up to 1.8 GHz","आठ कोर, 1.8 GHz तक")],
    buy=[("You use two 4G SIMs and still want room for a microSD card.","दो 4G SIM के साथ मेमोरी कार्ड भी रखना चाहते हैं।"),("You want more room for WhatsApp media and can choose 4 GB + 128 GB.","WhatsApp की फोटो-वीडियो के लिए जगह चाहिए और 4 GB + 128 GB चुन सकते हैं।")],
    skip=[("You want a phone that connects to 5G networks.","5G नेटवर्क चलाना है।"),("You only have short breaks to charge; it supports up to 10 W.","छोटे ब्रेक में चार्ज करना है; यह 10 W तक लेता है।")],
    rivals=[("under-15000/infinix-smart-20-4g","Infinix Smart 20 4G",SMART,("Compare for a 120 Hz screen and up to 15 W wired charging.","120 Hz स्क्रीन और 15 W तक चार्जिंग के लिए देखें।")),("redmi-13-5g","Redmi 13 5G",R13,("Compare for 5G and a sharper screen if you can spend more.","ज़्यादा खर्च कर सकते हैं तो 5G और शार्प स्क्रीन के लिए देखें।"))],
    box=("Adapter, USB-C cable, SIM tool and printed documents. A protective case is not listed by Xiaomi India.","अडैप्टर, USB-C केबल, SIM पिन और कागज़ मिलते हैं। Xiaomi India केस नहीं बताता।"),
    faqs=[(("Can I use two SIMs with a card?","क्या दो SIM के साथ मेमोरी कार्ड भी चलेगा?"),("Yes. Xiaomi lists dual SIM plus microSD, with card support up to 1 TB.","हाँ। दो SIM के साथ 1 TB तक का microSD कार्ड लग सकता है।")), (("Is extended memory physical RAM?","क्या Extended RAM असली RAM है?"),("No. Xiaomi’s 4 GB version can borrow up to 4 GB from storage; the physical RAM stays 4 GB.","नहीं। 4 GB वाला फोन स्टोरेज से 4 GB तक ले सकता है। असली RAM 4 GB ही रहती है।")), (("What updates did Xiaomi publish for India?","भारत के लिए Xiaomi ने कितने अपडेट बताए?"),("Two major Android updates and three years of security patches, not a fresh term from purchase.","दो बड़े Android अपडेट और तीन साल के सिक्योरिटी पैच। खरीदने की तारीख से नई अवधि नहीं।"))]),
"redmi-note-13-5g": dict(src=N13, exact=FKN13, exact_variant="6 GB + 128 GB", network="5G",
    variants="6 GB + 128 GB / 8 GB + 256 GB / 12 GB + 256 GB",
    verdict=("Pick it for a slim AMOLED phone with an ultrawide, not for 4K or a separate zoom lens.","पतले AMOLED फोन में अल्ट्रावाइड चाहिए तो देखें। 4K वीडियो या अलग ज़ूम लेंस चाहिए तो नहीं।"),
    facts=[("6.67-inch FHD+ 120 Hz AMOLED","6.67 इंच FHD+ 120 Hz AMOLED"),("5,000 mAh typical, 33 W wired","5,000 mAh सामान्य क्षमता, 33 W"),("108 MP main, 8 MP ultrawide, 2 MP macro","108 MP मुख्य, 8 MP अल्ट्रावाइड, 2 MP मैक्रो"),("MediaTek Dimensity 6080","MediaTek Dimensity 6080")],
    buy=[("You want a 173.5 g phone with an ultrawide for indoor group photos.","घर के अंदर ग्रुप फोटो के लिए 173.5 ग्राम का हल्का फोन और अल्ट्रावाइड चाहिए।"),("You use wired earbuds and want a 3.5 mm jack without an adapter.","वायर्ड ईयरफोन बिना अडैप्टर के 3.5 mm जैक में लगाना चाहते हैं।")],
    skip=[("You record video in 4K; Xiaomi lists 1080p at 30 fps for the rear camera.","4K वीडियो बनाते हैं; पीछे का कैमरा 1080p 30 fps तक बताया गया है।"),("You need to run both SIMs and a card; it uses a shared tray.","दोनों SIM और कार्ड साथ चलाना चाहते हैं; ट्रे साझा है।")],
    rivals=[("redmi-note-13-pro-5g","Redmi Note 13 Pro 5G",P13,("Compare for a stabilised main camera and 4K recording.","OIS वाले मुख्य कैमरे और 4K रिकॉर्डिंग के लिए देखें।")),("redmi-note-14-5g","Redmi Note 14 5G",N14,("Compare for the stabilised main camera and a faster bundled charger.","मुख्य कैमरे में OIS और बॉक्स में तेज़ चार्जर के लिए देखें।"))],
    box=("33 W adapter, USB-C cable, SIM tool, case and printed documents.","33 W अडैप्टर, USB-C केबल, SIM पिन, केस और कागज़।"),
    faqs=[(("Is 3× zoom a separate lens?","क्या 3× ज़ूम का अलग लेंस है?"),("No. It is in-sensor zoom from the main camera. The other lenses are ultrawide and macro.","नहीं। 3× मुख्य सेंसर से है। बाकी लेंस अल्ट्रावाइड और मैक्रो हैं।")), (("What fits in the SIM tray?","SIM ट्रे में क्या लगेगा?"),("The rear position is shared: use a second SIM or microSD up to 1 TB, not both together.","दूसरी जगह में दूसरी SIM या 1 TB तक microSD लगाएँ। दोनों साथ नहीं लगेंगे।")), (("Does IP54 protect against a drop in water?","क्या IP54 पानी में गिरने से बचाता है?"),("No. Xiaomi lists splash resistance, not immersion protection.","नहीं। Xiaomi छींटों से सुरक्षा बताता है, पानी में डुबाने की नहीं।"))]),
"redmi-note-13-pro-5g": dict(src=P13,exact=FKP13,exact_variant="8 GB + 128 GB",network="5G",variants="8 GB + 128 GB / 8 GB + 256 GB / 12 GB + 256 GB",
    verdict=("The reasons to choose the Pro 5G are the sharper panel, main-camera OIS and faster wired top-ups, not optical zoom.","इस Pro 5G में शार्प स्क्रीन, मुख्य कैमरे का OIS और तेज़ चार्जिंग वजह हैं। अलग ऑप्टिकल ज़ूम नहीं।"),
    facts=[("6.67-inch 1.5K AMOLED, up to 120 Hz","6.67 इंच 1.5K AMOLED, 120 Hz तक"),("5,100 mAh typical, 67 W wired","5,100 mAh सामान्य क्षमता, 67 W"),("200 MP main with OIS; 8 MP ultrawide","200 MP मुख्य OIS के साथ; 8 MP अल्ट्रावाइड"),("Snapdragon 7s Gen 2","Snapdragon 7s Gen 2")],
    buy=[("You record 4K clips and want OIS on the main camera.","4K क्लिप बनाते हैं और मुख्य कैमरे में OIS चाहते हैं।"),("You want a 1.5K screen and frequently charge the phone in short breaks.","1.5K स्क्रीन चाहिए और अक्सर छोटे ब्रेक में चार्ज करते हैं।")],
    skip=[("You want a dedicated portrait zoom lens, not a crop from a 200 MP sensor.","पोर्ट्रेट के लिए अलग ज़ूम लेंस चाहिए, 200 MP सेंसर का क्रॉप नहीं।"),("You need a phone rated for immersion, beyond this model’s splash rating.","पानी में डुबाने की रेटिंग चाहिए, सिर्फ़ छींटों की नहीं।")],
    rivals=[("redmi-note-13-5g","Redmi Note 13 5G",N13,("Compare if you prefer the lighter body and do not need 4K.","हल्का फोन चाहिए और 4K जरूरी नहीं तो देखें।")),("redmi-note-14-5g","Redmi Note 14 5G",N14,("Compare for the IP64 lab rating if 1080p video is enough.","1080p वीडियो काफी है तो IP64 रेटिंग वाला विकल्प देखें।"))],
    box=("67 W adapter, USB-C cable, SIM tool, protective case and printed documents.","67 W अडैप्टर, USB-C केबल, SIM पिन, केस और कागज़।"),
    faqs=[(("Is the rear camera capable of 4K?","क्या पीछे का कैमरा 4K रिकॉर्ड करता है?"),("Yes. The India Pro 5G sheet lists up to 4K at 30 fps.","हाँ। भारत के Pro 5G स्पेक्स में 4K 30 fps तक है।")), (("Does the 12 GB variant add storage?","क्या 12 GB वाले में स्टोरेज भी बढ़ता है?"),("Not over 8 GB + 256 GB. Both have 256 GB; the difference is physical RAM.","8 GB + 256 GB वाले से नहीं। दोनों में 256 GB, फर्क असली RAM का है।")), (("What is its original update promise?","शुरुआत में कितने अपडेट का वादा था?"),("Xiaomi lists three Android upgrades and four years of security patches, not a fresh four years with a later purchase.","Xiaomi तीन Android अपग्रेड और चार साल के सिक्योरिटी पैच बताता है। बाद में खरीदने पर चार नए साल नहीं मिलते।"))]),
"redmi-note-14-5g":dict(src=N14,identity="24094RAD4I",exact=FKN14,exact_variant="6 GB + 128 GB",network="5G",variants="6 GB + 128 GB / 8 GB + 128 GB / 8 GB + 256 GB",
    verdict=("Choose it for the stabilised India camera, stereo speakers and an included 45 W charger if you do not shoot 4K.","भारत वाले मॉडल का OIS कैमरा, स्टीरियो स्पीकर और बॉक्स का 45 W चार्जर चाहिए तो देखें, अगर 4K नहीं बनाते।"),
    facts=[("6.67-inch FHD+ AMOLED, up to 120 Hz","6.67 इंच FHD+ AMOLED, 120 Hz तक"),("5,110 mAh, up to 45 W wired","5,110 mAh, 45 W तक"),("50 MP Sony LYT-600 with OIS + 8 MP ultrawide","50 MP Sony LYT-600 OIS के साथ + 8 MP अल्ट्रावाइड"),("MediaTek Dimensity 7025-Ultra","MediaTek Dimensity 7025-Ultra")],
    buy=[("You want an optically stabilised main camera for handheld indoor photos.","घर के अंदर हाथ से फोटो लेते हैं और मुख्य कैमरे में OIS चाहते हैं।"),("You use stereo speakers for video and still plug in 3.5 mm earphones.","वीडियो के लिए स्टीरियो स्पीकर और साथ में 3.5 mm ईयरफोन भी इस्तेमाल करते हैं।")],
    skip=[("You record 4K; the India spec caps rear video at 1080p30.","4K रिकॉर्ड करते हैं; भारत वाले मॉडल में पीछे से 1080p30 तक है।"),("You want the second SIM and a memory card in at the same time.","दूसरी SIM और मेमोरी कार्ड साथ लगाने हैं।")],
    rivals=[("redmi-note-13-pro-5g","Redmi Note 13 Pro 5G",P13,("Compare for 4K video and the sharper 1.5K panel.","4K वीडियो और शार्प 1.5K स्क्रीन के लिए देखें।")),("redmi-note-13-5g","Redmi Note 13 5G",N13,("Compare if you prefer a lighter body and can live with 33 W charging.","हल्का फोन चाहते हैं और 33 W चार्जिंग ठीक है तो देखें।"))],
    box=("45 W adapter, USB-C cable, SIM tool, protective case and printed documents.","45 W अडैप्टर, USB-C केबल, SIM पिन, केस और कागज़।"),
    faqs=[(("Is 2× a separate telephoto camera?","क्या 2× का अलग टेलीफ़ोटो कैमरा है?"),("No. Xiaomi lists 2× in-sensor zoom from the main camera.","नहीं। Xiaomi के अनुसार 2× मुख्य कैमरे के सेंसर से है।")), (("Can two SIMs and microSD all fit?","क्या दो SIM और microSD साथ लगेंगे?"),("No. The second SIM position shares the microSD slot.","नहीं। दूसरी SIM की जगह microSD वाला ही स्लॉट है।")), (("How long is the update promise?","अपडेट का वादा कितने समय का है?"),("Xiaomi lists two years of OS updates and four years of security updates as the original policy.","Xiaomi की मूल नीति में दो साल OS अपडेट और चार साल सिक्योरिटी अपडेट हैं।"))]),
"samsung-galaxy-a27-5g":dict(src=A27,exact=A27_BOX,exact_variant="6 GB + 128 GB",box_src=A27_BOX,box=("The checked Black 6 GB + 128 GB pack lists the phone, USB-C cable, SIM tool and quick-start guide. A wall charger and case are not listed.", "जाँचे गए Black 6 GB + 128 GB पैक में फोन, USB-C केबल, SIM पिन और गाइड हैं। चार्जर और केस सूची में नहीं हैं।"),identity="SM-A276B",network="5G",variants="6 GB + 128 GB / 8 GB + 128 GB / 8 GB + 256 GB",
    verdict=("Choose the A27 for Samsung’s long update promise and expandable storage, not for an immersion rating.","लंबे अपडेट और मेमोरी कार्ड चाहिए तो A27 देखें; पानी में डुबाने की रेटिंग के लिए नहीं।"),
    facts=[("6.7-inch FHD+ 120 Hz Super AMOLED","6.7 इंच FHD+ 120 Hz Super AMOLED"),("5,000 mAh typical; 4,860 mAh rated minimum","5,000 mAh सामान्य, 4,860 mAh रेटेड न्यूनतम"),("50 MP main with OIS, 5 MP ultrawide, 2 MP macro","50 MP मुख्य OIS के साथ, 5 MP अल्ट्रावाइड, 2 MP मैक्रो"),("Snapdragon 6 Gen 3","Snapdragon 6 Gen 3")],
    buy=[("You want to keep the phone through several Android releases and value Samsung’s published support window.","कई Android वर्ज़न तक यही फोन रखना चाहते हैं।"),("You shoot handheld video and want both main-camera OIS and 4K recording.","हाथ से वीडियो बनाते हैं और OIS व 4K दोनों चाहते हैं।")],
    skip=[("You often use the ultrawide and prefer the A36’s 8 MP module to the A27’s 5 MP one.","अक्सर अल्ट्रावाइड लेते हैं और A27 के 5 MP की जगह A36 का 8 MP चाहते हैं।"),("You need two SIMs plus a memory card together, or a phone rated for immersion.","दो SIM व मेमोरी कार्ड साथ चाहिए या पानी में डुबाने की रेटिंग चाहिए।")],
    rivals=[("samsung-galaxy-a36-5g","Galaxy A36 5G",A36,("Compare its 8 MP ultrawide and IP67 rating.","8 MP अल्ट्रावाइड और IP67 के लिए देखें।")),("samsung-galaxy-a35-5g","Galaxy A35 5G",A35,("Compare if you still need expandable storage and prefer an IP67 rating.","मेमोरी कार्ड भी चाहिए और IP67 भी तो देखें।"))],
    faqs=[(("When does Samsung’s update promise start?","अपडेट की गिनती कब से है?"),("Samsung announced up to six OS upgrades and six years of security updates from the initial global launch, not from purchase.","Samsung ने शुरुआती ग्लोबल लॉन्च से छह OS अपग्रेड और छह साल सिक्योरिटी अपडेट तक बताए हैं। खरीदने की तारीख से नहीं।")), (("Can I use two SIMs and microSD together?","क्या दो SIM और microSD साथ लग सकते हैं?"),("No. MicroSD up to 2 TB shares the second SIM position.","नहीं। 2 TB तक का microSD दूसरी SIM की जगह लेता है।")), (("Does IP64 cover a pool or beach?","क्या IP64 पूल या समुद्र के लिए है?"),("No. Samsung’s lab rating covers splashes; it does not cover immersion or use at a pool or beach.","नहीं। Samsung की लैब रेटिंग छींटों की है, डुबाने या पूल और समुद्र में इस्तेमाल की नहीं।"))]),
}


def transform(markup, slug, hindi=False):
    record = DATA[slug]
    i = int(hindi)
    src = record["src"]
    ref = sourced("मूल स्रोत" if hindi else "Original source", src)
    h1 = grab(r'<h1\b[^>]*>.*?</h1>', markup)
    identity = (record.get("identity", "") + " · " if record.get("identity") else "")
    identity += f'भारत का {record["network"]} मॉडल' if hindi else f'India {record["network"]} model'
    labels = ("स्क्रीन","बैटरी","कैमरा","प्रोसेसर") if hindi else ("Display","Battery","Cameras","Processor")
    facts = [(label, value[i]) for label, value in zip(labels, record["facts"])]
    hero = ('<section class="cw-final-section cw-final-overview">'+h1+
            f'<p class="cw-final-identity"><strong>{identity}</strong> · {ref}</p>'+
            f'<p><strong>{"फैसला" if hindi else "Verdict"}:</strong> {record["verdict"][i]}</p>'+
            highlights(facts)+'</section>')
    decision = ('<section id="buyer-verdict" class="cw-decision-lens">'+
                f'<h2>{"किसके लिए सही है?" if hindi else "Who should buy it, and who should skip it?"}</h2>'+
                '<div class="cw-final-decisions">'+''.join(
                    f'<article><h3>{label[i]}</h3><ul>'+''.join(f'<li>{x[i]}</li>' for x in record[key])+'</ul></article>'
                    for key,label in (("buy",("Buy it if","लें अगर")),("skip",("Skip it if","न लें अगर"))))+'</div></section>')
    s = markup
    retail = section(s,"buyer-retailers") if 'id="buyer-retailers"' in s else grab(
        r'<section><h2>(?:विक्रेता पर देखें|Check retailer listings)</h2>.*?</section>',s)
    stores = _stores_class(retail)
    if record.get("exact"):
        direct = sourced(("Flipkart: " if hindi else "Flipkart listing: ")+record["exact_variant"],record["exact"])
        stores = stores.replace('</div>',direct+'</div>',1)
        if record.get("identity") and slug != "samsung-galaxy-a27-5g":
            hero = hero.replace(f'<strong>{identity}</strong> · {ref}',f'<strong>{identity}</strong> · {sourced("मॉडल का स्रोत" if hindi else "Model number source",record["exact"])}',1)
    if 'id="buyer-retailers"' not in stores:
        stores = stores.replace('<section>', '<section id="buyer-retailers" class="cw-final-section">',1)
    box = grab(r'<details class="cw-phone-box" id="box-and-protection">.*?</details>',s)
    s = replace_once(s,box,"")
    if record.get("box"):
        box_ref = sourced("बॉक्स का स्रोत" if hindi else "Box source",record.get("box_src", src))
        replacement = f'<p>{record["box"][i]}</p><p class="cw-box-source">{box_ref}</p>' 
        box, hits = re.subn(r'(<h3>[^<]*</h3>)<p>.*?</p>', lambda m:m[1]+replacement,box,count=1,flags=re.S)
        if hits != 1:
            raise ValueError(f"Missing box contents for {slug}")
    s = replace_once(s,retail,"")
    old_variant = section(s,"buyer-variants") if 'id="buyer-variants"' in s else ""
    if old_variant:
        s = replace_once(s,old_variant,"")
    if slug == "samsung-galaxy-a27-5g":
        variants = old_variant
    else:
        variant_data = record["variants"]
        variant_text = variant_data if isinstance(variant_data,str) else variant_data[i]
        variants = (f'<section id="buyer-variants" class="cw-final-section"><h2>{"भारत का वेरिएंट चुनें" if hindi else "Choose an India variant"}</h2>'
                    f'<p>{escape(variant_text)} · {ref}</p></section>')
    s = re.sub(r'<figure class="mobile-fact-media"><img src="/assets/phone-illustrations/original-generic-phone\.svg"[^>]*><figcaption>Illustration · not a photo of this model</figcaption></figure>',"",s)
    s = re.sub(r'<p class="(?:lead|cw-summary)">.*?</p>', "",s,count=2,flags=re.S)
    s = re.sub(r'<section><h2>(?:Key documented facts|Buyer FAQ)</h2>.*?</section>',"",s,flags=re.S)
    s = re.sub(r'<section class="cw-decision-lens"[^>]*>.*?</section>',"",s,flags=re.S)
    old_comp = section(s,"buyer-comparison") if '<section id="buyer-comparison">' in s else ""
    if old_comp:
        s = replace_once(s,old_comp,"")
    if slug == "redmi-a3x":
        # The India page does not confirm the global IP number.
        box = re.sub(r'<small>IP52</small>', "", box)
        box = re.sub(r'<h3>(?:Dust and water resistance|धूल और पानी से सुरक्षा)</h3>.*?(?=<h3>|</details>)',"",box,flags=re.S)
        s = re.sub(r'<span[^>]*>[^<]*IP52[^<]*</span>',"",s)
        s = re.sub(r'<li><span>[^<]*</span><strong>(?:IP52,|Imagination PowerVR GE8322).*?</li>',"",s,flags=re.S)
    # The owner wants a single set of highlights and a source-linked technical sheet.
    s = re.sub(r'(<div class="cw-spec-sheet">)<div class="spec-tiles">.*?(?=<div class="spec-badges">|<div class="spec-sheet">)',r'\1',s,count=1,flags=re.S)
    sheet_start = s.index('<div class="spec-sheet">')
    sheet_end = s.index('</section></div></div>',sheet_start)+len('</section></div>')
    spec_title = "पूरे स्पेसिफिकेशन खोलें" if hindi else "Open full specifications"
    context = ""
    if slug == "redmi-a3x":
        # Preserve the old reference without applying regional claims to this phone.
        label = "Xiaomi का ग्लोबल रेफ़रेंस (भारत के स्पेक्स नहीं)" if hindi else "Xiaomi global reference (not the India specification)"
        context = '<p class="mobile-fact-small">'+sourced(label,"https://www.mi.com/global/support/faq/details/KA-170975/")+'</p>'
    s=s[:sheet_start]+f'<details class="cw-final-section"><summary>{spec_title}</summary>'+s[sheet_start:sheet_end]+context+'</details>'+s[sheet_end:]
    if slug=="redmi-a3x" and not hindi:
        s = re.sub(r'<p class="mobile-fact-note" id="india-launch-price">.*?</p>',"",s,count=1,flags=re.S)
    disclosure = ""
    if not hindi and "We haven&#x27;t tested this phone" in s:
        s = re.sub(r'<p class="mobile-fact-small">We re-checked the maker’s page.*?</p>',"",s,count=1,flags=re.S)
        disclosure = '<p class="mobile-fact-small">We haven’t tested this phone. Store prices can change.</p>'
    elif hindi:
        disclosure = '<p class="mobile-fact-small">हमने फोन इस्तेमाल करके टेस्ट नहीं किया।</p>'
    launch = ""
    if slug=="samsung-galaxy-a27-5g":
        launch = f'<p class="mobile-fact-small">{sourced("India launch announcement", A27L)}: <time datetime="2026-06-30">30 Jun 2026</time>; first sale 3 Jul.</p>'
        figure = grab(r'<figure><img src="/assets/phone-photos/samsung-galaxy-a27-5g-store.webp".*?</figure>',s)
        s = replace_once(s,h1,hero)
        s = replace_once(s,figure,figure+decision+variants+stores+launch)
    else:
        s = replace_once(s,h1,hero+decision+variants+stores)
    comp = f'<section id="buyer-comparison" class="cw-final-section"><h2>{"दो विकल्प भी देखें" if hindi else "Compare two alternatives"}</h2><ul>'
    comp +=''.join(f'<li>{sourced(name,("/hi/phones/" if hindi and "/" not in route else "/phones/")+route+"/")}: {reason[i]} {sourced("स्रोत" if hindi else "Specifications",link)}.</li>' for route,name,link,reason in record["rivals"])+"</ul>"
    if slug=="redmi-note-14-5g" and not hindi:
        comp += f'<p>{sourced("Xiaomi’s Note 14 Pro 5G sheet",N14P)} lists IP68. That rating does not apply to this Note 14 5G.</p>'
    comp += "</section>"
    heading = "बॉक्स, अपडेट और सुरक्षा" if hindi else "Box, updates and protection"
    if record.get("box"):
        box = re.sub(r'<h3>(?:What a feature helps with|फ़ीचर का फायदा)</h3><ul>.*?</ul>',"",box,flags=re.S)
    questions = f'<section id="buyer-faq" class="cw-final-section"><h2>{"खरीदने से पहले सवाल" if hindi else "Buyer FAQs"}</h2>'
    questions += ''.join(faq(q[i], a[i]+f' {ref}.') for q,a in record["faqs"]) + "</section>"
    pos = s.index('<section class="browse-more" id="browse-more"')
    return s[:pos]+comp+f'<section class="cw-final-section"><h2>{heading}</h2>{box}</section>'+questions+disclosure+s[pos:]

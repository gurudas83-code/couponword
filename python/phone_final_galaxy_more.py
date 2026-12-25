"""Buyer guidance for the next already-published Galaxy India model routes."""
from html import escape
import re

from python.phone_final_flagships import _stores_class
from python.phone_final_g45 import grab, highlights, replace_once, section, sourced
from python.phone_final_next import faq
from python.phone_final_galaxy_a import P, PACK, UP66, QUP, transform as galaxy_a

A = "https://www.samsung.com/in/smartphones/galaxy-a/"
F = "https://www.samsung.com/in/smartphones/galaxy-f/"
N = "https://news.samsung.com/in/"
R = "https://www.flipkart.com/"
A57 = A+"galaxy-a57-5g-awesome-navy-256gb-sm-a576bdbgins/"
F05 = F+"galaxy-f05-blue-64gb-sm-e055fdbdins/"
F36 = F+"galaxy-f36-5g-onyx-black-128gb-sm-e366bzkbins/"
F70P = F+"galaxy-f70-pro-5g-alpha-black-128gb-sm-e476bzkbins/"
F70E = F+"galaxy-f70e-5g-spotlight-blue-128gb-sm-e076bdbbins/"
N57 = N+"galaxy-a57-5g-and-a37-5g-give-young-users-ai-tools-for-photo-editing-productivity-and-social-media"
N05 = N+"samsung-launches-galaxy-f05-with-stylish-leather-pattern-design-and-high-resolution-50-mp-dual-camera-in-india"
N36 = N+"samsung-launches-galaxy-f36-5g-with-premium-leather-finish-segment-leading-camera-and-ai-innovations-in-india"
N70E = N+"samsung-india-unveils-galaxy-f70e-5g-with-showstopper-camera-ultra-smooth-display-premium-leather-finish"
R05 = R+"x/p/itm84a914081ab93"
R36 = R+"samsung-galaxy-f36-5g-black-128-gb/p/itm195a9802ad40d"
R70P = R+"samsung-galaxy-f70-pro-5g-alpha-black-128-gb/p/itm37bbb9ed78024?hl_lid=LSTMOBHZ8YSUXXHYGBRTBON6E"
R70E = R+"hi/samsung-galaxy-f70e-5g-spotlight-blue-128-gb/p/itmfe8b93b7695f6?ov_redirect=true"
IP68 = P("IP68 is tested in up to 1.5 metres of freshwater for up to 30 minutes. Samsung advises against beach or pool use.","IP68 की लैब जाँच साफ पानी में 1.5 मीटर और 30 मिनट तक की है। Samsung पूल या समंदर में इस्तेमाल की सलाह नहीं देता।")
IP54 = P("IP54 covers limited dust and splashes under test conditions, not immersion.","IP54 में धूल से सीमित सुरक्षा और छींटों की जाँच है, पानी में डुबाने की नहीं।")
NOBOX = P("Check the exact retailer’s pack for included accessories; the phone’s charging rating is not a box-contents claim.","बॉक्स के सामान के लिए उसी वेरिएंट की लिस्टिंग देखें। फोन की चार्जिंग स्पीड से चार्जर मिलना तय नहीं होता।")
RIVALS = {
    "a37-5g":("Galaxy A37 5G", A+"galaxy-a37-5g-awesome-charcoal-128gb-sm-a376ezadins/"),
    "a56-5g":("Galaxy A56 5G", A+"galaxy-a56-5g-awesome-lightgray-256gb-sm-a566ezagins/"),
    "a06-5g":("Galaxy A06 5G", A+"galaxy-a06-5g-black-128gb-sm-a066bzkgins/"),
    "a36-5g":("Galaxy A36 5G", A+"galaxy-a36-5g-awesome-black-128gb-sm-a366ezkjins/"),
    "f36-5g":("Galaxy F36 5G",F36),
    "f70e-5g":("Galaxy F70e 5G",F70E),
    "f70-pro-5g":("Galaxy F70 Pro 5G",F70P),
    "f05":("Galaxy F05",F05),
    "under-15000/iqoo-z10-lite-5g":("iQOO Z10 Lite 5G","https://www.iqoo.com/in/products/z10-lite"),
}
M = {
 "a57-5g":dict(src=A57,id="SM-A576B",variants="8 GB + 256 GB / 12 GB + 256 GB",
 verdict=P("Choose the 179 g A57 for a lighter build and 12 MP ultrawide without giving up six generations of updates, if 256 GB is enough.", "179 ग्राम का हल्का फोन, 12 MP अल्ट्रावाइड और लंबे अपडेट चाहिए तो A57 देखें, अगर 256 GB स्टोरेज काफी है।"),
 facts=[P("6.7-inch FHD+ 120 Hz Super AMOLED Plus","6.7 इंच FHD+ 120 Hz Super AMOLED Plus"),P("5,000 mAh typical, up to 45 W","5,000 mAh सामान्य क्षमता, 45 W तक"),P("50 MP OIS main, 12 MP ultrawide and 5 MP macro","50 MP OIS मुख्य, 12 MP अल्ट्रावाइड और 5 MP मैक्रो"),P("Exynos 1680","Exynos 1680")],
 buy=[P("You take group photos and want the 12 MP ultrawide rather than the A37’s 8 MP unit.","ग्रुप फोटो के लिए A37 के 8 MP की जगह 12 MP अल्ट्रावाइड चाहिए।"),P("You want the lighter body and Samsung’s longer support, not a large battery at any weight.","बड़ी बैटरी के लिए ज्यादा वजन नहीं चाहते; हल्का फोन और लंबे अपडेट चाहिए।")],
 skip=[P("You keep more than 256 GB of files and need a way to add a memory card.","256 GB से ज्यादा फाइलें रखते हैं और मेमोरी कार्ड लगाना चाहते हैं।"),P("You photograph distant subjects and need a dedicated optical telephoto lens.","दूर की फोटो के लिए अलग ऑप्टिकल टेलीफ़ोटो चाहिए।")],
 rivals=[("a37-5g",P("Compare if an 8 MP ultrawide and a heavier phone are acceptable.","8 MP अल्ट्रावाइड और थोड़ा ज़्यादा वजन ठीक है तो देखें।")),("a56-5g",P("Compare its 12 MP ultrawide and IP67 rating if you do not need the A57’s IP68 rating.","IP68 जरूरी नहीं तो A56 के 12 MP अल्ट्रावाइड और IP67 से तुलना करें।"))],
 box=(A57,NOBOX),ip=("IP68",IP68),
 faqs=[(P("Do both RAM variants have the same storage?","क्या दोनों RAM वेरिएंट में स्टोरेज बराबर है?"),P("Yes. Both hold 256 GB; the 12 GB variant is extra physical RAM rather than extra file space.","हाँ। दोनों 256 GB हैं। 12 GB वाला ज्यादा फिजिकल RAM देता है, फाइलों की जगह नहीं।"),N57),(QUP,UP66,N57),(P("Can the phone be taken into a pool?","क्या फोन पूल में ले जा सकते हैं?"),P("Samsung advises against it. IP68 applies to its controlled freshwater test, not pool use.","Samsung मना करता है। IP68 साफ पानी की लैब जाँच है, पूल के लिए नहीं।"),A57)]),
 "f05":dict(src=F05,id="SM-E055F",network="4G",variants="4 GB + 64 GB",exact=(R05,"4 GB + 64 GB"),
 verdict=P("Pick the F05 for basic 4G, wired headphones and space for a memory card, not if you want 5G or more built-in space.", "साधारण 4G, वायर्ड ईयरफोन और मेमोरी कार्ड चाहिए तो F05 देखें। 5G या ज्यादा अंदरूनी स्टोरेज चाहिए तो नहीं।"),
 facts=[P("6.7-inch HD+ LCD","6.7 इंच HD+ LCD"),P("5,000 mAh typical, up to 25 W","5,000 mAh सामान्य क्षमता, 25 W तक"),P("50 MP main + 2 MP depth; 8 MP front","50 MP मुख्य + 2 MP डेप्थ; 8 MP फ्रंट"),P("MediaTek Helio G85","MediaTek Helio G85")],
 buy=[P("You mostly make calls and use simple apps over 4G.","मुख्यतः 4G पर कॉल और साधारण ऐप चलाते हैं।"),P("You keep media on a microSD card and use a wired headphone jack.","फोटो-वीडियो microSD पर रखते हैं और वायर्ड ईयरफोन लगाते हैं।")],
 skip=[P("You need 5G for mobile data.","मोबाइल डेटा के लिए 5G चाहिए।"),P("Your apps and games already fill a 64 GB phone; microSD does not increase built-in space.","आपके ऐप और गेम 64 GB भर देते हैं। microSD अंदर का स्टोरेज नहीं बढ़ाता।")],
 rivals=[("a06-5g",P("Compare if you want 5G and a 128 GB option.","5G और 128 GB का विकल्प चाहिए तो देखें।")),("f70e-5g",P("Compare for 5G and a larger stated battery.","5G और बड़ी बताई बैटरी चाहिए तो देखें।"))],
 box=(R05,PACK),
 faqs=[(P("Does the F05 support 5G?","क्या F05 में 5G है?"),P("No. Samsung’s India spec lists 4G, 3G and 2G bands.","नहीं। Samsung भारत के स्पेक्स में 4G, 3G और 2G बताता है।"),F05),(P("How much can a memory card add?","मेमोरी कार्ड कितने तक लगा सकते हैं?"),P("Samsung lists microSD up to 1 TB. It adds removable storage, not physical RAM.","Samsung 1 TB तक microSD बताता है। इससे फाइलों की जगह बढ़ती है, असली RAM नहीं।"),F05),(P("What was its update promise?","शुरुआत में कितने अपडेट बताए थे?"),P("Samsung announced up to two OS generations and four years of security updates at launch.","Samsung ने लॉन्च पर दो OS अपग्रेड और चार साल सिक्योरिटी अपडेट तक बताए थे।"),N05)]),
 "f36-5g":dict(src=F36,id="SM-E366B",variants="6 GB + 128 GB / 8 GB + 128 GB / 8 GB + 256 GB",exact=(R36,"6 GB + 128 GB"),
 verdict=P("Choose the F36 if a stabilised main camera and long software support matter more than quick 45 W charging or a higher-resolution ultrawide.","मुख्य कैमरे में OIS और लंबे अपडेट 45 W चार्जिंग से ज़्यादा जरूरी हैं तो F36 देखें।"),
 facts=[P("6.7-inch FHD+ 120 Hz Super AMOLED","6.7 इंच FHD+ 120 Hz Super AMOLED"),P("5,000 mAh typical, up to 25 W","5,000 mAh सामान्य क्षमता, 25 W तक"),P("50 MP OIS main, 8 MP ultrawide and 2 MP macro","50 MP OIS मुख्य, 8 MP अल्ट्रावाइड और 2 MP मैक्रो"),P("Exynos 1380","Exynos 1380")],
 buy=[P("You often film with the main camera and want OIS without needing a dedicated zoom lens.","मुख्य कैमरे से अक्सर वीडियो लेते हैं और अलग ज़ूम लेंस के बजाय OIS चाहिए।"),P("You keep phones through multiple Android updates and can use a separate 25 W charger.","कई Android अपडेट तक फोन रखते हैं और 25 W का अलग चार्जर इस्तेमाल कर सकते हैं।")],
 skip=[P("You rely on short breaks for charging and want the A36’s 45 W capability.","छोटे ब्रेक में चार्ज करते हैं और A36 वाली 45 W स्पीड चाहिए।"),P("You primarily want a larger battery and are willing to trade down to an HD+ LCD on F70e.","बड़ी बैटरी आपके लिए पहले है और F70e का HD+ LCD ठीक है।")],
 rivals=[("a36-5g",P("Compare for 45 W wired charging.","45 W चार्जिंग के लिए देखें।")),("f70e-5g",P("Compare its larger 6,000 mAh typical battery if you can give up the F36’s FHD+ AMOLED.","अगर FHD+ AMOLED जरूरी नहीं, तो 6,000 mAh सामान्य बैटरी वाले F70e को देखें।"))],
 box=(R36,PACK),
 faqs=[(P("Is the charger included?","क्या बॉक्स में चार्जर है?"),P("Samsung says a compatible 25 W wall charger is sold separately.","Samsung के मुताबिक 25 W का संगत चार्जर अलग बिकता है।"),F36),(QUP,UP66,N36),(P("Is the second camera an ultrawide?","क्या दूसरा कैमरा अल्ट्रावाइड है?"),P("Yes, Samsung lists an 8 MP ultrawide next to the 50 MP OIS main and 2 MP macro.","हाँ। 50 MP OIS मुख्य और 2 MP मैक्रो के साथ 8 MP अल्ट्रावाइड है।"),F36)]),
 "f70-pro-5g":dict(src=F70P,id="SM-E476B",variants="6 GB + 128 GB / 8 GB + 128 GB / 8 GB + 256 GB",exact=(R70P,"6 GB + 128 GB"),
 verdict=P("Choose the F70 Pro for a 6,000 mAh typical battery and 45 W wired charging; the secondary ultrawide is for framing, not optical zoom.","6,000 mAh सामान्य बैटरी और 45 W चार्जिंग चाहिए तो F70 Pro देखें। अल्ट्रावाइड फ्रेम चौड़ा करता है, ऑप्टिकल ज़ूम नहीं देता।"),
 facts=[P("6.7-inch FHD+ 120 Hz Super AMOLED","6.7 इंच FHD+ 120 Hz Super AMOLED"),P("6,000 mAh typical, up to 45 W wired","6,000 mAh सामान्य क्षमता, 45 W तक"),P("50 MP main, 5 MP ultrawide and 2 MP macro","50 MP मुख्य, 5 MP अल्ट्रावाइड और 2 MP मैक्रो"),P("Snapdragon 6 Gen 3","Snapdragon 6 Gen 3")],
 buy=[P("You want extra stated battery capacity versus the A36 without giving up 45 W wired charging.","A36 से बड़ी बताई बैटरी चाहिए, लेकिन 45 W चार्जिंग भी रखनी है।"),P("You want the 8 GB RAM configuration without automatically paying for 256 GB.","8 GB RAM चाहिए, पर जरूरी नहीं कि 256 GB की कीमत भी दें।")],
 skip=[P("The ultrawide is your main camera for group photos; compare the higher-resolution unit on the A36.","ग्रुप फोटो ज्यादातर अल्ट्रावाइड से लेते हैं; A36 के ज्यादा रिज़ॉल्यूशन वाले कैमरे से तुलना करें।"),P("You need a declared immersion rating. Do not choose this phone assuming it is rated for submersion.","पानी में डुबाने की घोषित रेटिंग चाहिए। यह फोन ऐसी रेटिंग मानकर न खरीदें।")],
 rivals=[("a36-5g",P("Compare for an 8 MP ultrawide and a documented IP67 rating.","8 MP अल्ट्रावाइड और बताई IP67 रेटिंग के लिए देखें।")),("f70e-5g",P("Compare if you want the same typical battery capacity but tolerate the lower-resolution panel and 25 W charging.","उतनी सामान्य बैटरी चाहिए और कम रिज़ॉल्यूशन व 25 W चार्जिंग ठीक है तो देखें।"))],
 box=(R70P,PACK),
 faqs=[(P("Is the ultrawide a 50 MP camera?","क्या अल्ट्रावाइड 50 MP का है?"),P("No. Samsung lists 50 MP for the main camera and 5 MP for the ultrawide.","नहीं। 50 MP मुख्य कैमरे का है और अल्ट्रावाइड 5 MP का।"),F70P),(P("Is a wall charger included in the 6 GB + 128 GB pack?","क्या 6 GB + 128 GB पैक में चार्जर है?"),P("The checked Alpha Black listing does not include a wall charger in its box list. Use compatible gear for 45 W.","देखी गई Alpha Black लिस्टिंग में चार्जर नहीं है। 45 W के लिए संगत अडैप्टर लें।"),R70P),(P("Can I assume it is waterproof?","क्या इसे वॉटरप्रूफ मान सकते हैं?"),P("No. The checked Indian specification does not establish an immersion rating, so we do not assign an IP rating.","नहीं। देखे गए भारतीय स्पेक्स पानी में डुबाने की रेटिंग पक्की नहीं करते, इसलिए हमने IP रेटिंग नहीं दी है।"),F70P)]),
 "f70e-5g":dict(src=F70E,id="SM-E076B",variants="4 GB + 128 GB / 6 GB + 128 GB",
 verdict=P("Choose the F70e for a large stated battery and 5G if you can live with the HD+ LCD and do not need a separate ultrawide.","बड़ी बताई बैटरी और 5G चाहिए तो F70e देखें, अगर HD+ LCD और बिना अल्ट्रावाइड के काम चले।"),
 facts=[P("6.7-inch HD+ LCD, up to 120 Hz","6.7 इंच HD+ LCD, 120 Hz तक"),P("6,000 mAh typical, up to 25 W","6,000 mAh सामान्य क्षमता, 25 W तक"),P("50 MP main + 2 MP secondary","50 MP मुख्य + 2 MP दूसरा कैमरा"),P("MediaTek Dimensity 6300","MediaTek Dimensity 6300")],
 buy=[P("You want the larger battery on paper than the F36 and you rarely need a quick full charge.","F36 से बड़ी बताई बैटरी चाहिए और बहुत जल्दी फुल चार्ज कम जरूरी है।"),P("You want 128 GB without paying for more RAM just to get more storage.","128 GB चाहिए और उसके लिए ज़्यादा RAM खरीदना नहीं चाहते।")],
 skip=[P("You read fine text often and want the F36’s FHD+ AMOLED instead of HD+ LCD.","छोटे अक्षर ज्यादा पढ़ते हैं और HD+ LCD की जगह F36 का FHD+ AMOLED चाहिए।"),P("You take group shots and need a dedicated ultrawide camera.","ग्रुप फोटो के लिए अलग अल्ट्रावाइड चाहिए।")],
 rivals=[("f36-5g",P("Compare for the FHD+ AMOLED and main-camera OIS.","FHD+ AMOLED और मुख्य कैमरे के OIS के लिए देखें।")),("under-15000/iqoo-z10-lite-5g",P("Compare if you prefer a 15 W bundled charger and similar stated battery capacity.","लगभग उतनी ही बताई बैटरी के साथ बॉक्स में 15 W चार्जर चाहिए तो देखें।"))],
 box=(R70E,P("The Spotlight Blue 4 GB / 128 GB box list includes a USB-C cable but no wall charger.",
            "Spotlight Blue 4 GB / 128 GB की बॉक्स सूची में USB-C केबल है, वॉल चार्जर नहीं।")),ip=("IP54",IP54),
 update=(P("Samsung announced six years of OS and security updates at launch.",
           "Samsung ने लॉन्च पर छह साल के OS और सुरक्षा अपडेट बताए।"),N70E),
 faqs=[(P("Does 6 GB RAM give more storage?","क्या 6 GB RAM से स्टोरेज बढ़ता है?"),P("No. Both the 4 GB and 6 GB variants have 128 GB. Only physical RAM differs.","नहीं। 4 और 6 GB दोनों में 128 GB है। सिर्फ़ असली RAM का फर्क है।"),N70E),(P("Does IP54 mean waterproof?","क्या IP54 वॉटरप्रूफ है?"),P("No. The rating is for dust and splashes, not immersion.","नहीं। यह धूल और छींटों के लिए है, पानी में डुबाने के लिए नहीं।"),F70E),(P("Does the second camera take ultrawide photos?","क्या दूसरा कैमरा अल्ट्रावाइड फोटो लेता है?"),P("Samsung lists a 50 MP main and a 2 MP secondary, not an ultrawide.","Samsung 50 MP मुख्य और 2 MP दूसरा कैमरा बताता है, अल्ट्रावाइड नहीं।"),F70E)]),
}


def transform(html, model, hindi=False, *, record=None, rival_records=None):
    if model=="a56-5g":
        if not hindi:
            raise ValueError("The English A56 is already complete")
        return galaxy_a(html,"56",True)
    d,i=(M[model] if record is None else record),int(hindi)
    source=d["src"]
    lab=P("Original source","मूल स्रोत")[i]
    ref=sourced(lab,source)
    net=d.get("network","5G")
    h1=grab(r'<h1\b[^>]*>.*?</h1>',html)
    names=P(("Display","Battery","Cameras","Processor"),("स्क्रीन","बैटरी","कैमरा","प्रोसेसर"))[i]
    model_id=f'{escape(d["id"])} · ' if d.get("id") else ""
    hero='<section class="cw-final-section cw-final-overview">'+h1+f'<p class="cw-final-identity"><strong>{model_id}{P("India "+net+" model","भारत का "+net+" मॉडल")[i]}</strong> · {ref}</p><p><strong>{P("Verdict","फैसला")[i]}:</strong> {d["verdict"][i]}</p>'+highlights(list(zip(names,[x[i] for x in d["facts"]])))+'</section>'
    decision='<section id="buyer-verdict" class="cw-decision-lens"><h2>'+P("Who should buy it, and who should skip it?","किसके लिए सही है?")[i]+'</h2><div class="cw-final-decisions">'
    for key,name in (("buy",P("Buy it if","लें अगर")),("skip",P("Skip it if","न लें अगर"))):
        decision+=f'<article><h3>{name[i]}</h3><ul>'+''.join(f'<li>{x[i]}</li>' for x in d[key])+'</ul></article>'
    decision+='</div></section>'
    retail=section(html,"buyer-retailers") if 'id="buyer-retailers"' in html else grab(r'<section><h2>(?:Check retailer listings|विक्रेता पर देखें)</h2>.*?</section>',html)
    stores=_stores_class(retail)
    if 'id="buyer-retailers"' not in stores:
        stores=stores.replace('<section>','<section id="buyer-retailers" class="cw-final-section">',1)
    if d.get("exact"):
        url,name=d["exact"]
        stores=stores.replace('</div>',sourced(P("Flipkart listing: ","Flipkart: ")[i]+name,url)+'</div>',1)
    if model == "f05":
        observation = P(
            "Flipkart listing price: ₹6,499 for Twilight Blue, 4 GB / 64 GB. Stock and delivery PIN were not checked.",
            "Flipkart की लिस्टिंग में Twilight Blue (4 GB / 64 GB) ₹6,499 दिखा। स्टॉक और डिलीवरी PIN की जाँच नहीं की।",
        )[i]
        checked = P("20 Dec 2026","20 दिसंबर 2026")[i]
        source = R+"samsung-galaxy-f05-twilight-blue-64-gb/p/itm84a914081ab93?pid=MOBH4GTXZ9ZRQ3SU"
        dated = f'<p class="mobile-fact-small">{observation} <time datetime="2026-12-20">{checked}</time> · {sourced(P("Exact listing","सही वेरिएंट की लिस्टिंग")[i],source)}</p>'
        if '</section>' not in stores:
            raise ValueError("Galaxy F05 retailer section not found")
        stores = stores.rsplit('</section>',1)[0]+dated+'</section>'
    s=replace_once(html,retail,"")
    if 'id="buyer-variants"' in s:
        v=section(s,"buyer-variants")
        s=replace_once(s,v,"")
    else:
        v=f'<section id="buyer-variants" class="cw-final-section"><h2>{P("Choose an India variant","भारत का वेरिएंट चुनें")[i]}</h2><p>{escape(d["variants"])} · {ref}</p></section>'
    box=grab(r'<details class="cw-phone-box" id="box-and-protection">.*?</details>',s)
    s=replace_once(s,box,"")
    if '<section id="buyer-comparison">' in s:
        s=replace_once(s,section(s,"buyer-comparison"),"")
    s=re.sub(r'<section class="cw-decision-lens"[^>]*>.*?</section>',"",s,flags=re.S)
    s=re.sub(r'<section><h2>(?:Key documented facts|Buyer FAQ)</h2>.*?</section>',"",s,flags=re.S)
    s=re.sub(r'<p class="(?:lead|cw-summary)">.*?</p>',"",s,count=2,flags=re.S)
    s=re.sub(r'<figure\b[^>]*><img src="/assets/phone-illustrations/original-generic-phone\.svg"[^>]*><figcaption[^>]*>Illustration · not a photo of this model</figcaption></figure>',"",s)
    if model=="f70-pro-5g":
        # This legacy media report is not an India OEM or exact retailer record.
        s=re.sub(r'<p class="mobile-fact-note" id="india-launch-price">.*?</p>',"",s,count=1,flags=re.S)
    if record is not None:
        s=re.sub(r'<section><h2>Manufacturer-listed India configurations</h2>.*?</section>',"",s,flags=re.S)
        s=re.sub(r'(<section><h2>)(?:Compare before buying|Compare this phone with others|इस मॉडल की तुलना करें)(</h2>)',
                 lambda m:m[1]+P("Open comparison tools","तुलना के टूल खोलें")[i]+m[2],s)
    photo_name=d.get("photo") or ("samsung-galaxy-a57-5g.jpg" if model=="a57-5g" else "")
    if photo_name and not hindi:
        photo=grab(r'<figure><img src="/assets/phone-photos/'+re.escape(photo_name)+r'".*?</figure>',s)
        s=replace_once(s,h1,hero)
        s=replace_once(s,photo,photo+decision+v+stores)
    else:
        s=replace_once(s,h1,hero+decision+v+stores)
    s=re.sub(r'(<div class="cw-spec-sheet">)<div class="spec-tiles">.*?(?=<div class="spec-badges">|<div class="spec-sheet">)',r'\1',s,count=1,flags=re.S)
    start=s.index('<div class="spec-sheet">')
    end=s.index('</section></div></div>',start)+len('</section></div>')
    s=s[:start]+'<details class="cw-final-section"><summary>'+P("Open full specifications","पूरे स्पेसिफिकेशन खोलें")[i]+'</summary>'+s[start:end]+'</details>'+s[end:]
    comp='<section id="buyer-comparison" class="cw-final-section"><h2>'+P("Compare two alternatives","दो विकल्प भी देखें")[i]+'</h2><ul>'
    for slug,why in d["rivals"]:
        name,url,*explicit_route=(RIVALS if rival_records is None else rival_records)[slug]
        if explicit_route:
            route = explicit_route[0]
        elif slug.startswith("/phones/"):
            route = ("/hi" if hindi else "") + slug
        else:
            route = "/phones/"+slug+"/" if "/" in slug else ("/hi/phones/" if hindi else "/phones/")+"samsung-galaxy-"+slug+"/"
        comp+=f'<li>{sourced(name,route)}: {why[i]} {sourced(lab,url)}.</li>'
    comp+='</ul></section>'
    boxref,contents=d["box"]
    ownership=f'<details class="cw-phone-box" id="box-and-protection"><summary>{P("Box contents and protection","बॉक्स का सामान और सुरक्षा")[i]}</summary><p>{contents[i]} {sourced(lab,boxref)}.</p>'
    if d.get("ip"):
        code, plain, *ip_sources=d["ip"]
        ip_ref=sourced(lab,ip_sources[0]) if ip_sources else ref
        ownership+=f'<p><strong>{code}:</strong> {plain[i]} {ip_ref}.</p>'
    if d.get("update"):
        update_copy,update_src=d["update"]
        ownership+=f'<p><strong>{P("Software support","सॉफ्टवेयर अपडेट")[i]}:</strong> {update_copy[i]} {sourced(lab,update_src)}.</p>'
    ownership+='</details>'
    qa='<section id="buyer-faq" class="cw-final-section"><h2>'+P("Buyer FAQs","खरीदने से पहले सवाल")[i]+'</h2>'
    qa+=''.join(faq(q[i],a[i]+f' {sourced(lab,u)}.') for q,a,u in d["faqs"])+'</section>'
    pos=s.index('<section class="browse-more" id="browse-more"')
    return s[:pos]+comp+ownership+qa+s[pos:]

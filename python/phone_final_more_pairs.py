"""Buyer guidance for the scoped OnePlus, OPPO, realme and Redmi routes."""
import re
from html import escape

from python.phone_final_flagships import P, _stores_class, transform as standard
from python.phone_final_g45 import grab, highlights, replace_once, section, sourced
from python.phone_final_midrange import _decision, _open, _two_stores
from python.phone_final_next import faq
from python.phone_final_premium import model as premium

N6="https://www.oneplus.in/n6-lite/specs"
NORD="https://www.oneplus.in/nord-4/specs"
FIND="https://www.oppo.com/in/smartphones/series-find-x/find-x9/specs/"
P4="https://www.realme.com/in/realme-p4-lite-5g/specs"
R13="https://www.mi.com/in/product/redmi-13-5g/specs/"
OP13="https://www.oneplus.in/13/specs"
R13R="https://www.oneplus.in/13r/specs"
RENO="https://www.oppo.com/in/smartphones/series-reno/reno16/specs/"
Z10="https://www.iqoo.com/in/products/param/z10-lite-5g"

DATA={
"oneplus-n6-lite":dict(code=None,network="4G",src=N6,variants="4 GB RAM + 64 GB",
verdict=P("Choose the N6 Lite for basic 4G use, a large battery and a separate memory-card slot, not for 5G.","रोज़मर्रा के 4G काम, बड़ी बैटरी और अलग मेमोरी कार्ड स्लॉट चाहिए तो N6 Lite देखें। यह 5G फोन नहीं है।"),
facts=[P("6.75-inch HD+ LCD, up to 120 Hz","6.75 इंच HD+ LCD, 120 Hz तक"),P("7,000 mAh typical; up to 15 W wired","7,000 mAh सामान्य क्षमता; 15 W तक वायर्ड"),P("13 MP rear + 5 MP front; 50 MP mode is upscaled","13 MP पीछे + 5 MP आगे; 50 MP मोड सॉफ़्टवेयर से"),P("Unisoc T7250","Unisoc T7250")],
buy=[P("You mostly call, message and use basic apps over 4G.","ज़्यादातर कॉल, मैसेज और साधारण ऐप 4G पर इस्तेमाल करते हैं।"),P("You keep music or videos on a memory card and need both SIM slots free.","गाने या वीडियो मेमोरी कार्ड पर रखते हैं और दोनों SIM स्लॉट इस्तेमाल करते हैं।")],
skip=[P("You need mobile 5G. It does not support 5G.","मोबाइल पर 5G चाहिए। इसमें 5G नहीं है।"),P("You need more than 4 GB physical RAM or mostly charge in short breaks.","4 GB से ज़्यादा फिजिकल RAM चाहिए या छोटे ब्रेक में जल्दी चार्ज करना है।")],
rivals=[("realme-p4-lite-5g","realme P4 Lite 5G",P4,P("A 5G alternative with the same stated typical battery capacity.","उतनी ही बताई सामान्य बैटरी के साथ 5G विकल्प।")),("under-15000/iqoo-z10-lite-5g","iQOO Z10 Lite 5G",Z10,P("Compare if you need 5G and a separate 128 GB version.","5G और 128 GB वाला वेरिएंट चाहिए तो देखें (अंग्रेज़ी)।"))],
faqs=[(P("Do two SIMs and microSD fit together?","क्या दो SIM और मेमोरी कार्ड साथ लगते हैं?"),P("Yes. The India specification lists a dedicated card slot supporting up to 2 TB.","हाँ। भारत की स्पेसिफिकेशन में 2 TB तक का अलग मेमोरी कार्ड स्लॉट है।")),(P("Does 50 MP mode mean a 50 MP rear sensor?","क्या 50 MP मोड का मतलब पीछे 50 MP सेंसर है?"),P("No. OnePlus lists a native 13 MP sensor and software upscaling for the higher-resolution mode.","नहीं। असली सेंसर 13 MP का है। बड़े रिज़ॉल्यूशन वाला मोड सॉफ़्टवेयर से बनता है।")),(P("Is the 15 W adapter confirmed in the box?","क्या बॉक्स में 15 W का अडैप्टर पक्का है?"),P("OnePlus lists a charger, but the India box list does not specify its wattage. The handset supports 15 W input and up to 5 W wired reverse charging.","OnePlus बॉक्स में चार्जर बताता है, लेकिन उसका वॉटेज नहीं। फोन 15 W इनपुट और 5 W तक वायर्ड रिवर्स चार्जिंग सपोर्ट करता है।"))]),
"oneplus-nord-4":dict(code=None,src=NORD,variants="8 GB + 128 GB / 8 GB + 256 GB / 12 GB + 256 GB",
verdict=P("Choose the Nord 4 for an aluminum unibody, quick wired top-ups and OnePlus’s published update commitment, not for camera zoom.","एल्युमिनियम बॉडी, तेज़ वायर्ड चार्जिंग और OnePlus के बताए लंबे अपडेट चाहिए तो Nord 4 देखें, लंबे ज़ूम के लिए नहीं।"),
facts=[P("6.74-inch 2772 × 1240 AMOLED, up to 120 Hz","6.74 इंच 2772 × 1240 AMOLED, 120 Hz तक"),P("5,500 mAh typical equivalent, 100 W wired","5,500 mAh सामान्य समतुल्य, 100 W वायर्ड"),P("50 MP main with OIS + 8 MP ultrawide","50 MP मुख्य OIS के साथ + 8 MP अल्ट्रावाइड"),P("Snapdragon 7+ Gen 3","Snapdragon 7+ Gen 3")],
buy=[P("You want an aluminum unibody and the India 100 W charger supplied in the standard pack.","एल्युमिनियम बॉडी और भारतीय पैक में 100 W चार्जर चाहिए।"),P("You plan to keep it and value four Android OS generations and six years of security patches as announced.","फोन लंबे समय रखेंगे और घोषित चार Android पीढ़ियाँ व छह साल के सिक्योरिटी पैच मायने रखते हैं।")],
skip=[P("You regularly shoot portraits from a distance and need a separate telephoto lens.","दूर से पोर्ट्रेट लेते हैं और अलग टेलीफ़ोटो लेंस चाहिए।"),P("You want immersion protection, not the IP65 water-jet laboratory rating.","IP65 के पानी की धार वाले लैब टेस्ट से आगे पानी में डुबाने की रेटिंग चाहिए।")],
rivals=[("oneplus-13r","OnePlus 13R",R13R,P("Compare if you want a dedicated 2× lens and are fine with a lower wired charging limit.","अलग 2× लेंस चाहिए और थोड़ी कम वायर्ड चार्जिंग ठीक है तो देखें।")),("oneplus-13","OnePlus 13",OP13,P("Compare if wireless charging or a longer native lens matters more.","वायरलेस चार्जिंग या लंबा असली ज़ूम ज़्यादा ज़रूरी हो तो देखें।"))],
faqs=[(P("Are the two storage sizes equally fast?","क्या दोनों स्टोरेज साइज़ की स्पीड एक जैसी है?"),P("No. OnePlus specifies UFS 3.1 for 128 GB and UFS 4.0 for 256 GB.","नहीं। OnePlus 128 GB में UFS 3.1 और 256 GB में UFS 4.0 बताता है।")),(P("What does the India box include?","भारत के बॉक्स में क्या मिलता है?"),P("OnePlus lists the 100 W adapter, USB-A to USB-C cable, case, SIM tool and pre-applied screen protector.","OnePlus 100 W अडैप्टर, USB-A से USB-C केबल, केस, SIM पिन और पहले से लगा स्क्रीन प्रोटेक्टर बताता है।")),(P("Does it have a separate optical zoom lens?","क्या अलग ऑप्टिकल ज़ूम लेंस है?"),P("No. It has a main camera with OIS and an ultrawide, not a separate telephoto.","नहीं। मुख्य कैमरे में OIS है और एक अल्ट्रावाइड है, अलग टेलीफ़ोटो नहीं है।"))]),
"oppo-find-x9-5g":dict(code="CPH2797",src=FIND,variants="12 GB + 256 GB / 16 GB + 512 GB",
verdict=P("Pick the Find X9 if you want a dedicated telephoto and a large battery in a 6.59-inch phone, not if you need a memory-card slot.","6.59 इंच के फोन में अलग टेलीफ़ोटो और बड़ी बैटरी चाहिए तो Find X9 देखें। मेमोरी कार्ड चाहिए तो दूसरा फोन देखें।"),
facts=[P("6.59-inch AMOLED, up to 120 Hz","6.59 इंच AMOLED, 120 Hz तक"),P("7,025 mAh typical / 6,840 mAh rated","7,025 mAh सामान्य / 6,840 mAh रेटेड"),P("50 MP main and dedicated 50 MP telephoto, both with OIS","50 MP मुख्य और अलग 50 MP टेलीफ़ोटो, दोनों में OIS"),P("MediaTek Dimensity 9500","MediaTek Dimensity 9500")],
buy=[P("You take portraits using optical zoom and want a smaller screen than a 6.82-inch OnePlus 13.","ऑप्टिकल ज़ूम से पोर्ट्रेट लेते हैं और 6.82 इंच वाले OnePlus 13 से छोटी स्क्रीन चाहते हैं।"),P("You use a compatible wireless charger and would benefit from the high battery capacity.","संगत वायरलेस चार्जर इस्तेमाल करते हैं और बड़ी बैटरी काम आएगी।")],
skip=[P("You need to expand the storage later with a microSD card.","बाद में microSD से स्टोरेज बढ़ाना है।"),P("You want the sharper QHD-class panel of the OnePlus 13 instead of the Find X9’s smaller display.","Find X9 की छोटी स्क्रीन के बजाय OnePlus 13 की ज़्यादा शार्प QHD-क्लास स्क्रीन चाहिए।")],
rivals=[("oneplus-13","OnePlus 13",OP13,P("Check the larger QHD-class screen and 100 W wired charging.","बड़ी QHD-क्लास स्क्रीन और 100 W वायर्ड चार्जिंग देखें।")),("india-market-demand-q3-2026/oppo-reno16-5g","OPPO Reno16 5G",RENO,P("Compare another OPPO model if your camera and battery needs differ.","कैमरा और बैटरी की ज़रूरत अलग है तो दूसरा OPPO मॉडल देखें (अंग्रेज़ी)।"))],
faqs=[(P("Is the telephoto a separate camera?","क्या टेलीफ़ोटो अलग कैमरा है?"),P("Yes. OPPO lists a dedicated 50 MP telephoto with optical stabilisation.","हाँ। OPPO अलग 50 MP टेलीफ़ोटो और ऑप्टिकल स्टेबलाइज़ेशन बताता है।")),(P("Does it support wireless charging?","क्या इसमें वायरलेस चार्जिंग है?"),P("OPPO India lists up to 50 W AIRVOOC with compatible equipment. Check the exact box before assuming a wireless charger is included.","OPPO India संगत उपकरण के साथ 50 W तक AIRVOOC बताता है। वायरलेस चार्जर बॉक्स में मानने से पहले पैक मिलाएँ।")),(P("Will a memory card expand its storage?","क्या मेमोरी कार्ड से स्टोरेज बढ़ेगा?"),P("No. Choose 256 GB or 512 GB at purchase because OPPO does not list microSD storage expansion.","नहीं। OPPO microSD नहीं बताता, इसलिए खरीदते वक्त 256 या 512 GB चुनें।"))]),
"realme-p4-lite-5g":dict(code=None,src=P4,variants="4 GB + 64 GB / 4 GB + 128 GB / 6 GB + 128 GB",
verdict=P("Choose the 5G P4 Lite for a large stated battery and a smooth HD+ screen if slow top-ups are acceptable.","बड़ी बताई बैटरी और स्मूद HD+ स्क्रीन चाहिए, और चार्जिंग ज़्यादा तेज़ होना जरूरी नहीं, तो P4 Lite 5G देखें।"),
facts=[P("6.81-inch HD+ LCD, up to 144 Hz","6.81 इंच HD+ LCD, 144 Hz तक"),P("7,000 mAh typical / 6,820 mAh rated","7,000 mAh सामान्य / 6,820 mAh रेटेड"),P("13 MP main + 5 MP front","13 MP मुख्य + 5 MP फ्रंट"),P("Dimensity 6300","Dimensity 6300")],
buy=[P("You want 5G and charge overnight rather than depending on short top-ups.","5G चाहिए और छोटे ब्रेक में नहीं, रात में चार्ज करते हैं।"),P("You want 128 GB built-in storage and can choose between 4 GB and 6 GB of real physical RAM.","128 GB स्टोरेज चाहते हैं और 4 या 6 GB फिजिकल RAM चुनना है।")],
skip=[P("You need a quicker charge than its 15 W support for short breaks.","छोटे ब्रेक में 15 W से तेज़ चार्जिंग चाहिए।"),P("You need an ultrawide camera for group or landscape shots.","ग्रुप फोटो या लैंडस्केप के लिए अल्ट्रावाइड चाहिए।")],
rivals=[("redmi-13-5g","Redmi 13 5G",R13,P("Compare for 33 W charging and a higher-resolution display.","33 W चार्जिंग और शार्प स्क्रीन चाहिए तो देखें।")),("under-15000/iqoo-z10-lite-5g","iQOO Z10 Lite 5G",Z10,P("Compare another budget 5G option with storage expansion.","स्टोरेज बढ़ाने के विकल्प वाला एक और बजट 5G फोन देखें (अंग्रेज़ी)।"))],
faqs=[(P("Does 144 Hz mean every game runs at 144 FPS?","क्या 144 Hz का मतलब हर गेम 144 FPS पर चलेगा?"),P("No. realme lists 144 Hz for supported apps. Frame rate depends on game and settings.","नहीं। realme 144 Hz सपोर्ट वाले ऐप के लिए बताता है। FPS गेम और सेटिंग पर निर्भर है।")),(P("Does the 6 GB variant add storage?","क्या 6 GB वाले में स्टोरेज भी बढ़ता है?"),P("No. Both 4/128 and 6/128 have 128 GB. The 6 GB variant only increases physical RAM.","नहीं। दोनों में 128 GB स्टोरेज है। 6 GB वाले में सिर्फ़ फिजिकल RAM बढ़ती है।")),(P("Does IP64 cover immersion?","क्या IP64 में फोन पानी में डुबा सकते हैं?"),P("No. It is a laboratory splash rating, not an immersion rating.","नहीं। यह छींटों की लैब रेटिंग है, पानी में डुबाने की नहीं।"))]),
}

def _compare(d):
    return '<section id="buyer-comparison" class="cw-final-section"><h2>Compare two alternatives</h2><ul>'+''.join(
        f'<li>{sourced(name,"/phones/"+slug+"/")}: {reason[0]} {sourced("Original source",source)}.</li>'
        for slug,name,source,reason in d["rivals"])+"</ul></section>"


def regular(markup, slug, hi=False):
    if slug=="oneplus-13r":
        if not hi: raise ValueError("English 13R already complete")
        return premium(markup,slug,True)
    if slug=="oneplus-nord-4" and not hi:
        return nord(markup)
    return standard(markup,slug,hi,record=DATA[slug])


def nord(markup):
    d=DATA["oneplus-nord-4"]
    h1=grab(r'<h1\b[^>]*>.*?</h1>',markup)
    hero=_open(markup,h1,NORD,d["verdict"][0],[x[0] for x in d["facts"]],"India 5G model")
    shopping=_decision([x[0] for x in d["buy"]],[x[0] for x in d["skip"]])
    # Keep the original deep-link target for earlier index-visible entries.
    shopping=shopping.replace('<h2>','<h2 id="nord4-verdict">',1)
    decision=grab(r'<section class="cw-decision-lens" aria-labelledby="nord4-verdict">.*?</section>',markup)
    s=replace_once(markup,decision,shopping)
    s=replace_once(s,h1,hero)
    price=section(s,"nord4-price")
    controls=_stores_class(price).replace('<section id="nord4-price">','<section id="nord4-price"><div id="buyer-retailers">',1)
    controls=controls.removesuffix("</section>")+"</div></section>"
    s=replace_once(s,price,controls)
    existing=section(s,"nord4-rivals")
    s=replace_once(s,existing,"")
    # The existing detailed comparison contains valid retailer and manufacturer links.
    s=replace_once(s,'<section class="browse-more" id="browse-more"',
       _compare(d)+'<details class="cw-final-section"><summary>See the previously documented alternatives</summary>'+
       existing+'</details><section class="browse-more" id="browse-more"')
    box=grab(r'<details class="cw-phone-box" id="box-and-protection">.*?</details>',s)
    s=replace_once(s,box,"")
    old=grab(r'<section><h2>Buyer FAQs</h2>.*?</section>',s)
    questions='<section id="buyer-faq" class="cw-final-section"><h2>Buyer FAQs</h2>'+''.join(
        faq(q[0],a[0]+" "+sourced("Original source",NORD)+".") for q,a in d["faqs"])+"</section>"
    return replace_once(s,old,'<section class="cw-final-section"><h2>Box contents and protection</h2>'+box+"</section>"+questions)


def redmi(markup):
    h1=grab(r'<h1\b[^>]*>.*?</h1>',markup)
    hero=_open(markup,h1,R13,"Pick this Redmi for a sharp Full HD+ screen and standard-pack 33 W charging, not for multiple useful rear focal lengths.",
      ("6.79-inch Full HD+ LCD, up to 120 Hz","5,030 mAh typical; 33 W wired","108 MP main + 2 MP macro","Snapdragon 4 Gen 2 AE"),"India 5G model")
    opening=_decision(("You want 128 GB of UFS 2.2 storage without needing the larger RAM option.",
                       "You prefer a sharper screen for reading small text and want the India charger supplied."),
                      ("You use group photos or landscapes and need a separate ultrawide camera.",
                       "You need two SIMs and a microSD card fitted at the same time."))
    variants='<section id="buyer-variants" class="cw-final-section"><h2>Choose an India variant</h2><p>6 GB + 128 GB or 8 GB + 128 GB. Both have the same built-in storage. '+sourced("Original source",R13)+'.</p></section>'
    old=section(markup,"buyer-verdict")
    s=replace_once(markup,old,"")
    fallback=grab(r'<figure class="mobile-fact-media"><img src="/assets/phone-illustrations/original-generic-phone.svg"[^>]*><figcaption>Illustration · not a photo of this model</figcaption></figure>',s)
    s=replace_once(s,fallback,"")
    repeated=grab(r'<section class="cw-decision-lens">.*?</section>',s)
    s=replace_once(s,repeated,"")
    repeated=grab(r'<section><h2>Key documented facts</h2>.*?</section>',s)
    s=replace_once(s,repeated,"")
    s=replace_once(s,h1,hero+opening+variants+_two_stores(markup,"Redmi 13 5G"))
    box=grab(r'<details class="cw-phone-box" id="box-and-protection">.*?</details>',s)
    s=replace_once(s,box,"")
    compare=_compare({"rivals":[("realme-p4-lite-5g","realme P4 Lite 5G",P4,("Compare if capacity matters more than screen resolution or charging power.","")),
                              ("redmi-note-14-5g","Redmi Note 14 5G","https://www.mi.com/in/product/redmi-note-14-5g/specs/",("Compare if you want an AMOLED display and main-camera OIS.",""))]})
    content='<section class="cw-final-section"><h2>Box contents and protection</h2>'+box+"</section>"
    qs=[("Does the India pack come with a charger?","Yes. Xiaomi lists a 33 W adapter, cable, SIM tool, quick start guide and warranty card."),
        ("Can you use two SIMs and microSD together?","No. The second SIM position and microSD share a slot. Xiaomi lists memory cards up to 1 TB."),
        ("Is the second rear camera an ultrawide?","No. Xiaomi lists a 2 MP macro camera beside the 108 MP main camera.")]
    f='<section id="buyer-faq" class="cw-final-section"><h2>Buyer FAQs</h2>'+''.join(faq(q,a+" "+sourced("Original source",R13)+".") for q,a in qs)+'</section>'
    return replace_once(s,'<section class="browse-more" id="browse-more"',compare+content+f+'<section class="browse-more" id="browse-more"')

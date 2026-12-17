"""Exact India buying summaries for ten existing Motorola and OnePlus routes."""
from html import escape
import re

from python.phone_final_flagships import P, transform as standard
from python.phone_final_g45 import grab, highlights, replace_once, section, sourced
from python.phone_final_midrange import _decision, _open, _two_stores
from python.signature27_page import FAQ as S27FAQ

EDGE="https://www.motorola.in/smartphones-motorola-edge-60-fusion/p?skuId=500"
SIGN="https://www.motorola.in/smartphones-motorola-signature/p?skuId=609"
S27="https://www.motorola.in/smartphones-motorola-signature-27/p?skuId=780"
S27_SCIENCE="https://www.motorola.com/in/blogs/articles/motorola-signature-27"
OP12="https://www.oneplus.in/12/specs"
OP13="https://www.oneplus.in/13/specs"
R13="https://www.oneplus.in/13r/specs"
A36="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a36-5g/"
FIND="https://www.oppo.com/in/smartphones/series-find-x/find-x9/specs/"
# Keep only these six recurring questions as expandable FAQ entries.
S27_CORE=(0,2,4,5,6,13)

DATA={
"motorola-edge-60-fusion":dict(code=None,src=EDGE,variants="8 GB + 256 GB / 12 GB + 256 GB",
verdict=P("Pick the India Edge 60 Fusion for a curved high-resolution screen and space for a memory card, not for tap-to-pay.","कर्व्ड, शार्प स्क्रीन और मेमोरी कार्ड चाहिए तो भारत वाला Edge 60 Fusion देखें। टैप करके पेमेंट करना है तो दूसरा फोन देखें।"),
facts=[P("2712 × 1220 curved pOLED, up to 120 Hz","2712 × 1220 कर्व्ड pOLED, 120 Hz तक"),P("5,500 mAh, up to 68 W wired","5,500 mAh, 68 W तक वायर्ड"),P("50 MP main with OIS + ultrawide","50 MP मुख्य OIS के साथ + अल्ट्रावाइड"),P("Dimensity 7400 (India)","Dimensity 7400 (भारत)")],
buy=[P("You like curved glass and want finer text than a basic Full HD panel.","कर्व्ड ग्लास पसंद है और साधारण Full HD स्क्रीन से शार्प टेक्स्ट चाहिए।"),P("You want portable storage for media files and a 256 GB starting configuration.","मीडिया फ़ाइलों के लिए अलग मेमोरी कार्ड और शुरू से 256 GB स्टोरेज चाहिए।")],
skip=[P("You need contactless payment on this handset: the India model lists no NFC.","इस फोन से टैप करके पेमेंट करना है: भारतीय मॉडल में NFC नहीं है।"),P("You want a flat display that is easier to match with flat screen protectors.","फ्लैट स्क्रीन चाहिए ताकि सपाट स्क्रीन प्रोटेक्टर लगाना आसान रहे।")],
rivals=[("samsung-galaxy-a36-5g","Samsung Galaxy A36 5G",A36,P("Compare a flat screen and Samsung’s published update support.","फ्लैट स्क्रीन और Samsung के बताए अपडेट देखें।")),("motorola-signature","Motorola Signature",SIGN,P("Compare if you need a separate portrait lens or wireless charging.","अलग पोर्ट्रेट लेंस या वायरलेस चार्जिंग चाहिए तो देखें।"))],
faqs=[(P("Does RAM Boost count as physical RAM?","क्या RAM Boost फिजिकल RAM है?"),P("No. RAM Boost borrows storage. Match the listing for 8 GB or 12 GB physical RAM.","नहीं। RAM Boost स्टोरेज का हिस्सा लेता है। लिस्टिंग में असली 8 या 12 GB RAM मिलाएँ।")),(P("Can it hold a memory card?","क्या मेमोरी कार्ड लग सकता है?"),P("Yes. Motorola lists expandable storage for the India model. Check the exact tray layout if you also need two SIMs.","हाँ। Motorola भारत वाले मॉडल में स्टोरेज बढ़ाने का विकल्प देता है। दो SIM भी चाहिए तो उसी पैक की ट्रे जाँचें।")),(P("Does the India model have NFC?","क्या भारत वाले फोन में NFC है?"),P("No. Do not use the specification for a different region to confirm tap-to-pay.","नहीं। टैप करके पेमेंट के लिए दूसरे देश की स्पेसिफिकेशन पर भरोसा न करें।"))]),
"motorola-signature":dict(code=None,src=SIGN,variants="12 GB + 256 GB / 16 GB + 512 GB / 16 GB + 1 TB",
verdict=P("Choose the original Signature for a lighter body, real 3× portraits and wireless charging. It is not the Signature 27.","हल्का फोन, असली 3× पोर्ट्रेट और वायरलेस चार्जिंग चाहिए तो मूल Signature देखें। यह Signature 27 नहीं है।"),
facts=[P("6.8-inch LTPO AMOLED","6.8 इंच LTPO AMOLED"),P("5,200 mAh, 90 W wired / 50 W wireless","5,200 mAh, 90 W वायर्ड / 50 W वायरलेस"),P("50 MP main and dedicated 3× optical zoom","50 MP मुख्य और अलग 3× ऑप्टिकल ज़ूम"),P("Snapdragon 8 Gen 5","Snapdragon 8 Gen 5")],
buy=[P("You take portraits and prefer a 186 g body over the heavier Signature 27.","पोर्ट्रेट लेते हैं और भारी Signature 27 के बजाय 186 ग्राम वाला फोन चाहते हैं।"),P("You want a 1 TB option for on-device videos without carrying another device.","वीडियो फोन में रखते हैं और 1 TB विकल्प चाहते हैं।")],
skip=[P("You are specifically shopping for the Signature 27’s separate action sensor.","Signature 27 वाला अलग एक्शन सेंसर ही चाहिए।"),P("You already use a long native zoom and 3× is not enough reach.","अभी लंबा असली ज़ूम इस्तेमाल करते हैं और 3× कम पड़ेगा।")],
rivals=[("new-india-mobiles/motorola-signature-27","Motorola Signature 27",S27,P("Compare for the separate EVS action sensor and higher stated battery capacity.","अलग EVS एक्शन सेंसर और बड़ी बताई बैटरी चाहिए तो देखें (अंग्रेज़ी)।")),("oneplus-13","OnePlus 13",OP13,P("Compare another 3× camera with a higher listed battery capacity.","बड़ी बताई बैटरी के साथ दूसरा 3× कैमरा देखें।"))],
faqs=[(P("Is its 100× zoom optical?","क्या इसका 100× ज़ूम ऑप्टिकल है?"),P("No. The 100× zoom number is not optical; the separate camera provides 3× optical zoom.","नहीं। 100× ऑप्टिकल नहीं है। अलग कैमरे का असली ज़ूम 3× है।")),(P("Is this the same phone as Signature 27?","क्या यह Signature 27 ही है?"),P("No. This is the 5,200 mAh Signature, using Snapdragon 8 Gen 5. Match the name before you buy.","नहीं। यह 5,200 mAh और Snapdragon 8 Gen 5 वाला Signature है। खरीदने से पहले मॉडल का नाम मिलाएँ।")),(P("Does the phone support wireless charging?","क्या वायरलेस चार्जिंग है?"),P("Yes. Motorola lists up to 50 W with compatible wireless equipment. Check the exact pack and charger separately.","हाँ। संगत उपकरण के साथ Motorola 50 W तक बताता है। पैक और चार्जर अलग से मिलाएँ।"))]),
"oneplus-12":dict(code=None,src=OP12,variants="12 GB + 256 GB / 16 GB + 512 GB",
verdict=P("Choose the 12 for real 3× optical portraits and wireless charging, if its 220 g weight suits you.","असली 3× पोर्ट्रेट और वायरलेस चार्जिंग चाहिए और 220 ग्राम ठीक है तो OnePlus 12 देखें।"),
facts=[P("6.82-inch QHD+ LTPO AMOLED, up to 120 Hz","6.82 इंच QHD+ LTPO AMOLED, 120 Hz तक"),P("5,400 mAh typical equivalent","5,400 mAh सामान्य समतुल्य क्षमता"),P("50 MP main + separate 3× optical periscope","50 MP मुख्य + अलग 3× ऑप्टिकल पेरिस्कोप"),P("Snapdragon 8 Gen 3","Snapdragon 8 Gen 3")],
buy=[P("You frame distant subjects with a real telephoto rather than digital crop alone.","दूर की चीज़ें सिर्फ़ डिजिटल क्रॉप से नहीं, अलग टेलीफ़ोटो से लेना चाहते हैं।"),P("You use a compatible AIRVOOC stand and also want 100 W wired support.","संगत AIRVOOC स्टैंड इस्तेमाल करते हैं और 100 W वायर्ड सपोर्ट भी चाहते हैं।")],
skip=[P("You want a lighter phone and can give up wireless charging and a longer zoom.","हल्का फोन चाहिए और वायरलेस चार्जिंग व लंबा ज़ूम छोड़ सकते हैं।"),P("You need immersion protection rather than the 12’s IP65 laboratory rating.","12 की IP65 लैब रेटिंग से आगे पानी में डुबाने की जाँच वाली रेटिंग चाहिए।")],
rivals=[("oneplus-13r","OnePlus 13R",R13,P("At 206 g, it is lighter, with shorter 2× optical reach and no wireless charging.","206 ग्राम में हल्का, लेकिन 2× ऑप्टिकल ज़ूम छोटा है और वायरलेस चार्जिंग नहीं है।")),("oneplus-13","OnePlus 13",OP13,P("Compare for stronger ingress protection and a larger typical battery.","धूल-पानी की बेहतर रेटिंग और बड़ी बताई बैटरी चाहिए तो देखें।"))],
faqs=[(P("Is 6× a second optical lens?","क्या 6× के लिए दूसरा ऑप्टिकल लेंस है?"),P("No. The dedicated periscope is 3× and 6× uses the sensor. It is not a second physical telephoto.","नहीं। अलग पेरिस्कोप 3× का है। 6× उसी सेंसर का इस्तेमाल करता है, दूसरा लेंस नहीं है।")),(P("Is a 100 W adapter in the India box?","क्या भारत के बॉक्स में 100 W अडैप्टर है?"),P("OnePlus lists the 100 W adapter in the India box. Check that your exact retail pack matches it.","OnePlus भारत के बॉक्स में 100 W अडैप्टर बताता है। अपना पैक मिलाएँ।")),(P("Why does OnePlus list two battery figures?","OnePlus दो बैटरी आँकड़े क्यों देता है?"),P("It uses two cells in series. OnePlus gives a 5,400 mAh typical equivalent and 5,260 mAh rated equivalent at 3.91 V.","दो सेल सीरीज़ में हैं। OnePlus 3.91 V पर 5,400 mAh सामान्य और 5,260 mAh रेटेड समतुल्य बताता है।"))]),
"oneplus-13":dict(code=None,src=OP13,variants="12 GB + 256 GB / 16 GB + 512 GB / 24 GB + 1 TB",
verdict=P("Pick the 13 for a QHD-class screen, native 3× and both wired and wireless charging; look at the 12 if those essentials already meet your needs.","QHD-क्लास स्क्रीन, असली 3× और दोनों तरह की चार्जिंग चाहिए तो 13 देखें। ये सुविधाएँ 12 में पर्याप्त हैं तो उसे भी देखें।"),
facts=[P("6.82-inch QHD+ LTPO AMOLED, up to 120 Hz","6.82 इंच QHD+ LTPO AMOLED, 120 Hz तक"),P("6,000 mAh typical equivalent, 100 W wired / 50 W wireless","6,000 mAh सामान्य समतुल्य, 100 W वायर्ड / 50 W वायरलेस"),P("50 MP main, ultrawide and dedicated 3× telephoto","50 MP मुख्य, अल्ट्रावाइड और अलग 3× टेलीफ़ोटो"),P("Snapdragon 8 Elite","Snapdragon 8 Elite")],
buy=[P("You record many clips and actually need the Black Eclipse 1 TB configuration.","बहुत वीडियो बनाते हैं और Black Eclipse वाला 1 TB विकल्प काम आएगा।"),P("You want the stronger ingress ratings compared with the OnePlus 12’s IP65.","OnePlus 12 की IP65 से बेहतर पानी-धूल रेटिंग चाहते हैं।")],
skip=[P("You only need a dedicated 3× lens and fast charging and already have a OnePlus 12.","सिर्फ़ अलग 3× लेंस और तेज़ चार्जिंग चाहिए और OnePlus 12 पहले से है।"),P("You need more optical reach than a 3× telephoto provides.","3× टेलीफ़ोटो से लंबा असली ज़ूम चाहिए।")],
rivals=[("oneplus-12","OnePlus 12",OP12,P("Compare the same native zoom tier if the newer ingress rating is not necessary.","वही असली ज़ूम चाहिए और नई पानी-धूल रेटिंग जरूरी नहीं है तो देखें।")),("oppo-find-x9-5g","OPPO Find X9 5G",FIND,P("Compare if a larger rated-by-maker battery capacity is your priority.","कंपनी की बताई बड़ी बैटरी प्राथमिकता है तो देखें।"))],
faqs=[(P("Which India variant has 1 TB?","भारत में किस वेरिएंट में 1 TB है?"),P("OnePlus pairs 1 TB with 24 GB of physical RAM in Black Eclipse. Check the seller’s exact option.","OnePlus Black Eclipse में 24 GB फिजिकल RAM के साथ 1 TB देता है। विक्रेता का विकल्प मिलाएँ।")),(P("Is the 3× lens a separate camera?","क्या 3× का अलग कैमरा है?"),P("Yes. The 3× telephoto is separate from the main and ultrawide cameras.","हाँ। 3× टेलीफ़ोटो मुख्य और अल्ट्रावाइड से अलग है।")),(P("Does IP69 mean it can stay underwater?","क्या IP69 का मतलब फोन पानी में रख सकते हैं?"),P("No. It relates to controlled water-jet testing. The separate IP68 rating has its own immersion conditions.","नहीं। यह पानी की धार के नियंत्रित टेस्ट की रेटिंग है। IP68 का पानी में डुबाने वाला टेस्ट अलग शर्तों पर है।"))]),
"oneplus-13r":dict(code=None,src=R13,variants="12 GB + 256 GB / 16 GB + 512 GB",
verdict=P("Choose the 13R for a real 2× portrait lens and long stated capacity, if you do not need wireless or a 3× periscope.","असली 2× पोर्ट्रेट और बड़ी बताई बैटरी चाहिए, लेकिन वायरलेस या 3× पेरिस्कोप नहीं चाहिए, तो 13R देखें।"),
facts=[P("6.78-inch 1.5K LTPO AMOLED, up to 120 Hz","6.78 इंच 1.5K LTPO AMOLED, 120 Hz तक"),P("6,000 mAh typical equivalent, up to 80 W wired","6,000 mAh सामान्य समतुल्य, 80 W तक वायर्ड"),P("50 MP main + 50 MP 2× telephoto and 8 MP ultrawide","50 MP मुख्य + 50 MP 2× टेलीफ़ोटो और 8 MP अल्ट्रावाइड"),P("Snapdragon 8 Gen 3","Snapdragon 8 Gen 3")],
buy=[P("You mostly take portraits and 2× optical framing suits the distance you shoot from.","ज़्यादातर पोर्ट्रेट लेते हैं और 2× ऑप्टिकल ज़ूम आपके काम आता है।"),P("You want 512 GB for offline files, with the same UFS 4.0 standard as the 256 GB variant.","ऑफलाइन फ़ाइलों के लिए 512 GB चाहिए, और 256 GB जैसा ही UFS 4.0 चाहिए।")],
skip=[P("You want a separate 3× periscope for farther subjects.","दूर की चीज़ों के लिए अलग 3× पेरिस्कोप चाहिए।"),P("You already rely on a wireless charging stand.","पहले से वायरलेस चार्जिंग स्टैंड पर निर्भर हैं।")],
rivals=[("oneplus-12","OnePlus 12",OP12,P("Compare for a dedicated 3× telephoto or 50 W wireless charging.","3× कैमरा या 50 W वायरलेस चार्जिंग चाहिए तो देखें।")),("oneplus-13","OnePlus 13",OP13,P("Compare if you want a 3× telephoto, stronger ingress protection and wireless charging.","3× लेंस, बेहतर पानी-धूल रेटिंग और वायरलेस चार्जिंग चाहिए तो देखें।"))],
faqs=[(P("Does it have a separate 2× lens?","क्या अलग 2× लेंस है?"),P("Yes. OnePlus lists a 50 MP 2× optical telephoto; it is not the 3× camera on the OnePlus 13.","हाँ। OnePlus 50 MP का 2× ऑप्टिकल टेलीफ़ोटो बताता है, 13 का 3× नहीं।")),(P("Does 512 GB have different storage technology?","क्या 512 GB का स्टोरेज प्रकार अलग है?"),P("No. Both India variants use UFS 4.0; the difference is capacity and RAM.","नहीं। दोनों भारतीय वेरिएंट UFS 4.0 हैं। अंतर क्षमता और RAM का है।")),(P("Does it support wireless charging?","क्या वायरलेस चार्जिंग है?"),P("No. OnePlus lists 80 W wired SUPERVOOC for this model.","नहीं। OnePlus इस मॉडल के लिए 80 W वायर्ड SUPERVOOC बताता है।"))]),
}

def model(markup, slug, hi=False):
    if slug=="oneplus-12" and hi:
        old=section(markup,"buyer-verdict")
        markup=replace_once(markup,old,"")
    revised=standard(markup,slug,hi,record=DATA[slug])
    if slug=="oneplus-13" and not hi:
        old=section(revised,"buyer-comparison")
        new=old.replace(">Specifications</a>",">India specification source</a>")
        revised=replace_once(revised,old,new)
    return revised

def signature27(markup):
    h1=grab(r'<h1\b[^>]*>.*?</h1>',markup)
    hero=_open(markup,h1,S27,"Choose the Signature 27 if you photograph moving subjects often and want the extra battery capacity. Compare first if you play demanding games for long sessions.",
               ("6.8-inch tandem LTPO AMOLED, up to 120 Hz","7,000 mAh typical, 90 W wired / 50 W wireless",
                "50 MP main + separate 3× telephoto and EVS Action Sensor",
                "Snapdragon 8 Elite Extreme Gen 6"),"India 5G model")
    b=_decision(("You shoot moving children, pets or sports and would use the dedicated EVS Action Sensor.",
                 "You want a 7,000 mAh typical battery without giving up wireless charging."),
                ("You play demanding games for long sessions; check the measured heating results below.",
                 "You want a lighter phone for one-handed use; this model weighs 227 g."))
    old=section(markup,"buyer-verdict")
    s=replace_once(markup,old,"")
    s=replace_once(s,h1,hero+b+_two_stores(markup,"Motorola Signature 27"))
    old_quick='<p>It is a strong pick if you want long battery life, photos of moving subjects and a very bright screen. Think twice if you mostly play heavy games for hours, take a lot of selfies or want a light phone.</p>'
    s=replace_once(s,old_quick,"")
    start='<section aria-labelledby="signature27-faq"><h2 id="signature27-faq">More questions buyers ask</h2>'
    current=grab(re.escape(start)+r'.*?</section>',s)
    cards=re.findall(r'<details><summary>.*?</summary><p>.*?</p></details>',current,re.S)
    if len(cards)!=len(S27FAQ):
        raise ValueError("Signature 27 source FAQ changed")
    appended=''.join(f'<h3>{escape(question)}</h3><p>{escape(answer)}</p>'
                     for index,(question,answer) in enumerate(S27FAQ) if index not in S27_CORE)
    revised=start+''.join(cards[i] for i in S27_CORE)+'</section>'+(
       '<section class="cw-final-section"><h2>More on the Indian model</h2>'
       '<details><summary>See software, warranty, and other details</summary>'+appended+'</details></section>')
    return replace_once(s,current,revised)

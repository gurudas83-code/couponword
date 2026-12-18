"""Scoped buyer copy for the selected existing Galaxy and vivo India pages."""
from python.phone_final_galaxy_a import P
from python.phone_final_galaxy_more import IP68, N, transform as render
from python.phone_final_galaxy_ms import IP, S24, S25, U7, transform as render_ms

V = "https://www.vivo.com/in/products/param/"
VN = "https://vivonewsroom.in/press-release/"
T4 = V+"t4x-5g"
TP = V+"t5-pro-5g?id=829"
TX = V+"t5x"
V60 = V+"v60"
NT4 = VN+"power-that-lasts-performance-that-thrills-vivo-t4x-5g-is-here/"
NTP = VN+"designed-for-power-and-endurance-vivo-launches-the-vivo-t5-pro-with-its-biggest-ever-9020-mah-battery/"
NV60 = VN+"vivo-v60-boldly-blends-zeiss-optics-iconic-design-and-superior-performance-starting-inr-36999/"
SEC = "https://www.vivo.com/en/security"
S26 = "https://www.samsung.com/in/business/smartphones/galaxy-s/galaxy-s26-ultra-black-256gb-sm-s948bzkbins/"
S26_MAIN = "https://www.samsung.com/in/smartphones/galaxy-s26-ultra/"
NS26 = N+"samsung-india-launches-its-most-advanced-ai-phone-the-galaxy-s26-series-pre-order-now-for-exciting-offers"
IP64 = P("Dust-tight and tested for splashes, not for submersion.","धूल और छींटों से सुरक्षा की लैब जाँच है। पानी में डुबाने के लिए नहीं।")
IP69 = P("IP68 covers the specified freshwater immersion test; IP69 covers a separate water-jet test. Neither is a guarantee in a pool or at the beach.","IP68 साफ पानी में तय लैब जाँच है। IP69 अलग से तेज पानी की धार की जाँच है। पूल या समंदर में सुरक्षा की गारंटी नहीं है।")
VBOX = P("vivo India lists the wall charger, USB cable, case, pre-applied protective film and SIM eject tool.","vivo India के मुताबिक बॉक्स में चार्जर, USB केबल, केस, पहले से लगी स्क्रीन फिल्म और SIM निकालने की पिन हैं।")
QBOX = P("Do I have to buy a charger and case separately?","क्या चार्जर और केस अलग खरीदने पड़ेंगे?")
BOX_ANSWER = P("Not for the standard India pack. Check the exact seller bundle before adding accessories to your total cost.", "भारत के स्टैंडर्ड पैक के लिए नहीं। अलग से कुछ खरीदने से पहले उसी दुकानदार का बॉक्स विवरण देख लें।")
NOEXP = P("No. vivo India lists no memory-card expansion. Two SIMs do not give you a separate card slot.","नहीं। vivo India के मुताबिक मेमोरी कार्ड का विकल्प नहीं है। दो SIM के साथ अलग कार्ड स्लॉट भी नहीं है।")
QM = P("Can I add a microSD card?","क्या मेमोरी कार्ड लगा सकते हैं?")
RIVALS = {
 "s24": ("Galaxy S24",S24),
 "/phones/redmi-note-14-5g/": ("Redmi Note 14 5G","https://www.mi.com/in/product/redmi-note-14-5g/specs/"),
 "iqoo-lite-en": ("iQOO Z10 Lite 5G","https://www.iqoo.com/in/products/param/z10-lite","/phones/under-15000/iqoo-z10-lite-5g/"),
 "vivo-v80-en": ("vivo V80","https://www.vivo.com/in/products/param/v80","/phones/new-india-mobiles/vivo-v80/"),
 "s25-fe": ("Galaxy S25 FE",S25),
 "/phones/vivo-t4x-5g/": ("vivo T4x 5G",T4),
 "/phones/vivo-t5-pro-5g/": ("vivo T5 Pro 5G",TP),
 "/phones/vivo-t5x-5g/": ("vivo T5x 5G",TX),
 "/phones/vivo-v60/": ("vivo V60",V60),
}
DATA = {
 "s26-ultra":dict(src=S26,id="SM-S948B",photo="samsung-galaxy-s26-ultra.jpg",variants="12 GB + 256 GB / 12 GB + 512 GB / 16 GB + 1 TB",
 verdict=P("Buy the S26 Ultra for the built-in S Pen, Privacy Display and two dedicated optical zoom choices if a 214 g, 6.9-inch phone suits you.","अंदर लगा S Pen, Privacy Display और दो अलग ऑप्टिकल ज़ूम कैमरे चाहिए तो S26 Ultra देखें, अगर 6.9 इंच और 214 ग्राम ठीक हैं।"),
 facts=[P("6.9-inch QHD+ 120 Hz Dynamic AMOLED 2X","6.9 इंच QHD+ 120 Hz Dynamic AMOLED 2X"),P("5,000 mAh typical; up to 60 W wired","5,000 mAh सामान्य क्षमता; 60 W तक वायर्ड"),P("200 MP main; separate 3× and 5× telephotos","200 MP मुख्य; 3× और 5× के अलग टेलीफोटो"),P("Snapdragon 8 Elite Gen 5 for Galaxy","Snapdragon 8 Elite Gen 5 for Galaxy")],
 buy=[P("You annotate documents or take quick handwritten notes and will use the built-in pen regularly.","दस्तावेज़ पर निशान लगाते हैं या हाथ से छोटे नोट लिखते हैं और S Pen अक्सर काम आएगा।"),P("You use a real optical camera at both intermediate and longer distances rather than treating 100× digital zoom as optical.","पास और कुछ ज्यादा दूर, दोनों के लिए अलग ऑप्टिकल ज़ूम चाहते हैं। 100× डिजिटल को ऑप्टिकल नहीं मानते।")],
 skip=[P("You prefer the 167 g Galaxy S24 for everyday one-handed use.","रोज एक हाथ से चलाने के लिए 167 g वाला Galaxy S24 पसंद है।"),P("You would never use Privacy Display or S Pen and only need one optical telephoto; compare the S25 FE.","Privacy Display या S Pen इस्तेमाल नहीं करेंगे और एक ऑप्टिकल टेलीफोटो काफी है, तो S25 FE से तुलना करें।")],
 rivals=[("s24",P("Compare for much smaller, lighter handling with a separate 3× lens.","छोटे और हल्के फोन में अलग 3× कैमरा चाहिए तो देखें।")),("s25-fe",P("Compare for a large AMOLED and optical zoom without an integrated pen.","बड़ी AMOLED और ऑप्टिकल ज़ूम चाहिए लेकिन अंदर लगा पेन जरूरी नहीं, तो देखें।"))],
 box=(S26_MAIN,P("Samsung India does not include a travel adapter in the reviewed pack. Check the exact listing for any case or seller bundle.","देखे गए Samsung India पैक में चार्जर नहीं है। केस या बंडल के लिए उसी लिस्टिंग का बॉक्स विवरण देखें।")),ip=("IP68",IP68,IP),update=(U7,NS26),
 faqs=[(P("Does Privacy Display block every viewing angle?","क्या Privacy Display हर कोण से स्क्रीन छिपाता है?"),P("No. Turning it on limits side visibility in supported situations; it does not hide the screen from every angle.","नहीं। चालू होने पर कुछ स्थितियों में किनारे से कम दिखता है। यह हर कोण से स्क्रीन नहीं छिपाता।"),S26_MAIN),(P("Which zoom levels are optical?","कौन-से ज़ूम ऑप्टिकल हैं?"),P("Samsung lists separate 3× and 5× optical zoom. The 10× setting is optical-quality crop, not a separate 10× lens.","Samsung अलग 3× और 5× ऑप्टिकल ज़ूम बताता है। 10× सेंसर क्रॉप है, अलग 10× लेंस नहीं।"),S26),(P("What security end date is listed for the 256 GB India unit?","भारत वाले 256 GB मॉडल में सिक्योरिटी अपडेट कब तक बताए हैं?"),P("Samsung India lists 28 February 2033 for SM-S948BZKBINS.","Samsung India ने SM-S948BZKBINS के लिए 28 फ़रवरी 2033 लिखी है।"),S26)]),
 "vivo-t4x-5g":dict(src=T4,id="",variants="6 GB + 128 GB / 8 GB + 128 GB / 8 GB + 256 GB",
 verdict=P("Choose the T4x if a large battery and built-in 256 GB option matter more than AMOLED or stronger water protection.","बड़ी बैटरी और 256 GB का विकल्प पहले आते हैं तो T4x देखें। AMOLED या ज्यादा पानी से सुरक्षा चाहिए तो दूसरे फोन देखें।"),
 facts=[P("6.72-inch FHD+ LCD, not AMOLED; 120 Hz","6.72 इंच FHD+ LCD, 120 Hz"),P("6,500 mAh typical / 6,360 mAh rated · 44 W","6,500 mAh सामान्य / 6,360 mAh रेटेड · 44 W"),P("50 MP main and 2 MP bokeh; 8 MP front","50 MP मुख्य और 2 MP बोकेह; 8 MP फ्रंट"),P("MediaTek Dimensity 7300","MediaTek Dimensity 7300")],
 buy=[P("You want FHD+ for small text without paying for the T5 Pro’s AMOLED features.","छोटा टेक्स्ट साफ पढ़ना है, लेकिन T5 Pro की AMOLED जरूरी नहीं है।"),P("You keep video offline and can choose the 256 GB version up front instead of relying on a memory card.","वीडियो ऑफलाइन रखते हैं और बाद में कार्ड लगाने की जगह अभी 256 GB चुन सकते हैं।")],
 skip=[P("You want better documented immersion protection; compare the T5x’s IP68 and IP69 tests.","पानी में डुबाने की दर्ज रेटिंग चाहिए तो T5x की IP68 और IP69 जाँच देखें।"),P("You want a dedicated optical zoom lens rather than a bokeh sensor.","बोकेह सेंसर की जगह अलग ऑप्टिकल ज़ूम कैमरा चाहिए।")],
 rivals=[("/phones/redmi-note-14-5g/",P("Compare if you want AMOLED, ultrawide, or OIS on the main camera.","AMOLED, अल्ट्रावाइड या मुख्य कैमरे में OIS चाहिए तो देखें।")),("iqoo-lite-en",P("Compare if you want 5G and are happy with 6,000 mAh typical and 15 W charging.","5G चाहिए और 6,000 mAh सामान्य बैटरी व 15 W चार्जिंग काफी हैं तो देखें।"))],
 box=(T4,VBOX),ip=("IP64",IP64,T4),update=(P("vivo announced two years of Android updates and three years of security patches at launch.","vivo ने लॉन्च पर दो साल Android अपडेट और तीन साल सिक्योरिटी पैच बताए थे।"),NT4),
 faqs=[(QBOX,BOX_ANSWER,T4),(QM,NOEXP,T4),(P("Is 6,500 mAh the rated minimum?","क्या 6,500 mAh रेटेड क्षमता है?"),P("No. 6,500 mAh is typical and 6,360 mAh is rated. Neither figure is a runtime result.","नहीं। 6,500 mAh सामान्य और 6,360 mAh रेटेड क्षमता है। इससे फोन कितने घंटे चलेगा, तय नहीं होता।"),T4),(P("Which variants shoot rear 4K?","क्या पीछे के कैमरे से 4K वीडियो बनता है?"),P("vivo lists 4K recording at 30 fps on the 6 GB and 8 GB RAM versions.","vivo 6 GB और 8 GB RAM वाले वेरिएंट में 4K वीडियो 30 fps तक बताता है।"),"https://www.vivo.com/in/products/t4x-5g")]),
 "vivo-t5-pro-5g":dict(src=TP,id="",variants="8 GB + 128 GB / 8 GB + 256 GB / 12 GB + 256 GB",
 verdict=P("Pick the T5 Pro for the 9,020 mAh typical battery and 90 W charging if you can manage a large phone and do not need an ultrawide lens.","9,020 mAh सामान्य बैटरी और 90 W चार्जिंग चाहिए तो T5 Pro देखें, अगर बड़ा फोन ठीक है और अल्ट्रावाइड नहीं चाहिए।"),
 facts=[P("6.83-inch 1.5K AMOLED, up to 144 Hz in supported apps","6.83 इंच 1.5K AMOLED, सपोर्ट वाले ऐप में 144 Hz तक"),P("9,020 mAh typical / 8,820 mAh rated · 90 W","9,020 mAh सामान्य / 8,820 mAh रेटेड · 90 W"),P("50 MP Sony IMX882 main with OIS; 32 MP front","50 MP Sony IMX882 मुख्य, OIS के साथ; 32 MP फ्रंट"),P("Snapdragon 7s Gen 4","Snapdragon 7s Gen 4")],
 buy=[P("You want more stated battery capacity than the T5x and a 90 W rather than 44 W charging ceiling.","T5x से ज्यादा बताई बैटरी और 44 W की जगह 90 W तक चार्जिंग चाहिए।"),P("You want a stabilised main camera and a sharp AMOLED screen for watching video.","मुख्य कैमरे में OIS और वीडियो के लिए साफ AMOLED स्क्रीन चाहिए।")],
 skip=[P("You take group photos in cramped spaces and need a dedicated ultrawide, not a bokeh camera.","कम जगह में ग्रुप फोटो लेते हैं और बोकेह के बजाय अलग अल्ट्रावाइड चाहिए।"),P("You store more than 256 GB locally and want to add a memory card later.","256 GB से ज्यादा फाइलें रखते हैं और बाद में मेमोरी कार्ड लगाना चाहते हैं।")],
 rivals=[("/phones/vivo-t5x-5g/",P("Compare if a 120 Hz LCD and 44 W are acceptable.","120 Hz LCD और 44 W चार्जिंग ठीक है तो देखें।")),("/phones/vivo-v60/",P("Compare if a 3× telephoto and an ultrawide matter more than maximum stated battery capacity.","सबसे बड़ी बैटरी से ज्यादा 3× टेलीफोटो और अल्ट्रावाइड चाहिए तो देखें।"))],
 box=(TP,VBOX),ip=("IP68 / IP69",IP69,TP),update=(P("vivo announced three OS generations and five years of security updates.","vivo ने तीन OS अपग्रेड और पाँच साल के सिक्योरिटी अपडेट बताए हैं।"),NTP),
 faqs=[(QBOX,BOX_ANSWER,TP),(P("Will every game run at 144 fps?","क्या हर गेम 144 fps चलेगा?"),P("No. 144 Hz is a screen refresh ceiling in supported apps. It is not a guaranteed game frame rate.","नहीं। 144 Hz सपोर्ट वाले ऐप में स्क्रीन की अधिकतम रिफ्रेश दर है। गेम की FPS की गारंटी नहीं है।"),"https://www.vivo.com/in/products/t5-pro-5g"),(P("Does it have a separate ultrawide?","क्या इसमें अलग अल्ट्रावाइड है?"),P("No. vivo lists a 50 MP main and a 2 MP bokeh camera, not an ultrawide.","नहीं। vivo ने 50 MP मुख्य और 2 MP बोकेह कैमरा बताया है, अल्ट्रावाइड नहीं।"),TP)]),
 "vivo-t5x-5g":dict(src=TX,id="",variants="6 GB + 128 GB / 8 GB + 128 GB / 8 GB + 256 GB",
 verdict=P("Pick the T5x for a larger battery than the T4x plus documented immersion and jet tests, if an LCD and no memory-card slot suit you.","T4x से बड़ी बैटरी और पानी की अलग-अलग लैब रेटिंग चाहिए तो T5x देखें, अगर LCD और बिना मेमोरी कार्ड के ठीक है।"),
 facts=[P("6.76-inch Full HD+ LCD, up to 120 Hz","6.76 इंच FHD+ LCD, 120 Hz तक"),P("7,200 mAh typical · 44 W","7,200 mAh सामान्य क्षमता · 44 W"),P("50 MP Sony IMX852 main + 2 MP bokeh; 32 MP front","50 MP Sony IMX852 मुख्य और 2 MP बोकेह; 32 MP फ्रंट"),P("MediaTek Dimensity 7400-Turbo","MediaTek Dimensity 7400-Turbo")],
 buy=[P("You want 7,200 mAh typical on paper without moving to the T5 Pro’s feature set.","कागज़ पर 7,200 mAh सामान्य क्षमता चाहिए, लेकिन T5 Pro के फीचर जरूरी नहीं हैं।"),P("You want documented lab-tested immersion protection rather than the T4x’s splash-only rating.","T4x की सिर्फ छींटों वाली रेटिंग की जगह पानी में डुबाने की लैब जाँच चाहिए।")],
 skip=[P("You want the T5 Pro’s AMOLED blacks and faster compatible wired charging.","T5 Pro जैसी AMOLED और तेज संगत वायर्ड चार्जिंग चाहिए।"),P("You keep a big offline library on microSD or want to expand later.","ऑफलाइन फाइलें microSD पर रखते हैं या बाद में स्टोरेज बढ़ाना चाहते हैं।")],
 rivals=[("/phones/vivo-t4x-5g/",P("Compare if the older model’s splash rating and smaller battery are enough.","पुराने मॉडल की छींटों वाली रेटिंग और छोटी बैटरी काफी है तो देखें।")),("/phones/vivo-t5-pro-5g/",P("Compare for a 1.5K AMOLED and up to 90 W.","1.5K AMOLED और 90 W तक चार्जिंग के लिए देखें।"))],
 box=(TX,VBOX),ip=("IP68 / IP69",IP69,TX),update=(P("vivo currently lists this model for monthly security releases. Its India specifications do not set an end date.","vivo अभी इसे मासिक सिक्योरिटी पैच की सूची में रखता है। भारत के स्पेक्स में अंतिम तारीख नहीं दी है।"),SEC),
 faqs=[(QBOX,BOX_ANSWER,TX),(QM,NOEXP,TX),(P("Does IP69 mean I can take it swimming?","क्या IP69 का मतलब है तैरते समय फोन ले जा सकते हैं?"),P("No. It is a controlled jet test, separate from the IP68 freshwater immersion test. Do not treat either rating as a swimming guarantee.","नहीं। यह तेज धार की लैब जाँच है, साफ पानी में डुबाने वाली IP68 जाँच से अलग। तैरने की गारंटी नहीं है।"),TX)]),
 "vivo-v60":dict(src=V60,id="",variants="8 GB + 128 GB / 8 GB + 256 GB / 12 GB + 256 GB / 16 GB + 512 GB",
 verdict=P("Pick the V60 for a separate 3× telephoto, ultrawide and autofocus selfie camera rather than for the T5 Pro’s bigger battery.","अलग 3× टेलीफोटो, अल्ट्रावाइड और ऑटोफोकस सेल्फी कैमरा आपके काम आते हैं तो V60 देखें। बड़ी बैटरी पहले आती है तो T5 Pro देखें।"),
 facts=[P("6.77-inch FHD+ AMOLED, up to 120 Hz","6.77 इंच FHD+ AMOLED, 120 Hz तक"),P("6,500 mAh typical · 90 W","6,500 mAh सामान्य क्षमता · 90 W"),P("50 MP OIS main + 50 MP 3× telephoto + 8 MP ultrawide","50 MP OIS मुख्य, 50 MP 3× टेलीफोटो और 8 MP अल्ट्रावाइड"),P("Snapdragon 7 Gen 4","Snapdragon 7 Gen 4")],
 buy=[P("You use a real 3× portrait lens and a separate ultrawide for group photos.","पोर्ट्रेट के लिए असली 3× लेंस और ग्रुप फोटो के लिए अलग अल्ट्रावाइड चाहते हैं।"),P("You want autofocus on the 50 MP selfie camera for groups at different distances.","अलग-अलग दूरी पर खड़े लोगों की ग्रुप सेल्फी के लिए 50 MP फ्रंट कैमरे में ऑटोफोकस चाहिए।")],
 skip=[P("You mostly want the 9,020 mAh battery capacity of the T5 Pro, and the extra lenses do not matter.","T5 Pro जैसी 9,020 mAh बैटरी क्षमता सबसे जरूरी है और अतिरिक्त लेंस आपके काम के नहीं हैं।"),P("You need removable storage; pick capacity up front because the V60 has no memory-card expansion.","मेमोरी कार्ड चाहिए। V60 में कार्ड नहीं लगता, इसलिए स्टोरेज खरीदते वक्त ही तय करें।")],
 rivals=[("vivo-v80-en",P("Compare for 7,200 mAh typical and UFS 3.1 instead of the V60’s UFS 2.2.","7,200 mAh सामान्य बैटरी और V60 के UFS 2.2 की जगह UFS 3.1 के लिए देखें।")),("/phones/vivo-t5x-5g/",P("Compare if you want a bigger stated battery and are happy with an LCD and no dedicated telephoto.","बड़ी बताई बैटरी चाहिए और LCD व बिना टेलीफोटो वाला कैमरा ठीक है तो देखें।"))],
 box=(V60,VBOX),ip=("IP68 / IP69",IP69,V60),update=(P("vivo India announced four years of OS updates and six years of security support.","vivo India ने चार साल OS अपडेट और छह साल सिक्योरिटी सपोर्ट बताया है।"),NV60),
 faqs=[(QBOX,BOX_ANSWER,V60),(P("Is 3× an actual optical lens?","क्या 3× का अलग ऑप्टिकल लेंस है?"),P("Yes. vivo describes the 50 MP telephoto as 3× optical. Its 10× mode is hybrid, not a separate 10× lens.","हाँ। vivo 50 MP टेलीफोटो को 3× ऑप्टिकल बताता है। 10× हाइब्रिड है, अलग 10× लेंस नहीं।"),NV60),(QM,NOEXP,V60),(P("Do all colours weigh the same?","क्या हर रंग का वजन एक जैसा है?"),P("No. vivo India lists Mist Gray at 192 g, Auspicious Gold at 200 g and Moonlit Blue at 201 g.","नहीं। vivo India के मुताबिक Mist Gray 192 g, Auspicious Gold 200 g और Moonlit Blue 201 g है।"),V60)]),
}
ROUTES = {
 f"{'hi/' if hi else ''}phones/{'samsung-galaxy-' if slug=='s26-ultra' else ''}{slug}/": (slug,hi)
 for slug in DATA for hi in (False,True) if slug!="vivo-v60" or not hi
}
ROUTES["hi/phones/samsung-galaxy-s25-fe/"] = ("s25-fe",True)


def transform(html, model, hindi=False):
    if model == "s25-fe":
        return render_ms(html,model,hindi)
    return render(html,model,hindi,record=DATA[model],rival_records=RIVALS)

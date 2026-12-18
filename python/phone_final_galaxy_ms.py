"""Sourced India buyer guidance for selected Galaxy M and S model routes."""
from python.phone_final_galaxy_a import P, UP66, QUP
from python.phone_final_galaxy_more import (
    A, F70E, IP54, IP68, N, NOBOX, R, transform as render,
)

S = "https://www.samsung.com/in/smartphones/"
M17 = S+"galaxy-m/galaxy-m17-5g-black-128gb-sm-m176bzkains/"
M17E = S+"galaxy-m/galaxy-m17e-5g-blitz-blue-128gb-sm-m076blbbins/"
M47 = S+"galaxy-m/galaxy-m47-5g-blaze-blue-128gb-sm-m476blbdins/"
S24 = "https://www.samsung.com/in/business/smartphones/galaxy-s/galaxy-s24-sm-s921bzkqins/"
S25 = S+"galaxy-s/galaxy-s25-fe-jetblack-256gb-sm-s731bzkcins/"
N17 = N+"samsung-launches-galaxy-m17-5g-with-segment-first-ois-camera-enhanced-durability-ai-features-in-india"
N17E = N+"samsung-launches-galaxy-m17e-5g-redefining-the-smartphone-experience-for-indias-young-on-the-go-generation"
N25 = N+"samsung-launches-galaxy-s25-fe-with-special-storage-upgrade-offer-in-india"
S25_DETAIL = N+"meet-samsung-galaxy-s25-fe-the-gateway-to-the-galaxy-ai-and-flagship-essentials"
N24 = N+"samsung-ushers-in-mobile-ai-era-launches-galaxy-s24-series-in-india-pre-book-now-for-exciting-offers"
IP = "https://www.samsung.com/in/support/mobile-devices/galaxy-phone-water-resistance/"
R24 = R+"samsung-galaxy-s24-5g-snapdragon-onyx-black-128-gb/p/itm3469a7107606f"
R17E = R+"samsung-galaxy-m17e-blitz-blue-128-gb/p/itm673a019f689ae"
U7 = P("Samsung announced seven OS generations and seven years of security updates, not seven years from the day you buy it.", "Samsung ने सात Android पीढ़ियों और सात साल के सिक्योरिटी अपडेट का वादा किया था। आपके खरीदने के दिन से सात साल नहीं जुड़ते।")
QSIM = P("Can I use two SIMs and a memory card together?", "क्या दो SIM और मेमोरी कार्ड एक साथ लगा सकते हैं?")
SIM = P("No. Samsung lists a hybrid slot: use the second slot for a SIM or a microSD card, not both.", "नहीं। दूसरा स्लॉट साझा है। उसमें दूसरी SIM या microSD में से एक ही लग सकती है।")
QBOX = P("Is the fast wall charger included?", "क्या फास्ट चार्जर बॉक्स में मिलता है?")
SEPARATE = P("Samsung lists the compatible fast wall charger separately. Check the exact pack for any seller bundle.", "Samsung के मुताबिक संगत फास्ट चार्जर अलग बिकता है। कोई बंडल हो तो उसी लिस्टिंग में देखें।")
S25_CHARGER = P("Samsung says the 45 W power adapter is sold separately. Check the exact listing for any seller bundle.","Samsung के मुताबिक 45 W अडैप्टर अलग बिकता है। दुकानदार का बंडल हो तो उसी लिस्टिंग में देखें।")
M17E_UPDATES = P("Samsung announced six generations of OS upgrades and six years of security updates at launch, not six new years at purchase.","Samsung ने लॉन्च पर छह Android अपग्रेड और छह साल के सिक्योरिटी अपडेट बताए थे, खरीदने से छह नए साल नहीं जुड़ते।")
IP64 = P("Dust-tight and splash-resistant in lab tests. Do not submerge it.", "लैब जाँच में धूल और छींटों से सुरक्षा है। पानी में न डुबाएँ।")
RIVALS = {
    "m17-5g": ("Galaxy M17 5G", M17),
    "m17e-5g": ("Galaxy M17e 5G", M17E),
    "m47-5g": ("Galaxy M47 5G", M47),
    "under-15000/samsung-galaxy-m36-5g": ("Galaxy M36 5G", S+"galaxy-m/galaxy-m36-5g-velvet-black-128gb-sm-m366bzkbins/"),
    "f70e-5g": ("Galaxy F70e 5G", F70E),
    "a36-5g": ("Galaxy A36 5G", A+"galaxy-a36-5g-awesome-black-128gb-sm-a366ezkjins/"),
    "s24": ("Galaxy S24", S24),
    "s25-fe": ("Galaxy S25 FE", S25),
    "s26-ultra": ("Galaxy S26 Ultra", S+"galaxy-s26-ultra/"),
}
DATA = {
 "m17-5g":dict(src=M17,id="SM-M176B",variants="4 GB + 128 GB / 6 GB + 128 GB / 8 GB + 128 GB",
 verdict=P("Pick the M17 for sharper text and a stabilised main camera rather than for the M17e’s larger battery.", "साफ टेक्स्ट और OIS वाला मुख्य कैमरा चाहिए तो M17 देखें। बड़ी बैटरी पहले आती है तो M17e देखें।"),
 facts=[P("6.7-inch FHD+ 90 Hz Super AMOLED","6.7 इंच FHD+ 90 Hz Super AMOLED"),P("5,000 mAh typical, up to 25 W","5,000 mAh सामान्य क्षमता, 25 W तक"),P("50 MP main with OIS, 5 MP ultrawide, 2 MP macro","50 MP OIS मुख्य, 5 MP अल्ट्रावाइड और 2 MP मैक्रो"),P("Exynos 1330","Exynos 1330")],
 buy=[P("You often read small text and want FHD+ rather than the M17e’s HD+ screen.","छोटा टेक्स्ट खूब पढ़ते हैं और M17e की HD+ स्क्रीन की जगह FHD+ चाहते हैं।"),P("You want OIS to steady handheld shots and an ultrawide for fitting more people in the frame.","हाथ से फोटो लेते वक्त OIS और ज्यादा लोगों को फ्रेम में लाने के लिए अल्ट्रावाइड चाहिए।")],
 skip=[P("You want a larger stated battery and can accept the M17e’s simpler camera setup.","बड़ी बताई बैटरी चाहिए और M17e का साधारण कैमरा चलता है।"),P("You need 256 GB built in; all launch RAM choices here have 128 GB.","फोन में ही 256 GB चाहिए। इसके लॉन्च वाले सभी वेरिएंट में 128 GB है।")],
 rivals=[("m17e-5g",P("Compare for more stated battery capacity if an HD+ LCD is enough.","HD+ LCD काफी है तो बड़ी बताई बैटरी के लिए देखें।")),("m47-5g",P("Compare for 45 W charging and an India 256 GB option.","45 W चार्जिंग और भारत में 256 GB के विकल्प के लिए देखें।"))],
 box=(M17,NOBOX),ip=("IP54",IP54,N17),update=(UP66,N17),
 faqs=[(QSIM,SIM,M17),(P("Does the M17 have OIS?","क्या M17 में OIS है?"),P("Yes, on the main rear camera. OIS reduces hand shake, not the movement of the subject.","हाँ, मुख्य पीछे वाले कैमरे में। OIS हाथ का हिलना घटाता है, सामने वाले की हरकत नहीं।"),N17),(P("Is this the same as the M17e?","क्या यह M17e वाला ही फोन है?"),P("No. This is SM-M176B. The M17e SM-M076B has an HD+ LCD and no rear OIS.","नहीं। यह SM-M176B है। M17e SM-M076B में HD+ LCD है और पीछे OIS नहीं है।"),M17E)]),
 "m17e-5g":dict(src=M17E,id="SM-M076B",variants="4 GB + 128 GB / 6 GB + 128 GB",exact=(R17E,"6 GB + 128 GB"),
 verdict=P("Pick the M17e for a large battery and expandable storage if you are happy with HD+ and a camera without OIS.", "बड़ी बैटरी और मेमोरी कार्ड चाहिए तो M17e देखें, अगर HD+ स्क्रीन और बिना OIS वाला कैमरा ठीक है।"),
 facts=[P("6.7-inch HD+ PLS LCD, up to 120 Hz","6.7 इंच HD+ PLS LCD, 120 Hz तक"),P("6,000 mAh typical","6,000 mAh सामान्य क्षमता"),P("50 MP main + a 2 MP depth camera; no optical stabilisation","50 MP मुख्य और 2 MP डेप्थ; पीछे OIS नहीं"),P("MediaTek Dimensity 6300","MediaTek Dimensity 6300")],
 buy=[P("You favour battery capacity over the sharper AMOLED on the M17.","M17 की ज्यादा साफ AMOLED से ज्यादा बड़ी बैटरी जरूरी है।"),P("You use only one SIM and can give the second slot to a memory card.","एक ही SIM लगाते हैं, इसलिए दूसरा स्लॉट मेमोरी कार्ड के लिए खाली है।")],
 skip=[P("You often shoot handheld in low light and want a stabilised main camera.","कम रोशनी में हाथ से फोटो लेते हैं और मुख्य कैमरे में OIS चाहिए।"),P("You use two SIMs and also need more than the 128 GB built-in storage.","दो SIM लगाते हैं और 128 GB से ज्यादा स्टोरेज भी चाहिए।")],
 rivals=[("m17-5g",P("Compare for FHD+ AMOLED and a main camera with OIS.","FHD+ AMOLED और OIS वाले मुख्य कैमरे के लिए देखें।")),("f70e-5g",P("Compare the same stated battery capacity and the two India RAM options before buying.","खरीदने से पहले बराबर बताई बैटरी और भारत वाले दोनों RAM विकल्प मिलाएँ।"))],
 box=(M17E,NOBOX),ip=("IP54",IP54,M17E),update=(M17E_UPDATES,N17E),
 faqs=[(QSIM,SIM,M17E),(P("Does its main camera have OIS?","क्या मुख्य कैमरे में OIS है?"),P("No. Samsung lists no optical stabilisation for the rear camera. The 2 MP unit is a depth camera.","नहीं। Samsung India के स्पेक्स में पीछे OIS नहीं है। 2 MP वाला डेप्थ कैमरा है।"),M17E),(P("Does 6 GB RAM add file storage?","6 GB RAM से फाइलों की जगह बढ़ती है?"),P("No. Both Indian options have 128 GB built in; the extra physical RAM is for running apps.","नहीं। दोनों में 128 GB स्टोरेज है। ज्यादा RAM ऐप चलाने के काम आती है।"),N17E)]),
 "m47-5g":dict(src=M47,id="SM-M476B",variants="6 GB + 128 GB / 8 GB + 128 GB / 8 GB + 256 GB",
 verdict=P("Pick the M47 for a large battery and 45 W charging with an AMOLED display, if 206 g and a hybrid slot are acceptable.", "बड़ी बैटरी, 45 W चार्जिंग और AMOLED चाहिए तो M47 देखें, अगर 206 ग्राम वजन और साझा SIM स्लॉट ठीक हैं।"),
 facts=[P("6.7-inch FHD+ 120 Hz Super AMOLED","6.7 इंच FHD+ 120 Hz Super AMOLED"),P("6,000 mAh typical, up to 45 W","6,000 mAh सामान्य क्षमता, 45 W तक"),P("50 MP OIS main, 5 MP ultrawide, 2 MP macro","50 MP OIS मुख्य, 5 MP अल्ट्रावाइड और 2 MP मैक्रो"),P("Snapdragon 6 Gen 3","Snapdragon 6 Gen 3")],
 buy=[P("You want more stated battery capacity than the M17 without switching to an HD+ LCD.","M17 से बड़ी बताई बैटरी चाहिए, लेकिन HD+ LCD पर नहीं जाना है।"),P("You use two SIMs and can choose 256 GB instead of depending on the shared slot.","दो SIM चलाते हैं और साझा स्लॉट पर निर्भर रहने की जगह 256 GB ले सकते हैं।")],
 skip=[P("You regularly take group shots and want more resolution from an ultrawide than the 5 MP camera here.","ग्रुप फोटो खूब लेते हैं और यहाँ के 5 MP से ज्यादा रिज़ॉल्यूशन का अल्ट्रावाइड चाहिए।"),P("You need a phone rated for immersion, not just splashes.","पानी में डुबाने की रेटिंग चाहिए, सिर्फ छींटों से सुरक्षा नहीं।")],
 rivals=[("under-15000/samsung-galaxy-m36-5g",P("Compare if you prefer the lighter 197 g handling and can live with 25 W charging.","197 ग्राम का हल्का फोन पसंद है और 25 W चार्जिंग चलती है तो देखें।")),("a36-5g",P("Compare for an 8 MP ultrawide and the A36’s separate IP67 rating.","8 MP अल्ट्रावाइड और A36 की IP67 रेटिंग के लिए देखें।"))],
 box=(M47,SEPARATE),ip=("IP64",IP64,IP),update=(UP66,M47),
 faqs=[(QSIM,SIM,M47),(QBOX,SEPARATE,M47),(P("Can the main camera record 4K?","क्या मुख्य कैमरा 4K वीडियो रिकॉर्ड करता है?"),P("Samsung lists rear recording up to 4K at 30 fps.","Samsung पीछे के कैमरे से 4K में 30 fps तक की रिकॉर्डिंग बताता है।"),M47)]),
 "s24":dict(src=S24,id="SM-S921B / SM-S921E",variants="SM-S921B: 8 GB + 128 / 256 / 512 GB; SM-S921E: 8 GB + 128 / 256 GB",exact=(R24,"SM-S921EZKIINS · 8 GB + 128 GB"),photo="samsung-galaxy-s24.jpg",
 verdict=P("Pick the compact Galaxy S24 for a separate 3× camera at 167 g. Match the India model number before buying: the two chips are not interchangeable descriptions.", "167 ग्राम में छोटा फोन और अलग 3× कैमरा चाहिए तो Galaxy S24 देखें। खरीदने से पहले मॉडल नंबर मिलाएँ: दोनों वेरिएंट में एक ही चिप नहीं है।"),
 facts=[P("6.2-inch FHD+ up to 120 Hz Dynamic AMOLED 2X","6.2 इंच FHD+ 120 Hz तक Dynamic AMOLED 2X"),P("4,000 mAh typical","4,000 mAh सामान्य क्षमता"),P("50 MP OIS main, 12 MP ultrawide, 10 MP 3× telephoto","50 MP OIS मुख्य, 12 MP अल्ट्रावाइड और 10 MP 3× टेलीफोटो"),P("Exynos 2400 (SM-S921B) or Snapdragon 8 Gen 3 (SM-S921E)","Exynos 2400 (SM-S921B) या Snapdragon 8 Gen 3 (SM-S921E)")],
 buy=[P("You prefer a small screen and can hold a lighter phone for longer calls.","छोटी स्क्रीन और लंबे कॉल के लिए हल्का फोन पसंद है।"),P("You use a separate optical zoom camera but do not need a stylus.","अलग ऑप्टिकल ज़ूम कैमरा इस्तेमाल करते हैं, लेकिन पेन जरूरी नहीं है।")],
 skip=[P("You want the larger screen and battery capacity of the S25 FE.","S25 FE की बड़ी स्क्रीन और ज्यादा बैटरी क्षमता चाहते हैं।"),P("You specifically want Snapdragon but the seller only identifies an SM-S921B unit.","Snapdragon ही चाहिए, लेकिन दुकानदार के पास सिर्फ SM-S921B वाला वेरिएंट है।")],
 rivals=[("s25-fe",P("Compare for a bigger screen and more stated battery capacity.","बड़ी स्क्रीन और ज्यादा बताई बैटरी क्षमता के लिए देखें।")),("s26-ultra",P("Compare for a built-in stylus and a larger screen if weight is not your priority.","बड़ा डिस्प्ले और साथ लगा S Pen चाहिए, और वजन पहली प्राथमिकता नहीं है, तो देखें।"))],
 box=(S24,P("Samsung says no travel adapter in the reviewed SM-S921B pack. Check the exact listing for SM-S921E accessories.","Samsung के देखे गए SM-S921B पैक में चार्जर नहीं है। SM-S921E के बॉक्स का सामान उसी की लिस्टिंग में देखें।")),ip=("IP68",IP68,IP),update=(U7,N24),
 faqs=[(P("Is every Indian Galaxy S24 a Snapdragon phone?","क्या भारत का हर Galaxy S24 Snapdragon वाला है?"),P("No. Look for SM-S921E on the checked Flipkart Snapdragon listing. The SM-S921B specifications on this page belong to the Exynos model.","नहीं। देखी गई Flipkart Snapdragon लिस्टिंग में SM-S921E देखें। इस पेज के SM-S921B स्पेक्स Exynos मॉडल के हैं।"),R24),(P("Is 3× a separate camera or just a crop?","क्या 3× का अलग कैमरा है या सिर्फ क्रॉप?"),P("Samsung lists 3× optical zoom on the 10 MP telephoto camera.","Samsung 10 MP टेलीफोटो कैमरे में 3× ऑप्टिकल ज़ूम बताता है।"),S24),(P("Can I take it into a pool?","क्या इसे पूल में ले जा सकते हैं?"),P("No. The IP68 test is in fresh water under specified lab conditions, not pool use.","नहीं। IP68 की लैब जाँच तय शर्तों में साफ पानी से होती है, पूल के लिए नहीं।"),IP)]),
 "s25-fe":dict(src=S25,id="SM-S731B",variants="8 GB + 128 GB / 8 GB + 256 GB / 8 GB + 512 GB",
 verdict=P("Pick the S25 FE for a larger screen, 45 W charging and separate 3× zoom, if the compact S24’s size isn’t what you want.", "बड़ी स्क्रीन, 45 W चार्जिंग और अलग 3× ज़ूम चाहिए तो S25 FE देखें। छोटा फोन चाहिए तो S24 देखें।"),
 facts=[P("6.7-inch FHD+ 120 Hz Dynamic AMOLED 2X","6.7 इंच FHD+ 120 Hz Dynamic AMOLED 2X"),P("4,900 mAh typical, up to 45 W","4,900 mAh सामान्य क्षमता, 45 W तक"),P("50 MP OIS main, 12 MP ultrawide, 8 MP 3× telephoto","50 MP OIS मुख्य, 12 MP अल्ट्रावाइड और 8 MP 3× टेलीफोटो"),P("Exynos 2400","Exynos 2400")],
 buy=[P("You want the S24’s idea of optical zoom but prefer a larger screen for editing photos.","अलग ऑप्टिकल ज़ूम चाहिए, पर फोटो एडिट करने के लिए S24 से बड़ी स्क्रीन पसंद है।"),P("You keep large apps and videos offline and want the 512 GB option without changing RAM.","बड़े ऐप और वीडियो ऑफलाइन रखते हैं और RAM बदले बिना 512 GB का विकल्प चाहिए।")],
 skip=[P("You want a lighter compact handset for daily one-handed use.","रोज एक हाथ से चलाने के लिए छोटा और हल्का फोन चाहिए।"),P("You need a built-in pen or the S26 Ultra’s dedicated pen features.","अंदर लगा पेन या S26 Ultra वाले पेन फीचर चाहिए।")],
 rivals=[("s24",P("Compare for a smaller 6.2-inch screen and a lighter 167 g body.","छोटी 6.2 इंच स्क्रीन और 167 ग्राम के हल्के फोन के लिए देखें।")),("s26-ultra",P("Compare if you will actually use the built-in S Pen.","अंदर लगा S Pen सच में इस्तेमाल करेंगे तो देखें।"))],
 box=(S25_DETAIL,S25_CHARGER),ip=("IP68",IP68,IP),update=(U7,N25),
 faqs=[(QBOX,S25_CHARGER,S25_DETAIL),(P("Does the 512 GB version add RAM?","क्या 512 GB वाले में RAM भी बढ़ती है?"),P("No. Samsung lists 8 GB RAM across its India launch variants; the extra capacity is file storage.","नहीं। भारत के लॉन्च वाले सभी वेरिएंट में 8 GB RAM है। ज्यादा जगह फाइलों के लिए है।"),N25),(P("Does it have optical zoom?","क्या इसमें ऑप्टिकल ज़ूम है?"),P("Yes. Samsung lists a dedicated 3× optical telephoto camera; digital zoom is a separate mode.","हाँ। Samsung अलग 3× ऑप्टिकल टेलीफोटो कैमरा बताता है। डिजिटल ज़ूम अलग मोड है।"),S25)]),
}
ROUTES = {f"{'hi/' if hi else ''}phones/samsung-galaxy-{slug}/": (slug,hi)
          for slug in DATA for hi in (False,True) if slug!="s25-fe" or not hi}
ROUTES["hi/phones/samsung-galaxy-f70e-5g/"] = ("f70e-5g",True)


def transform(html, model, hindi=False):
    if model == "f70e-5g":
        return render(html,model,hindi)
    return render(html,model,hindi,record=DATA[model],rival_records=RIVALS)

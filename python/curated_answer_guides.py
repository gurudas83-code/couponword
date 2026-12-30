"""Three narrow buyer-intent guides with dated, exact India retailer evidence."""
from html import escape as esc
from urllib.parse import urlsplit, parse_qs

REVIEWED = "2026-12-10"
AMOLED = "120hz amoled phone under 25000"
OFFICE = "phone for office use under 20000"
OIS = "phone under 25000 with amoled ois and 8gb ram"
OIS_CAMERA = "ois camera phone under 25000"
COLLEGE = "25000 tak 8gb ram mobile college use"
STUDENT = "phone for student under 25000"
OFFICE25 = "phone for office use under 25000"
CLEAN_UI = "phone with clean ui under 25000"
BGMI = "phone for bgmi under 25000"
SAMSUNG25 = "samsung phone under 25000"


def reviewed_on(query):
    return "2026-12-13" if query in {COLLEGE, STUDENT, OFFICE25, CLEAN_UI, BGMI, OIS_CAMERA, SAMSUNG25} else REVIEWED
FLIP = "https://www.flipkart.com/"
SAMSUNG = "https://news.samsung.com/in/"
REALME = "https://www.realme.com/in/"
NOTHING = "https://in.nothing.tech/products/phone-3a"


def item(name, ram, storage, colour, price, retailer, maker, route, battery, charge, packed, checked=REVIEWED):
    return dict(name=name, ram=ram, storage=storage, variant=colour, price=price,
                url=FLIP+retailer, maker=maker, route=route, battery=battery,
                charge=charge, packed=packed, checked=checked)


ITEMS = {
    "g45": item("Moto G45 5G", 8, 128, "Brilliant Green", 11999,
                 "motorola-g45-5g-brilliant-green-128-gb/p/itm4f3bbebe58a57",
                 "https://www.motorola.in/smartphones-moto-g-45-5g/p?skuId=448",
                 "/phones/under-15000/moto-g45-5g/", 5000, 18, "included", checked="2026-12-28"),
    "p3": item("realme P3 5G", 8, 128, "Comet Grey", 16999,
               "realme-p3-5g-comet-grey-128-gb/p/itm69060f73d27e8?pid=MOBHAYN57PEGJ98C", REALME+"realme-p3-5g/specs", "", 6000, 45, "included", checked="2026-12-28"),
    "poco": item("POCO X7 Pro", 8, 256, "Obsidian Black", 23999,
                 "poco-x7-pro-5g-obsidian-black-256-gb/p/itm83a82908d7dbb?pid=MOBH7YZ9PPS9ZCNF",
                 "https://www.mi.com/global/product/poco-x7-pro/specs/", "/phones/poco-x7-pro/", 6550, 90, "listed", checked="2026-12-28"),
    "nothing": item("Nothing Phone (3a)", 8, 128, "White", 24999,
                    "nothing-phone-3a-white-128-gb/p/itm49557c5a65f9c", NOTHING, "/phones/nothing-phone-3a/", 5000, 50, "separate", checked="2026-12-28"),
    "f16": item("Samsung Galaxy F16 5G", 8, 128, "Glam Green", 15499,
                "samsung-galaxy-f16-5g-glam-green-128-gb/p/itm05d1354ab28a9",
                SAMSUNG+"samsung-launches-galaxy-f16-5g-with-segment-leading-features-in-india", "", 5000, 25, "separate", checked="2026-12-20"),
    "vivo": item("vivo T4x 5G", 8, 128, "Pronto Purple", 18999,
                 "vivo-t4x-5g-pronto-purple-128-gb/p/itm017656bdd097b",
                 "https://www.vivo.com/in/products/param/t4x-5g", "/phones/vivo-t4x-5g/", 6500, 44, "included", checked="2026-12-28"),
    "f70e": item("Samsung Galaxy F70e 5G", 6, 128, "Spotlight Blue", 18999,
                 "samsung-galaxy-f70e-5g-spotlight-blue-128-gb/p/itm61c2a75f6c91f",
                 "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70e-5g-spotlight-blue-128gb-sm-e076bdbbins/",
                 "/phones/samsung-galaxy-f70e-5g/", 6000, 25, "separate", checked="2026-12-20"),
    "samsung-f16": item("Samsung Galaxy F16 5G", 8, 128, "Glam Green", 15499,
                        "samsung-galaxy-f16-5g-glam-green-128-gb/p/itm05d1354ab28a9",
                        "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f16-5g-green-128gb-sm-e166pzghins/",
                        "", 5000, 25, "separate", checked="2026-12-20"),
    "samsung-f70e": item("Samsung Galaxy F70e 5G", 6, 128, "Spotlight Blue", 18999,
                         "samsung-galaxy-f70e-5g-spotlight-blue-128-gb/p/itm61c2a75f6c91f",
                         "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70e-5g-spotlight-blue-128gb-sm-e076bdbbins/",
                         "/phones/samsung-galaxy-f70e-5g/", 6000, 25, "separate", checked="2026-12-20"),
    "samsung-f36": item("Samsung Galaxy F36 5G", 6, 128, "Onyx Black", 23998,
                        "samsung-galaxy-f36-5g-black-128-gb/p/itm195a9802ad40d",
                        "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f36-5g-onyx-black-128gb-sm-e366bzkbins/",
                        "/phones/samsung-galaxy-f36-5g/", 5000, 25, "separate", checked="2026-12-20"),
    "p3pro": item("realme P3 Pro 5G", 8, 128, "Nebula Glow", 20999,
                  "realme-p3-pro-5g-nebula-glow-128-gb/p/itme2d563c696f88",
                  REALME+"realme-p3-pro/specs", "", 6000, 80, "included", checked="2026-12-20"),
}

# Keys match card anchors; the two spec columns answer only this page's intent.
DATA = {
    SAMSUNG25: (
        25000,
        ("Start with the Galaxy F16 5G for a sharper AMOLED screen at a lower recorded price. Choose the F70e 5G if a larger battery matters more than screen sharpness, or compare the F36 5G for its steadier main camera. All three checked boxes list a cable, not a wall adapter.",
         "कम खर्च में ज़्यादा साफ़ AMOLED स्क्रीन चाहिए तो Galaxy F16 5G से शुरू करें। बड़ी बैटरी पहले चाहिए तो F70e 5G देखें। हाथ हिलने से फ़ोटो का धुंधलापन कम करना है तो F36 5G से तुलना करें। तीनों जाँचे गए बॉक्स की सूची में केबल है, वॉल अडैप्टर नहीं।"),
        (("Display", "स्क्रीन"), ("Samsung’s security support end date", "Samsung की बताई सिक्योरिटी अपडेट की आख़िरी तारीख़")),
        (
            ("samsung-f16", "Spend less for an AMOLED screen", "कम खर्च में AMOLED स्क्रीन",
             "The lowest price of the three checked listings. You get 8 GB physical RAM and a Full HD+ screen, but the screen tops out at 90 Hz and the main camera has no OIS.",
             "इन तीन लिस्टिंग में सबसे कम दाम। 8 GB असली RAM और Full HD+ स्क्रीन मिलती है, लेकिन रिफ्रेश रेट 90 Hz तक है और मुख्य कैमरे में OIS नहीं है।",
             "6.7″ Full HD+ Super AMOLED · 90 Hz", "31 Oct 2030", "31 अक्टूबर 2030"),
            ("samsung-f70e", "Choose the larger battery", "बैटरी बड़ी चाहिए",
             "This is the 6,000 mAh option. Its 120 Hz screen can scroll more smoothly in supported apps, but the HD+ LCD shows less fine detail than the F16’s Full HD+ screen.",
             "इसकी बैटरी 6,000 mAh है। 120 Hz पर कुछ ऐप में स्क्रॉलिंग स्मूद हो सकती है, लेकिन HD+ LCD पर बारीक टेक्स्ट F16 की Full HD+ स्क्रीन जितना साफ़ नहीं दिखेगा।",
             "6.7″ HD+ PLS LCD · 120 Hz", "31 Jan 2032", "31 जनवरी 2032"),
            ("samsung-f36", "Choose main-camera stabilization", "पीछे के कैमरे में स्टेबिलाइज़ेशन चाहिए",
             "The 50 MP main camera has OIS, which helps reduce blur from hand shake with still subjects. The listed phone price is near the cap, so check charges and adapter cost before choosing it.",
             "50 MP मुख्य कैमरे का OIS हाथ हिलने से स्थिर चीज़ों की फ़ोटो में आने वाला धुंधलापन कम कर सकता है। फ़ोन का दाम बजट के पास है, इसलिए अडैप्टर और शुल्क जोड़कर देखें।",
             "6.7″ Full HD+ Super AMOLED · 120 Hz", "31 Dec 2031", "31 दिसंबर 2031"),
        ),
        (("Samsung’s dates apply to the exact India variants above, not to a new support term starting on your purchase date. The stated plan can change.",
          "ऊपर की तारीख़ें उन्हीं भारतीय वेरिएंट के लिए Samsung ने बताई हैं। खरीद की तारीख़ से नया सपोर्ट शुरू नहीं होता और कंपनी का प्लान बदल सकता है।"),
         ("Each checked Flipkart listing showed a separate ₹129 Protect Promise fee. If charged, the F36 would be ₹24,127 before delivery or a new adapter, leaving ₹873 to reach ₹25,000. Confirm which charges are applied to your PIN.",
          "तीनों Flipkart लिस्टिंग में अलग से ₹129 Protect Promise शुल्क दिखा। यह लगा तो F36 डिलीवरी और नए अडैप्टर से पहले ₹24,127 का होगा। ₹25,000 तक सिर्फ़ ₹873 बचेंगे। अपने PIN पर लगने वाले शुल्क जाँचें।"),
         ("Battery capacity is not a runtime test. A higher refresh rate does not make HD+ as sharp as Full HD+.",
          "बैटरी क्षमता से चलने के घंटे तय नहीं होते। ज़्यादा रिफ्रेश रेट से HD+ स्क्रीन Full HD+ जितनी साफ़ नहीं हो जाती।")),
    ),
    OIS_CAMERA: (
        25000,
        ("For indoor photos of still subjects without using the full budget, start with the realme P3 Pro. For wider group shots and higher-frame-rate rear video, compare the POCO X7 Pro. For portraits from farther away, compare the Nothing Phone (3a) and include the cost of an adapter if you need one.",
         "घर के अंदर स्थिर चीज़ों की फ़ोटो के लिए कम खर्च में realme P3 Pro देखें। ग्रुप फ़ोटो के लिए चौड़ा लेंस या ज़्यादा फ़्रेम वाला रियर वीडियो चाहिए तो POCO X7 Pro देखें। दूर से पोर्ट्रेट के लिए Nothing Phone (3a) देखें, लेकिन नया अडैप्टर चाहिए तो उसका दाम भी जोड़ें।"),
        (("Rear cameras", "पीछे के कैमरे"), ("What matters for shooting", "फ़ोटो और वीडियो में क्या देखें")),
        (
            ("p3pro", "Spend less for main-camera OIS", "कम खर्च में मुख्य कैमरे का OIS",
             "The lowest dated phone price of these three; its main camera has OIS. The maker does not list a dedicated ultrawide lens.",
             "इन तीनों में सबसे कम दर्ज दाम। मुख्य कैमरे में OIS है, लेकिन कंपनी अलग अल्ट्रावाइड लेंस नहीं बताती।",
             "50 MP main with OIS + 2 MP secondary", "Rear 4K at 30 fps, including the mode listed with stabilization", "पीछे 4K 30 fps; कंपनी स्टेबिलाइज़ेशन के साथ भी यह मोड बताती है"),
            ("poco", "For wider framing and rear video", "चौड़ा फ़्रेम और रियर वीडियो",
             "An ultrawide lens fits more into the frame. Xiaomi lists rear 4K at 60 fps; check whether your chosen video mode lets you use the lens and stabilization together.",
             "अल्ट्रावाइड से फ़्रेम में ज़्यादा लोग आ सकते हैं। Xiaomi पीछे 4K 60 fps बताता है; अपने वीडियो मोड में लेंस और स्टेबिलाइज़ेशन साथ चलते हैं या नहीं, देखें।",
             "50 MP main with OIS + 8 MP ultrawide", "Up to 4K at 60 fps from Xiaomi’s spec sheet", "Xiaomi की स्पेक शीट के मुताबिक पीछे 4K 60 fps तक"),
            ("nothing", "For portraits with a separate zoom lens", "दूर से पोर्ट्रेट के लिए अलग ज़ूम लेंस",
             "A 2× optical telephoto offers a different view from the main camera. At the dated phone price a new wall adapter can push the total past ₹25,000.",
             "2× ऑप्टिकल टेलीफ़ोटो मुख्य कैमरे से अलग फ़्रेम देता है। दर्ज दाम पर नया अडैप्टर लेने से कुल खर्च ₹25,000 पार हो सकता है।",
             "50 MP main with OIS + 50 MP 2× optical telephoto + 8 MP ultrawide", "Main-camera OIS is not a promise of stabilization on every lens", "मुख्य कैमरे का OIS हर लेंस में स्टेबिलाइज़ेशन की गारंटी नहीं"),
        ),
        (("OIS physically compensates for small movements of the camera. It can help with a still subject in dim light, but cannot freeze a child or pet in motion. For movement, compare shots in the same light at the shutter speed you can actually use.",
          "OIS हाथ हिलने से कैमरे पर पड़ने वाला असर कम करता है। कम रोशनी में स्थिर चीज़ की फ़ोटो में मदद मिल सकती है, लेकिन दौड़ते बच्चे या पालतू जानवर को यह स्थिर नहीं कर देता। ऐसे फ़ोटो एक जैसी रोशनी में खींचकर देखें।"),
         ("For walking video, check sample footage at your intended resolution and frame rate. OIS and electronic stabilization modes can behave differently; more megapixels do not prove better photos.",
          "चलते हुए वीडियो के लिए उसी रिज़ॉल्यूशन और FPS पर सैंपल देखें जिस पर आप शूट करेंगे। OIS और इलेक्ट्रॉनिक स्टेबिलाइज़ेशन अलग तरह से काम कर सकते हैं; ज़्यादा मेगापिक्सल से बेहतर फ़ोटो साबित नहीं होती।")),
    ),
    BGMI: (
        25000,
        ("If you specifically want the 90 FPS option, start with the realme P3 Pro: realme India advertises it for BGMI. That is not a measured frame rate on today’s build. If you prefer 256 GB of storage, also compare the POCO X7 Pro, but verify its in-game frame-rate option before buying.",
         "BGMI में 90 FPS का विकल्प चाहिए तो पहले realme P3 Pro देखें: realme India इसे BGMI के लिए बताता है। आज के गेम वर्ज़न पर हमने FPS नहीं मापा है। 256 GB स्टोरेज चाहिए तो POCO X7 Pro भी देखें, लेकिन खरीदने से पहले गेम में FPS का विकल्प जाँचें।"),
        (("Chipset", "प्रोसेसर"), ("BGMI evidence", "BGMI के लिए क्या पक्का है")),
        (
            ("p3pro", "For a maker-listed 90 FPS mode", "90 FPS का विकल्प चाहिए",
             "realme lists BGMI 90 FPS. Check Smooth graphics on the exact phone and play a full match before judging heat or frame drops.",
             "realme BGMI में 90 FPS बताता है। उसी फ़ोन पर Smooth ग्राफ़िक्स का विकल्प देखें और गर्मी या FPS गिरने का अंदाज़ा पूरा मैच खेलकर लगाएँ।",
             "Snapdragon 7s Gen 3", "90 FPS advertised by realme; not a sustained FPS measurement", "realme का 90 FPS दावा; लंबे मैच का मापा हुआ FPS नहीं"),
            ("poco", "For more room for games and downloads", "गेम और डाउनलोड के लिए ज़्यादा जगह",
             "The checked variant has 256 GB. The chipset is not proof of a 90 or 120 FPS setting in BGMI.",
             "देखे गए वेरिएंट में 256 GB है। प्रोसेसर से BGMI में 90 या 120 FPS का विकल्प साबित नहीं होता।",
             "Dimensity 8400-Ultra", "Current high-FPS BGMI mode not verified here", "मौजूदा BGMI वर्ज़न पर ऊँचे FPS की पुष्टि नहीं"),
        ),
        (("Check the option on the exact Indian phone with the current game and phone software. A 120 Hz screen, a selectable FPS setting and sustained FPS through a match are three different things.",
          "उसी भारतीय फ़ोन में गेम और फ़ोन के मौजूदा वर्ज़न पर विकल्प देखें। 120 Hz स्क्रीन, गेम में चुना गया FPS और पूरे मैच में बना रहने वाला FPS अलग चीज़ें हैं।"),
         ("Compare on the same graphics preset and after the phone has warmed up. Note frame drops, heat and battery used, rather than judging by the first few minutes.",
          "एक ही ग्राफ़िक्स सेटिंग पर तुलना करें। फ़ोन गरम होने के बाद देखें कि FPS गिर रहा है या नहीं और बैटरी कितनी खर्च हुई। सिर्फ़ पहले कुछ मिनट देखकर फ़ैसला न करें।")),
    ),
    CLEAN_UI: (
        25000,
        ("Compare what the phone shows during setup, not just how long it gets updates. Nothing Phone (3a) has its own interface and the maker says app suggestions can appear. Moto G45 costs less in the dated checks, but an India review saw promotional folders. Neither is verified ad-free on today’s software.",
         "फ़ोन चुनते समय सिर्फ़ अपडेट के साल नहीं, सेटअप में क्या दिखता है यह भी देखें। Nothing Phone (3a) का अपना इंटरफ़ेस है और कंपनी कहती है कि ऐप सुझाव दिख सकते हैं। दर्ज कीमतों में Moto G45 कम दाम का है, लेकिन एक भारतीय समीक्षा में प्रमोशनल फ़ोल्डर दिखे। मौजूदा सॉफ़्टवेयर पर किसी को भी विज्ञापन-मुक्त नहीं माना गया है।"),
        (("Software at launch", "लॉन्च के समय सॉफ़्टवेयर"), ("What to check on your phone", "अपने फ़ोन पर क्या देखें")),
        (
            ("nothing", "If you prefer Nothing’s interface", "अगर Nothing का इंटरफ़ेस पसंद है",
             "Nothing describes settings to dismiss or disable app suggestions. At the dated price, a separately needed adapter can take the total over ₹25,000.",
             "Nothing ऐप सुझाव हटाने या बंद करने का तरीका बताता है। दर्ज कीमत पर अलग अडैप्टर की ज़रूरत हुई तो कुल खर्च ₹25,000 पार कर सकता है।",
             "Nothing OS 3.1 on Android 15", "Check setup suggestions after updating", "अपडेट के बाद सेटअप के सुझाव देखें"),
            ("g45", "Spend less if you can adjust setup", "कम खर्च, अगर सेटअप की सेटिंग बदल सकते हैं",
             "Motorola lists My UX and Moto tools. A launch-period review saw shopping, entertainment and gaming folders that could be disabled; that does not establish what a current build includes.",
             "Motorola My UX और अपने Moto टूल बताता है। लॉन्च के समय एक समीक्षा में खरीदारी, मनोरंजन और गेम के फ़ोल्डर दिखे, जिन्हें बंद किया जा सकता था। मौजूदा वर्ज़न में क्या मिलेगा, इससे तय नहीं होता।",
             "My UX on Android 14", "Inspect suggested folders and notifications", "सुझाए गए फ़ोल्डर और नोटिफ़िकेशन देखें"),
        ),
        (("Check the same Indian model and software version: can you skip recommended downloads during setup, disable lock-screen recommendations and silence promotional notifications afterwards?",
          "उसी भारतीय मॉडल और सॉफ़्टवेयर वर्ज़न पर देखें: क्या सेटअप में सुझाए गए डाउनलोड छोड़ सकते हैं, लॉक स्क्रीन के सुझाव बंद कर सकते हैं और बाद में प्रमोशनल नोटिफ़िकेशन रोक सकते हैं?"),
         ("If you are buying for someone else, check text size and make calls and messages easy to find. A simple home screen does not guarantee fewer bundled apps.",
          "किसी और के लिए खरीद रहे हैं तो टेक्स्ट का आकार देखें और कॉल व मैसेज आसानी से मिलने वाली जगह रखें। सादी होम स्क्रीन से कम प्री-इंस्टॉल ऐप की गारंटी नहीं मिलती।")),
    ),
    OFFICE25: (
        25000,
        ("If this is for a managed work account, check your employer’s device rules first. For routine mail, calls and documents, the Galaxy F16 is the lowest dated price here. Compare the vivo T4x for two physical numbers and a larger listed battery, or the POCO X7 Pro if you need 256 GB for offline files.",
         "अगर फ़ोन पर कंपनी का मैनेज किया हुआ अकाउंट चलाना है, तो पहले IT की डिवाइस शर्तें पूछें। ईमेल, कॉल और दस्तावेज़ों के लिए दर्ज कीमतों में Galaxy F16 सबसे कम खर्च वाला है। दो नंबर और बड़ी बताई गई बैटरी के लिए vivo T4x, या ऑफलाइन फ़ाइलों के लिए 256 GB वाला POCO X7 Pro देखें।"),
        (("Why choose it for work?", "ऑफ़िस के काम में फ़ायदा"), ("What to check", "क्या जाँचें")),
        (
            ("f16", "Lower cost and a dated security window", "कम खर्च और सिक्योरिटी की तारीख़",
             "Samsung India lists security updates until 31 October 2030 for this variant. Check the required patch level with IT and add an adapter if needed.",
             "इस वेरिएंट के लिए Samsung India 31 अक्टूबर 2030 तक सिक्योरिटी अपडेट सूचीबद्ध करता है। IT से ज़रूरी पैच पूछें और ज़रूरत हो तो अडैप्टर जोड़ें।",
             "FHD+ Super AMOLED; Samsung lists security through October 2030", "SIM 2 and microSD share one slot", "SIM 2 और microSD का स्लॉट साझा है"),
            ("vivo", "Two numbers on the go", "काम और निजी नंबर साथ रखें",
             "vivo lists two physical nano-SIMs, Wi-Fi 6 and a 6,500 mAh typical battery. Specs don’t establish how long calls last or how well either network works at your desk.",
             "vivo दो नैनो SIM, Wi-Fi 6 और 6,500 mAh सामान्य बैटरी क्षमता बताता है। इससे कॉल का समय या आपके डेस्क पर नेटवर्क की क्वालिटी तय नहीं होती।",
             "Two nano-SIMs; Wi-Fi 6", "128 GB in reviewed variant; no microSD expansion", "जाँचे गए वेरिएंट में 128 GB; microSD से नहीं बढ़ेगा"),
            ("poco", "More space for offline files", "ऑफलाइन फ़ाइलों के लिए ज़्यादा जगह",
             "The checked India variant includes 256 GB. Pay the difference only if you keep large files locally; check whether your employer allows local downloads.",
             "जाँचे गए भारतीय वेरिएंट में 256 GB है। बहुत-सी बड़ी फ़ाइलें फ़ोन पर रखते हैं तभी ज़्यादा खर्च करें; IT से पूछें कि डाउनलोड की अनुमति है या नहीं।",
             "256 GB UFS 4.0; 2712 × 1220 AMOLED", "Check work enrollment and current patch on the actual handset", "उसी फ़ोन पर वर्क प्रोफ़ाइल और मौजूदा पैच जाँचें"),
        ),
        (("A longer support window does not prove that a unit already has the patch your IT team requires. Confirm the Android version and security patch after setup.",
          "लंबी सपोर्ट अवधि का मतलब यह नहीं कि IT का माँगा हुआ पैच फ़ोन में अभी लगा है। सेटअप के बाद Android वर्ज़न और सिक्योरिटी पैच जाँचें।"),
         ("Try a normal call with your headset, Wi-Fi and work SIM where you use them. We did not measure microphone quality, signal or video-meeting battery life.",
          "अपने हेडसेट, Wi-Fi और काम की SIM के साथ वहीं कॉल आज़माएँ जहाँ इस्तेमाल करेंगे। माइक, सिग्नल या वीडियो मीटिंग की बैटरी का हमने परीक्षण नहीं किया।")),
    ),
    STUDENT: (
        25000,
        ("You do not need to spend ₹25,000 for classes and notes. Compare the Galaxy F16 if longer updates matter, the realme P3 if you want AMOLED and an included charger, and the vivo T4x if you want a larger stated battery. For PDFs, check screen clarity before paying for a higher refresh rate.",
         "क्लास और नोट्स के लिए पूरे ₹25,000 खर्च करना ज़रूरी नहीं। लंबे अपडेट के लिए Galaxy F16, AMOLED और साथ में चार्जर के लिए realme P3, और बड़ी बताई गई बैटरी के लिए vivo T4x देखें। PDF के लिए ज़्यादा रिफ्रेश रेट पर खर्च करने से पहले टेक्स्ट की साफ़-सफ़ाई देखें।"),
        (("Screen for PDFs and notes", "PDF और नोट्स के लिए स्क्रीन"), ("Study trade-off", "पढ़ाई के लिए ध्यान रखें")),
        (
            ("f16", "Keep the phone for longer", "फ़ोन लंबे समय तक चलाना है",
             "An FHD+ Super AMOLED screen and six years of security updates promised from launch. Set aside money for a compatible adapter if needed.",
             "FHD+ Super AMOLED स्क्रीन और लॉन्च से छह साल के सिक्योरिटी अपडेट का वादा। ज़रूरत हो तो सही अडैप्टर का खर्च अलग रखें।",
             "6.7″ FHD+ Super AMOLED", "6 years of security from launch; adapter separate", "लॉन्च से 6 साल सिक्योरिटी; अडैप्टर अलग"),
            ("p3", "Read and charge without buying an adapter", "पढ़ने के लिए AMOLED और चार्जर साथ",
             "A flat FHD+ AMOLED screen and a 45 W adapter in the India box. The checked 128 GB variant leaves budget for other study needs.",
             "फ्लैट FHD+ AMOLED स्क्रीन और भारत के बॉक्स में 45 W अडैप्टर। जाँचा गया 128 GB वेरिएंट पढ़ाई के दूसरे खर्चों के लिए बजट छोड़ता है।",
             "6.67″ FHD+ AMOLED", "45 W adapter included; reviewed variant has 128 GB", "45 W अडैप्टर साथ; जाँचे गए वेरिएंट में 128 GB"),
            ("vivo", "Prioritize battery capacity", "बैटरी क्षमता पहले",
             "The largest stated battery in this shortlist, with an FHD+ LCD. That is not proof of longer video-class runtime.",
             "इस सूची की सबसे बड़ी बताई गई बैटरी, साथ में FHD+ LCD। इससे वीडियो क्लास का असली रनटाइम साबित नहीं होता।",
             "6.72″ FHD+ LCD", "6,500 mAh typical; video-call runtime not tested", "6,500 mAh सामान्य; वीडियो कॉल रनटाइम की जाँच नहीं"),
        ),
        (("Open a dense PDF at your usual text size and try a video class on the network you use at home. Refresh rate does not measure text sharpness or connection quality.",
          "जिस टेक्स्ट साइज़ पर पढ़ते हैं, उस पर बारीक टेक्स्ट वाली PDF खोलें और अपने घर के नेटवर्क पर वीडियो क्लास आज़माएँ। रिफ्रेश रेट से टेक्स्ट की साफ़-सफ़ाई या कनेक्शन की क्वालिटी तय नहीं होती।"),
         ("Check school app requirements and how much room is left after setup. Compare 256 GB only if you regularly keep large classes or video files offline.",
          "स्कूल के ऐप की ज़रूरतें और सेटअप के बाद बची जगह देखें। अगर बड़े लेक्चर या वीडियो अक्सर ऑफलाइन रखते हैं, तभी 256 GB की तुलना करें।")),
    ),
    COLLEGE: (
        25000,
        ("Pick 8 GB of physical RAM if you switch between classes, notes, PDFs and the browser. Start with 128 GB unless you save a lot of lectures offline; then compare 256 GB before paying for more RAM.",
         "क्लास, नोट्स, PDF और ब्राउज़र के बीच स्विच करते हैं तो 8 GB असली RAM देखें। 128 GB से शुरू करें। अगर बहुत सारे लेक्चर ऑफलाइन रखते हैं, तो ज़्यादा RAM पर खर्च करने से पहले 256 GB स्टोरेज देखें।"),
        (("Screen for reading", "पढ़ने के लिए स्क्रीन"), ("Physical RAM / storage", "असली RAM / स्टोरेज")),
        (
            ("nothing", "Longest support, for the whole course", "सबसे लंबा सपोर्ट, पूरी पढ़ाई के लिए",
             "Six years of security updates from launch, an AMOLED screen and an OIS camera for the board. There is no adapter in the box, so a new one can take the total past ₹25,000.",
             "लॉन्च से 6 साल के security update, AMOLED स्क्रीन और बोर्ड की फ़ोटो के लिए OIS कैमरा। डिब्बे में अडैप्टर नहीं है; नया लेना पड़ा तो कुल खर्च ₹25,000 पार हो सकता है।",
             "6.77″ FHD+ AMOLED", "8 GB physical / 128 GB", "8 GB असली / 128 GB"),
            ("p3", "Spend less for reading and notes", "पढ़ाई और नोट्स के लिए कम खर्च",
             "A flat FHD+ AMOLED screen for text and a 45 W adapter included. The checked 128 GB version leaves more room in the budget.",
             "टेक्स्ट के लिए फ्लैट FHD+ AMOLED स्क्रीन और 45 W अडैप्टर साथ। जाँचा गया 128 GB वेरिएंट बजट में ज़्यादा गुंजाइश छोड़ता है।",
             "6.67″ FHD+ AMOLED", "8 GB physical / 128 GB", "8 GB असली / 128 GB"),
            ("vivo", "Larger listed battery on 128 GB", "128 GB के साथ बड़ी बताई गई बैटरी",
             "A 6,500 mAh typical battery and 6.72-inch FHD+ LCD. Capacity alone does not establish how long video calls will last.",
             "6,500 mAh सामान्य क्षमता और 6.72 इंच FHD+ LCD। बैटरी क्षमता से वीडियो कॉल का असली समय तय नहीं होता।",
             "6.72″ FHD+ LCD", "8 GB physical / 128 GB", "8 GB असली / 128 GB"),
            ("poco", "More room for offline lectures", "ऑफलाइन लेक्चर के लिए ज़्यादा जगह",
             "Choose 256 GB if you download courses or record a lot of video. At the dated price it leaves less room for accessories and delivery.",
             "कोर्स डाउनलोड करते हैं या अक्सर वीडियो रिकॉर्ड करते हैं तो 256 GB देखें। दर्ज कीमत पर एक्सेसरी और डिलीवरी के लिए बजट में कम गुंजाइश है।",
             "6.67″ 2712 × 1220 AMOLED", "8 GB physical / 256 GB", "8 GB असली / 256 GB"),
        ),
        (("Read the actual RAM/storage pair on the exact listing. 4 GB + 4 GB virtual is still 4 GB physical; 8 GB + 8 GB virtual is still 8 GB physical.",
          "उसी लिस्टिंग में असली RAM और स्टोरेज देखें। 4 GB + 4 GB वर्चुअल का मतलब 4 GB असली RAM है; 8 GB + 8 GB वर्चुअल का मतलब 8 GB असली RAM है।"),
         ("Check your college apps, Wi-Fi at your usual study spot and the actual delivered cost. We did not test whether these phones keep every app open.",
          "अपने कॉलेज वाले ऐप, पढ़ने की जगह का Wi-Fi और डिलीवरी समेत कुल दाम जाँचें। हर ऐप खुला रहेगा, इसका हमने परीक्षण नहीं किया।")),
    ),
    AMOLED: (
        25000,
        ("Start with the realme P3 for 120 Hz AMOLED without using the whole budget. Pick POCO for the sharpest screen in this shortlist, or Nothing for the largest screen and 2× optical zoom.",
         "पूरे बजट से कम में 120 Hz AMOLED चाहिए तो realme P3 देखें। इस सूची में सबसे शार्प स्क्रीन POCO की है; सबसे बड़ी स्क्रीन और 2× ऑप्टिकल ज़ूम के लिए Nothing देखें।"),
        (("Display", "डिस्प्ले"), ("Maker brightness", "कंपनी का ब्राइटनेस आँकड़ा")),
        (
            ("p3", "Spend less", "कम खर्च", "FHD+ AMOLED and an included 45 W adapter. HBM is not stated.",
             "FHD+ AMOLED और बॉक्स में 45 W अडैप्टर। HBM नहीं बताया गया।",
             "6.67″ FHD+ AMOLED · 2400 × 1080 · 120 Hz", "600 nits typical / 2,000 peak · HBM not stated", "600 निट्स सामान्य / 2,000 पीक · HBM नहीं बताया"),
            ("poco", "Sharper screen and more storage", "शार्प स्क्रीन और ज़्यादा स्टोरेज", "Higher resolution and 256 GB. Match the India battery variant.",
             "ज़्यादा रिज़ॉल्यूशन और 256 GB। भारतीय बैटरी वाला वेरिएंट मिलाएँ।",
             "6.67″ 1.5K AMOLED · 2712 × 1220 · 120 Hz", "700 typical / 1,400 HBM / 3,200 peak · global sheet", "700 सामान्य / 1,400 HBM / 3,200 पीक · ग्लोबल शीट"),
            ("nothing", "Larger screen and zoom", "बड़ी स्क्रीन और ज़ूम", "6.77″ and a 2× optical telephoto. An adapter could take the total over ₹25,000.",
             "6.77″ और 2× ऑप्टिकल टेलीफ़ोटो। अडैप्टर जोड़ने से ₹25,000 पार हो सकता है।",
             "6.77″ FHD+ AMOLED · 2392 × 1080 · 120 Hz", "800 nits normal / 1,300 HBM / 3,000 peak", "800 निट्स सामान्य / 1,300 HBM / 3,000 पीक"),
        ),
        (("Compare HBM with HBM for outdoor use. Peak brightness does not describe sustained full-screen brightness, and 120 Hz does not mean 120 FPS.",
          "धूप के लिए HBM की तुलना HBM से करें। पीक ब्राइटनेस पूरी स्क्रीन की लगातार चमक नहीं बताती, और 120 Hz का मतलब 120 FPS नहीं है।"),),
    ),
    OFFICE: (
        20000,
        ("For calls, email and documents, start with 128 GB. Prefer 8 GB physical RAM if you often switch between meetings, spreadsheets and work apps.",
         "कॉल, ईमेल और दस्तावेज़ों के लिए 128 GB से शुरुआत करें। मीटिंग, शीट और ऐप्स के बीच बार-बार स्विच करते हैं तो 8 GB असली RAM देखें।"),
        (("Display / network", "डिस्प्ले / नेटवर्क"), ("Security support", "सिक्योरिटी सपोर्ट")),
        (
            ("f16", "Longer updates and sharper text", "लंबे अपडेट और साफ़ टेक्स्ट", "FHD+ AMOLED with a six-year security promise from launch. Adapter separate.",
             "FHD+ AMOLED और लॉन्च से छह साल का सिक्योरिटी वादा। अडैप्टर अलग।",
             "6.7″ FHD+ Super AMOLED · 5G", "6 years from launch", "लॉन्च से 6 साल"),
            ("p3", "Sharp display and bundled adapter", "शार्प स्क्रीन और साथ में अडैप्टर", "An AMOLED screen, 8 GB RAM and a 45 W adapter in the box.",
             "AMOLED स्क्रीन, 8 GB RAM और बॉक्स में 45 W अडैप्टर।",
             "6.67″ FHD+ AMOLED · 5G", "4 years reported under revised policy", "संशोधित नीति के तहत 4 साल की रिपोर्ट"),
            ("vivo", "Larger battery for travel", "यात्रा के लिए बड़ी बैटरी", "The largest stated battery here; its display is LCD. Capacity does not measure runtime.",
             "इस सूची में सबसे बड़ी बताई गई बैटरी; स्क्रीन LCD है। क्षमता से असली रनटाइम तय नहीं होता।",
             "6.72″ FHD+ LCD · 5G", "3 years from launch", "लॉन्च से 3 साल"),
            ("f70e", "Large battery and longer updates", "बड़ी बैटरी और लंबे अपडेट", "6,000 mAh and six years of security, but HD+ and 6 GB RAM in this variant.",
             "6,000 mAh और छह साल की सिक्योरिटी, लेकिन इस वेरिएंट में HD+ और 6 GB RAM है।",
             "6.7″ HD+ PLS LCD · 5G", "6 years from launch", "लॉन्च से 6 साल"),
        ),
        (("Ask your IT team about work profiles, authentication and minimum patch levels. Check Wi-Fi and calls where you work; these specifications do not measure call quality or runtime.",
          "IT टीम से वर्क प्रोफ़ाइल, ऑथेंटिकेटर और पैच की शर्तें पूछें। काम की जगह Wi-Fi और कॉल जाँचें; स्पेक्स इनकी क्वालिटी या रनटाइम नहीं मापते।"),),
    ),
    OIS: (
        25000,
        ("All three have AMOLED, 8 GB physical RAM and optical stabilization on the main camera. Choose by lens options, storage and total cost, not by the 50 MP number.",
         "तीनों में AMOLED, 8 GB असली RAM और मुख्य कैमरे में OIS है। सिर्फ़ 50 MP नहीं, लेंस, स्टोरेज और कुल खर्च देखकर चुनें।"),
        (("AMOLED display", "AMOLED डिस्प्ले"), ("Main camera / other lenses", "मुख्य कैमरा / अन्य लेंस")),
        (
            ("p3pro", "Lower observed price with OIS", "कम देखी गई कीमत में OIS", "Main-camera OIS and an included 80 W adapter; no ultrawide lens.",
             "मुख्य कैमरे में OIS और बॉक्स में 80 W अडैप्टर; अल्ट्रावाइड नहीं है।",
             "6.83″ curved · 2800 × 1272 · 120 Hz", "50 MP OIS · no ultrawide", "50 MP OIS · अल्ट्रावाइड नहीं"),
            ("poco", "More storage and charging", "ज़्यादा स्टोरेज और चार्जिंग", "256 GB and 90 W charging. OIS is on the main camera, not the ultrawide.",
             "256 GB और 90 W चार्जिंग। OIS मुख्य कैमरे में है, अल्ट्रावाइड में नहीं।",
             "6.67″ · 2712 × 1220 · 120 Hz", "50 MP OIS · 8 MP ultrawide", "50 MP OIS · 8 MP अल्ट्रावाइड"),
            ("nothing", "2× portraits", "2× पोर्ट्रेट", "Dedicated optical telephoto and 8 MP ultrawide. Add an adapter if you need one.",
             "अलग ऑप्टिकल टेलीफ़ोटो और 8 MP अल्ट्रावाइड। ज़रूरत हो तो अडैप्टर का खर्च जोड़ें।",
             "6.77″ · 2392 × 1080 · 120 Hz", "50 MP OIS · 50 MP 2× tele · 8 MP ultrawide", "50 MP OIS · 50 MP 2× टेली · 8 MP अल्ट्रावाइड"),
        ),
        (("OIS helps with hand shake; it cannot freeze moving people. Galaxy A36 8/128 was above budget at ₹29,999 on 28 Dec 2026. The checked Moto G86 Power showed conflicting availability and is not a main pick.",
          "OIS हाथ का कंपन कम करता है; चलते लोगों को स्थिर नहीं कर सकता। Galaxy A36 8/128 28 दिसंबर 2026 को ₹29,999 पर बजट से ऊपर था। Moto G86 Power की उपलब्धता स्पष्ट नहीं थी, इसलिए मुख्य सूची में नहीं है।"),),
    ),
}

CATALOGUE_KEYS = {
    "g45": "motorola|moto g45 5g",
    "samsung-f16": "samsung|galaxy f16 5g", "samsung-f70e": "samsung|galaxy f70e 5g",
    "samsung-f36": "samsung|galaxy f36 5g",
    "p3": "realme|p3", "poco": "poco|x7 pro", "nothing": "nothing|phone 3a",
    "f16": "samsung|galaxy f16 5g", "vivo": "vivo|t4x", "f70e": "samsung|galaxy f70e 5g",
}


def published_evidence(query, catalogue_keys):
    picks = [entry[0] for entry in DATA[query][3]]
    return {
        "shown_model_keys": [CATALOGUE_KEYS[k] for k in picks
                             if CATALOGUE_KEYS.get(k) in catalogue_keys],
        "editorial_variant_references": [
            dict(key=k, name=ITEMS[k]["name"], storage_gb=ITEMS[k]["storage"],
                 ram_gb=ITEMS[k]["ram"], price_inr=ITEMS[k]["price"],
                 checked_at=ITEMS[k]["checked"], url=ITEMS[k]["url"], live_offer=False)
            for k in picks],
    }


SUPPORT = {
    "poco": ("https://www.mi.com/global/support/faq/details/KA-522489/", "India battery", "भारत की बैटरी"),
    "nothing": ("https://support.nothing.tech/hc/en-us/articles/32978953822609-What-s-included-in-the-box-for-Phone-3a", "Box contents", "बॉक्स की सामग्री"),
    "p3": ("https://www.fonearena.com/blog/461755/realme-p4-series-realme-p3-series-android-updates-extended.html/amp", "Reported update policy", "रिपोर्ट की गई अपडेट नीति"),
    "vivo": ("https://vivonewsroom.in/press-release/power-that-lasts-performance-that-thrills-vivo-t4x-5g-is-here/", "Launch support", "लॉन्च सपोर्ट"),
    "f70e": (SAMSUNG+"samsung-india-unveils-galaxy-f70e-5g-with-showstopper-camera-ultra-smooth-display-premium-leather-finish", "Launch support", "लॉन्च सपोर्ट"),
}


# Buyer implications not already explained by the comparison table.
BUYER_LIMITS = {
    BGMI: (
        ("p3pro", "The maker lists 90 FPS; an India review reported a 90 FPS mode around launch. Neither establishes sustained performance on today’s build.",
         "कंपनी 90 FPS बताती है। लॉन्च के आसपास की भारतीय समीक्षा में भी 90 FPS मोड मिला था। इससे आज के वर्ज़न पर लगातार 90 FPS साबित नहीं होता।",
         ((REALME+"realme-p3-pro", "realme India BGMI claim", "realme India का BGMI दावा"),
          ("https://www.digit.in/reviews/mobile-phones/realme-p3-pro-review-gaming-champ-but-what-else.html", "Digit’s original gameplay review", "Digit की गेमप्ले समीक्षा"))),
        ("poco", "An India review reported a peak but did not capture average BGMI FPS. Xiaomi’s FAQ describes BGMI separately from PUBG Mobile; do not carry over results from the other game.",
         "एक भारतीय समीक्षा में सबसे ऊँचा FPS बताया गया, औसत नहीं। Xiaomi की FAQ में BGMI और PUBG Mobile अलग हैं; एक गेम का नतीजा दूसरे पर लागू मत मानें।",
         (("https://www.91mobiles.com/reviews/poco-x7-pro-review/", "91mobiles’ original BGMI test", "91mobiles का BGMI परीक्षण"),
          ("https://www.mi.com/global/support/faq/details/KA-522489/", "Xiaomi’s game-mode FAQ", "Xiaomi की गेम मोड FAQ"))),
    ),
    CLEAN_UI: (
        ("nothing", "Nothing said suggestions may reappear after certain updates. Its OS 5 page also notes a phased rollout; check the actual unit instead of assuming every box ships on the same build.",
         "Nothing के मुताबिक कुछ अपडेट के बाद सुझाव फिर दिख सकते हैं। OS 5 भी चरणों में जारी होता है; हर बॉक्स में एक ही वर्ज़न मानने के बजाय फ़ोन पर जाँचें।",
         (("https://nothing.community/d/45348/8", "Nothing’s app recommendations update", "Nothing का ऐप सुझाव अपडेट"),
          ("https://in.nothing.tech/nothing-os", "Nothing OS rollout", "Nothing OS रोलआउट"))),
        ("g45", "The quoted software experience comes from one India review around launch, not our own hands-on check or a test of today’s build.",
         "सॉफ़्टवेयर का यह अनुभव लॉन्च के आसपास की एक भारतीय समीक्षा का है। यह हमारा परीक्षण या मौजूदा वर्ज़न की जाँच नहीं है।",
         (("https://www.gadgets360.com/mobiles/reviews/moto-g45-review-6645112", "Gadgets 360 India handset review", "Gadgets 360 की भारतीय फ़ोन समीक्षा"),)),
    ),
    AMOLED: (
        ("p3", "No ultrawide lens: for group photos indoors, you may need to step back.",
         "अल्ट्रावाइड लेंस नहीं है। कमरे में ग्रुप फ़ोटो के लिए पीछे हटना पड़ सकता है।",
         (("https://www.realme.com/in/realme-p3-5g/specs", "realme India", "realme India"),
          ("https://www.91mobiles.com/hub/realme-p3-review/", "91mobiles hands-on", "91mobiles का हैंड्स-ऑन"))),
        ("poco", "A launch-period Gadgets 360 review of the X7 series reported GetApps prompts. Check notification settings on your build; the review does not establish that current software behaves the same way.",
         "लॉन्च के समय Gadgets 360 ने X7 सीरीज़ की समीक्षा में GetApps के नोटिफ़िकेशन देखे थे। अपने सॉफ़्टवेयर वर्ज़न की सेटिंग देखें; आज भी वही स्थिति है, इसकी पुष्टि नहीं है।",
         (("https://www.gadgets360.com/mobiles/reviews/poco-x7-and-x7-pro-review-7494414", "Gadgets 360 hands-on", "Gadgets 360 का हैंड्स-ऑन"),)),
    ),
    OFFICE: (
        ("f16", "The second slot is shared by SIM 2 and microSD. If you need two SIMs for work, plan to use the built-in storage.",
         "दूसरा स्लॉट SIM 2 और microSD में साझा है। काम के लिए दो SIM चाहिए, तो फ़ोन की अपनी स्टोरेज पर निर्भर रहेंगे।",
         (("https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f16-5g-green-128gb-sm-e166pzghins/", "Samsung India exact variant", "Samsung India का सही वेरिएंट"),)),
        ("vivo", "The second rear sensor helps with portraits; there is no ultrawide lens for group shots or a wide whiteboard in a tight room.",
         "दूसरा रियर सेंसर पोर्ट्रेट के लिए है। छोटे कमरे में ग्रुप फ़ोटो या चौड़े व्हाइटबोर्ड के लिए अल्ट्रावाइड लेंस नहीं है।",
         (("https://shop.vivo.com/in/product/10303?skuId=19139", "vivo India exact variant", "vivo India का सही वेरिएंट"),)),
    ),
}


def link(url, text, retail=False):
    rel = ' rel="sponsored nofollow noopener noreferrer"' if retail else ''
    return f'<a href="{esc(url, quote=True)}"{rel}>{esc(text)}</a>'


def render(query, hi, title, public_root):
    cap, short, heads, entries, notes = DATA[query]
    h = int(hi)
    def l(en, hn):
        return (en, hn)[h]
    labels = [l("Phone / exact India variant","फ़ोन / सही भारतीय वेरिएंट"), *[x[h] for x in heads],
              l("Battery / charging / box","बैटरी / चार्जिंग / बॉक्स"), l("Dated store listing","तारीख़ वाली स्टोर लिस्टिंग")]
    cards, rows = [], []
    for k, label, label_hi, reason, reason_hi, display, spec, spec_hi in entries:
        d = ITEMS[k]
        assert 0 < d['price'] < cap and d['storage'] >= 128 and (query != OIS or d['ram'] >= 8) and (query != COLLEGE or d['ram'] == 8)
        assert urlsplit(d['url']).hostname == "www.flipkart.com" and "/p/itm" in d['url']
        assert not any(key.lower().startswith("utm_") for u in (d['url'],d['maker']) for key in parse_qs(urlsplit(u).query))
        anchor = f"pick-{k}"
        route = d["route"]
        if route and hi and (public_root / ("hi"+route).strip("/") / "index.html").is_file():
            route="/hi"+route
        if route and not (public_root / route.strip("/") / "index.html").is_file():
            route=""
        direct_spec = (route or d["maker"]) if query == COLLEGE and hi else None
        if query == OFFICE and hi:
            direct_spec = {
                "f16": "/hi/phones/model-specs/samsung-galaxy-f16-5g/",
                "p3": "/hi/phones/model-specs/realme-p3/",
                "vivo": "/hi/phones/vivo-t4x-5g/",
                "f70e": "/hi/phones/samsung-galaxy-f70e-5g/",
            }[k]
        if query == STUDENT and hi:
            direct_spec = {
                "f16": "/hi/phones/model-specs/samsung-galaxy-f16-5g/",
                "p3": "/hi/phones/model-specs/realme-p3/",
                "vivo": "/hi/phones/vivo-t4x-5g/",
            }[k]
        if query == SAMSUNG25 and hi:
            # The F16 India sheet is emitted by the answers build later.
            if k == "samsung-f16":
                route = "/hi/phones/model-specs/samsung-galaxy-f16-5g/"
            direct_spec = route or None
        if query == OIS_CAMERA and hi:
            direct_spec = route or None
        if query == OIS and hi:
            # The P3 Pro has no exact public Coupon World spec route; its
            # quick card opens the exact comparison row with the India OEM link.
            direct_spec = route or None
        cards.append(f'<article><h3>{esc(l(label,label_hi))}</h3><p>{link(direct_spec or "#"+anchor,d["name"])}</p><p>{esc(l(reason,reason_hi))}</p></article>')
        sources = []
        if route and not (query in {OFFICE, STUDENT, OIS_CAMERA, OIS, SAMSUNG25} and hi and route == direct_spec):
            sources.append(link(route,l("Full India specs","भारत के पूरे स्पेक्स")))
        sources.append(link(d["maker"],l("Manufacturer specs","कंपनी के स्पेक्स")))
        if query == OFFICE25 and k == "f16":
            sources.append(link("https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f16-5g-green-128gb-sm-e166pzghins/",
                                l("Exact SKU and support date", "सही वेरिएंट और सपोर्ट की तारीख़")))
        if k in SUPPORT and (query == OFFICE or k in {"poco", "nothing"}):
            u, se, sh = SUPPORT[k]
            sources.append(link(u,l(se,sh)))
        box = {"included":l("Adapter in box","अडैप्टर बॉक्स में"),
               "listed":l("Flipkart lists adapter in box","Flipkart के अनुसार अडैप्टर बॉक्स में"),
               "separate":l("Power adapter not in box","पावर अडैप्टर बॉक्स में नहीं")}[d["packed"]]
        variant = f'{d["ram"]} GB / {d["storage"]} GB · {d["variant"]}'
        row_head = (link(direct_spec, d["name"]) if direct_spec else esc(d["name"])) + '<br><small>' + esc(variant) + '<br>' + ' · '.join(sources) + '</small>'
        retail = link(d["url"],"Flipkart ↗",True) + f'<br><small>₹{d["price"]:,} · {d["checked"]}</small>'
        cells = (esc(display),esc(l(spec,spec_hi)),f'{d["battery"]:,} mAh · {d["charge"]} W<br><small>{esc(box)}</small>',retail)
        rows.append(f'<tr id="{anchor}"><th scope="row">{row_head}</th>'+''.join(f'<td data-label="{esc(label, quote=True)}">{val}</td>' for label,val in zip(labels[1:],cells))+'</tr>')
    footer = l("These are dated phone-only listings, before bank or exchange discounts. Stock, checkout and delivery to your PIN are not confirmed. Add the cost of an adapter if you need one.",
               "ये बैंक या एक्सचेंज छूट से पहले के तारीख़ वाले फ़ोन दाम हैं। स्टॉक, चेकआउट और आपके PIN पर डिलीवरी की पुष्टि नहीं है। ज़रूरत हो तो अडैप्टर की कीमत जोड़ें।")
    caplabel=l("Compare exact India variants","भारत के सही वेरिएंट की तुलना")
    compare_id = "amoled-compare" if query == AMOLED else "answer-compare"
    jump = link("#"+compare_id,l("Compare the shortlist","शॉर्टलिस्ट की तुलना करें"))
    office_setup = ""
    quick_jump = jump
    if hi and query == OFFICE25:
        quick_jump += ' · ' + link("#office-login-check", "फ़ोन बदलने से पहले लॉगिन जाँचें")
        office_setup = (
            '<div id="office-login-check"><h3>फ़ोन बदल रहे हैं? पहले ऑफ़िस का लॉगिन पक्का करें</h3><ol>'
            '<li><strong>पैसे देने से पहले IT से पूछें:</strong> क्या यही मॉडल और Android वर्ज़न मंज़ूर हैं? '
            'कम से कम कौन-सा सिक्योरिटी पैच चाहिए? क्या कंपनी निजी फ़ोन पर वर्क प्रोफ़ाइल सेट करने देती है?</li>'
            '<li><strong>नए फ़ोन पर पहले ज़रूरी ऐप खोलें:</strong> कंपनी के बताए तरीके से ईमेल या Teams में साइन इन करें। '
            'वर्क प्रोफ़ाइल और OTP या ऐप पर आने वाली मंज़ूरी, जो आपका ऑफ़िस इस्तेमाल करता है, उसे जाँचें।</li>'
            '<li><strong>तब तक पुराना फ़ोन अपने पास रखें:</strong> Microsoft Authenticator का बैकअप वर्क अकाउंट के लिए सिर्फ़ खाता नाम लौटा सकता है। '
            'नए फ़ोन पर खाता फिर से दर्ज करें और लॉगिन चलने के बाद ही पुराने फ़ोन को रीसेट करें या एक्सचेंज में दें।</li></ol>'
            '<p>' + link("https://support.google.com/work/android/answer/7502354?hl=en", "Google: कंपनी की डिवाइस शर्तें")
            + ' · ' + link("https://support.microsoft.com/en-gb/authenticator/restore-account-credentials-from-microsoft-authenticator",
                            "Microsoft: नए फ़ोन पर Authenticator") + '</p></div>'
        )
    three_checks = ""
    if query == OIS and hi:
        quick_jump += ' · ' + link("#three-spec-checks", "तीनों शर्तें कैसे मिलाएँ?")
        three_checks = (
            '<div id="three-spec-checks"><h3>एक ही वेरिएंट में ये तीन चीज़ें मिलाएँ</h3><ol>'
            '<li><strong>स्क्रीन:</strong> डिस्प्ले के प्रकार में AMOLED लिखा होना चाहिए। '
            '120 Hz लिखा हो तो भी स्क्रीन LCD हो सकती है।</li>'
            '<li><strong>कैमरा:</strong> कंपनी के स्पेक्स में मुख्य रियर कैमरे के सामने OIS ढूँढें। '
            'सिर्फ़ EIS या वीडियो स्टेबिलाइज़ेशन लिखा है तो उसे OIS मत मानिए।</li>'
            '<li><strong>RAM:</strong> चुने हुए वेरिएंट की असली RAM कम से कम 8 GB हो। '
            '4 GB असली + 4 GB वर्चुअल को 8 GB असली मत गिनिए।</li></ol>'
            '<p>दुकान पर RAM/स्टोरेज बदलें तो नाम और दाम फिर मिलाएँ। किसी भी शर्त का साफ़ जवाब न मिले '
            'तो उस फ़ोन को तब तक सूची में न रखें।</p></div>'
        )
    student_charge = ""
    if hi and query == STUDENT:
        quick_jump += ' · ' + link("#study-charging-check", "क्लास के बीच चार्जिंग की जाँच")
        student_charge = (
            '<div id="study-charging-check"><h3>क्लास के बीच चार्ज करना है? पहले ये देखें</h3><ol>'
            '<li><strong>घर से बाहर कहाँ चार्ज करेंगे?</strong> अगर कॉलेज या हॉस्टल में थोड़ी देर ही सॉकेट मिलता है, '
            'तो देखें कि वहाँ अपना अडैप्टर और केबल ले जा सकते हैं या किसी दूसरे चार्जर पर निर्भर रहेंगे।</li>'
            '<li><strong>बॉक्स के हिसाब से बजट रखें:</strong> Galaxy F16 की देखी गई लिस्टिंग में अडैप्टर नहीं है। '
            'पहले से सही चार्जर है तो नया लेने की ज़रूरत नहीं। '
            + link(ITEMS["p3"]["maker"], "realme P3 5G") + ' में 45 W अडैप्टर साथ है। '
            + link(ITEMS["vivo"]["maker"], "vivo T4x 5G") + ' भी अडैप्टर के साथ आता है; vivo अपने चार्जर से 44 W तक बताता है।</li>'
            '<li><strong>उधार के चार्जर पर वही स्पीड न मानें:</strong> USB‑C लग जाने से पूरी स्पीड तय नहीं होती। '
            'जिस अडैप्टर और केबल का इस्तेमाल करेंगे, सेटअप के बाद उसी से थोड़ी देर चार्ज करके देखें। '
            'W से यह तय नहीं होता कि अगली क्लास तक कितनी बैटरी मिलेगी।</li></ol></div>'
        )
    if query == OIS_CAMERA and hi:
        tips = (
            '<li id="ois-lens-check"><strong>किस लेंस में OIS है?</strong> '
            'तीनों कंपनियाँ मुख्य कैमरे में OIS बताती हैं। POCO के अल्ट्रावाइड और Nothing के 2× टेलीफ़ोटो या '
            'अल्ट्रावाइड के लिए कंपनियाँ OIS नहीं बतातीं। ग्रुप फ़ोटो या दूर के पोर्ट्रेट के लिए खरीद रहे हैं? '
            'उसी लेंस में स्टेबिलाइज़ेशन देखें, सिर्फ़ फ़ोन पर लिखा OIS नहीं।</li>'
            + f'<li>{esc(notes[1][h])}</li>'
        )
    else:
        tips=''.join(f'<li>{esc(pair[h])}</li>' for pair in notes)
    if query == SAMSUNG25 and hi:
        f36 = ITEMS["samsung-f36"]
        # This fee was displayed with the saved Flipkart observation, not a
        # permanent retailer rule. A replacement record must not inherit it.
        saved_f36 = (f36["price"], f36["checked"], f36["url"]) == (
            23998, "2026-12-20",
            "https://www.flipkart.com/samsung-galaxy-f36-5g-black-128-gb/p/itm195a9802ad40d",
        )
        fit_example = ""
        if saved_f36:
            shown_fee = 129
            base_with_fee = f36["price"] + shown_fee
            room = cap - base_with_fee
            example_extra = 900
            fit_example = (
                f'20 दिसंबर की F36 लिस्टिंग में ₹{shown_fee:,} का Protect Promise शुल्क अलग दिखा था। '
                f'अगर वही शुल्क लगे, तो ₹{f36["price"]:,} + ₹{shown_fee:,} = ₹{base_with_fee:,}। '
                f'अडैप्टर और डिलीवरी के लिए मिलाकर ₹{room:,} बचेंगे। '
                f'मिसाल के लिए, दोनों पर ₹{example_extra:,} लगें तो कुल ₹{base_with_fee + example_extra:,} होगा, बजट से बाहर। '
                '₹900 सिर्फ़ हिसाब समझाने के लिए है, अडैप्टर का दर्ज दाम नहीं। '
            )
        tips = (
            '<li id="samsung-support-and-total"><h3>फ़ोन कितने साल रखना है, और पूरा खर्च कितना होगा?</h3>'
            '<p>अगर दिसंबर 2031 के आख़िर तक सिक्योरिटी अपडेट चाहिए, तो ऊपर की तारीख़ों के हिसाब से F16 उस समय तक नहीं पहुँचता; '
            'F36 और F70e पहुँचते हैं, अगर Samsung का बताया प्लान वही रहे। अपनी ज़रूरत की तारीख़ ऊपर उसी भारतीय वेरिएंट से मिलाएँ। '
            'खरीदने पर अपडेट की अवधि नए सिरे से शुरू नहीं होती।</p>'
            f'<p>{fit_example}घर में सही अडैप्टर है तो नया दाम मत जोड़ें। '
            'Samsung की 25 W Super Fast Charging चाहिए तो पुराने USB‑C अडैप्टर की PD/PPS सपोर्ट जाँचें। '
            'PIN वाला कुल दाम पहले ही शुल्क शामिल करता है तो वही शुल्क फिर न जोड़ें।</p>'
            '<p>' + link("https://www.samsung.com/in/support/mobile-devices/enable-fast-charging-and-fast-wireless-charging-samsung-galaxy/",
                         "Samsung: 25 W चार्जिंग की शर्तें") + ' · '
            + link("/hi/phones/under-25000/#u25-cost", "अपना कुल खर्च निकालें")
            + '</p></li>' + f'<li>{esc(notes[2][h])}</li>'
        )
    if query == OIS_CAMERA and not hi:
        tips += ('<li><strong>Test the lens, not just the phone:</strong> '
                 'For a family portrait, take a 1× and a 2× photo from the same spot in similar light. '
                 'Then check a photo from the ultrawide if group shots matter. The OIS in this comparison '
                 'is confirmed for the main camera, not the separate telephoto or ultrawide.</li>')
    buyer_tips = []
    for k, en, hn, refs in BUYER_LIMITS.get(query, ()):
        sources = " · ".join(link(url, l(label_en, label_hi)) for url, label_en, label_hi in refs)
        buyer_tips.append(f'<li data-buyer-note="{k}"><strong>{esc(ITEMS[k]["name"])}</strong>: {esc(l(en, hn))} <small>{sources}</small></li>')
    tips += "".join(buyer_tips)
    heads_html=''.join(f'<th scope="col">{esc(label)}</th>' for label in labels)
    byline = (l("Coupon World editorial research · 13 December 2026", "Coupon World संपादकीय रिसर्च · 13 दिसंबर 2026")
              if query in {COLLEGE, STUDENT, OFFICE25, CLEAN_UI, BGMI, OIS_CAMERA, SAMSUNG25} else l("Coupon World editorial research · 10 December 2026", "Coupon World संपादकीय रिसर्च · 10 दिसंबर 2026"))
    if query == OIS and hi:
        byline = "Coupon World संपादकीय रिसर्च · समीक्षा 14 दिसंबर 2026"
    if query == SAMSUNG25 and hi:
        byline = "Coupon World संपादकीय रिसर्च · समीक्षा 15 दिसंबर 2026"
    college_extras = ""
    if query == COLLEGE:
        prefix = "/hi" if hi else ""
        alternatives = l("Want a study-first guide without a strict 8 GB rule?", "8 GB की शर्त के बिना पढ़ाई वाले फ़ोन देखना चाहते हैं?")
        a36 = l("The main budget guide checked Galaxy A36 8 GB / 128 GB at ₹27,999 on 10 Dec. That listing did not fit ₹25,000.",
                "मुख्य बजट गाइड में 10 दिसंबर को Galaxy A36 8 GB / 128 GB की लिस्टिंग ₹27,999 थी। वह लिस्टिंग ₹25,000 के अंदर नहीं थी।")
        faqs = (
            (l("Is 4 GB plus 4 GB virtual RAM equal to 8 GB physical?", "क्या 4 GB और 4 GB वर्चुअल RAM मिलकर 8 GB असली RAM बनती है?"),
             l("No. Virtual RAM borrows internal storage. Look for 8 GB as the physical RAM figure on the exact listing.",
               "नहीं। वर्चुअल RAM फ़ोन की स्टोरेज इस्तेमाल करती है। उसी लिस्टिंग में असली RAM 8 GB होनी चाहिए।")),
            (l("Is 128 GB enough for college?", "क्या कॉलेज के लिए 128 GB पर्याप्त है?"),
             l("Start with 128 GB for notes, PDFs and streamed classes. Choose 256 GB if you download many lectures or record a lot of video.",
               "नोट्स, PDF और ऑनलाइन क्लास के लिए 128 GB से शुरू करें। बहुत से लेक्चर डाउनलोड करते हैं या अक्सर वीडियो रिकॉर्ड करते हैं तो 256 GB देखें।")),
            (l("Can I compare just the phone price?", "क्या सिर्फ़ फ़ोन की कीमत मिलाना पर्याप्त है?"),
             l("Compare the final seller total for your PIN. Add a charger only if you need one and it is not included; do not count conditional discounts until checkout applies them.",
               "अपने PIN का अंतिम विक्रेता दाम मिलाएँ। चार्जर का खर्च तभी जोड़ें जब ज़रूरत हो और बॉक्स में न हो। शर्त वाली छूट तभी गिनें जब चेकआउट पर लगे।")),
        )
        college_extras = (f'<section id="college-faq"><h2>{l("College buying questions","कॉलेज के लिए खरीद सवाल")}</h2>'
                          + "".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faqs)
                          + f'<p>{esc(a36)} {link(prefix + "/phones/under-25000/", l("Budget guide and calculator","बजट गाइड और कैलकुलेटर"))}</p>'
                          + f'<p>{link(prefix + "/answers/phone-for-student-under-25000/", alternatives)}</p></section>')
    if query == STUDENT:
        prefix = "/hi" if hi else ""
        questions = (
            (l("Do students need 8 GB RAM?", "क्या विद्यार्थियों के लिए 8 GB RAM ज़रूरी है?"),
             l("Not for every student. A 6 GB physical RAM model can suit streamed lessons and notes if it meets your app requirements. Consider 8 GB if you regularly keep classes, notes and the browser open together.",
               "हर विद्यार्थी के लिए नहीं। अगर ज़रूरी ऐप ठीक चलें तो ऑनलाइन क्लास और नोट्स के लिए 6 GB असली RAM वाला फ़ोन भी ठीक हो सकता है। अगर क्लास, नोट्स और ब्राउज़र साथ खुले रहते हैं, तो 8 GB देखें।")),
            (l("Is 120 Hz necessary for reading PDFs?", "क्या PDF पढ़ने के लिए 120 Hz ज़रूरी है?"),
             l("No. It can make scrolling smoother, but small text depends more on resolution, screen size and how far you zoom.",
               "नहीं। स्क्रॉलिंग स्मूद हो सकती है, लेकिन छोटा टेक्स्ट पढ़ने में रिज़ॉल्यूशन, स्क्रीन साइज़ और ज़ूम ज़्यादा मायने रखते हैं।")),
            (l("What should I check before paying for online classes?", "ऑनलाइन क्लास के लिए खरीदने से पहले क्या जाँचूँ?"),
             l("Check the school app, camera and microphone permissions, and Wi-Fi or mobile coverage at your usual desk. None of these listings is a measured video-call or battery test.",
               "स्कूल ऐप, कैमरा और माइक्रोफ़ोन की अनुमति, और पढ़ने की जगह पर Wi-Fi या मोबाइल कवरेज देखें। ये लिस्टिंग वीडियो कॉल या बैटरी का टेस्ट नहीं हैं।")),
        )
        college_extras = (f'<section id="student-study-faq"><h2>{l("Study buying questions","पढ़ाई के लिए खरीद सवाल")}</h2>'
                          + "".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in questions)
                          + f'<p>{link(prefix + "/answers/phone-for-student-under-18000/", l("Student phones under ₹18,000","₹18,000 से कम में विद्यार्थियों के लिए फ़ोन"))} · '
                          + f'{link(prefix + "/answers/25000-tak-8gb-ram-mobile-college-use/", l("College phones with 8 GB physical RAM","कॉलेज के लिए 8 GB असली RAM वाले फ़ोन"))} · '
                          + f'{link(prefix + "/phones/under-25000/", l("₹25,000 guide and checkout calculator","₹25,000 गाइड और चेकआउट कैलकुलेटर"))}</p></section>')
    if query == OFFICE25:
        prefix = "/hi" if hi else ""
        questions = (
            (l("Will Teams or Outlook enroll on these phones?", "क्या इन फ़ोनों पर Teams या Outlook का वर्क अकाउंट चलेगा?"),
             l("Only your employer can confirm enrollment. A managed Work Profile separates work and personal apps, but the organisation can require specific models, Android versions or patches.",
               "एनरोलमेंट की पुष्टि IT टीम ही कर सकती है। वर्क प्रोफ़ाइल काम और निजी ऐप अलग रखती है, लेकिन कंपनी कुछ मॉडल, Android वर्ज़न या पैच अनिवार्य कर सकती है।")),
            (l("Can I keep two numbers and a memory card?", "क्या दो नंबर और मेमोरी कार्ड साथ रख सकता हूँ?"),
             l("On the F16, the memory card uses the second SIM slot. vivo lists two nano-SIM slots and no memory expansion on the T4x. Consider built-in storage first if you need both numbers.",
               "F16 में मेमोरी कार्ड दूसरे SIM स्लॉट में लगता है। vivo T4x में दो नैनो SIM हैं, लेकिन मेमोरी बढ़ाने का विकल्प नहीं है। दो नंबर चाहिए तो पहले फ़ोन की अपनी स्टोरेज देखें।")),
            (l("Do I need to spend the full ₹25,000?", "क्या पूरे ₹25,000 खर्च करना ज़रूरी है?"),
             l("Not for basic mail, calls and documents if an approved, less expensive model meets your needs. Compare the actual price with any adapter and delivery cost.",
               "ज़रूरी नहीं, अगर कम कीमत वाला IT से स्वीकृत मॉडल ईमेल, कॉल और दस्तावेज़ की ज़रूरत पूरी करता हो। अडैप्टर और डिलीवरी समेत कुल दाम मिलाएँ।")),
        )
        college_extras = (f'<section id="office-25k-faq"><h2>{l("Office phone buying questions","ऑफ़िस के फ़ोन की खरीद के सवाल")}</h2>'
                          + "".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in questions)
                          + f'<p>{link("https://support.google.com/work/android/answer/6191949", l("Google’s Work Profile guide", "Google की वर्क प्रोफ़ाइल गाइड"))} · '
                          + f'{link(prefix + "/answers/phone-for-office-use-under-20000/", l("Office phones under ₹20,000", "₹20,000 से कम के ऑफ़िस फ़ोन"))} · '
                          + f'{link(prefix + "/phones/under-25000/", l("₹25,000 guide and checkout calculator", "₹25,000 गाइड और चेकआउट कैलकुलेटर"))}</p></section>')
    if query == CLEAN_UI:
        prefix = "/hi" if hi else ""
        questions = (
            (l("Does a clean interface mean no pre-installed apps?", "क्या साफ़ इंटरफ़ेस का मतलब है कि कोई ऐप पहले से नहीं होगा?"),
             l("No. The interface, built-in apps and optional recommendations are separate. Try the setup on the exact model and current software version before you decide.",
               "नहीं। इंटरफ़ेस, फ़ोन के साथ आने वाले ऐप और वैकल्पिक सुझाव अलग-अलग हैं। फ़ैसला करने से पहले उसी मॉडल और मौजूदा सॉफ़्टवेयर में सेटअप देखें।")),
            (l("Can I uninstall every pre-installed app?", "क्या पहले से इंस्टॉल सारे ऐप हटा सकते हैं?"),
             l("No. Some system apps cannot be removed. Check whether the app can be uninstalled or disabled, or whether only its notifications can be silenced. Leave security and update services enabled.",
               "नहीं। कुछ सिस्टम ऐप नहीं हटते। देखें कि ऐप हट या बंद हो सकता है, या सिर्फ़ उसके नोटिफ़िकेशन बंद कर सकते हैं। सिक्योरिटी और अपडेट सेवाएँ चालू रखें।")),
            (l("Do longer updates prove fewer recommendations?", "क्या लंबे अपडेट का मतलब कम ऐप सुझाव है?"),
             l("No. Update commitments describe software or security support. They do not measure the number of apps or guarantee an ad-free setup.",
               "नहीं। अपडेट का वादा सॉफ़्टवेयर या सिक्योरिटी सपोर्ट बताता है। इससे ऐप की संख्या या विज्ञापन-मुक्त सेटअप की गारंटी नहीं मिलती।")),
        )
        college_extras = (f'<section id="clean-ui-faq"><h2>{l("Questions about extra apps and ads","फालतू ऐप्स और विज्ञापनों पर आम सवाल")}</h2>'
                          + "".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in questions)
                          + f'<p>{link("https://support.nothing.tech/hc/en-us/articles/33944166911761-How-do-I-uninstall-an-app", l("Nothing app removal help", "ऐप हटाने पर Nothing की मदद"))} · '
                          + f'{link(prefix + "/answers/phone-for-office-use-under-25000/", l("Compare work and security requirements", "ऑफ़िस और सिक्योरिटी की ज़रूरतें मिलाएँ"))} · '
                          + f'{link(prefix + "/phones/under-25000/", l("₹25,000 guide and checkout calculator", "₹25,000 गाइड और चेकआउट कैलकुलेटर"))}</p></section>')
    if query == SAMSUNG25:
        prefix = "/hi" if hi else ""
        a36 = "https://www.flipkart.com/samsung-a36-5g-dark-blue-128-gb/p/itm2efbf47502056?param=436466"
        f70pro = "https://www.flipkart.com/samsung-galaxy-f70-pro-5g-alpha-black-128-gb/p/itm37bbb9ed78024"
        college_extras = (
            f'<section id="samsung-over-budget"><h2>{l("Why two older picks are out of this shortlist", "दो पुराने विकल्प अब इस सूची में क्यों नहीं हैं?")}</h2>'
            f'<p>{l("On 13 Dec 2026, Flipkart listed the exact Galaxy A36 5G 8/128 GB Dark Blue at ₹39,499 and the Galaxy F70 Pro 5G 6/128 GB Alpha Black at ₹37,999 before fees and discounts. Older references do not make those variants current under-budget picks.", "13 दिसंबर 2026 को Flipkart पर Galaxy A36 5G 8/128 GB Dark Blue ₹39,499 और Galaxy F70 Pro 5G 6/128 GB Alpha Black ₹37,999 दिखे। ये शुल्क और छूट से पहले के दाम हैं। पुरानी कीमतों के आधार पर इन्हें अभी बजट में न मानें।")}</p>'
            f'<p>{l("Update, 20 Dec 2026: the same Dark Blue Galaxy A36 (8 GB / 128 GB) was listed at ₹29,999 before fees, still above ₹25,000.", "20 दिसंबर 2026 की नई जाँच: वही Dark Blue Galaxy A36 (8 GB / 128 GB) शुल्क से पहले ₹29,999 दिखा, यानी अब भी ₹25,000 से ऊपर।")}</p>'
            f'<p>{link(a36, l("A36 checked variant", "A36 का जाँचा वेरिएंट"), True)} · {link(f70pro, l("F70 Pro checked variant", "F70 Pro का जाँचा वेरिएंट"), True)}</p>'
            f'<p>{link(prefix + "/phones/under-25000/", l("₹25,000 guide and checkout calculator", "₹25,000 गाइड और चेकआउट कैलकुलेटर"))}</p></section>')
    if query == OIS_CAMERA:
        prefix = "/hi" if hi else ""
        college_extras = (
            f'<p id="camera-related">{link(prefix + "/answers/phone-under-25000-with-amoled-ois-and-8gb-ram/", l("Also need AMOLED and 8 GB RAM? See the combined checklist.", "AMOLED और 8 GB RAM भी चाहिए? तीनों शर्तों वाली गाइड देखें।"))}</p>')
    if query == OIS_CAMERA and not hi:
        room = {key: cap - ITEMS[key]["price"] for key in ("p3pro", "poco", "nothing")}
        college_extras = (
            '<section id="ois-checkout-room"><h2>Will the phone and charger fit your budget?</h2>'
            '<p>Using the dated phone-only listings above, this is the amount left before reaching ₹25,000:</p>'
            f'<ul><li>realme P3 Pro: <strong>₹{room["p3pro"]:,}</strong></li>'
            f'<li>POCO X7 Pro: <strong>₹{room["poco"]:,}</strong></li>'
            f'<li>Nothing Phone (3a): <strong>₹{room["nothing"]:,}</strong></li></ul>'
            '<p>These amounts are not discounts or current prices. Add delivery and any required fees. '
            'If you choose the Nothing and need to buy an adapter, add that too. '
            'An existing compatible adapter costs you nothing extra, but may not deliver the phone’s maximum charging rate.</p>'
            '<p>' + link("/phones/under-25000/#u25-cost", "Calculate your current delivered total") + '</p></section>'
            + college_extras
        )
    if query == BGMI:
        college_extras = (
            f'<section id="bgmi-game-settings"><h2>{l("How to check 90 or 120 FPS in BGMI","BGMI में 90 या 120 FPS कैसे जाँचें?")}</h2>'
            f'<p>{l("In BGMI, open Graphics & Audio and select Smooth. For 90 FPS, look for the corresponding frame-rate option. For 120 FPS, look for Ultra Extreme. If that option is absent, do not infer support from the phone display or a PUBG Mobile test.", "BGMI में Graphics & Audio खोलें और Smooth चुनें। 90 FPS के लिए फ़्रेम रेट का विकल्प देखें। 120 FPS के लिए Ultra Extreme देखें। विकल्प नहीं दिखता तो स्क्रीन या PUBG Mobile की समीक्षा से समर्थन न मानें।")}</p>'
            f'<p>{link("https://www.battlegroundsmobileindia.com/en/news/10665",l("KRAFTON: 90 FPS","KRAFTON: 90 FPS"))} · '
            f'{link("https://bgmi.helpshift.com/hc/en/6-bgmi/faq/710-guide-on-enabling-120-fps-in-bgmi/",l("KRAFTON: 120 FPS","KRAFTON: 120 FPS"))}</p></section>')
    bgmi_intro = ""
    if query == BGMI:
        bgmi_intro = (
            f'<section class="amoled-guide" id="what-is-bgmi"><h2>{l("What is BGMI, and why does it matter when buying a phone?", "BGMI क्या है और फ़ोन खरीदते समय इसका क्या मतलब है?")}</h2>'
            f'<p>{l("BGMI stands for Battlegrounds Mobile India. It is an online multiplayer game from KRAFTON. In its classic mode, you can play alone or as a team; the last player or team still in the match wins.", "BGMI का पूरा नाम Battlegrounds Mobile India है। यह KRAFTON का ऑनलाइन मोबाइल गेम है। इसके क्लासिक मोड में आप अकेले या टीम के साथ खेलते हैं। मैच के अंत तक बचा खिलाड़ी या टीम जीतती है।")}</p>'
            f'<p>{l("If you do not play BGMI, you do not need to buy a phone for it. If you do, higher FPS (frames per second) can make movement look smoother. Check that the game offers the setting on that phone and that it stays smooth after the phone warms up.", "अगर आप BGMI नहीं खेलते, तो फ़ोन चुनते समय इसकी चिंता करने की ज़रूरत नहीं। अगर खेलते हैं, तो ज़्यादा FPS यानी हर सेकंड ज़्यादा फ़्रेम से गेम की हलचल ज़्यादा स्मूद दिख सकती है। उसी फ़ोन में गेम की सेटिंग देखें और जाँचें कि फ़ोन गरम होने के बाद भी गेम स्मूद चलता है या नहीं।")}</p>'
            f'<p>{link("https://www.battlegroundsmobileindia.com/en", l("Official BGMI site", "BGMI की आधिकारिक साइट"))}</p></section>')
    camera_glossary = ""
    if query == OIS_CAMERA:
        camera_glossary = (
            f'<aside class="quick-answer" id="ois-and-amoled" aria-labelledby="ois-and-amoled-title">'
            f'<h3 id="ois-and-amoled-title">{l("OIS and AMOLED: what do they mean?", "OIS और AMOLED क्या हैं?")}</h3>'
            f'<p><strong>OIS (Optical Image Stabilization):</strong> {l("The camera moves a lens or sensor slightly to offset hand shake. It can reduce blur in a handheld photo of a still subject, but it cannot stop a moving subject from blurring.", "कैमरा लेंस या सेंसर को थोड़ा हिलाकर हाथ के कंपन का असर कम करता है। कम रोशनी में स्थिर चीज़ की फ़ोटो कम धुंधली आ सकती है, लेकिन इससे दौड़ते बच्चे या पालतू जानवर का धुंधलापन नहीं रुकता।")}</p>'
            f'<p><strong>AMOLED (Active Matrix Organic Light-Emitting Diode):</strong> {l("Each screen pixel makes its own light and can switch off for deep blacks. That helps contrast when watching a video or viewing photos; it does not improve the camera, and outdoor brightness differs by phone.", "इस स्क्रीन के पिक्सल खुद रोशनी देते हैं और काला दिखाने के लिए बंद हो सकते हैं। इससे वीडियो या फ़ोटो में काला ज़्यादा गहरा दिखता है। इससे कैमरा बेहतर नहीं होता, और धूप में स्क्रीन कितनी साफ़ दिखेगी यह फ़ोन पर निर्भर है।")}</p>'
            f'<p>{link("https://www.samsung.com/in/smartphones/galaxy-a/ampyourawesome/", l("OIS explained", "OIS का स्रोत"))} · '
            f'{link("https://www.samsung.com/in/support/mobile-devices/what-is-the-difference-between-amoled-and-super-amoled/", l("AMOLED explained", "AMOLED का स्रोत"))}</p></aside>')
    office_call_check = ""
    if query == OFFICE and hi:
        office_call_check = (
            '<section class="quick-answer" id="office-call-check" aria-labelledby="office-call-check-title">'
            '<h2 id="office-call-check-title">ऑफ़िस की कॉल: दो मिनट में क्या जाँचें?</h2>'
            '<ol><li>जिस ऐप पर आपकी मीटिंग होती है, उसी में किसी साथी को कॉल करें। '
            'पहले फ़ोन कान पर लगाकर सुनें और उनसे पूछें कि आपकी आवाज़ साफ़ आ रही है या नहीं।</li>'
            '<li>उसी कॉल में अपने Bluetooth इयरफ़ोन लगाकर वही बात दोहराएँ। '
            'अगर आवाज़ सिर्फ़ इयरफ़ोन पर बिगड़े, तो फ़ोन बदलने से पहले इयरफ़ोन और उसकी सेटिंग जाँचें।</li>'
            '<li>जिस जगह से काम करते हैं, वहाँ Wi‑Fi और मोबाइल डेटा पर अलग-अलग छोटी कॉल करें। '
            'अगर एक ही नेटवर्क पर आवाज़ कटे, तो पहले कनेक्शन जाँचें।</li></ol>'
            '<p>ये आपके ऐप, इयरफ़ोन और नेटवर्क की जाँच है। हमने इन फ़ोनों की कॉल क्वालिटी का टेस्ट नहीं किया है।</p></section>'
        )
    quick_body = f"<p>{esc(short[h])}</p>"
    decisions = (f'<section class="amoled-guide"><h2>{l("What to check first, by need","ज़रूरत के हिसाब से पहले क्या देखें")}</h2>'
                 f'<div class="amoled-decisions">{"".join(cards)}</div></section>')
    if query == OIS and not hi:
        budget_room = {key: cap - ITEMS[key]["price"] for key in ("p3pro", "poco", "nothing")}
        pick_reasons = {
            "p3pro": ("Best value if you mainly use the main camera",
                      "80 W adapter in the box; no dedicated ultrawide."),
            "poco": ("Best if you want 256 GB",
                     "Double the storage of the other two checked variants, plus an ultrawide."),
            "nothing": ("Best fit for 2× portraits",
                        f'A dedicated 2× zoom lens, but only ₹{budget_room["nothing"]:,} left below the cap '
                        'at the saved price. If you need a new adapter, check the total first.'),
        }
        picks = []
        for key, *_ in entries:
            item_data = ITEMS[key]
            label, caveat = pick_reasons[key]
            price = f'₹{item_data["price"]:,}'
            storage = f'{item_data["ram"]}/{item_data["storage"]} GB'
            picks.append(f'<li><strong>{esc(label)}:</strong> {link("#pick-" + key, item_data["name"])} '
                         f'({storage}, {price}). {esc(caveat)}</li>')
        quick_body = (
            '<p>All three exact India variants below have an AMOLED screen, 8 GB of physical RAM and optical image '
            'stabilization (OIS) on the main rear camera.</p>'
            '<p><strong>Saved Flipkart prices:</strong> See the dated rows below. Before delivery and any checkout fees. '
            'These are not live offers.</p>'
            f'<ul id="combined-spec-picks">{"".join(picks)}</ul>'
        )
        decisions = ""
        quick_jump += ' · ' + link("#combined-spec-checks", "Check another phone against all three requirements")
        three_checks = (
            '<div id="combined-spec-checks"><h3>Check all three on the same listing</h3>'
            '<ol><li><strong>AMOLED:</strong> 120 Hz describes refresh rate, not panel type. '
            'A 120 Hz LCD does not qualify.</li>'
            '<li><strong>Main-camera OIS:</strong> look for optical stabilization on the main rear lens. '
            'Electronic stabilization (EIS) alone does not qualify.</li>'
            '<li><strong>8 GB physical RAM:</strong> choose the exact listing. '
            'A phone advertised as 4 GB + 4 GB virtual RAM does not qualify.</li></ol>'
            '<p><strong>Keep the ₹25,000 cap on the delivered total:</strong> add delivery, checkout fees '
            'and an adapter if you need one. '
            + link("/phones/under-25000/#u25-cost", "Check your total with the cost calculator")
            + '.</p></div>'
        )
        footer = ("The table documents the exact storage, colour and seller listing behind each pick. "
                  "Check the same variant and stock for your PIN before buying.")
    return (f'<h1>{esc(title)}</h1><p class="byline">{byline}</p>'
            f'<section class="quick-answer" id="answer-quick"><h2>{l("Short answer","सीधा जवाब")}</h2>{quick_body}<p>{quick_jump}</p></section>'
            f'{bgmi_intro}'
            f'{decisions}'
            f'{office_call_check}'
            f'<section class="answer-numbers" id="{compare_id}"><h2>{caplabel}</h2><p>{esc(footer)}</p>'
            f'{camera_glossary}'
            f'<div class="table-wrap" tabindex="0" role="region" aria-label="{caplabel}"><table class="answer-glance student-compare curated-compare"><caption>{caplabel}</caption>'
            f'<thead><tr>{heads_html}</tr></thead><tbody>{"".join(rows)}</tbody></table></div></section>'
            f'<section id="answer-checks"><h2>{l("Before you pay","पैसे देने से पहले")}</h2>{office_setup}{student_charge}{three_checks}<ul>{tips}'
            f'<li>{l("Compare the exact RAM and storage, seller warranty and total delivered cost. The shortlist is research-based, not a hands-on ranking.","सही RAM और स्टोरेज, विक्रेता की वारंटी और डिलीवरी समेत कुल दाम मिलाएँ। यह रिसर्च पर आधारित सूची है, हैंड्स-ऑन रैंकिंग नहीं।")}</li></ul><p>{jump}</p></section>' + college_extras)

"""Bilingual buyer explanations, not handset data or ranking inputs."""
from html import escape

A06 = "samsung|galaxy a06 5g"
GUIDE = "/guides/smartphone-buying-guide/"
IEC = "https://webstore.iec.ch/en/publication/2447"
SAMSUNG_IP = "https://www.samsung.com/in/support/mobile-devices/ip-ratings-guide-for-samsung/"
# key, English title, Hindi title, English explanation, Hindi explanation
GROUPS = (
    ("Performance and storage", "स्पीड और फ़ाइलों की जगह", (
        ("chipset", "Chipset / SoC", "चिपसेट / SoC", "The main chip combines the CPU, GPU and other components. The CPU runs app instructions; cooling matters in long games, even on two phones with the same chip.", "फ़ोन की मुख्य चिप में CPU, GPU और दूसरे हिस्से होते हैं। CPU ऐप चलाने का काम करता है। लंबे गेम में कूलिंग भी मायने रखती है, भले ही दो फ़ोन में चिप एक हो।"),
        ('cpu', 'CPU (Central Processing Unit)', 'CPU (सेंट्रल प्रोसेसिंग यूनिट)', 'Runs instructions for the operating system and apps. More cores or higher GHz alone do not tell you how fast a phone will feel. Compare real app speed and sustained performance.', 'फ़ोन के सिस्टम और ऐप के निर्देश चलाता है। सिर्फ़ ज़्यादा कोर या GHz से तेज़ फ़ोन तय नहीं होता। ऐप खुलने और लंबे इस्तेमाल की स्पीड देखें।'),
        ('manufacturing', 'Chip process (nm) and cooling', 'चिप की बनावट (nm) और कूलिंग', 'A process name describes a chip-making generation, not one literal transistor size. Power use and sustained speed also depend on chip design, software and phone cooling.', 'nm वाली संख्या चिप बनाने की पीढ़ी का नाम है। बैटरी और लंबे गेम की स्पीड चिप के डिज़ाइन, सॉफ़्टवेयर और कूलिंग पर भी निर्भर है।'),
        ('memory-type', 'LPDDR4X, LPDDR5 and LPDDR5X', 'LPDDR4X, LPDDR5 और LPDDR5X', 'These are RAM standards, not storage sizes. Check how much physical RAM the exact variant has before comparing its generation.', 'ये RAM के प्रकार हैं, स्टोरेज की मात्रा नहीं। पीढ़ी देखने से पहले अपने वेरिएंट की असली RAM देखें।'),
        ("gpu", "GPU (Graphics Processing Unit)", "GPU (ग्राफ़िक्स प्रोसेसर)", "Draws graphics for games and apps. Check your game's frame-rate test on the exact phone; the GPU name alone cannot tell you the FPS.", "गेम और ऐप के ग्राफ़िक्स बनाता है। कितना FPS मिलेगा, इसके लिए उसी फ़ोन पर अपने गेम का टेस्ट देखें।"),
        ("ram", "Physical RAM and virtual RAM", "असली RAM और वर्चुअल RAM", "RAM is working space for open apps. Virtual RAM uses the phone's storage. 4 GB plus 4 GB virtual is not 8 GB of physical RAM.", "खुली ऐप्स के काम की जगह RAM है। वर्चुअल RAM स्टोरेज का हिस्सा इस्तेमाल करती है। 4 GB असली और 4 GB वर्चुअल मिलकर 8 GB असली RAM नहीं बनती।"),
        ("storage", "Storage, eMMC and UFS", "स्टोरेज, eMMC और UFS", "Storage holds apps, photos and downloads. eMMC and UFS are types of internal storage. UFS is generally faster, but compare the stated version and exact variant.", "ऐप, फ़ोटो और डाउनलोड स्टोरेज में रहते हैं। eMMC और UFS अंदर की स्टोरेज के प्रकार हैं। UFS आम तौर पर तेज़ है; फिर भी अपना वेरिएंट और उसका अलग संस्करण मिलाएँ।"),
        ("microsd", "microSD and hybrid SIM tray", "microSD और हाइब्रिड SIM ट्रे", "A microSD card adds space for files, not RAM. In a hybrid tray, the shared slot takes either a second SIM or a microSD card.", "microSD कार्ड फ़ाइलों के लिए जगह बढ़ाता है, RAM नहीं। हाइब्रिड ट्रे में साझा स्लॉट में दूसरी SIM या microSD कार्ड में से एक लगता है।"),
    )),
    ("Display", "स्क्रीन", (
        ("resolution", "Screen size and resolution", "स्क्रीन का आकार और रिज़ोल्यूशन", "Inches measure the screen diagonally. Resolution counts pixels. At the same size, more pixels can make small text sharper; check the stated pixel count as well as the HD+ or FHD+ label.", "इंच स्क्रीन की तिरछी लंबाई है। रिज़ोल्यूशन पिक्सल की गिनती है। बराबर आकार पर ज़्यादा पिक्सल से छोटे अक्षर साफ़ दिख सकते हैं। HD+ या FHD+ के साथ पिक्सल संख्या भी देखें।"),
        ('ppi', 'Pixel density (PPI)', 'पिक्सल घनत्व (PPI)', 'Pixels per inch measures how closely pixels are packed. At a similar viewing distance, more PPI can make small text look sharper.', 'PPI बताता है एक इंच में कितने पिक्सल हैं। एक जैसी दूरी से देखने पर ज़्यादा PPI छोटे अक्षरों को साफ़ दिखा सकता है।'),
        ('hdr', 'HDR, HDR10+ and Dolby Vision', 'HDR, HDR10+ और Dolby Vision', 'HDR video can show a wider range between dark and bright areas. The phone, app and video must support the format; the badge alone does not tell you how good it will look.', 'HDR वीडियो में अँधेरे और उजाले के बीच ज़्यादा फर्क दिख सकता है। फ़ोन, ऐप और वीडियो में उस फ़ॉर्मैट का सपोर्ट चाहिए। सिर्फ़ बैज देखकर तस्वीर की गुणवत्ता न मानें।'),
        ('touch', 'Touch sampling rate', 'टच सैंपलिंग रेट', 'How often the phone checks for a touch, not how often the display refreshes. Peak figures may only apply in certain modes.', 'फ़ोन उँगली का स्पर्श कितनी बार जाँचता है। यह स्क्रीन रिफ्रेश रेट से अलग है। अधिकतम संख्या किसी खास मोड में ही मिल सकती है।'),
        ('glass', 'Screen protection and cover glass', 'स्क्रीन की सुरक्षा और ऊपर का ग्लास', 'A named cover-glass grade is not a drop guarantee. Check the exact grade and whether a screen protector is included before budgeting for extras.', 'किसी खास ग्लास का नाम होने से गिरने पर बचने की गारंटी नहीं मिलती। सही ग्रेड देखें और पता करें कि बॉक्स में स्क्रीन प्रोटेक्टर मिलता है या नहीं।'),
        ("display", "LCD, PLS LCD and AMOLED", "LCD, PLS LCD और AMOLED", "An LCD uses a backlight; PLS is an LCD type. AMOLED pixels emit their own light and can switch off for deeper blacks. Outdoor visibility also depends on brightness.", "LCD में पीछे से रोशनी आती है; PLS एक LCD प्रकार है। AMOLED के पिक्सल अपनी रोशनी देते हैं और काला दिखाने के लिए बंद हो सकते हैं। धूप में स्क्रीन कैसी दिखेगी, इसके लिए चमक भी देखें।"),
        ("refresh", "Refresh rate (Hz) and frame rate (FPS)", "रिफ्रेश रेट (Hz) और गेम FPS", "Hz is how often the screen can redraw each second. FPS counts frames the game produces. 120 Hz may make scrolling smoother but does not guarantee 120 FPS.", "Hz बताता है स्क्रीन एक सेकंड में कितनी बार नया चित्र दिखा सकती है। FPS बताता है गेम कितने चित्र बनाता है। 120 Hz से स्क्रॉल स्मूद हो सकता है, पर 120 FPS तय नहीं।"),
        ("nits", "Brightness (nits)", "स्क्रीन की चमक (nits)", "Nits measure screen brightness. A brief peak on a small part of the screen may not match sustained full-screen brightness outdoors.", "निट्स चमक का माप है। स्क्रीन के छोटे हिस्से की कुछ देर की अधिकतम चमक को धूप में पूरी स्क्रीन की चमक न समझें।"),
    )),
    ("Camera", "कैमरा", (
        ("mp", "MP (megapixels)", "MP (मेगापिक्सल)", "One megapixel is one million pixels. More pixels can help retain detail, but sensor, light, lens and processing also affect the photo. Compare sample photos in the light you use.", "एक मेगापिक्सल दस लाख पिक्सल है। ज़्यादा पिक्सल से बारीकी मिल सकती है, पर रोशनी, सेंसर, लेंस और सॉफ़्टवेयर भी असर डालते हैं। जैसी रोशनी में फोटो लेना है, वैसे नमूने देखें।"),
        ('sensor', 'Sensor size and aperture (f-number)', 'सेंसर का आकार और अपर्चर (f-number)', 'Sensor size and lens aperture affect light capture. A smaller f-number means a wider relative aperture; judge low-light results from real samples, not either number alone.', 'सेंसर का आकार और लेंस का अपर्चर रोशनी पर असर डालते हैं। छोटा f-number अपेक्षाकृत खुला अपर्चर बताता है। कम रोशनी की तस्वीरें देखकर ही फैसला करें।'),
        ('zoom', 'Optical and digital zoom', 'ऑप्टिकल और डिजिटल ज़ूम', 'Optical zoom changes the view through the lens; digital zoom crops and enlarges. Compare samples at the zoom level you will actually use.', 'ऑप्टिकल ज़ूम लेंस से दृश्य बदलता है। डिजिटल ज़ूम तस्वीर को काटकर बड़ा करता है। जिस दूरी पर फ़ोटो लेते हैं, उसी ज़ूम का नमूना देखें।'),
        ('af', 'Autofocus, PDAF and fixed focus', 'ऑटोफोकस, PDAF और फिक्स्ड फोकस', 'Autofocus adjusts where the lens is sharp. Phase-detection autofocus (PDAF) helps estimate the adjustment. A fixed-focus camera does not refocus for different distances.', 'ऑटोफोकस दूरी के हिसाब से लेंस को सेट करता है। PDAF यह अंदाज़ा लगाने का एक तरीका है। फिक्स्ड फोकस वाला कैमरा हर दूरी के लिए फिर से फ़ोकस नहीं करता।'),
        ("ois", "OIS and EIS", "OIS और EIS", "Optical Image Stabilization moves the lens or sensor slightly to offset hand shake. Electronic Image Stabilization uses software, sometimes cropping video. OIS cannot freeze a moving subject.", "ऑप्टिकल इमेज स्टेबिलाइज़ेशन में लेंस या सेंसर थोड़ा हिलकर हाथ की कंपन की भरपाई करता है। EIS सॉफ़्टवेयर से वीडियो संभालता है और कभी फ्रेम थोड़ा काटता है। OIS दौड़ते बच्चे को अपने-आप साफ़ नहीं दिखाता।"),
        ("lenses", "Main, ultrawide, telephoto and depth", "मुख्य, अल्ट्रावाइड, टेलीफ़ोटो और डेप्थ कैमरा", "The main camera is for everyday shots. Ultrawide fits more into the same frame; a separate telephoto helps frame distant subjects. A depth sensor helps judge distance and is not an extra wide-angle lens.", "मुख्य कैमरा रोज़ की फ़ोटो के लिए है। अल्ट्रावाइड में छोटे कमरे में भी ज़्यादा लोग आ सकते हैं। टेलीफ़ोटो दूर की चीज़ को फ्रेम में बड़ा दिखाता है। डेप्थ सेंसर दूरी का अंदाज़ा लगाता है; वह अलग अल्ट्रावाइड लेंस नहीं है।"),
        ("video", "1080p, 4K and video FPS", "1080p, 4K और वीडियो FPS", "Resolution is image detail; FPS affects motion smoothness. Bigger modes may use more storage. Check which modes the lens you plan to use actually supports.", "रिज़ोल्यूशन वीडियो की बारीकी है और FPS से हलचल कितनी स्मूद दिखेगी, इसमें फर्क पड़ता है। ऊँची सेटिंग में ज़्यादा जगह लग सकती है। जिस लेंस से रिकॉर्ड करेंगे, उसी के मोड देखें।"),
    )),
    ("Battery, charging and updates", "बैटरी, चार्जिंग और अपडेट", (
        ("mah", "Battery capacity (mAh)", "बैटरी क्षमता (mAh)", "Milliamp-hours measure how much charge the battery holds, not usage hours. Brightness, signal, games and battery age can change runtime.", "मिलीऐम्पियर-घंटे बताते हैं बैटरी कितना चार्ज रख सकती है। कितने घंटे चलेगी, यह स्क्रीन की चमक, नेटवर्क, गेम और बैटरी की हालत पर भी निर्भर है।"),
        ('typical', 'Typical and rated battery capacity', 'टिपिकल और रेटेड बैटरी क्षमता', 'Typical capacity is a representative figure; rated or minimum capacity is the specified figure under the maker’s conditions. Compare like for like, not one phone’s typical against another phone’s minimum.', 'टिपिकल आम तौर पर बताई जाने वाली क्षमता है। रेटेड या न्यूनतम क्षमता कंपनी की तय शर्तों वाला आँकड़ा है। दो फ़ोन की तुलना में एक ही तरह के आँकड़े मिलाएँ।'),
        ('pd', 'USB Power Delivery (PD) and PPS', 'USB Power Delivery (PD) और PPS', 'PD lets compatible chargers and devices agree on power. PPS allows compatible devices to adjust voltage and current. A charger with the same wattage may not reach the same speed without compatible protocols and cable.', 'PD में संगत चार्जर और फ़ोन तय करते हैं कितनी पावर लेनी है। PPS में वोल्टेज और करंट बदले जा सकते हैं। बराबर वॉट वाला हर चार्जर उतनी ही स्पीड देगा, यह तय नहीं।'),
        ("watts", "Charging power (W) and the box adapter", "चार्जिंग की ताकत (W) और बॉक्स का अडैप्टर", "Watts measure power, not time to full. Check the phone's maximum input, the adapter's rating and whether that adapter comes with the exact pack. They are three separate facts.", "वॉट चार्जिंग की ताकत बताते हैं, पूरा चार्ज होने का समय नहीं। फ़ोन की अधिकतम सीमा, अडैप्टर के वॉट और उसी पैक में अडैप्टर मिलता है या नहीं, तीन अलग बातें हैं।"),
        ("charge-modes", "Wired, wireless and reverse charging", "केबल, वायरलेस और रिवर्स चार्जिंग", "A cable or pad charges the phone. Reverse charging can power another compatible device from the phone. Wireless support does not mean a pad is in the box.", "केबल या पैड से फ़ोन चार्ज होता है। रिवर्स चार्जिंग से फ़ोन किसी दूसरे संगत उपकरण को चार्ज कर सकता है। वायरलेस सपोर्ट से बॉक्स में पैड मिलना तय नहीं।"),
        ("updates", "Android upgrades and security patches", "Android अपग्रेड और सुरक्षा पैच", "An Android upgrade changes the OS version. Security patches fix known weaknesses. Check the maker's published end date for the exact India model rather than counting from purchase.", "Android अपग्रेड नया सिस्टम वर्ज़न देता है। सुरक्षा पैच ज्ञात कमियाँ ठीक करते हैं। अवधि खरीद से गिनने के बजाय उसी भारतीय मॉडल की घोषित आखिरी तारीख़ देखें।"),
    )),
    ("Connectivity and protection", "नेटवर्क और सुरक्षा", (
        ("network", "4G, 5G bands and eSIM", "4G, 5G बैंड और eSIM", "Bands are cellular frequencies. Confirm the exact India variant works with your operator and check coverage where you use it. eSIM is a digital SIM and needs both phone and operator support.", "बैंड मोबाइल नेटवर्क की फ़्रीक्वेंसी हैं। अपने भारतीय वेरिएंट और ऑपरेटर को मिलाएँ, साथ ही अपने इलाके की कवरेज देखें। eSIM डिजिटल SIM है; फ़ोन और ऑपरेटर दोनों का सपोर्ट चाहिए।"),
        ('sa-nsa', '5G SA and NSA', '5G SA और NSA', 'Standalone (SA) uses a 5G core. Non-standalone (NSA) relies on a 4G anchor for part of the connection. Actual access depends on the phone, operator and coverage.', 'SA में नेटवर्क का मुख्य हिस्सा 5G होता है। NSA में कनेक्शन का एक हिस्सा 4G पर टिका रहता है। सुविधा फ़ोन, ऑपरेटर और कवरेज पर निर्भर है।'),
        ('gnss', 'GPS, GNSS and NavIC', 'GPS, GNSS और NavIC', 'GNSS is the umbrella term for satellite navigation systems such as GPS and India’s NavIC. Check whether the exact variant lists the system you need; location quality also depends on surroundings.', 'GNSS कई सैटेलाइट लोकेशन सिस्टम का नाम है। GPS और भारत का NavIC इनमें आते हैं। सही वेरिएंट में सपोर्ट देखें; लोकेशन पर आस-पास की इमारतों का भी असर होता है।'),
        ('otg', 'USB OTG', 'USB OTG', 'OTG lets a supported phone use some USB accessories, such as a flash drive, with the right connector. Some devices need their own power or app.', 'OTG से संगत फ़ोन में पेन ड्राइव जैसे USB उपकरण लगा सकते हैं। सही कनेक्टर चाहिए; कुछ उपकरणों को अलग पावर या ऐप चाहिए।'),
        ("wifi", "Wi-Fi", "वाई-फ़ाई", "Dual-band Wi-Fi can use 2.4 GHz or 5 GHz with a compatible router. 5 GHz Wi-Fi is different from 5G mobile data.", "डुअल-बैंड वाई-फ़ाई सही राउटर के साथ 2.4 GHz या 5 GHz पर जुड़ सकता है। 5 GHz वाई-फ़ाई, मोबाइल का 5G नेटवर्क नहीं है।"),
        ("bluetooth", "Bluetooth", "ब्लूटूथ", "Connects nearby devices such as earbuds, speakers or car audio. The version does not guarantee range, audio codec or sound quality.", "ईयरबड, स्पीकर या कार ऑडियो जोड़ने के काम आता है। वर्ज़न से रेंज, ऑडियो कोडेक या आवाज़ की गुणवत्ता तय नहीं होती।"),
        ("nfc", "NFC (Near Field Communication)", "NFC (पास से टैप करने की सुविधा)", "Enables very short-range communication, including contactless taps on supported terminals. Scanning a QR code for payment does not require NFC.", "बहुत पास से जानकारी का लेन-देन करता है, जैसे सही टर्मिनल पर टैप करके भुगतान। QR कोड स्कैन करके भुगतान के लिए NFC नहीं चाहिए।"),
        ("usb", "USB-C and USB data version", "USB-C और डेटा की स्पीड", "USB-C is the connector shape. USB 2.0 or 3.x describes data capability. USB-C alone does not guarantee high-speed transfers or video output.", "USB-C पोर्ट का आकार है। USB 2.0 या 3.x डेटा का मानक है। सिर्फ़ USB-C देखकर तेज़ डेटा ट्रांसफ़र या बाहरी स्क्रीन का सपोर्ट न मानें।"),
        ("ip", "IP54, IP64, IP67 and IP68", "IP54, IP64, IP67 और IP68", "The first digit describes solids and dust; the second describes water. IP54 is dust-protected and tested for splashes. IP64 is dust-tight with the same splash level. IP67 covers temporary immersion under specified conditions; IP68 depth and duration vary by model. X means the digit is not stated. No fire protection is implied, and immersion tests do not guarantee protection against jets, showers or saltwater.", "पहला अंक धूल और ठोस कणों का है, दूसरा पानी का। IP54 में धूल से सीमित बचाव और छींटों की जाँच है। IP64 में धूल अंदर न जाने की रेटिंग है, लेकिन छींटों का स्तर वही है। IP67 तय शर्तों में थोड़ी देर डुबोने का टेस्ट है; IP68 में गहराई और समय मॉडल के हिसाब से देखें। X का मतलब उस हिस्से की रेटिंग नहीं बताई गई। ये आग से बचाव की रेटिंग नहीं हैं। डुबोने की जाँच तेज़ धार, शॉवर या खारे पानी की गारंटी भी नहीं है।"),
        ('audio', 'Stereo, mono and audio codecs', 'स्टीरियो, मोनो और ऑडियो कोडेक', 'Stereo separates left and right channels; mono uses one channel. A codec compresses or encodes sound. For Bluetooth, check what both the phone and earbuds support.', 'स्टीरियो में बाएँ और दाएँ की आवाज़ अलग होती है; मोनो में एक चैनल होता है। कोडेक आवाज़ भेजने का तरीका है। Bluetooth पर फ़ोन और ईयरबड दोनों का सपोर्ट मिलाएँ।'),
        ('sensors', 'Gyroscope, proximity and other sensors', 'जाइरोस्कोप, प्रॉक्सिमिटी और बाकी सेंसर', 'The gyroscope detects rotation, proximity can switch the display off near your ear, the light sensor enables auto brightness, and the fingerprint sensor unlocks the phone. Check the specific sensor you need.', 'जाइरोस्कोप घूमने की हरकत पहचानता है। प्रॉक्सिमिटी सेंसर कान के पास स्क्रीन बंद करने में मदद करता है। लाइट सेंसर अपने-आप चमक बदलने और फिंगरप्रिंट सेंसर फ़ोन खोलने में काम आता है।'),
        ('dimensions', 'Weight, dimensions and material', 'वज़न, आकार और बॉडी का मटीरियल', 'Weight and width often matter more for one-handed use than thickness alone. Check if figures exclude the case; a glass back or metal frame alone does not predict durability.', 'एक हाथ से फ़ोन चलाने में वज़न और चौड़ाई, सिर्फ़ मोटाई से ज़्यादा मायने रख सकते हैं। देखें वजन बिना केस का तो नहीं है। काँच या मेटल का नाम अकेले मजबूती नहीं बताता।'),
    )),
)
TERMS = {t[0]: t[1:] for _, _, terms in GROUPS for t in terms}
KEYS = {
    "chipset":"chipset", "gpu":"gpu", "physical_ram_gb":"ram", "ram_gb":"ram",
    "storage_gb":"storage", "storage_expansion":"microsd", "sim_and_microsd":"microsd",
    "display_type_description":"display", "display_type":"display", "display_size_in":"resolution",
    "display_resolution":"resolution", "display_refresh_max_hz":"refresh",
    "front_camera_mp":"mp", "rear_main_mp":"mp", "ois":"ois", "rear_ultrawide_mp":"lenses",
    "rear_camera_system":"lenses", "rear_video":"video", "battery_mah_typical":"mah",
    "battery_capacity_description":"mah", "wired_charging_max_w":"watts",
    "security_update_policy":"updates", "os_upgrade_generations":"updates", "network_support":"network",
    "ip_rating":"ip", "wifi":"wifi", "bluetooth":"bluetooth", "nfc":"nfc", "usb_data":"usb",
}
LABELS = {
    "Chipset":"chipset", "चिपसेट":"chipset", "GPU":"gpu", "ग्राफ़िक्स प्रोसेसर":"gpu",
    "Physical RAM":"ram", "असली RAM":"ram", "India storage options":"storage", "भारत में स्टोरेज वेरिएंट":"storage",
    "Storage expansion":"microsd", "SIM and microSD":"microsd", "SIM और microSD":"microsd", "मेमोरी कार्ड (microSD)":"microsd",
    "Display details":"display", "डिस्प्ले की जानकारी":"display", "स्क्रीन का प्रकार":"display",
    "Display resolution":"resolution", "स्क्रीन रेज़ोल्यूशन":"resolution", "स्क्रीन का आकार":"resolution", "अधिकतम रिफ्रेश रेट":"refresh",
    "Front camera":"mp", "Main camera":"mp", "फ्रंट कैमरा":"mp", "मुख्य रियर कैमरा":"mp",
    "OIS":"ois", "OIS (कैमरा स्टेबिलाइज़ेशन)":"ois", "Rear ultrawide":"lenses", "अल्ट्रा-वाइड कैमरा":"lenses",
    "Rear camera system":"lenses", "रियर कैमरा सिस्टम":"lenses", "Rear video":"video", "रियर वीडियो":"video",
    "Battery capacity":"mah", "सामान्य बैटरी क्षमता":"mah", "Wired charging":"watts", "वायर्ड चार्जिंग":"watts",
    "Security updates":"updates", "Security updates through":"updates", "सिक्योरिटी अपडेट":"updates",
    "सिक्योरिटी अपडेट कब तक":"updates", "IP rating":"ip", "IP सुरक्षा रेटिंग":"ip",
    "Wi-Fi":"wifi", "वाई-फ़ाई":"wifi", "Bluetooth":"bluetooth", "ब्लूटूथ":"bluetooth",
    "NFC":"nfc", "USB data version":"usb", "USB डेटा स्पीड":"usb", "Network support":"network", "नेटवर्क समर्थन":"network",
}

def guide_link(key, hi=False):
    return ("/hi" if hi else "") + GUIDE + ("#term-" + key if key else "#spec-glossary")

def hint(key, hi=False, rating="IP54"):
    title = TERMS[key][int(hi)]
    text = escape(rating) if key == "ip" else "ⓘ"
    label = f"{title}: मतलब देखें" if hi else f"{title}: see what it means"
    return f' <a class="cw-term-hint" data-cw-term="{key}" href="#cw-spec-guide" aria-label="{escape(label)}">{text}</a>'

def row_hint(key, label, hi=False):
    term = LABELS.get(label) or KEYS.get(key)
    if not term:
        return ""
    # A label-side hint does not repeat the model's numeric rating.
    return hint(term, hi).replace(">IP54</a>", ">ⓘ</a>") if term == "ip" else hint(term, hi)

def prompt_link(hi=False):
    title = "स्पेक्स समझने की गाइड" if hi else "Understand the technical terms"
    intro = ("स्पेसिफिकेशन पढ़ने से पहले मुश्किल शब्दों का आसान मतलब देख लें।" if hi else
             "Before reading the specifications, see what the technical terms mean.")
    return (f'<aside class="cw-spec-guide" id="cw-spec-guide" aria-label="{title}"><p>{intro}</p>'
            f'<a class="cw-spec-guide-link" href="{guide_link(None, hi)}">{title} →</a>'
            '<p class="cw-spec-guide-notice" role="status" aria-live="polite"></p></aside>')

def diagrams(hi=False):
    # Original diagrams, not model photographs or measurement results.
    t = lambda en, h: h if hi else en
    ip = '<svg viewBox="0 0 260 90" aria-hidden="true"><rect x="20" y="10" width="100" height="70" rx="8" fill="#13715b"/><rect x="140" y="10" width="100" height="70" rx="8" fill="#245481"/><g fill="white" text-anchor="middle" font-size="25"><text x="70" y="54">5</text><text x="190" y="54">4</text></g></svg>'
    lenses = '<svg viewBox="0 0 260 90" aria-hidden="true"><rect x="15" y="10" width="230" height="69" rx="8" fill="#d7ede5" stroke="#13715b"/><rect x="82" y="22" width="96" height="45" rx="3" fill="none" stroke="#245481" stroke-width="3"/><g fill="#13715b"><circle cx="52" cy="44" r="8"/><circle cx="111" cy="44" r="8"/><circle cx="147" cy="44" r="8"/><circle cx="208" cy="44" r="8"/></g></svg>'
    charge = '<svg viewBox="0 0 260 90" aria-hidden="true"><rect x="35" y="16" width="68" height="58" rx="7" fill="#245481"/><path d="M108 45h52m-10-10 10 10-10 10" stroke="#13715b" stroke-width="4" fill="none"/><rect x="165" y="9" width="57" height="72" rx="8" fill="#13715b"/><g fill="white" text-anchor="middle" font-size="13"><text x="69" y="50">25 W</text><text x="193" y="50">18 W</text></g></svg>'
    items = ((ip, "In IP54, 5 is dust protection and 4 is the splash test.", "IP54 में 5 धूल से सुरक्षा और 4 छींटों की जाँच बताता है।"),
             (lenses, "The wider frame includes people at the edges. This is a diagram, not a camera test.", "चौड़े फ्रेम में किनारे वाले लोग भी आ जाते हैं। यह समझाने का चित्र है, कैमरा टेस्ट नहीं।"),
             (charge, "Illustration: a 25 W adapter does not make an 18 W phone charge at 25 W.", "उदाहरण: 25 W अडैप्टर लगाने से 18 W वाला फ़ोन 25 W पर चार्ज नहीं करेगा।"))
    return '<div class="bg-vis-grid">' + "".join(f'<figure class="bg-vis">{svg}<figcaption>{t(en,h)}</figcaption></figure>' for svg,en,h in items) + '</div>'

def guide_markup(hi=False):
    t = lambda en, h: h if hi else en
    parts = []
    index = []
    for number, (en, h, terms) in enumerate(GROUPS, 1):
        group = f"spec-terms-{number}"
        index.append(f'<a href="#{group}">{t(en,h)}</a>')
        rows = []
        for key, name, title, description, hindi in terms:
            detail = escape(t(description, hindi))
            if key == "ip":
                detail += f' <a href="{IEC}">IEC 60529</a> · <a href="{SAMSUNG_IP}">{t("Samsung India’s IP guide","Samsung India की IP गाइड")}</a>.'
            if key == "pd":
                detail += f' <a href="https://www.usb.org/usb-charger-pd">{t("USB-IF: Power Delivery","USB-IF: Power Delivery")}</a>.'
            if key == "audio":
                detail += f' <a href="https://www.bluetooth.com/learn-about-bluetooth/feature-enhancements/le-audio/le-audio-specifications/">{t("Bluetooth SIG: LE Audio and codecs","Bluetooth SIG: LE Audio और कोडेक")}</a>.'
            rows.append(f'<dt id="term-{key}" style="scroll-margin-top:5rem"><strong>{escape(t(name,title))}</strong></dt><dd style="margin:0 0 .85rem">{detail}</dd>')
        parts.append(f'<h4 id="{group}" style="scroll-margin-top:5rem">{t(en,h)}</h4><dl>{"".join(rows)}</dl>')
    return (f'<section id="spec-glossary" style="scroll-margin-top:5rem"><h3>{t("What do these technical terms mean?","फ़ोन के स्पेक्स का मतलब, आसान भाषा में")}</h3>'
            f'<p>{t("Start with what you do most: take photos indoors, get through the day away from a socket, or keep the same phone for years. Here is what to look for in the spec sheet.", "पहले अपना काम सोचें: घर के अंदर फोटो लेना है, बिना चार्ज किए दिन निकालना है, या फ़ोन कई साल चलाना है? फिर उसी हिसाब से नीचे का स्पेक देखें।")}</p>'
            + '<nav class="bg-jump" aria-label="' + t("Glossary topics","शब्दावली के विषय") + '">' + "".join(index) + '</nav>'
            + diagrams(hi) + "".join(parts) + '</section>')

def hint_ui(hi=False):
    """Progressive enhancement: all terms point at the single on-page guide link."""
    message = ("इस शब्द का मतलब समझने के लिए गाइड खोलें।" if hi else
               "Open the guide to understand this term.")
    from json import dumps
    return r"""<style>
.cw-spec-guide{scroll-margin-top:4rem;margin:1rem 0;padding:.7rem .9rem;background:#edf8f4;border:1px solid #8fb8aa;border-radius:.65rem}
.cw-spec-guide p{margin:.2rem 0 .4rem}
.cw-spec-guide-link{display:inline-block;padding:.42rem .68rem;background:#164f41;color:#fff!important;border-radius:.4rem;font-weight:700}
.cw-term-hint{display:inline-flex;align-items:center;justify-content:center;min-height:28px;min-width:28px;color:#135b49;font-weight:700}
.cw-term-hint:focus-visible,.cw-spec-guide-link:focus-visible{outline:2px solid #1c5791;outline-offset:3px}
.cw-spec-guide p.cw-spec-guide-notice{margin:.5rem 0 0;padding:.35rem .58rem;width:fit-content;color:#fff;background:#111;border-radius:.3rem;font-size:.88rem}
.cw-spec-guide p.cw-spec-guide-notice:empty{margin:0;padding:0}
@media print {.cw-term-hint,.cw-spec-guide-notice{display:none}}
</style>""" + r"""<script>(()=>{const group=document.getElementById("cw-spec-guide");if(!group)return;
const link=group.querySelector(".cw-spec-guide-link"), notice=group.querySelector(".cw-spec-guide-notice");let timer;
function clear(){notice.textContent="";}
document.addEventListener("click",e=>{const a=e.target.closest("a[data-cw-term]");if(!a||e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
e.preventDefault();clearTimeout(timer);
notice.textContent=""" + dumps(message, ensure_ascii=False) + r""";
group.scrollIntoView({block:"center"});link.focus({preventScroll:true});timer=setTimeout(clear,5500);});
document.addEventListener("keydown",e=>{if(e.key==="Escape")clear();});})();</script>"""

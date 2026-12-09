"""Hindi editorial mirror of approved phone guides and source-linked model research.

This publication layer does not change ranking, product identity, commerce or offers.
Budget pages are intentionally noindex until there are audited Top-3 results.
"""
from __future__ import annotations

import html
import re
import json
from pathlib import Path
from urllib.parse import urlencode
from xml.etree import ElementTree as ET

from python.phone_guides import budget_band_cards, budget_band_preview, budget_examples
from python.phone_spec_completeness_reviews import extra_spec_entries, render_extra_specs
from python.spec_sheet import render as render_spec_sheet
from python.phone_research_pages import (
    EDITORIAL_MODEL_KEYS, phone_detail_specs, eligible, model_title, slug_for, specification_label, specification_value, hindi_specification_value, model_decision_lens,
    display_specs, missing_labels, render_catalogue_card,
)

SITE = "https://coupon-world.in"
ROOT = Path(__file__).resolve().parents[1]
HUB = "/hi/guides/phone-budget-guides/"
PHONE_HUB = "/hi/phones/"
BUDGET_HUB = "/hi/budgets/"
BUDGETS = tuple(range(10000, 100001, 5000))

# Editorially written Hindi guides, in exact one-to-one order with the
# existing vetted English subjects. Never auto-translate manufacturer values.
GUIDE_COPY = {
 "phones-under-10000": ("₹10,000 तक का फोन कैसे चुनें", [
  ("रोज़मर्रा की ज़रूरत", "कॉल, संदेश, डिजिटल भुगतान, पढ़ाई और नेविगेशन के लिए फोन लेते समय पहले अपनी ज़रूरी ऐप्स की सूची बनाएं। कम कीमत वाला फोन तभी उपयोगी है जब आवश्यक ऐप्स ठीक से चलें, स्क्रीन पढ़ने योग्य हो और पर्याप्त वास्तविक स्टोरेज उपलब्ध हो।"),
  ("सही मेमोरी समझें", "विक्रेता के विज्ञापन में लिखी कुल RAM वास्तविक भौतिक RAM और वर्चुअल RAM का जोड़ हो सकती है। निर्माता के भारत वाले मॉडल की RAM, स्टोरेज, 4G/5G नेटवर्क, चार्जर और वारंटी को वास्तविक लिस्टिंग से मिलाएं।"),
  ("बजट की वास्तविक सीमा", "हमारा शॉर्टकट ₹10,000 से कम के सभी दस्तावेज़ित पुराने मूल्य-संदर्भ शामिल करता है। इसे आज की बिक्री कीमत न मानें। किसी फोन का परिणाम न दिखना उसकी बाजार में अनुपलब्धता का प्रमाण नहीं है।")]),
 "phones-under-15000": ("₹15,000 के अंदर Best Phones in India (2026): Camera, Battery और 5G Picks", [
  ("Problem पहले समझो", "Phone बार-बार charge करना पड़ता है, apps switch करते समय slow लगता है या storage जल्दी भर जाती है? पहले अपनी सबसे बड़ी need तय करो। सिर्फ़ बड़ी battery या ज्यादा megapixels का मतलब बेहतर real-world experience नहीं होता।"),
  ("Same variant compare करो", "हर seller पर एक ही RAM और storage वाला exact variant compare करो। Bank offer, exchange और membership discount को normal price मत मानो—इनसे final payment बदल सकता है।"),
  ("Old price को live price मत समझो", "यहाँ दिखाई गई पुरानी price सिर्फ़ research reference है। आज का price, stock, delivery और warranty checkout से पहले seller page पर verify करो।")]),
 "phones-under-20000": ("Best Phones Under ₹20,000 in India (2026): Camera, Battery, Gaming और 5G", [
  ("अपनी priority पहले तय करो", "एक ही phone camera, gaming और battery में हर user के लिए best नहीं होगा। पहले तय करो कि आपकी priority camera, performance, battery, display या software updates में क्या है।"),
  ("Exact model और variant check करो", "4G, 5G, Pro और normal version अलग phones हो सकते हैं। Model number, processor और India में मिलने वाला exact RAM/storage variant seller और manufacturer page पर match करो।"),
  ("Price snapshot को live offer मत समझो", "यहाँ दिखाई गई पुरानी prices research reference हैं, आज का guaranteed deal नहीं। Bank discount, sale price, stock, delivery और warranty checkout से पहले verify करो।")]),
 "phones-under-30000": ("₹30,000 के अंदर Best Phones in India (2026): Camera, Battery, Gaming और 5G", [
  ("अपनी priority पहले तय करो", "₹30,000 budget में camera, gaming और battery के लिए अलग-अलग strong options मिल सकते हैं। पहले अपनी primary need चुनो, फिर उसी हिसाब से shortlist बनाओ।"),
  ("Real tests और exact variant check करो", "Camera के लिए low-light photos और video samples, gaming के लिए long-session heat/FPS और battery के लिए comparable runtime test देखो। साथ में India वाला exact RAM/storage variant verify करो।"),
  ("Price snapshot को live offer मत समझो", "यहाँ दी गई पुरानी prices research reference हैं, guaranteed checkout price नहीं। Sale, bank discount, exchange, stock, delivery और warranty payment से पहले seller page पर check करो।")]),
 "phones-under-50000": ("₹50,000 तक प्रीमियम फोन के सवाल", [
  ("बड़ी कीमत, बड़ी अपेक्षा", "इस स्तर पर डिस्प्ले, कैमरा स्थिरीकरण, अपडेट नीति, नेटवर्क संगतता और दीर्घकालिक विश्वसनीयता के प्रमाण तलाशें। बड़े ब्रांड या ऊँची कीमत को अपने आप बेहतर प्रदर्शन का प्रमाण न मानें।"),
  ("परीक्षण के तरीके की तुलना", "अलग-अलग वेबसाइटों के बैटरी या कैमरा स्कोर बिना एक जैसी परीक्षण-पद्धति के सीधे तुलनीय नहीं होते। परीक्षण की तारीख, सॉफ़्टवेयर संस्करण और उपयोग की गई डिवाइस भी पढ़ें।"),
  ("खरीदने से पहले", "अंग्रेज़ी शॉर्टकट का संदर्भ ₹45,000 से ₹50,000 से कम है। मौजूदा कीमत, एक्सचेंज, वारंटी, अधिकृत विक्रेता और स्टॉक को भुगतान से पहले स्वतंत्र रूप से जाँचें।")]),
 "camera-phone-buying-guide": ("भारत में Best Camera Phones (2026): अपने लिए सही phone कैसे चुनें", [
  ("पहले तय करें phone से क्या काम लेना है", "आपको family photos लेनी हैं, बच्चों की moving photos, रात में photos, portrait, landscape, selfie या video बनानी है—यह पहले तय करें। आपका main use पता होगा तो सही phones shortlist करना आसान रहेगा।"),
  ("Main camera, OIS और video को अलग-अलग देखें", "सिर्फ 50MP या 200MP देखकर phone को best मत मानिए। Sensor, lens, image processing, OIS (Optical Image Stabilization), ultrawide और telephoto भी देखिए। Video के लिए 4K, stabilization और moving subjects का actual result check करें।"),
  ("Camera specs को असली samples के साथ समझें", "Daylight, low-light, skin tones, portrait edges और zoom के original-size samples देखिए। Samples same conditions में compare करें। Manufacturer specs आपको hardware बताते हैं, लेकिन photo quality समझने के लिए independent camera tests भी ज़रूरी हैं।"),
  ("Source और exact India variant check करें", "Phone का India model, RAM/storage variant और official camera setup पहले verify करें। अगर किसी phone का comparable independent test available नहीं है, तो हम उसे बिना proof के rank नहीं करेंगे। वहाँ साफ़ लिखा रहेगा: evidence pending।")]),
"battery-phone-buying-guide": ("बैटरी फोन में वास्तविक बैकअप", [
  ("mAh और चलने का समय अलग हैं", "बैटरी क्षमता केवल ऊर्जा-संग्रह का संकेत देती है। स्क्रीन, नेटवर्क, चिपसेट, तापमान और ऐप्स के उपयोग से वास्तविक बैकअप बदलता है। अधिक mAh हमेशा अधिक घंटों की गारंटी नहीं है।"),
  ("तुलनीय रनटाइम खोजें", "एक जैसी ब्राइटनेस, नेटवर्क परिस्थिति और उपयोग-पैटर्न में हुए स्वतंत्र परीक्षणों की तुलना करें। स्टैंडबाय समय और सक्रिय स्क्रीन उपयोग को एक ही आँकड़ा न मानें।"),
  ("चार्जिंग का दूसरा पहलू", "निर्माता द्वारा बताए गए वॉट, वास्तविक चार्ज समय, संगत चार्जर तथा बैटरी की दीर्घकालिक देखभाल को अलग-अलग जाँचें। बिना मापे हुए रनटाइम को सर्वश्रेष्ठ कहना उचित नहीं है।")]),
 "gaming-phone-buying-guide": ("गेमिंग फोन में FPS और तापमान", [
  ("प्रोसेसर के नाम से आगे", "चिपसेट एक शुरुआत है, पूरा गेमिंग अनुभव नहीं। एक ही खेल में ग्राफिक्स सेटिंग, लंबे समय का FPS और फ्रेम टाइम देखना ज़रूरी है। शुरुआती बेंचमार्क लगातार गेमिंग की स्थिरता नहीं बताता।"),
  ("गर्मी और बैटरी", "कई मिनट के बाद थ्रॉटलिंग, हाथ में गर्मी, चार्जिंग के दौरान प्रदर्शन और बैटरी खर्च मायने रखते हैं। अलग-अलग परीक्षण कक्ष और गेम संस्करण के नतीजे सीधे एक-जैसे नहीं होते।"),
  ("सटीक मॉडल की शर्त", "RAM/स्टोरेज वेरिएंट, सॉफ़्टवेयर अपडेट और भारत में मिलने वाले मॉडल की पुष्टि करें। जब पर्याप्त तुलनीय गेमिंग प्रमाण न हों, हमारी Top-3 रैंकिंग प्रकाशित नहीं की जाएगी।")]),
 "phone-display-buying-guide": ("फोन की स्क्रीन समझें", [
  ("मापना क्या है", "आकार के साथ रेजोल्यूशन, पैनल प्रकार, अधिकतम रिफ्रेश रेट और बाहर धूप में पठनीयता देखें। विज्ञापन की पीक ब्राइटनेस और रोज़मर्रा की फुल-स्क्रीन चमक एक जैसी नहीं होती।"),
  ("आराम और उपयोग", "टेक्स्ट स्पष्टता, रंग, HDR समर्थन, ऑटो ब्राइटनेस और फ्लिकर संवेदनशीलता अलग पहलू हैं। केवल AMOLED या 120Hz लिखा होना पूरे डिस्प्ले की गुणवत्ता का प्रमाण नहीं है।"),
  ("मूल स्रोत", "निर्माता की सूची से घोषित विशेषताओं की पुष्टि करें। स्वतंत्र माप उपलब्ध हों तो प्रकाश-स्थिति और परीक्षण-पद्धति के साथ पढ़ें; अलग विधि वाले निट्स को बराबर न मानें।")]),
 "phone-software-support-guide": ("फोन की बची हुई सॉफ़्टवेयर सहायता", [
  ("लॉन्च और अपडेट में अंतर", "कंपनी के बताये OS अपग्रेड और सुरक्षा अपडेट अलग चीजें हैं। कुल वर्षों की घोषणा को फोन की आज से बची सहायता अवधि न समझें; आरंभ तिथि या अंतिम समर्थन तारीख खोजें।"),
  ("भारत का मॉडल देखें", "क्षेत्र और मॉडल के आधार पर सॉफ़्टवेयर रिलीज़ तथा उपलब्ध सुविधाएँ बदल सकती हैं। निर्माता की आधिकारिक क्षेत्रीय जानकारी से सटीक मॉडल का समर्थन जाँचें।"),
  ("भविष्य का जोखिम", "कम कीमत वाला पुराना फोन खरीदते समय शेष सुरक्षा अपडेट, मरम्मत और उपयोग की अवधि पर विचार करें। बिना स्रोत के किसी मॉडल के भविष्य के अपडेट का अनुमान न लगाएँ।")]),
 "phone-build-reliability-guide": ("फोन की बनावट और विश्वसनीयता", [
  ("IP रेटिंग को सही समझें", "निर्माता द्वारा घोषित धूल/पानी की IP रेटिंग एक निर्धारित प्रयोगशाला परीक्षण से संबंधित होती है। इसे हर परिस्थिति में वाटरप्रूफ होने की गारंटी न मानें।"),
  ("रोज़मर्रा के जोखिम", "स्क्रीन सुरक्षा, फ्रेम, बटन, गर्मी, सॉफ़्टवेयर समर्थन, मरम्मत और वारंटी को साथ देखें। केवल धातु या ग्लास की मौजूदगी से टिकाऊपन साबित नहीं होता।"),
  ("दावा और परीक्षण", "निर्माता की विशेषताओं को स्वतंत्र ड्रॉप या दीर्घकालिक विश्वसनीयता परीक्षण का विकल्प न समझें। जहाँ ऐसा प्रमाण नहीं है, सीमा स्पष्ट बताना जरूरी है।")]),
 "physical-ram-vs-virtual-ram": ("वास्तविक RAM और वर्चुअल RAM", [
  ("भौतिक RAM क्या है", "डिवाइस में लगी वास्तविक RAM और स्टोरेज का इस्तेमाल करके बनाई गई अतिरिक्त वर्चुअल RAM समान नहीं हैं। दोनों के प्रदर्शन और विलंबता की तुलना सीधे संख्याएँ जोड़कर न करें।"),
  ("विज्ञापन कैसे पढ़ें", "विक्रेता की 8GB+8GB लिखावट का अर्थ अक्सर 8GB भौतिक RAM और 8GB विस्तार होता है, न कि 16GB वास्तविक RAM। सही वेरिएंट निर्माता की वेबसाइट और रिटेलर की कॉन्फ़िगरेशन से मिलाएं।"),
  ("फैसले के दूसरे कारण", "उपयोग होने वाली ऐप्स, स्टोरेज गति, सॉफ़्टवेयर और कीमत को भी देखना चाहिए। Coupon World किसी अनुमानित RAM संख्या को प्रमाणित वेरिएंट नहीं मानता।")]),
 "128gb-vs-256gb-phone-storage": ("128GB या 256GB स्टोरेज", [
  ("अपनी फाइलों का अनुमान", "ऐप्स, वीडियो रिकॉर्डिंग, ऑफलाइन संगीत, फोटो और काम की फाइलें कितना स्थान लेंगी, पहले सोचें। ऑपरेटिंग सिस्टम भी स्टोरेज का एक हिस्सा इस्तेमाल करता है।"),
  ("विस्तार का विकल्प", "कुछ फोन में माइक्रोSD कार्ड का विकल्प नहीं होता। बाहरी क्लाउड स्टोरेज भी स्थानीय इंस्टॉल की जाने वाली ऐप्स का सीधा विकल्प नहीं है।"),
  ("सही कीमत और मॉडल", "एक ही फोन के 128GB और 256GB मॉडल अलग SKU हो सकते हैं। खरीदते समय प्रोसेसर, RAM, नेटवर्क और विक्रेता की वास्तविक कीमत अलग-अलग जाँचें।")]),
 "5g-phone-india-checklist": ("भारत में 5G फोन की जाँच", [
  ("सही नेटवर्क मॉडल", "ग्लोबल और भारतीय संस्करण में समर्थित नेटवर्क बैंड अलग हो सकते हैं। सिर्फ 5G लोगो देखकर हर भारतीय सेवा पर संगतता का निष्कर्ष नहीं निकालें।"),
  ("ऑपरेटर की शर्तें", "वास्तविक 5G उपलब्धता स्थान, ऑपरेटर, प्लान, सिम, सॉफ़्टवेयर और समर्थित बैंड पर निर्भर करती है। नेटवर्क क्षमता और कवरेज दो अलग बातें हैं।"),
  ("स्रोत कैसे जाँचें", "निर्माता के भारतीय स्पेसिफिकेशन और मोबाइल ऑपरेटर की ताज़ा आधिकारिक जानकारी मिलाएं। फोन के पूरे मॉडल नंबर और जरूरी SA/NSA बैंड का मिलान करें।")]),
 "compare-phones-exact-variants": ("अलग वेरिएंट मिलाए बिना फोन की तुलना", [
  ("पहचान सबसे पहले", "मॉडल नाम के साथ सटीक भौतिक RAM, स्टोरेज, नेटवर्क और भारतीय क्षेत्रीय संस्करण लिखें। Pro, Plus, 4G या 5G प्रत्यय को हटाकर दो अलग फोन को एक न समझें।"),
  ("प्रमाण की गुणवत्ता", "दो फोनों की तुलना में कैमरा नमूने, बैटरी परीक्षण और गेमिंग नतीजे एक जैसी पद्धति वाले होने चाहिए। गायब डेटा को शून्य अंक या खराब प्रदर्शन नहीं मानना चाहिए।"),
  ("मूल्य और रैंकिंग", "Coupon World में मूल्य केवल बजट की पात्रता तय करता है; प्रदर्शन-अंक में मूल्य का भार शून्य है। पुराने भाव को आज की बिक्री कीमत बताना गलत होगा।")]),
 "phone-price-stock-verification": ("फोन का मूल्य और स्टॉक कैसे जाँचें", [
  ("पुरानी कीमत क्या बताती है", "रिसर्च में सुरक्षित पुरानी कीमत केवल यह संकेत दे सकती है कि कोई वेरिएंट पहले किस बजट के पास था। यह आज का ऑफर, स्टॉक, डिलीवरी या अंतिम देय राशि नहीं है।"),
  ("दुकान में जाँच", "Amazon, Flipkart या Croma पर एक ही RAM/स्टोरेज SKU मिलाएं। कार्ड छूट, कूपन, एक्सचेंज, टैक्स, शुल्क, वारंटी और डिलीवरी शर्तें अलग पढ़ें।"),
  ("भरोसेमंद खरीद निर्णय", "केवल प्रमाणित और समय-सीमा के भीतर आने वाले ऑफर को लाइव ऑफर कहा जा सकता है। Coupon World के स्रोत-सर्च लिंक किसी विशिष्ट उत्पाद के स्टॉक का प्रमाण नहीं हैं।")]),
 "phone-research-evidence-method": ("Coupon World का शोध और प्रमाण तरीका", [
  ("सूत्रों का अंतर", "निर्माता की आधिकारिक स्पेसिफिकेशन से घोषित फीचर जाँच सकते हैं। स्वतंत्र प्रयोगशाला से वास्तविक बैटरी रनटाइम, कैमरा और गेमिंग परिणाम आते हैं। दोनों तरह के प्रमाण को एक समझना सही नहीं है।"),
  ("तिथि और परीक्षण", "रिसर्च रिकॉर्ड की जाँच की तिथि, पुराने रिटेलर मूल्य की तिथि और स्वतंत्र परीक्षण की तिथि अलग होती हैं। पुराने डेटा को केवल साइट के हालिया निर्माण के कारण नया न बताएं।"),
  ("ईमानदार सीमा", "किसी मॉडल के स्रोत से जुड़े फ़ील्ड होने का मतलब सभी भारतीय RAM/स्टोरेज वेरिएंट, मूल्य और स्टॉक की पुष्टि नहीं है। अनिश्चित सूचना को अनिश्चित ही दिखाया जाता है।")]),
 "camera-megapixels-vs-quality": ("मेगापिक्सल और कैमरा की असली गुणवत्ता", [
  ("बड़े आँकड़े की सीमा", "मेगापिक्सल छवि के पिक्सल की संख्या बताता है; सेंसर आकार, लेंस, कंप्यूटेशनल प्रोसेसिंग, गतिशील रेंज और शोर नियंत्रण अन्य निर्णायक कारक हैं।"),
  ("सही नमूना तुलना", "एक जैसे दृश्य, रोशनी और फोकस पर मुख्य, अल्ट्रावाइड और वीडियो कैमरों का आकलन करें। सोशल मीडिया पर संपीड़ित तस्वीर को निर्णायक मूल-गुणवत्ता परीक्षण न मानें।"),
  ("साक्ष्य की पारदर्शिता", "जहाँ तटस्थ कैमरा नमूने या विधिसम्मत स्कोर नहीं हैं, केवल 50MP या 200MP के आधार पर Top-3 घोषित नहीं किए जा सकते।")]),
 "battery-mah-vs-real-runtime": ("mAh और वास्तविक बैटरी चलने का समय", [
  ("ऊर्जा बनाम खपत", "mAh क्षमता का संकेत है, फोन कितने घंटे चलेगा यह स्क्रीन, प्रोसेसर, सिग्नल, ऐप्स और तापमान से भी तय होता है। एक बड़ी बैटरी वाले फोन का रनटाइम कभी छोटे बैटरी वाले फोन से कम हो सकता है।"),
  ("परीक्षण-पद्धति", "समान ब्राइटनेस, वाई-फाई/मोबाइल डेटा, स्क्रीन रिफ्रेश रेट और उपयोग-काम के परीक्षण अधिक उपयोगी हैं। केवल निर्माता के आदर्श परिस्थितियों वाले दावे को वास्तविक परीक्षण न लिखें।"),
  ("अतिरिक्त पहलू", "फास्ट चार्जिंग, बैटरी की उम्र और लंबे समय के उपयोग को क्षमता से अलग देखें। अनिश्चित रनटाइम पर रैंक नहीं बनाएं।")]),
 "phone-charging-watts-vs-time": ("चार्जिंग वॉट और पूरा समय", [
  ("वॉट किस बात का आँकड़ा है", "निर्माता का अधिकतम चार्जिंग वॉट पूरे चार्जिंग चक्र में स्थिर रहने वाली गति नहीं है। जैसे-जैसे बैटरी भरती है, सुरक्षा और तापमान के कारण गति बदल सकती है।"),
  ("समय किस तरह जाँचें", "0–50%, 0–80% और 0–100% के अलग परीक्षण में फर्क होता है। वास्तविक परीक्षण, फोन के सॉफ़्टवेयर, तापमान, केबल और चार्जर की जानकारी के साथ पढ़ें।"),
  ("बॉक्स का सामान", "चार्जर बॉक्स में मिलता है या नहीं, यह भारत के सटीक संस्करण के लिए देखें। सिर्फ अधिक W लिखे होने से तेज, सुरक्षित या हर चार्जर के साथ समान चार्जिंग साबित नहीं होती।")]),
}

SPEC_LABELS = {
    "cpu_clock": "CPU क्लॉक",
 "chipset": "चिपसेट", "gpu": "ग्राफ़िक्स प्रोसेसर", "display_type": "स्क्रीन का प्रकार",
 "display_inches": "स्क्रीन का आकार", "display_resolution": "स्क्रीन रेज़ोल्यूशन",
 "display_refresh_max_hz": "अधिकतम रिफ्रेश रेट", "battery_mah_typical": "सामान्य बैटरी क्षमता",
 "battery_mah": "बैटरी क्षमता", "charging_wired_w": "वायर्ड चार्जिंग",
 "rear_main_mp": "मुख्य रियर कैमरा", "front_camera_mp": "फ्रंट कैमरा",
 "network_support": "नेटवर्क समर्थन", "security_update_policy": "सुरक्षा अपडेट नीति",
 "os_update_policy": "OS अपडेट नीति", "ram_gb": "भौतिक RAM", "storage_gb": "स्टोरेज",
 "ip_rating": "IP सुरक्षा रेटिंग", "bluetooth": "ब्लूटूथ", "weight_g": "वज़न",
 "nfc": "NFC समर्थन", "wifi": "वाई-फाई", "ois": "OIS (कैमरा स्टेबिलाइज़ेशन)",
 "battery_and_charging": "बैटरी और चार्जिंग", "battery_capacity_description": "बैटरी का विवरण",
 "charging_description": "चार्जिंग", "wired_charging_max_w": "वायर्ड चार्जिंग",
 "display_type_description": "डिस्प्ले की जानकारी", "display_size_description": "स्क्रीन के आकार का विवरण",
 "display_resolution_description": "स्क्रीन रेज़ोल्यूशन", "display_refresh_description": "रिफ्रेश रेट",
 "durability": "मज़बूती / IP रेटिंग", "front_mp": "फ्रंट कैमरा", "front_camera_system": "फ्रंट कैमरा सिस्टम",
 "rear_camera_system": "रियर कैमरा सिस्टम", "rear_ultrawide_mp": "अल्ट्रा-वाइड कैमरा", "rear_telephoto_mp": "टेलीफोटो कैमरा",
 "launch_android": "लॉन्च के समय Android", "operating_system": "ऑपरेटिंग सिस्टम",
 "os_upgrade_generations": "OS अपग्रेड", "security_support_years": "सिक्योरिटी अपडेट"
}


def hindi_variant_line(card: dict) -> str:
    """RAM/storage versions in Hindi, built only from the numbers already on the
    English page (verified India list, else the source note). Numbers unchanged."""
    def size(gb: int) -> str:
        return "1 TB" if gb == 1024 else f"{gb} GB"
    pairs = [(int(i["ram_gb"]), int(i["storage_gb"])) for i in card.get("verified_india_variants") or []]
    if pairs:
        text = " / ".join(f"{ram} GB + {size(st)}" for ram, st in pairs)
        return f'<p>कंपनी के भारत पेज पर दर्ज RAM/स्टोरेज वेरिएंट: {esc(text)}।</p>'
    note = str(card.get("physical_variant_note") or "")
    found = re.findall(r"(\d+)\s*GB\s*\+\s*(\d+)\s*(GB|TB)\b", note)
    if not found:
        return ""
    text = " / ".join(f"{ram} GB + {st} {unit}" for ram, st, unit in dict.fromkeys(found))
    return (f'<p>स्रोत में दर्ज RAM/स्टोरेज वेरिएंट: {esc(text)} — भारत में कौन-सा वेरिएंट बिकता है, '
            'यह कंपनी के भारत पेज या विक्रेता पर जाँचें।</p>')


def hindi_summary(card: dict, model: str) -> str:
    """A direct, source-backed answer paragraph for search and AI answer engines."""
    def val(key):
        item = (card.get("specifications") or {}).get(key)
        return item.get("value") if isinstance(item, dict) else None
    parts = []
    chip = str(val("chipset") or "").replace("®", "").replace("™", "").strip().rstrip(".").lstrip(": ")
    chip = re.sub(r"\s+(?:chip|Chipset)$", "", chip)  # "A18 Pro chip" -> no "chip चिपसेट"
    # A CPU-clock line ("Octa-core processor up to 1.8GHz") is not a chipset name.
    clock_only = re.search(r"ghz", chip, re.I) and not re.search(r"snapdragon|exynos|dimensity|helio|bionic|tensor|mediatek|unisoc|\bA\d+", chip, re.I)
    if chip and not clock_only and any(ch.isalpha() for ch in chip.replace("GHz", "")):
        parts.append(f"{chip} चिपसेट")
    if val("display_inches"):
        hz = val("display_refresh_max_hz")
        parts.append(f"{val('display_inches')}-इंच" + (f" {hz} Hz" if hz else "") + " डिस्प्ले")
    if val("battery_mah_typical"):
        watts = val("wired_charging_max_w")
        parts.append(f"{val('battery_mah_typical')} mAh बैटरी" + (f" ({watts} W चार्जिंग)" if watts else ""))
    if val("rear_main_mp"):
        parts.append(f"{val('rear_main_mp')} MP मुख्य कैमरा")
    if not parts:
        return ""
    listed = ", ".join(parts[:-1]) + (" और " if len(parts) > 1 else "") + parts[-1]
    return (f'<p class="cw-summary"><strong>सीधा जवाब:</strong> निर्माता के स्रोतों के अनुसार {esc(model)} में {esc(listed)} दर्ज है। '
            'ये आँकड़े हार्डवेयर बताते हैं, असली प्रदर्शन नहीं; खरीदने से पहले भारत का सटीक मॉडल, RAM/स्टोरेज और आज की कीमत विक्रेता पर जाँचें।</p>')

STATUS_HI = {"OFFICIAL_VERIFIED": "निर्माता स्रोत से जाँचा गया", "PARTIALLY_VERIFIED": "आंशिक रूप से जाँचा गया"}

def esc(value: object) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)

def doc(title: str, desc: str, path: str, en_path: str, main: str,
        *, indexed: bool = True, schema_type: str = "WebPage", faq_schema: list[dict] | None = None) -> str:
    canonical = SITE + path
    en_url = SITE + en_path
    graph = {"@context": "https://schema.org", "@type": schema_type,
             "name": title, "description": desc, "url": canonical,
             "inLanguage": "hi-IN", "isPartOf": {"@type": "WebSite",
               "name": "Coupon World", "url": SITE + "/"}}
    robots = "index,follow,max-image-preview:large" if indexed else "noindex,follow"
    jsonld = json.dumps(graph, ensure_ascii=False).replace("<", "\\u003c")
    faq_jsonld = ""
    if faq_schema:
        faq_graph = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq_schema}
        faq_json = json.dumps(faq_graph, ensure_ascii=False).replace("<", "\\u003c")
        faq_jsonld = f'<script type="application/ld+json">{faq_json}</script>'
    alts = (f'<link rel="alternate" hreflang="en-IN" href="{esc(en_url)}">'
            f'<link rel="alternate" hreflang="hi-IN" href="{esc(canonical)}">'
            f'<link rel="alternate" hreflang="x-default" href="{esc(en_url)}">') if en_path else ""
    return f'''<!doctype html><html lang="hi-IN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | Coupon World</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{esc(canonical)}">{alts}
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<link rel="stylesheet" href="/assets/phone-guides.css?v=compact-catalogue-20261205">
<link rel="stylesheet" href="/assets/cw-spec-sheet.css?v=20261207">
<script type="application/ld+json">{jsonld}</script>{faq_jsonld}</head>
<body><a class="skip" href="#main">मुख्य सामग्री पर जाएँ</a>
<header><nav aria-label="मुख्य नेविगेशन"><a class="brand" href="/">Coupon World</a>
<a href="{HUB}">मोबाइल गाइड</a><a href="{PHONE_HUB}">फोन स्पेसिफिकेशन</a>
<a href="{BUDGET_HUB}">बजट</a>{f'<a hreflang="en" href="{esc(en_path)}">English</a>' if en_path else ""}</nav></header>
<main id="main"><p class="crumbs"><a href="/">होम</a> / <a href="{HUB}">हिंदी गाइड</a></p>
{main}</main><footer><a href="{HUB}">सभी हिंदी गाइड</a> · <a href="/guides/phone-budget-guides/">English में गाइड</a>
<p>यह शोध-आधारित जानकारी है, स्वयं फोन इस्तेमाल करके किया गया परीक्षण नहीं।
पुराने मूल्य का अर्थ आज की कीमत या स्टॉक की पुष्टि नहीं है।
कुछ विक्रेता खोज लिंक संबद्ध (affiliate) हो सकते हैं; योग्य खरीद पर हमें कमीशन मिल सकता है।</p>
<p>As an Amazon Associate I earn from qualifying purchases. <a href="/guides/about-coupon-world/">एफ़िलिएट जानकारी</a></p></footer></body></html>'''

def save(destination: Path, route: str, text: str) -> None:
    path = destination / route.lstrip("/")
    if route.endswith("/"):
        path = path / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

def append_sitemap(destination: Path, urls: list[str], updated: str) -> None:
    target = destination / "sitemap.xml"
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    tree = ET.parse(target)
    root = tree.getroot()
    existing = {e.text for e in root.findall(f"{{{ns}}}url/{{{ns}}}loc")}
    for route in urls:
        url = SITE + route
        if url in existing:
            raise RuntimeError(f"Duplicate Hindi sitemap URL: {url}")
        entry = ET.SubElement(root, f"{{{ns}}}url")
        ET.SubElement(entry, f"{{{ns}}}loc").text = url
        ET.SubElement(entry, f"{{{ns}}}lastmod").text = updated
        existing.add(url)
    tree.write(target, encoding="utf-8", xml_declaration=True)

def budget_30000_editorial(destination: Path) -> tuple[str, list[dict]]:
    """Single Hindi comparison table sourced from exact dated observations."""
    from python.phone_guides import _observed_phone_rows, readable_check_date
    floor, cap = 20000, 30000
    preferences = {
        "oppo|k13 turbo": ("Gaming पर ध्यान है", "Long-session heat और FPS देखें"),
        "vivo|t5x 5g": ("बड़ी battery चाहिए", "LCD है; AMOLED नहीं"),
        "redmi|redmi note 15 5g": ("Display और everyday use", "Gaming के लिए sustained FPS देखें"),
        "samsung|galaxy a36 5g": ("Samsung software और updates", "बॉक्स में charger और नया price जाँचें"),
        "iqoo|z11x": ("Performance की तुलना", "Exact RAM/storage match करें"),
        "poco|x8 5g": ("Performance की तुलना", "Heating और FPS reviews देखें"),
        "oneplus|n6 5g": ("Software experience की तुलना", "Camera और charging जाँचें"),
        "tecno|pova 8 5g": ("₹30,000 से कम का विकल्प", "Update policy जाँचें"),
        "poco|m8 power 5g": ("कम बजट का विकल्प", "Exact storage और seller check करें"),
    }
    # Never publish undated amounts or silently swap an exact variant.
    selected = {}
    obs = sorted(_observed_phone_rows(destination),
                 key=lambda item: (str(item[1].get("observed_at") or ""), -item[0]), reverse=True)
    for price, offer, variant, card, source in obs:
        key = card.get("model_key")
        observed_at = str(offer.get("observed_at") or "")
        if key not in preferences or key in selected or not (floor <= price < cap) or not observed_at:
            continue
        ram, storage = variant.get("ram_gb"), variant.get("storage_gb")
        if not ram or not storage:
            continue
        selected[key] = (price, offer, variant, card, source)
    records = []
    for key, (best, watch) in preferences.items():
        if key not in selected:
            continue
        price, offer, variant, card, source = selected[key]
        memory = f"{variant['ram_gb']} GB RAM / {variant['storage_gb']} GB"
        variant_label = str(variant.get("variant") or "")
        seller = str(offer.get("retailer") or "").capitalize()
        checked = readable_check_date(str(offer["observed_at"])[:10])
        spec_values = []
        for field_key in ("display_type", "chipset", "battery_mah_typical"):
            field = (card.get("specifications") or {}).get(field_key) or {}
            value = field.get("value") if isinstance(field, dict) else None
            if value:
                spec_values.append(str(value))
        key_specs = " · ".join(spec_values[:3]) or "Official spec page से verify करें"
        records.append(
            f'<tr data-budget-price="{price:g}"><th scope="row">{esc(model_title(card))}</th><td>{esc(variant_label or memory)}'
            + f'</td><td>{esc(key_specs)}</td><td><a href="{esc(source)}" rel="sponsored nofollow noopener">₹{price:,.0f}</a> · {esc(seller)}'
              f'<br><small>देखा गया {esc(checked)}</small></td><td>{esc(best)}</td><td>{esc(watch)}</td></tr>'
        )
    cells = "".join(records) or '<tr><td colspan="5">इस बैंड में किसी सटीक वेरिएंट का दर्ज मूल्य नहीं मिला।</td></tr>'
    faqs = [
        ("₹30,000 में AMOLED या LCD में क्या चुनना चाहिए?",
         "AMOLED बेहतर contrast और generally richer viewing experience दे सकता है। LCD भी ठीक है, खासकर जब बड़ी battery और लंबा runtime आपकी priority हो।"),
        ("क्या 6GB RAM पर्याप्त है या 8GB लेना चाहिए?",
         "Basic daily use और normal multitasking के लिए 6GB चल सकता है। Long-term use, heavy games और ज्यादा apps के लिए 8GB ज्यादा practical हो सकता है।"),
        ("क्या ज्यादा megapixels का मतलब better camera है?",
         "नहीं। Sensor, image processing, stabilisation, lens quality और real camera samples ज्यादा important हैं।"),
        ("क्या ₹30,000 के अंदर gaming phone ही लेना चाहिए?",
         "अगर gaming आपकी main priority है तो processor, long-session heat और stable FPS देखें। Balanced use के लिए display, camera, battery और software support को भी साथ compare करें।"),
        ("क्या ये prices live हैं?",
         "नहीं। ये dated research snapshots हैं। Checkout से पहले exact variant, seller, stock, colour, warranty, return policy और final price verify करें।"),
    ]
    faq_schema = [
        {"@type": "Question", "name": q,
         "acceptedAnswer": {"@type": "Answer", "text": answer}}
        for q, answer in faqs
    ]
    html = (
        '<section class="budget-lanes" id="budget-band" data-budget-floor="20000" data-budget-cap="30000"><h2>₹20,000 से ₹30,000 से कम: दर्ज वेरिएंट</h2>'
        '<div class="table-wrap"><table><caption>दर्ज कीमत, वेरिएंट और खरीद से पहले क्या जाँचें</caption><thead><tr>'
        '<th scope="col">Phone</th><th scope="col">Variant</th><th scope="col">Key specs</th><th scope="col">Price snapshot</th>'
        '<th scope="col">किस काम के लिए देखें</th><th scope="col">क्या जाँचें</th></tr></thead><tbody>' + cells +
        '</tbody></table></div></section>'
        '<section><h2 id="hi-budget-30-category">Category verdicts</h2>'
        '<h3>Gaming और Performance</h3><p><strong>OPPO K13 Turbo</strong> और <strong>vivo T5x 5G</strong> को performance shortlist में देखें। vivo में LCD display है, इसलिए display preference को अलग से weigh करें। Final decision से पहले long-session heat और FPS reviews check करें।</p>'
        '<h3>Display और Balanced Use</h3><p><strong>Redmi Note 15 5G</strong> और <strong>Samsung Galaxy A36 5G</strong> को AMOLED/display और brand-software preference के लिए compare करें। कोई universal #1 घोषित नहीं किया जा रहा।</p>'
        '<h3>Budget बचाने के लिए</h3><p><strong>POCO M8 Power 5G</strong> ₹25,000 से कम वाला budget-saver alternative है। इसे ₹28,000–₹30,000 phones के specs और support के साथ compare करें।</p></section>'
        '<section><h2>FAQ</h2>' +
        "".join("<details><summary>" + esc(q) + "</summary><p>" + esc(answer) + "</p></details>" for q, answer in faqs) +
        '</section>'
    )
    return html, faq_schema

def build(destination: Path) -> dict:
    guides = json.loads((ROOT / "data/phone-guides.json").read_text(encoding="utf-8"))
    source_pages = guides["pages"]
    if len(source_pages) != 20 or {p["slug"] for p in source_pages} != set(GUIDE_COPY):
        raise RuntimeError("Hindi mirror requires an exact 20-guide English editorial match")
    catalog = json.loads((destination / "data/mobile_research_catalogue.json").read_text(encoding="utf-8"))
    cards = {c["model_key"]: c for c in catalog.get("model_cards", [])}
    selected = [cards[k] for k in EDITORIAL_MODEL_KEYS if k in cards and eligible(cards[k])]
    if len(cards) != 232 or len(selected) != 50:
        raise RuntimeError("Hindi source mirror requires exactly 50 approved research pages")
    routes = []

    guide_cards = []
    for p in source_pages:
        slug = p["slug"]
        heading, sections = GUIDE_COPY[slug]
        route = "/hi/seo/" + slug + ".html"
        english = "/seo/" + slug + ".html"
        sections_html = "".join(
            f'<section><h2>{esc(h)}</h2><p>{esc(paragraph)}</p></section>'
            for h, paragraph in sections)
        check = f'<p><a href="/?{esc(urlencode({"q": p["query"]}))}#mobileResearchSearch">मौजूदा मोबाइल रिसर्च टूल में खोजें</a></p>'
        lead = ("अगर आपका budget ₹30,000 तक है, तो आपको AMOLED display, fast processor और बड़ी battery वाले strong 5G options मिल सकते हैं। लेकिन एक ही phone हर काम में best नहीं होता—पहले तय करें कि आपकी priority gaming/performance है, बड़ी battery, या clean software। नीचे दिए गए prices dated snapshots हैं; checkout से पहले exact variant और final price seller page पर जरूर check करें।"
                if slug == "phones-under-30000" else
                "रात की फोटो, portraits या video? अपने काम के हिसाब से main camera, OIS और lens देखें। नीचे उन्हीं विकल्पों की दर्ज कीमतें हैं जिनमें OIS का स्रोत मिलता है।"
                if slug == "camera-phone-buying-guide" else heading + ": सटीक मॉडल, विश्वसनीय प्रमाण और खरीद से पहले की जाँच।")
        custom_content, faq_schema = budget_30000_editorial(destination) if slug == "phones-under-30000" else ("", None)
        body = (f'<article><div class="eyebrow">भारत के मोबाइल खरीदारों के लिए</div>'
                f'<h1>{esc(heading)}</h1><p class="lead">{esc(lead)}</p>'
                f'<p class="byline">Coupon World संपादकीय शोध · मूल अंग्रेज़ी रिकॉर्ड: {esc(guides["updated"])}</p>'
                f'<aside class="note"><strong>महत्वपूर्ण सीमा:</strong><p>यह उपयोगी खरीद मार्गदर्शिका है,'
                ' लाइव कीमत का दावा, स्वतंत्र प्रयोगशाला परीक्षण या प्रमाणित Top-3 रैंकिंग नहीं।</p></aside>'
                + (custom_content if custom_content else budget_band_preview(destination, p, hindi=True) + sections_html + budget_examples(destination, p, hindi=True)) +
                '<section><h2>खरीद से पहले तीन चरण</h2><p>पहले मॉडल और भौतिक RAM/स्टोरेज पहचानें; '
                'फिर निर्माता का मूल दस्तावेज़ और उपलब्ध स्वतंत्र परीक्षण देखें; अंत में खुद विक्रेता पर '
                'वास्तविक कीमत, स्टॉक, शर्तें और वारंटी जाँचें।</p>' + check +
                '<p><a href="/hi/phones/">मूल निर्माता स्रोतों वाले फोन देखें</a> · '
                '<a href="/hi/budgets/">बजट और प्रमाणित रैंकिंग की स्थिति</a></p></section></article>')
        save(destination, route, doc(heading, f"{heading} — सटीक वेरिएंट और प्रमाण की जाँच के साथ हिंदी खरीद गाइड।",
                                     route, english, body, schema_type="Article", faq_schema=faq_schema))
        routes.append(route)
        guide_cards.append(f'<a class="guide-card" href="{route}"><h3>{esc(heading)}</h3>'
                           '<p>साक्ष्य, तुलना और खरीद से पहले जाँच</p><span>हिंदी में पढ़ें →</span></a>')

    hub_main = ('<div class="eyebrow">COUPON WORLD / हिंदी रिसर्च</div>'
                '<h1>मोबाइल खरीदने की 20 हिंदी गाइड</h1>' + '<p class="byline">Coupon World संपादकीय शोध · मूल अंग्रेज़ी रिकॉर्ड: ' + esc(guides["updated"]) + '</p>'
                '<p class="lead">अंग्रेज़ी में प्रकाशित उन्हीं 20 शोध विषयों को हिंदी में समझें। '
                'किसी पेज पर बिना प्रमाण के कीमत, टेस्ट स्कोर या सर्वश्रेष्ठ फोन घोषित नहीं किया जाता।</p>'
                '<p><a href="/hi/budgets/">₹10,000 से ₹1 लाख तक बजट चुनें</a> · '
                '<a href="/hi/phones/">50 निर्माता-स्रोत आधारित फोन पेज</a></p>'
                '<section aria-labelledby="budget-ladder-title"><h2 id="budget-ladder-title">अपना बजट चुनें</h2>'
                '<p>निचली सीमा शामिल है, ऊपरी सीमा नहीं। कार्ड खोलने पर उसी रेंज के दर्ज मूल्य पहले दिखेंगे।</p>'
                '<div class="guide-grid budget-guide-grid">' + budget_band_cards(hindi=True) + '</div></section>'
                '<h2>सभी 20 गाइड</h2><div class="guide-grid">' + "".join(guide_cards) + '</div>' + '<h2>यह पेज कैसे बना</h2><p>हर फोन और गाइड का आधार कंपनी का अपना स्पेसिफिकेशन पेज है। जो जानकारी किसी स्रोत से पक्की नहीं हुई, उसे अनुमान से नहीं भरा जाता; कीमतें सिर्फ़ तारीख़ और विक्रेता के साथ दिखाई जाती हैं।</p>')
    save(destination, HUB, doc("हिंदी मोबाइल खरीद गाइड",
        "भारत में फोन चुनने के लिए 20 प्रमाण-आधारित हिंदी मार्गदर्शिकाएँ।",
        HUB, "/guides/phone-budget-guides/", hub_main, schema_type="CollectionPage"))
    routes.append(HUB)

    phone_cards = []
    for card in sorted(selected, key=lambda c: model_title(c).casefold()):
        model = model_title(card)
        slug = slug_for(card)
        route = PHONE_HUB + slug + "/"
        eng = "/phones/" + slug + "/"
        rows = []
        sheet_entries = []
        specs = phone_detail_specs(card)
        for key, item in display_specs(specs):
            label = SPEC_LABELS.get(key, str(item.get("label") or key.replace("_", " ")))
            corrected_label = specification_label(key, item, hindi=True)
            if corrected_label != specification_label(key, item):
                label = corrected_label
            value = hindi_specification_value(specification_value(key, item))
            if isinstance(item.get("value"), bool):
                value = "हाँ" if item["value"] else "नहीं"
            if isinstance(value, (list, tuple)):
                value = ", ".join(map(str, value))
            elif isinstance(value, bool):
                value = "हाँ" if value else "नहीं"
            checked = item.get("checked_at") or item.get("checked_date") or ""
            source = str(item["source_url"])
            source_label = "मूल निर्माता स्रोत"
            if key == "gpu":
                source_label = {
                    "chipmaker": "चिप निर्माता का स्रोत",
                    "independent_lab": "स्वतंत्र हार्डवेयर जाँच",
                }.get(item.get("source_kind"), source_label)
                value = value.replace("(model number not listed)", "(मॉडल नंबर प्रकाशित नहीं)")
            sheet_entries.append({"key": key, "label": label, "value": value, "source": source, "source_label": source_label})
            rows.append(f'<tr><th scope="row">{esc(label)}</th><td>{esc(value)}</td>'
                        f'<td><a href="{esc(source)}" rel="noopener noreferrer" target="_blank">{esc(source_label)}</a>'
                        + (f' · जाँच: {esc(checked)}' if checked else '') + '</td></tr>')
        missing = card.get("missing_specifications") or []
        missing_text = ", ".join(missing_labels(card, specs, hindi=True))
        retailer_search = []
        direct_by_retailer = {
            str(item.get("retailer") or "").casefold(): item
            for item in card.get("verified_retailer_links") or []
            if isinstance(item, dict) and item.get("url")
        }
        seen_retailers = set()
        for item in [*(card.get("verified_retailer_links") or []), *(card.get("retailer_search_links") or [])]:
            retailer = str(item.get("retailer") or "विक्रेता").strip()
            retailer_key = retailer.casefold()
            if retailer_key in seen_retailers:
                continue
            chosen = direct_by_retailer.get(retailer_key) or item
            u = str(chosen.get("url") or "")
            if not u.startswith(("https://www.amazon.in/", "https://amazon.in/", "https://www.flipkart.com/", "https://flipkart.com/", "https://www.croma.com/", "https://croma.com/")):
                continue
            seen_retailers.add(retailer_key)
            shown = {"amazon": "Amazon", "flipkart": "Flipkart", "croma": "Croma"}.get(retailer_key, retailer)
            label = f"{shown} पर जाएँ" if retailer_key in direct_by_retailer else f"{shown} पर खोज"
            retailer_search.append(f'<a href="{esc(u)}" rel="sponsored nofollow noopener noreferrer" target="_blank">{esc(label)}</a>')
        main = (f'<article><div class="eyebrow">स्रोत-सहित तकनीकी जानकारी / भारत</div>'
                f'<h1>{esc(model)} के स्पेसिफिकेशन</h1>'
                f'<p class="lead">{esc(model)} के {len(rows)} स्रोत-जुड़े तकनीकी विवरण, '
                'अपूर्ण जानकारी और खरीदने से पहले सटीक वेरिएंट की जाँच।</p>'
                + hindi_summary(card, model) +
                '<aside class="note"><strong>यह शोध है, खरीद की रैंकिंग नहीं।</strong>'
                '<p>कंपनी के स्पेसिफिकेशन पेज से यह पक्का नहीं होता कि भारत में कौन-से RAM/स्टोरेज वेरिएंट मिलते हैं, कैमरा कितना अच्छा है, बैटरी कितनी चलेगी, गेम में कितने FPS आएँगे, या आज कीमत और स्टॉक क्या है।</p></aside>'
                f'<p class="byline">स्रोतों की रिसर्च जाँच: {esc(card.get("research_checked_at") or "तिथि उपलब्ध नहीं")}</p>'
                + model_decision_lens(card, hindi=True) +
                '<section><h2>निर्माता से दर्ज स्पेसिफिकेशन</h2>'
                + render_spec_sheet(sheet_entries + extra_spec_entries(card, hindi=True), True,
                                    sources_note="कंपनी के स्पेसिफिकेशन, हाथ से की गई जाँच नहीं।") +
                '<p>स्पेसिफिकेशन कंपनी के पेज से जैसे के तैसे लिए गए हैं; मॉडल और फीचर के नाम अंग्रेज़ी में रखे हैं'
                ' ताकि पहचानने में गलती न हो।</p></section>'
                '<section><h2>अपूर्ण जानकारी और सावधानियाँ</h2>'
                f'<p>{("ये बातें अभी कंपनी के पेज से पक्की नहीं हुईं: " + esc(missing_text) + "।") if missing_text else "मुख्य स्पेसिफिकेशन हमारे पास हैं, फिर भी खरीदने से पहले अपना वेरिएंट ज़रूर जाँचें।"}</p>'
                + ('<p>पुरानी कीमत से बस अंदाज़ा मिलता है कि फोन आपके बजट के आसपास है या नहीं। '
                   'परफॉर्मेंस में कीमत नहीं गिनी जाती। किसी पुरानी कीमत को आज का ऑफर न मानें।</p>'
                   if card.get("research_budget_reference") else
                   '<p>इस फोन की तारीख़ वाली दुकान-कीमत हमारे पास नहीं है, इसलिए इसे किसी बजट रेंज में नहीं रखा गया।</p>') +
                hindi_variant_line(card) +
                '<p>खरीदने से पहले भौतिक RAM, स्टोरेज, भारत का मॉडल नंबर, वारंटी, विक्रेता और '
                'डिलीवरी की स्वतंत्र पुष्टि करें।</p></section>'
                '<section><h2>इस मॉडल की तुलना करें</h2>'
                f'<p><a href="/?{esc(urlencode({"q": model}))}#mobileResearchSearch">रिसर्च टूल में {esc(model)} खोजें</a></p>'
                '<p>एक जैसी शर्तों वाले स्वतंत्र टेस्ट के बिना हम कैमरा, बैटरी या गेमिंग में किसी फोन को विजेता नहीं बताते।</p></section>'
                '<section><h2>विक्रेता खोज (सत्यापित ऑफर नहीं)</h2>'
                '<p>ये खोज लिंक हैं, इस विशेष वेरिएंट की वर्तमान उपलब्धता के प्रमाण नहीं।</p>'
                '<p>' + (" · ".join(retailer_search) if retailer_search else "इस रिकॉर्ड में सत्यापित विक्रेता लिंक नहीं है।") + '</p></section>'
                '<section><h2>प्रमाण की पद्धति</h2><p><a href="/hi/seo/phone-research-evidence-method.html">'
                'हम डेटा की विश्वसनीयता कैसे आँकते हैं</a>। इस पेज पर स्वयं डिवाइस टेस्ट करने का दावा नहीं है।</p></section></article>')
        save(destination, route, doc(f"{model} के स्पेसिफिकेशन",
             f"{model} — निर्माता स्रोतों वाले {len(rows)} तकनीकी विवरण और अपूर्ण जानकारी हिंदी में।",
             route, eng, main))
        routes.append(route)
        phone_cards.append(render_catalogue_card(card, image_root=destination, hindi=True))
    phone_count = len(phone_cards)
    latest_phone_check = max((str(c.get("research_checked_at") or "")[:10] for c in selected
                              if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(c.get("research_checked_at") or "")[:10])), default="")
    phone_byline = (f'नवीनतम स्पेसिफिकेशन जाँच: {esc(latest_phone_check)}' if latest_phone_check
                    else 'मूल अंग्रेज़ी रिकॉर्ड: ' + esc(guides["updated"]))
    phone_main = (f'<h1>{phone_count} स्मार्टफोन के स्रोत-सहित स्पेसिफिकेशन</h1>' + '<p class="byline">Coupon World संपादकीय शोध · ' + phone_byline + '</p>' +
                  f'<p class="lead">अंग्रेज़ी पेज वाले वही {phone_count} फोन, अब आसान हिंदी में। हर फोन के साथ कंपनी के अपने स्पेसिफिकेशन पेज का लिंक है, '
                  'और जो बात अभी पक्की नहीं हुई वह साफ़ लिखी है। यह रैंकिंग नहीं है: सिर्फ़ स्पेसिफिकेशन देखकर कोई फोन “सबसे अच्छा” साबित नहीं होता।</p>'
                  f'<h2>सभी {phone_count} फोन</h2><div class="phone-catalogue-grid">' + "".join(phone_cards) + '</div>' + '<h2>यह पेज कैसे बना</h2><p>हर फोन और गाइड का आधार कंपनी का अपना स्पेसिफिकेशन पेज है। जो जानकारी किसी स्रोत से पक्की नहीं हुई, उसे अनुमान से नहीं भरा जाता; कीमतें सिर्फ़ तारीख़ और विक्रेता के साथ दिखाई जाती हैं।</p>')
    save(destination, PHONE_HUB, doc("हिंदी स्मार्टफोन स्पेसिफिकेशन", f"भारत के {phone_count} फोन के स्पेसिफिकेशन हिंदी में: डिस्प्ले, चिपसेट, बैटरी और कैमरा, हर जानकारी कंपनी के अपने पेज के लिंक के साथ।",
         PHONE_HUB, "/phones/", phone_main, schema_type="CollectionPage"))
    routes.append(PHONE_HUB)

    def _inr(amount: int) -> str:
        # Indian digit grouping (₹1,00,000, not ₹100,000); same number.
        text = str(amount)
        if len(text) <= 3:
            return text
        head, tail = text[:-3], text[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:]); head = head[:-2]
        if head:
            groups.insert(0, head)
        return ",".join(groups) + "," + tail

    # Budget bands have no certified category Top-3. Show the requested three
    # categories with explicit evidence pending, without fabricated ranking.
    budget_cards = []
    for budget in BUDGETS:
        route = f"/hi/budgets/{budget}/"
        start = max(0, budget - 5000)
        category = []
        for name, caveat in [
            ("कैमरा", "समान पद्धति वाले वास्तविक फोटो और वीडियो परीक्षण"),
            ("बैटरी", "तुलनीय सक्रिय-उपयोग रनटाइम परीक्षण"),
            ("गेमिंग", "लंबे समय के FPS, ताप और स्थिरता के परीक्षण"),
        ]:
            category.append(f'<section><h2>सर्वश्रेष्ठ {esc(name)} फोन — अधिकतम 3</h2>'
                            f'<p>वर्तमान स्थिति: प्रमाणित Top-3 उपलब्ध नहीं। इस श्रेणी के लिए '
                            f'{esc(caveat)}, सटीक भारत वेरिएंट और दिनांकित बजट प्रमाण '
                            'आवश्यक हैं। अनुमान से 1, 2, 3 रैंक नहीं दी जाती।</p></section>')
        main = (f'<article><h1>₹{_inr(budget)} तक के फोन: कैमरा, बैटरी और गेमिंग</h1>'
                '<p class="lead">सही बजट और सटीक RAM/स्टोरेज मॉडल चुनने के लिए '
                'मौजूदा रिसर्च का उपयोग करें। हर विषय में अधिकतम तीन सत्यापित परिणाम ही दिए जाएँगे।</p>'
                f'<p>यह पेज उन फोन को देखता है जिनकी पहले दर्ज कीमत ₹{_inr(start)} से ₹{_inr(budget)} के बीच थी; '
                'यह आज की दुकान की कीमत नहीं है। इससे कम बजट के फोन भी देखने हों तो खोज में अपनी सीमा लिखें।</p>'
                '<aside class="note"><strong>अभी कोई रैंकिंग नहीं।</strong>'
                '<p>इस बजट के लिए अभी कोई पक्की Top-3 सूची नहीं है। '
                'पुरानी दर्ज कीमत से सिर्फ़ यह देखा जाता है कि फोन इस बजट में आता है या नहीं; '
                'रैंकिंग में कीमत का भार 0% है।</p></aside>'
                + "".join(category) +
                f'<section><h2>इस बजट में मॉडल खोजें</h2>'
                f'<p><a href="/?{urlencode({"q": f"phone under {budget}"})}#mobileResearchSearch">'
                'मौजूदा मोबाइल रिसर्च खोलें</a>। पहले सटीक भारत वेरिएंट, फिर निर्माता के तथ्य, '
                'तुलनीय स्वतंत्र परीक्षण और अंत में विक्रेता की वर्तमान कीमत जाँचें।</p></section></article>')
        save(destination, route, doc(f"₹{_inr(budget)} तक के मोबाइल — कैमरा, बैटरी, गेमिंग",
             f"₹{_inr(budget)} तक के फोन: कैमरा, बैटरी और गेमिंग में अभी कोई प्रमाणित Top-3 नहीं। "
             "निर्माता-स्रोत वाली रिसर्च से सही RAM/स्टोरेज वेरिएंट खोजें।",
             route, "", main, indexed=False))
        budget_cards.append(f'<a class="guide-card" href="{route}"><h3>₹{_inr(budget)} तक</h3>'
                            '<p>कैमरा · बैटरी · गेमिंग · प्रमाण की स्थिति</p>'
                            '<span>बजट देखें →</span></a>')
    budget_main = ('<h1>₹10,000 से ₹1 लाख: हर ₹5,000 का मोबाइल बजट</h1>' + '<p class="byline">Coupon World संपादकीय शोध · मूल अंग्रेज़ी रिकॉर्ड: ' + esc(guides["updated"]) + '</p>' +
                   '<p class="lead">19 बजट विकल्प। हर रेंज में कैमरा, बैटरी और गेमिंग के लिए अधिकतम '
                   'तीन प्रमाण-आधारित फोन दिखाने का मानक है। पर्याप्त जाँचे हुए परिणाम न होने पर '
                   'नाम और रैंकिंग नहीं गढ़ी जाती।</p>'
                   '<p>वर्तमान स्थिति में बजट विकल्प शोध-मार्गदर्शन हैं, आज की कीमतों या Top-3 की '
                   'पुष्टि नहीं। कीमत प्रदर्शन स्कोर का भाग नहीं है।</p>'
                   '<h2>अपना बजट चुनें</h2><div class="guide-grid">' + "".join(budget_cards) + '</div>' + '<h2>यह पेज कैसे बना</h2><p>हर बजट पेज उन्हीं निर्माता-स्रोत वाले फोन रिकॉर्ड से बनता है जो अंग्रेज़ी साइट पर हैं। किसी रेंज में पर्याप्त जाँचे हुए फोन न हों तो वहाँ नाम या रैंकिंग नहीं गढ़ी जाती।</p>')
    save(destination, BUDGET_HUB, doc("₹10,000 से ₹1 लाख तक: मोबाइल बजट गाइड",
         "₹10,000 से ₹1 लाख तक 19 मोबाइल बजट विकल्प और कैमरा, बैटरी तथा गेमिंग की प्रमाण स्थिति।",
         BUDGET_HUB, "", budget_main, schema_type="CollectionPage"))
    routes.append(BUDGET_HUB)
    if len(routes) != 73: # 20 guides + guide hub + 50 models + phone hub + budget hub 
        raise RuntimeError(f"Unexpected Hindi indexable route count: {len(routes)}")
    append_sitemap(destination, routes, guides["updated"])
    return {"guide_pages": 20, "phone_pages": 50, "budget_pages": len(BUDGETS),
            "hubs": 3, "indexable_routes": len(routes)}

if __name__ == "__main__":
    raise SystemExit("This module is invoked by scripts/build_public_pages.py")

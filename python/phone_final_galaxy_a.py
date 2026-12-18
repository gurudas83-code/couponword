"""Buyer-first presentation for the current Galaxy A-series model batch."""
from html import escape
import re

from python.phone_final_flagships import _stores_class
from python.phone_final_g45 import grab, highlights, replace_once, section, sourced
from python.phone_final_next import faq
from python.phone_final_redmi_samsung import DATA as PRIOR, A27L

OEM = "https://www.samsung.com/in/smartphones/galaxy-a/"
NEWS = "https://news.samsung.com/in/"
L24 = NEWS+"samsung-launches-galaxy-a55-5g-and-galaxy-a35-5g-with-flagship-like-camera-innovations-and-samsung-knox-vault-protection"
L25 = NEWS+"samsung-india-launches-galaxy-a56-5g-galaxy-a36-5g-featuring-awesome-intelligence-all-new-design-and-enhanced-durability"
L37 = NEWS+"galaxy-a57-5g-and-a37-5g-give-young-users-ai-tools-for-photo-editing-productivity-and-social-media"
F = "https://www.flipkart.com/"
F35 = F+"samsung-galaxy-a35-5g-awesome-navy-128-gb/p/itm12fccc5bfbaac?ov_redirect=true"
F36 = F+"samsung-galaxy-a36-5g-awesome-lime-128-gb/p/itm5be3c74d46c0c"
F55 = F+"samsung-galaxy-a55-5g-awesome-iceblue-256-gb/p/itmf96a733c20399"
F56 = F+"samsung-galaxy-a56-5g-awesome-light-gray-256-gb/p/itmc0a5efd53f7c2?q=samsung+5g+phone+under+25000"
F37 = F+"samsung-galaxy-a37-5g-awesome-charcoal-256-gb/p/itm793d1b5fe9bc5?q=8x"
P = lambda en, hi: (en, hi)
LP = {
    "27": (A27L,"2026-06-30","30 Jun 2026","30 जून 2026"),
    "35": (L24,"2024-03-14","14 Mar 2024","14 मार्च 2024"),
    "36": (L25,"2025-03-03","3 Mar 2025","3 मार्च 2025"),
}
SOURCE = {
    "27": PRIOR["samsung-galaxy-a27-5g"]["src"],
    "35": OEM+"galaxy-a35-5g-awesome-navy-128gb-sm-a356ezkjins/",
    "36": OEM+"galaxy-a36-5g-awesome-black-128gb-sm-a366ezkjins/",
    "37": OEM+"galaxy-a37-5g-awesome-charcoal-128gb-sm-a376ezadins/",
    "55": OEM+"galaxy-a55-5g-awesome-iceblue-256gb-sm-a556elbgins/",
    "56": OEM+"galaxy-a56-5g-awesome-lightgray-256gb-sm-a566ezagins/",
}
PACK = P("The listed pack has the phone, USB-C cable, SIM pin and quick-start guide. A wall charger and case are not listed.","लिस्टिंग में फोन, USB-C केबल, SIM पिन और गाइड हैं। चार्जर और केस सूची में नहीं हैं।")
QSIM = P("Can two physical SIMs and a memory card fit together?", "क्या दो SIM और मेमोरी कार्ड साथ लगेंगे?")
QPOWER = P("Is the wall charger in the box?", "क्या बॉक्स में चार्जर मिलता है?")
QUP = P("When does the update commitment start?", "अपडेट की गिनती कब से है?")
UP45 = P("The original promise was up to four Android generations and five years of security updates, not from the day you buy it.","शुरुआती वादा चार Android अपग्रेड और पाँच साल सिक्योरिटी अपडेट तक का था, खरीदने की तारीख से नहीं।")
UP66 = P("The original promise was up to six Android upgrades and up to six years of security updates, not six new years at purchase.","शुरुआती वादा छह Android अपग्रेड और छह साल सिक्योरिटी अपडेट तक का था, खरीदने से छह नए साल नहीं मिलते।")
IP67 = P("Samsung’s IP67 lab test covers up to 1 metre of freshwater for up to 30 minutes. Avoid pools and seawater.","Samsung का IP67 लैब टेस्ट साफ पानी में 1 मीटर तक, 30 मिनट तक का है। पूल और समुद्र के लिए नहीं।")
THREE = "8 GB + 128 GB / 8 GB + 256 GB / 12 GB + 256 GB"
META = {
    "27":dict(**{k:PRIOR["samsung-galaxy-a27-5g"][k] for k in ("verdict","facts","buy","skip","variants")},
      identity="SM-A276B", links=(PRIOR["samsung-galaxy-a27-5g"]["exact"],"6 GB + 128 GB"),
      box=(PRIOR["samsung-galaxy-a27-5g"]["box_src"],PRIOR["samsung-galaxy-a27-5g"]["box"]),
      rivals=(("36",P("Compare for an 8 MP ultrawide and IP67.","8 MP अल्ट्रावाइड और IP67 के लिए देखें।")),("35",P("Compare if you still want expandable storage but prefer IP67.","मेमोरी कार्ड के साथ IP67 चाहिए तो देखें।"))),
      ip=P("IP64 covers dust and splashes under test conditions, not immersion.","IP64 धूल और छींटों की रेटिंग है, पानी में डुबाने की नहीं।"),
      faqs=[(q,a,SOURCE["27"]) for q,a in PRIOR["samsung-galaxy-a27-5g"]["faqs"]]),
    "35":dict(identity="SM-A356", variants="8 GB + 128 GB / 8 GB + 256 GB",links=(F35,"8 GB + 128 GB"),
      verdict=P("Choose the A35 for a microSD option and an OIS main camera if 25 W charging is enough.","मेमोरी कार्ड और OIS वाला मुख्य कैमरा चाहिए और 25 W चार्जिंग काफी है तो A35 देखें।"),
      facts=[P("6.6-inch FHD+ 120 Hz Super AMOLED","6.6 इंच FHD+ 120 Hz Super AMOLED"),P("5,000 mAh typical, up to 25 W","5,000 mAh सामान्य क्षमता, 25 W तक"),P("50 MP main with OIS, 8 MP ultrawide","50 MP मुख्य OIS के साथ, 8 MP अल्ट्रावाइड"),P("Exynos 1380","Exynos 1380")],
      buy=[P("You want a card for downloaded videos and only need one physical SIM.","डाउनलोड वीडियो के लिए कार्ड और सिर्फ़ एक फिजिकल SIM चाहिए।"),P("You want an ultrawide for group photos without moving up to the A55.","A55 लिए बिना ग्रुप फोटो के लिए अल्ट्रावाइड चाहिए।")],
      skip=[P("You cannot give up the second SIM slot for a memory card.","मेमोरी कार्ड के लिए दूसरी SIM की जगह नहीं छोड़ सकते।"),P("You need the A36’s faster 45 W charging or longer update commitment.","A36 वाली तेज़ 45 W चार्जिंग या लंबे अपडेट चाहिए।")],
      rivals=(("36",P("Compare for faster wired charging and longer support, but no expansion.","तेज़ चार्जिंग और लंबे अपडेट मिलते हैं, मेमोरी कार्ड नहीं।")),("55",P("Compare its metal frame and higher-resolution ultrawide.","मेटल फ्रेम और ज़्यादा रिज़ॉल्यूशन वाले अल्ट्रावाइड से तुलना करें।"))),
      box=(F35,PACK),ip=IP67,
      faqs=[(QSIM,P("No. MicroSD up to 1 TB uses the same position as the second physical SIM.","नहीं। 1 TB तक की microSD दूसरी SIM वाली जगह लेती है।"),SOURCE["35"]),(QPOWER,P("No. Samsung says the compatible 25 W wall charger is sold separately.","नहीं। Samsung का संगत 25 W चार्जर अलग बिकता है।"),SOURCE["35"]),(QUP,UP45,L24)]),
    "36":dict(identity="SM-A366E", variants=THREE,
      verdict=P("Choose the A36 for its long software support and 45 W charging, if you can buy the storage you need up front.","लंबे अपडेट और 45 W चार्जिंग चाहिए तो A36 देखें। जितना स्टोरेज चाहिए, खरीदते वक्त चुन लें।"),
      facts=[P("6.7-inch FHD+ 120 Hz Super AMOLED","6.7 इंच FHD+ 120 Hz Super AMOLED"),P("5,000 mAh typical, up to 45 W","5,000 mAh सामान्य क्षमता, 45 W तक"),P("50 MP OIS main and 8 MP ultrawide","50 MP OIS मुख्य और 8 MP अल्ट्रावाइड"),P("Snapdragon 6 Gen 3","Snapdragon 6 Gen 3")],
      buy=[P("You want a Samsung you can keep through several Android upgrades.","एक ही Samsung फोन कई Android अपग्रेड तक रखना चाहते हैं।"),P("You want quicker plug-in top-ups than the A35 and can buy a compatible adapter.","A35 से तेज़ चार्जिंग चाहिए और संगत अडैप्टर ले सकते हैं।")],
      skip=[P("You move media between devices on a microSD card.","फाइलें फोन के बीच microSD कार्ड से ले जाते हैं।"),P("You prefer the A56’s 12 MP ultrawide for larger group photos.","बड़े ग्रुप फोटो के लिए A56 का 12 MP अल्ट्रावाइड चाहते हैं।")],
      rivals=(("35",P("Compare if a microSD slot matters more than faster charging.","तेज़ चार्जिंग से ज़्यादा मेमोरी कार्ड चाहिए तो देखें।")),("56",P("Compare if you want a 12 MP ultrawide and Exynos 1580.","12 MP अल्ट्रावाइड और Exynos 1580 चाहिए तो देखें।"))),
      box=(F36,P("The checked Awesome White 8 GB + 128 GB pack lists the phone, USB-C cable, SIM pin and guide. Charger and case are not listed.","देखे गए Awesome White 8 GB + 128 GB पैक में फोन, USB-C केबल, SIM पिन और गाइड हैं। चार्जर और केस सूची में नहीं हैं।")),ip=IP67,
      faqs=[(P("Is the ultrawide 12 MP?","क्या अल्ट्रावाइड 12 MP है?"),P("No. The ultrawide is 8 MP. The front camera is 12 MP.","नहीं। अल्ट्रावाइड 8 MP का है। फ्रंट कैमरा 12 MP का है।"),SOURCE["36"]),(QUP,UP66,L25),(P("Can I expand storage later?","क्या बाद में स्टोरेज बढ़ा सकते हैं?"),P("No microSD slot is listed. Choose 256 GB if you keep large offline files.","microSD स्लॉट नहीं है। बड़ी फाइलें फोन में रखते हैं तो 256 GB देखें।"),SOURCE["36"])]),
    "37":dict(identity="SM-A376E", variants=THREE,
      verdict=P("Choose the A37 for the IP68 lab rating and long software support, not if you need a memory-card slot.","IP68 लैब रेटिंग और लंबे अपडेट चाहिए तो A37 देखें। मेमोरी कार्ड चाहिए तो नहीं।"),
      facts=[P("6.7-inch FHD+ 120 Hz Super AMOLED","6.7 इंच FHD+ 120 Hz Super AMOLED"),P("5,000 mAh typical, up to 45 W","5,000 mAh सामान्य क्षमता, 45 W तक"),P("50 MP OIS main, 8 MP ultrawide, 5 MP macro","50 MP OIS मुख्य, 8 MP अल्ट्रावाइड, 5 MP मैक्रो"),P("Samsung Exynos 1480","Samsung Exynos 1480")],
      buy=[P("You want more protection against accidental freshwater drops than Samsung’s IP67 A36 test covers.","अचानक साफ पानी में गिरने पर A36 की IP67 जाँच से आगे की रेटिंग चाहते हैं।"),P("You keep a phone for years and value Samsung’s published six-generation upgrade window.","एक फोन कई साल रखते हैं और छह Android अपग्रेड का वादा मायने रखता है।")],
      skip=[P("Your photos are mainly larger group shots and you prefer the A56’s 12 MP ultrawide.","बड़े ग्रुप फोटो लेते हैं और A56 का 12 MP अल्ट्रावाइड पसंद है।"),P("You need removable storage for clips and downloads.","क्लिप और डाउनलोड के लिए मेमोरी कार्ड चाहिए।")],
      rivals=(("36",P("Compare if IP67 is enough and you want the Snapdragon model.","IP67 काफी है और Snapdragon मॉडल चाहिए तो देखें।")),("56",P("Compare the 12 MP ultrawide if IP67 is enough.","IP67 काफी है तो 12 MP अल्ट्रावाइड से तुलना करें।"))),
      box=(F37,PACK),ip=P("Samsung’s IP68 lab test covers up to 1.5 metres of freshwater for up to 30 minutes. It does not cover swimming or seawater.","Samsung का IP68 लैब टेस्ट साफ पानी में 1.5 मीटर तक, 30 मिनट तक का है। तैरने या समुद्र के लिए नहीं।"),
      faqs=[(P("Is IP68 a reason to take it swimming?","क्या IP68 होने से फोन लेकर तैर सकते हैं?"),P("No. Samsung tested controlled freshwater immersion and advises against beach or pool use.","नहीं। Samsung ने साफ पानी में लैब जाँच की है। पूल या समुद्र में इस्तेमाल न करें।"),SOURCE["37"]),(P("Does 12 GB RAM add storage?","क्या 12 GB RAM से स्टोरेज भी बढ़ता है?"),P("No. The 8 GB and 12 GB versions with 256 GB storage hold the same amount of files.","नहीं। 256 GB वाले 8 और 12 GB RAM वेरिएंट में फाइलों की जगह बराबर है।"),L37),(QUP,UP66,L37)]),
    "55":dict(identity="SM-A556E", variants=THREE,links=(F55,"8 GB + 256 GB"),
      verdict=P("The A55 is the choice here for a metal frame, an ultrawide and expandable storage, if you can live with 25 W top-ups.","मेटल फ्रेम, अल्ट्रावाइड और मेमोरी कार्ड चाहिए तो A55 देखें, अगर 25 W चार्जिंग काफी है।"),
      facts=[P("6.6-inch FHD+ 120 Hz Super AMOLED","6.6 इंच FHD+ 120 Hz Super AMOLED"),P("5,000 mAh typical, up to 25 W","5,000 mAh सामान्य क्षमता, 25 W तक"),P("50 MP OIS main, 12 MP ultrawide and 32 MP front","50 MP OIS मुख्य, 12 MP अल्ट्रावाइड और 32 MP फ्रंट"),P("Exynos 1480","Exynos 1480")],
      buy=[P("You want a metal frame and use a removable card for videos.","मेटल फ्रेम चाहते हैं और वीडियो के लिए मेमोरी कार्ड इस्तेमाल करते हैं।"),P("You take group photos and want the 12 MP ultrawide over the A35’s 8 MP lens.","ग्रुप फोटो के लिए A35 के 8 MP की जगह 12 MP अल्ट्रावाइड चाहिए।")],
      skip=[P("You want a lighter phone than the A55’s 213 g body.","A55 के 213 ग्राम से हल्का फोन चाहते हैं।"),P("You want A56-style 45 W top-ups and longer software support.","A56 जैसी 45 W चार्जिंग और लंबे अपडेट चाहिए।")],
      rivals=(("35",P("Compare if you want a hybrid slot but do not need the A55’s ultrawide.","हाइब्रिड स्लॉट चाहिए पर A55 वाला अल्ट्रावाइड नहीं चाहिए तो देखें।")),("56",P("Compare its faster charging and longer support if you can give up microSD.","microSD छोड़ सकते हैं तो तेज़ चार्जिंग और लंबे अपडेट के लिए देखें।"))),
      box=(F55,PACK),ip=IP67,
      faqs=[(QSIM,P("No. The 1 TB microSD limit applies to the hybrid slot, which takes either the card or the second physical SIM.","नहीं। 1 TB तक का microSD और दूसरी फिजिकल SIM एक ही स्लॉट में लगते हैं।"),SOURCE["55"]),(P("Is 12 GB + 256 GB an India variant?","क्या 12 GB + 256 GB भारत वाला वेरिएंट है?"),P("Yes. Samsung lists it for India. It adds RAM, not storage, over 8 GB + 256 GB.","हाँ। Samsung इसे भारत के लिए बताता है। 8 GB + 256 GB के मुकाबले RAM बढ़ती है, स्टोरेज नहीं।"),L24),(QUP,UP45,L24)]),
    "56":dict(identity="SM-A566E", variants=THREE,links=(F56,"8 GB + 256 GB"),
      verdict=P("Choose the A56 for a wider-framing ultrawide and longer software support, not for a memory card or a separate zoom lens.","चौड़ा अल्ट्रावाइड और लंबे अपडेट चाहिए तो A56 देखें। मेमोरी कार्ड या अलग ज़ूम लेंस चाहिए तो नहीं।"),
      facts=[P("6.7-inch FHD+ 120 Hz Super AMOLED","6.7 इंच FHD+ 120 Hz Super AMOLED"),P("5,000 mAh typical, up to 45 W","5,000 mAh सामान्य क्षमता, 45 W तक"),P("50 MP OIS main, 12 MP ultrawide, 5 MP macro","50 MP OIS मुख्य, 12 MP अल्ट्रावाइड, 5 MP मैक्रो"),P("Exynos 1580","Exynos 1580")],
      buy=[P("You often shoot group photos and want the 12 MP ultrawide over the A36’s 8 MP lens.","ग्रुप फोटो लेते हैं और A36 के 8 MP की जगह 12 MP अल्ट्रावाइड चाहिए।"),P("You want 45 W wired top-ups and plan to keep the phone over several Android releases.","45 W चार्जिंग चाहिए और फोन कई Android वर्ज़न तक रखना चाहते हैं।")],
      skip=[P("You have a microSD-based media library and want to move the card over.","वीडियो और गाने microSD पर रखते हैं और कार्ड बदलकर इस्तेमाल करना चाहते हैं।"),P("You need a dedicated lens for long-distance photos; Samsung does not list one.","दूर की फोटो के लिए अलग लेंस चाहिए; Samsung ऐसा लेंस नहीं बताता।")],
      rivals=(("36",P("Compare if the 8 MP ultrawide suits you and you still want 45 W charging.","8 MP अल्ट्रावाइड ठीक है और 45 W चाहिए तो देखें।")),("55",P("Compare if removable storage matters more than faster charging and longer support.","तेज़ चार्जिंग और लंबे अपडेट से ज़्यादा मेमोरी कार्ड ज़रूरी है तो देखें।"))),
      box=(F56,PACK),ip=IP67,
      faqs=[(P("Is there a dedicated 2× zoom lens?","क्या अलग 2× ज़ूम लेंस है?"),P("No. Samsung lists a main camera, an ultrawide and a macro, but no telephoto lens.","नहीं। मुख्य, अल्ट्रावाइड और मैक्रो हैं; अलग टेलीफ़ोटो नहीं है।"),SOURCE["56"]),(QUP,UP66,L25),(P("Does the 256 GB version add an SD slot?","क्या 256 GB वाले में SD कार्ड स्लॉट है?"),P("No. Choose enough internal storage up front; Samsung does not list a microSD slot.","नहीं। खरीदते वक्त पर्याप्त स्टोरेज चुनें; Samsung microSD स्लॉट नहीं बताता।"),SOURCE["56"])]),
}


def transform(html, number, hindi=False):
    d, i = META[number], int(hindi)
    src = SOURCE[number]
    label = P("Original source","मूल स्रोत")[i]
    ref = sourced(label,src)
    h1 = grab(r'<h1\b[^>]*>.*?</h1>',html)
    if not h1:
        raise ValueError("Missing model heading")
    hero = ('<section class="cw-final-section cw-final-overview">'+h1+
            f'<p class="cw-final-identity"><strong>{d["identity"]} · {P("India 5G model","भारत का 5G मॉडल")[i]}</strong> · {ref}</p>'+
            f'<p><strong>{P("Verdict","फैसला")[i]}:</strong> {d["verdict"][i]}</p>'+
            highlights(list(zip(P(("Display","Battery","Cameras","Processor"),("स्क्रीन","बैटरी","कैमरा","प्रोसेसर"))[i], [n[i] for n in d["facts"]])))+'</section>')
    decision = '<section id="buyer-verdict" class="cw-decision-lens"><h2>'+P("Who should buy it, and who should skip it?","किसके लिए सही है?")[i]+'</h2><div class="cw-final-decisions">'
    for k, name in (("buy",P("Buy it if","लें अगर")),("skip",P("Skip it if","न लें अगर"))):
        decision += f'<article><h3>{name[i]}</h3><ul>'+''.join(f'<li>{x[i]}</li>' for x in d[k])+'</ul></article>'
    decision += '</div></section>'
    store = section(html,"buyer-retailers") if 'id="buyer-retailers"' in html else grab(r'<section><h2>विक्रेता पर देखें</h2>.*?</section>',html)
    links = _stores_class(store)
    if 'id="buyer-retailers"' not in links:
        links = links.replace('<section>','<section id="buyer-retailers" class="cw-final-section">',1)
    if d.get("links"):
        exact, variant = d["links"]
        links = links.replace('</div>',sourced(P("Flipkart listing: ","Flipkart: ")[i]+variant,exact)+'</div>',1)
    s = replace_once(html,store,"")
    if 'id="buyer-variants"' in s:
        variants = section(s,"buyer-variants")
        s = replace_once(s,variants,"")
    else:
        vp = ""
        if number in LP:
            vp = '<p><strong>Coupon World की पसंद: 8 GB + 128 GB</strong></p>'
        vtext = escape(d['variants'])
        variants = f'<section id="buyer-variants" class="cw-final-section"><h2>भारत का वेरिएंट चुनें</h2>{vp}<p>{vtext} · {ref}</p></section>'
    date = ""
    if number in LP:
        lnk, iso, en, hi = LP[number]
        date = f'<p class="mobile-fact-small">{sourced(P("India launch announcement","भारत में लॉन्च की घोषणा")[i],lnk)}: <time datetime="{iso}">{P(en,hi)[i]}</time>.</p>'
    if 'id="buyer-comparison"' in s and '<section id="buyer-comparison">' in s:
        s=replace_once(s,section(s,"buyer-comparison"),"")
    old = grab(r'<details class="cw-phone-box" id="box-and-protection">.*?</details>',s)
    s=replace_once(s,old,"")
    s=re.sub(r'<section class="cw-decision-lens"[^>]*>.*?</section>',"",s,flags=re.S)
    s=re.sub(r'<section><h2>(?:Key documented facts|Buyer FAQ)</h2>.*?</section>',"",s,flags=re.S)
    s=re.sub(r'<p class="(?:lead|cw-summary)">.*?</p>',"",s,count=2,flags=re.S)
    # Keep the genuine figure itself and its original attribution verbatim.
    if hindi:
        s=replace_once(s,h1,hero+decision+variants+links+date)
    else:
        photo=grab(r'<figure><img src="/assets/phone-photos/samsung-galaxy-a'+number+r'-5g\.jpg".*?</figure>',s)
        s=replace_once(s,h1,hero)
        s=replace_once(s,photo,photo+decision+variants+links+date)
    # Avoid repeating the top cards; file and per-row sources remain in the long sheet.
    s=re.sub(r'(<div class="cw-spec-sheet">)<div class="spec-tiles">.*?(?=<div class="spec-badges">|<div class="spec-sheet">)',r'\1',s,count=1,flags=re.S)
    sheet1=s.index('<div class="spec-sheet">')
    sheet2=s.index('</section></div></div>',sheet1)+len('</section></div>')
    caption=P("Open full specifications","पूरे स्पेसिफिकेशन खोलें")[i]
    s=s[:sheet1]+f'<details class="cw-final-section"><summary>{caption}</summary>'+s[sheet1:sheet2]+'</details>'+s[sheet2:]
    comp = '<section id="buyer-comparison" class="cw-final-section"><h2>'+P("Compare two alternatives","दो विकल्प भी देखें")[i]+'</h2><ul>'
    for rival, reason in d["rivals"]:
        prefix="/hi/phones/" if hindi else "/phones/"
        comp+=f'<li>{sourced("Galaxy A"+rival+" 5G",prefix+"samsung-galaxy-a"+rival+"-5g/")}: {reason[i]} {sourced(label,SOURCE[rival])}.</li>'
    comp+="</ul></section>"
    boxref, contents=d["box"]
    ipcode="IP64" if number=="27" else "IP68" if number=="37" else "IP67"
    iplabel = (f'<a class="cw-term-hint" data-cw-term="ip" href="#cw-spec-guide">{ipcode}</a>'
               if 'id="cw-spec-guide"' in s else ipcode)
    box = ('<details class="cw-phone-box" id="box-and-protection"><summary>'+
           P("Box contents and protection","बॉक्स का सामान और सुरक्षा")[i]+
           f'<small>{ipcode}</small></summary><p>{contents[i]} {sourced(label,boxref)}.</p>'+
           f'<p>{iplabel}: {d["ip"][i]} {ref}.</p></details>')
    q = '<section id="buyer-faq" class="cw-final-section"><h2>'+P("Buyer FAQs","खरीदने से पहले सवाल")[i]+'</h2>'
    q += ''.join(faq(question[i],answer[i]+f' {sourced(label, link)}.') for question,answer,link in d['faqs'])+'</section>'
    place=s.index('<section class="browse-more" id="browse-more"')
    return s[:place]+comp+box+q+s[place:]

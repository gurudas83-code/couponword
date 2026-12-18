"""Complete the remaining published vivo and Xiaomi model routes."""
from html import escape
import re

from python.phone_final_g45 import grab, highlights, replace_once, sourced
from python.phone_final_galaxy_a import P
from python.phone_final_galaxy_more import transform as render
from python.phone_final_next import faq
from python.phone_final_vivo_galaxy import (
    BOX_ANSWER, IP69, QBOX, QM, NOEXP, VBOX,
    DATA as VIVO_DATA, RIVALS as VIVO_RIVALS,
)
from python.x500_iphone_comparison import CHECKED, VIVO_NEWS, VIVO_PARAM, VIVO_STORE

X2 = "https://www.vivo.com/in/products/param/x200-pro"
X2_STORE = "https://shop.vivo.com/in/product/10298?skuId=19552"
NX2 = "https://vivonewsroom.in/press-release/vivo-x200-and-x200-pro-with-indias-first-200-mp-zeiss-apo-telephoto-camera-goes-on-sale-with-exciting-offers/"
MI = "https://www.mi.com/in/product/xiaomi-14-ultra/specs/"
MI_SUPPORT = "https://trust.mi.com/misrc/updates/phone?tab=+aerdata"
MI_UPDATE = P("Xiaomi shipped Android 14 and lists Android 15 to 18 in the AER table, with security support through February 2029.","Xiaomi ने Android 14 के साथ लॉन्च किया। उसकी AER सूची में Android 15 से 18 और फ़रवरी 2029 तक सिक्योरिटी सपोर्ट दिया है।")
MI_IP = P("Tested in up to 1.5 metres of still fresh water for 30 minutes under specified lab conditions. Do not assume pool or sea protection.","तय लैब शर्तों में 1.5 मीटर तक शांत साफ पानी में 30 मिनट की जाँच है। पूल या समंदर में सुरक्षा न मानें।")
MI_BOX = P("Xiaomi India lists a power adapter, USB-C cable, protective case and SIM eject tool.","Xiaomi India के मुताबिक चार्जर, USB-C केबल, केस और SIM निकालने की पिन बॉक्स में हैं।")
RIVALS = {
 "/phones/vivo-x200-pro/": ("vivo X200 Pro",X2),
 "/phones/xiaomi-14-ultra/": ("Xiaomi 14 Ultra",MI),
 "x500-en": ("vivo X500 Pro",VIVO_PARAM,"/phones/vivo-x500-pro/"),
}
DATA = {
 "vivo-x200-pro":dict(src=X2,id="",photo="vivo-x200-pro.jpg",variants="16 GB + 512 GB · Titanium Grey or Cosmos Black",
 verdict=P("Pick the India X200 Pro for its 200 MP stabilized telephoto and 3.7× optical zoom if you want 512 GB built in and can accept the larger body.","200 MP OIS टेलीफोटो, 3.7× ऑप्टिकल ज़ूम और 512 GB चाहिए तो भारत वाला X200 Pro देखें, अगर बड़ा फोन ठीक है।"),
 facts=[P("6.78-inch 120 Hz AMOLED","6.78 इंच 120 Hz AMOLED"),P("6,000 mAh typical / 5,865 mAh rated · 90 W wired","6,000 mAh सामान्य / 5,865 mAh रेटेड · 90 W वायर्ड"),P("50 MP OIS main, 50 MP ultrawide, 200 MP stabilized telephoto","50 MP OIS मुख्य, 50 MP अल्ट्रावाइड, 200 MP OIS टेलीफोटो"),P("MediaTek Dimensity 9400","MediaTek Dimensity 9400")],
 buy=[P("You want a separate 3.7× telephoto for portraits and a separate ultrawide for wide group shots.","पोर्ट्रेट के लिए अलग 3.7× टेलीफोटो और ग्रुप फोटो के लिए अलग अल्ट्रावाइड चाहिए।"),P("You record large video files and would use the 16 GB + 512 GB India configuration.","बड़े वीडियो रिकॉर्ड करते हैं और भारत वाला 16 GB + 512 GB वेरिएंट आपके काम आएगा।")],
 skip=[P("You prioritise one-handed use. vivo lists 223 g for Cosmos Black and 228 g for Titanium Grey.","एक हाथ से चलाना सबसे जरूरी है। vivo के मुताबिक Cosmos Black 223 g और Titanium Grey 228 g का है।"),P("You need two different optical zoom lenses rather than one dedicated telephoto.","एक टेलीफोटो की जगह दो अलग ऑप्टिकल ज़ूम लेंस चाहिए।")],
 rivals=[("x500-en",P("Compare the smaller display and 64 MP OIS telephoto if compact handling matters more than the X200 Pro’s larger storage.","छोटा फोन ज्यादा जरूरी है तो छोटी स्क्रीन और 64 MP OIS टेलीफोटो वाले X500 Pro से तुलना करें।")),("/phones/xiaomi-14-ultra/",P("Compare the separate 75 mm and 120 mm lenses if you want two optical focal lengths.","दो अलग ऑप्टिकल ज़ूम चाहिए तो 75 mm और 120 mm वाले लेंस से तुलना करें।"))],
 box=(X2,VBOX),ip=("IP68 / IP69",IP69,X2),update=(P("vivo announced four Android upgrades and five years of security updates.","vivo ने चार Android अपग्रेड और पाँच साल के सिक्योरिटी अपडेट बताए थे।"),NX2),
 faqs=[(QBOX,BOX_ANSWER,X2),(P("Does it support wireless charging?","क्या वायरलेस चार्जिंग है?"),P("Yes, vivo India lists up to 30 W Wireless FlashCharge with compatible equipment.","हाँ। vivo India संगत उपकरण के साथ 30 W तक Wireless FlashCharge बताता है।"),X2),(P("Is 3.7× real optical zoom?","क्या 3.7× असली ऑप्टिकल ज़ूम है?"),P("Yes. The 200 MP dedicated telephoto has OIS and 3.7× optical zoom.","हाँ। अलग 200 MP टेलीफोटो में OIS और 3.7× ऑप्टिकल ज़ूम है।"),X2_STORE),(QM,NOEXP,X2)]),
 "xiaomi-14-ultra":dict(src=MI,id="",variants="16 GB + 512 GB · Black or White",
 verdict=P("Pick the India 14 Ultra if you will use its two separate Leica telephotos and are comfortable with one fixed 512 GB variant.","दो अलग Leica टेलीफोटो आपके काम आते हैं और एक ही 512 GB वाला वेरिएंट ठीक है, तो भारत वाला 14 Ultra देखें।"),
 facts=[P("6.73-inch WQHD+ LTPO AMOLED, up to 120 Hz","6.73 इंच WQHD+ LTPO AMOLED, 120 Hz तक"),P("5,000 mAh typical · 90 W wired / 80 W wireless","5,000 mAh सामान्य · 90 W वायर्ड / 80 W वायरलेस"),P("50 MP main plus 75 mm and 120 mm optical telephotos","50 MP मुख्य, साथ में 75 mm और 120 mm ऑप्टिकल टेलीफोटो"),P("Snapdragon 8 Gen 3","Snapdragon 8 Gen 3")],
 buy=[P("You shoot at two focal lengths and will use both the 75 mm portrait and 120 mm periscope lenses.","दो अलग दूरी से फोटो लेते हैं और 75 mm पोर्ट्रेट व 120 mm पेरिस्कोप दोनों इस्तेमाल करेंगे।"),P("You want high-power wireless charging and are willing to use compatible Xiaomi charging gear.","तेज वायरलेस चार्जिंग चाहिए और संगत Xiaomi चार्जर ले सकते हैं।")],
 skip=[P("You want the X200 Pro’s higher stated battery capacity more than two telephoto focal lengths.","दो टेलीफोटो से ज्यादा X200 Pro की बड़ी बताई बैटरी जरूरी है।"),P("You want a more compact phone; compare the 6.36-inch X500 Pro before buying.","ज्यादा छोटा फोन चाहिए तो खरीदने से पहले 6.36 इंच वाले X500 Pro से तुलना करें।")],
 rivals=[("/phones/vivo-x200-pro/",P("Compare for its single 200 MP 3.7× telephoto and 6,000 mAh typical battery.","एक 200 MP 3.7× टेलीफोटो और 6,000 mAh सामान्य बैटरी के लिए देखें।")),("x500-en",P("Compare for a more compact design and a single dedicated telephoto.","छोटा फोन और एक अलग टेलीफोटो चाहिए तो देखें।"))],
 box=(MI,MI_BOX),ip=("IP68",MI_IP,MI),update=(MI_UPDATE,MI_SUPPORT),
 faqs=[(QBOX,P("Xiaomi’s India standard pack includes both; check the exact listing if it is a reseller bundle.","Xiaomi के भारत वाले स्टैंडर्ड पैक में दोनों हैं। किसी दुकानदार का बंडल हो तो उसकी लिस्टिंग देखें।"),MI),(P("Is 120× an optical lens?","क्या 120× अलग ऑप्टिकल लेंस है?"),P("No. Xiaomi lists 120× digital zoom. The separate optical telephotos are 75 mm and 120 mm equivalent, about 3.2× and 5×.","नहीं। 120× डिजिटल ज़ूम है। अलग ऑप्टिकल टेलीफोटो 75 mm और 120 mm के हैं, करीब 3.2× और 5×।"),MI),(P("When does Xiaomi list the end of security support?","Xiaomi ने सिक्योरिटी सपोर्ट कब तक बताया है?"),MI_UPDATE,MI_SUPPORT)]),
}
ROUTES = {
 "hi/phones/vivo-v60/": ("vivo-v60",True),
 "phones/vivo-x200-pro/": ("vivo-x200-pro",False),
 "hi/phones/vivo-x200-pro/": ("vivo-x200-pro",True),
 "phones/vivo-x500-pro/": ("vivo-x500-pro",False),
 "phones/xiaomi-14-ultra/": ("xiaomi-14-ultra",False),
 "hi/phones/xiaomi-14-ultra/": ("xiaomi-14-ultra",True),
}


def x500(html):
    """Adapt this one bespoke model without touching its comparison or iPhone siblings."""
    h1 = grab(r'<h1\b[^>]*>.*?</h1>',html)
    hero = grab(r'<article class="hero">.*?</article>',html)
    updated = '<section class="cw-final-section cw-final-overview">'+h1
    updated += '<p class="cw-final-identity"><strong>India 5G model</strong> · '+sourced("vivo India specifications",VIVO_PARAM)+'</p>'
    updated += '<p><strong>Verdict:</strong> Choose the X500 Pro for a compact 6.36-inch body and a dedicated 64 MP telephoto if 256 GB is enough.</p>'
    updated += highlights([("Display","6.36-inch LTPO, up to 144 Hz in supported modes"),("Battery","6,510 mAh typical / 6,305 mAh rated · 90 W wired"),("Cameras","50 MP main, 64 MP OIS telephoto, 50 MP ultrawide"),("Processor","MediaTek Dimensity 9600 Pro")])+'</section>'
    updated += '''<section id="buyer-verdict" class="cw-decision-lens"><h2>Who should buy it, and who should skip it?</h2><div class="cw-final-decisions">
<article><h3>Buy it if</h3><ul><li>You want a smaller screen and a dedicated 64 MP stabilized telephoto rather than the larger X200 Pro.</li><li>You value telephoto focus tracking in video and would use the optional extender as a separate accessory.</li></ul></article>
<article><h3>Skip it if</h3><ul><li>You shoot a lot of high-resolution video and want the X200 Pro’s 512 GB instead of a fixed 256 GB.</li><li>You specifically want the 200 MP telephoto offered by the X500 Pro Max. This smaller model has a different lens.</li></ul></article></div></section>
<section id="buyer-variants" class="cw-final-section"><h2>Choose an India variant</h2><p><strong>12 GB + 256 GB</strong> · Eternal Black (192 g) or Apex Orange (197 g). Weights exclude the screen film.</p></section>
<section id="buyer-retailers" class="cw-final-section"><h2>Check stores</h2><div class="cw-final-store-links">'''
    updated += grab(r'<a class="cta" href="https://shop\.vivo\.com/in/product/10383\?skuId=19635"[^>]*>.*?</a>',hero)
    updated += '<a href="https://www.amazon.in/s?k=vivo+X500+Pro+5G" rel="nofollow noopener">Search Amazon</a><a href="https://www.flipkart.com/search?q=vivo+X500+Pro+5G" rel="nofollow noopener">Search Flipkart</a></div>'
    updated += f'<p><strong>Saved vivo India e-store price:</strong> ₹1,49,999 · 12 GB + 256 GB · <time datetime="{CHECKED}">4 Dec 2026</time>. Check the store for the current price and stock.</p></section>'
    s = replace_once(html,hero,updated)
    old = grab(r'<section id="buyer-verdict" class="verdict">.*?</section>',s)
    s = replace_once(s,old,"")
    start=s.index('<div class="cw-spec-sheet">')
    end=s.index('</section></div></div>',start)+len('</section></div></div>')
    spec=s[start:end]
    spec=re.sub(r'(<div class="cw-spec-sheet">)<div class="spec-tiles">.*?(?=<div class="spec-badges">|<div class="spec-sheet">)',r'\1',spec,count=1,flags=re.S)
    spec=re.sub(r'<li><span>India variant and price</span><strong>.*?</strong></li>',"",spec,count=1)
    def add_source(m):
        label,value=m.groups()
        if 'href=' not in value:
            url=VIVO_NEWS if label in {"Software","Availability"} else VIVO_PARAM
            if label=="GPU":
                url="https://www.mediatek.com/products/smartphones/mediatek-dimensity-9600-pro"
            value+=' '+sourced("Original source",url)
        return f'<li><span>{label}</span><strong>{value}</strong></li>'
    spec=re.sub(r'<li><span>([^<]+)</span><strong>(.*?)</strong></li>',add_source,spec,flags=re.S)
    s=s[:start]+'<details class="cw-final-section"><summary>Open full specifications</summary>'+spec+'</details>'+s[end:]
    end=s.index('</details></section>',start)+len('</details></section>')
    buyer='''<section id="buyer-comparison" class="cw-final-section"><h2>Compare two alternatives</h2><ul>
<li><a href="/phones/vivo-x200-pro/">vivo X200 Pro</a>: Compare the 6.78-inch screen, 200 MP stabilized telephoto and 16 GB + 512 GB India variant. '''
    buyer+=sourced("vivo India specifications",X2)+'''.</li>
<li><a href="/phones/new-india-mobiles/vivo-x500-pro-max/">vivo X500 Pro Max</a>: Compare the 200 MP telephoto. It is not the compact Pro’s 64 MP camera. '''
    buyer+=sourced("vivo India specifications","https://www.vivo.com/in/products/param/x500-pro-max")+'.</li></ul></section>'
    buyer+='<details class="cw-phone-box" id="box-and-protection"><summary>Box contents and protection</summary><p>vivo’s India store lists the wall adapter, USB-C cable, case, SIM eject tool and applied screen film. '+sourced("vivo India e-store",VIVO_STORE)+'.</p>'
    buyer+='<p><strong>IP68 and IP69:</strong> '+IP69[0]+' '+sourced("vivo India specifications",VIVO_PARAM)+'.</p><p><strong>Software support:</strong> vivo announced five OS upgrades and seven years of security updates. '+sourced("vivo India launch",VIVO_NEWS)+'.</p></details>'
    buyer+='<section class="cw-final-section" id="buyer-faq"><h2>Buyer FAQs</h2>'
    for q,a,ref in (
        ("Does the India box include the telephoto extender?","No. The 200mm-equivalent accessory is sold separately and is not a second built-in camera.",VIVO_STORE),
        ("Can I expand its storage?","No microSD slot is listed. Choose it only if 256 GB suits your offline files and video.",VIVO_PARAM),
        ("Is the battery 6,305 or 6,510 mAh?","vivo lists 6,305 mAh rated minimum and 6,510 mAh typical. Neither is a tested run time.",VIVO_PARAM),
    ):
        buyer+=faq(q,escape(a)+' '+sourced("Original source",ref)+'.')
    return s[:end]+buyer+'</section>'+s[end:]


def transform(html, model, hindi=False):
    if model=="vivo-x500-pro":
        return x500(html)
    if model=="vivo-v60":
        # This Hindi route now cites the maker's published software term below.
        unknown = r'<section><h2>अपूर्ण जानकारी</h2><p>ये बातें अभी कंपनी के पेज से पक्की नहीं हुईं: OS अपग्रेड का वादा।</p></section>'
        html = re.sub(unknown, "", html, count=1)
        html = html.replace("सिक्योरिटी अपडेट: six साल", "सिक्योरिटी अपडेट: छह साल")
        return render(html,model,hindi,record=VIVO_DATA[model],rival_records=VIVO_RIVALS)
    if model=="xiaomi-14-ultra":
        html=html.replace("https://www.fonearena.com/blog/418736/xiaomi-14-ultra-price-india-specifications.html",escape(MI_SUPPORT,quote=True))
        html=html.replace("India launch coverage","Xiaomi software support table")
        html=html.replace("भारतीय लॉन्च रिपोर्ट","Xiaomi अपडेट सूची").replace(">fonearena.com ↗",">trust.mi.com ↗")
    return render(html,model,hindi,record=DATA[model],rival_records=RIVALS)

"""Buyer guidance on five existing India handset pairs; never rewrite a model photo."""
import re
from html import escape

from python.phone_final_g45 import grab, highlights, replace_once, section, sourced
from python.phone_final_next import faq

P = lambda en, hi: (en, hi)
AID="https://support.apple.com/en-in/108044"
A17="https://support.apple.com/en-in/125089"
AP="https://support.apple.com/en-in/125090"
AM="https://support.apple.com/en-in/125091"
G10="https://store.google.com/in/product/pixel_10_specs?hl=en-IN"
GA="https://store.google.com/in/product/pixel_10a_specs?hl=en-IN"
G9A="https://store.google.com/in/product/pixel_9a_specs?hl=en-IN"
A16="https://support.apple.com/en-in/121029"
CHARGER=(P("Is the wall charger included?","क्या बॉक्स में चार्जर मिलता है?"),P("No. Apple lists a USB-C charging cable and documentation; the wall adapter is separate.","नहीं। Apple के बॉक्स में USB-C केबल और कागज़ हैं। पावर अडैप्टर अलग है।"))
ZOOM=(P("Is 8× a separate camera?","क्या 8× का अलग कैमरा है?"),P("No. The dedicated lens is 4×. The 8× optical-quality mode uses that camera’s sensor.","नहीं। अलग लेंस 4× का है। 8× वाला मोड उसी कैमरे के सेंसर का इस्तेमाल करता है।"))
SIM=(P("Does the India version take a physical SIM?","क्या भारत वाले मॉडल में फिजिकल SIM लगती है?"),P("Yes. Apple lists a nano-SIM and eSIM option for India. Some imported models are eSIM-only.","हाँ। भारत वाले मॉडल में नैनो SIM और eSIM का विकल्प है। कुछ इम्पोर्टेड मॉडल में सिर्फ़ eSIM होती है।"))
GBOX=(P("What is in the India box?","भारत वाले बॉक्स में क्या मिलता है?"),P("Google lists the phone, a USB-C cable and SIM eject tool. A wall adapter is separate.","Google फोन, USB-C केबल और SIM निकालने की पिन देता है। पावर अडैप्टर अलग है।"))

DATA={
 "apple-iphone-17-pro-max":dict(
 code="A3526", src=AM, variants="256 GB / 512 GB / 1 TB / 2 TB",
 verdict=P("Choose the Max for a bigger viewfinder and longer Apple-rated video playback, not for more optical zoom.","बड़ा व्यूफ़ाइंडर और Apple के हिसाब से ज़्यादा वीडियो प्लेबैक चाहिए तो Max लें, ज़्यादा ऑप्टिकल ज़ूम के लिए नहीं।"),
 facts=[P("6.9-inch OLED; up to 120 Hz","6.9 इंच OLED; 120 Hz तक"),P("Up to 37 hours local video in Apple’s India specs","Apple के भारत वाले स्पेसिफिकेशन में लोकल वीडियो 37 घंटे तक"),P("48 MP main, ultrawide and dedicated 4× telephoto","48 MP मुख्य, अल्ट्रावाइड और अलग 4× टेलीफ़ोटो"),P("Apple A19 Pro","Apple A19 Pro")],
 buy=[P("You edit video on the phone and want more space to frame shots through the dedicated 4× Fusion Telephoto.","फोन पर वीडियो एडिट करते हैं और अलग 4× Fusion टेलीफ़ोटो से शूट करते वक्त बड़ी स्क्रीन काम आती है।"),P("You regularly keep large video projects on the phone and would use the 2 TB option.","बड़े वीडियो प्रोजेक्ट फोन में रखते हैं और 2 TB का इस्तेमाल करेंगे।")],
 skip=[P("You expect a longer native zoom than the 17 Pro; both use the same focal length.","17 Pro से लंबा असली ज़ूम चाहिए; दोनों की फोकल लेंथ एक है।"),P("You hold the phone for long shoots and prefer less than the Max’s 231 g weight.","लंबी शूटिंग में फोन हाथ में रखते हैं और 231 ग्राम भारी लगेगा।")],
 rivals=[("apple-iphone-17-pro","iPhone 17 Pro",AP,P("Same native telephoto reach at 204 g on the India model.","वही असली टेलीफ़ोटो ज़ूम, 204 ग्राम के भारतीय मॉडल में।")),("apple-iphone-17","iPhone 17",A17,P("A smaller option if you won’t use the separate telephoto.","अलग टेलीफ़ोटो इस्तेमाल नहीं करेंगे तो छोटा विकल्प।"))],
 faqs=[CHARGER,ZOOM,SIM]),
 "apple-iphone-17-pro":dict(
 code="A3523",src=AP,variants="256 GB / 512 GB / 1 TB",
 verdict=P("Choose the 17 Pro if you want the Max’s native telephoto reach in a smaller body.","Max जैसा असली टेलीफ़ोटो ज़ूम छोटे फोन में चाहिए तो 17 Pro देखें।"),
 facts=[P("6.3-inch OLED; up to 120 Hz","6.3 इंच OLED; 120 Hz तक"),P("Up to 31 hours local video in Apple’s India specs","Apple के भारत वाले स्पेसिफिकेशन में लोकल वीडियो 31 घंटे तक"),P("48 MP main, ultrawide and dedicated 4× telephoto","48 MP मुख्य, अल्ट्रावाइड और अलग 4× टेलीफ़ोटो"),P("Apple A19 Pro","Apple A19 Pro")],
 buy=[P("You film distant subjects and want the dedicated 4× Fusion Telephoto without stepping up to the Max.","दूर की चीज़ें शूट करते हैं और Max लिए बिना अलग 4× Fusion टेलीफ़ोटो चाहते हैं।"),P("Your editing workflow needs Apple Log 2 or ProRes RAW on the phone.","फोन पर एडिटिंग के लिए Apple Log 2 या ProRes RAW चाहिए।")],
 skip=[P("You keep very large video projects offline and want the Max’s 2 TB option.","बड़े वीडियो प्रोजेक्ट ऑफलाइन रखते हैं और Max का 2 TB विकल्प चाहिए।"),P("Most of your photos are close-ups and you do not need the Pro camera tools.","ज़्यादातर पास से फोटो लेते हैं और Pro वाले कैमरा टूल की ज़रूरत नहीं है।")],
 rivals=[("apple-iphone-17-pro-max","iPhone 17 Pro Max",AM,P("Compare if the bigger screen or longer video rating is worth carrying the 231 g India model.","बड़ी स्क्रीन या लंबे वीडियो प्लेबैक के लिए 231 ग्राम का भारतीय मॉडल ठीक है तो देखें।")),("apple-iphone-17","iPhone 17",A17,P("Keep a similarly sized screen if you can give up the dedicated zoom camera.","अलग ज़ूम कैमरा छोड़ सकते हैं तो लगभग उसी साइज़ की स्क्रीन मिलेगी।"))],
 faqs=[CHARGER,ZOOM,SIM]),
 "apple-iphone-17":dict(
 code="A3520",src=A17,variants="256 GB / 512 GB",
 verdict=P("Choose the base 17 for smoother scrolling and more starting storage than the base 16; look at the Pro for long optical zoom.","बेस 16 से स्मूद स्क्रॉलिंग और ज़्यादा शुरुआती स्टोरेज चाहिए तो 17 देखें। लंबा ऑप्टिकल ज़ूम चाहिए तो Pro देखें।"),
 facts=[P("6.3-inch OLED; up to 120 Hz","6.3 इंच OLED; 120 Hz तक"),P("Up to 30 hours local video in Apple’s India specs","Apple के भारत वाले स्पेसिफिकेशन में लोकल वीडियो 30 घंटे तक"),P("48 MP main and 48 MP ultrawide","48 MP मुख्य और 48 MP अल्ट्रावाइड"),P("Apple A19","Apple A19")],
 buy=[P("You use group selfies or video calls and want the Center Stage front camera.","ग्रुप सेल्फी या वीडियो कॉल करते हैं और Center Stage फ्रंट कैमरा चाहते हैं।"),P("You want smoother scrolling on the standard iPhone rather than buying the Pro just for the screen.","स्मूद स्क्रॉलिंग के लिए सिर्फ़ स्क्रीन की वजह से Pro नहीं लेना चाहते।")],
 skip=[P("You often photograph distant subjects and want a dedicated zoom lens.","दूर की चीज़ें अक्सर शूट करते हैं और अलग ज़ूम लेंस चाहते हैं।"),P("You regularly transfer big video files by cable and need faster than USB 2 data speeds.","बड़ी वीडियो फ़ाइलें केबल से भेजते हैं और USB 2 से तेज़ डेटा स्पीड चाहिए।")],
 rivals=[("apple-iphone-16","iPhone 16",A16,P("Worth comparing if a lighter phone matters more than ProMotion.","ProMotion से ज़्यादा हल्का फोन चाहिए तो देखें।")),("apple-iphone-17-pro","iPhone 17 Pro",AP,P("Compare for a dedicated telephoto and USB 3 data speeds.","अलग टेलीफ़ोटो और USB 3 डेटा स्पीड चाहिए तो देखें।"))],
 faqs=[CHARGER,SIM,(P("Does 2× use a separate zoom lens?","क्या 2× के लिए अलग ज़ूम लेंस है?"),P("No. It uses the 48 MP main camera. The 17 Pro has a dedicated telephoto.","नहीं। यह 48 MP मुख्य कैमरे से आता है। 17 Pro में अलग टेलीफ़ोटो है।"))]),
 "google-pixel-10":dict(
 code="GK2MP",src=G10,variants="12 GB RAM + 256 GB",
 verdict=P("Pick this Pixel for a true 5× camera and magnetic Qi2 charging, if both will get regular use.","अलग 5× कैमरा और मैग्नेटिक Qi2 चार्जिंग दोनों इस्तेमाल करेंगे तो इस Pixel को देखें।"),
 facts=[P("6.3-inch OLED; 60–120 Hz","6.3 इंच OLED; 60–120 Hz"),P("4,970 mAh typical","4,970 mAh सामान्य क्षमता"),P("48 MP main, 13 MP ultrawide, 10.8 MP 5× optical telephoto","48 MP मुख्य, 13 MP अल्ट्रावाइड, 10.8 MP का अलग 5× ऑप्टिकल टेलीफ़ोटो"),P("Google Tensor G5","Google Tensor G5")],
 buy=[P("You want a separate long lens for travel details or outdoor portraits.","सफ़र में दूर की चीज़ें या बाहर पोर्ट्रेट शूट करने के लिए अलग लंबा लेंस चाहिए।"),P("You already use compatible magnetic Qi2 stands or chargers.","आपके पास संगत मैग्नेटिक Qi2 स्टैंड या चार्जर है।")],
 skip=[P("You mainly take wide photos and won’t benefit from the extra zoom lens over the 10a.","ज़्यादातर वाइड फोटो लेते हैं और 10a से अलग ज़ूम लेंस का फायदा नहीं होगा।"),P("You need more than the India store’s 256 GB for offline projects.","ऑफलाइन प्रोजेक्ट के लिए भारत के स्टोर वाले 256 GB से ज़्यादा चाहिए।")],
 rivals=[("google-pixel-10a","Pixel 10a",GA,P("At 183 g, it is 21 g lighter than the Pixel 10; choose it if the dedicated zoom and Pixelsnap aren’t needed.","183 ग्राम का है, Pixel 10 से 21 ग्राम हल्का। अलग ज़ूम और Pixelsnap की ज़रूरत नहीं तो देखें।")),("apple-iphone-17","iPhone 17",A17,P("Check if iOS matters more to you than a dedicated zoom lens.","अलग ज़ूम लेंस से ज़्यादा iOS ज़रूरी है तो देखें।"))],
 faqs=[GBOX,(P("Is 20× optical zoom?","क्या 20× ऑप्टिकल ज़ूम है?"),P("No. The dedicated lens is 5×; Google lists Super Zoom up to 20×.","नहीं। अलग लेंस 5× का है। 20× Super Zoom की बताई सीमा है।")),(P("Does it charge magnetically?","क्या मैग्नेटिक चार्जिंग है?"),P("Yes. Google lists Pixelsnap Qi2 up to 15 W with compatible equipment.","हाँ। संगत उपकरण के साथ Google 15 W तक Pixelsnap Qi2 बताता है।"))]),
 "google-pixel-10a":dict(
 code="G4H7L",src=GA,variants="8 GB RAM + 256 GB",
 verdict=P("Consider the 10a for a wide/ultrawide Pixel camera and long updates, not for a telephoto lens or a processor upgrade over the 9a.","वाइड और अल्ट्रावाइड कैमरा व लंबे अपडेट चाहिए तो 10a देखें। टेलीफ़ोटो या 9a से नया प्रोसेसर चाहिए तो नहीं।"),
 facts=[P("6.3-inch pOLED; 60–120 Hz","6.3 इंच pOLED; 60–120 Hz"),P("5,100 mAh typical","5,100 mAh सामान्य क्षमता"),P("48 MP main and 13 MP ultrawide","48 MP मुख्य और 13 MP अल्ट्रावाइड"),P("Google Tensor G4","Google Tensor G4")],
 buy=[P("You want both wide and ultrawide framing and do not shoot much at long distances.","वाइड और अल्ट्रावाइड दोनों चाहिए और दूर की चीज़ें कम शूट करते हैं।"),P("You plan to keep the phone for years and value Google’s published update window.","फोन कई साल रखेंगे और Google की बताई अपडेट अवधि आपके लिए ज़रूरी है।")],
 skip=[P("You already use a Pixel 9a and want a new chipset, not another Tensor G4.","Pixel 9a पहले से है और फिर से Tensor G4 नहीं, नया प्रोसेसर चाहिए।"),P("You need the Pixel 10’s separate long lens or magnetic Pixelsnap hardware.","Pixel 10 जैसा अलग लंबा लेंस या मैग्नेटिक Pixelsnap चाहिए।")],
 rivals=[("google-pixel-10","Pixel 10",G10,P("Compare if the separate 5× optical telephoto or magnetic Qi2 charging is worth 21 g extra.","अलग 5× ऑप्टिकल टेलीफ़ोटो या मैग्नेटिक Qi2 चार्जिंग के लिए 21 ग्राम ज़्यादा वज़न ठीक है तो देखें।")),("google-pixel-9a","Pixel 9a",G9A,P("Both list Tensor G4; compare Gorilla Glass 7i on the 10a with Gorilla Glass 3 on the 9a before buying.","दोनों में Tensor G4 है। खरीदने से पहले 10a का Gorilla Glass 7i और 9a का Gorilla Glass 3 देखें।"))],
 faqs=[GBOX,(P("Does it have magnetic Pixelsnap?","क्या इसमें मैग्नेटिक Pixelsnap है?"),P("No. Google lists Qi wireless charging for the 10a, not the Pixel 10’s magnetic Pixelsnap.","नहीं। 10a में Google Qi वायरलेस चार्जिंग बताता है, Pixel 10 वाला मैग्नेटिक Pixelsnap नहीं।")),(P("Does a 45 W charger mean 45 W phone input?","क्या 45 W चार्जर से फोन 45 W पर चार्ज होता है?"),P("Google used a compatible 45 W or higher adapter for the test; it does not say the phone draws 45 W.","Google ने टेस्ट में 45 W या उससे ऊपर का संगत अडैप्टर लिया। इससे फोन की इनपुट स्पीड 45 W साबित नहीं होती।"))]),
}

def _stores_class(block):
    revised,n=re.subn(r'<p class="mobile-fact-links">([^<]*(?:<a\b[^>]*>.*?</a>[^<]*)+)</p>',
                      r'<div class="mobile-fact-links cw-final-store-links">\1</div>',block,count=1,flags=re.S)
    if not n:
        revised,n=re.subn(r'<p>((?:\s*<a\b[^>]*>.*?</a>\s*(?:·\s*)?)+)</p>',
                          r'<div class="cw-final-store-links">\1</div>',block,count=1,flags=re.S)
    if n != 1:
        raise ValueError("Existing retailer links not found")
    return revised


def transform(markup, model, hindi=False, *, record=None):
    d=DATA[model] if record is None else record
    i=int(hindi)
    labels=("स्क्रीन","बैटरी","कैमरा","प्रोसेसर") if hindi else ("Display","Battery","Cameras","Processor")
    h1=grab(r'<h1\b[^>]*>.*?</h1>',markup)
    id_src=AID if model.startswith("apple-") else d["src"]
    source_label="मूल स्रोत" if hindi else "Original source"
    network=d.get("network","5G")
    label=f"भारत का {network} मॉडल" if hindi else f"India {network} model"
    india_id=f"{d['code']} · {label}" if d["code"] else label
    verdict="फैसला" if hindi else "Verdict"
    hero='<section class="cw-final-section cw-final-overview">'+h1+(
      f'<p class="cw-final-identity"><strong>{india_id}</strong> · {sourced(source_label,id_src)}</p>'
      f'<p><strong>{verdict}:</strong> {d["verdict"][i]}</p>'
    )+highlights([(label,v[i]) for label,v in zip(labels,d["facts"])])+'</section>'
    heading="किसके लिए सही है?" if hindi else "Who should buy it, and who should skip it?"
    fit=' id="who-is-it-for"' if model=="apple-iphone-17" and not hindi else ''
    decision=f'<section class="cw-decision-lens"{fit} aria-labelledby="buyer-verdict"><h2 id="buyer-verdict">{heading}</h2><div class="cw-final-decisions">'
    for label,key in ((P("Buy it if","लें अगर"),"buy"),(P("Skip it if","न लें अगर"),"skip")):
        decision+=f'<article><h3>{label[i]}</h3><ul>'+''.join(f'<li>{item[i]}</li>' for item in d[key])+'</ul></article>'
    decision+='</div></section>'
    rival_heading="दो विकल्प भी देखें" if hindi else "Compare two alternatives"
    prefix="/hi/phones/" if hindi else "/phones/"
    rivals=f'<section id="buyer-comparison" class="cw-final-section"><h2>{rival_heading}</h2><ul>'
    rivals+=''.join(f'<li>{sourced(label,("/phones/" if "/" in slug else prefix)+slug+"/")}: {reason[i]} {sourced("स्रोत" if hindi else "Specifications",src)}.</li>'
                   for slug,label,src,reason in d["rivals"])+'</ul></section>'
    faq_heading="खरीदने से पहले सवाल" if hindi else "Buyer FAQs"
    faq_id='faq' if model=="apple-iphone-17" and not hindi else 'buyer-faq'
    faq_html=f'<section id="{faq_id}" class="cw-final-section"><h2>{faq_heading}</h2>'
    faq_html+=''.join(faq(q[i],a[i]+f' {sourced("स्रोत" if hindi else "Source",d["src"])}.') for q,a in d["faqs"])+'</section>'
    box=grab(r'<details class="cw-phone-box" id="box-and-protection">.*?</details>',markup)
    title="बॉक्स और सुरक्षा" if hindi else "Box contents and protection"
    ownership=f'<section class="cw-final-section"><h2>{title}</h2>{box}</section>'

    if hindi:
        old=grab(r'<section class="cw-decision-lens">.*?</section>',markup)
        if not old: raise ValueError("Expected Hindi buyer guidance")
        choices=(f'<section id="buyer-variants" class="cw-final-section"><h2>भारत का वेरिएंट चुनें</h2>'
                 f'<p>{escape(d["variants"])} · {sourced("मूल स्रोत",d["src"])}</p></section>')
        raw_store=grab(r'<section><h2>विक्रेता पर देखें</h2>.*?</section>',markup)
        if not raw_store: raise ValueError("Missing Hindi store anchors")
        stores=_stores_class(raw_store).replace('<section>', '<section id="buyer-retailers" class="cw-final-section">',1)
        s=replace_once(markup,raw_store,"")
        s=replace_once(s,old,"")
        s=replace_once(s,box,"")
        s=replace_once(s,h1,hero+decision+choices+stores)
        # Keep the old related links and site help; add the model-specific comparison after full specs.
        position=s.rindex("</main>")
        return s[:position]+rivals+ownership+faq_html+s[position:]

    s=replace_once(markup,box,"")
    if model=="apple-iphone-17":
        old=section(s,"who-is-it-for")
        s=replace_once(s,old,"")
        retail=grab(r'<section><h2>Check retailer listings</h2>.*?</section>',s)
        stores=_stores_class(retail).replace('<section>','<section id="buyer-retailers" class="cw-final-section">',1)
        s=replace_once(s,retail,"")
        old=grab(r'<section class="cw-decision-lens">.*?</section>',s)
        s=replace_once(s,old,"")
        old=grab(r'<section><h2>Key documented facts</h2>.*?</section>',s)
        s=replace_once(s,old,"")
        old_faq=section(s,"faq")
        s=replace_once(s,old_faq,"")
        # The evidence is already shown in the highlights and grouped specifications.
        old_summary=grab(r'<p class="guide-summary">.*?</p>',s)
        s=replace_once(s,old_summary,"")
        s=replace_once(s,h1,hero+decision+stores)
    else:
        old=grab(r'<section class="cw-decision-lens" aria-labelledby="buyer-verdict">.*?</section>',s)
        s=replace_once(s,old,decision)
        s=replace_once(s,section(s,"buyer-comparison"),"")
        stores=section(s,"buyer-retailers")
        s=replace_once(s,stores,_stores_class(stores))
        old=grab(r'<section><h2>Buyer FAQ</h2>.*?</section>',s)
        s=replace_once(s,old,"")
        s=replace_once(s,h1,hero)

    # Preserve the in-page iPhone picker, originals for price sources, and genuine figures.
    token='<section class="browse-more" id="browse-more"'
    pos=s.index(token)
    return s[:pos]+rivals+ownership+faq_html+s[pos:]

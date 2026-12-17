"""Targeted, bilingual buying summaries for four existing model pairs."""
import re
from html import escape

from python.phone_final_g45 import grab, highlights, replace_once, section, sourced
from python.phone_final_next import faq

X7="https://www.flipkart.com/poco-x7-pro-5g-obsidian-black-256-gb/p/itm83a82908d7dbb?ov_redirect=true"
N3="https://in.nothing.tech/products/phone-3a"
I16="https://support.apple.com/en-in/121029"
P16="https://support.apple.com/en-in/121031"
A36="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a36-5g/"
NEO="https://www.iqoo.com/in/products/param/neo10"
I17="https://www.apple.com/in/iphone-17/"
P17="https://www.apple.com/in/iphone-17-pro/"


def pair(en,hi):
    return en,hi


DATA={
"poco-x7-pro": {
 "name":"POCO X7 Pro 5G","src":X7,
 "identity":pair("India · 5G","भारत का 5G मॉडल"),
 "verdict":pair("Pick it for fast wired charging and 256 GB. Match the Indian variant before using its battery figure.","तेज़ चार्जिंग और 256 GB स्टोरेज चाहिए तो देखें। बैटरी का आँकड़ा देखते समय भारत का वेरिएंट मिलाएँ।"),
 "facts":[pair("6.67-inch 1.5K AMOLED, up to 120 Hz","6.67 इंच 1.5K AMOLED, 120 Hz तक"),pair("6,550 mAh typical (India)","6,550 mAh सामान्य क्षमता (भारत)"),pair("50 MP main with OIS + 8 MP ultrawide","50 MP मुख्य कैमरा OIS के साथ + 8 MP अल्ट्रावाइड"),pair("Dimensity 8400-Ultra","Dimensity 8400-Ultra")],
 "buy":[pair("You keep larger games or offline videos and want 256 GB in either reviewed RAM tier.","बड़े गेम या ऑफलाइन वीडियो रखते हैं और दोनों RAM विकल्पों में 256 GB चाहते हैं।"),pair("You top up in short breaks and the selected India pack includes the compatible adapter.","छोटे ब्रेक में चार्ज करते हैं और चुने हुए भारतीय पैक में संगत अडैप्टर है।")],
 "skip":[pair("You want a separate optical zoom camera for portraits.","पोर्ट्रेट के लिए अलग ऑप्टिकल ज़ूम कैमरा चाहिए।"),pair("You want wireless charging, not just a higher wired charging limit.","सिर्फ़ तेज़ वायर्ड चार्जिंग नहीं, वायरलेस चार्जिंग चाहिए।")],
 "variants":pair("8 GB + 256 GB or 12 GB + 256 GB. The 12 GB option adds physical RAM, not storage.","8 GB + 256 GB या 12 GB + 256 GB। 12 GB वाले में RAM बढ़ती है, स्टोरेज नहीं।"),
 "rivals":[("iqoo-neo-10","iQOO Neo 10",NEO,pair("Compare if you want a higher wired charging limit.","और तेज़ वायर्ड चार्जिंग चाहिए तो देखें।")),("nothing-phone-3a","Nothing Phone (3a)",N3,pair("Compare if a dedicated 2× camera matters for portraits.","पोर्ट्रेट के लिए अलग 2× कैमरा चाहिए तो देखें।"))],
 "faq":[
 (pair("Does the 90 W adapter come in the box?","क्या 90 W अडैप्टर बॉक्स में मिलता है?"),pair("The checked Obsidian Black 8/256 GB India listing includes it. Confirm the selected pack.","जाँची गई Obsidian Black 8/256 GB भारतीय लिस्टिंग में है। अपना पैक अलग से मिलाएँ।")),
 (pair("Is every X7 Pro battery the same size?","क्या हर X7 Pro की बैटरी एक जैसी है?"),pair("No. The exact India listing gives 6,550 mAh; don’t apply the global capacity to this pack.","नहीं। इस भारतीय लिस्टिंग में 6,550 mAh है। ग्लोबल वेरिएंट का आँकड़ा इस पैक पर लागू न करें।")),
 (pair("Is 2× framing from a separate telephoto?","क्या 2× ज़ूम के लिए अलग टेलीफ़ोटो कैमरा है?"),pair("No. The listing describes 2× in-sensor framing from the main camera, alongside an ultrawide.","नहीं। लिस्टिंग में 2× फ्रेमिंग मुख्य कैमरे के सेंसर से है। दूसरा कैमरा अल्ट्रावाइड है।"))]},
"nothing-phone-3a": {
 "name":"Nothing Phone (3a)","src":N3,
 "identity":pair("India · Phone (3a) 5G","भारत का Phone (3a) 5G"),
 "verdict":pair("Choose it for a dedicated portrait lens and daylight readability if wireless charging is not a priority.","अलग पोर्ट्रेट लेंस और बड़ी AMOLED स्क्रीन चाहिए तो देखें। वायरलेस चार्जिंग इसकी खासियत नहीं है।"),
 "facts":[pair("6.77-inch Full HD+ AMOLED, up to 120 Hz","6.77 इंच Full HD+ AMOLED, 120 Hz तक"),pair("5,000 mAh","5,000 mAh"),pair("50 MP main + dedicated 2× telephoto","50 MP मुख्य + अलग 2× टेलीफ़ोटो"),pair("Snapdragon 7s Gen 3","Snapdragon 7s Gen 3")],
 "buy":[pair("You take portraits and want a separate 2× optical camera instead of main-sensor cropping.","पोर्ट्रेट लेते हैं और मुख्य कैमरा क्रॉप की जगह अलग 2× ऑप्टिकल कैमरा चाहते हैं।"),pair("You like the Glyph lights and can choose 128 or 256 GB for the same 8 GB physical RAM.","Glyph लाइट पसंद है और 8 GB RAM में 128 या 256 GB अपनी जरूरत से चुनना चाहते हैं।")],
 "skip":[pair("You want to charge on a wireless pad.","वायरलेस पैड पर चार्ज करना चाहते हैं।"),pair("You want more optical reach than a 2× portrait lens gives you.","पोर्ट्रेट के 2× लेंस से ज्यादा ऑप्टिकल ज़ूम चाहिए।")],
 "variants":pair("8 GB + 128 GB or 8 GB + 256 GB. Choose more storage for offline video, not more RAM.","8 GB + 128 GB या 8 GB + 256 GB। ज्यादा ऑफलाइन वीडियो के लिए ज्यादा स्टोरेज चुनें; RAM वही है।"),
 "rivals":[("samsung-galaxy-a36-5g","Samsung Galaxy A36 5G",A36,pair("Compare if Samsung’s software support matters more than the dedicated portrait lens.","अलग पोर्ट्रेट लेंस से ज्यादा Samsung के अपडेट चाहिए तो देखें।")),("poco-x7-pro","POCO X7 Pro 5G",X7,pair("Compare if a higher wired charging limit matters more than optical portraits.","पोर्ट्रेट से ज्यादा तेज़ वायर्ड चार्जिंग चाहिए तो देखें।"))],
 "faq":[
 (pair("Does it support wireless charging?","क्या इसमें वायरलेस चार्जिंग है?"),pair("No. The India model lists wired charging up to 50 W.","नहीं। भारतीय मॉडल में 50 W तक वायर्ड चार्जिंग दी गई है।")),
 (pair("Is the 4× setting a second optical lens?","क्या 4× के लिए भी अलग ऑप्टिकल लेंस है?"),pair("No. Nothing lists a dedicated 2× lens and describes 4× as lossless zoom, not another lens.","नहीं। अलग लेंस 2× का है। Nothing 4× को लॉसलेस ज़ूम बताता है, अलग लेंस नहीं।")),
 (pair("Can I take it underwater?","क्या फोन पानी में डुबो सकते हैं?"),pair("No. IP64 covers dust and splashes in testing, not immersion.","नहीं। IP64 धूल और छींटों की लैब जाँच है, डुबोने की नहीं।"))]},
"apple-iphone-16": {
 "name":"Apple iPhone 16","src":I16,
 "identity":pair("iPhone 16 · India 5G specifications","iPhone 16 · भारत के 5G स्पेसिफिकेशन"),
 "verdict":pair("Pick the base iPhone 16 for a lighter body and a familiar 6.1-inch size. Look at the Pro if you often shoot faraway subjects.","हल्का iPhone और 6.1 इंच की स्क्रीन चाहिए तो 16 देखें। दूर की चीज़ें अक्सर शूट करते हैं तो Pro देखें।"),
 "facts":[pair("6.1-inch Super Retina XDR OLED","6.1 इंच Super Retina XDR OLED"),pair("Apple-rated video playback up to 22 hours","Apple के मुताबिक वीडियो प्लेबैक 22 घंटे तक"),pair("48 MP main + ultrawide","48 MP मुख्य कैमरा + अल्ट्रावाइड"),pair("Apple A18","Apple A18")],
 "buy":[pair("You want the 170 g model for one-handed use.","एक हाथ से इस्तेमाल के लिए 170 ग्राम वाला मॉडल चाहिए।"),pair("You mostly shoot close to the subject and rarely need a dedicated long zoom lens.","ज़्यादातर पास की चीज़ें शूट करते हैं और लंबा ज़ूम कम चाहिए।")],
 "skip":[pair("You want the Pro’s separate 5× lens.","Pro का अलग 5× लेंस चाहिए।"),pair("You want ProMotion for smoother scrolling.","और स्मूद स्क्रॉलिंग के लिए ProMotion चाहिए।")],
 "variants":pair("128 GB, 256 GB or 512 GB. Apple does not publish physical RAM for this model.","128 GB, 256 GB या 512 GB। Apple इस मॉडल की फिजिकल RAM नहीं बताता।"),
 "rivals":[("apple-iphone-16-pro","iPhone 16 Pro",P16,pair("Compare for the dedicated 5× telephoto and ProMotion.","अलग 5× टेलीफ़ोटो और ProMotion चाहिए तो देखें।")),("apple-iphone-17","iPhone 17",I17,pair("Compare for ProMotion if scrolling matters more than keeping the same generation.","इसी पीढ़ी पर रहना जरूरी नहीं और ProMotion चाहिए तो देखें।"))],
 "faq":[
 (pair("Is there a wall charger in the box?","क्या बॉक्स में चार्जर है?"),pair("No. Apple lists a USB-C charging cable and documentation, not a wall adapter.","नहीं। Apple USB‑C चार्जिंग केबल और कागज़ देता है, पावर अडैप्टर नहीं।")),
 (pair("Does it have a separate 2× camera?","क्या 2× का अलग कैमरा है?"),pair("No. The 2× option uses the 48 MP main camera.","नहीं। 2× विकल्प 48 MP मुख्य कैमरे से आता है।")),
 (pair("Does IP68 cover accidental water damage?","क्या IP68 का मतलब पानी से खराब होने पर कवर मिलेगा?"),pair("No. Apple says liquid damage is not covered under its warranty. IP68 is a controlled test.","नहीं। Apple के मुताबिक तरल से नुकसान वारंटी में नहीं है। IP68 एक नियंत्रित जाँच है।"))]},
"apple-iphone-16-pro": {
 "name":"Apple iPhone 16 Pro","src":P16,
 "identity":pair("iPhone 16 Pro · India 5G specifications","iPhone 16 Pro · भारत के 5G स्पेसिफिकेशन"),
 "verdict":pair("Choose the 16 Pro for a dedicated 5× lens and ProMotion if the extra weight is worth it to you.","अलग 5× लेंस और ProMotion चाहिए तो 16 Pro देखें। फोन भारी है, यह भी ध्यान रखें।"),
 "facts":[pair("6.3-inch OLED, ProMotion up to 120 Hz","6.3 इंच OLED, 120 Hz तक ProMotion"),pair("Apple-rated video playback up to 27 hours","Apple के मुताबिक वीडियो प्लेबैक 27 घंटे तक"),pair("48 MP main + separate 5× telephoto","48 MP मुख्य + अलग 5× टेलीफ़ोटो"),pair("Apple A18 Pro","Apple A18 Pro")],
 "buy":[pair("You frequently photograph faraway subjects using a dedicated optical lens.","दूर की चीज़ें अक्सर शूट करते हैं और अलग ऑप्टिकल लेंस चाहिए।"),pair("You want smoother scrolling and are comfortable with a 199 g handset.","स्मूद स्क्रॉलिंग चाहिए और 199 ग्राम का फोन ठीक है।")],
 "skip":[pair("You prefer the lighter iPhone 16 and rarely use a long lens.","हल्का iPhone 16 पसंद है और लंबे ज़ूम का कम इस्तेमाल करते हैं।"),pair("You want a wall charger bundled with every phone.","हर फोन के बॉक्स में पावर अडैप्टर चाहिए।")],
 "variants":pair("128 GB, 256 GB, 512 GB or 1 TB. Apple does not publish physical RAM for this model.","128 GB, 256 GB, 512 GB या 1 TB। Apple इस मॉडल की फिजिकल RAM नहीं बताता।"),
 "rivals":[("apple-iphone-16","iPhone 16",I16,pair("Compare if a lighter body matters more than a dedicated zoom lens.","अलग ज़ूम लेंस से ज्यादा हल्का फोन चाहिए तो देखें।")),("apple-iphone-17-pro","iPhone 17 Pro",P17,pair("Compare the newer Pro’s dedicated 4× optical lens; its 8× optical-quality mode is not another lens.","नए Pro में अलग 4× ऑप्टिकल लेंस है। उसका 8× ऑप्टिकल-क्वालिटी मोड अलग लेंस नहीं है।"))],
 "faq":[
 (pair("Is 5× a dedicated optical lens?","क्या 5× का अलग ऑप्टिकल लेंस है?"),pair("Yes. Apple specifies a separate 120 mm-equivalent 5× telephoto.","हाँ। Apple 120 mm के बराबर अलग 5× टेलीफ़ोटो बताता है।")),
 (pair("Does Apple include a wall adapter?","क्या Apple पावर अडैप्टर देता है?"),pair("No. The box lists a one-metre USB-C charging cable and documentation.","नहीं। बॉक्स में एक मीटर की USB‑C चार्जिंग केबल और कागज़ हैं।")),
 (pair("Does every iPhone 16 Pro have a physical SIM tray?","क्या हर iPhone 16 Pro में फिजिकल SIM ट्रे है?"),pair("No. Apple distinguishes the US models without a tray. Confirm the country of an imported unit.","नहीं। Apple के अमेरिकी मॉडल में ट्रे नहीं है। इम्पोर्टेड फोन खरीदें तो उसका देश मिलाएँ।"))]},
}

def transform(markup, model, hindi=False):
    d=DATA[model];i=int(hindi); lang="hi/" if hindi else ""
    h1=grab(r'<h1\b[^>]*>.*?</h1>',markup)
    labels=("स्क्रीन","बैटरी","कैमरा","प्रोसेसर") if hindi else ("Display","Battery","Cameras","Processor")
    hero='<section class="cw-final-section cw-final-overview">'+h1+f'<p class="cw-final-identity"><strong>{d["identity"][i]}</strong> · {sourced("मूल स्रोत" if hindi else "Original source",d["src"])}</p>'+f'<p><strong>{"फैसला" if hindi else "Verdict"}:</strong> {d["verdict"][i]}</p>'+highlights([(lbl,v[i]) for lbl,v in zip(labels,d["facts"])])+'</section>'
    heading="किसके लिए सही है?" if hindi else "Who should buy it, and who should skip it?"
    decision=f'<section class="cw-decision-lens" aria-labelledby="buyer-verdict"><h2 id="buyer-verdict">{heading}</h2><div class="cw-final-decisions"><article><h3>{"लें अगर" if hindi else "Buy it if"}</h3><ul>'+''.join(f'<li>{x[i]}</li>' for x in d["buy"])+'</ul></article><article><h3>'+("न लें अगर" if hindi else "Skip it if")+'</h3><ul>'+''.join(f'<li>{x[i]}</li>' for x in d["skip"])+'</ul></article></div></section>'
    rivals='<section class="cw-final-section" id="buyer-comparison"><h2>'+("दो विकल्प भी देखें" if hindi else "Compare two alternatives")+'</h2><ul>'+''.join(f'<li>{sourced(label,"/"+lang+"phones/"+slug+"/")}: {reason[i]} {sourced("स्रोत" if hindi else "Specifications",ref)}.</li>' for slug,label,ref,reason in d["rivals"])+'</ul></section>'
    if model=="nothing-phone-3a":
        zoom=pair("The 3a has a 2× optical lens and a separate 4× setting based on the same camera. The Pro has a 3× optical lens.","3a में अलग 2× ऑप्टिकल लेंस है। 4× मोड उसी कैमरे से आता है। Pro में अलग 3× ऑप्टिकल लेंस है।")[i]
        rivals=rivals.removesuffix("</section>")+f'<p>{zoom} {sourced("Nothing India: 3a Pro","https://in.nothing.tech/products/phone-3a-pro")}.</p></section>'
    faq_html='<section class="cw-final-section" id="buyer-faq"><h2>'+("खरीदने से पहले सवाल" if hindi else "Buyer FAQs")+'</h2>'+''.join(faq(q[i],a[i]+f' {sourced("स्रोत" if hindi else "Source",d["src"])}.') for q,a in d["faq"])+'</section>'
    box=grab(r'<details class="cw-phone-box" id="box-and-protection">.*?</details>',markup)
    heading="बॉक्स और सुरक्षा" if hindi else "Box contents and protection"
    ownership=f'<section class="cw-final-section"><h2>{heading}</h2>{box}</section>'
    markup=replace_once(markup,box,"")
    if not hindi:
        s=replace_once(markup,h1,hero)
        old=grab(r'<section class="cw-decision-lens" aria-labelledby="buyer-verdict">.*?</section>',s)
        s=replace_once(s,old,decision)
        compare=section(s,"buyer-comparison")
        s=replace_once(s,compare,"")
        stores=section(s,"buyer-retailers")
        updated=re.sub(r'<p class="mobile-fact-links">([^<]*(?:<a\b[^>]*>.*?</a>[^<]*)+)</p>',r'<div class="mobile-fact-links cw-final-store-links">\1</div>',stores,flags=re.S)
        s=replace_once(s,stores,updated)
        # Put the rival and FAQ sections after the specs; do not rewrite the model figure.
        token='<section id="browse-more"'
        if token not in s:
            token='<section class="browse-more"'
        pos=s.find(token)
        if pos<0:
            pos=s.find('</main>')
        return s[:pos]+rivals+ownership+faq_html+s[pos:]
    old_balanced=grab(r'<section class="cw-decision-lens">.*?</section>',markup)
    markup=replace_once(markup,old_balanced,"")
    hrefs=re.findall(r'<a\b[^>]*href="(https://[^"]+)"[^>]*>',markup)
    am=next((u for u in hrefs if "amazon.in/s?" in u),None)
    fl=next((u for u in hrefs if "flipkart.com/search?" in u),None)
    links=(f'<a href="{am}">Amazon पर खोजें</a>' if am else "")+(f'<a href="{fl}">Flipkart पर खोजें</a>' if fl else "")
    variant=f'<section class="cw-final-section" id="buyer-variants"><h2>भारत का वेरिएंट चुनें</h2><p>{d["variants"][i]}</p></section><section class="cw-final-section" id="buyer-retailers"><h2>स्टोर पर कीमत देखें</h2><div class="cw-final-store-links">{links}</div><p>ऑर्डर से पहले सही स्टोरेज, रंग और विक्रेता की वारंटी मिलाएँ।</p></section>'
    if model=="poco-x7-pro":
        href=escape(X7,quote=True)
        variant=variant.replace('<div class="cw-final-store-links">',f'<div class="cw-final-store-links"><a href="{href}">Flipkart पर 8 GB + 256 GB पैक</a>',1)
    s=replace_once(markup,h1,hero+decision+variant)
    pos=s.find('</main>')
    if pos<0:
        raise ValueError("Missing finalized model body")
    return s[:pos]+rivals+ownership+faq_html+s[pos:]

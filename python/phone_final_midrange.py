"""India buyer guidance for six bilingual routes and four specialised existing pages."""
import re
from html import escape
from urllib.parse import quote_plus, urlsplit

from python.phone_final_flagships import P, _stores_class, transform as standard
from python.phone_final_g45 import grab, highlights, replace_once, section, sourced
from python.phone_final_next import faq

PX="https://store.google.com/in/product/pixel_9a_specs?hl=en-IN"
P10="https://store.google.com/in/product/pixel_10_specs?hl=en-IN"
P10A="https://store.google.com/in/product/pixel_10a_specs?hl=en-IN"
IQ="https://www.iqoo.com/in/products/param/iqoo13"
NEO="https://www.iqoo.com/in/products/param/neo10"
I18="https://www.apple.com/in/iphone-18-pro/specs/"
I17="https://support.apple.com/en-in/125090"
Y11="https://www.vivo.com/in/products/param/y11-5g"
Y21="https://www.vivo.com/in/products/param/y21-5g"
Y31="https://www.vivo.com/in/products/param/y31-5g"
PXD=(P("Does it use a magnetic Pixelsnap charger?","क्या इसमें मैग्नेटिक Pixelsnap है?"),P("Google lists Qi wireless charging, not the Pixel 10’s built-in magnetic Pixelsnap. A compatible charger is separate.","Google Qi वायरलेस चार्जिंग बताता है, Pixel 10 वाला मैग्नेटिक Pixelsnap नहीं। संगत चार्जर अलग है।"))
OIS=(P("Does OIS freeze a moving subject?","क्या OIS चलती चीज़ को साफ़ दिखाने की गारंटी देता है?"),P("No. Optical stabilisation helps with hand shake, not the subject’s own movement.","नहीं। OIS हाथ का हिलना कम करता है, सामने वाली चीज़ की हरकत नहीं।"))

PAIRS={
"google-pixel-9a":dict(code="GTF7P",src=PX,variants="8 GB RAM + 256 GB",
verdict=P("Choose the Pixel 9a for the same Tensor G4 and India storage as the 10a if you can give up its newer cover glass.","10a वाला Tensor G4 और भारत वाला स्टोरेज चाहिए, लेकिन नया स्क्रीन ग्लास ज़रूरी नहीं तो Pixel 9a देखें।"),
facts=[P("6.3-inch OLED, 60–120 Hz; up to 1,800 nits HDR / 2,700 nits peak","6.3 इंच OLED, 60–120 Hz; HDR 1,800 निट्स और पीक 2,700 निट्स तक"),P("5,100 mAh typical; 5,000 mAh minimum","5,100 mAh सामान्य; 5,000 mAh न्यूनतम"),P("48 MP main + 13 MP ultrawide","48 MP मुख्य + 13 MP अल्ट्रावाइड"),P("Google Tensor G4","Google Tensor G4")],
buy=[P("You use wide and ultrawide framing and do not need a long optical zoom lens.","वाइड और अल्ट्रावाइड फोटो लेते हैं और लंबा ऑप्टिकल ज़ूम नहीं चाहिए।"),P("You want seven years of Google updates from first availability plus Qi charging.","पहली उपलब्धता से सात साल के Google अपडेट और Qi चार्जिंग चाहते हैं।")],
skip=[P("You want the 10a’s brighter 2,000-nit HDR claim versus 1,800 nits HDR on the 9a.","9a के 1,800 निट्स HDR की जगह 10a के बताए 2,000 निट्स HDR चाहिए।"),P("You often photograph faraway subjects and could use the Pixel 10’s dedicated 5× telephoto.","दूर की चीज़ें अक्सर शूट करते हैं और Pixel 10 का अलग 5× लेंस काम आएगा।")],
rivals=[("google-pixel-10a","Pixel 10a",P10A,P("Same chipset; compare Gorilla Glass 7i against Gorilla Glass 3 here.","प्रोसेसर वही है; 10a का Gorilla Glass 7i और 9a का Gorilla Glass 3 देखें।")),("google-pixel-10","Pixel 10",P10,P("Compare for a long lens or built-in magnetic Qi2 charging.","लंबा ज़ूम लेंस या मैग्नेटिक Qi2 चार्जिंग चाहिए तो देखें।"))],
faqs=[PXD,(P("Is there a wall adapter in the India box?","क्या बॉक्स में पावर अडैप्टर है?"),P("Google lists a USB-C cable and SIM tool, not a wall adapter.","Google के बॉक्स में USB-C केबल और SIM पिन हैं, पावर अडैप्टर नहीं।")),(P("Does it have a dedicated zoom lens?","क्या अलग ज़ूम लेंस है?"),P("No. Google lists a wide and an ultrawide camera. Compare the Pixel 10 if you need a separate telephoto.","नहीं। Google वाइड और अल्ट्रावाइड बताता है। अलग टेलीफ़ोटो चाहिए तो Pixel 10 देखें।"))]),
"iqoo-13":dict(code=None,src=IQ,variants="12 GB + 256 GB / 16 GB + 512 GB",
verdict=P("Choose it for a sharp 1440p-class screen and real 2× portraits, if 213 g is comfortable for you.","शार्प 1440p-क्लास स्क्रीन और असली 2× पोर्ट्रेट चाहिए, और 213 ग्राम ठीक लगता है, तो देखें।"),
facts=[P("3168 × 1440 AMOLED, up to 144 Hz","3168 × 1440 AMOLED, 144 Hz तक"),P("6,000 mAh typical, up to 120 W wired","6,000 mAh सामान्य, 120 W तक वायर्ड"),P("50 MP main, ultrawide and dedicated 2× telephoto","50 MP मुख्य, अल्ट्रावाइड और अलग 2× टेलीफ़ोटो"),P("Snapdragon 8 Elite","Snapdragon 8 Elite")],
buy=[P("You want finer text than the Neo 10’s 1.5K screen and can carry extra weight.","Neo 10 की 1.5K स्क्रीन से शार्प टेक्स्ट चाहिए और वज़न ठीक है।"),P("You regularly take portraits and want a separate optical camera, not a digital crop.","अक्सर पोर्ट्रेट लेते हैं और डिजिटल क्रॉप की जगह अलग ऑप्टिकल कैमरा चाहते हैं।")],
skip=[P("You need longer native reach than a 2× portrait camera.","2× पोर्ट्रेट कैमरे से लंबा असली ज़ूम चाहिए।"),P("You prefer the Neo 10’s higher stated battery capacity over the sharper panel.","ज़्यादा शार्प स्क्रीन से पहले Neo 10 की बताई बड़ी बैटरी चाहते हैं।")],
rivals=[("iqoo-neo-10","iQOO Neo 10",NEO,P("Compare for its 7,000 mAh typical India battery; there is no dedicated portrait telephoto.","भारत वाला 7,000 mAh सामान्य क्षमता वाला मॉडल देखें; अलग पोर्ट्रेट टेलीफ़ोटो नहीं है।")),("apple-iphone-17-pro","iPhone 17 Pro","https://support.apple.com/en-in/125090",P("Worth comparing if a dedicated 4× lens matters and you can switch to iOS.","अलग 4× लेंस चाहिए और iOS ठीक है तो देखें।"))],
faqs=[(P("Is the 2× camera a separate lens?","क्या 2× के लिए अलग लेंस है?"),P("Yes. iQOO lists a distinct 50 MP 2× telephoto camera.","हाँ। iQOO 50 MP का अलग 2× टेलीफ़ोटो कैमरा बताता है।")),(P("Will all games run at 144 FPS?","क्या हर गेम 144 FPS पर चलेगा?"),P("No. 144 Hz is the display limit. Consider native FPS and frame interpolation separately; game support, settings and heat matter.","नहीं। 144 Hz स्क्रीन की सीमा है। गेम का असली FPS और बीच में जोड़े गए फ्रेम अलग हैं। सेटिंग और गर्मी से FPS बदलता है।")),(P("Which variant has 512 GB storage?","किस वेरिएंट में 512 GB स्टोरेज है?"),P("iQOO India pairs it with 16 GB physical RAM. The 12 GB option has 256 GB.","भारत में 512 GB के साथ 16 GB फिजिकल RAM है। 12 GB वाले में 256 GB है।"))]),
"iqoo-neo-10":dict(code=None,src=NEO,variants="8 GB + 128 GB / 8 GB + 256 GB / 12 GB + 256 GB / 16 GB + 512 GB",
verdict=P("Pick the Neo 10 for gaming and short charging breaks rather than long optical zoom.","गेमिंग और छोटे ब्रेक में चार्जिंग चाहिए तो Neo 10 देखें, लंबे ऑप्टिकल ज़ूम के लिए नहीं।"),
facts=[P("1.5K AMOLED, up to 144 Hz","1.5K AMOLED, 144 Hz तक"),P("7,000 mAh typical / 6,800 mAh rated","7,000 mAh सामान्य / 6,800 mAh रेटेड"),P("50 MP main with OIS + 8 MP ultrawide","50 MP मुख्य OIS के साथ + 8 MP अल्ट्रावाइड"),P("Snapdragon 8s Gen 4","Snapdragon 8s Gen 4")],
buy=[P("You want bypass charging for supported games while plugged in.","चार्जर लगा कर खेलते समय सपोर्ट वाले गेम में बायपास चार्जिंग चाहते हैं।"),P("You keep large games offline and want 256 or 512 GB with the maker’s UFS 4.1 claim.","बड़े गेम फोन में रखते हैं और 256 या 512 GB के साथ कंपनी का बताया UFS 4.1 चाहिए।")],
skip=[P("You want a dedicated optical portrait lens, which the iQOO 13 has.","पोर्ट्रेट के लिए अलग ऑप्टिकल लेंस चाहिए, जैसा iQOO 13 में है।"),P("You want a water-immersion rating rather than protection against water jets in a controlled test.","पानी की धार के लैब टेस्ट से आगे, डुबाने की रेटिंग चाहिए।")],
rivals=[("iqoo-13","iQOO 13",IQ,P("Compare for a sharper screen and separate 2× optical camera.","ज़्यादा शार्प स्क्रीन और अलग 2× ऑप्टिकल कैमरा चाहिए तो देखें।")),("poco-x7-pro","POCO X7 Pro","https://www.flipkart.com/poco-x7-pro-5g-obsidian-black-256-gb/p/itm83a82908d7dbb",P("Compare another 256 GB option if you don’t need the Neo’s charging limit.","Neo जितनी चार्जिंग जरूरी नहीं है तो एक और 256 GB विकल्प देखें।"))],
faqs=[(P("Does the 128 GB version use UFS 4.1?","क्या 128 GB वेरिएंट में UFS 4.1 है?"),P("The maker’s UFS 4.1 footnote covers 256 GB and 512 GB only.","कंपनी का UFS 4.1 नोट सिर्फ़ 256 GB और 512 GB पर लागू है।")),(P("Does 144 Hz mean every game runs at 144 FPS?","क्या 144 Hz का मतलब हर गेम में 144 FPS है?"),P("No. Display refresh and native game frame rate are different. Check the game and supported mode.","नहीं। स्क्रीन रिफ्रेश और गेम का असली फ्रेम रेट अलग हैं। गेम और सपोर्ट वाला मोड देखें।")),OIS]),
}

def transform_pair(markup, model, hindi=False):
    return standard(markup,model,hindi,record=PAIRS[model])

SALES={
"vivo-y11-5g":(Y11,"Start here for basic 5G and a large battery if speed of top-ups and extra physical RAM are not priorities.",
("6.74-inch HD+ LCD, up to 120 Hz","6,500 mAh typical, up to 15 W wired","13 MP rear and 5 MP front","Dimensity 6300"),
("You mainly make calls, message and browse, and 4 GB physical RAM fits that use.","You charge overnight and don’t depend on quick top-ups."),
("You want more RAM for switching among several large apps.","You often have only a short break to charge; compare the Y21’s higher wired charging limit."),
"4 GB + 64 GB / 4 GB + 128 GB",(("vivo-y21-5g","vivo Y21 5G","44 W wired charging and higher RAM tiers",Y21),("vivo-y31-5g","vivo Y31 5G","44 W charging and a stronger laboratory ingress rating",Y31))),
"vivo-y21-5g":(Y21,"Choose the Y21 over the Y11 if faster top-ups or more physical RAM matter more than extra storage.",
("6.74-inch HD+ LCD, up to 120 Hz","6,500 mAh typical, up to 44 W wired","50 MP rear and 5 MP front","Dimensity 6300"),
("You top up before commuting and want a higher charging limit than the Y11.","You want 6 GB or 8 GB of physical RAM to switch among more apps."),
("You need an immersion rating rather than the Y21’s water-jet lab rating.","You want more than 128 GB built in, not a larger RAM tier."),
"4 GB / 6 GB / 8 GB RAM, each with 128 GB storage",(("vivo-y11-5g","vivo Y11 5G","a simpler 4 GB option with 15 W for Y11 if faster top-ups are not important",Y11),("vivo-y31-5g","vivo Y31 5G","IP68/IP69 and an 8 MP front camera versus 5 MP on the Y21, with a different chipset",Y31))),
"vivo-y31-5g":(Y31,"Consider the Y31 when you want the stronger ingress rating in this vivo trio, not because it is a gaming upgrade.",
("6.68-inch HD+ LCD, up to 120 Hz","6,500 mAh typical, up to 44 W wired","50 MP main and 8 MP front","Snapdragon 4 Gen 2"),
("You want a phone with both immersion and high-pressure water-jet test ratings.","You want to top up using the bundled India charger without picking a Pro model."),
("You want a sharper Full HD display for small text.","You need 8 GB of physical RAM. The 8 GB + 128 GB option is not listed for the Y31; compare the Y21."),
"4 GB + 128 GB / 6 GB + 128 GB",(("vivo-y21-5g","vivo Y21 5G","IP65 for the Y21, with an 8 GB RAM option if the stronger ingress rating is not essential",Y21),("vivo-y11-5g","vivo Y11 5G","a basic 4 GB option if you rarely need quick top-ups",Y11))),
}

def _open(markup,h1,src,verdict,values,identity):
    return ('<section class="cw-final-section cw-final-overview">'+h1+
            f'<p class="cw-final-identity"><strong>{identity}</strong> · {sourced("Original source",src)}</p>'
            f'<p><strong>Verdict:</strong> {verdict}</p>'+
            highlights(list(zip(("Display","Battery","Cameras","Processor"),values)))+"</section>")


def _decision(buy,skip):
    return ('<section class="cw-final-section cw-decision-lens" id="buyer-verdict">'
      '<h2>Who should buy it, and who should skip it?</h2><div class="cw-final-decisions">'+
      ''.join(f'<article><h3>{label}</h3><ul>'+''.join(f'<li>{x}</li>' for x in rows)+'</ul></article>'
              for label,rows in (("Buy it if",buy),("Skip it if",skip)))+'</div></section>')


def _two_stores(markup, name):
    links=[]
    for merchant in ("Amazon","Flipkart"):
        domain=merchant.lower()+(".in" if merchant=="Amazon" else ".com")
        anchor=next((m.group() for m in re.finditer(r'<a\b[^>]*href="([^"]+)"[^>]*>[^<]+</a>',markup)
                     if urlsplit(m[1]).hostname in {domain,"www."+domain}),None)
        if not anchor:
            url="https://www."+domain+("/s?k=" if merchant=="Amazon" else "/search?q=")+quote_plus(name)
            anchor=f'<a href="{url}">Search {merchant}</a>'
        links.append(anchor)
    return ('<section id="buyer-retailers" class="cw-final-section"><h2>Check exact variants at stores</h2>'
            '<div class="cw-final-store-links">'+''.join(links)+'</div></section>')


def sales(markup,model):
    src,verdict,values,buy,skip,variants,alternatives=SALES[model]
    h1=grab(r'<h1\b[^>]*>.*?</h1>',markup)
    heading=re.sub(r'<[^>]+>','',h1)
    hero=_open(markup,h1,src,verdict,values,"India 5G model")
    decision=_decision(buy,skip)
    existing=section(markup,"buyer-verdict")
    if not existing: raise ValueError("Sales decision block missing")
    s=replace_once(markup,existing,"")
    figure=grab(r'<figure>\s*<img[^>]+src="/assets/new-mobile-art/'+re.escape(model)+r'\.svg"[^>]*>\s*<figcaption>Illustration · not a photo of this model</figcaption>\s*</figure>',s)
    if not figure: raise ValueError(f"Expected precisely the reviewed illustration for {model}")
    s=replace_once(s,figure,"")
    s=replace_once(s,h1,hero+decision)
    commerce='<section class="cw-top5-buy" id="india-store-checks">'
    var=f'<section class="cw-final-section" id="buyer-variants"><h2>Choose an India variant</h2><p>{variants} · {sourced("Original source",src)}.</p></section>'
    s=replace_once(s,commerce,var+_two_stores(markup,heading)+commerce)
    q='<section class="cw-top5-faq" id="india-buyer-questions">'
    rivals='<section id="buyer-comparison" class="cw-final-section"><h2>Compare two alternatives</h2><ul>'+''.join(
        f'<li>{sourced(name,"/phones/india-sales-coverage-2026/"+slug+"/")}: {text}. {sourced("Specifications",ref)}.</li>'
        for slug,name,text,ref in alternatives)+'</ul></section>'
    old_questions=section(s,"india-buyer-questions")
    card=re.findall(r"<details\b[^>]*>.*?</details>",old_questions,re.S)
    choices={
      "vivo-y11-5g":(0,1,3,4,5,7),
      "vivo-y21-5g":(0,1,3,4,5,6),
      "vivo-y31-5g":(0,2,3,5,7),
    }[model]
    assert len(card)==(9 if model=="vivo-y21-5g" else 8)
    entries=''.join(card[i] for i in choices)
    if model=="vivo-y21-5g":
        entries=replace_once(entries,"vivo lists a charger in the India box","vivo lists a charger in the box for the India model")
        entries=replace_once(entries,"On the documented 128 GB India packs, the second SIM and microSD share one slot.",
                             "The India specification lists microSD support up to 2 TB, but the memory card and second nano-SIM share a slot.")
    if model=="vivo-y31-5g":
        entries+=faq("Can I use two SIM cards and microSD at once?",
          "No. Choose the second nano-SIM or a memory card; they share the same tray position. "+sourced("Original source",src)+".")
    new_questions=q+"<h2>Questions before you buy</h2>"+entries+'</section>' 
    return replace_once(s,old_questions,rivals+new_questions)


def iphone18(markup):
    h1=grab(r'<h1\b[^>]*>.*?</h1>',markup)
    hero=_open(markup,h1,I18,"Choose this Pro for manual aperture control and a 6.3-inch screen. The older 17 Pro already offers a dedicated 4× camera.",
      ("6.3-inch OLED, up to 120 Hz","Up to 34 hours local video in Apple India testing",
       "48 MP main with four aperture settings; dedicated 4× telephoto","Apple A20 Pro"),"A3714 · India 5G model")
    choices=_decision(("You manually control depth of field or light for photos and would use the variable aperture.",
                       "You keep large video projects on the phone and want the smaller Pro with a 2 TB option."),
                      ("Your main reason to upgrade is a dedicated 4× lens; the 17 Pro already has one.",
                       "You want the larger viewfinder and longer Apple-rated runtime of the 18 Pro Max."))
    box=grab(r'<details class="cw-phone-box" id="box-and-protection">.*?</details>',markup)
    s=replace_once(markup,box,"")
    stores=_two_stores(markup,"Apple iPhone 18 Pro 5G")
    # Move the exact OEM actions, not the dated manufacturer price.
    old_ctas=grab(r'<a class="cta" href="https://www\.apple\.com/in/shop/buy-iphone/iphone-18-pro/.*?</a>\s*<a class="cta" href="https://www\.apple\.com/in/iphone-18-pro/".*?</a>',s)
    s=replace_once(s,old_ctas,"")
    s=replace_once(s,h1,hero+choices)
    s=replace_once(s,'<div class="price">',stores+f'<div class="cw-final-store-links">{old_ctas}</div><div class="price">')
    # Retain the original documented comparison and sources, but put it after technical specs.
    cmp=section(s,"buyer-comparison")
    s=replace_once(s,cmp,"")
    second=(f'<li><strong>{sourced("iPhone 17 Pro Max","/phones/apple-iphone-17-pro-max/")}</strong>: '
            f'Compare it for a 6.9-inch viewfinder and up to 37 hours of local video in Apple India testing. '
            f'{sourced("Original source","https://support.apple.com/en-in/125091")}.</li>')
    cmp=replace_once(cmp,"</ul>",second+"</ul>")
    faq_old=section(s,"buyer-faq")
    extra=faq("Does Apple include a wall charger?",
              "No. The box lists a USB-C charge cable; the adapter is sold separately. "+sourced("Original source",I18)+".")
    extra+=faq("Is 60 W the phone’s stated charging draw?",
               "No. Apple specifies a compatible 60 W-capable adapter or higher for its fast-charge test; this is not a peak phone-input specification. "+sourced("Original source",I18)+".")
    s=replace_once(s,faq_old,faq_old.removesuffix("</section>")+extra+"</section>")

    old_ending=grab(r'<section><h2>Who should choose the iPhone 18 Pro\?</h2>.*?</section>',s)
    if old_ending:
        s=replace_once(s,old_ending,"")
    return replace_once(s,'<section id="buyer-faq">',cmp+
       '<section class="cw-final-section"><h2>Box contents and protection</h2>'+box+'</section><section id="buyer-faq">')

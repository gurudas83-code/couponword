"""Local candidate transforms for audited India budget models."""
import re

from python.phone_final_g45 import grab, highlights, replace_once, section, sourced
from python.phone_final_next import faq

M35="https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m35-5g-gray-128gb-sm-m356bzabins/"
Z10X="https://www.iqoo.com/in/products/param/z10x"
CMF="https://in.nothing.tech/products/cmf-phone-1"


def wrap(markup, *, price_id, identity, source, verdict, facts, buy, skip, store_searches, variants_edit=lambda m:m, extra_faq="", box_fallback=""):
    hero=grab(r'<div class="audit-phone-name-row audit-phone-name-detail">.*?</figure></div>',markup)
    if hero.count('<img ')!=1 or '/assets/phone-illustrations/india-budget-audit-3d.webp' not in hero:
        raise ValueError("Protected phone photo")
    h1=grab(r'<h1\b[^>]*>.*?</h1>',hero)
    earlier=section(markup,"buyer-verdict")
    head=f'<section class="cw-final-section cw-final-overview" id="standout">{h1}<p class="cw-final-identity"><strong>{identity}</strong> · {sourced("India source",source)}</p><p><strong>Verdict:</strong> {verdict}</p>{highlights(facts)}</section>'
    use=f'<section class="cw-final-section review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2><div class="cw-final-decisions"><article><h3>Buy it if</h3><ul><li><strong>Useful for:</strong> {buy[0]}</li><li>{buy[1]}</li></ul></article><article><h3>Skip it if</h3><ul><li>{skip[0]}</li><li>{skip[1]}</li></ul></article></div></section>'
    s=replace_once(replace_once(markup,hero,head+use),earlier,"")
    if s.count('id="standout"')!=1:
        raise ValueError("Standout anchor has changed")
    s=re.sub(r'<p class="muted">Illustration · not a photo of this model</p>',"",s)
    old=section(s,price_id)
    p=variants_edit(old)
    p=re.sub(r'<td>(<a [^>]*>[^<]*</a>)</td>',r'<td><div class="cw-final-store-links">\1</div></td>',p)
    j=p.index("</h2>")+5
    if store_searches:
        p=p[:j]+'<div class="cw-final-store-links">'+''.join(sourced("Search on "+name,u) for name,u in store_searches)+"</div>"+p[j:]
    s=replace_once(s,old,p)
    sp=grab(r'<section id="specs">.*?</section>(?=\s*<section id="buyer-comparison">)',s)
    oldqa=grab(r'<div id="buyer-faqs">.*?</div>',sp)
    newqa=oldqa[:-6]+extra_faq+"</div>"
    bybox=re.search(r'<details[^>]* id="box-and-protection"[^>]*>.*?</details>',sp,re.S)
    bx=bybox.group() if bybox else box_fallback
    filtered=replace_once(sp,oldqa,"").replace("Full India evidence and specifications","Full India specifications by category")
    brief=re.search(r'<table id="price-first-specs">.*?</table>',filtered,re.S)
    if brief and ('id="india-phone-evidence-audit"' in filtered):
        retained=''.join(f'<span id="{name}"></span>' for name in re.findall(r' id="([^"]+)"',brief.group()) if name not in {"price-first-specs","box-and-protection"})
        if not bx:
            old_box=re.search(r'<tr id="box-and-protection"[^>]*>.*?<td>(.*?)</td></tr>',brief.group(),re.S)
            if old_box:
                bx='<p id="box-and-protection">'+old_box.group(1)+"</p>"
        filtered=replace_once(filtered,brief.group(),'<div id="price-first-specs">'+retained+'</div>')
    if bybox:
        filtered=replace_once(filtered,bx,"")
    s=replace_once(s,sp,filtered)
    oldc=section(s,"buyer-comparison")
    s=replace_once(s,oldc,oldc+'<section class="cw-final-section review-box"><h2>Box contents, updates and buyer FAQs</h2>'+bx+newqa+'</section>')
    # A few exact retailer destinations occur only in the old compact spec table.
    # Keep them as variant source links rather than dropping them with the repeated prose.
    existing = dict.fromkeys(re.findall(r'<a\b[^>]* href="(https://[^"]+)"[^>]*>', markup))
    missing = [u for u in existing if ("flipkart.com/" in u or "amazon.in/" in u or "croma.com/" in u) and f'href="{u}"' not in s]
    if missing:
        sec=section(s,price_id)
        i=sec.index("</h2>")+5
        extra='<div class="cw-final-store-links">'+''.join(f'<a href="{u}">Review the saved retailer listing</a>' for u in missing)+"</div>"
        s=replace_once(s,sec,sec[:i]+extra+sec[i:])
    return s



def move_controls(markup, pattern):
    match=re.search(pattern,markup,re.S)
    if not match:
        raise ValueError("Store controls have changed")
    block=match.group().replace('class="u15-actions"', 'class="u15-actions cw-final-store-links"').replace('<p>', '<p class="cw-final-store-links">', 1)
    remaining=markup[:match.start()]+markup[match.end():]
    i=remaining.index("</h2>")+5
    return remaining[:i]+block+remaining[i:]


def m35(s):
    return wrap(s,price_id="india-price-availability",identity="India · 5G · reviewed 6/128 SM-M356BZABINS",source=M35,
        verdict="Choose it for a large battery and a sharp AMOLED screen if you don’t mind carrying a heavier phone and sourcing a wall charger.",
        facts=[("Display","6.6-inch Full HD+ Super AMOLED, 120 Hz"),("Battery","6,000 mAh typical"),("Camera","50 MP main with OIS · 13 MP front"),("Processor","Samsung Exynos 1380")],
        buy=("You watch a lot of video and value a Full HD+ AMOLED screen.", "You want a published security policy and can use your existing compatible charger; the 25 W wall adapter is sold separately."),
        skip=("You want the lighter M36 for extended one-handed use.", "You need two SIMs active and a microSD card together; the tray is shared."),
        store_searches=(("Amazon","https://www.amazon.in/s?k=Samsung+Galaxy+M35+5G+SM-M356B"),))


def cmf1(s):
    return wrap(s,price_id="india-price-availability",identity="CMF Phone 1 · India 5G",source=CMF,
        verdict="It’s a good fit for an AMOLED screen and an interchangeable back, but that cover does not make the battery replaceable.",
        facts=[("Display","6.67-inch Full HD+ 120 Hz AMOLED"),("Battery","5,000 mAh"),("Camera","50 MP main · 16 MP front"),("Processor","MediaTek Dimensity 7300")],
        buy=("You want a phone whose back cover you can swap rather than a case that hides it. That does not give it a removable battery.", "You want an AMOLED display and can choose between two RAM tiers with the same 128 GB storage."),
        skip=("You need a new major OS upgrade beyond the announced end of major support.", "You want main-camera OIS; compare the POCO M7 Pro instead."),
        store_searches=(("Amazon","https://www.amazon.in/s?k=CMF+Phone+1+5G"),("Flipkart","https://www.flipkart.com/search?q=CMF+Phone+1+5G")))


def z10x(s):
    def prices(x):
        x=re.sub(r'(<p><strong>Flipkart:</strong>.*?</p>)\s*(<div class="z10x-actions">.*?</div>)',r'\2\1',x,flags=re.S)
        return x.replace('class="z10x-actions"', 'class="z10x-actions cw-final-store-links"').replace("Recorded price and listing","Store links and dated India prices")
    return wrap(s,price_id="prices",identity="iQOO Z10x · India 5G",source=Z10X,
        verdict="Consider it for 256 GB and faster charging than the Z10 Lite. Check the 8 GB variants side by side so you’re comparing storage, not RAM.",
        facts=[("Display","6.72-inch Full HD+ LCD, up to 120 Hz"),("Battery","6,500 mAh typical"),("Cameras","50 MP main · 8 MP front"),("Processor","MediaTek Dimensity 7300")],
        buy=("You often top up in short breaks and want a higher charging limit than the Z10 Lite.", "You want more room for offline video or rear 4K recording without counting virtual RAM."),
        skip=("You want a lighter handset for frequent one-handed use; compare the Z9x.", "You prefer an AMOLED panel to the Z10x’s LCD."),
        store_searches=(("Amazon","https://www.amazon.in/s?k=iQOO+Z10x+5G+India"),),variants_edit=prices,
        extra_faq=faq("Does the phone come with a compatible adapter?",f'Yes. {sourced("iQOO India", "https://www.iqoo.com/in/products/z10x")} lists its FlashCharge adapter and up to 44 W wired charging.') + faq("What 5G bands does the India model list?",f'{sourced("iQOO India", Z10X)} lists SA n1/n3/n5/n8/n28B/n40/n77/n78 and NSA n1/n3/n40/n77/n78. Coverage depends on your operator and location.'),
        box_fallback='<p id="box-and-protection">iQOO lists a FlashCharge adapter for its India pack. Confirm the exact retailer bundle.</p>')


TRANSFORMS={"iqoo-z10x-5g":z10x,"cmf-phone-1":cmf1,"samsung-galaxy-m35-5g":m35}


def z9x(s):
    url="https://www.iqoo.com/in/products/param/z9x_5g"
    def prices(x):
        return re.sub(r'(<p>[^<]*<strong>.*?</p>)\s*(<div class="z9x-actions">.*?</div>)',r'\2\1',x, flags=re.S)
    return wrap(s,price_id="india-price-availability",identity="iQOO Z9x · India 5G",source=url,
        verdict="Consider it for stereo speakers, a relatively slim chassis and an included fast charger. Check whether the listing is new or refurbished first.",
        facts=[("Display","6.72-inch Full HD+ LCD, up to 120 Hz"),("Battery","6,000 mAh typical; 5,870 mAh minimum"),("Cameras","50 MP main · 8 MP front"),("Processor","Snapdragon 6 Gen 1"),("Protection","IP64: dust and splashes, not immersion")],
        buy=("You want a full-resolution LCD and stereo audio without going to the heavier Z10x.", "You want the supplied vivo standard charger supporting up to 44 W on the manufacturer’s new India pack."),
        skip=("All three India RAM options come with 128 GB internal storage. Look at the Z10x 256 GB if you need more built in.", "You want a new unit but the store page describes the pack as refurbished."),
        store_searches=(("Amazon","https://www.amazon.in/s?k=iQOO+Z9x+5G+India"),),variants_edit=lambda a:prices(a).replace("All three India RAM options", "All three India RAM options"),
        box_fallback='<p id="box-and-protection">All three India RAM options come with 128 GB internal storage. iQOO lists a vivo standard charger supporting up to 44 W in its new India pack, not a checked pack from a specific seller.</p>')


def redmi_c(s):
    url="https://www.mi.com/in/product/redmi-15c-5g/specs/"
    return wrap(s,price_id="india-price-availability",identity="Redmi 15C · India 5G",source=url,
        verdict="Pick the 15C if you value a large screen and a supplied 33 W adapter but don’t need the sharper display of the Redmi 15 5G.",
        facts=[("Display","6.9-inch HD+ LCD, up to 120 Hz"),("Battery","6,000 mAh typical"),("Cameras","50 MP main · 8 MP front"),("Processor","MediaTek Dimensity 6300"),("Protection","IP64: dust and splashes, not immersion")],
        buy=("You mostly use calls, messaging and large on-screen controls.", "You want a matching charging adapter in the original India pack."),
        skip=("You read a lot of fine text and want the Redmi 15’s Full HD+ panel.", "You expect a 120 Hz screen to produce 120 fps in games; display refresh does not promise that."),
        store_searches=(("Amazon","https://www.amazon.in/s?k=Redmi+15C+5G+India"),),
        variants_edit=lambda p:p.replace("</h2>",'</h2><div class="cw-final-store-links"><a href="https://1.www.flipkart.com/redmi-15c-5g-dusk-purple-128-gb/p/itmc1345bb45eef3?ov_redirect=true">Open the Flipkart variant selector</a></div>',1))


def redmi15(s):
    url="https://www.mi.com/in/product/redmi-15-5g/specs/"
    return wrap(s,price_id="india-price-availability",identity="Redmi 15 · India 5G",source=url,
        box_fallback='<p id="box-and-protection">Xiaomi India lists a 33 W in-box charger. Confirm any other accessories in the exact seller pack.</p>',
        verdict="Consider this over the 15C if the larger battery and sharper display matter more than the extra weight.",
        facts=[("Display","6.9-inch Full HD+ LCD, up to 144 Hz in supported apps"),("Battery","7,000 mAh typical"),("Cameras","50 MP main · 8 MP front"),("Processor","Snapdragon 6s Gen 3")],
        buy=("You want large controls without giving up Full HD+ text clarity.", "You want to charge compatible accessories from the phone. Xiaomi’s 18 W refers to reverse charging; its 33 W in-box charger charges the handset."),
        skip=("You need a smaller, lighter phone for extended one-handed use.", "You want the 144 Hz mode in every app; Xiaomi limits it to supported apps."),
        store_searches=(),variants_edit=lambda p:move_controls(p,r'<p><a href="[^"]+">Open the Flipkart variant selector</a>.*?</p>'))


def m36(s):
    url="https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m36-5g-velvet-black-128gb-sm-m366bzkdins/"
    return wrap(s,price_id="india-price-availability",identity="India · 5G · reviewed Velvet Black 8/128 SM-M366BZKDINS",source=url,
        verdict="Choose it over the M35 if you want a thinner, lighter Galaxy with a stabilized main camera and can live with the smaller battery.",
        facts=[("Display","6.7-inch Full HD+ Super AMOLED, 120 Hz"),("Battery","5,000 mAh typical"),("Cameras","50 MP main with OIS · 13 MP front"),("Processor","Samsung Exynos 1380")],
        buy=("You want the Galaxy M35’s type of AMOLED display in a lighter phone.", "You want OIS on the main camera for hand movement in low light."),
        skip=("You prefer the M35’s greater listed battery capacity.", "You want a charger included: Samsung India says the 25 W wall adapter is sold separately."),
        store_searches=())


def pova(s):
    url="https://www.tecno.in/products/mobile/pova-curve-5g/"
    return wrap(s,price_id="india-price-availability",identity="Tecno Pova Curve · India 5G",source=url,
        verdict="Choose it for a curved AMOLED display and faster wired charging if you’re happy to verify the exact seller pack before ordering.",
        facts=[("Display","6.78-inch curved AMOLED, up to 144 Hz"),("Battery","5,500 mAh"),("Cameras","64 MP main · 13 MP front"),("Processor","MediaTek Dimensity 7300 Ultimate")],
        buy=("You prefer a curved AMOLED screen for swiping and video.", "You want the harder-to-match 8/256 GB variant and have checked the exact seller listing."),
        skip=("You prefer a flat screen or are buying a glass protector without checking its fit.", "You need a confirmed adapter on every variant. Charger not confirmed for Neon Cyan 6/128 GB in the reviewed listing."),
        store_searches=())


def a16(s):
    url="https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a16-5g-light-green-128gb-sm-a166plgbins/"
    return wrap(s,price_id="india-price-availability",identity="India · 5G · reviewed Light Green 6/128 SM-A166PLGBINS",source=url,
        verdict="A buyer fit for a sharp AMOLED display and Samsung’s long update commitment, without expecting a stabilized main camera or a charger in the box.",
        facts=[("Display","6.7-inch Full HD+ Super AMOLED, up to 90 Hz"),("Battery","5,000 mAh typical"),("Cameras","50 MP main · 13 MP front"),("Processor","MediaTek Dimensity 6300")],
        buy=("You want a Full HD+ AMOLED panel for small text rather than the A06’s HD+ LCD.", "You want to keep the phone for several years and value a clear manufacturer promise."),
        skip=("You want main-camera OIS for dim scenes or hand shake.", "You want a matching wall adapter included: Samsung India says the 25 W wall charger is sold separately."),
        store_searches=(("Amazon","https://www.amazon.in/s?k=Samsung+Galaxy+A16+5G+SM-A166P"),))


def note40x(s):
    url="https://infinixmobiles.in/pages/note-40x-5g-specs"
    return wrap(s,price_id="india-price-availability",identity="India model X6838 · 5G",source=url,
        verdict="Choose it if you want 256 GB for downloads and prefer a flat Full HD+ LCD, but don’t expect quick top-ups from an 18 W phone.",
        facts=[("Display","6.78-inch Full HD+ IPS LCD, up to 120 Hz"),("Battery","5,000 mAh"),("Cameras","108 MP main · 8 MP front"),("Processor","MediaTek Dimensity 6300")],
        buy=("You want 256 GB of storage before adding a card.", "You prefer a flat Full HD+ panel for reading, even without AMOLED."),
        skip=("You need quick plug-in top-ups; this India model takes up to 18 W USB-C. The Starlit Black 8/256 GB pack is not confirmed for accessories.", "You are shopping specifically for the Note 40’s wireless charging; Note 40X is a different phone."),
        store_searches=(),variants_edit=lambda p:move_controls(p,r'<div class="u15-actions">.*?</div>'))


TRANSFORMS.update({"iqoo-z9x-5g":z9x,"redmi-15c-5g":redmi_c,"redmi-15-5g":redmi15,"samsung-galaxy-m36-5g":m36,"tecno-pova-curve-5g":pova,"samsung-galaxy-a16-5g":a16,"infinix-note-40x-5g":note40x})

"""Stage the six remaining batch overviews. Not production or a DONE claim."""
import re
from python.phone_final_g45 import grab, highlights, replace_once, section, sourced

DATA = {
 'boltt-ace-5g': (
  'India · 5G · reviewed Midnight Black 6 GB / 128 GB model BGMP5G01',
  'https://www.flipkart.com/boltt-ace-5g-midnight-black-128-gb/p/itmc7395bddbb3a4',
  'A large 5G phone if you like bigger on-screen controls and want a stated update plan; check the weight and charging details before you buy.',
  [('Display','6.79-inch HD+ LCD, up to 120 Hz'),('Battery','6,000 mAh'),('Cameras','64 MP main · 8 MP front'),('Processor','UNISOC T8200')],
  ('You like more room for large text and on-screen buttons.',
   'You want a published commitment of three Android upgrades and four years of security updates, counted under Boltt’s policy.'),
  ('You want a light phone for long one-handed use; the India listing puts this one at about 233 g.',
   'You need a confirmed fast-charge wattage, NFC or a model-specific IP rating. Check those before buying.')),
 'realme-14x-5g': (
  'India model RMX3940 · 5G',
  'https://www.realme.com/in/realme-14x-5g/specs',
  'Pick it for the included fast charger and better-documented water resistance, not for fine text on its HD+ screen.',
  [('Display','6.67-inch HD+ LCD, up to 120 Hz'),('Battery','6,000 mAh typical'),('Cameras','50 MP main · 8 MP front'),('Processor','MediaTek Dimensity 6300'),('Protection','IP68 and IP69 under separate lab tests')],
  ('You want a USB-C fast charger and case in the manufacturer-listed India pack.',
   'You spend time around dust or wet work surfaces and want better documented lab protection, without assuming the phone is waterproof.'),
  ('You read fine text often and would rather have a Full HD+ display.',
   'You need two SIMs and a memory card at the same time; they share the second slot.')),
 'infinix-note-50x-5g': (
  'India model X6857B · 5G',
  'https://infinixmobiles.in/pages/note-50x-5g-specs',
  'Choose it for rear 4K video and a 128 GB base configuration; compare other phones if screen sharpness or a separate memory-card slot matters.',
  [('Display','6.67-inch HD+ IPS LCD, up to 120 Hz'),('Battery','5,500 mAh typical'),('Cameras','50 MP main · 8 MP front'),('Processor','MediaTek Dimensity 7300 Ultimate'),('Protection','IP64: dust and splashes, not immersion')],
  ('You want rear 4K video for short clips and do not need 4K on the front camera.',
   'You want to switch between everyday apps on the Dimensity 7300 Ultimate without paying for more than 128 GB of storage.'),
  ('You want sharper small text or an AMOLED panel.',
   'You use two SIMs and a memory card together; adding the card takes the second SIM position.')),
 'iqoo-z10-lite-5g': (
  'India · 5G',
  'https://www.iqoo.com/in/products/param/z10-lite',
  'Choose the Lite for a big battery and a supplied basic charger; choose the Z10x if you routinely top up in short breaks.',
  [('Display','6.74-inch HD+ LCD, up to 90 Hz'),('Battery','6,000 mAh typical'),('Cameras','50 MP main + 2 MP bokeh · 5 MP front'),('Processor','MediaTek Dimensity 6300'),('Protection','IP64: dust and splashes, not immersion')],
  ('You plug in overnight and do not need a high-wattage charger during the day.',
   'You want to choose 128 GB or 256 GB now and still have room to add a microSD card later.'),
  ('You need quick top-ups; compare the Z10x with its higher wired charging limit.',
   'You want a Full HD+ panel for small text rather than the Lite’s HD+ screen.')),
 'mivi-one-5g': (
  'India · 5G · reviewed Green 4 GB / 128 GB model MVNOE0428GN',
  'https://www.flipkart.com/mivi-one-5g/p/itm596121720eed0',
  'Consider it if you want 128 GB at the base RAM option, stock Android 16 and a USB-PD charger in the box.',
  [('Display','6.75-inch HD+ LCD, up to 120 Hz'),('Battery','6,000 mAh'),('Cameras','50 MP main with auxiliary sensor · 8 MP front'),('Processor','Snapdragon 4 Gen 2')],
  ('You want 128 GB of UFS 2.2 storage without paying for the higher RAM option.',
   'You prefer stock Android 16 and a manufacturer-stated path through two more Android versions.'),
  ('You need two SIMs and a microSD card at the same time; one slot is shared.',
   'You want quicker top-ups than the included 18 W USB-PD setup can provide.')),
 'moto-g37-power': (
  'India · 5G · Pantone Capri 4 GB / 128 GB: PBCB0001IN / PBCB0005IN',
  'https://www.flipkart.com/motorola-g37-power-pantone-capri-128-gb/p/itm30e95f8678f47',
  'Pick the Power if you spend a long day away from a socket and do not mind extra weight.',
  [('Display','6.7-inch HD+ LCD, up to 120 Hz'),('Battery','7,000 mAh typical'),('Cameras','50 MP main · 8 MP front'),('Processor','MediaTek Dimensity 6400'),('Protection','IP64: dust and splashes, not immersion')],
  ('You are often away from a charger and are happy to carry a larger battery.',
   'You want stereo speakers for video and a wired headphone jack when you need privacy.'),
  ('You prefer a lighter phone or a Full HD+ display for reading.',
   'You need a commitment to Android upgrades beyond the announced Android 17 upgrade.')),
}

def apply(markup, slug):
    model,url,verdict,details,buy,skip = DATA[slug]
    title_match = re.search(r'<h1\b[^>]*>.*?</h1>',markup,re.S)
    if not title_match:
        raise ValueError('Missing one model heading')
    a = markup.rfind('<section',0,title_match.start())
    b = markup.index('</section>',title_match.end())+len('</section>')
    if a<0 or 'aria-labelledby' not in markup[a:title_match.start()]:
        raise ValueError('Unexpected model hero structure')
    original=markup[a:b]
    if '<img ' in original and (original.count('<img ')!=1 or '/assets/phone-illustrations/india-budget-audit-3d.webp' not in original):
        raise ValueError('Do not replace a genuine photo')
    label='Exact India listing' if slug in {'boltt-ace-5g','mivi-one-5g','moto-g37-power'} else 'Manufacturer India page'
    overview=f'<section class="cw-final-section cw-final-overview">{title_match.group()}<p class="cw-final-identity"><strong>{model}</strong> · {sourced(label,url)}</p><p><strong>Verdict:</strong> {verdict}</p>{highlights(details)}</section>'
    previous=section(markup,'buyer-verdict')
    old_note=previous[previous.index('</ul></article>',previous.index('</ul></article>')+1)+len('</ul></article>'):]
    # Keep model-specific warnings beneath the two decision cards.
    notes=''.join(re.findall(r'<p\b[^>]*>.*?</p>',old_note,re.S))
    verdict_html=f'''<section class="review-box cw-final-section" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="cw-final-decisions"><article><h3>Buy it if</h3><ul><li><strong>Useful for:</strong> {buy[0]}</li><li>{buy[1]}</li></ul></article>
<article><h3>Skip it if</h3><ul><li>{skip[0]}</li><li>{skip[1]}</li></ul></article></div>{notes}</section>'''
    markup=markup[:a]+overview+verdict_html+markup[b:]
    markup=replace_once(markup,previous,'')
    if '<img ' in original:
        markup=re.sub(r'<p\b[^>]*>[^<]*(?:not a photo of this model|NOT an actual model photo)[^<]*</p>', '', markup, flags=re.I)
    return markup

NOW={
 'realme-14x-5g':'https://www.realme.com/in/realme-14x-5g/specs',
 'infinix-note-50x-5g':'https://infinixmobiles.in/pages/note-50x-5g-specs',
 'iqoo-z10-lite-5g':'https://www.iqoo.com/in/products/param/z10-lite',
 'mivi-one-5g':'https://www.mivi.in/mivi-one',
 'moto-g37-power':'https://www.motorola.in/smartphones-moto-g37-power/p'}
EXACT={
 'realme-14x-5g':'https://www.flipkart.com/realme-14x-5g-crystal-black-128-gb/p/itmb45ae2fd70ae9',
 'infinix-note-50x-5g':'https://www.flipkart.com/infinix-note-50x-5g-45w-charger-box-ai-sunset-spice-pink-128-gb/p/itm012aed121baec',
 'iqoo-z10-lite-5g':'https://www.iqoo.com/in/product/productDetails?id=65',
 'mivi-one-5g':'https://www.flipkart.com/mivi-one-5g/p/itm596121720eed0',
 'moto-g37-power':'https://www.flipkart.com/motorola-g37-power-pantone-capri-128-gb/p/itm30e95f8678f47'}
BUD='/phones/under-15000/'
RIVALS={
 'realme-14x-5g': [(BUD+'realme-p1-5g/','realme P1 5G','A sharper AMOLED screen if you read fine text often.',BUD+'realme-p1-5g/#india-price-availability','https://www.realme.com/in/realme-p1-5g/specs'),(BUD+'moto-g45-5g/','Moto G45 5G','A smaller screen and a wired headphone jack if grip and audio matter more.',BUD+'moto-g45-5g/#india-price-availability','https://en-in.support.motorola.com/app/answers/detail/a_id/187379')],
 'infinix-note-50x-5g':[(BUD+'oppo-a6x-5g/','OPPO A6x 5G','Compare this if you want a larger battery and can give up rear 4K.',BUD+'oppo-a6x-5g/#prices','https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/'),(BUD+'moto-g45-5g/','Moto G45 5G','A wired headset jack and stereo speakers if audio matters more.',BUD+'moto-g45-5g/#india-price-availability','https://en-in.support.motorola.com/app/answers/detail/a_id/187379')],
 'iqoo-z10-lite-5g':[(BUD+'iqoo-z10x-5g/','iQOO Z10x 5G','Compare it if you need shorter top-up breaks; iQOO lists up to 44 W.', 'https://shop.iqoo.com/in/product/2062','https://www.iqoo.com/in/products/param/z10x'),('/phones/oneplus-n6-lite/','OnePlus N6 Lite','Its 7,000 mAh battery is larger, but this India model is 4G-only and has 64 GB storage.','/phones/oneplus-n6-lite/#buyer-retailers','https://www.oneplus.in/n6-lite/specs')],
 'mivi-one-5g':[(BUD+'boltt-ace-5g/','Boltt ACE 5G','Compare its published longer security policy rather than assuming faster charging.',BUD+'boltt-ace-5g/#prices','https://boltt.com/products/ace-5g'),(BUD+'ai-plus-nova-2-5g/','Ai+ Nova 2 5G','It has a lower-storage 64 GB option if you don’t need the Mivi’s 128 GB base storage.',BUD+'ai-plus-nova-2-5g/#india-price-availability','https://aiplusstore.com/products/ai-nova-2-5g')],
 'moto-g37-power':[(BUD+'redmi-15-5g/','Redmi 15 5G','Compare if you want sharper text but still want a large battery.',BUD+'redmi-15-5g/#india-price-availability','https://www.mi.com/in/product/redmi-15-5g/specs/'),(BUD+'iqoo-z10-lite-5g/','iQOO Z10 Lite 5G','Compare if a lighter phone is more important than the bigger Power battery.',BUD+'iqoo-z10-lite-5g/#india-price-availability','https://www.iqoo.com/in/products/param/z10-lite')]
}
CHECKOUT={
 'realme-14x-5g':('Amazon','https://www.amazon.in/s?k=realme+14x+5G+RMX3940'),
 'iqoo-z10-lite-5g':('Flipkart','https://www.flipkart.com/search?q=iQOO+Z10+Lite+5G+I2409'),
 'mivi-one-5g':('Amazon','https://www.amazon.in/s?k=Mivi+One+5G'),
}
def ownership(slug, box, faq, prepay):
    if slug=='moto-g37-power':
        box+=f' The 33 W included adapter does not change the phone’s 30 W charging limit. {sourced("Motorola India charging specifications","https://www.motorola.in/smartphones-moto-g37-power/p?skuId=705")}. ' 
    if slug=='iqoo-z10-lite-5g':
        box=f'iQOO documents an included 15 W charger. Ask the seller to confirm other contents for the selected pack. IP64 is dust and splash resistance in a test, not a submersion allowance. {sourced("iQOO India buyer specifications",EXACT[slug])}.'
    elif slug=='realme-14x-5g':
        box+=f' {sourced("realme India packing list",NOW[slug])}.'
        faq=faq[:-6]+f'<details><summary>Do I need to buy a charger and case?</summary><p>Not for the manufacturer’s India pack. Its packing list includes both; confirm the listing if the seller offers a different bundle. {sourced("realme India packing list",NOW[slug])}.</p></details></div>'
    else:
        box+=f' {sourced("Exact India pack",EXACT[slug])}.'
    return '<section class="review-box cw-final-section"><h2>In the box, updates and protection</h2>'+f'<p id="box-and-protection">{box}</p>'+prepay+faq+'</section>'

def finish(original, slug):
    s=apply(original,slug)
    price=section(s,'prices')
    new=price
    if slug in CHECKOUT:
        retailer,url=CHECKOUT[slug]
        btn=f'<div class="cw-final-store-links"><a class="compare-button" href="{url}">Search on {retailer}</a></div>'
        if '</table>' in new:
            pos=new.index('</table>')+len('</table>')
            if new[pos:pos+6]=='</div>': pos+=6
            new=new[:pos]+btn+new[pos:]
        else:
            i=new.index('<div class="review-grid">')
            new=new[:i]+btn+new[i:]
    if slug=='realme-14x-5g':
        new=replace_once(new,grab(r'<details class="r14x-history" id="recorded-price">.*?</details>',new),'<p id="recorded-price">Compare prices on the linked listings for your exact variant.</p>')
    elif slug=='infinix-note-50x-5g':
        new=replace_once(new,grab(r'<details class="n50x-history">.*?</details>',new),'')
        new=replace_once(new,grab(r'<p class="n50x-print-note">.*?</p>',new),'')
    elif slug=='iqoo-z10-lite-5g':
        new=replace_once(new,grab(r'<details class="z10lite-market">.*?</details>',new),'<p>India launch: 18 June 2025.</p>')
        new=new.replace('No exact retailer prices verified.','Choose the exact RAM and storage.')
    else:
        new=replace_once(new,grab(r'<p><strong>Earlier market reference:</strong>.*?</p>',new),'')
    s=replace_once(s,price,new)

    old=section(s,'specs')
    # All five have an outer section and then a separate collapsed, sourced 22-field
    # sheet. Keep the sheet, existing anchors, and exact pack wording when sourced.
    compact=grab(r'<table id="price-first-specs">.*?</table>',old)
    box=grab(r'<tr id="box-and-protection"><th scope="row">In the box</th><td>.*?</td></tr>',compact)
    box=box.split('<td>',1)[1].split('</td>',1)[0]
    faq=grab(r'<div id="buyer-faq">.*?</div>',old)
    geometry=re.findall(r' id="([^"]+)"',compact)
    anch=''.join(f'<span id="{i}"></span>' for i in geometry if i not in {'price-first-specs','box-and-protection'})
    camera_note=''
    if slug=='moto-g37-power':
        camera_note='<p>The other rear module is a light and flicker sensor, not a second camera. <a href="https://www.motorola.in/smartphones-moto-g37-power/p?skuId=705">Motorola India camera specifications</a>.</p>'
    wrapper='<div id="price-first-specs">'+anch+camera_note+'</div>' 
    new_spec=replace_once(old,compact,wrapper)
    new_spec=replace_once(new_spec,faq,'')
    new_spec=new_spec.replace('Source-linked India specifications (all 22 fields)','Full India specifications and sources')
    comparison=section(s,'buyer-comparison')
    lines=[]
    for url,label,why,where,ref in RIVALS[slug]:
        lines.append(f'<li>{sourced(label,url)}: {why} {sourced("Specifications",ref)} · {sourced("Retailer links",where)}.</li>')
    compare='<section class="review-box cw-final-section" id="buyer-comparison"><h2>Compare two alternatives</h2><ul>'+''.join(lines)+'</ul><p><a href="#prices">Back to this phone’s store links</a></p></section>'
    # If this model has buy checks inside Specs, preserve and put them with FAQ.
    pay=''
    if 'id="before-you-pay"' in new_spec:
        start=new_spec.index('id="before-you-pay"')
        m=list(re.finditer(r'<(?:p|div)\b[^>]* id="before-you-pay"[^>]*>.*?</(?:p|div)>',new_spec,re.S))
        if len(m)==1: pay=m[0].group(); new_spec=replace_once(new_spec,pay,'')
    s=replace_once(s,old,new_spec)
    s=replace_once(s,comparison,compare+ownership(slug,box,faq,pay))
    return replace_once(s,'</head>','<style>#prices a.compare-button{display:inline-flex;align-items:center;min-height:44px;box-sizing:border-box}</style></head>')

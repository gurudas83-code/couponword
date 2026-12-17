"""Stage three more source-linked overviews; finish the whole-page QA before integrating."""
import re
from python.phone_final_g45 import grab, highlights, replace_once, section, sourced, JIO, AIRTEL

DATA = {
    'realme-p1-5g': {
        'model': 'India model RMX3870 · 5G',
        'source': 'https://www.realme.com/in/realme-p1-5g/specs',
        'source_label': 'realme India specifications',
        'verdict': 'Choose the flat AMOLED screen for reading and video; compare camera-focused phones if you mainly take handheld evening photos.',
        'highlights': [('Display', '6.67-inch Full HD+ AMOLED, up to 120 Hz'), ('Battery', '5,000 mAh typical'), ('Cameras', '50 MP main + 2 MP monochrome · 16 MP front'), ('Processor', 'MediaTek Dimensity 7050'), ('Protection', 'IP54-equivalent in realme lab tests')],
        'buy': ('You read small text or watch subtitles and prefer a flat, sharp panel instead of curved glass.',
                'You need wired earphones and want a phone that supports quicker top-ups with compatible SUPERVOOC equipment.'),
        'skip': ('You want a dedicated ultrawide or a manufacturer-confirmed main-camera OIS feature.',
                 'You need a security-support end date or room for two SIMs plus microSD at once.'),
    },
    'poco-m7-pro-5g': {
        'model': 'India · 5G · Lunar Dust 6 GB / 128 GB listing model MZB0ICAIN',
        'source': 'https://www.flipkart.com/x/p/itm59a079d57519a',
        'source_label': 'Exact Lunar Dust India listing',
        'verdict': 'Choose it over the regular M7 for the sharper AMOLED display and a steadier main camera, not for 4K video.',
        'highlights': [('Display', '6.67-inch Full HD+ AMOLED, up to 120 Hz'), ('Battery', '5,110 mAh typical'), ('Cameras', '50 MP main with OIS + 2 MP secondary · 20 MP front'), ('Processor', 'MediaTek Dimensity 7025-Ultra')],
        'buy': ('You take handheld photos of stationary subjects. OIS reduces hand shake, but won’t freeze children or pets in motion.',
                'You prefer crisp subtitles and stereo sound when watching shows without headphones.'),
        'skip': ('You need 4K recording or an ultrawide lens for group photos in tight spaces.',
                 'You need two SIMs plus a memory card at once. Confirm the exact tray before relying on that combination.'),
    },
    'poco-m7-5g': {
        'model': 'India · 5G · unlocked Satin Black 6 GB / 128 GB listing model MZB0JM4IN',
        'source': 'https://www.flipkart.com/poco-m7-5g-satin-black-128-gb/p/itm6bd5e3075275f',
        'source_label': 'Exact unlocked Satin Black India listing',
        'verdict': 'Choose it for a large screen and dedicated memory-card slot. Match an unlocked listing unless you specifically want the Airtel prepaid version.',
        'highlights': [('Display', '6.88-inch HD+ LCD, up to 120 Hz'), ('Battery', '5,160 mAh'), ('Cameras', '50 MP main + auxiliary sensor · 8 MP front'), ('Processor', 'Snapdragon 4 Gen 2')],
        'buy': ('You want space for large chat text or a wide on-screen keyboard and do not mind the lower resolution.',
                'You keep music or videos on a memory card and want built-in storage to stay free for apps.'),
        'skip': ('You want sharper text or an AMOLED screen like the M7 Pro offers.',
                 'You carry the phone one-handed all day and would prefer a lighter model. The checked version weighs about 205 g.'),
    },
}

def mount_overview(markup, slug):
    entry = DATA[slug]
    start = markup.index('<div class="audit-phone-name-row audit-phone-name-detail">')
    stop = markup.index('<section id="india-price-availability">',start)
    hero = markup[start:stop]
    if hero.count('<img ') != 1 or '/assets/phone-illustrations/india-budget-audit-3d.webp' not in hero:
        raise ValueError('Do not replace genuine model photos')
    title = grab(r'<h1\b[^>]*>.*?</h1>',hero)
    overview = f'''<section class="cw-final-section cw-final-overview">{title}
<p class="cw-final-identity"><strong>{entry["model"]}</strong> · {sourced(entry["source_label"],entry["source"])}</p>
<p><strong>Verdict:</strong> {entry["verdict"]}</p>
{highlights(entry["highlights"])}</section>'''
    old = section(markup,'buyer-verdict')
    lead, second = entry['buy']
    skip, skip2 = entry['skip']
    buyer = f'''<section id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2>
<div class="cw-final-decisions"><article><h3>Buy it if</h3><ul><li id="standout"><strong>Useful for:</strong> {lead}</li><li>{second}</li></ul></article>
<article><h3>Skip it if</h3><ul><li>{skip}</li><li>{skip2}</li></ul></article></div></section>'''
    revised = markup[:start] + overview + buyer + markup[stop:]
    revised = replace_once(revised,old,'')
    revised = replace_once(revised,'<p class="muted">Illustration · not a photo of this model</p>','')
    return revised

P1='realme-p1-5g'
PRO='poco-m7-pro-5g'
M7='poco-m7-5g'
LINKS={
 P1:'https://www.realme.com/in/realme-p1-5g/specs',
 PRO:'https://www.flipkart.com/x/p/itm59a079d57519a',
 M7:'https://www.flipkart.com/poco-m7-5g-satin-black-128-gb/p/itm6bd5e3075275f'}
P1BOX='The India packing list includes a power adapter, USB-C cable, case, screen film, SIM tool and paperwork. It does not state the adapter’s wattage.'
UPDATE={
 P1:'realme lists Android 14 with realme UI 5.0 for this model. The linked India sheet does not give a security-support end date.',
 PRO:'The checked India listing identifies Android 14 with HyperOS. It does not give a security-support end date.',
 M7:'The checked unlocked India listing identifies Android 14 with HyperOS. It does not give a security-support end date.'}
RIVALS={
 P1:[('realme-14x-5g','realme 14x 5G','/#prices','Consider it if you mostly want a larger battery, not a sharper panel.','https://www.realme.com/in/realme-14x-5g/specs'),(PRO,'POCO M7 Pro 5G','/#india-price-availability','Compare its stabilized main camera for handheld shots of still subjects.',LINKS[PRO])],
 PRO:[(M7,'POCO M7 5G','/#india-price-availability','A larger but less sharp HD+ screen, useful if you value size over fine detail.',LINKS[M7]),(P1,'realme P1 5G','/#india-price-availability','A flat Full HD+ AMOLED alternative if the screen matters more to you than main-camera stabilization.',LINKS[P1])],
 M7:[(PRO,'POCO M7 Pro 5G','/#india-price-availability','Compare it if sharper small text and steadier handheld photos matter.',LINKS[PRO]),('moto-g45-5g','Moto G45 5G','/#india-price-availability','Consider its smaller 6.5-inch screen if you prefer an easier one-handed grip.','https://en-in.support.motorola.com/app/answers/detail/a_id/187379')],
}

def add_source(question, answer):
    return f'<details><summary>{question}</summary><p>{answer}</p></details>'

def finish(markup, model):
    s=mount_overview(markup,model)
    source=LINKS[model]
    prices=section(s,'india-price-availability')
    new_prices=prices
    if model!=P1:
        # The literal search action is distinct from an exact verified product URL.
        q='POCO+M7+Pro+5G' if model==PRO else 'POCO+M7+5G+unlocked'
        pos=new_prices.index('</table>')+len('</table></div>')
        new_prices=new_prices[:pos]+f'<div class="cw-final-store-links"><a class="compare-button" href="https://www.amazon.in/s?k={q}">Search Amazon for {"POCO M7 Pro 5G" if model==PRO else "POCO M7 5G"}</a></div>'+new_prices[pos:]
    new_prices=re.sub(r'(<t[dh][^>]*>)<a href="(https://www\.(?:flipkart|amazon)\.[^"]+)"',r'\1<a class="compare-button" href="\2"',new_prices)
    new_prices=new_prices.replace('No exact listing verified','Match the exact model and variant in the store results')
    new_prices=new_prices.replace('Earlier Flipkart listing:', 'Earlier Flipkart store price:')
    new_prices=new_prices.replace('Recorded prices, not live offers','Recorded Flipkart store prices, not live offers')
    new_prices=new_prices.replace(' ₹13,999* was conditional advertising.','').replace(' First day ₹9,999 / ₹10,999.','')
    new_prices=new_prices.replace(' ₹14,999 was an introductory coupon price.','').replace(', and the introductory coupon isn’t a current offer.','.')
    s=replace_once(s,prices,new_prices)
    bank=section(s,'bank-offers')
    s=replace_once(s,bank,bank.replace('Lowest price with bank offers and coupons','Bank offers and coupons'))
    # Preserve named anchors and the full source-linked table, not its repeated summary.
    spec_start=s.index('<section id="specs">')
    compare_start=s.index('<section id="buyer-comparison">',spec_start)
    old_spec=s[spec_start:compare_start]
    spec=old_spec
    faq=grab(r'<div id="buyer-faqs">.*?</div>',spec)
    box=grab(r'<details\b[^>]* id="box-and-protection">.*?</details>',spec)
    prepay=section(spec,'before-you-pay')
    short_table=grab(r'<table id="price-first-specs">.*?</table>',spec)
    spec=replace_once(spec,short_table,'<div id="price-first-specs">')
    for segment in (box,prepay,faq):
        spec=replace_once(spec,segment,'')
    closing=spec.rfind('</section>')
    spec=spec[:closing]+'</div>'+spec[closing:]
    spec=spec.replace('Full India evidence and specifications','Full India specifications and sources').replace('Primary model/specification evidence','Primary model specification source')
    if '<div class="spec-tiles spec-tiles-balanced">' in spec and '<div class="spec-sheet">' in spec:
        a=spec.index('<div class="spec-tiles spec-tiles-balanced">')
        b=spec.index('<div class="spec-sheet">',a)
        spec=spec[:a]+spec[b:]
    if model==P1:
        box=box.replace('The standard India packing list also includes the SIM tool and documentation with warranty information. Flipkart names an adapter for the Feather Blue 6/128 GB pack but does not specify its wattage there. Ask the seller about the exact sealed pack.',P1BOX)
        box=box.replace('lists IP54 under lab conditions.','describes IP54-equivalent protection in its own lab tests.')
        faq=faq.replace('The base Feather Blue variant has 6 GB physical RAM; compare the 8 GB options if multitasking is the reason to upgrade.', f'The base Feather Blue variant has 6 GB physical RAM; compare the 8 GB options if multitasking is why you are upgrading. {sourced("realme India memory specifications",source)}.')
        faq=faq.replace('Confirm the sealed box if that matters to you.',f'Confirm the sealed box if that matters to you. {sourced("realme India packing list",source)}.')
    else:
        faq=re.sub(r'<details><summary>How (?:many updates|much software support) were announced\?</summary>.*?</details>','',faq,flags=re.S)
        if model==M7:
            faq=faq.replace('The charger figure is not the phone’s charging speed.',f'The adapter’s rating and the device’s input limit are different. {sourced("Exact Flipkart pack",source)} · {sourced("POCO India", "https://www.poco.in/product-details/M75G")}.')
            # Conflicting sources can stay in the specifications with a qualification;
            # do not present a Labs standard as independently confirmed for all variants.
            box=box.replace('IP52: drips in the tilted lab test.','IP52, as listed by POCO India, means protection against tilted drips in a test, not rain or immersion.')
        else:
            box=box.replace('Dust-tight. IP64: splash tests.','IP64 means dust-tight and resistant to splashes under test conditions, not immersion.')
        bands='n78 and n28' if model in {PRO,M7} else 'n78'
        faq=faq[:-6]+add_source('Does it share 5G bands with Jio and Airtel?',f'The India listing shares {bands} with Jio and n1, n3, n8 and n78 with Airtel. Band support is not a guarantee of coverage or service at your address. {sourced("Exact India model",source)} · {sourced("Jio",JIO)} · {sourced("Airtel",AIRTEL)}.')+'</div>'
    # Remove a duplicate miniature feature summary, preserving the practical notes.
    box=re.sub(r'<h3>What a feature helps with</h3><ul>.*?</ul>','',box,flags=re.S)
    comparison=section(s,'buyer-comparison')
    items=[]
    for slug,label,suffix,why,ref in RIVALS[model]:
        root=f'/phones/under-15000/{slug}'
        items.append(f'<li><a href="{root}/">{label}</a>: {why} {sourced("Specifications",ref)} · <a href="{root}{suffix}">Store links</a></li>')
    revised_compare='<section id="buyer-comparison"><h2>Compare two alternatives</h2><ul>'+''.join(items)+'</ul><p><a href="#india-price-availability">Back to this phone’s store links</a></p></section>'
    ownership=f'<section class="cw-final-section"><h2>In the box, updates and protection</h2>{box}<p>{UPDATE[model]} {sourced("India model source",source)}.</p>{prepay}{faq}</section>'
    s=replace_once(s,old_spec,spec)
    s=replace_once(s,comparison,revised_compare+ownership)
    tap_targets = '<style>#india-price-availability a.compare-button{display:inline-flex;align-items:center;min-height:44px;box-sizing:border-box}</style>'
    return replace_once(s,'</head>',tap_targets+'</head>')

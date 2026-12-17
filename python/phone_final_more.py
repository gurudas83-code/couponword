"""Curated buyer facts for the next India budget model routes."""
import re

from python.phone_final_g45 import grab, highlights, replace_once, section, sourced
from python.phone_final_next import faq


def shell(markup, *, identity, src, verdict, facts, buy, skip, compact_specs, box, questions, alternatives, amazon=None, flipkart=None, edit_price=lambda p:p):
    """Retain target IDs and store destinations while replacing the exact old hero."""
    oldhero = grab(r'<section class="review-hero"[^>]*>.*?</section>', markup)
    if '<img ' in oldhero and (oldhero.count('<img ') != 1 or '/assets/phone-illustrations/india-budget-audit-3d.webp' not in oldhero):
        raise ValueError("Do not replace a genuine or unknown phone photo")
    oldh1 = grab(r'<h1\b[^>]*>.*?</h1>', oldhero)
    hero = f'<section class="cw-final-section cw-final-overview">{oldh1}<p class="cw-final-identity"><strong>{identity}</strong> · {sourced("India source", src)}</p><p><strong>Verdict:</strong> {verdict}</p>{highlights(facts)}</section>'
    dec = f'<section class="cw-final-section review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2><div class="cw-final-decisions"><article><h3>Buy it if</h3><ul><li><strong>Useful for:</strong> {buy[0]}</li><li>{buy[1]}</li></ul></article><article><h3>Skip it if</h3><ul><li>{skip[0]}</li><li>{skip[1]}</li></ul></article></div></section>'
    s = replace_once(replace_once(markup,oldhero,hero+dec),section(markup,"buyer-verdict"),"")
    if 'id="standout"' in markup and 'id="standout"' not in s:
        s=s.replace('class="cw-final-section cw-final-overview"','class="cw-final-section cw-final-overview" id="standout"',1)
    if '<img ' in oldhero:
        s=re.sub(r'<p\b[^>]*>[^<]*(?:not a photo of this model|NOT an actual model photo)[^<]*</p>', "", s, flags=re.I)
    p=section(s,"prices")
    p2=edit_price(p)
    p2=re.sub(r'<td>(<a [^>]*>[^<]*</a>)</td>',r'<td><div class="cw-final-store-links">\1</div></td>',p2)
    j=p2.index("</table>")+len("</table>")
    if p2[j:j+6]=="</div>":
        j+=6
    buttons=""
    if amazon:
        buttons+=sourced("Search on Amazon",amazon)
    if flipkart:
        buttons+=sourced("Search on Flipkart",flipkart)
    if buttons:
        p2=p2[:j]+'<div class="cw-final-store-links">'+buttons+'</div>'+p2[j:]
    s=replace_once(s,p,p2)
    oldspec=section(s,"specs")
    sources=grab(r'<p id="sources">.*?</p>', oldspec).replace("pack and box evidence","pack reference")
    parts=[]
    for title,items in compact_specs:
        items="".join(f'<div><dt>{k}</dt><dd>{value} {sourced("Source",ref)}</dd></div>' for k,value,ref in items)
        parts.append(f'<details><summary>{title}</summary><dl class="cw-final-spec-list">{items}</dl></details>')
    spec='<section class="cw-final-section review-box" id="specs"><h2>Full India specifications</h2><div id="price-first-specs">'+"".join(parts)+'</div>'+sources+'</section>'
    s=replace_once(s,oldspec,spec)
    rival='<section class="cw-final-section review-box" id="buyer-comparison"><h2>Compare two alternatives</h2><ul>'
    for url,name,why,ref in alternatives:
        rival+=f'<li>{sourced(name,url)}: {why} {sourced("Specifications",ref)}.</li>'
    rival+='</ul></section>'
    ownership=f'<section class="cw-final-section review-box"><h2>Box contents and protection</h2><p id="box-and-protection">{box}</p><div id="buyer-faq"><h3>Buyer FAQ</h3>'+"".join(faq(q,a) for q,a in questions)+'</div></section>'
    return replace_once(s,section(s,"buyer-comparison"),rival+ownership)


def c85(s):
    exact="https://www.flipkart.com/poco-c85-5g-power-black-128-gb/p/itm1f62dee4df0ad"
    oem="https://www.poco.in/product-details/C85"
    return shell(s,identity="India · 5G · Power Black 4 GB / 128 GB model MZB0LVEIN",src=exact,
        verdict="A large-screen 5G phone with fast wired charging and a separate card slot in the reviewed pack. Compare the final price before treating it as a budget pick.",
        facts=[("Display","6.9-inch HD+ LCD, up to 120 Hz"),("Battery","6,000 mAh typical"),("Cameras","50 MP main · 8 MP front"),("Processor","MediaTek Dimensity 6300"),("Protection","IP64: dust and splashes, not immersion")],
        buy=("You want to plug in and get a quicker top-up than the basic chargers in some budget phones.", "You want two SIMs and a card for photos or downloads without replacing a SIM."),
        skip=("You want the sharpness of Full HD+ text on a screen this large.", "You need to stay within ₹15,000 and the delivered price for your variant is higher."),
        compact_specs=[
            ("Display and performance", [("Display","6.9-inch HD+ LCD, 1600 × 720, up to 120 Hz.",exact),("Chipset","MediaTek Dimensity 6300.",exact),("Memory","Listed India 4/128 GB, 6/128 GB and 8/128 GB packs; separate microSD up to 1 TB on reviewed 4/128 GB.",exact)]),
            ("Camera and charging", [("Camera","50 MP main, 8 MP front. Both listed up to 1080p at 30 fps.",exact),("Battery","6,000 mAh typical, 33 W wired charging and 10 W wired reverse charging.",exact)]),
            ("Connectivity and protection", [("Bands","5G SA n1/n3/n5/n8/n28/n40/n78; NSA n1/n3/n40/n78.",exact),("Connections","Two nano-SIMs, Bluetooth 5.4, USB-C and GPS.",exact),("Software","Xiaomi HyperOS.",exact),("Protection","IP64 dust and splash resistance in lab tests.",exact),("Warranty","Reviewed listing: one year handset and six months included accessories.",exact)]),
        ],
        box=f'The {sourced("Power Black 4/128 GB listing",exact)} shows an adapter, USB-C cable, SIM tool, case, start guide and warranty card. It does not name the adapter wattage.',
        questions=[
            ("Can I use two SIMs with a memory card?",f'Yes for the reviewed 4/128 GB pack: {sourced("its exact listing",exact)} names a dedicated slot, so the card does not replace your second SIM.'),
            ("Can this phone record 4K?",f'No 4K mode is listed. Both cameras top out at 1080p at 30 fps in {sourced("this India listing",exact)}.'),
            ("Does 10 W mean it takes only 10 W to charge?",f'No. {sourced("The India listing",exact)} assigns 10 W to wired reverse charging—power going from the phone to an accessory. The phone itself accepts up to 33 W.')],
        alternatives=[("/phones/under-15000/moto-g45-5g/","Moto G45 5G","Compare if you want stereo audio and a smaller screen","https://en-in.support.motorola.com/app/answers/detail/a_id/187379"),("/phones/under-15000/iqoo-z10-lite-5g/","iQOO Z10 Lite 5G","Compare if you want a similar listed battery capacity and do not need the C85’s quicker charging","https://www.iqoo.com/in/products/param/z10-lite")],
        amazon="https://www.amazon.in/s?k=POCO+C85+5G+MZB0LVEIN",
        edit_price=lambda p:p.replace("Flipkart · Power Black ·","Flipkart store price · Power Black ·").replace("Reliance Digital · Black ·","Reliance Digital store price · Black ·"))


def rebel(s):
    oem="https://karbonnr-bel.com/"
    return shell(s,identity="Karbonn Rebel · India edition",src=oem,
        verdict="Consider the Rebel for a large battery, a wired audio jack and a published software promise. Confirm the exact memory variant on the store page.",
        facts=[("Display","6.75-inch HD+"),("Battery","7,000 mAh"),("Camera","50 MP main"),("Processor","Octa-core (Karbonn listing)"),("Protection","IP64: dust and splashes, not immersion")],
        buy=("You want to plug a wired mic or headphones into the 3.5 mm jack.", "You want a charger included and a stated software and security update period."),
        skip=("You need mobile 5G; compare the Moto G45 5G rather than the Rebel.", "You prefer a sharper Full HD+ screen or you need the seller to confirm a particular memory configuration before you pay."),
        compact_specs=[
            ("Display, camera and storage", [("Display","6.75-inch HD+; Karbonn lists 650 nits.",oem),("Camera","50 MP main, listed by Karbonn.",oem),("Storage expansion","Up to 1 TB through a card, without assuming it can share the tray with two SIMs.",oem),("Processor","Octa-core.",oem)]),
            ("Charging, audio and software", [("Charging","7,000 mAh; 18 W charging.",oem),("Audio","3.5 mm headphone jack.",oem),("Software","Android 16, with two years of software updates and two years of security patches advertised.",oem),("Protection","IP64, fingerprint and face unlock.",oem),("Bluetooth","Bluetooth 5.0.",oem)]),
        ],
        box=f'{sourced("Karbonn",oem)} lists an 18 W charger and USB-C cable. Confirm any additional accessories on the seller’s pack.',
        questions=[
            ("Is this the Rebel Pro?",f'No. {sourced("Karbonn",oem)} lists the Rebel and Rebel Pro separately. Match the Rebel name before opening a store listing.'),
            ("Does IP64 mean I can immerse it?",f'No. {sourced("Karbonn",oem)} advertises dust and splash resistance, not protection when submerged.'),
            ("What does the two-year update promise cover?",f'{sourced("Karbonn",oem)} advertises two years of software updates and two years of security patches. It does not name an exact final patch date.')],
        alternatives=[("/phones/under-15000/infinix-smart-20-4g/","Infinix Smart 20 4G","Compare its slimmer body and 5,200 mAh typical battery if mobile 5G is not a priority","https://infinixmobiles.in/collections/smartphones/products/smart-20"),("/phones/under-15000/moto-g45-5g/","Moto G45 5G","Compare it if mobile 5G matters","https://en-in.support.motorola.com/app/answers/detail/a_id/187379")],
        amazon="https://www.amazon.in/s?k=Karbonn+Rebel+4G+B0HMRVGQLQ",
        flipkart="https://www.flipkart.com/search?q=Karbonn+Rebel+4G",
        edit_price=lambda p:re.sub(r'<p>No verified current price.*?</p>\s*<details class="rebel-history"[^>]*>.*?</details>', '<p>Karbonn’s Buy Now link opens Amazon India. Confirm the exact RAM and storage before ordering; the check-price links are searches, not confirmed configurations.</p><span id="rebel-launch-price"></span>',p.replace('<th scope="row">4 GB + 128 GB</th>','<th scope="row">Karbonn Rebel</th>'),flags=re.S))


def shark(s):
    exact="https://1.www.flipkart.com/lava-shark2-5g-sonar-gold-64-gb/p/itm79ae91cbd2170?ov_redirect=true"
    release="https://chennaipatrika.com/post/lava-launches-shark-2-5g-with-6000mah-battery-and-120hz-display-at-rs.-11999"
    chip="https://www.unisoc.com/en/product/SmartPhoneUS/T8200"
    return shell(s,identity="India · Shark 2 5G · Sonar Gold 4 GB / 64 GB listing",src=exact,
        verdict="A basic 5G phone with a big battery. Check the exact pack if the refresh rate, charger or memory-card tray matters to you.",
        facts=[("Display","6.75-inch HD+"),("Battery","6,000 mAh"),("Camera","13 MP rear"),("Processor","UNISOC T8200"),("Protection","IP64: dust and splashes, not immersion")],
        buy=("You want the named 5G model rather than the older 4G Shark 2.", "You want a large display for calls, browsing and playback and can work with HD+ resolution."),
        skip=("You need guaranteed fast top-ups from the included adapter rather than the separate 18 W input rating.", "You need confirmation that both SIMs and a card fit at once; the exact listing contradicts itself."),
        compact_specs=[
            ("Display and processor", [("Display","6.75-inch, 1600 × 720 in the 4/64 GB listing. Lava advertised up to 120 Hz for its launch model; confirm other packs.",exact),("Processor","UNISOC T8200; Arm Mali-G57 MC2 @ 850 MHz is the chipset platform specification.",chip)]),
            ("Camera, battery and software", [("Camera","13 MP rear. The retailer and launch material differ on the front-camera figure.",exact),("Battery and charging","6,000 mAh; Lava’s launch material states up to 18 W wired input.",release),("Software","Android 16 at launch.",release)]),
            ("Connections, protection and warranty", [("Network","5G support shown for the matched India variant.",exact),("Ports","Dual nano-SIM, Wi-Fi, Bluetooth and USB OTG listed. The card slot information conflicts.",exact),("Protection","IP64 dust and splash resistance under testing.",release),("Weight","210 g on the exact listing.",exact),("Warranty","One year, service centre, per the Sonar Gold 4/64 GB listing.",exact)]),
        ],
        box=f'The 4/64 GB launch pack includes a 10 W wall adapter. The {sourced("exact Flipkart listing",exact)} records a charger, cable, case and SIM tool for its pack but does not name the adapter wattage.',
        questions=[
            ("Is this the older Shark 2 4G?",f'No. The {sourced("exact package",exact)} is named Shark 2 5G. Check 5G in the listing when you choose your storage.'),
            ("Can I use two SIMs and a card together?",f'Don’t assume so. {sourced("The reviewed listing",exact)} says both hybrid SIM and dedicated card slot. Ask the seller to confirm the tray.'),
            ("Does the included charger run at 18 W?",f'Not in the 4/64 GB launch pack. {sourced("Lava’s launch release",release)} lists 10 W for the adapter and 18 W as the phone’s input limit.')],
        alternatives=[("/phones/under-15000/moto-g45-5g/","Moto G45 5G","Compare if you want stereo speakers","https://en-in.support.motorola.com/app/answers/detail/a_id/187379"),("/phones/under-15000/iqoo-z10-lite-5g/","iQOO Z10 Lite 5G","Compare if you want another 6,000 mAh-class option with 128 GB base storage","https://www.iqoo.com/in/products/param/z10-lite")],
        edit_price=lambda p:p.replace("Earlier Poorvika listings","Dated Poorvika store records").replace("Reported India launch","India launch price"))


def virat(s):
    exact="https://www.flipkart.com/lava-virat-v1-5g-arya-blue-128-gb/p/itm11c9a497c9644?BU=Mobile&param=22213"
    oem="https://www.lavamobiles.com/smartphones/virat-v1-5g"
    hero=grab(r'<div class="audit-phone-name-row audit-phone-name-detail">.*?</figure></div>',s)
    if hero.count("<img ")!=1 or '/assets/phone-illustrations/india-budget-audit-3d.webp' not in hero:
        raise ValueError("Protected hero")
    h1=grab(r'<h1\b[^>]*>.*?</h1>',hero)
    new=f'<section id="standout" class="cw-final-section cw-final-overview">{h1}<p class="cw-final-identity"><strong>India model LXX528 · 5G</strong> · {sourced("Exact India model listing",exact)}</p><p><strong>Verdict:</strong> Choose this version if you want 128 GB and can manage with 4 GB of physical RAM; the Pro is a different phone.</p>' + highlights([("Display","6.75-inch HD+, up to 120 Hz"),("Battery","6,000 mAh"),("Camera","13 MP main"),("Processor","UNISOC T8200"),("Protection","IP64: dust and splashes, not immersion")]) + '</section>'
    dec='<section id="buyer-verdict" class="cw-final-section review-box"><h2>Who should buy it, and who should skip it?</h2><div class="cw-final-decisions"><article><h3>Buy it if</h3><ul><li><strong>Useful for:</strong> You want 5G and 128 GB to store downloads without buying the Pro model.</li><li>You prefer a body under 200 g; the checked Arya Blue 128 GB pack lists 198 g.</li></ul></article><article><h3>Skip it if</h3><ul><li>You switch among many heavy apps and prefer the Pro’s higher physical RAM tier.</li><li>You want Full HD+ for sharper fine text or a detailed software maintenance commitment.</li></ul></article></div></section>'
    t=replace_once(replace_once(s,hero,new+dec),section(s,"buyer-verdict"),"")
    t=re.sub(r'<p class="muted">Illustration · not a photo of this model</p>',"",t)
    old=section(t,"india-price-availability")
    p=old.replace('<th scope="col">Saved Flipkart selector price</th><th scope="col">Check retailer</th>', '<th scope="col">Check retailer</th><th scope="col">Dated Flipkart store price</th>')
    p=re.sub(r'(<td>₹[^<]*<time[^>]*>[^<]*</time>[^<]*</td>)(<td><a class="compare-button" [^>]*>[^<]*</a></td>)',r'\2\1',p)
    t=replace_once(t,old,p)
    oldsp=grab(r'<section id="specs">.*?</section>(?=\s*<section id="buyer-comparison">)',t)
    qa=grab(r'<div id="buyer-faqs">.*?</div>',oldsp)
    qa=re.sub(r'<details><summary>How long does the battery last\? Is it good for BGMI\?</summary>.*?</details>',"",qa,flags=re.S)
    box=grab(r'<details class="cw-phone-box" id="box-and-protection">.*?</details>',oldsp)
    sp=replace_once(replace_once(oldsp,grab(r'<div id="buyer-faqs">.*?</div>',oldsp),""),box,"")
    sp=sp.replace("Full India evidence and specifications","Full India specifications by category")
    t=replace_once(t,oldsp,sp)
    oldc=section(t,"buyer-comparison")
    comp='<section class="cw-final-section review-box" id="buyer-comparison"><h2>Compare two alternatives</h2><ul><li><a href="/phones/under-15000/lava-bold-n2-5g/">Lava Bold N2 5G</a>: Compare at the same storage and check the supplied adapter before deciding. '+sourced("Lava launch", "https://www.youtube.com/watch?v=zXj4viEuvDU")+'.</li><li><a href="/phones/under-15000/lava-virat-v1-pro-5g/">Lava Virat V1 Pro 5G</a>: Choose it if you need more physical RAM. '+sourced("Lava India","https://www.lavamobiles.com/smartphones/virat-v1-pro-5g")+'.</li></ul></section>'
    return replace_once(t,oldc,comp+'<section class="cw-final-section review-box"><h2>Box contents, protection and buyer FAQs</h2><span id="buyer-faq"></span>'+box+qa+'</section>')


def g34(s):
    ocean="https://www.flipkart.com/motorola-g34-5g-ocean-green-128-gb/p/itm3420a8e79e129"
    black="https://www.flipkart.com/motorola-g34-5g-charcoal-black-128-gb/p/itmcf3922f5c94b2"
    updates="https://en-in.support.motorola.com/app/answers/detail/a_id/184506/~/whats-new-in-android-15%3F---moto-g34-5g"
    launch="https://theprint.in/ani-press-releases/motorola-launches-moto-g34-5g-the-segments-fastest-5g-phone-with-snapdragon-695-5g-processor-premium-vegan-leather-design/1916457/"
    h=grab(r'<div class="audit-phone-name-row audit-phone-name-detail">.*?</figure></div>',s)
    if h.count('<img ') != 1 or '/assets/phone-illustrations/india-budget-audit-3d.webp' not in h:
        raise ValueError("Protected Moto G34 hero")
    h1=grab(r'<h1\b[^>]*>.*?</h1>',h)
    overview=f'<section class="cw-final-section cw-final-overview">{h1}<p class="cw-final-identity"><strong>India · 5G · Ocean Green 4/128 PB1V0002IN · Charcoal Black 8/128 PB1V0003IN</strong> · {sourced("Ocean Green listing",ocean)} · {sourced("Charcoal Black listing",black)}</p><p><strong>Verdict:</strong> Pick it for stereo speakers and a 128 GB base configuration if an HD+ panel and a shared SIM tray are fine for you.</p>' + highlights([("Display","6.5-inch HD+ LCD, up to 120 Hz"),("Battery","5,000 mAh"),("Cameras","50 MP main + 2 MP macro · 16 MP front"),("Processor","Snapdragon 695"),("Protection","IP52: limited dust and drip protection")]) + "</section>"
    decision='<section class="cw-final-section review-box" id="buyer-verdict"><h2>Who should buy it, and who should skip it?</h2><div class="cw-final-decisions"><article><h3>Buy it if</h3><ul><li><strong>Useful for:</strong> You want stereo audio on a compact budget 5G phone.</li><li>Choose 4 GB + 128 GB or 8 GB + 128 GB. Physical RAM is different; RAM Boost uses storage.</li></ul></article><article><h3>Skip it if</h3><ul><li>You read fine text and prefer a Full HD+ screen.</li><li>You need two SIMs plus a memory card at once. The reviewed tray is shared.</li></ul></article></div></section>'
    price=f'<section class="cw-final-section review-box" id="prices"><h2>India variants and store listings</h2><div class="cw-final-store-links">{sourced("Check Ocean Green 4/128 on Flipkart",ocean)}{sourced("Check Charcoal Black 8/128 on Flipkart",black)}{sourced("Search on Amazon","https://www.amazon.in/s?k=Motorola+Moto+G34+5G+India")}</div><p>Dated Flipkart store price: ₹14,999 for Charcoal Black 8/128 GB (MTAILMODEECOM, 5 Dec 2026 IST), not a checkout quote. A separate Ocean Green 4/128 GB listing showed ₹11,999 on the same date and was out of stock at that check. No checkout PIN was verified.</p><details><summary>Historical launch prices in India</summary><p>₹10,999 (4/128 GB) and ₹11,999 (8/128 GB), announced on 9 January 2024; first sale 17 January. {sourced("India launch release",launch)}.</p></details></section>'
    a=s.index('<section id="india-phone-evidence-audit">')
    start=s.index('<div class="cw-spec-sheet">',a)
    tile_start=s.index('<div class="spec-tiles">',start)
    tile_end=s.index('<div class="spec-sheet">',tile_start)
    fold='<section id="india-phone-evidence-audit" class="cw-final-section review-box"><h2>Full India specifications and sources</h2><details open><summary>Specifications by category</summary>'
    t=s[:a]+fold+s[start:tile_start]+s[tile_end:]
    t=replace_once(replace_once(t,h,overview+decision+price),section(s,"buyer-verdict"),"")
    end=t.index("</section></main>")
    rivals='<section class="cw-final-section review-box" id="buyer-comparison"><h2>Compare two alternatives</h2><ul><li><a href="/phones/under-15000/moto-g45-5g/">Moto G45 5G</a> if you want similar stereo audio with a different Snapdragon chip. <a href="https://www.motorola.in/smartphones-moto-g-45-5g/p?skuId=536">Motorola India specifications</a>.</li><li><a href="/phones/under-15000/iqoo-z10-lite-5g/">iQOO Z10 Lite 5G</a> if a larger listed battery matters more than stereo audio. <a href="https://www.iqoo.com/in/products/param/z10-lite">iQOO India specifications</a>.</li></ul></section>'
    box=f'<section class="cw-final-section review-box"><h2>Box contents, software and protection</h2><p id="box-and-protection">The Ocean Green listing includes the charger, cable, SIM tool and guides. IP52 covers limited dust and tilted drip testing, not immersion.</p><div id="buyer-faq"><h3>Buyer FAQ</h3>'
    box+=faq("How fast can the included charger charge this phone?",f'The {sourced("exact Ocean Green listing",ocean)} lists a 20 W adapter but an 18 W phone input limit.')
    box+=faq("Can I use two SIMs and a microSD card?",f'Not at the same time on the reviewed pack. {sourced("The Ocean Green listing",ocean)} specifies a hybrid slot.')
    box+=faq("Did this model get Android 15?",f'{sourced("Motorola India support",updates)} publishes its Android 15 update guide for the G34 5G. Check the version installed on the specific unit you receive.')
    box+="</div></section>"
    return t[:end]+"</details></section>"+rivals+box+t[end+len("</section>"):]


TRANSFORMS = {
    "lava-shark-2-5g": shark,
    "karbonn-rebel-4g": rebel,
    "poco-c85-5g": c85,
    "lava-virat-v1-5g": virat,
    "moto-g34-5g": g34,
}

"""Reusable buyer checks, printed tables and the 55-inch editorial page."""
from string import Template

from . import A, CARTON, DATA, DATE, F, MODEL, ROOT, SKU, TOOLS, dims, distance_ft, link, table
from . import forms


def sketch(p, key, alt, height, note=''):
    caption = p.t('Sketch, not to scale.', 'सांकेतिक चित्र है। माप के अनुपात में नहीं है।')
    return f'<figure>{p.diagram(key, alt, height)}<figcaption>{caption} {note}</figcaption></figure>'


def distances(p):
    t = p.t
    cinema, mixed, minimum = distance_ft(DATA['size'])
    unit = t('ft', 'फ़ुट')
    alt = f'40° · {cinema:.1f} {unit}, 30° · {mixed:.1f} {unit}, 4K · {minimum:.1f} {unit}'
    sizes = DATA['tools']['sizes'] if p.tool else [DATA['size']]
    grid = table([t('Size','साइज़'),t('Films','फ़िल्म')+' 40°',t('Mixed','रोज़')+' 30°', t('4K min.','4K न्यूनतम')],
                 [[f'{s}″'] + [f'{x:.1f} {unit}' for x in distance_ft(s)] for s in sizes])
    explain = t('Measure from your eyes to the screen. Subtract the sofa, pillow and wall gaps if you only know the room length.',
                'आँखों से स्क्रीन तक नापें। सिर्फ़ कमरे की लंबाई पता हो तो सोफ़े, तकिये और स्क्रीन के पीछे की जगह घटाएँ।')
    examples = t('Example rooms in feet, not standards — bedroom 10×12, main bedroom 12×14, hall 12×15 or 12×16.',
                 'मिसाल के लिए छोटा बेडरूम 10×12, बड़ा 12×14 और हॉल 12×15 या 12×16 फ़ुट हो सकता है। असली दूरी खुद नापें।')
    method = t('For a 16:9 diagonal D in inches, width ≈ 0.8716D and height ≈ 0.4903D. Divide half the width by tan(20°) or tan(15°) for cinema or general use. The 4K minimum is 1.5 × height. A little beyond 30° distance is still usable. The 12% margin is our preference, not a safety limit.',
               '16:9 स्क्रीन में D इंच के लिए चौड़ाई लगभग 0.8716D और ऊँचाई 0.4903D है। आधी चौड़ाई को tan(20°) या tan(15°) से भाग दें। 4K की न्यूनतम दूरी ऊँचाई की 1.5 गुना है। 30° वाली दूरी से 12% आगे तक ठीक मानना हमारा सुझाव है।')
    image = '' if p.tool else sketch(p,'seat',alt,230)
    return (f'<p>{explain}</p><div class="pair">{image}{forms.seat(p)}</div>' + grid +
            f'<details><summary>{t("How to measure your room","कमरा कैसे नापें")}</summary><p>{examples}</p><p>{method}</p></details>'
            + p.refs('angles','min4k') + p.more('distance'))


def light(p):
    t = p.t
    grid = table([t('Surface','सतह'), t('Try this','क्या करें')], [
        (t('White / cream','सफ़ेद या क्रीम'),t('Light bounces back. Try a grey, matte backdrop.', 'रोशनी लौट सकती है। पीछे मैट स्लेटी परदा आज़माएँ।')),
        (t('Grey / black','स्लेटी या काली'),t('Neutral matte paint limits glare. Keep lamps out of the reflection.', 'मैट रंग रखें। लैंप का अक्स स्क्रीन पर न पड़े।')),
        (t('Strong colours','चटख रंग'),t('Red, orange, blue or green can shift how white looks. Try those colours on another wall.', 'लाल, नारंगी, नीले या हरे के पास सफ़ेद रंग बदला लग सकता है। चटख रंग दूसरी दीवार पर रखें।'))])
    note = t('Smartprix saw reflections on its glossy 55″ unit. Sony lists no finish or peak brightness. Try a side window. At night, use a dim, neutral 6500 K light behind the TV if you prefer. Avoid changing RGB colours while judging skin tones.',
             'Smartprix की 55 इंच स्क्रीन चमकदार थी और उस पर अक्स दिखा। Sony ने सतह या अधिकतम चमक नहीं बताई। खिड़की बगल में रखें। रात में चाहें तो पीछे हल्की 6500 K सफ़ेद रोशनी रखें। रंग जाँचते वक़्त बदलती RGB लाइट बंद रखें।')
    return f'<p>{note}</p>' + forms.wall(p) + grid + p.refs('review','sony','wall','light','bias') + p.more('light')


def delivery(p):
    t = p.t
    box = dims(CARTON['mm']) + ' · ' + str(CARTON['kg']) + ' kg'
    if p.tool:
        carton = table([t('India model','भारत का मॉडल'), t('Carton W × H × D','चौड़ाई × ऊँचाई × गहराई'), 'kg'],
                       [(k, dims(v['mm']), v['kg']) for k,v in DATA['cartons'].items()])
    else:
        carton = f'<p class="number">{box}</p>'
    intro = t('Approximate packed size and gross weight. Carry upright, long edge horizontal. Never lay it flat or turn it on end. Use at least two people and follow the markings on the box.',
              'ये पैकिंग के साथ लगभग माप और वज़न हैं। डिब्बा सीधा रखें, लंबा किनारा नीचे रहे। न लिटाएँ, न छोटे किनारे पर खड़ा करें। कम से कम दो लोग उठाएँ और पैकिंग के निशान मानें।')
    example = t('Example lift floor 1100 × 1400 mm. The 55″ carton clears the depth. The 75″ carton is longer than the entire floor diagonal. Entry and turns still need a check.',
                '1100 × 1400 mm की लिफ़्ट के फ़र्श पर 55 इंच का डिब्बा गहराई में आ सकता है। 75 इंच का डिब्बा तो पूरे विकर्ण से भी लंबा है। दरवाज़ा और मोड़ अलग से जाँचें।')
    note = t('Measure in mm between obstructions. Check doors edge-first against thickness and height. We rotate the whole footprint, flag gaps below 50 mm and leave turns to the delivery team. Aim for 5–10 cm spare. A fit on paper cannot guarantee delivery.',
             'रुकावटों के बीच खाली जगह mm में भरें। दरवाज़े से पतला किनारा पहले जाएगा। गहराई और ऊँचाई भी नापें। हिसाब में डिब्बे की मोटाई शामिल है। 50 mm से कम अंतर पर चेतावनी मिलेगी। 5–10 सेमी जगह छोड़ें। डिलीवरी की गारंटी नहीं है।')
    team = t('Show the delivery team','डिलीवरी टीम को दिखाएँ')
    checklist = t('Share the box size, floor, lift load limit and photos of turns. Confirm who carries upstairs, fees and slot. For a house, check gates and stair landings. Leave balcony access to a professional survey. If a car cannot hold the box upright and secured, book delivery.',
                  'डिब्बे का नाप, मंज़िल, लिफ़्ट की भार सीमा और मोड़ की फोटो दिखाएँ। ऊपर कौन लाएगा, कितना लगेगा और समय पक्का करें। मकान में गेट और सीढ़ी का मोड़ नापें। बालकनी का रास्ता विशेषज्ञ से जँचवाएँ। गाड़ी में डिब्बा सीधा न बँध सके तो डिलीवरी लें।')
    return (carton + f'<p>{intro}</p><div class="pair">' + sketch(p,'route',example,284)
            + f'<div><b>{example}</b><p>{note}</p></div></div>' + forms.route(p)
            + f'<aside><strong>{team}</strong><p>{checklist}</p></aside>'
            + p.refs('sony','move','carry','lift') + p.more('delivery'))


def handover(p):
    t = p.t
    return ('<ol><li>' + t('Save the order terms and photograph the seal and box serial. Check for crushed corners before accepting.',
                            'ऑर्डर की शर्तें सेव करें। सील, कोनों और सीरियल नंबर की फोटो लें।') +
            '</li><li>' + t('With Flipkart Open Box Delivery, inspect with the executive before the acceptance OTP. Decline damage, missing parts or a wrong model. For engineer-only orders, leave it sealed until the authorised visit.',
                           'Flipkart ओपन बॉक्स हो तो स्वीकृति वाला OTP देने से पहले डिलीवरी वाले के सामने जाँचें। टूटे, अधूरे या गलत सामान को मना करें। इंजीनियर के सामने खोलने का नियम हो तो सील न तोड़ें।') +
            '</li><li>' + t('Match box and TV serials and check the screen for cracks when opened. This listing says 7-day brand support. Replacement in 7 days from delivery or installation applies only where those terms are offered. Use authorised installation when required.',
                           'खुलने पर डिब्बे और TV का सीरियल मिलाएँ और पैनल में दरार देखें। इस लिस्टिंग में 7 दिन का ब्रांड सपोर्ट है। डिलीवरी या इंस्टॉलेशन से 7 दिन में बदलाव तभी मिलेगा जब ऑर्डर में हो। जहाँ ज़रूरी हो, ब्रांड से ही लगवाएँ।') +
            '</li></ol>' + p.refs('obd','swap','fk'))


def install(p):
    t = p.t
    box = t('Sony lists the voice remote, batteries, power cord and guides. No tabletop stand is listed for this 55″ size. The bracket is optional. Ask for the actual stand footprint and soundbar clearance in writing.',
            'Sony की सूची में वॉइस रिमोट, बैटरी, पावर केबल और गाइड हैं। इस 55 इंच के साथ टेबल स्टैंड सूची में नहीं है। ब्रैकेट अलग है। स्टैंड के पैरों का माप और साउंडबार की जगह लिखित में पूछें।')
    work = t('For VESA 300 × 300 mm and M6 hardware, have a qualified installer verify screw length and anchors. Sony’s general guide asks for a wall supporting at least 4× TV weight. Include the bracket load and follow stricter kit instructions. Solid brick or concrete still needs checking. Hollow brick, AAC and gypsum may need reinforcement.',
             'VESA 300 × 300 mm और M6 के लिए स्क्रू की लंबाई व एंकर इंस्टॉलर तय करे। Sony की सामान्य गाइड में दीवार TV का कम से कम 4 गुना वज़न संभाल सके। ब्रैकेट का भार और किट की शर्तें भी देखें। पक्की ईंट या RCC जँचवाएँ। खोखली ईंट, AAC या जिप्सम में मज़बूती बढ़ानी पड़ सकती है।')
    safety = t('Scan for hidden wiring and pipes. Switch off and verify isolation before drilling. Keep vents open. Sony’s wall example leaves 30 cm above and 10 cm each side and below. Follow the setup guide. Never enclose it in a sealed cabinet.',
               'छिपे तार और पाइप स्कैन कराएँ। ड्रिल से पहले बिजली बंद कराकर जाँचें। हवा का रास्ता खुला रखें। Sony के उदाहरण में ऊपर 30 सेमी, दोनों तरफ़ और नीचे 10 सेमी हैं। अपनी गाइड देखें। बंद कैबिनेट में न रखें।')
    tip = t('On a stand, anchor the TV and furniture to the wall to prevent tip-over, especially around children. Keep the socket accessible and HDMI 3 clear for eARC.',
            'स्टैंड पर TV और फ़र्नीचर दोनों दीवार से बाँधें ताकि बच्चों पर न गिरें। सॉकेट तक पहुँच और HDMI 3 के तार की जगह छोड़ें।')
    grid = table([t('Store','दुकान'), t('Before paying','पैसे देने से पहले')],[
        (p.source('fk'), t('The page offers authorised installation but its demo note rules out an on-site visit. Get written terms.', 'एक ही पेज पर अधिकृत फिटिंग भी है और डेमो में घर आने से इनकार भी। लिखित में पूछें।')),
        (p.source('croma'), t('Croma coordinates with the brand. Confirm fees.', 'Croma ब्रांड से बात कराएगा। खर्च पूछें।')),
        (link('#tv-detail-retailers','Amazon') if not p.tool else link(p.prefix + MODEL + '#tv-detail-retailers','Amazon'),
         t('Check the PIN, price, unboxing and installer at checkout.', 'PIN पर दाम, बॉक्स खोलने का नियम और फिटिंग पूछें।')),
        (p.source('rd')+' / '+p.source('vj'), t('Confirm bracket, fitting and demo separately.', 'ब्रैकेट, फिटिंग और डेमो का खर्च अलग पूछें।')),
        (p.source('warranty')+' / '+p.source('charge'), t('Sony’s two service tables disagree on the wall fee for this size. No charge is assumed.', 'Sony की दो सूचियों में इस साइज़ के लिए अलग फीस हैं। हिसाब में कोई फीस पहले से नहीं जोड़ी।'))])
    return (f'<p>{box}</p><p>{work}</p><aside class="warn"><strong>{safety}</strong><p>{tip}</p></aside>'
            + grid + p.refs('sony','ref','air','stud','drill','anchor') + p.more('install'))


def voltage(p):
    t = p.t
    grid = table([t('Supply','सप्लाई'), t('What to verify','क्या जाँचें')],[
        ('110–240 V AC · 50/60 Hz', t('Check the actual supply against the rating.', 'असली वोल्टेज को तय सीमा से मिलाएँ।')),
        (t('Dips or flicker','वोल्टेज गिरना'),t('Have an electrician measure first. A stabilizer regulates voltage within its own limits.', 'पहले इलेक्ट्रीशियन से नाप कराएँ। स्टेबलाइज़र अपनी सीमा में वोल्टेज संभालता है।')),
        (t('Spikes','अचानक तेज़ वोल्टेज'),t('Ask about earthing and surge protection.', 'अर्थिंग और सर्ज सुरक्षा की जाँच कराएँ।'))])
    note = t('Sony excludes damage from improper voltage, spikes and dips. Stabilizer maker V-Guard describes regulation as a protective feature. A wide input rating alone cannot rule out spikes.',
             'गलत वोल्टेज, सर्ज या गिरावट से हुए नुकसान को Sony कवर नहीं करता। V-Guard अपने स्टेबलाइज़र में वोल्टेज नियंत्रण बताता है। चौड़ी इनपुट सीमा से सर्ज सुरक्षा तय नहीं होती।')
    return grid + forms.voltage(p) + f'<p>{note}</p>' + p.refs('sony','warranty','power','surge','reg') + p.more('voltage')


def energy(p):
    t = p.t
    units = F['annual_kwh']
    rows = [[t('BEE label','BEE लेबल'), f'{F["stars"]} ★ · {units} kWh/' + t('year','वर्ष')],
            [t('Standby','स्टैंडबाय'), f'{F["standby_w"]} W'],
            [t('At ₹8 per unit','₹8 प्रति यूनिट पर'),f'₹{units*A["example_tariff"]:,.2f} / '+t('year','वर्ष')]]
    note = t('Vijaydigital shows this label for K-55XR35M2. Check yours. Sony gives no typical wattage. Change the illustrative tariff to your bill rate.',
             'Vijaydigital पर इसी मॉडल का लेबल है। अपना लेबल मिलाएँ। Sony ने सामान्य इस्तेमाल के वॉट नहीं बताए। उदाहरण की दर बदलकर अपने बिल वाली दर भरें।')
    method = t('BEE uses 6 h on, 12 h standby and 6 h off. We subtract standby energy from the label, scale the balance by your hours and add your standby use. Remaining hours are off. Brightness, tariffs and usage change the bill. Five years assumes an unchanged tariff.',
               'BEE में 6 घंटे चालू, 12 स्टैंडबाय और 6 बंद हैं। लेबल की यूनिट से स्टैंडबाय घटाकर बाकी को आपके घंटों के हिसाब से बदलते हैं। फिर आपका स्टैंडबाय जोड़ते हैं। बाकी समय बंद है। चमक और दर से बिल बदलता है। पाँच साल की दर एक ही मानी है।')
    return (f'<p>{note}</p>' + table([t('Basis','आधार'), SKU],rows) + forms.energy(p) +
            f'<details><summary>{t("How hours change the bill","घंटे बदलने से बिल कैसे बदलेगा")}</summary><p>{method}</p></details>'
            + p.refs('label','vj','energy','sony') + p.more('energy'))


def budget(p):
    t = p.t
    return ('<h3>' + t('What will five years cost?', 'पाँच साल में कितना लगेगा?') + '</h3><p>' +
            t('Enter each extra only once. Enter 0 for anything included or skipped. Blank means unknown. This uses the tariff and hours above. Setup covers the mount, labour, cables and protection.',
              'अलग खर्च एक बार ही भरें। शामिल या न ली गई चीज़ में 0 लिखें। खाली का मतलब अभी पता नहीं। ऊपर वाली दर और घंटे लगेंगे। फिटिंग में ब्रैकेट, मज़दूरी, तार और सुरक्षा शामिल हैं।') +
            '</p>' + forms.cost(p) + '<noscript><p>' +
            t('Add TV, delivery, setup and fees, then add five times your yearly bill.', 'TV, डिलीवरी, फिटिंग और शुल्क में सालाना बिल का पाँच गुना जोड़ें।') + '</p></noscript>')


def screens(p, routes):
    t = p.t
    pc = p.tool == 'pc'
    options = [('all', t('All checked models','सभी जाँचे मॉडल')), ('fast','4K120+')]
    if pc:
        options += [('144','4K144'),('text',t('Verified 4:4:4','पुष्ट 4:4:4')), ('lcd',t('Non-OLED','OLED के अलावा'))]
    else:
        options += [('ports', t('4K120 + numbered VRR','4K120 और VRR पोर्ट नंबर')), ('four',t('Four VRR inputs','चार VRR पोर्ट'))]
    picker = forms.select('need',t('Filter by need','अपनी ज़रूरत चुनें'),options)
    records = DATA['tools']['screens']
    rows, tags = [], []
    for r in records:
        checks = []
        if r['uhd'] >= 120:
            checks.append('fast')
            if r['vrr']:
                checks.append('ports')
        if r['uhd'] >= 144:
            checks.append('144')
        if r['vrr'] and len(r['vrr']) == 4:
            checks.append('four')
        if r['panel'] != 'OLED':
            checks.append('lcd')
        ports = ', '.join(map(str,r['vrr'] or [])) or t('Unlisted','सूची में नहीं')
        label = link(routes[r['code']], r['code']) + '<br>' + p.source(r['source'])
        if r.get('signal'):
            label += ' · ' + p.source(r['signal'])
        rows.append((label, str(r['native'])+' Hz', str(r['uhd'])+' Hz',r['panel'] if pc else ports))
        tags.append(' '.join(checks))
    grid = table([t('Model','मॉडल'),t('Native','पैनल'),t('4K input','4K इनपुट'),t('Panel','स्क्रीन') if pc else 'VRR · HDMI'],rows)
    for flags in tags:
        grid = grid.replace('<tr><th scope="row">',f'<tr data-checks="{flags}"><th scope="row">',1)
    note = t('Only reviewed India signals appear here. An unlisted port is unknown. Other catalogue entries have not been checked for this tool.',
             'यहाँ भारत के उन्हीं मॉडलों को लिया है जिनके सिग्नल जाँचे हैं। पोर्ट नंबर नहीं लिखा है तो उस पोर्ट की पुष्टि बाक़ी है।')
    if pc:
        note += t(' No exact 4:4:4 text test is verified for this group. OLED can retain static desktop elements with prolonged use.',
                  ' यहाँ किसी मॉडल के लिए 4:4:4 टेक्स्ट की जाँच पक्की नहीं है। OLED पर लंबे समय तक स्थिर टास्कबार का निशान रह सकता है।')
    return (f'<form hidden class="screen-filter">{picker}<output aria-live="polite"></output></form>' + grid +
            f'<p>{note}</p>' + (p.refs('chroma','burn') if pc else p.refs('play','lag')))


def standalone(p, routes):
    t, key = p.t, p.tool
    builders = {'distance': distances, 'delivery': delivery, 'light': light, 'voltage': voltage, 'energy': energy}
    if key in builders:
        body = builders[key](p)
    elif key == 'install':
        body = handover(p) + install(p) + '<h2>' + t(*TOOLS['energy']) + '</h2>' + energy(p) + budget(p)
    else:
        body = screens(p, routes)
    title = t(*TOOLS[key])
    example = {'delivery': 'Sony XR35M2', 'distance': '16:9', 'pc': 'HDMI', 'gaming': 'HDMI'}.get(key, SKU)
    back = link(p.prefix+MODEL,t('Back to the Sony 55″ guide','Sony 55 इंच की गाइड पर लौटें'))
    return (f'<article><header class="tool-head"><p class="kicker">{example} · {DATE}</p><h1>{title}</h1>{back}</header>'
            f'<section class="sheet">{body}</section></article>')


def specs(p):
    t = p.t
    absent = t('Not published by the maker', 'कंपनी ने नहीं बताया')
    rows = [
        (t('India model','भारत का मॉडल'), f'{F["sku"]} · {F["year"]} · {DATA["size"]}″ ({F["measured_in"]}″ / {F["diagonal_cm"]} cm)', 'sony xr'),
        (t('Panel','पैनल'), F['panel'] + ' · ' + ' × '.join(map(str, F['resolution'])) + ' · ' + t(F['dimming'],'फ़्रेम डिमिंग'), 'sony'),
        ('HDR · XR', ', '.join(F['hdr']) + ' · ' + ', '.join(F['ai']), 'sony'),
        (t('Native / 4K input','नेटिव / 4K इनपुट'), f'{F["native_hz"]} Hz / ' + ', '.join(map(str,F['uhd_hz'])) + ' Hz', 'sony'),
        ('HDMI · VRR · ALLM', f'1–{F["hdmi"]} · eARC/ARC → HDMI {F["earc"]}', 'ref sony'),
        (t('VRR type / limit','VRR प्रकार / सीमा'), 'FreeSync, G-Sync, Hz · ' + absent, 'sony'),
        (t('PC / 4:4:4','PC / 4:4:4'), F['pc_mode'] + ' · 4:4:4 / ' + t('lag','देरी') + ' · ' + absent, 'sony'),
        (t('Audio','आवाज़'), f'{F["drivers"]} × ' + t('full range','फ़ुल रेंज') + f' · {F["speakers_w"]} W · ' + ' / '.join(F['sound']), 'sony'),
        (t('Connections','कनेक्शन'), 'USB 3.0 + USB 2.0 · ' + t('Optical','ऑप्टिकल') + ' × 1 · 3.5 mm ' + t('unlisted','दर्ज नहीं'), 'ref sony'),
        (t('System','सिस्टम'), F['interface'] + ' / ' + F['os'] + ' · ' + ', '.join(F['casting']), 'sony'),
        (t('Promised OS years','OS अपडेट के साल'), absent, 'sony'),
        (t('Network','नेटवर्क'), f'{F["wifi"]} · 2.4/5 GHz · LAN × {F["lan"]} · Bluetooth {F["bluetooth"]} {F["bt_audio"]}', 'sony'),
        (t('Without stand','स्टैंड के बिना'), dims(F['body_mm']) + f' · {F["body_kg"]} kg', 'sony'),
        (t('With stand / feet','स्टैंड और पैरों का माप'), absent, 'sony'),
        (t('Carton','डिब्बा'), dims(CARTON['mm']) + f' · {CARTON["kg"]} kg', 'sony'),
        (t('Mount','फिटिंग'), 'VESA ' + dims(F['vesa_mm']) + ' · ' + F['screw'], 'sony ref'),
        (t('Power','बिजली'), '–'.join(map(str,F['ac_v'])) + ' V AC · 50/60 Hz · ' + str(F['standby_w']) + ' W ' + t('standby','स्टैंडबाय'), 'sony'),
        (t('Label','लेबल'), f'{F["stars"]} ★ · {F["annual_kwh"]} kWh/' + t('year','साल'), 'vj label'),
    ]
    return table([t('Feature','खूबी'), SKU, t('Source','स्रोत')],
                 [(a,b,' · '.join(p.source(k) for k in keys.split())) for a,b,keys in rows])


def questions(p):
    t = p.t
    items = [
        (t('Will my yellow AV lead work?', 'पुराने बॉक्स की पीली पिन लगेगी?'),
         t('No composite input. Ask your operator for HDMI.', 'सीधे नहीं। ऑपरेटर से HDMI वाला बॉक्स माँगें।'),'sony'),
        (t('Can I listen without disturbing others?', 'रात में दूसरों को जगाए बिना कैसे सुनें?'),
         t('Pair compatible Bluetooth A2DP headphones. Sony does not list a wired jack.', 'Bluetooth A2DP हेडफ़ोन जोड़ें। तार वाला जैक सूची में नहीं है।'),'sony'),
        (t('Can HDMI 3 take a console?', 'HDMI 3 पर कंसोल चलेगा?'),
         t('Yes, up to 4K120 when the soundbar is disconnected.', 'हाँ, साउंडबार हटाकर 4K120 तक।'),'ref'),
        (t('Can I record TV on a USB drive?', 'USB ड्राइव पर रिकॉर्डिंग कर सकते हैं?'),
         t('Sony lists USB playback but no USB HDD recording.', 'USB से वीडियो देख सकते हैं। USB HDD रिकॉर्डिंग नहीं है।'),'sony')]
    return ''.join(f'<details><summary>{q}</summary><p>{a} {p.source(s)}</p></details>' for q,a,s in items)


def guide(p, shopping):
    from python.tv_dated_prices import format_tv_price
    from python.tv_retailer_quotes import retailer_quotes

    t = p.t
    quotes = retailer_quotes(DATA)
    prices = []
    for entry in DATA['prices']:
        key, amount = entry['source'], entry['inr']
        checked = DATA['sources'][key]['checked']
        if key == 'fk':
            # The catalogue retains the exact model and affiliate gate.
            if not quotes.get('flipkart_price'):
                continue
            prices.append((link(quotes['flipkart'], 'Flipkart', rel='sponsored nofollow'),
                           '₹' + format_tv_price(quotes['flipkart_price']), quotes['date']))
        else:
            prices.append((p.source(key), '₹' + format_tv_price(amount), checked))
    def art(kind, height, label):
        return (f'<img width="1440" height="{height}" class="old-art" loading="lazy" decoding="async" '
                f'src="/assets/tv-illustrations/sony-k-55xr35m2-{kind}-{p.lang}.webp" alt="{label}">')
    remaining = len(set(F['hdmi_120']) - {F['earc']})
    game = table([t('Source','उपकरण'),t('Input','इनपुट'), t('With eARC','eARC के साथ')], [
        ('PS5 / Xbox Series X', '4K120 ✓', f'{remaining} HDMI · 1, 2, 4'),
        ('PC', '4K144 ✗', t('Not listed','सूची में नहीं')),
        (t('Casual games','सामान्य गेम'), '4K60 ✓', t('Compatible sources','सही उपकरण ज़रूरी'))])
    title = t('Checked against exact India sources', 'भारत वाले मॉडल के स्रोत जाँचे')
    page = Template((ROOT / f'page-{p.lang}.inc').read_text(encoding='utf-8'))
    return page.substitute(
        date=f'<time datetime="{DATE}" title="{title}">{DATE}</time>', sku=F['sku'],
        body=p.diagram('body', dims(F['body_mm']),302), sony=p.source('sony'), tcl=p.source('tcl'), oled=p.source('oled'),
        distance=distances(p), bedRefs=p.refs('seat','tilt','sony','sleep'), light=light(p), delivery=delivery(p),
        handover=handover(p), install=install(p), cabinet=forms.cabinet(p),
        fitArt=art('fit',1768,t('Fitting sketch','फिटिंग का सांकेतिक चित्र')), voltage=voltage(p),
        ports=p.diagram('ports','HDMI 1–4 · 4K120 · HDMI 3 eARC',148), gameTable=game,
        gameRefs=p.refs('sony','ref','play','review','dlg'), gamingTool=p.more('gaming'),
        pcRefs=p.refs('sony','chroma','lag','burn'), pcTool=p.more('pc'),
        aiRefs=p.refs('xr','ref'), dthRefs=p.refs('sony','s25','dth','net'), soundRefs=p.refs('sony','ref','audio'),
        energy=energy(p), shopping=shopping, prices=table([t('Store','दुकान'), t('Listed price','दर्ज दाम'), t('Checked','जाँच')], prices),
        warranty=p.source('warranty'), budget=budget(p),
        installed=(ROOT / f'cost-{p.lang}.inc').read_text(encoding='utf-8'), testRefs=p.refs('uniform','review','tcl'),
        specs=specs(p), specArt=art('specs',2016,t('Specification sketch','स्पेसिफ़िकेशन का चित्र')), faq=questions(p))

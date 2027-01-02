"""Progressive enhancements. Static figures and reference tables live outside forms."""
from html import escape
from . import A, CARTON, DATA, F, SKU


def field(name, label, *, unit='', default='', minimum=0, maximum=100000, optional=False):
    required = '' if optional else ' required'
    limits = f' min="{minimum}"' + (f' max="{maximum}"' if maximum != 100000 else '')
    preset = f' value="{default}"' if default != '' else ''
    return (f'<label>{label}{(" · " + unit) if unit else ""}'
            f'<input type="number" name="{name}"{limits}{preset}'
            f' inputmode="decimal" step="0.01"{required}></label>')


def select(name, label, options):
    choices = ''.join(f'<option value="{escape(str(v))}">{s}</option>' for v, s in options)
    return f'<label>{label}<select name="{name}">{choices}</select></label>'


def form(p, name, fields, action, **settings):
    data = ''.join(f' data-{k}="{escape(str(v))}"' for k, v in settings.items())
    return (f'<form hidden class="plan" data-plan="{name}" autocomplete="off"{data}>'
            f'<div class="fields">{fields}</div><div class="measure-buttons">'
            f'<button type="submit">{action}</button><button type="reset">{p.t("Reset","फिर से भरें")}</button></div>'
            '<output aria-live="polite"></output></form>')


def seat(p):
    t = p.t
    choices = DATA['tools']['sizes'] if p.tool else [DATA['size']]
    fields = select('size', t('Screen diagonal', 'स्क्रीन का साइज़'),
                    [(s, f'{s}″') for s in sorted(choices, key=lambda s: s != DATA['size'])])
    fields += select('unit', t('Distance unit','दूरी की इकाई'), [('ft', t('Feet','फ़ुट')), ('m',t('Metres','मीटर'))])
    fields += field('distance', t('Eyes to screen', 'आँखों से स्क्रीन तक'), minimum=0.01, maximum=100)
    fields += select('posture', t('How do you watch?', 'कैसे देखते हैं?'),
                     [('sit', t('Sitting up','बैठकर')), ('recline', t('Reclining','लेटकर'))])
    return form(p, 'distance', fields, t('Check my seat','दूरी जाँचें'),
                sizes=','.join(map(str, DATA['tools']['sizes'])))


def route(p):
    t = p.t
    cartons = DATA['cartons'] if p.tool else {SKU: CARTON}
    fields = select('box', t('Upright carton', 'सीधा डिब्बा'),
                    [(','.join(map(str, v['mm'])), k) for k, v in cartons.items()])
    fields += select('path', t('Carry by', 'किस रास्ते से'), [
        ('lift', t('Flat · lift', 'फ्लैट · लिफ़्ट')), ('stairs', t('Stairs · any home', 'सीढ़ी · फ्लैट या मकान')),
        ('level',t('Ground floor', 'ग्राउंड फ़्लोर')), ('car',t('Car pickup', 'अपनी गाड़ी'))])
    fields += field('floor', t('Floor, if known', 'मंज़िल, अगर पता हो'), maximum=300, optional=True)
    fields += select('turn', t('Any 90° turns?', '90° का कोई मोड़?'), [
        ('unknown',t('Need to check','देखना है')), ('yes',t('Yes','हाँ')), ('no',t('No','नहीं'))])
    for group, entries in [
        ('lift', [('liftDoor','Lift door width','लिफ़्ट के दरवाज़े की चौड़ाई'), ('liftHigh','Lift door height','लिफ़्ट के दरवाज़े की ऊँचाई'),
                  ('w','Inside width','अंदर की चौड़ाई'), ('d','Inside depth','अंदर की गहराई'), ('h','Inside height','अंदर की ऊँचाई')]),
        ('stairs', [('step','Clear stair width','सीढ़ी की खुली चौड़ाई'), ('landing','Landing width','लैंडिंग की चौड़ाई'),
                    ('landDeep','Landing depth','लैंडिंग की गहराई'), ('head','Stair headroom','सीढ़ी के ऊपर की खाली जगह')]),
        ('car', [('hatch','Hatch width','डिक्की का मुँह कितना चौड़ा है'), ('hatchHigh','Hatch height','डिक्की के मुँह की ऊँचाई'),
                 ('cargo','Cargo length','गाड़ी में खाली लंबाई'), ('cargoW','Cargo width','चौड़ाई'), ('roof','Cargo height','अंदर की ऊँचाई')]),
        ('any', [('door','Narrowest door width','सबसे सँकरे दरवाज़े की चौड़ाई'), ('high','Lowest door height','सबसे कम ऊँचाई वाला दरवाज़ा')])]:
        fields += f'<div class="subfields" data-path="{group}">' + ''.join(
            field(k, t(en, hi), unit='mm', minimum=1, optional=True) for k, en, hi in entries) + '</div>'
    return form(p, 'delivery', fields, t('Check the route','रास्ता जाँचें'), gap=A['planning_clearance_mm'])


def wall(p):
    t = p.t
    fields = select('colour', t('Wall behind TV','TV के पीछे की दीवार'), list(enumerate([
        t('White','सफ़ेद'), t('Cream','क्रीम'), t('Grey','स्लेटी'), t('Charcoal or black','गहरी स्लेटी या काली'),
        t('Red or orange','लाल या नारंगी'), t('Blue or green','नीली या हरी')])))
    fields += select('window', t('Main light','रोशनी'), list(enumerate([
        t('Window facing screen','सामने खिड़की'), t('Side window','बगल में खिड़की'), t('Mostly night','ज़्यादातर रात')])))
    return form(p, 'light', fields, t('Plan my wall','जगह चुनें'))


def voltage(p):
    t = p.t
    fields = ''.join(select(k, t(en, hi), [('?', t('Unsure','पता नहीं')), ('y', t('Yes','हाँ')), ('n', t('No','नहीं'))])
                     for k, en, hi in [('flicker','Lights flicker or fan slows?','बत्ती झपकती या पंखा धीमा होता है?'),
                                       ('cuts','Frequent outages?','बिजली बार-बार जाती है?'),
                                       ('backup','Inverter or generator?','इन्वर्टर या जनरेटर है?')])
    return form(p, 'voltage', fields, t('Check my supply','सलाह देखें'))


def energy(p):
    t = p.t
    controls = [field('tariff',t('Tariff per unit','प्रति यूनिट दर'),unit='₹',default=A['example_tariff'], maximum=1000),
                field('hours',t('TV on each day','रोज़ कितने घंटे चलेगा'),default=F['label_hours'][0],maximum=24),
                field('standby',t('Standby hours per day','रोज़ स्टैंडबाय के घंटे'),default=F['label_hours'][1],maximum=24)]
    return form(p, 'energy', ''.join(controls), t('Estimate my bill','बिल निकालें'),
                annual=F['annual_kwh'], watts=F['standby_w'], on=F['label_hours'][0],
                idle=F['label_hours'][1], years=A['years'], days=F['days'])


def cost(p):
    t = p.t
    items = [('tv','TV price','TV का दाम'), ('delivery','Delivery / floor charge','डिलीवरी और मंज़िल का खर्च'),
             ('mount','Stand or bracket','स्टैंड या ब्रैकेट'), ('labour','Fitting','फिटिंग'),
             ('cables','Cable and conduit','तार और पाइप'), ('protect','Optional power protection','बिजली से सुरक्षा, अगर ली'),
             ('fees','Card / EMI charges','कार्ड या EMI शुल्क')]
    fields = ''.join(field(k, t(en, hi), unit='₹', maximum=10000000, optional=True) for k, en, hi in items)
    return form(p, 'cost', fields, t('Add up my costs','कुल खर्च जोड़ें'), years=A['years'])


def cabinet(p):
    inputs = ''.join(field('m'+str(i), s, unit='cm', minimum=0.1, maximum=2000)
                     for i, s in enumerate(p.t(['Width','Height','Depth'], ['चौड़ाई','ऊँचाई','गहराई'])))
    return (f'<form hidden id="{p.lang}-cabinet" class="cabinet" data-locale="{p.lang}" '
            f'data-body="{",".join(map(str, F["body_mm"]))}" autocomplete="off">'
            f'<div class="fields">{inputs}</div><div class="measure-buttons"><button type="submit">'
            f'{p.t("Check the opening","जगह जाँचें")}</button><button type="reset">{p.t("Clear","हटाएँ")}</button></div>'
            '<output aria-live="polite"></output></form>')

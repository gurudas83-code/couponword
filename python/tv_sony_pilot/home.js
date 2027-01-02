/* All measurements stay in this tab. No URL parameters, network requests or storage. */
(() => {
  'use strict';
  const hi = document.documentElement.lang.startsWith('hi');
  const t = (en, hindi) => hi ? hindi : en;
  const money = new Intl.NumberFormat('en-IN', {style:'currency',currency:'INR',maximumFractionDigits:2});
  const rupees = n => money.format(n).replace(/\.00$/, '');
  const value = (f, key) => f.elements.namedItem(key).value;
  const num = (f, key) => value(f,key) === '' ? null : Number(value(f,key));
  const result = (f, status, text) => {
    const out = f.querySelector('output');
    out.dataset.status = status;
    out.textContent = text;
  };
  const ft = size => [20,15].map(a => size * .8716 / (24 * Math.tan(a * Math.PI / 180)))
    .concat(size * .4903 * 1.5 / 12);

  function distance(f) {
    const size = num(f,'size'), scale = value(f,'unit') === 'm' ? .3048 : 1;
    const [cinema, mixed, minimum] = ft(size);
    const d = num(f,'distance') / scale;
    const units = scale === 1 ? t(' ft',' फ़ुट') : t(' m',' मीटर');
    const show = n => (n * scale).toFixed(2) + units;
    const sizes = f.dataset.sizes.split(',').map(Number);
    const larger = sizes.find(n => n > size && ft(n)[1] >= d) || sizes.at(-1);
    let verdict = t('Ideal for mixed viewing or cinema.', 'रोज़ के शो और फ़िल्मों के लिए बढ़िया दूरी।');
    if (d < minimum) verdict = t('Too close for the 4K guide. Move back.', '4K के सुझाए न्यूनतम से पास हैं। थोड़ा पीछे जाएँ।');
    else if (d < cinema) verdict = t('Close but inside the 4K guide. Try fast camera moves first.', 'काफ़ी पास हैं। तेज़ सीन चलाकर देखें कि आँखें आराम से पूरी स्क्रीन देख पाती हैं।');
    else if (d > mixed) {
      verdict = d <= mixed * 1.12 ? t('OK for TV. Films may look smaller.', 'TV के लिए ठीक है। फ़िल्म छोटी लग सकती है।')
        : t('Far for this size. Move closer.', 'इस साइज़ के लिए दूर हैं। थोड़ा पास बैठें।');
      if (larger > size) verdict += t(' Also try ',' साथ में ') + larger + t('″.','″ भी देखें।');
    }
    const posture = value(f,'posture') === 'sit' ? t('Mark seated eye level.', 'बैठकर आँखों की ऊँचाई पर निशान लगाएँ।')
      : t('Mark your relaxed sightline from the pillow and test a downward tilt.', 'तकिये पर लेटकर जहाँ नज़र जाए वहाँ निशान लगाएँ। हल्का नीचे झुकाकर देखें।');
    result(f,'info', verdict + ' ' + posture + ' 40° → ' + show(cinema) + ' · 30° → ' + show(mixed) + ' · 4K ≥ ' + show(minimum));
  }

  // With the screen vertical, the footprint is L x B. A fit exists at a boundary
  // angle or where the two normalized projections cross (each is concave).
  function fits(L, B, w, d) {
    if (w <= 0 || d <= 0 || Math.hypot(L,B) > Math.hypot(w,d)) return false;
    if ((L <= w && B <= d) || (L <= d && B <= w)) return true;
    const a = Math.atan2(L*d - B*w, L*w - B*d);
    if (a <= 0 || a >= Math.PI/2) return false;
    const c = Math.cos(a), s = Math.sin(a);
    return L*c + B*s <= w + 1e-7 && L*s + B*c <= d + 1e-7;
  }

  function delivery(f) {
    const [L,H,B] = value(f,'box').split(',').map(Number);
    const mode = value(f,'path'), gap = Number(f.dataset.gap);
    const missing = [], tight = [], fail = [], notes = [];
    const n = name => num(f,name);
    function check(key, need) {
      const dim = n(key), tag = f.elements.namedItem(key).labels[0].firstChild.textContent.split(' ·')[0];
      if (dim === null) missing.push(tag);
      else if (dim < need) fail.push(tag + ' (−' + Math.ceil(need-dim) + ' mm)');
      else if (dim < need+gap) tight.push(tag);
    }
    if (mode === 'lift') {
      check('liftDoor',B); check('liftHigh',H); check('h',H);
      const w = n('w'), d = n('d'), label = t('Lift floor','लिफ़्ट का फ़र्श');
      if (w && d) {
        notes.push(t('Floor diagonal ≈ ','फ़र्श का विकर्ण ≈ ') + Math.round(Math.hypot(w,d)) + ' mm.');
        if (!fits(L,B,w,d)) fail.push(label);
        else if (!fits(L,B,w-gap,d-gap) || Math.max(w,d) < L) tight.push(label);
        else notes.push(t('Upright box fits the empty cabin on paper.', 'नाप से डिब्बा खाली लिफ़्ट में सीधा आ सकता है।'));
      } else missing.push(t('Lift width and depth','लिफ़्ट की चौड़ाई और गहराई'));
    }
    if (mode === 'stairs') {
      check('step',B); check('head',H);
      const w = n('landing'), d = n('landDeep');
      if (!w || !d) missing.push(t('Landing dimensions','लैंडिंग की लंबाई और चौड़ाई'));
      else if (!fits(L,B,w-gap,d-gap)) tight.push(t('Landing','लैंडिंग'));
      tight.push(t('Confirm stair slope and space for carriers','ढलान और उठाने वालों की जगह जाँचें'));
    }
    if (mode === 'car') {
      check('hatch',B); check('hatchHigh',H); check('cargo',L); check('cargoW',B); check('roof',H);
      notes.push(t('Ask the store to secure it upright. Use delivery if it cannot be restrained.',
                   'दुकान से डिब्बा सीधा बँधवाएँ। सुरक्षित न बँध सके तो डिलीवरी लें।'));
    }
    check('door',B); check('high',H);
    if (value(f,'turn') !== 'no') tight.push(t('Check the turn with the team','टीम के साथ मोड़ जाँचें'));
    if (n('floor') !== null) notes.push(t('Tell the seller your floor and confirm carry fees.','मंज़िल बताकर ऊपर पहुँचाने का खर्च पूछें।'));
    const status = fail.length ? 'no' : missing.length || tight.length ? 'check' : 'yes';
    let text = status === 'no' ? t('Unlikely to fit upright. Ask the seller for another route.', 'सीधा निकलना मुश्किल है। दुकान से दूसरा रास्ता तय करें।')
      : status === 'check' ? t('Measure before booking.', 'बुकिंग से पहले फिर नापें।')
      : t('Fits the straight clearances on paper. Confirm entry and space for people.', 'सीधे रास्ते के माप में जगह है। प्रवेश और लोगों की जगह भी जाँचें।');
    if (fail.length) text += ' ' + fail.join(' · ') + '.';
    if (missing.length) text += t(' Missing — ',' ये नाप बाक़ी हैं — ') + missing.join(', ') + '.';
    if (tight.length) text += t(' Check — ',' जाँचें — ') + tight.join(', ') + '.';
    result(f,status,[text,...notes].join(' '));
  }

  function light(f) {
    const wall = [
      t('White reflects light. Try a matte grey panel behind the TV.', 'सफ़ेद दीवार रोशनी लौटाती है। TV के पीछे मैट स्लेटी पैनल आज़माएँ।'),
      t('Cream may add a warm tint. Compare whites with a neutral backdrop.', 'क्रीम दीवार से सफ़ेद थोड़ा पीला लग सकता है। स्लेटी परदे से मिलाएँ।'),
      t('Keep the grey matte and neutral.', 'स्लेटी रंग मैट और बिना किसी दूसरे रंग की झलक वाला रखें।'),
      t('Dark matte paint reduces bounce. Add a dim neutral backlight if needed.', 'गहरे मैट रंग से रोशनी कम लौटेगी। ज़रूरत हो तो पीछे हल्की सफ़ेद रोशनी रखें।'),
      t('Move warm accent colours to a side wall. Check skin tones.', 'लाल या नारंगी रंग बगल में रखें। चेहरे का रंग जाँचें।'),
      t('Try a neutral curtain over the cool paint and compare white subtitles.', 'नीली या हरी दीवार पर स्लेटी परदा डालकर सफ़ेद सबटाइटल मिलाएँ।')
    ];
    const windows = [t('The glossy review unit reflected light. Move to a side wall or draw curtains.',
                       'रिव्यू में स्क्रीन पर चमक दिखी। बगल की दीवार चुनें या परदा खींचें।'),
                     t('Look for glare from the far end of the sofa.', 'सोफ़े के दूसरे कोने से चमक जाँचें।'),
                     t('Frame dimming acts across the screen. Check subtitles against black.', 'फ़्रेम डिमिंग पूरी स्क्रीन पर काम करती है। काले सीन में सबटाइटल देखें।')];
    result(f,'info',wall[num(f,'colour')]+' '+windows[num(f,'window')]);
  }

  function voltage(f) {
    const flicker = value(f,'flicker'), cuts = value(f,'cuts'), backup = value(f,'backup');
    if (flicker === 'y') return result(f,'no',t('Stop and get the wiring and voltage checked by an electrician. Discuss a stabilizer only after measurement.',
      'पहले इलेक्ट्रीशियन से वायरिंग और वोल्टेज जँचवाएँ। माप के बाद ही स्टेबलाइज़र चुनें।'));
    if (cuts === 'y' || backup === 'y') return result(f,'check',t('Have an electrician check transfer voltage, earthing and surge protection. A stabilizer cannot supply backup power.',
      'इलेक्ट्रीशियन से सप्लाई बदलते समय वोल्टेज, अर्थिंग और सर्ज सुरक्षा जँचवाएँ। स्टेबलाइज़र बैकअप नहीं देता।'));
    result(f,'info',[flicker,cuts,backup].includes('?') ? t('Get the supply measured before choosing protection.', 'सुरक्षा उपकरण खरीदने से पहले सप्लाई जँचवाएँ।')
      : t('Stable supply within the rating? An extra stabilizer is probably unnecessary. Check surge protection separately.',
          'सप्लाई तय सीमा में स्थिर है तो अलग स्टेबलाइज़र शायद न लगे। सर्ज से सुरक्षा अलग से जाँचें।'));
  }

  // BEE counts 6 h on + 12 h standby + 6 h off. Infer an effective on-mode
  // load for rescaling only. This is not a maker wattage or a measured load.
  function annual(f) {
    if (!f.checkValidity()) return null;
    const on = num(f,'hours'), standby = num(f,'standby');
    if (on + standby > 24) return null;
    const r = f.dataset, k = Number(r.days)/1000;
    const load = (Number(r.annual)/k - r.idle*r.watts)/r.on;
    const units = (on*load + standby*r.watts)*k;
    return [units, units*num(f,'tariff')];
  }
  function energy(f) {
    const a = annual(f);
    if (!a) return result(f,'no',t('On and standby hours together cannot exceed 24.', 'चलने और स्टैंडबाय के घंटे मिलाकर 24 से ज़्यादा नहीं हो सकते।'));
    result(f,'yes',a[0].toFixed(2) + t(' units/year · ',' यूनिट सालाना · ') + rupees(a[1]) + t(' per year · ',' सालाना · ')
      + rupees(a[1]*f.dataset.years) + t(' in five years.',' पाँच साल में।'));
  }
  function cost(f) {
    const fields = [...f.querySelectorAll('input')], missing = fields.filter(el=>el.value==='');
    const a = annual(document.querySelector('[data-plan="energy"]'));
    const total = keys => fields.filter(el=>keys.includes(el.name)).reduce((s,el)=>s+Math.round(Number(el.value)*100),0)/100;
    const install = ['mount','labour','cables','protect'];
    let text = missing.some(el=>install.includes(el.name)) ? '' : t('Setup ','फिटिंग और सामान ') + rupees(total(install)) + '. ';
    if (missing.length) return result(f,'check',text+t('Missing charges. Enter zero only if confirmed. ','बाक़ी शुल्क भरें। मुफ़्त होने पर ही शून्य लिखें। ')+missing.map(el=>el.labels[0].firstChild.textContent.split(' ·')[0]).join(', '));
    const now = total([...install,'tv','delivery','fees']);
    text += t('Upfront ','अभी ') + rupees(now);
    if (!a) return result(f,'check',text + t('. Check hours and tariff above.', '। ऊपर घंटे और दर जाँचें।'));
    const power = a[1]*f.dataset.years;
    result(f,'yes',text+t(' + electricity ',' + बिजली ')+rupees(power)+t(' = five-year estimate ',' = पाँच साल का अनुमान ')+rupees(now+power));
  }

  const tasks = {distance,delivery,light,voltage,energy,cost};
  for (const f of document.querySelectorAll('form[data-plan]')) {
    const key = f.dataset.plan;
    const clear = () => {
      result(f,'','');
      if (key === 'energy') {
        const budget = document.querySelector('[data-plan="cost"]');
        if (budget) result(budget,'','');
      }
      if (key === 'delivery') for (const block of f.querySelectorAll('[data-path]')) {
        block.hidden = !['any',value(f,'path')].includes(block.dataset.path);
        for (const el of block.querySelectorAll('input')) el.disabled = block.hidden;
      }
    };
    f.addEventListener('input',clear);
    f.addEventListener('reset',()=>queueMicrotask(clear));
    f.addEventListener('submit',event=>{event.preventDefault(); tasks[key](f);});
    clear();
    f.hidden = false;
  }
  for (const f of document.querySelectorAll('.screen-filter')) {
    const update = () => {
      const key = value(f,'need');
      let count = 0;
      for (const row of document.querySelectorAll('tr[data-checks]')) {
        row.hidden = key !== 'all' && !row.dataset.checks.split(' ').includes(key);
        if (!row.hidden) count++;
      }
      result(f,'info', count ? t('Matching screens · ','मिलते हुए मॉडल · ')+count : t('No verified matches.','किसी मॉडल की पुष्टि नहीं मिली।'));
    };
    f.addEventListener('change',update);
    f.addEventListener('submit',e=>e.preventDefault());
    f.hidden=false; update();
  }
  for (const form of document.querySelectorAll('.installed-cost,.cabinet')) form.hidden=false;
})();

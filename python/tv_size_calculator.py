#!/usr/bin/env python3
"""Publish the interactive TV-size calculator and responsive room preview."""
from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET

from python.category_research_pages import SITE, esc, doc, schema
from python.product_launch_prices import inr


ROUTE = "/tvs/tv-size-calculator/"


STYLE = r"""<style>
.tvcalc{max-width:1120px;margin:0 auto}.tvcalc-table{border-collapse:collapse;width:100%;margin:8px 0 16px}.tvcalc-table th,.tvcalc-table td{border-bottom:1px solid #e2e8f0;padding:8px;text-align:left}.tvcalc-grid{display:grid;grid-template-columns:minmax(280px,390px) minmax(0,1fr);gap:22px;align-items:start}.tvcalc-card{background:#fff;border:1px solid #dbe3ef;border-radius:20px;padding:20px;box-shadow:0 8px 24px #102a4312}.tvcalc-fields{display:grid;grid-template-columns:1fr 1fr;gap:12px}.tvcalc-fields label{font-weight:700;font-size:14px}.tvcalc-fields input,.tvcalc-fields select{width:100%;box-sizing:border-box;margin-top:6px;padding:11px;border:1px solid #cbd5e1;border-radius:10px;font:inherit}.tvcalc-result{margin-top:16px;padding:16px;border-radius:14px;background:#eef6ff;border:1px solid #bfdbfe}.tvcalc-result strong{font-size:30px;color:#075985}.tvcalc-note{font-size:13px;color:#475569}
.scene-shell{background:#0f172a;border-radius:20px;padding:12px;overflow:hidden}.room3d{--tv-w:44%;--tv-h:40%;--camera:0deg;position:relative;min-height:430px;overflow:hidden;border-radius:14px;background:#111827;perspective:900px}.room3d-inner{position:absolute;inset:0;transform-style:preserve-3d;transform:rotateY(var(--camera));transition:transform .35s ease}.room3d[data-view="top"] .room3d-inner{transform:rotateX(58deg) rotateY(var(--camera)) scale(1.05)}.back-wall{position:absolute;inset:0 12% 34%;background:linear-gradient(160deg,#e0f2fe,#f8fafc 55%,#cbd5e1);transform:translateZ(-140px)}.side-wall{position:absolute;top:0;bottom:34%;width:14%;background:linear-gradient(90deg,#cbd5e1,#94a3b8);transform-style:preserve-3d}.side-wall.left{left:0;transform:skewY(8deg) rotateY(65deg);transform-origin:right}.side-wall.right{right:0;transform:skewY(-8deg) rotateY(-65deg);transform-origin:left}.floor3d{position:absolute;left:-12%;right:-12%;bottom:-26%;height:62%;background:linear-gradient(160deg,#cbd5e1,#64748b);transform:rotateX(58deg);transform-origin:top}.wall-window{position:absolute;right:17%;top:11%;width:15%;height:21%;border:8px solid #fff;background:linear-gradient(135deg,#7dd3fc,#2563eb);box-shadow:0 8px 22px #0f172a22;z-index:2}.tv-frame{position:absolute;z-index:4;left:50%;top:27%;transform:translateX(-50%) translateZ(3px);width:var(--tv-w);height:var(--tv-h);background:#111827;border:7px solid #111827;border-radius:8px;box-shadow:0 15px 18px #0f172a55}.tv-screen{position:absolute;inset:3px;background:radial-gradient(circle at 72% 30%,#bae6fd,transparent 25%),linear-gradient(135deg,#0f172a,#0369a1 48%,#22d3ee);border-radius:3px}.tv-screen:after{content:"Coupon World";position:absolute;left:12%;top:40%;font-size:clamp(10px,1.5vw,18px);font-weight:800;color:#e0f2fe}.tv-size-badge{position:absolute;left:50%;top:12%;transform:translateX(-50%);background:#fef08a;color:#422006;border-radius:7px;padding:3px 8px;font-size:12px;font-weight:900;white-space:nowrap;z-index:4}.tv-stand{position:absolute;z-index:4;left:50%;top:calc(27% + var(--tv-h) + 6px);transform:translateX(-50%);width:18%;height:8px;background:#334155;border-radius:50%}.speaker{position:absolute;z-index:5;top:calc(27% + var(--tv-h) - 2%);width:24px;height:58px;background:linear-gradient(90deg,#111827,#475569,#0f172a);border-radius:7px;box-shadow:0 6px 8px #0f172a55}.speaker:after{content:"";position:absolute;left:6px;right:6px;top:11px;height:11px;border-radius:50%;background:#22d3ee;box-shadow:0 20px #0ea5e9}.speaker.left{left:calc(50% - var(--tv-w)/2 - 42px)}.speaker.right{right:calc(50% - var(--tv-w)/2 - 42px)}.sofa{position:absolute;z-index:6;left:29%;bottom:13%;width:42%;height:17%;background:#64748b;border-radius:22px 22px 8px 8px;box-shadow:0 12px 12px #0f172a55;transform:translateZ(45px)}.sofa:before{content:"";position:absolute;left:8%;right:8%;top:-25%;height:44%;background:#94a3b8;border-radius:20px}.person{position:absolute;bottom:17%;z-index:7;width:11%;height:24%;transform:translateZ(62px)}.person:before{content:"";position:absolute;left:28%;top:0;width:44%;aspect-ratio:1;border-radius:50%;background:#f7c59f;box-shadow:0 3px 0 #0f172a33}.person:after{content:"";position:absolute;left:17%;top:34%;width:66%;height:58%;border-radius:45% 45% 12% 12%;background:#2563eb;box-shadow:0 6px 0 #1e293b}.person.girl{left:37%}.person.girl:after{background:#db2777}.person.boy{left:49%}.person.child1{left:59%;width:8%;height:18%;bottom:17%}.person.child1:after{background:#f59e0b}.person.child2{left:67%;width:8%;height:18%;bottom:17%}.person.child2:after{background:#16a34a}.distance-line{position:absolute;z-index:8;left:39%;bottom:29%;width:22%;height:3px;background:#fbbf24;transform:translateZ(80px)}.distance-line:before,.distance-line:after{content:"";position:absolute;top:-5px;width:0;height:0;border-top:7px solid transparent;border-bottom:7px solid transparent}.distance-line:before{left:-1px;border-right:10px solid #fbbf24}.distance-line:after{right:-1px;border-left:10px solid #fbbf24}.distance-label{position:absolute;z-index:9;left:42%;bottom:31%;padding:4px 8px;border-radius:7px;background:#fef3c7;color:#78350f;font-size:12px;font-weight:800;transform:translateZ(85px)}.room-label{position:absolute;z-index:10;left:14px;bottom:14px;background:#ffffffd9;padding:8px 12px;border-radius:10px;font-size:13px;font-weight:700}
.tvcalc-fields select{border:1px solid #84a4af;border-radius:8px;font:inherit;padding:10px;min-height:46px;width:100%;color:#113a39;background:white}.tvcalc-card,.tvcalc-fields>*{min-width:0}.tvcalc-card input{min-width:0;max-width:100%}.tvcalc-card #camera{vertical-align:middle}.tvcalc-card button{min-height:46px;color:white;background:#09695c;padding:9px 16px;border:0;border-radius:10px;font:inherit;font-weight:700;margin-top:12px;cursor:pointer}.tvcalc-card .tvcalc-fields input{font-size:16px}.tvcalc-card .room3d[hidden]{display:none}.tvcalc .tvcalc-table{table-layout:fixed;overflow-wrap:anywhere}.tvcalc .tvcalc-table :is(td,th){white-space:normal}@media(max-width:760px){.tvcalc-grid{grid-template-columns:minmax(0,1fr)}.room3d{min-height:320px}.tvcalc-fields{grid-template-columns:1fr 1fr}}
</style>"""


SIZES = (32, 42, 43, 48, 50, 55, 65, 75, 85, 98)
SIZE_FACTOR = 0.62

SCRIPT = r"""<script>
(() => {
  const $ = (id) => document.getElementById(id);
  const sizes = __CW_SIZES__;
  const HI = document.documentElement.lang.startsWith('hi');
  const ft = HI ? 'फ़ुट' : 'ft', inch = HI ? 'इंच' : 'in';
  const scene = size => {
    const dx = $('wallW').valueAsNumber * 12, dy = $('wallH').valueAsNumber * 12;
    const d = $('distance').valueAsNumber + $('cw-inches').valueAsNumber / 12;
    $('room').style.setProperty('--tv-w', Math.min(76, size * 87.16 / dx) + '%');
    $('room').style.setProperty('--tv-h', Math.min(54, size * 49.03 / dy) + '%');
    $('tvSizeBadge').textContent = size + '″ TV';
    $('roomLabel').textContent = size + '″ TV • ' + Number(d.toFixed(3)) + ' ' + ft;
  };
  const mark = detail => document.dispatchEvent(new CustomEvent('cw-guide-result', {detail}));
  const calc = () => {
    const inputs = ['distance','wallW','wallH','roomWidth','roomHeight'].map($);
    const [feet, wallW, wallH, roomW, roomH] = inputs.map(el => el.valueAsNumber);
    const inches = $('cw-inches').valueAsNumber;
    const distance = feet + inches / 12;
    const invalid = inputs.find(el => !Number.isFinite(el.valueAsNumber) ||
      el.valueAsNumber < Number(el.min) || el.valueAsNumber > Number(el.max));
    const angles = document.querySelectorAll('[data-angle]');
    const referenceAngles = document.querySelectorAll('[data-reference-angle]');
    const stop = message => {
      $('recommended').textContent = '—';
      $('details').textContent = message;
      ['calcDistance','calcTarget','calcWallCap','calcChosen','tvSizeBadge','roomLabel','distanceLabel']
        .forEach(id => $(id).textContent = '—');
      $('compare-result').hidden = $('room').hidden = true;
      $('cw-listings').replaceChildren();
      $('camera').disabled = $('viewMode').disabled = true;
      referenceAngles.forEach(el => { el.textContent = '—'; });
      angles.forEach(el => {
        el.textContent = '—';
        el.nextElementSibling.nextElementSibling.textContent = '';
      });
    };
    if (invalid) {
      const label = invalid.closest('label').textContent.trim();
      return stop(label + (HI ? ' में सही नाप भरें ' : ' must be in range ') + invalid.min + '–' + invalid.max);
    }
    if (!Number.isInteger(inches) || inches < 0 || inches > 11 || distance > 40 || (inches && !Number.isInteger(feet))) {
      return stop(HI ? 'पूरे फ़ुट और 0–11 इंच भरें। दशमलव फ़ुट हो तो अतिरिक्त इंच 0 रखें। कुल दूरी 40 फ़ुट तक रखें।' : 'Enter whole feet plus 0–11 inches. Set extra inches to 0 for decimal feet. Maximum distance is 40 ft.');
    }
    if ($('cw-budget').validity.badInput || !$('cw-budget').validity.valid) {
      return stop(HI ? 'बजट पूरे रुपयों में भरें या खाली छोड़ें।' : 'Use whole rupees or leave the budget blank.');
    }
    if (wallW > roomW || wallH > roomH) {
      return stop(HI ? 'खाली दीवार की चौड़ाई और ऊँचाई कमरे के नाप से बड़ी नहीं हो सकती।' :
        'The available wall must be within the room width and height.');
    }
    const distanceIn = distance * 12;
    const target = distanceIn * __CW_FACTOR__;
    // Planning allowance, not a universal installation requirement.
    const wallCap = Math.min((wallW * 12 - 12) / 0.8716, (wallH * 12 - 16) / 0.4903);
    if (wallCap < sizes[0]) {
      return stop(HI ? 'इस खाली जगह और चुने गए मार्जिन में 32 इंच भी नहीं समाता। दीवार फिर नापें या छोटा मॉडल देखें।' :
        'Even 32 inches exceeds this wall allowance. Recheck the opening or try a smaller screen.');
    }
    const size = sizes.filter(s => s <= wallCap && s <= target).pop() || sizes[0];
    $('room').hidden = false;
    $('compare-result').hidden = false;
    $('camera').disabled = $('viewMode').disabled = false;
    const width = size * 0.8716, height = size * 0.4903;
    const angle = diagonal => Math.round(360 / Math.PI * Math.atan(diagonal * 0.8716 / (2 * distanceIn)));
    referenceAngles.forEach(el => {
      const degrees = Number(el.dataset.referenceAngle);
      const diagonal = 2 * distanceIn * Math.tan(degrees * Math.PI / 360) / 0.8716;
      el.textContent = diagonal.toFixed(1) + ' in';
    });
    angles.forEach(el => {
      const diagonal = Number(el.dataset.angle);
      el.textContent = angle(diagonal) + '°';
      el.nextElementSibling.nextElementSibling.textContent = diagonal > wallCap ? (HI ? 'दीवार की सीमा से बड़ा' : 'Exceeds wall allowance') : '';
    });
    $('recommended').textContent = HI ? `${size} इंच` : `${size}-inch`;
    $('tvSizeBadge').textContent = `${size}″ TV`;
    const why = target < sizes[0] ? (HI ? 'लक्ष्य से बड़ा, सूची का सबसे छोटा साइज़।' : 'Smallest listed size, above your target.') :
      (sizes.some(s => s > wallCap && s <= target) ? (HI ? 'दीवार के कारण छोटा साइज़ चुना।' : 'Limited by the wall allowance.') : '');
    $('details').textContent = HI
      ? `स्क्रीन लगभग ${Math.round(width * 2.54)} × ${Math.round(height * 2.54)} सेमी। आपकी सीट से ${angle(size)}°। ${why}`
      : `Approximate screen ${Math.round(width * 2.54)} × ${Math.round(height * 2.54)} cm. Horizontal view ${angle(size)}°. ${why}`;

    $('calcTarget').textContent = `${Number(target.toFixed(1))} ${inch}`;
    $('calcWallCap').textContent = `${Math.floor(wallCap * 10)/10} ${inch}`;
    $('calcChosen').textContent = `${size} ${inch}`;
    $('distanceLabel').textContent = Number(distance.toFixed(3)) + ' ' + ft;
    $('calcDistance').textContent = Number(distance.toFixed(3))+' '+ft+' / '+Number(distanceIn.toFixed(2))+' '+inch;
    const next = sizes.find(s=>s > size && s <= wallCap);
    const use = $('cw-use').value;
    const both = $('cw-choice');
    const hint = {
      everyday: HI ? 'रोज़ के लिए पहले सुझाया साइज़ देखें।' : 'Start with the suggested size for everyday viewing.',
      dth: HI ? 'कम रिज़ॉल्यूशन वाले DTH में चेहरे और छोटे अक्षर जाँचें।' : 'Test faces and captions on your usual DTH feed.',
      cricket: HI ? 'स्कोर और तेज़ गेंद अपनी सीट से पढ़कर देखें।' : 'Check the scoreboard and follow the ball from your seat.',
      films: HI ? 'फ़िल्म में बड़ा पर्दा पसंद हो तो दूसरा साइज़ भी देखें।' : 'For films, try the larger preview if you prefer it.',
      gaming: HI ? 'गेम का टेक्स्ट और कंसोल के लिए सही HDMI पोर्ट जाँचें।' : 'Check game text and the HDMI mode your console needs.'
    }[use];
    $('cw-hint').textContent = hint + (next ? '' : (HI ? ' इस सीमा में बड़ा विकल्प नहीं है।' : ' No larger option fits these limits.'));
    both.replaceChildren();
    [size,next].filter(Boolean).forEach(s => {
      const opt = document.createElement('option');
      opt.value = String(s); opt.textContent = s+'″ • '+angle(s)+'°';
      both.append(opt);
    });
    both.value = String(use==='films' && next ? next : size);
    const show = () => {
      const v = Number(both.value);
      scene(v);
      const direct = [32,42,43,55,65,75].includes(v);
      const href = direct ? v+'-inch/' : v===48 ? '42-inch/#cw-42-compare' : '';
      $('cw-jump').href = (HI?'/hi':'')+'/tvs/'+href;
      $('cw-jump').textContent = (direct ? v+'″ ' + (HI?'की गाइड खोलें':'buying guide') :
        v===48 ? (HI?'42 और 48 इंच मिलाएँ':'Compare 42 and 48') : (HI?'सभी TV देखें':'Browse TVs'));
      const max = $('cw-budget').valueAsNumber;
      const list = $('cw-listings'); list.replaceChildren();
      const cards = Array.from($('cw-stores').content.querySelectorAll('a')).filter(a =>
        Number(a.dataset.diagonal)===v && (!Number.isFinite(max) || Number(a.dataset.amount)<=max));
      if (!cards.length) {
        list.textContent = HI ? 'इस चुनाव के लिए पिछले 7 दिन का मिलान किया दाम नहीं मिला। दुकान पर स्टॉक और डिलीवरी जाँचें।' : 'No matching dated listing from the last 7 days. Check store stock and delivery.';
      } else {
        list.textContent = HI ? 'बजट में दर्ज अलग फ़ीस जोड़ी है। अपने PIN पर स्टॉक, बाकी फ़ीस और डिलीवरी जाँचें।' : 'Budget includes recorded extra fees. Check stock, other fees and delivery for your PIN.';
        cards.forEach(a=>{list.append(document.createElement('br'),a.cloneNode(true))});
      }
      const note = (HI ? 'मेरी दूरी ' : 'Viewing distance ') + Number(distance.toFixed(3)) + ' '+ft +
        (HI ? ' • सुझाव ' : ' • Suggested ') + size + '″' + (HI ? ' • झलक ' : ' • Preview ') + v +
        '″ https://coupon-world.in' + (HI?'/hi':'') + '/tvs/tv-size-calculator/?utm_source=whatsapp&utm_medium=share&utm_campaign=tv_calculator_pilot';
      $('cw-share').href='https://wa.me/?text='+encodeURIComponent(note);
    };
    both.onchange = () => { show(); mark('tv_preview'); };
    show();
    return true;
  };
  const inputs = ['distance','cw-inches','wallW','wallH','roomHeight','roomWidth','cw-use','cw-budget'];
  inputs.forEach(id => {
    $(id).addEventListener('input', calc);
    $(id).addEventListener('change', () => { if (calc()) mark('tv_result'); });
    $(id).addEventListener('keydown', e => {
      if(e.key === 'Enter') { e.preventDefault(); if (calc()) mark('tv_result'); $('calcButton').focus(); }
    });
  });
  $('calcButton').addEventListener('click', () => { if (calc()) mark('tv_result'); });
  $('camera')?.addEventListener('input', e => $('room').style.setProperty('--camera', `${e.target.value}deg`));
  $('viewMode')?.addEventListener('change', e => $('room').dataset.view = e.target.value);
  calc();
})();
</script>""".replace("__CW_SIZES__", str(list(SIZES))).replace("__CW_FACTOR__", str(SIZE_FACTOR))





def size_for(distance_ft: float) -> int:
    target = distance_ft * 12 * SIZE_FACTOR
    return max([s for s in SIZES if s <= target] or [32])


def size_table(lang: str = "en") -> str:
    rows = []
    for ft in (4, 5, 6, 7, 8, 9, 10, 12, 14):
        size = size_for(ft)
        w, h = round(size * 0.8716 * 2.54), round(size * 0.4903 * 2.54)
        if lang == "hi":
            rows.append(f"<tr><td>{ft} फ़ुट ({round(ft * 0.3048, 1)} मीटर)</td><td>{size} इंच</td><td>{w} × {h} सेमी</td></tr>")
        else:
            rows.append(f"<tr><td>{ft} ft ({round(ft * 0.3048, 1)} m)</td><td>{size}-inch</td><td>{w} × {h} cm</td></tr>")
    return "".join(rows)


HINDI_BODY = """<article class="tvcalc"><p class="eyebrow">TV खरीदने का टूल · India · <a href="/tvs/tv-size-calculator/" hreflang="en" lang="en">Read in English</a></p>
<h1>आपके कमरे के लिए कितने इंच का TV सही है?</h1>
<p class="byline">अपडेट <time datetime="2026-12-28">28 दिसंबर 2026</time></p>
<p>बैठने की दूरी और TV वाली दीवार का नाप डालें। कैलकुलेटर एक आम 16:9 TV साइज़ सुझाता है और कमरे की झलक दिखाता है, ताकि खरीदने से पहले आप साइज़ का अंदाज़ा लगा सकें।</p>
{STYLE}<div class="tvcalc-grid"><section class="tvcalc-card"><h2>आपका कमरा</h2><div class="tvcalc-fields">
<label>बैठने की दूरी (फ़ुट)<input id="distance" type="number" min="2" max="40" step="any" value="8"></label>
<label>TV वाली दीवार की चौड़ाई (फ़ुट)<input id="wallW" type="number" min="3" max="30" step="any" value="10"></label>
<label>दीवार की ऊँचाई (फ़ुट)<input id="wallH" type="number" min="3" max="20" step="any" value="8"></label>
<label>कमरे की चौड़ाई (फ़ुट)<input id="roomWidth" type="number" min="5" max="40" step="any" value="12"></label>
<label>कमरे की ऊँचाई (फ़ुट)<input id="roomHeight" type="number" min="7" max="20" step="any" value="10"></label>
</div><button id="calcButton" type="button">TV साइज़ निकालें</button><div class="tvcalc-result"><span>सुझाया साइज़</span><br><strong id="recommended">55 इंच</strong><p id="details" role="status">8 फ़ुट पर 55 इंच की स्क्रीन करीब 122 × 68 सेमी है।</p></div>
<div class="tvcalc-result"><strong>गणना</strong><p>बैठने की दूरी: <b id="calcDistance">8 फ़ुट / 96 इंच</b></p><p>दूरी के हिसाब से लक्ष्य: <b id="calcTarget">59.5 इंच</b></p><p>दीवार की सीमा: <b id="calcWallCap">123.9 इंच</b></p><p>आख़िरी सुझाव: <b id="calcChosen">55 इंच</b></p></div>
<p class="tvcalc-note">रोज़ के इस्तेमाल के लिए दूरी का 0.62 गुना हमारा शुरुआती लक्ष्य है। दोनों किनारों पर 6–6 और ऊपर व नीचे 8–8 इंच का मार्जिन रखते हैं। लक्ष्य और दीवार की सीमा के अंदर आने वाला सबसे बड़ा साइज़ चुनते हैं। अगर लक्ष्य 32 इंच से कम है और दीवार पर जगह है, तो सूची का सबसे छोटा साइज़ 32 इंच दिखता है। फ़िटिंग के लिए मॉडल का मैनुअल देखें।</p>
<p id="size-between">5 फ़ुट 9 इंच पर लक्ष्य करीब 42.8 इंच बनता है। दीवार पर जगह हो तो 42 इंच से शुरू करें और 43 इंच भी मिलाएँ। 10 फ़ुट पर 65 इंच से शुरुआत करें। फ़िल्म के लिए 75 इंच की झलक भी देख सकते हैं।</p></section>
<section class="tvcalc-card"><h2>कमरे की 3D झलक</h2><div class="scene-shell"><div id="room" class="room3d" role="img" aria-label="सामने की दीवार पर TV, स्पीकर, सोफ़ा और चार लोगों वाले कमरे का 3D चित्र"><div class="room3d-inner"><div class="back-wall"></div><div class="side-wall left"></div><div class="side-wall right"></div><div class="floor3d"></div><div class="wall-window"></div><div class="tv-frame"><div class="tv-screen"></div><span id="tvSizeBadge" class="tv-size-badge">55″ TV</span></div><div class="tv-stand"></div><div class="speaker left" aria-label="बायाँ स्पीकर"></div><div class="speaker right" aria-label="दायाँ स्पीकर"></div><div class="sofa"></div><div class="person girl" aria-label="माँ"></div><div class="person boy" aria-label="पिता"></div><div class="person child1" aria-label="पहला बच्चा"></div><div class="person child2" aria-label="दूसरा बच्चा"></div><div class="distance-line"></div><div id="distanceLabel" class="distance-label">8 फ़ुट</div><div id="roomLabel" class="room-label">55″ TV • 8 फ़ुट की दूरी</div></div></div></div><label class="tvcalc-note" for="viewMode">व्यू: <select id="viewMode"><option value="front">सामने से 3D</option><option value="top">ऊपर से</option></select></label><label class="tvcalc-note" for="camera">घुमाएँ 0–360°: <input id="camera" type="range" min="0" max="360" value="0" step="1"></label><p class="tvcalc-note">किसी भी नाप वाले खाने में Enter दबाएँ या “TV साइज़ निकालें” पर क्लिक करें।</p></section></div>
{ANGLES}<section><h2>1 मिनट की वीडियो: सही साइज़ कैसे चुनें</h2><video controls preload="none" playsinline width="960" height="540" poster="/assets/tv-videos/tv-guide-size.webp" style="display:block;width:100%;max-width:860px;height:auto;border-radius:16px;background:#071319"><source src="/assets/tv-videos/tv-guide-size.mp4" type="video/mp4"></video><p class="tvcalc-note">Coupon World की बनाई एनिमेशन; TV के चित्र असली प्रोडक्ट नहीं हैं। इसमें वही दूरी वाला नियम है जो यह कैलकुलेटर इस्तेमाल करता है।</p></section><section><h2>बैठने की दूरी से TV साइज़: झटपट तालिका</h2><p>वही नियम जो कैलकुलेटर इस्तेमाल करता है (लगभग 0.62 × दूरी, उससे छोटे आम 16:9 साइज़ पर), भारत के आम कमरों के लिए। दीवार छोटी हो तो साइज़ कम हो सकता है; ऊपर कैलकुलेटर से जाँचें।</p><table class="tvcalc-table"><thead><tr><th>बैठने की दूरी</th><th>सुझाया साइज़</th><th>स्क्रीन की लगभग चौड़ाई × ऊँचाई</th></tr></thead><tbody>{TABLE}</tbody></table></section>
<section><h2>नतीजे का इस्तेमाल कैसे करें</h2><ul><li>अपनी आँख की सामान्य जगह से स्क्रीन तक नापें, TV के पीछे की दीवार तक नहीं।</li><li>खरीदने से पहले उसी मॉडल की चौड़ाई, ऊँचाई, स्टैंड की जगह और VESA माउंट देखें।</li><li>गेमिंग या फ़िल्मों के लिए सुझाए साइज़ से थोड़ा बड़ा ले सकते हैं; पूरे परिवार के लिए सुझाया साइज़ एक शुरुआती विकल्प है।</li></ul><p><a href="/hi/tvs/">सभी TV की तुलना करें</a></p></section></article>"""


def with_room_tools(body: str, hi: bool) -> str:
    from datetime import date
    import json
    from html import escape
    from python.buyer_tools import guide_tv_quote
    from python.phone_fact_pages import day

    def t(en, hin):
        return hin if hi else en

    options = "".join(f'<option value="{k}">{t(en, hin)}</option>' for k, en, hin in (
        ("everyday", "Everyday", "रोज़ का इस्तेमाल"), ("dth", "DTH", "DTH"),
        ("cricket", "Cricket", "क्रिकेट"), ("films", "Films", "फ़िल्में"), ("gaming", "Gaming", "गेमिंग")))
    when = lambda value: day(value, hi)
    listings = []
    series = json.loads((Path(__file__).resolve().parents[1] / "data/guide_price_history.json").read_text("utf-8"))["series"]
    for item in json.loads((Path(__file__).resolve().parents[1] / "data/tv_50_catalogue.json").read_text("utf-8")):
        q = guide_tv_quote(item, series)
        if (not q.get("flipkart_price") or q.get("available_at_check") is False or
                not 0 <= (date.today() - date.fromisoformat(q["date"])).days <= 7):
            continue
        fee = q.get("protect_fee")
        subtotal = q["flipkart_price"] + (fee or 0)
        detail = f' + {inr(fee)} {t("fee", "फ़ीस")} = {inr(subtotal)}' if fee else ""
        listings.append(f'<a data-diagonal="{int(item["size"])}" data-amount="{subtotal}" '
                        f'href="{escape(q["flipkart"])}" rel="sponsored nofollow noopener noreferrer">'
                        f'{escape(item["brand"])} {escape(item["code"])} · {inr(q["flipkart_price"])}{detail} · Flipkart · {when(q["date"])}</a>')
    extra = f'''<label>{t("Extra inches (0–11)", "अतिरिक्त इंच (0–11)")}<input id="cw-inches" type="number" min="0" max="11" value="0" step="1"></label>
<label>{t("Usage", "किसके लिए?")}<select id="cw-use">{options}</select></label>
<label>{t("Budget in ₹ (optional)", "बजट ₹ (वैकल्पिक)")}<input id="cw-budget" type="number" min="1" max="10000000" step="1"></label>'''
    compare = f'''<div id="compare-result" class="cw-buyer" hidden>
<label>{t("Change the room preview", "कमरे में दूसरा साइज़ देखें")}<select id="cw-choice"></select></label>
<p id="cw-hint"></p><p id="cw-listings" aria-live="polite"></p>
<template id="cw-stores">{"".join(listings)}</template>
<a id="cw-jump" href="{"/hi" if hi else ""}/tvs/">{t("Browse TVs", "सभी TV देखें")}</a><br>
<a class="cw-action" id="cw-share" rel="noopener noreferrer" target="_blank" data-analytics-intent="tv_share">{t("Share result on WhatsApp", "WhatsApp पर नतीजा शेयर करें")}</a></div>'''
    # Height when a 21:9 picture occupies the full width of a nominal 16:9 screen.
    def film_height(diagonal):
        width = diagonal * 2.54 * 16 / (16**2 + 9**2)**0.5
        return round(width * 9 / 21, 1)

    h65, h75 = film_height(65), film_height(75)
    source = "https://www.sony.co.in/electronics/support/articles/00031431"
    movie = t("<h2>Will a 75-inch TV remove the black bars I see on a 65-inch TV?</h2>"
              "<p>No. A 21:9 film shown at full width on either 16:9 screen leaves space above and below. "
              f"The picture itself is about {h65} cm tall on a 65-inch TV and {h75} cm on a 75-inch TV "
              "(screen width × 9 ÷ 21). Keep the original ratio to avoid cropping the sides. ",
              "<h2>65 की जगह 75 इंच का TV लेने से फ़िल्म की काली पट्टियाँ हट जाएँगी?</h2>"
              "<p>नहीं। 16:9 स्क्रीन की पूरी चौड़ाई में 21:9 की फ़िल्म देखें तो ऊपर और नीचे जगह बचती है। "
              f"तस्वीर की ऊँचाई 65 इंच पर करीब {h65} सेमी और 75 इंच पर {h75} सेमी होगी "
              "(स्क्रीन की चौड़ाई × 9 ÷ 21)। किनारे कटने से बचाने के लिए मूल अनुपात रखें। ")
    movie += f'<a href="{source}" rel="noopener noreferrer">Sony India</a></p>'
    body = body.replace("</article>", f'<section class="tvcalc-card" id="movie-bars">{movie}</section></article>', 1)
    start = body.index("</label>", body.index('id="distance"')) + len("</label>")
    body = body[:start] + extra + body[start:]
    start = body.index('<div class="scene-shell">')
    return ('<link rel="stylesheet" href="/assets/buyer-tools.css?v=1">' + body[:start] + compare + body[start:])


def hindi_doc(html: str) -> str:
    """doc() writes an English shell; turn the Hindi page's shell into Hindi and add language alternates."""
    alternates = (f'<link rel="alternate" hreflang="en-IN" href="{SITE}{ROUTE}">'
                  f'<link rel="alternate" hreflang="hi-IN" href="{SITE}/hi{ROUTE}">'
                  f'<link rel="alternate" hreflang="x-default" href="{SITE}{ROUTE}">')
    swaps = (
        ('<html lang="en">', '<html lang="hi-IN">'),
        ('</head>', alternates + '</head>'),
        ('>Skip to content<', '>मुख्य सामग्री पर जाएँ<'),
        ('>Phones<', '>फ़ोन<'), ('>Mobile accessories<', '>मोबाइल एक्सेसरी<'), ('>Televisions<', '>टीवी<'),
        ('>Buying guides<', '>खरीद गाइड<'), ('>Accessories<', '>एक्सेसरी<'), ('>TVs<', '>टीवी<'),
        ('>About &amp; affiliate disclosure<', '>हमारे बारे में और एफ़िलिएट जानकारी<'),
        ('Manufacturer-source research for India. Confirm the exact model, availability, current price and warranty at the retailer. No commissioned testing or product ownership is claimed.',
         'भारत के लिए कंपनी-स्रोत पर आधारित रिसर्च। सही मॉडल, उपलब्धता, आज की कीमत और वारंटी दुकान पर पक्की करें। हमने प्रोडक्ट ख़ुद टेस्ट करने का दावा नहीं किया है।'),
        ('href="/tvs/"', 'href="/hi/tvs/"'),
    )
    for old, new in swaps:
        html = html.replace(old, new)
    return html


def publish(destination: Path):
    route_dir = destination / "tvs" / "tv-size-calculator"
    route_dir.mkdir(parents=True, exist_ok=True)
    body = f'''<article class="tvcalc"><p class="eyebrow">TV buying tool · India · <a href="/hi/tvs/tv-size-calculator/" hreflang="hi" lang="hi">हिंदी में पढ़ें</a></p>
<h1>What TV size is right for your room?</h1>
<p class="byline">Updated <time datetime="2026-12-28">28 Dec 2026</time></p>
<p>Enter your viewing distance and TV-wall dimensions. The calculator recommends a common 16:9 TV size and shows a responsive room preview so you can judge the scale before buying.</p>
{STYLE}<div class="tvcalc-grid"><section class="tvcalc-card"><h2>Your room</h2><div class="tvcalc-fields">
<label>Viewing distance (ft)<input id="distance" type="number" min="2" max="40" step="any" value="8"></label>
<label>TV wall width (ft)<input id="wallW" type="number" min="3" max="30" step="any" value="10"></label>
<label>TV wall height (ft)<input id="wallH" type="number" min="3" max="20" step="any" value="8"></label>
<label>Room width (ft)<input id="roomWidth" type="number" min="5" max="40" step="any" value="12"></label>
<label>Room height (ft)<input id="roomHeight" type="number" min="7" max="20" step="any" value="10"></label>
</div><button id="calcButton" type="button">Calculate TV size</button><div class="tvcalc-result"><span>Recommended size</span><br><strong id="recommended">55-inch</strong><p id="details" role="status">At 8 ft the 55-inch example measures about 122 × 68 cm.</p></div>
<div class="tvcalc-result"><strong>Calculation</strong><p>Viewing distance: <b id="calcDistance">8 ft / 96 in</b></p><p>Distance target: <b id="calcTarget">59.5 in</b></p><p>Wall limit: <b id="calcWallCap">123.9 in wall limit</b></p><p>Final choice: <b id="calcChosen">55 in snapped recommendation</b></p></div>
<p class="tvcalc-note">These two reference diagonals are before the wall limit and before choosing a size from our list: <b>30° mixed use: <span data-reference-angle="30">59.0 in</span></b> · <b>40° cinema: <span data-reference-angle="40">80.2 in</span></b>. They are preferences, not safety limits.</p>
<p class="tvcalc-note">The mixed-use target is 0.62 × viewing distance in inches. We reserve 6 inches per side and 8 above and below as a planning allowance. The list starts at 32 inches. Check the model manual for installation clearances.</p></section>
<section class="tvcalc-card"><h2>3D room preview</h2><div class="scene-shell"><div id="room" class="room3d" role="img" aria-label="Interactive 3D-style room with TV on the front wall, speakers, sofa and four family members"><div class="room3d-inner"><div class="back-wall"></div><div class="side-wall left"></div><div class="side-wall right"></div><div class="floor3d"></div><div class="wall-window"></div><div class="tv-frame"><div class="tv-screen"></div><span id="tvSizeBadge" class="tv-size-badge">55″ TV</span></div><div class="tv-stand"></div><div class="speaker left" aria-label="Left speaker"></div><div class="speaker right" aria-label="Right speaker"></div><div class="sofa"></div><div class="person girl" aria-label="Mother"></div><div class="person boy" aria-label="Father"></div><div class="person child1" aria-label="Child one"></div><div class="person child2" aria-label="Child two"></div><div class="distance-line"></div><div id="distanceLabel" class="distance-label">8 ft</div><div id="roomLabel" class="room-label">55″ TV • 8 ft viewing distance</div></div></div></div><label class="tvcalc-note" for="viewMode">View: <select id="viewMode"><option value="front">Front 3D</option><option value="top">Top view</option></select></label><label class="tvcalc-note" for="camera">Rotate 0–360°: <input id="camera" type="range" min="0" max="360" value="0" step="1"></label><p class="tvcalc-note">Press Enter in any measurement field or click Calculate. Top view rotates through the complete room.</p></section></div>
<section><h2>1-minute video: choosing the size (Hindi)</h2><video controls preload="none" playsinline width="960" height="540" poster="/assets/tv-videos/tv-guide-size.webp" style="display:block;width:100%;max-width:860px;height:auto;border-radius:16px;background:#071319"><source src="/assets/tv-videos/tv-guide-size.mp4" type="video/mp4"></video><p class="tvcalc-note">Animation made by Coupon World; the TV drawings are illustrations, not real products. It uses the same distance rule as this calculator.</p></section><section><h2>Viewing distance to TV size: quick table</h2><p>The same rule the calculator uses (mixed-use planning target of about 0.62 × viewing distance, snapped down to a common 16:9 size), worked out for common Indian rooms. Wall space can lower the result; check it with the calculator above.</p><table class="tvcalc-table"><thead><tr><th>Viewing distance</th><th>Suggested size</th><th>Approx. screen width × height</th></tr></thead><tbody>{size_table()}</tbody></table></section>
<section class="tvcalc-card"><h2>55, 65 or 75 inches: which works for both seats?</h2>
<p>At 8 feet, 55 inches fills about 28° of your central view, 65 inches about 33° and 75 inches about 38°. A cinema-like view is not always the right choice for family television. The <a href="https://www.sony.co.in/electronics/support/televisions-projectors-lcd-tvs-android-/k-65s25/articles/00008601">Sony India guide</a> describes 30° for mixed viewing and 40° for cinema; <a href="https://www.samsung.com/in/tvs/tv-buying-guide/what-size-tv-should-i-get/">Samsung India</a> also uses 40° as an immersive reference. These are preferences, not medical limits.</p>
<p><strong>Two-sofa example:</strong> Assume both seats are directly in front of a 16:9 TV, one 7 ft and another 10 ft from the screen.</p>
<table class="tvcalc-table"><thead><tr><th>TV diagonal</th><th>Front seat, 7 ft</th><th>Back seat, 10 ft</th></tr></thead><tbody><tr><th scope="row">55″</th><td>32°</td><td>23°</td></tr><tr><th scope="row">65″</th><td>37°</td><td>27°</td></tr><tr><th scope="row">75″</th><td>43°</td><td>30°</td></tr></tbody></table>
<p>75 inches gives the back sofa a larger view, but the closer sofa may prefer 65 inches. Compare them with a real cricket scoreboard, usual DTH channel and subtitles. The field of view above is horizontal: two times the arctangent of half the screen width divided by the seat-to-screen distance. Actual picture quality and off-centre contrast depend on the source and model.</p>
<p><strong>Will it fit before delivery?</strong> The preview is illustrative, not a scale-certified installation drawing. Measure the full model width and height (not the diagonal), the feet or stand depth, socket and cable space, and the delivery route. For a cabinet, use the manufacturer’s body dimensions and installation clearance, not only the calculator’s planning allowance. <a href="/tvs/42-inch/">42 vs 48-inch fit guide</a> · <a href="/tvs/75-inch/">75-inch buying and delivery guide</a> · <a href="/tvs/how-to-choose/">TV buying guide</a>.</p>
</section><section><h2>How to use this result</h2><ul><li>Measure from your normal eye position to the screen plane, not to the wall behind the TV.</li><li>Check the exact model’s width, height, stand footprint and VESA mount before purchase.</li><li>For gaming or cinema, you may prefer the larger end of the suggested range; for mixed family viewing, the snapped recommendation is a starting point.</li></ul></section></article>'''
    body = with_room_tools(body, False)
    html = doc("TV Size Calculator for Your Room", "Calculate a comfortable TV size from viewing distance and room dimensions, with an interactive room preview.", ROUTE, body, schema("TV Size Calculator", ROUTE, "tvs"))
    html = html.replace("</head>", f'<link rel="alternate" hreflang="en-IN" href="{SITE}{ROUTE}"><link rel="alternate" hreflang="hi-IN" href="{SITE}/hi{ROUTE}"><link rel="alternate" hreflang="x-default" href="{SITE}{ROUTE}"></head>', 1)
    (route_dir / "index.html").write_text(html.replace("</body>", SCRIPT + "</body>"), encoding="utf-8")
    hindi_route = "/hi" + ROUTE
    hindi_dir = destination / hindi_route.strip("/")
    hindi_dir.mkdir(parents=True, exist_ok=True)
    from python import tv_buying_checks
    hindi_body = HINDI_BODY.replace("{STYLE}", STYLE).replace("{TABLE}", size_table("hi"))
    hindi_body = hindi_body.replace("{ANGLES}", tv_buying_checks.hindi_size())
    hindi_body = with_room_tools(hindi_body, True)
    hindi = hindi_doc(doc("TV साइज़ कैलकुलेटर: कमरे के लिए कितने इंच का TV", "बैठने की दूरी और दीवार के नाप से आरामदायक TV साइज़ निकालें, कमरे की 3D झलक के साथ।",
                          hindi_route, hindi_body, schema("TV साइज़ कैलकुलेटर", hindi_route, "tvs")))
    (hindi_dir / "index.html").write_text(tv_buying_checks.assets(hindi, interactive=False).replace("</body>", SCRIPT + "</body>"), encoding="utf-8")
    ns="http://www.sitemaps.org/schemas/sitemap/0.9"
    sitemap=destination/"sitemap.xml"; tree=ET.parse(sitemap); root=tree.getroot()
    url=SITE+ROUTE; existing={str(e.text) for e in root.findall(f"{{{ns}}}url/{{{ns}}}loc")}
    for loc in (url, SITE+"/hi"+ROUTE):
        if loc not in existing:
            node=ET.SubElement(root,f"{{{ns}}}url"); ET.SubElement(node,f"{{{ns}}}loc").text=loc
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    print("Published TV size calculator", url)
    return [url]


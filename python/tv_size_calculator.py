#!/usr/bin/env python3
"""Publish the interactive TV-size calculator and responsive room preview."""
from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET

from python.category_research_pages import SITE, esc, doc, schema


ROUTE = "/tvs/tv-size-calculator/"


STYLE = r"""<style>
.tvcalc{max-width:1120px;margin:0 auto}.tvcalc-table{border-collapse:collapse;width:100%;margin:8px 0 16px}.tvcalc-table th,.tvcalc-table td{border-bottom:1px solid #e2e8f0;padding:8px;text-align:left}.tvcalc-grid{display:grid;grid-template-columns:minmax(280px,390px) minmax(0,1fr);gap:22px;align-items:start}.tvcalc-card{background:#fff;border:1px solid #dbe3ef;border-radius:20px;padding:20px;box-shadow:0 8px 24px #102a4312}.tvcalc-fields{display:grid;grid-template-columns:1fr 1fr;gap:12px}.tvcalc-fields label{font-weight:700;font-size:14px}.tvcalc-fields input,.tvcalc-fields select{width:100%;box-sizing:border-box;margin-top:6px;padding:11px;border:1px solid #cbd5e1;border-radius:10px;font:inherit}.tvcalc-result{margin-top:16px;padding:16px;border-radius:14px;background:#eef6ff;border:1px solid #bfdbfe}.tvcalc-result strong{font-size:30px;color:#075985}.tvcalc-note{font-size:13px;color:#475569}
.scene-shell{background:#0f172a;border-radius:20px;padding:12px;overflow:hidden}.room3d{--tv-w:44%;--tv-h:40%;--camera:0deg;position:relative;min-height:430px;overflow:hidden;border-radius:14px;background:#111827;perspective:900px}.room3d-inner{position:absolute;inset:0;transform-style:preserve-3d;transform:rotateY(var(--camera));transition:transform .35s ease}.room3d[data-view="top"] .room3d-inner{transform:rotateX(58deg) rotateY(var(--camera)) scale(1.05)}.back-wall{position:absolute;inset:0 12% 34%;background:linear-gradient(160deg,#e0f2fe,#f8fafc 55%,#cbd5e1);transform:translateZ(-140px)}.side-wall{position:absolute;top:0;bottom:34%;width:14%;background:linear-gradient(90deg,#cbd5e1,#94a3b8);transform-style:preserve-3d}.side-wall.left{left:0;transform:skewY(8deg) rotateY(65deg);transform-origin:right}.side-wall.right{right:0;transform:skewY(-8deg) rotateY(-65deg);transform-origin:left}.floor3d{position:absolute;left:-12%;right:-12%;bottom:-26%;height:62%;background:linear-gradient(160deg,#cbd5e1,#64748b);transform:rotateX(58deg);transform-origin:top}.wall-window{position:absolute;right:17%;top:11%;width:15%;height:21%;border:8px solid #fff;background:linear-gradient(135deg,#7dd3fc,#2563eb);box-shadow:0 8px 22px #0f172a22;z-index:2}.tv-frame{position:absolute;z-index:4;left:50%;top:27%;transform:translateX(-50%) translateZ(3px);width:var(--tv-w);height:var(--tv-h);background:#111827;border:7px solid #111827;border-radius:8px;box-shadow:0 15px 18px #0f172a55}.tv-screen{position:absolute;inset:3px;background:radial-gradient(circle at 72% 30%,#bae6fd,transparent 25%),linear-gradient(135deg,#0f172a,#0369a1 48%,#22d3ee);border-radius:3px}.tv-screen:after{content:"Coupon World";position:absolute;left:12%;top:40%;font-size:clamp(10px,1.5vw,18px);font-weight:800;color:#e0f2fe}.tv-size-badge{position:absolute;left:50%;top:12%;transform:translateX(-50%);background:#fef08a;color:#422006;border-radius:7px;padding:3px 8px;font-size:12px;font-weight:900;white-space:nowrap;z-index:4}.tv-stand{position:absolute;z-index:4;left:50%;top:calc(27% + var(--tv-h) + 6px);transform:translateX(-50%);width:18%;height:8px;background:#334155;border-radius:50%}.speaker{position:absolute;z-index:5;top:calc(27% + var(--tv-h) - 2%);width:24px;height:58px;background:linear-gradient(90deg,#111827,#475569,#0f172a);border-radius:7px;box-shadow:0 6px 8px #0f172a55}.speaker:after{content:"";position:absolute;left:6px;right:6px;top:11px;height:11px;border-radius:50%;background:#22d3ee;box-shadow:0 20px #0ea5e9}.speaker.left{left:calc(50% - var(--tv-w)/2 - 42px)}.speaker.right{right:calc(50% - var(--tv-w)/2 - 42px)}.sofa{position:absolute;z-index:6;left:29%;bottom:13%;width:42%;height:17%;background:#64748b;border-radius:22px 22px 8px 8px;box-shadow:0 12px 12px #0f172a55;transform:translateZ(45px)}.sofa:before{content:"";position:absolute;left:8%;right:8%;top:-25%;height:44%;background:#94a3b8;border-radius:20px}.person{position:absolute;bottom:17%;z-index:7;width:11%;height:24%;transform:translateZ(62px)}.person:before{content:"";position:absolute;left:28%;top:0;width:44%;aspect-ratio:1;border-radius:50%;background:#f7c59f;box-shadow:0 3px 0 #0f172a33}.person:after{content:"";position:absolute;left:17%;top:34%;width:66%;height:58%;border-radius:45% 45% 12% 12%;background:#2563eb;box-shadow:0 6px 0 #1e293b}.person.girl{left:37%}.person.girl:after{background:#db2777}.person.boy{left:49%}.person.child1{left:59%;width:8%;height:18%;bottom:17%}.person.child1:after{background:#f59e0b}.person.child2{left:67%;width:8%;height:18%;bottom:17%}.person.child2:after{background:#16a34a}.distance-line{position:absolute;z-index:8;left:39%;bottom:29%;width:22%;height:3px;background:#fbbf24;transform:translateZ(80px)}.distance-line:before,.distance-line:after{content:"";position:absolute;top:-5px;width:0;height:0;border-top:7px solid transparent;border-bottom:7px solid transparent}.distance-line:before{left:-1px;border-right:10px solid #fbbf24}.distance-line:after{right:-1px;border-left:10px solid #fbbf24}.distance-label{position:absolute;z-index:9;left:42%;bottom:31%;padding:4px 8px;border-radius:7px;background:#fef3c7;color:#78350f;font-size:12px;font-weight:800;transform:translateZ(85px)}.room-label{position:absolute;z-index:10;left:14px;bottom:14px;background:#ffffffd9;padding:8px 12px;border-radius:10px;font-size:13px;font-weight:700}
.tvcalc-card,.tvcalc-fields>*{min-width:0}.tvcalc-card input{min-width:0;max-width:100%}.tvcalc-card #camera{vertical-align:middle}.tvcalc-card button{min-height:46px;color:white;background:#09695c;padding:9px 16px;border:0;border-radius:10px;font:inherit;font-weight:700;margin-top:12px;cursor:pointer}.tvcalc-card .tvcalc-fields input{font-size:16px}.tvcalc-card .room3d[hidden]{display:none}.tvcalc .tvcalc-table{table-layout:fixed;overflow-wrap:anywhere}.tvcalc .tvcalc-table :is(td,th){white-space:normal}@media(max-width:760px){.tvcalc-grid{grid-template-columns:minmax(0,1fr)}.room3d{min-height:320px}.tvcalc-fields{grid-template-columns:1fr 1fr}}
</style>"""


SCRIPT = r"""<script>
(() => {
  const $ = (id) => document.getElementById(id);
  const sizes = [32, 43, 50, 55, 65, 75, 85, 98];
  const HI = document.documentElement.lang.startsWith('hi');
  const ft = HI ? 'फ़ुट' : 'ft', inch = HI ? 'इंच' : 'in';
  const calc = () => {
    const inputs = ['distance','wallW','wallH','roomWidth','roomHeight'].map($);
    const [distance, wallW, wallH, roomW, roomH] = inputs.map(el => el.valueAsNumber);
    const invalid = inputs.find(el => !Number.isFinite(el.valueAsNumber) ||
      el.valueAsNumber < Number(el.min) || el.valueAsNumber > Number(el.max));
    const angles = document.querySelectorAll('[data-angle]');
    const stop = message => {
      $('recommended').textContent = '—';
      $('details').textContent = message;
      ['calcDistance','calcTarget','calcWallCap','calcChosen','tvSizeBadge','roomLabel','distanceLabel']
        .forEach(id => $(id).textContent = '—');
      $('room').hidden = true;
      $('camera').disabled = $('viewMode').disabled = true;
      angles.forEach(el => {
        el.textContent = '—';
        el.nextElementSibling.nextElementSibling.textContent = '';
      });
    };
    if (invalid) {
      const label = invalid.closest('label').textContent.trim();
      return stop(label + (HI ? ' में सही नाप भरें ' : ' must be in range ') + invalid.min + '–' + invalid.max);
    }
    if (wallW > roomW || wallH > roomH) {
      return stop(HI ? 'खाली दीवार की चौड़ाई और ऊँचाई कमरे के नाप से बड़ी नहीं हो सकती।' :
        'The available wall must be within the room width and height.');
    }
    const distanceIn = distance * 12;
    const target = distanceIn * 0.62;
    // Planning allowance, not a universal installation requirement.
    const wallCap = Math.min((wallW * 12 - 12) / 0.8716, (wallH * 12 - 16) / 0.4903);
    if (wallCap < sizes[0]) {
      return stop(HI ? 'इस खाली जगह और चुने गए मार्जिन में 32 इंच भी नहीं समाता। दीवार फिर नापें या छोटा मॉडल देखें।' :
        'Even 32 inches exceeds this wall allowance. Recheck the opening or try a smaller screen.');
    }
    const size = sizes.filter(s => s <= wallCap && s <= target).pop() || sizes[0];
    $('room').hidden = false;
    $('camera').disabled = $('viewMode').disabled = false;
    const width = size * 0.8716, height = size * 0.4903;
    const angle = diagonal => Math.round(360 / Math.PI * Math.atan(diagonal * 0.8716 / (2 * distanceIn)));
    angles.forEach(el => {
      const diagonal = Number(el.dataset.angle);
      el.textContent = angle(diagonal) + '°';
      el.nextElementSibling.nextElementSibling.textContent = diagonal > wallCap ? 'दीवार की सीमा से बड़ा' : '';
    });
    $('recommended').textContent = HI ? `${size} इंच` : `${size}-inch`;
    $('tvSizeBadge').textContent = `${size}″ TV`;
    const why = target < sizes[0] ? (HI ? 'लक्ष्य से बड़ा, सूची का सबसे छोटा साइज़।' : 'Smallest listed size, above your target.') :
      (sizes.some(s => s > wallCap && s <= target) ? (HI ? 'दीवार के कारण छोटा साइज़ चुना।' : 'Limited by the wall allowance.') : '');
    $('details').textContent = HI
      ? `स्क्रीन लगभग ${Math.round(width * 2.54)} × ${Math.round(height * 2.54)} सेमी। आपकी सीट से ${angle(size)}°। ${why}`
      : `Approximate screen ${Math.round(width * 2.54)} × ${Math.round(height * 2.54)} cm. Horizontal view ${angle(size)}°. ${why}`;
    $('calcDistance').textContent = `${distance} ${ft} / ${Number(distanceIn.toFixed(2))} ${inch}`;
    $('calcTarget').textContent = `${Number(target.toFixed(1))} ${inch}`;
    $('calcWallCap').textContent = `${Math.floor(wallCap * 10)/10} ${inch}`;
    $('calcChosen').textContent = `${size} ${inch}`;
    $('room').style.setProperty('--tv-w', `${Math.min(76, Math.max(26, width / (wallW*12) * 100))}%`);
    $('room').style.setProperty('--tv-h', `${Math.min(54, Math.max(22, height / (wallH*12) * 100))}%`);
    $('distanceLabel').textContent = `${distance} ${ft}`;
    $('roomLabel').textContent = HI ? `${size}″ TV • ${distance} फ़ुट की दूरी` : `${size}″ TV • ${distance} ft viewing distance`;
  };
  ['distance','wallW','wallH','roomHeight','roomWidth'].forEach(id => $(id)?.addEventListener('input', calc));
  $('calcButton')?.addEventListener('click', calc);
  document.querySelectorAll('#distance,#wallW,#wallH,#roomHeight,#roomWidth').forEach(el => el.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); calc(); $('calcButton')?.focus(); } }));
  $('camera')?.addEventListener('input', e => $('room').style.setProperty('--camera', `${e.target.value}deg`));
  $('viewMode')?.addEventListener('change', e => $('room').dataset.view = e.target.value);
  calc();
})();
</script>"""


SIZES = (32, 43, 50, 55, 65, 75, 85, 98)


def size_for(distance_ft: float) -> int:
    target = distance_ft * 12 * 0.62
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
<p class="byline">अपडेट <time datetime="2026-12-24">24 दिसंबर 2026</time></p>
<p>बैठने की दूरी और TV वाली दीवार का नाप डालें। कैलकुलेटर एक आम 16:9 TV साइज़ सुझाता है और कमरे की झलक दिखाता है, ताकि खरीदने से पहले आप साइज़ का अंदाज़ा लगा सकें।</p>
{STYLE}<div class="tvcalc-grid"><section class="tvcalc-card"><h2>आपका कमरा</h2><div class="tvcalc-fields">
<label>बैठने की दूरी (फ़ुट)<input id="distance" type="number" min="2" max="40" step="any" value="8"></label>
<label>TV वाली दीवार की चौड़ाई (फ़ुट)<input id="wallW" type="number" min="3" max="30" step="any" value="10"></label>
<label>दीवार की ऊँचाई (फ़ुट)<input id="wallH" type="number" min="3" max="20" step="any" value="8"></label>
<label>कमरे की चौड़ाई (फ़ुट)<input id="roomWidth" type="number" min="5" max="40" step="any" value="12"></label>
<label>कमरे की ऊँचाई (फ़ुट)<input id="roomHeight" type="number" min="7" max="20" step="any" value="10"></label>
</div><button id="calcButton" type="button">TV साइज़ निकालें</button><div class="tvcalc-result"><span>सुझाया साइज़</span><br><strong id="recommended">55 इंच</strong><p id="details" role="status">8 फ़ुट पर 55 इंच की स्क्रीन करीब 122 × 68 सेमी है।</p></div>
<div class="tvcalc-result"><strong>गणना</strong><p>बैठने की दूरी: <b id="calcDistance">8 फ़ुट / 96 इंच</b></p><p>दूरी के हिसाब से लक्ष्य: <b id="calcTarget">59.5 इंच</b></p><p>दीवार की सीमा: <b id="calcWallCap">123.9 इंच</b></p><p>आख़िरी सुझाव: <b id="calcChosen">55 इंच (नज़दीकी आम साइज़)</b></p></div>
<p class="tvcalc-note">रोज़ के इस्तेमाल के लिए दूरी का 0.62 गुना हमारा शुरुआती लक्ष्य है। दोनों किनारों पर 6–6 और ऊपर व नीचे 8–8 इंच का मार्जिन मानकर उपलब्ध साइज़ चुनते हैं। सूची 32 इंच से शुरू होती है। ये सिर्फ़ अनुमान हैं। फ़िटिंग के लिए मॉडल का मैनुअल देखें।</p></section>
<section class="tvcalc-card"><h2>कमरे की 3D झलक</h2><div class="scene-shell"><div id="room" class="room3d" role="img" aria-label="सामने की दीवार पर TV, स्पीकर, सोफ़ा और चार लोगों वाले कमरे का 3D चित्र"><div class="room3d-inner"><div class="back-wall"></div><div class="side-wall left"></div><div class="side-wall right"></div><div class="floor3d"></div><div class="wall-window"></div><div class="tv-frame"><div class="tv-screen"></div><span id="tvSizeBadge" class="tv-size-badge">55″ TV</span></div><div class="tv-stand"></div><div class="speaker left" aria-label="बायाँ स्पीकर"></div><div class="speaker right" aria-label="दायाँ स्पीकर"></div><div class="sofa"></div><div class="person girl" aria-label="माँ"></div><div class="person boy" aria-label="पिता"></div><div class="person child1" aria-label="पहला बच्चा"></div><div class="person child2" aria-label="दूसरा बच्चा"></div><div class="distance-line"></div><div id="distanceLabel" class="distance-label">8 फ़ुट</div><div id="roomLabel" class="room-label">55″ TV • 8 फ़ुट की दूरी</div></div></div></div><label class="tvcalc-note" for="viewMode">व्यू: <select id="viewMode"><option value="front">सामने से 3D</option><option value="top">ऊपर से</option></select></label><label class="tvcalc-note" for="camera">घुमाएँ 0–360°: <input id="camera" type="range" min="0" max="360" value="0" step="1"></label><p class="tvcalc-note">किसी भी नाप वाले खाने में Enter दबाएँ या “TV साइज़ निकालें” पर क्लिक करें।</p></section></div>
{ANGLES}<section><h2>1 मिनट की वीडियो: सही साइज़ कैसे चुनें</h2><video controls preload="none" playsinline width="960" height="540" poster="/assets/tv-videos/tv-guide-size.webp" style="display:block;width:100%;max-width:860px;height:auto;border-radius:16px;background:#071319"><source src="/assets/tv-videos/tv-guide-size.mp4" type="video/mp4"></video><p class="tvcalc-note">Coupon World की बनाई एनिमेशन; TV के चित्र असली प्रोडक्ट नहीं हैं। इसमें वही दूरी वाला नियम है जो यह कैलकुलेटर इस्तेमाल करता है।</p></section><section><h2>बैठने की दूरी से TV साइज़: झटपट तालिका</h2><p>वही नियम जो कैलकुलेटर इस्तेमाल करता है (लगभग 0.62 × दूरी, उससे छोटे आम 16:9 साइज़ पर), भारत के आम कमरों के लिए। दीवार छोटी हो तो साइज़ कम हो सकता है; ऊपर कैलकुलेटर से जाँचें।</p><table class="tvcalc-table"><thead><tr><th>बैठने की दूरी</th><th>सुझाया साइज़</th><th>स्क्रीन की लगभग चौड़ाई × ऊँचाई</th></tr></thead><tbody>{TABLE}</tbody></table></section>
<section><h2>नतीजे का इस्तेमाल कैसे करें</h2><ul><li>अपनी आँख की सामान्य जगह से स्क्रीन तक नापें, TV के पीछे की दीवार तक नहीं।</li><li>खरीदने से पहले उसी मॉडल की चौड़ाई, ऊँचाई, स्टैंड की जगह और VESA माउंट देखें।</li><li>गेमिंग या फ़िल्मों के लिए सुझाए साइज़ से थोड़ा बड़ा ले सकते हैं; पूरे परिवार के लिए सुझाया साइज़ एक शुरुआती विकल्प है।</li></ul><p><a href="/hi/tvs/">सभी TV की तुलना करें</a></p></section></article>"""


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
<p class="byline">Updated <time datetime="2026-12-24">24 Dec 2026</time></p>
<p>Enter your viewing distance and TV-wall dimensions. The calculator recommends a common 16:9 TV size and shows a responsive room preview so you can judge the scale before buying.</p>
{STYLE}<div class="tvcalc-grid"><section class="tvcalc-card"><h2>Your room</h2><div class="tvcalc-fields">
<label>Viewing distance (ft)<input id="distance" type="number" min="2" max="40" step="any" value="8"></label>
<label>TV wall width (ft)<input id="wallW" type="number" min="3" max="30" step="any" value="10"></label>
<label>TV wall height (ft)<input id="wallH" type="number" min="3" max="20" step="any" value="8"></label>
<label>Room width (ft)<input id="roomWidth" type="number" min="5" max="40" step="any" value="12"></label>
<label>Room height (ft)<input id="roomHeight" type="number" min="7" max="20" step="any" value="10"></label>
</div><button id="calcButton" type="button">Calculate TV size</button><div class="tvcalc-result"><span>Recommended size</span><br><strong id="recommended">55-inch</strong><p id="details" role="status">At 8 ft the 55-inch example measures about 122 × 68 cm.</p></div>
<div class="tvcalc-result"><strong>Calculation</strong><p>Viewing distance: <b id="calcDistance">8 ft / 96 in</b></p><p>Distance target: <b id="calcTarget">59.5 in</b></p><p>Wall limit: <b id="calcWallCap">123.9 in wall limit</b></p><p>Final choice: <b id="calcChosen">55 in snapped recommendation</b></p></div>
<p class="tvcalc-note">The mixed-use target is 0.62 × viewing distance in inches. We reserve 6 inches per side and 8 above and below as a planning allowance. The list starts at 32 inches. Check the model manual for installation clearances.</p></section>
<section class="tvcalc-card"><h2>3D room preview</h2><div class="scene-shell"><div id="room" class="room3d" role="img" aria-label="Interactive 3D-style room with TV on the front wall, speakers, sofa and four family members"><div class="room3d-inner"><div class="back-wall"></div><div class="side-wall left"></div><div class="side-wall right"></div><div class="floor3d"></div><div class="wall-window"></div><div class="tv-frame"><div class="tv-screen"></div><span id="tvSizeBadge" class="tv-size-badge">55″ TV</span></div><div class="tv-stand"></div><div class="speaker left" aria-label="Left speaker"></div><div class="speaker right" aria-label="Right speaker"></div><div class="sofa"></div><div class="person girl" aria-label="Mother"></div><div class="person boy" aria-label="Father"></div><div class="person child1" aria-label="Child one"></div><div class="person child2" aria-label="Child two"></div><div class="distance-line"></div><div id="distanceLabel" class="distance-label">8 ft</div><div id="roomLabel" class="room-label">55″ TV • 8 ft viewing distance</div></div></div></div><label class="tvcalc-note" for="viewMode">View: <select id="viewMode"><option value="front">Front 3D</option><option value="top">Top view</option></select></label><label class="tvcalc-note" for="camera">Rotate 0–360°: <input id="camera" type="range" min="0" max="360" value="0" step="1"></label><p class="tvcalc-note">Press Enter in any measurement field or click Calculate. Top view rotates through the complete room.</p></section></div>
<section><h2>1-minute video: choosing the size (Hindi)</h2><video controls preload="none" playsinline width="960" height="540" poster="/assets/tv-videos/tv-guide-size.webp" style="display:block;width:100%;max-width:860px;height:auto;border-radius:16px;background:#071319"><source src="/assets/tv-videos/tv-guide-size.mp4" type="video/mp4"></video><p class="tvcalc-note">Animation made by Coupon World; the TV drawings are illustrations, not real products. It uses the same distance rule as this calculator.</p></section><section><h2>Viewing distance to TV size: quick table</h2><p>The same rule the calculator uses (comfortable mixed-use target of about 0.62 × viewing distance, snapped down to a common 16:9 size), worked out for common Indian rooms. Wall space can lower the result; check it with the calculator above.</p><table class="tvcalc-table"><thead><tr><th>Viewing distance</th><th>Suggested size</th><th>Approx. screen width × height</th></tr></thead><tbody>{size_table()}</tbody></table></section>
<section><h2>How to use this result</h2><ul><li>Measure from your normal eye position to the screen plane, not to the wall behind the TV.</li><li>Check the exact model’s width, height, stand footprint and VESA mount before purchase.</li><li>For gaming or cinema, you may prefer the larger end of the suggested range; for mixed family viewing, the snapped recommendation is a safer starting point.</li></ul></section></article>'''
    html = doc("TV Size Calculator for Your Room", "Calculate a comfortable TV size from viewing distance and room dimensions, with an interactive room preview.", ROUTE, body, schema("TV Size Calculator", ROUTE, "tvs"))
    html = html.replace("</head>", f'<link rel="alternate" hreflang="en-IN" href="{SITE}{ROUTE}"><link rel="alternate" hreflang="hi-IN" href="{SITE}/hi{ROUTE}"><link rel="alternate" hreflang="x-default" href="{SITE}{ROUTE}"></head>', 1)
    (route_dir / "index.html").write_text(html.replace("</body>", SCRIPT + "</body>"), encoding="utf-8")
    hindi_route = "/hi" + ROUTE
    hindi_dir = destination / hindi_route.strip("/")
    hindi_dir.mkdir(parents=True, exist_ok=True)
    from python import tv_buying_checks
    hindi_body = HINDI_BODY.replace("{STYLE}", STYLE).replace("{TABLE}", size_table("hi"))
    hindi_body = hindi_body.replace("{ANGLES}", tv_buying_checks.hindi_size())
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


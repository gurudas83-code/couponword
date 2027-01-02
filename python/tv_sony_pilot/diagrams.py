"""Original dimension sketches. Ports show functions rather than physical positions."""
from . import A, CARTON, DATA, F, SKU, Guide, distance_ft


def draw(folder, lang):
    t = Guide(lang).t

    def save(key, height, title, parts):
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="560" height="{height}" viewBox="0 0 560 {height}">
<title>{title}</title><style>
text{{font:600 18px system-ui,sans-serif;fill:#13364b;text-anchor:middle}}
.small{{font-size:16px}} .dim{{fill:none;stroke:#597783;stroke-width:1.6}} .mint{{fill:#00665d}}
</style>{parts}</svg>"""
        (folder / f'{SKU}-{key}-{lang}.svg').write_text(svg, encoding='utf-8')

    w, h, d = F['body_mm']
    height = round(329 * h / w)
    side = round(329 * d / w)
    save('body', 302, t('TV without stand', 'बिना स्टैंड वाला TV'), f"""
<defs><linearGradient id="panel" x2="1" y2="1"><stop stop-color="#104453"/><stop offset="1" stop-color="#10273c"/></linearGradient>
<pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#b0ffec" opacity=".12"/></pattern></defs>
<path d="M35 32H364M35 24v16m329-16v16 M380 57v{height} M374 57h12m-12 {height}h12" class="dim"/>
<text x="200" y="22">{w} mm</text>
<rect x="32" y="54" width="335" height="{height+6}" rx="6" fill="#071c2c"/>
<rect x="35" y="57" width="329" height="{height}" fill="url(#panel)"/>
<rect x="35" y="57" width="329" height="{height}" fill="url(#grid)"/>
<path d="M41 63L358 {height+51}" stroke="#76daca" stroke-width="2" stroke-dasharray="6 5"/>
<rect x="135" y="121" width="130" height="65" rx="10" fill="#13394a"/>
<text x="200" y="166" style="font-weight:750;font-size:43px;fill:#abf9d9">{DATA['size']}″</text>
<text transform="translate(407 153)rotate(-90)">{h} mm</text>
<path d="M466 57h6v70l{side-6} 5v{height-75}h-{side}Z" fill="#143449"/>
<path d="M466 31h{side}m-{side} -7v14m{side} -14v14" class="dim"/>
<text x="474" y="21">{d} mm</text>
<text x="201" y="283">{t('Front', 'सामने से')} · {F['body_kg']} kg</text>
<text x="475" y="283">{t('Side', 'बगल से')}</text>""")
    d40, d30, minimum = distance_ft(DATA['size'])
    save('seat', 230, '40° / 30°', f"""
<rect x="18" y="15" width="524" height="201" rx="18" fill="#eef7f6"/>
<path d="M70 22H224L147 196Z" fill="#c9e3ea"/><path d="M70 22H224L147 149Z" fill="#92ddca"/>
<path d="M87 22L147 196L207 22M78 22L147 149L216 22" stroke="#23697b" fill="none" stroke-width="1.6"/>
<path d="M128 143Q147 131 166 143M134 177Q147 171 160 177" fill="none" stroke="#007365" stroke-width="3"/>
<path d="M71 23H223" stroke="#123649" stroke-width="8" stroke-linecap="round"/>
<g fill="#0b655b"><circle cx="147" cy="149" r="6"/><circle cx="147" cy="196" r="6"/></g>
<text x="147" y="54">{DATA['size']}″</text><text x="147" y="102">40°</text><text x="183" y="187">30°</text>
<text x="370" y="51" class="mint">{t('Eyes to screen', 'आँखों से स्क्रीन तक')}</text>
<text x="370" y="94">40° · {d40:.1f} ft</text>
<text x="370" y="135">30° · {d30:.1f} ft</text>
<text x="370" y="177" class="small">4K · {t('min.', 'कम से कम')} {minimum:.1f} ft</text>""")
    length, height, depth = CARTON['mm']
    lw, ld = A['lift_example_mm']
    scale = 182 / ld
    save('route', 284, t('Lift and landing from above', 'ऊपर से लिफ़्ट और सीढ़ी'), f"""
<rect x="45" y="44" width="{lw*scale:.2f}" height="182" fill="#ecf6f5" stroke="#144557" stroke-width="3"/>
<path d="M45 44L{45+lw*scale:.2f} 226" stroke="#376572" stroke-dasharray="5 4" stroke-width="2"/>
<rect x="143" y="47" width="{depth*scale:.2f}" height="{length*scale:.2f}" rx="2" fill="#f2c580" stroke="#8c5521" stroke-width="2"/>
<text x="119" y="29">{lw} mm</text><text transform="translate(29 135)rotate(-90)">{ld} mm</text>
<text x="119" y="260">{t('Example lift', 'लिफ़्ट का उदाहरण')}</text>
<path d="M305 226V45H534M381 226V120H534" stroke-width="4" stroke="#214859" fill="none"/>
<path d="M306 144H379M306 165H379M306 186H379M306 207H379M411 46V119M433 46V119M455 46V119M477 46V119M499 46V119" class="dim"/>
<path d="M342 214V109Q342 82 370 82H513M502 72L513 82L502 92" fill="none" stroke="#078475" stroke-width="4"/>
<text x="343" y="31">90°</text>
<text x="460" y="165">{t('Measure', 'मोड़ का माप')}</text><text x="460" y="190">{t('the turn', 'ज़रूर लें')}</text>
<text x="414" y="260">{t('Stair landing', 'सीढ़ी की लैंडिंग')}</text>""")
    ports = []
    for i, port in enumerate(F['hdmi_120']):
        tag = 'eARC / ARC' if port == F['earc'] else ('VRR / ALLM' if port in F['vrr'] else 'HDMI')
        fill = '#abf1d9' if port == F['earc'] else '#e8f2f5'
        ports.append(f"""<g transform="translate({6+i*138},6)"><rect width="130" height="134" rx="12" fill="{fill}"/>
<text x="65" y="26">HDMI {port}</text>
<path d="M36 42H94V56L86 64H44L36 56Z" fill="#123549"/><path d="M44 50H86" stroke="#f4c982" stroke-width="4"/>
<text x="65" y="92">4K{max(F['uhd_hz'])}</text><text x="65" y="118" class="small mint">{tag}</text></g>""")
    save('ports', 148, 'HDMI · VRR · ALLM', ''.join(ports))

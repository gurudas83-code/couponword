"""Evidence-linked decision panel for the existing bilingual budget guide."""
from html import escape
from python.curated_answer_guides import ITEMS, REVIEWED, SUPPORT, link

def render(hi=False):
    def l(en, hindi):
        return hindi if hi else en
    heading=l("Compare the exact India variants","सही भारतीय वेरिएंट की तुलना")
    data=(
      ("p3", l("Spend less for AMOLED", "कम खर्च में AMOLED"),
       l("Includes a 45 W adapter. No ultrawide for group shots in tight spaces.", "45 W अडैप्टर साथ है। कम जगह में ग्रुप फ़ोटो के लिए अल्ट्रावाइड नहीं है।"),
       "6.67″ · 2400 × 1080 · 120 Hz AMOLED", l("45 W adapter in box","45 W अडैप्टर बॉक्स में")),
      ("p3pro", l("Main-camera OIS on a lower reference price","कम संदर्भ कीमत में मुख्य कैमरे पर OIS"),
       l("OIS helps with hand shake. The screen is curved and there is no ultrawide.", "OIS हाथ का कंपन कम करता है। स्क्रीन कर्व्ड है और अल्ट्रावाइड नहीं है।"),
       "6.83″ · 2800 × 1272 · 120 Hz AMOLED", l("80 W adapter in box","80 W अडैप्टर बॉक्स में")),
      ("poco", l("256 GB and gaming hardware","256 GB और गेमिंग हार्डवेयर"),
       l("Dimensity 8400-Ultra and 256 GB. Match the India 6,550 mAh variant, not the 6,000 mAh global variant. Check sustained FPS for your game; 120 Hz is the display rate.", "Dimensity 8400-Ultra और 256 GB। 6,550 mAh वाला भारतीय वेरिएंट देखें, 6,000 mAh वाला ग्लोबल नहीं। 120 Hz स्क्रीन का आँकड़ा है; अपने गेम का लंबे सेशन वाला FPS टेस्ट देखें।"),
       "6.67″ · 2712 × 1220 · 120 Hz AMOLED", l("90 W adapter listed by Flipkart","Flipkart लिस्टिंग में 90 W अडैप्टर")),
      ("nothing", l("2× portraits and a wider lens choice","2× पोर्ट्रेट और ज़्यादा लेंस"),
       l("Dedicated 2× telephoto and an ultrawide. An adapter or any fee can take the total over ₹25,000.", "अलग 2× टेलीफ़ोटो और अल्ट्रावाइड। अडैप्टर या कोई शुल्क जोड़ने पर कुल ₹25,000 से ऊपर जा सकता है।"),
       "6.77″ · 2392 × 1080 · 120 Hz AMOLED", l("50 W supported; adapter not in box","50 W सपोर्ट; अडैप्टर बॉक्स में नहीं")),
    )
    choices=[]; rows=[]; options=[f'<option value="">{l("Enter manually","खुद कीमत डालें")}</option>']
    for key, need, note, screen, box in data:
        x=ITEMS[key]
        price=x["price"]
        assert 0 < price < 25000
        variant=f'{x["ram"]} GB / {x["storage"]} GB · {x["variant"]}'
        name=escape(x["name"])
        maker=link(x["maker"],l("Manufacturer specs","कंपनी के स्पेक्स"))
        detail=link(("/hi" if hi else "")+x["route"],l("Full India specs","पूरे भारतीय स्पेक्स"))+" · " if x["route"] else ""
        extra=SUPPORT.get(key) if key in ("poco","nothing") else None
        source=detail+maker+(" · "+link(extra[0],extra[2 if hi else 1]) if extra else "")
        shop=link(x["url"],l("Exact Flipkart listing ↗","सही Flipkart लिस्टिंग ↗"),retail=True)
        choices.append(f'<article><h3>{need}</h3><p><a href="#u25-{key}">{name}</a></p><p>{note}</p></article>')
        rows.append(f'<tr id="u25-{key}"><th scope="row">{name}<span>{escape(variant)}</span>{source}</th>'
                    f'<td>{screen}</td><td>{x["battery"]:,} mAh<span>{box}</span></td>'
                    f'<td><strong>₹{price:,}</strong> · <time datetime="{REVIEWED}">{REVIEWED}</time><span>{shop}</span></td></tr>')
        options.append(f'<option value="{price}">{name} · ₹{price:,} ({REVIEWED})</option>')
    labels=(l("Exact India variant","सही भारतीय वेरिएंट"),l("Display","डिस्प्ले"),l("Battery and charger","बैटरी और चार्जर"),l("Dated phone-only price","तारीख़ वाली फ़ोन कीमत"))
    def field(k,label,help_text,required=False):
        return (f'<label for="u25-{k}">{label}<input id="u25-{k}" aria-describedby="u25-{k}-help" '
                f'type="text" inputmode="decimal" maxlength="18" {"required" if required else ""}>'
                f'<small id="u25-{k}-help">{help_text}</small></label>')
    extras = (l("Extra charger or accessories (₹)", "अलग से चार्जर या एक्सेसरी (₹)"),
              l("Only add items you need that are not included in the amount above.",
                "सिर्फ़ वह ज़रूरी सामान जोड़ें जो ऊपर की रकम में शामिल नहीं है।"))
    checkout = field("payable",l("Final amount shown by the store (₹)","दुकान पर दिख रही अंतिम रकम (₹)"),
                     l("Copy the amount payable after delivery charges and any applied discounts. Do not subtract them again.",
                       "डिलीवरी और लगी हुई छूट के बाद भुगतान वाली रकम लिखें। छूट दोबारा न घटाएँ।"),True)
    itemized = "".join((
        field("base",l("Phone price before discounts (₹)","छूट से पहले फ़ोन की कीमत (₹)"),
              l("Use the phone-only price before the discounts below.","नीचे वाली छूट घटाने से पहले सिर्फ़ फ़ोन की कीमत लिखें।"),True),
        field("delivery",l("Delivery and fees (₹)","डिलीवरी और शुल्क (₹)"),
              l("Enter the fee shown for your PIN. Leave blank if unknown.","अपने पिनकोड का शुल्क लिखें। पता न हो तो खाली छोड़ें।")),
        field("bank",l("Applied bank discount (₹)","लगी हुई बैंक छूट (₹)"),
              l("Enter only a confirmed instant discount, not a later cashback.","सिर्फ़ पक्की तत्काल छूट लिखें, बाद का कैशबैक नहीं।")),
        field("exchange",l("Accepted exchange credit (₹)","मंज़ूर एक्सचेंज छूट (₹)"),
              l("Enter only the exchange credit accepted by the store.","सिर्फ़ दुकान की मंज़ूर एक्सचेंज छूट लिखें।")),
        field("estimate-extra",*extras),
    ))
    return f'''<div class="cw-u15-buyer" id="u25-buyer-guide">
<p>{l("Start with what you need: spend less for a good screen, get OIS, buy more storage, or choose a real zoom lens. Keep money aside for a charger if needed.", "अपनी ज़रूरत से शुरू करें: कम खर्च में अच्छी स्क्रीन, OIS, ज़्यादा स्टोरेज या असली ज़ूम लेंस। चार्जर चाहिए तो उसका बजट भी रखें।")}</p>
<nav class="cw-u15-jump" aria-label="{l("On this page","इस पेज पर")}"><a href="#u25-compare">{l("Compare phones","फ़ोन तुलना")}</a><a href="#u25-cost">{l("Calculate total cost","कुल खर्च निकालें")}</a><a href="#u25-check">{l("Before you pay","खरीदने से पहले")}</a></nav>
<section><h2>{l("Which one suits you?","आपके लिए कौन-सा सही है?")}</h2><div class="cw-u15-choices">{"".join(choices)}</div></section>
<section id="u25-compare"><h2>{heading}</h2><p>{l("Dated retailer references, not live offers. Delivery by PIN was not confirmed. The Galaxy A36 8 GB / 128 GB listing checked on 10 December was ₹27,999, so it is outside this shortlist. Older saved prices are separate.","ये तारीख़ वाली दुकान की कीमतें हैं, लाइव ऑफ़र नहीं। पिनकोड पर डिलीवरी की पुष्टि नहीं है। 10 दिसंबर को जाँचा गया Galaxy A36 8 GB / 128 GB ₹27,999 था, इसलिए मुख्य सूची से बाहर है। पुरानी दर्ज कीमतें अलग हैं।")}</p>
<div class="cw-u15-table" role="region" aria-label="{heading}" tabindex="0"><table><caption>{l("RAM is physical. Phone prices exclude bank discounts and exchange.","RAM असली है। फ़ोन की कीमत में बैंक और एक्सचेंज छूट नहीं जोड़ी गई है।")}</caption><thead><tr>{"".join(f'<th scope="col">{x}</th>' for x in labels)}</tr></thead><tbody>{"".join(rows)}</tbody></table></div></section>
<section id="u25-cost" class="cw-u15-cost"><h2>{l("What will you actually pay?","कुल कितने देने होंगे?")}</h2>
<p id="u25-cost-help">{l("Have the final amount from the store? Enter it directly. If not, use the separate estimate. This tool does not fetch prices.","दुकान की अंतिम रकम पता है? सीधे वही लिखें। नहीं पता तो अलग से अनुमान लगाएँ। यह टूल दुकान से कीमत नहीं लाता।")}</p>
<form id="u25-cost-form" data-budget="25000" data-locale="{l("en-IN","hi-IN")}" aria-describedby="u25-cost-help">
<label for="u25-mode">{l("How do you want to calculate?","हिसाब कैसे लगाएँ?")}<select id="u25-mode">
<option value="checkout">{l("I have the final store amount","दुकान की अंतिम रकम पता है")}</option>
<option value="estimate">{l("Estimate from individual amounts","अलग-अलग रकम से अनुमान लगाएँ")}</option>
</select></label>
<fieldset id="u25-checkout-fields"><legend>{l("Final store amount","दुकान की अंतिम रकम")}</legend>
<div class="cw-u15-cost-inputs">{checkout}{field("checkout-extra",*extras)}</div></fieldset>
<fieldset id="u25-estimate-fields" hidden disabled><legend>{l("Itemized estimate","अलग-अलग रकम से अनुमान")}</legend>
<label for="u25-preset">{l("Optional example using an old phone price","वैकल्पिक उदाहरण: फ़ोन की पुरानी कीमत")}<select id="u25-preset">{"".join(options)}</select></label>
<div class="cw-u15-cost-inputs">{itemized}</div></fieldset>
<div class="cw-u15-form-actions"><button type="submit">{l("Calculate total","कुल निकालें")}</button><button type="reset">{l("Reset","रीसेट")}</button></div>
<output id="u25-cost-result" aria-live="polite"></output></form>
<script defer src="/assets/under-25000-calculator.js?v=1"></script>
<noscript><p>{l("Without JavaScript, add only any separate accessories to the store’s final amount.","JavaScript बंद हो तो दुकान की अंतिम रकम में सिर्फ़ अलग से खरीदा जाने वाला सामान जोड़ें।")}</p></noscript></section>
</div>'''

"""One Hindi guide: India support cutoffs and verifiable model destinations."""
from html import escape as esc
from python.answer_editorial import fmt, metric_value
from python.phone_research_pages import clean_title

PILOT_QUERY = "long software updates phone under 18000 parents ke liye"
F16 = "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f16-5g-green-128gb-sm-e166pzghins/"
A06_GREEN = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-green-128gb-sm-a066blghins/"
A06_GRAY = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-gray-64gb-sm-a066bzadins/"
F06 = "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f06-bahama-blue-64gb-sm-e066bzbdins/"
F70E = "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70e-5g-spotlight-blue-128gb-sm-e076bdbbins/"
F70E_LAUNCH = "https://news.samsung.com/in/samsung-india-unveils-galaxy-f70e-5g-with-showstopper-camera-ultra-smooth-display-premium-leather-finish"
F16_PRICE = "https://www.flipkart.com/samsung-galaxy-f16-5g-glam-green-128-gb/p/itm05d1354ab28a9"
DIRECT = ("माँ-पापा के लिए फ़ोन ले रहे हैं? सिर्फ़ ‘चार साल अपडेट’ मत देखें। "
          "कंपनी ने किस तारीख़ तक सिक्योरिटी पैच देने की बात कही है, उससे शुरू करें। "
          "₹18,000 का बजट है तो उसी स्टोरेज वाले वेरिएंट का दाम और डिलीवरी का खर्च भी मिलाएँ।")
LINKS = {
    "samsung|galaxy f16 5g": F16,
    "samsung|galaxy a06 5g": "/hi/phones/samsung-galaxy-a06-5g/",
    "samsung|galaxy a06 5g light": A06_GRAY,
    "samsung|galaxy f06 5g bahama": F06,
    "cmf|phone 1": "https://in.nothing.tech/products/cmf-phone-1",
    "oneplus|n6 lite": "/hi/phones/oneplus-n6-lite/",
    "realme|narzo 100 lite 5g frost": "https://www.realme.com/in/realme-narzo-100-lite-5g/specs",
    "lava|virat v1 5g": "#parents-spec-virat-v1-5g",
    "realme|p3": "https://www.realme.com/in/realme-p3-5g/specs",
    "samsung|galaxy f70e 5g": "/hi/phones/samsung-galaxy-f70e-5g/",
    "lava|bold n2": "#parents-spec-bold-n2",
    "lava|virat v1": "#parents-spec-virat-v1",
    "samsung|galaxy f05": "/hi/phones/samsung-galaxy-f05/",
}
# The same Galaxy A06 5G appears with different India SKU records. Keep both
# rows and source links, never present them as two model recommendations.
CUTOFFS = {
    "samsung|galaxy f16 5g": ("31 अक्टूबर 2030", F16),
    "samsung|galaxy a06 5g": ("31 मार्च 2030", A06_GREEN),
    "samsung|galaxy a06 5g light": ("31 मार्च 2030", A06_GRAY),
    "samsung|galaxy f06 5g bahama": ("31 मार्च 2030", F06),
    "samsung|galaxy f70e 5g": ("31 जनवरी 2032", F70E),
}
NAMES = {
    "realme|p3": "realme P3 5G",
    "lava|bold n2": "Lava Bold N2 (4G)",
    "lava|virat v1": "Lava Virat V1 (4G)",
}
# Retail listing confirms 17.14 cm for the specific Virat V1 5G, not the 4G.
VIRAT_RETAIL_SPECS = "https://www.flipkart.com/lava-virat-v1-arya-blue-64-gb/p/itm371b7f48b3eb1"


def link(card):
    return LINKS.get(card["model_key"])


def named_url(url, text):
    return f'<a href="{esc(url, quote=True)}">{esc(text)}</a>'



def comparison(rows, spec, model_title, compare_id):
    body, small_specs, shown = [], [], set()
    for card in rows:
        key = card["model_key"]
        # Colour listings of one phone carry the same maker facts: one row each.
        shown_name = clean_title(model_title(card)).casefold()
        if shown_name in shown:
            continue
        shown.add(shown_name)
        name = NAMES.get(key, clean_title(model_title(card)))
        url = link(card)
        heading = named_url(url, name) if url else esc(name) + ' <small>सीधा स्पेक लिंक पुष्टि नहीं</small>'
        values = {}
        for col in ("security", "battery", "screen"):
            value = metric_value(card, col, spec)
            values[col] = esc(fmt(col, value, True)) if value is not None else "पुष्टि नहीं हुई"
        if key == "samsung|galaxy f70e 5g":
            values["security"] = named_url(F70E_LAUNCH, "6 साल")
        if key in CUTOFFS:
            date, source = CUTOFFS[key]
            values["security"] += "<br>" + named_url(source, date) + " तक"
        if key == "lava|virat v1 5g":
            values["screen"] = named_url(VIRAT_RETAIL_SPECS, "6.75 इंच (विक्रेता स्पेक्स)")
        if key == "samsung|galaxy f70e 5g":
            heading += "<br><small>13 दिसंबर की 6/128 GB लिस्टिंग ₹18,999: बजट से ऊपर</small>"
        body.append(f'<tr><th scope="row">{heading}</th>' + "".join(f"<td>{v}</td>" for v in values.values()) + "</tr>")
        if url and url.startswith("#"):
            small_specs.append(f'<article id="{esc(url[1:])}" class="answer-model"><h3>{esc(name)}</h3>'
                               f'<p>बैटरी: {values["battery"]} · स्क्रीन: {values["screen"]}। '
                               f'सिक्योरिटी अपडेट: {values["security"]}। ये सहेजे हुए मॉडल स्पेक्स हैं, आज की कीमत नहीं।</p></article>')
    tails = ('<section aria-label="लावा के दर्ज स्पेक्स"><h3>इन Lava मॉडलों के सहेजे हुए स्पेक्स</h3>'
             '<p>ब्रांड के पेज इस जाँच में नहीं खुले, इसलिए फ़ोन का नाम इसी पेज पर उसके दर्ज स्पेक्स तक ले जाता है।</p>'
             + "".join(small_specs) + "</section>") if small_specs else ""
    return (f'<section class="answer-numbers" id="{esc(compare_id)}"><h2>सिक्योरिटी अपडेट कब तक मिलेंगे?</h2>'
            '<p>नीचे तारीख़ वहीं दी है जहाँ कंपनी के भारतीय पेज पर लिखी है। अपडेट का वादा खरीद की तारीख़ से दोबारा शुरू नहीं होता। '
            'Galaxy A06 की दो पंक्तियाँ एक ही मॉडल के अलग वेरिएंट हैं।</p>'
            f'<p>{named_url(F16_PRICE, "Galaxy F16 5G 8/128 GB Glam Green: ₹15,499 · Flipkart")} '
            '(13 दिसंबर 2026 की दर्ज कीमत, शुल्क और डिलीवरी से पहले)। बाकी पंक्तियाँ शोध रिकॉर्ड हैं, आज के ऑफ़र नहीं।</p>'
            '<div class="table-wrap" tabindex="0" role="region" aria-label="अपडेट, बैटरी और स्क्रीन की तुलना">'
            '<table class="answer-glance" data-parents-support><caption>भारतीय मॉडल, अपडेट और सीधे स्पेक्स</caption>'
            '<thead><tr><th scope="col">फ़ोन</th><th scope="col">अपडेट का वादा और आखिरी तारीख़</th>'
            '<th scope="col">बैटरी</th><th scope="col">स्क्रीन</th></tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div>{tails}</section>')

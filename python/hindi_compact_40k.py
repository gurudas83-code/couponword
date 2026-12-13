"""Width and weight, not just diagonal size, on one Hindi buyer guide."""
QUERY = "40000 tak compact phone mobile daily use"
LINKS = {
    "google|pixel 7a": "#compact-pixel-7a-specs",
    "oppo|f33 pro 5g": "https://www.oppo.com/in/smartphones/series-f/f33-pro-5g/specs/",
    "poco|x7 pro": "/hi/phones/poco-x7-pro/",
    "oppo|a5 5g": "https://www.oppo.com/in/smartphones/series-a/a5-5g/specs/",
    "realme|p3": "https://www.realme.com/in/realme-p3-5g/specs",
    "cmf|phone 1": "https://in.nothing.tech/products/cmf-phone-1",
    "lava|agni 4": "#compact-lava-agni-4-specs",
    "samsung|galaxy f70 pro 5g": "/hi/phones/samsung-galaxy-f70-pro-5g/",
    "samsung|galaxy f70e 5g": "/hi/phones/samsung-galaxy-f70e-5g/",
    "samsung|galaxy m17e 5g": "/hi/phones/samsung-galaxy-m17e-5g/",
    "samsung|galaxy m47 5g": "/hi/phones/samsung-galaxy-m47-5g/",
    "nothing|phone 2a": "https://checkout.nothing.tech/pages/phone-2a",
    "oppo|reno12": "https://www.oppo.com/in/smartphones/series-reno/reno12/specs/",
    "samsung|galaxy a06 5g": "/hi/phones/samsung-galaxy-a06-5g/",
    "samsung|galaxy a06 5g light": "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-gray-64gb-sm-a066bzadins/",
}
DIRECT = (
    "एक हाथ से चलाने के लिए स्क्रीन के इंच से पहले फ़ोन की चौड़ाई देखें। Google Pixel 7a 72.9 मिमी चौड़ा है, "
    "OPPO F33 Pro 5G से करीब 2.3 मिमी कम, जबकि दोनों का वज़न करीब 194 ग्राम है। "
    "अगर मौजूदा फ़ोन हाथ में ठीक बैठता है तो उसे कवर समेत नापें और उसी से तुलना करें। दाम या स्टॉक की नई पुष्टि नहीं हुई है।"
)


def link(card):
    return LINKS.get(card["model_key"])


def width_table():
    return (
        '<section class="answer-numbers" id="compact-width"><h2>एक हाथ से चलाना है? चौड़ाई और वज़न साथ देखें</h2>'
        '<p>ये कंपनी के माप हैं, कवर के बिना। फ़ोन पकड़कर ऊपर का कोना छू पाते हैं या नहीं, '
        'यह आपकी पकड़ और फ़ोन की ऊँचाई पर भी निर्भर है।</p>'
        '<div class="table-wrap" tabindex="0" role="region" aria-label="तीन फ़ोनों की चौड़ाई और वज़न">'
        '<table class="answer-glance" data-compact-width><thead><tr><th scope="col">फ़ोन</th><th scope="col">स्क्रीन</th>'
        '<th scope="col">फ़ोन की चौड़ाई</th><th scope="col">कवर के बिना वज़न</th></tr></thead><tbody>'
        '<tr><th scope="row"><a href="#compact-pixel-7a-specs">Google Pixel 7a</a></th><td>6.1 इंच</td><td>72.9 मिमी</td><td>193.5 ग्राम</td></tr>'
        '<tr><th scope="row"><a href="https://www.oppo.com/in/smartphones/series-f/f33-pro-5g/specs/">OPPO F33 Pro 5G</a></th><td>6.57 इंच</td><td>लगभग 75.2 मिमी</td><td>लगभग 194 ग्राम</td></tr>'
        '<tr><th scope="row"><a href="/hi/phones/poco-x7-pro/">POCO X7 Pro 5G</a></th><td>6.67 इंच</td><td>75.24 मिमी</td><td>195 ग्राम (प्लास्टिक), 198 ग्राम (PU)</td></tr>'
        '</tbody></table></div><p>POCO और OPPO की चौड़ाई करीब बराबर है, भले स्क्रीन के इंच अलग हों। '
        'माप <a href="https://www.mi.com/global/support/faq/details/KA-522489/">Xiaomi के स्पेक्स</a> और निर्माता दस्तावेज़ से हैं। '
        'ये तीन माप उदाहरण हैं, आज की कीमत के आधार पर चुनी सूची नहीं।</p></section>'
    )


def local_specs():
    return (
        '<section aria-label="दो फ़ोनों के दर्ज स्पेक्स">'
        '<article class="answer-model" id="compact-pixel-7a-specs"><h3>Google Pixel 7a: दर्ज स्पेक्स</h3>'
        '<p>6.1 इंच OLED, 4,385 mAh सामान्य क्षमता। 152 × 72.9 × 9.0 मिमी और 193.5 ग्राम। '
        'माप <a href="https://support.google.com/pixelphone/answer/7158570?hl=en-419">Google के हार्डवेयर स्पेक्स</a> से हैं।</p></article>'
        '<article class="answer-model" id="compact-lava-agni-4-specs"><h3>Lava Agni 4: दर्ज स्पेक्स</h3>'
        '<p>6.67 इंच AMOLED और 5,000 mAh सामान्य क्षमता। ये तुलना के सहेजे हुए स्पेक्स हैं; '
        'इस जाँच में Lava का पेज सीधे नहीं खुला।</p></article></section>'
    )

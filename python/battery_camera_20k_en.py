"""Battery-first choices for the English ₹20k buyer answer."""
from html import escape

LEAD = ("If battery life comes first, compare how long phones last on your kind of day. "
        "Then use a real photo or video sample to decide which camera is good enough.")
DIRECT = ("Start with the vivo T4x 5G if you want a 6,500 mAh battery and a 50 MP main camera. "
          "Compare the realme NARZO 100 Lite 5G for more listed capacity, or the realme P3 5G for "
          "a 16 MP selfie camera and documented rear 4K recording. All three have dated under-₹20,000 "
          "budget records. None is a tested battery or camera winner.")

P3_SOURCE = "https://www.realme.com/in/realme-p3-5g/specs"
PICKS = (
    ("realme NARZO 100 Lite 5G", "https://www.realme.com/in/realme-narzo-100-lite-5g/specs",
     "7,000 mAh · 15 W", "13 MP main, 5 MP front. Check sample photos before giving up the higher-resolution cameras below."),
    ("vivo T4x 5G", "https://www.vivo.com/in/products/param/t4x-5g",
     "6,500 mAh · 44 W", "50 MP main with autofocus, 8 MP front. Try a close-up of a document at 1×."),
    ("realme P3 5G", P3_SOURCE,
     "6,000 mAh · 45 W", "50 MP main, 16 MP front. The maker lists rear 4K/30 fps, and separately lists EIS at 1080p/60 fps."),
)


def with_verified_camera(card):
    if card.get("model_key") != "realme|p3":
        return card
    field = {"value": 50, "label": "Main camera", "unit": "MP", "source_url": P3_SOURCE,
             "checked_at": "2026-12-17", "applicability": "MODEL_SHARED",
             "evidence_status": "WORKBOOK_MANUFACTURER_REVIEW"}
    return dict(card, specifications={**(card.get("specifications") or {}), "rear_main_mp": field})


def compare(section_id, history):
    rows = "".join(
        f'<tr><th scope="row"><a href="{escape(url, quote=True)}">{escape(name)}</a></th>'
        f'<td>{escape(battery)}</td><td>{escape(camera)}</td></tr>'
        for name, url, battery, camera in PICKS
    )
    return (
        f'<section class="answer-numbers" id="{escape(section_id, quote=True)}">'
        '<h2>Three ways to balance battery and camera</h2>'
        '<p>Battery capacity and maximum wired charging are maker figures, not measured runtime or charge times. '
        'More megapixels do not guarantee better photos.</p>'
        '<div class="table-wrap" role="region" tabindex="0" aria-label="Battery and camera comparison">'
        '<table class="answer-glance" data-battery-camera-picks>'
        '<caption>Manufacturer specifications for three shortlisted India models</caption>'
        '<thead><tr><th scope="col">Phone and source</th><th scope="col">Battery and charging</th>'
        f'<th scope="col">Camera trade-off</th></tr></thead><tbody>{rows}</tbody></table></div>'
        '<details class="answer-price-archive" id="battery-camera-more"><summary>Show all dated-budget models</summary>'
        '<p>Not confirmed means the available evidence does not establish a value. '
        'It is not the same as a maker-confirmed “No”.</p>'
        f'{history}</details></section>'
    )


BUDGET = (
    '<section class="answer-step"><h2>Stick to ₹20,000 unless the camera trade-off is real</h2>'
    '<p>If main-camera optical stabilisation (OIS) is a must, compare the '
    '<a href="/answers/ois-camera-phone-under-25000/">₹25,000 OIS guide</a> before stretching. '
    'OIS helps with hand shake, not a moving subject. Check the exact variant’s delivered price without conditional discounts.</p></section>'
)

METHOD = (
    '<section id="answer-method"><h2>Compare the day and the photo you actually need</h2><ol>'
    '<li><strong>Battery:</strong> If you use Maps away from Wi-Fi, look for runtime tests with a similar screen '
    'brightness and cellular workload. A Wi-Fi video loop doesn’t answer that question.</li>'
    '<li><strong>Camera:</strong> Take the same indoor photo on both phones. For documents, look for readable fine print. '
    'For family pictures, use a subject that moves and check the face, not just the background.</li>'
    '</ol></section>'
)

FAQ = (
    '<section class="answer-faq"><h2>Questions about battery-first phones</h2>'
    '<details><summary>Does 7,000 mAh guarantee longer runtime than 6,500 mAh?</summary>'
    '<p>No. The screen, signal and apps affect how quickly each phone uses that capacity.</p></details>'
    '<details><summary>Does the P3’s listed electronic stabilisation confirm OIS?</summary>'
    '<p>No. Electronic image stabilisation (EIS) adjusts video digitally. It does not establish optical stabilisation.</p></details>'
    '</section>'
)

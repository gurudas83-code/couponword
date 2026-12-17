"""English ₹20k guide: compare the phone, India box and charger protocol."""
from html import escape

ROWS = (
    ("realme P3 5G", "https://www.realme.com/in/realme-p3-5g/specs",
     "45 W", "45 W adapter and USB-C cable listed."),
    ("OPPO K14x 5G", "https://www.oppo.com/in/smartphones/series-k/k14x-5g/specs/",
     "45 W SUPERVOOC; 33 W PPS; 13.5 W USB-PD",
     "Charger and USB cable listed; adapter rating not stated in the packing list."),
    ("OPPO A5 5G", "https://www.oppo.com/in/smartphones/series-a/a5-5g/specs/",
     "45 W SUPERVOOC; 33 W PPS; 13.5 W USB-PD",
     "Charger and USB cable listed; adapter rating not stated in the packing list."),
)


def compare(section_id, history):
    rows = "".join(
        f'<tr><th scope="row"><a href="{escape(url, quote=True)}">{escape(name)}</a></th>'
        f'<td>{escape(rating)}</td><td>{escape(box)}</td></tr>'
        for name, url, rating, box in ROWS
    )
    return (
        f'<section id="{escape(section_id, quote=True)}" class="answer-numbers">'
        '<h2>Which charger gets you to 45 W?</h2>'
        '<p>These three phones are tied at 45 W on paper. The figures below are maker ratings, '
        'not measured charge times. Check the exact retail pack and add any adapter or cable you need '
        'to the delivered price.</p>'
        '<div class="table-wrap" role="region" aria-label="India charger comparison" tabindex="0">'
        '<table class="answer-glance" data-charging-20k><caption>Maker specifications and India packing lists</caption>'
        '<thead><tr><th scope="col">Phone and source</th><th scope="col">Supported wired charging</th>'
        '<th scope="col">What the maker lists in the box</th></tr></thead>'
        f'<tbody>{rows}</tbody></table></div>'
        '<details id="charging-more" class="answer-price-archive">'
        '<summary>Show the complete dated-budget model list</summary>'
        f'{history}</details></section>'
    )


METHOD = (
    '<section id="answer-method"><h2>Check the charger you already own</h2>'
    '<p>Read the adapter label or spec sheet. PPS is an adjustable mode within USB Power Delivery '
    '(USB-PD); a USB-PD label alone does not confirm PPS. On the two OPPO models above, a compatible '
    'PPS mode is rated up to 33 W, versus up to 13.5 W on standard USB-PD. The wattage printed on '
    'the charger does not guarantee what the phone will draw.</p>'
    '<p>To compare quick top-ups, look for elapsed time over the same battery interval, such as '
    '20% to 80%, with compatible equipment and similar starting temperatures.</p></section>'
)

FAQ = (
    '<section class="answer-faq"><h2>Questions about buying a charger</h2>'
    '<details><summary>Does a higher-watt USB-C charger always charge faster?</summary>'
    '<p>No. The phone and adapter must agree on a charging mode, and the cable must support it.</p></details>'
    '<details><summary>Is a 6,500 mAh phone always slower to fill than a 6,000 mAh phone?</summary>'
    '<p>No. Capacity is only one factor. The phones can draw different amounts of power during a session.</p></details>'
    '</section>'
)

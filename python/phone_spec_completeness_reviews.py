"""Fill missing, exact-model technical details without touching shopping/ranking inputs."""
from datetime import date
from functools import lru_cache
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from python.phone_graphics_evidence import _device_source

DATA = Path(__file__).resolve().parents[1] / "data" / "phone_spec_completeness_reviews.json"
ALLOWED = frozenset("""
storage_options storage_gb cpu_layout neural_engine display_brightness dimensions weight rear_video build_material
battery_endurance wireless_charging wifi bluetooth positioning sim_type nfc charging_port
speaker_system phone_sensors wired_charge_reference audio_jack usb_otg
storage_expansion ram_capacity ram_type storage_type security_hardware battery_rated_mah battery_mah storage_chip
ois comparison_software rear_ultrawide_note ip_rating security_cadence comparison_refresh_note display_resolution
chipset gpu display_type rear_camera_system battery_capacity_description front_camera_detail
""".split())

# Exact handset display reporting, not flicker/PWM, game frame rate or a sibling panel.
INDEPENDENT_REFRESH = {
    'apple|iphone 11':
        'https://www.phonearena.com/reviews/iphone-16e-vs-iphone-11_id7016',
    'apple|iphone 13':
        'https://www.notebookcheck.net/Apple-iPhone-13-Smartphone-Review-High-quality-Apple-phone-with-an-even-brighter-display.572153.0.html',
    'apple|iphone 15':
        'https://www.notebookcheck.net/Apple-iPhone-15-smartphone-in-review-The-Apple-phone-finally-zooms-in-closer.762555.0.html',
    'apple|iphone 15 256gb':
        'https://www.notebookcheck.net/Apple-iPhone-15-smartphone-in-review-The-Apple-phone-finally-zooms-in-closer.762555.0.html',
    'apple|iphone 15 512gb':
        'https://www.notebookcheck.net/Apple-iPhone-15-smartphone-in-review-The-Apple-phone-finally-zooms-in-closer.762555.0.html',
    'apple|iphone 15 plus':
        'https://www.indiatoday.in/technology/reviews/story/iphone-15-plus-review-vs-iphone-15-a-pro-in-all-but-name-2441914-2023-09-28',
    'apple|iphone 15 plus 256gb':
        'https://www.indiatoday.in/technology/reviews/story/iphone-15-plus-review-vs-iphone-15-a-pro-in-all-but-name-2441914-2023-09-28',
    'apple|iphone 16':
        'https://www.notebookcheck.net/Apple-iPhone-16-smartphone-review-More-innovations-than-one-would-think.908118.0.html',
    'apple|iphone 16 plus':
        'https://www.notebookcheck.net/Apple-iPhone-16-Plus-smartphone-review-The-big-one-with-a-new-design-and-lots-of-buttons.895629.0.html',
    'apple|iphone 16e 256gb':
        'https://www.notebookcheck.net/Apple-s-new-budget-wonder-weapon-against-the-competition-Apple-iPhone-16e-review.1009234.0.html',
    'apple|iphone 16e iphone se 4':
        'https://www.notebookcheck.net/Apple-s-new-budget-wonder-weapon-against-the-competition-Apple-iPhone-16e-review.1009234.0.html',
    'apple|iphone 17e':
        'https://www.notebookcheck.net/A-big-seller-despite-many-cut-corners-Apple-iPhone-17e-smartphone-review.1260530.0.html',
    'apple|iphone 17e 512gb':
        'https://www.notebookcheck.net/A-big-seller-despite-many-cut-corners-Apple-iPhone-17e-smartphone-review.1260530.0.html',
    'apple|iphone se 2022 iphone se 3':
        'https://www.dxomark.com/apple-iphone-se-2022-display-test/',
}

APPLE_INDIA_PRODUCT_SPECS = {
    "apple|iphone 18 pro": "https://www.apple.com/in/iphone-18-pro/specs/",
    "apple|iphone 18 pro max": "https://www.apple.com/in/iphone-18-pro/specs/",
    "apple|iphone air": "https://www.apple.com/in/iphone-air/specs/",
}

# Fixed exact India listing paths, never offer/price evidence.
EXACT_BRAND_CAMPAIGN = {
    'motorola|edge 70': 'https://www.youtube.com/watch?v=0p7VsJv8A-Q',
    'poco|x8 5g': 'https://www.poco.in/product-details/X8',
    'poco|x8 power 5g': 'https://www.poco.in/product-details/X8Power',
    'poco|x8 pro max': 'https://www.poco.in/product-details/X8ProMax',
    'poco|c85 5g': 'https://www.poco.in/product-details/C85',
    'poco|f7': 'https://www.poco.in/product-details/F7',
    'poco|m7 5g': 'https://www.poco.in/product-details/M75G',
    'poco|m7 pro': 'https://www.poco.in/product-details/M7Pro',
    'poco|m8 power 5g': 'https://www.poco.in/product-details/M8Power',
    'poco|x7 pro': 'https://www.poco.in/product-details/X7Pro',
    'poco|x7 pro 5g': 'https://www.poco.in/product-details/X7Pro',
    "karbonn|rebel": "https://karbonnr-bel.com/",
    "karbonn|rebel pro": "https://karbonnr-bel.com/rebel-pro",
}
EXACT_LAUNCH_FIELD = {
    ("tecno|camon 50 ultra", "weight"): "https://www.moneycontrol.com/technology/tecno-camon-50-ultra-with-144hz-oled-display-mediatek-dimensity-7400-soc-launched-in-india-article-13977274.html",
    ("lava|blaze duo 3", "weight"): "https://www.gadgets360.com/mobiles/news/lava-blaze-duo-3-india-launch-teaser-amazon-listing-specifications-features-10755630",
    ("lava|bold n2 lite", "weight"): "https://www.gadgets360.com/mobiles/news/lava-bold-n2-lite-price-in-india-launch-sale-date-specifications-features-11295122",
    ("motorola|moto g34 5g", "weight"): "https://www.gadgets360.com/mobiles/news/moto-g34-5g-india-price-launch-specifications-sale-january-17-flipkart-features-4828196",
    ('lava|virat v1 pro 5g', 'wired_charge_reference'): 'https://www.fonearena.com/blog/490280/lava-virat-v1-pro-5g-price-specifications.html',
}

EXACT_LAUNCH = {
    'infinix|hot 30i': 'https://www.digit.in/infinix-hot-30i-launched-in-india-here-are-its-5-key-features-67478',
    'lava|blaze duo 3': 'https://www.fonearena.com/blog/473707/lava-blaze-duo-3-price-specifications.html',
    'karbonn|rebel pro': 'https://www.gadgets360.com/mobiles/news/karbonn-rebel-pro-price-in-india-launch-sale-date-specifications-features-12270692',
    'karbonn|rebel': 'https://www.gadgets360.com/mobiles/news/karbonn-rebel-pro-price-in-india-launch-sale-date-specifications-features-12270692',
    'infinix|hot 11': 'https://www.gadgets360.com/mobiles/news/infinix-hot-11-11s-price-in-india-rs-8999-10999-launch-sale-date-september-21-specifications-mediatek-helio-g70-g88-soc-2544115',
    'xiaomi|14 ultra': 'https://www.fonearena.com/blog/418736/xiaomi-14-ultra-price-india-specifications.html',
    'xiaomi|14': 'https://www.fonearena.com/blog/418733/xiaomi-14-price-india-specifications.html',
    'samsung|galaxy m14 4g': 'https://www.fonearena.com/blog/418666/samsung-galaxy-m14-4g-price-india-specifications.html',
    'samsung|galaxy m17 5g': 'https://www.fonearena.com/blog/466390/samsung-galaxy-m17-5g-price-india-specifications.html',
    'samsung|galaxy m17 5g mobile moonlight': 'https://www.fonearena.com/blog/466390/samsung-galaxy-m17-5g-price-india-specifications.html',
    'samsung|galaxy m17 5g mobile sapphire': 'https://www.fonearena.com/blog/466390/samsung-galaxy-m17-5g-price-india-specifications.html',
    'samsung|galaxy m47 5g': 'https://www.fonearena.com/blog/486075/samsung-galaxy-m47-5g-price-india-specifications.html',
    'samsung|galaxy f16 5g': 'https://www.fonearena.com/blog/448621/samsung-galaxy-f16-5g-price-india-specifications.html',
    'samsung|galaxy f70 5g': 'https://www.gadgets360.com/mobiles/news/samsung-galaxy-f70-5g-price-in-india-goes-on-sale-offers-discounts-specifications-features-12209686',
    'samsung|galaxy f70 pro 5g': 'https://www.fonearena.com/blog/488661/samsung-galaxy-f70-pro-5g-price-india-specifications.html',
    'realme|gt 7 pro': 'https://www.gadgets360.com/mobiles/news/realme-gt-7-pro-price-india-launch-sale-date-specifications-7107990',
    'realme|narzo 100x 5g midnight': 'https://www.gadgets360.com/mobiles/news/realme-narzo-100x-5g-price-in-india-launch-specifications-features-11773821',
    'realme|p3': 'https://www.fonearena.com/blog/461755/realme-p4-series-realme-p3-series-android-updates-extended.html/amp',
    'realme|p3 ultra': 'https://www.fonearena.com/blog/461755/realme-p4-series-realme-p3-series-android-updates-extended.html/amp',
    'realme|p4 pro': 'https://www.fonearena.com/blog/461755/realme-p4-series-realme-p3-series-android-updates-extended.html/amp',
    'poco|x8 power 5g': 'https://www.fonearena.com/blog/491520/poco-x8-power-5g-price-india-specifications.html',
    'poco|m7 5g': 'https://www.business-standard.com/technology/gadgets/poco-m7-budget-5g-smartphone-launched-with-snapdragon-4-gen-2-price-specs-125030300421_1.html',
    'poco|x6 neo 5g': 'https://www.fonearena.com/blog/419075/poco-x6-neo-price-india-specifications.html',
    'poco|x6 pro 5g': 'https://www.gadgets360.com/mobiles/news/poco-x6-pro-price-in-india-launch-sale-date-specifications-features-4842656',
    'oneplus|n6 lite': 'https://gadgets.beebom.com/news/oneplus-n6-lite-launched-india-key-specs-price-sale-date',

    "lava|virat v1 5g": "https://www.fonearena.com/blog/488189/lava-virat-v1-5g-price-specifications-virat-v1.html",
    "lava|virat v1 pro 5g": "https://www.gadgets360.com/mobiles/news/lava-virat-v1-pro-5g-price-in-india-launch-specifications-features-11950514",
    "lava|yuva 5g 128gb": "https://www.fonearena.com/blog/425180/lava-yuva-5g-price-specifications.html",
    "lava|bold n2": "https://www.livemint.com/technology/tech-news/lava-bold-n2-launched-in-india-with-a-5-000mah-battery-price-specifications-and-more-11771320468157.html",
    "lava|bold n2 5g": "https://techarcinsights.com/industry-updates/lava-bold-n2-5g-goes-live-on-amazon-on-june-9-at-inr-11999/",
    "lava|bold n2 lite": "https://www.fonearena.com/blog/478879/lava-bold-n2-price-specifications.html",
    "lava|shark 2 5g": "https://www.fonearena.com/blog/483657/lava-shark-2-5g-price-specifications.html",
    "lava|virat v1": "https://www.fonearena.com/blog/488189/lava-virat-v1-5g-price-specifications-virat-v1.html",
}
INDIA_LISTING = {
    # Exact-model Flipkart/Croma listings used only where the maker's India page did not state the field (7 Dec 2026).
    'lava|agni 4': 'https://www.flipkart.com/lava-agni-4-5g-lunar-mist-256-gb/p/itm7260ce75eee29',
    'lava|bold n2': 'https://www.flipkart.com/lava-bold-n2-siachen-white-64-gb/p/itm525af7ffb8e2c',
    'lava|bold n2 5g': 'https://www.flipkart.com/lava-bold-n2-5g-billionaire-blue-64-gb/p/itm8645d1f65952e',
    'lava|bold n2 lite': 'https://www.flipkart.com/lava-bold-n2-lite-kolar-gold-64-gb/p/itmf13defc3865da',
    'lava|yuva 5g 128gb': 'https://www.flipkart.com/lava-yuva-5g-mystic-blue-128-gb/p/itmb4e1b9f316328',
    'motorola|edge 50 fusion': 'https://www.flipkart.com/motorola-edge-50-fusion-marshmallow-blue-256-gb/p/itmdcb7e2baaaa91',
    'motorola|edge 50 pro': 'https://www.flipkart.com/motorola-edge-50-pro-5g-luxe-lavender-256-gb/p/itm11d08450e6a11',
    'motorola|edge 50 ultra': 'https://www.flipkart.com/motorola-edge-50-ultra-5g-nordic-wood-512-gb/p/itm2505749d54461',
    'motorola|edge 60 fusion': 'https://www.flipkart.com/motorola-edge-60-fusion-5g-pantone-zephyr-256-gb/p/itmc9dbbd784b6bc',
    'motorola|edge 60 pro': 'https://www.flipkart.com/motorola-edge-60-pro-pantone-shadow-256-gb/p/itm3823c3f8f3cc9',
    'motorola|edge 70': 'https://www.flipkart.com/motorola-edge-70-pantone-gadget-gray-256-gb/p/itmbaf287a226a0f',
    'motorola|edge 70 max': 'https://www.flipkart.com/motorola-edge-70-max-pantone-dark-shadow-256-gb/p/itm88a700b84927e',
    'motorola|moto g45 5g': 'https://www.flipkart.com/motorola-g45-5g-brilliant-green-128-gb/p/itm4f3bbebe58a57',
    'motorola|moto g86 power': 'https://www.flipkart.com/motorola-g86-power-5g-pantone-golden-cypress-128-gb/p/itm57837c5866aaa',
    'oneplus|12': 'https://www.croma.com/oneplus-12-5g-12gb-ram-256gb-silky-black-/p/304447',
    'oneplus|13': 'https://www.croma.com/oneplus-13-5g-12gb-ram-256gb-black-eclipse-/p/312541',
    'oneplus|13r': 'https://www.croma.com/oneplus-13-5g-12gb-ram-256gb-midnight-ocean-/p/312533',
    'oneplus|13s': 'https://www.croma.com/oneplus-13s-5g-12gb-ram-256gb-black-velvet-/p/315927',
    'oneplus|15': 'https://www.croma.com/oneplus-15-5g-12gb-ram-256gb-infinite-black-/p/319449',
    'oneplus|15r': 'https://www.croma.com/oneplus-15r-5g-12gb-ram-256gb-charcoal-black-/p/319655',
    'oneplus|nord 4': 'https://www.croma.com/oneplus-nord-4-5g-8gb-ram-128gb-oasis-green-/p/308678',
    'oneplus|nord 5': 'https://www.croma.com/oneplus-nord-5-5g-8gb-ram-256gb-phantom-grey-/p/316470',
    'oneplus|nord 6': 'https://www.croma.com/oneplus-nord-6-5g-8gb-ram-256gb-pitch-black-/p/322988',
    'oneplus|nord ce 6 5g': 'https://www.croma.com/oneplus-nord-ce6-5g-8gb-ram-128gb-pitch-black-/p/323007',
    'oneplus|nord ce 6 lite 5g': 'https://www.croma.com/oneplus-nord-ce6-lite-5g-8gb-ram-128gb-hyper-black-/p/322994',
    'oneplus|nord ce4': 'https://www.croma.com/oneplus-nord-ce4-5g-8gb-ram-128gb-marble-/p/305870',
    'poco|x7 pro 5g': 'https://www.flipkart.com/poco-x7-pro-5g-obsidian-black-256-gb/p/itm94b2adca01f05',
    'realme|12 pro plus': 'https://www.croma.com/realme-12-pro-plus-5g-12gb-ram-256gb-explorer-red-/p/304496',
    'realme|c61 6gb ram': 'https://www.flipkart.com/realme-c61-marble-black-128-gb/p/itmd6ddbcefce040',
    'realme|p3': 'https://www.flipkart.com/realme-p3-5g-space-silver-128-gb/p/itm69060f73d27e8',
    'realme|p3 ultra': 'https://www.flipkart.com/realme-p3-ultra-5g-orion-red-256-gb/p/itm50171223b4a05',
    'realme|p4 pro': 'https://www.flipkart.com/realme-p4-pro-5g-birch-wood-128-gb/p/itme41a54752cc21',
    'redmi|note 13 5g': 'https://www.croma.com/redmi-note-13-5g-6gb-ram-128gb-stealth-black-/p/303493',
    'redmi|note 13 pro 5g': 'https://www.flipkart.com/redmi-note-13-pro-5g-arctic-white-256-gb/p/itm43c8866e23d2b',
    'samsung|galaxy a06 5g': 'https://www.flipkart.com/samsung-galaxy-a06-5g-black-128-gb/p/itm2bf1cd87d2bf7',
    'samsung|galaxy a06 5g light': 'https://www.flipkart.com/samsung-galaxy-a06-5g-light-gray-128-gb/p/itm96b00d665631f',
    'samsung|galaxy a36 5g': 'https://www.flipkart.com/samsung-galaxy-a36-5g-awesome-black-256-gb/p/itm5722b4a15349d',
    'samsung|galaxy a56 5g': 'https://www.flipkart.com/samsung-galaxy-a56-5g-awesome-graphite-256-gb/p/itmfc74a277c6fb4',
    'samsung|galaxy f06 5g': 'https://www.flipkart.com/samsung-galaxy-f06-5g-bahama-blue-128-gb/p/itm9acd4c5748761',
    'samsung|galaxy f06 5g bahama': 'https://www.flipkart.com/samsung-galaxy-f06-5g-bahama-blue-128-gb/p/itm9acd4c5748761',
    'samsung|galaxy f36 5g': 'https://www.flipkart.com/samsung-galaxy-f36-5g-black-128-gb/p/itm195a9802ad40d',
    'vivo|y21 5g': 'https://www.croma.com/vivo-y21-5g-8gb-ram-128gb-midnight-blue-/p/322049',
    'xiaomi redmi|redmi note 15': 'https://www.croma.com/redmi-note-15-5g-8gb-ram-128gb-black-/p/320131',
    'xiaomi|14 civi': 'https://www.croma.com/xiaomi-14-civi-5g-8gb-ram-256gb-matcha-green-/p/307339',
    'poco|x7 pro': 'https://www.flipkart.com/poco-x7-pro-5g-obsidian-black-256-gb/p/itm83a82908d7dbb',
    'poco|x8 5g': 'https://www.flipkart.com/poco-x8-fiery-orange-256-gb/p/itmfbdbeb1f0cbe1',
    'redmi|15 5g': 'https://www.flipkart.com/redmi-15-5g-sandy-purple-128-gb/p/itmd7bced8727891',
    'samsung|galaxy a17 5g': 'https://www.flipkart.com/samsung-galaxy-a17-5g-blue-128-gb/p/itm14e4e5394d6c7',
    'tecno|camon 50 ultra': 'https://www.flipkart.com/tecno-camon-50-ultra-5g-nebula-titanium-256-gb/p/itm89fba76dcabdd',
    'tecno|pova 8 5g': 'https://www.flipkart.com/tecno-pova-8-5g-terminal-green-128-gb/p/itm575d24d0ce5fc',
    'tecno|pova 8 pro 5g': 'https://www.flipkart.com/pova-8-pro-5g/p/itmdbdaacf8daef1',
    'tecno|pova curve 2': 'https://www.flipkart.com/tecno-pova-curve-2-5g-melting-silver-128-gb/p/itm1160d6853298d',
    'tecno|pova curve 5g': 'https://www.flipkart.com/tecno-pova-curve-5g-geek-black-128-gb/p/itma403c7d655267',
    'tecno|spark 50 5g': 'https://www.flipkart.com/tecno-spark-50-5g-mint-green-128-gb/p/itmb3923bf4ff9a6',

    'xiaomi redmi|redmi 13 5g': 'https://www.croma.com/redmi-13-5g-6gb-ram-128gb-black-diamond-/p/307689',
    'samsung|galaxy s24 plus': 'https://www.croma.com/samsung-galaxy-s24-plus-5g-12gb-ram-256gb-cobalt-violet-/p/303862',
    'samsung|galaxy s26': 'https://www.croma.com/samsung-galaxy-s26-5g-12gb-ram-256gb-black-/p/321482',
    'samsung|galaxy m14 4g': 'https://www.flipkart.com/samsung-galaxy-m14-sapphire-blue-64-gb/p/itmf0b3183d78466',
    'samsung|galaxy m17e 5g': 'https://www.flipkart.com/samsung-galaxy-m17e-blitz-blue-128-gb/p/itm673a019f689ae',
    'samsung|galaxy f22': 'https://www.flipkart.com/samsung-galaxy-f22-denim-blue-64-gb/p/itmce0a6baf0d54d',
    'samsung|galaxy m04': 'https://www.flipkart.com/samsung-galaxy-m04-light-green-64-gb/p/itm9f66183eb520d',
    'samsung|galaxy m04 128gb': 'https://www.flipkart.com/samsung-galaxy-m04-light-green-128-gb/p/itm6ca17d1326077',
    'samsung|galaxy a07 5g': 'https://www.croma.com/samsung-galaxy-a07-5g-4gb-ram-128gb-black-/p/326646',
    'samsung|galaxy f05': 'https://www.flipkart.com/x/p/itm84a914081ab93',
    "redmi|redmi 13 5g": "https://www.croma.com/redmi-13-5g-6gb-ram-128gb-black-diamond-/p/307689",
    "redmi|redmi 15a 5g": "https://www.croma.com/a/p/322224",
    "redmi|13 5g": "https://www.croma.com/redmi-13-5g-6gb-ram-128gb-black-diamond-/p/307689",
    'poco|x8 power 5g': 'https://www.flipkart.com/poco-x8-power/p/itm353bda5b44384',
    'poco|f7': 'https://www.flipkart.com/poco-f7-5g/p/itm632bdcafce49a',
    'poco|m7 5g': 'https://www.flipkart.com/poco-m7-5g/p/itmf030852464eef',
    'poco|m8 power 5g': 'https://www.flipkart.com/poco-m8-power-5g-black-128-gb/p/itm3a60b0817a5c5',
    'poco|x6 neo 5g': 'https://www.flipkart.com/poco-x6-neo-5g-astral-black-128-gb/p/itm62ea93415afb4',
    'oneplus|n6x 5g': 'https://www.vijaysales.com/p/259647/oneplus-n6x-5g-4gb-ram-128gb-storage-mediatek-dimensity-6360-apex-7000mah-battery-13mp-ai-camera-ice-blue',

    'nothing|phone 4b': 'https://www.croma.com/nothing-phone-4b-5g-8gb-ram-128gb-white-/p/324572',
    'oneplus|15r 16gb 512gb': 'https://www.reliancedigital.in/product/oneplus-15r-5g-512-gb-16-gb-ram-mint-breeze-mobile-phone-mqjdtq-10197596',

    'motorola|moto g34 5g': 'https://www.flipkart.com/motorola-g34-5g-charcoal-black-128-gb/p/itm357c0dba433c3',
    'nothing|phone 3': 'https://www.croma.com/nothing-phone-3-5g-12gb-ram-256gb-black-/p/316736',
    'nothing|phone 4a pro': 'https://www.croma.com/nothing-phone-4a-pro-5g-8gb-ram-256gb-black-/p/322005',

    "lava|virat v1 pro 5g": "https://www.flipkart.com/lava-virat-v1-pro-5g-spiti-frost-128-gb/p/itmd2711f16b802e",
    "lava|blaze duo 3": "https://www.flipkart.com/lava-blaze-duo-3-moonlight-black-128-gb/p/itm4fa1bac60d2a9?ov_redirect=true",
    "infinix|hot 11": "https://www.flipkart.com/infinix-hot-11-silver-wave-64-gb/p/itmd3fa090280783",
    "infinix|hot 30i": "https://www.flipkart.com/infinix-hot-30i-glacier-blue-128-gb/p/itm8b42a43b35895",
    "infinix|note 40x 5g": "https://www.flipkart.com/infinix-note-40x-5g-starlit-black-256-gb/p/itm9c39960257804",
}
# Model-specific manufacturer documents hosted outside their product domains.
EXACT_MANUFACTURER_DOCUMENT = {
    ('oppo|a6 pro', 'ram_capacity'): 'https://www.oppo.com/in/smartphones/series-a/a6-pro-5g/specs/',
    ('oppo|a6 pro', 'ram_type'): 'https://www.oppo.com/in/smartphones/series-a/a6-pro-5g/specs/',
    ('oppo|a6 pro', 'storage_type'): 'https://www.oppo.com/in/smartphones/series-a/a6-pro-5g/specs/',
    ('oppo|a6 pro', 'storage_options'): 'https://www.oppo.com/in/smartphones/series-a/a6-pro-5g/specs/',
    ('oppo|a6 pro', 'usb_otg'): 'https://www.oppo.com/in/smartphones/series-a/a6-pro-5g/specs/',
    ('oppo|a6 pro', 'storage_expansion'): 'https://www.oppo.com/in/smartphones/series-a/a6-pro-5g/specs/',
    ('oppo|a6 pro', 'positioning'): 'https://www.oppo.com/in/smartphones/series-a/a6-pro-5g/specs/',
    ('oppo|a6 pro', 'wifi'): 'https://www.oppo.com/in/smartphones/series-a/a6-pro-5g/specs/',
    ('oppo|a6 pro', 'charging_port'): 'https://www.oppo.com/in/smartphones/series-a/a6-pro-5g/specs/',
    ('oppo|a6 pro', 'audio_jack'): 'https://www.oppo.com/in/smartphones/series-a/a6-pro-5g/specs/',
    ('oppo|a6c 4g', 'ram_capacity'): 'https://www.oppo.com/in/smartphones/series-a/a6c/specs/',
    ('oppo|a6c 4g', 'ram_type'): 'https://www.oppo.com/in/smartphones/series-a/a6c/specs/',
    ('oppo|a6c 4g', 'storage_type'): 'https://www.oppo.com/in/smartphones/series-a/a6c/specs/',
    ('oppo|a6c 4g', 'storage_options'): 'https://www.oppo.com/in/smartphones/series-a/a6c/specs/',
    ('oppo|a6c 4g', 'usb_otg'): 'https://www.oppo.com/in/smartphones/series-a/a6c/specs/',
    ('oppo|a6c 4g', 'storage_expansion'): 'https://www.oppo.com/in/smartphones/series-a/a6c/specs/',
    ('oppo|a6c 4g', 'positioning'): 'https://www.oppo.com/in/smartphones/series-a/a6c/specs/',
    ('oppo|a6c 4g', 'audio_jack'): 'https://www.oppo.com/in/smartphones/series-a/a6c/specs/',
    ('oppo|a6x 5g', 'ram_capacity'): 'https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/',
    ('oppo|a6x 5g', 'ram_type'): 'https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/',
    ('oppo|a6x 5g', 'storage_type'): 'https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/',
    ('oppo|a6x 5g', 'storage_options'): 'https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/',
    ('oppo|a6x 5g', 'usb_otg'): 'https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/',
    ('oppo|a6x 5g', 'storage_expansion'): 'https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/',
    ('oppo|a6x 5g', 'positioning'): 'https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/',
    ('oppo|a6x 5g', 'audio_jack'): 'https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/',
    ('oppo|f31', 'ram_capacity'): 'https://www.oppo.com/in/smartphones/series-f/f31-5g/specs/',
    ('oppo|f31', 'ram_type'): 'https://www.oppo.com/in/smartphones/series-f/f31-5g/specs/',
    ('oppo|f31', 'storage_type'): 'https://www.oppo.com/in/smartphones/series-f/f31-5g/specs/',
    ('oppo|f31', 'storage_options'): 'https://www.oppo.com/in/smartphones/series-f/f31-5g/specs/',
    ('oppo|f31', 'usb_otg'): 'https://www.oppo.com/in/smartphones/series-f/f31-5g/specs/',
    ('oppo|f31', 'storage_expansion'): 'https://www.oppo.com/in/smartphones/series-f/f31-5g/specs/',
    ('oppo|f31', 'positioning'): 'https://www.oppo.com/in/smartphones/series-f/f31-5g/specs/',
    ('oppo|f31', 'audio_jack'): 'https://www.oppo.com/in/smartphones/series-f/f31-5g/specs/',
    ('oppo|f31 pro plus', 'ram_capacity'): 'https://www.oppo.com/in/smartphones/series-f/f31-pro-plus-5g/specs/',
    ('oppo|f31 pro plus', 'ram_type'): 'https://www.oppo.com/in/smartphones/series-f/f31-pro-plus-5g/specs/',
    ('oppo|f31 pro plus', 'storage_type'): 'https://www.oppo.com/in/smartphones/series-f/f31-pro-plus-5g/specs/',
    ('oppo|f31 pro plus', 'storage_options'): 'https://www.oppo.com/in/smartphones/series-f/f31-pro-plus-5g/specs/',
    ('oppo|f31 pro plus', 'usb_otg'): 'https://www.oppo.com/in/smartphones/series-f/f31-pro-plus-5g/specs/',
    ('oppo|f31 pro plus', 'wifi'): 'https://www.oppo.com/in/smartphones/series-f/f31-pro-plus-5g/specs/',
    ('oppo|f31 pro plus', 'audio_jack'): 'https://www.oppo.com/in/smartphones/series-f/f31-pro-plus-5g/specs/',
    ('oppo|f31 pro plus', 'positioning'): 'https://www.oppo.com/in/smartphones/series-f/f31-pro-plus-5g/specs/',
    ('oppo|f33 pro 5g', 'ram_capacity'): 'https://www.oppo.com/in/smartphones/series-f/f33-pro-5g/specs/',
    ('oppo|f33 pro 5g', 'ram_type'): 'https://www.oppo.com/in/smartphones/series-f/f33-pro-5g/specs/',
    ('oppo|f33 pro 5g', 'storage_type'): 'https://www.oppo.com/in/smartphones/series-f/f33-pro-5g/specs/',
    ('oppo|f33 pro 5g', 'storage_options'): 'https://www.oppo.com/in/smartphones/series-f/f33-pro-5g/specs/',
    ('oppo|f33 pro 5g', 'usb_otg'): 'https://www.oppo.com/in/smartphones/series-f/f33-pro-5g/specs/',
    ('oppo|f33 pro 5g', 'storage_expansion'): 'https://www.oppo.com/in/smartphones/series-f/f33-pro-5g/specs/',
    ('oppo|f33 pro 5g', 'positioning'): 'https://www.oppo.com/in/smartphones/series-f/f33-pro-5g/specs/',
    ('oppo|f33 pro 5g', 'audio_jack'): 'https://www.oppo.com/in/smartphones/series-f/f33-pro-5g/specs/',
    ('oppo|f35 5g', 'ram_capacity'): 'https://www.oppo.com/in/smartphones/series-f/f35-5g/specs/',
    ('oppo|f35 5g', 'ram_type'): 'https://www.oppo.com/in/smartphones/series-f/f35-5g/specs/',
    ('oppo|f35 5g', 'storage_type'): 'https://www.oppo.com/in/smartphones/series-f/f35-5g/specs/',
    ('oppo|f35 5g', 'storage_options'): 'https://www.oppo.com/in/smartphones/series-f/f35-5g/specs/',
    ('oppo|f35 5g', 'usb_otg'): 'https://www.oppo.com/in/smartphones/series-f/f35-5g/specs/',
    ('oppo|f35 5g', 'storage_expansion'): 'https://www.oppo.com/in/smartphones/series-f/f35-5g/specs/',
    ('oppo|f35 5g', 'positioning'): 'https://www.oppo.com/in/smartphones/series-f/f35-5g/specs/',
    ('oppo|f35 5g', 'charging_port'): 'https://www.oppo.com/in/smartphones/series-f/f35-5g/specs/',
    ('oppo|f35 5g', 'audio_jack'): 'https://www.oppo.com/in/smartphones/series-f/f35-5g/specs/',
    ('oppo|f35 pro 5g', 'ram_capacity'): 'https://www.oppo.com/in/smartphones/series-f/f35-pro-5g/specs/',
    ('oppo|f35 pro 5g', 'ram_type'): 'https://www.oppo.com/in/smartphones/series-f/f35-pro-5g/specs/',
    ('oppo|f35 pro 5g', 'storage_type'): 'https://www.oppo.com/in/smartphones/series-f/f35-pro-5g/specs/',
    ('oppo|f35 pro 5g', 'storage_options'): 'https://www.oppo.com/in/smartphones/series-f/f35-pro-5g/specs/',
    ('oppo|f35 pro 5g', 'usb_otg'): 'https://www.oppo.com/in/smartphones/series-f/f35-pro-5g/specs/',
    ('oppo|f35 pro 5g', 'storage_expansion'): 'https://www.oppo.com/in/smartphones/series-f/f35-pro-5g/specs/',
    ('oppo|f35 pro 5g', 'positioning'): 'https://www.oppo.com/in/smartphones/series-f/f35-pro-5g/specs/',
    ('oppo|f35 pro 5g', 'charging_port'): 'https://www.oppo.com/in/smartphones/series-f/f35-pro-5g/specs/',
    ('oppo|f35 pro 5g', 'audio_jack'): 'https://www.oppo.com/in/smartphones/series-f/f35-pro-5g/specs/',
    ('oneplus|n6x 5g', 'sim_type'): 'https://www.oneplus.in/n6x/specs',
    ('oneplus|nord 4', 'ram_capacity'): 'https://www.oneplus.in/nord-4/specs',
    ('oneplus|nord 4', 'ram_type'): 'https://www.oneplus.in/nord-4/specs',
    ('oneplus|nord 4', 'storage_type'): 'https://www.oneplus.in/nord-4/specs',
    ('oneplus|nord 4', 'storage_options'): 'https://www.oneplus.in/nord-4/specs',
    ('oneplus|nord 4', 'wifi'): 'https://www.oneplus.in/nord-4/specs',
    ('oneplus|nord 4', 'bluetooth'): 'https://www.oneplus.in/nord-4/specs',
    ('oneplus|nord 4', 'nfc'): 'https://www.oneplus.in/nord-4/specs',
    ('oneplus|nord 4', 'sim_type'): 'https://www.oneplus.in/nord-4/specs',
    ('oneplus|nord 4', 'charging_port'): 'https://www.oneplus.in/nord-4/specs',
    ('oneplus|nord 5', 'wifi'): 'https://www.oneplus.in/nord-5/specs',
    ('oneplus|nord 5', 'bluetooth'): 'https://www.oneplus.in/nord-5/specs',
    ('oneplus|nord 5', 'nfc'): 'https://www.oneplus.in/nord-5/specs',
    ('oneplus|nord 5', 'sim_type'): 'https://www.oneplus.in/nord-5/specs',
    ('oneplus|nord 5', 'positioning'): 'https://www.oneplus.in/nord-5/specs',
    ('oneplus|nord 6', 'wifi'): 'https://www.oneplus.in/nord-6/specs',
    ('oneplus|nord 6', 'bluetooth'): 'https://www.oneplus.in/nord-6/specs',
    ('oneplus|nord 6', 'nfc'): 'https://www.oneplus.in/nord-6/specs',
    ('oneplus|nord 6', 'sim_type'): 'https://www.oneplus.in/nord-6/specs',
    ('oneplus|nord 6', 'positioning'): 'https://www.oneplus.in/nord-6/specs',
    ('oneplus|nord ce4', 'ram_capacity'): 'https://www.oneplus.in/nord-ce4-5g/specs',
    ('oneplus|nord ce4', 'ram_type'): 'https://www.oneplus.in/nord-ce4-5g/specs',
    ('oneplus|nord ce4', 'storage_type'): 'https://www.oneplus.in/nord-ce4-5g/specs',
    ('oneplus|nord ce4', 'storage_options'): 'https://www.oneplus.in/nord-ce4-5g/specs',
    ('oneplus|nord ce4', 'storage_expansion'): 'https://www.oneplus.in/nord-ce4-5g/specs',
    ('oneplus|nord ce4', 'wifi'): 'https://www.oneplus.in/nord-ce4-5g/specs',
    ('oneplus|nord ce4', 'bluetooth'): 'https://www.oneplus.in/nord-ce4-5g/specs',
    ('oneplus|nord ce4', 'charging_port'): 'https://www.oneplus.in/nord-ce4-5g/specs',
    ('oneplus|nord ce 6 5g', 'sim_type'): 'https://www.oneplus.in/nord-ce6/specs',
    ('oneplus|nord ce 6 5g', 'positioning'): 'https://www.oneplus.in/nord-ce6/specs',
    ('oneplus|nord ce 6 lite 5g', 'wifi'): 'https://www.oneplus.in/nord-ce6-lite/specs',
    ('oneplus|nord ce 6 lite 5g', 'bluetooth'): 'https://www.oneplus.in/nord-ce6-lite/specs',
    ('oneplus|nord ce 6 lite 5g', 'nfc'): 'https://www.oneplus.in/nord-ce6-lite/specs',
    ('oneplus|nord ce 6 lite 5g', 'sim_type'): 'https://www.oneplus.in/nord-ce6-lite/specs',
    ('oneplus|nord ce 6 lite 5g', 'positioning'): 'https://www.oneplus.in/nord-ce6-lite/specs',
    ('oppo|a5 5g', 'ram_type'): 'https://www.oppo.com/in/smartphones/series-a/a5-5g/specs/',
    ('oppo|a5 5g', 'storage_type'): 'https://www.oppo.com/in/smartphones/series-a/a5-5g/specs/',
    ('oppo|a5x', 'ram_capacity'): 'https://www.oppo.com/in/smartphones/series-a/a5x/specs/',
    ('oppo|a5x', 'ram_type'): 'https://www.oppo.com/in/smartphones/series-a/a5x/specs/',
    ('oppo|a5x', 'storage_type'): 'https://www.oppo.com/in/smartphones/series-a/a5x/specs/',
    ('oppo|a5x', 'storage_options'): 'https://www.oppo.com/in/smartphones/series-a/a5x/specs/',
    ('oneplus|12', 'ram_capacity'): 'https://www.oneplus.in/12/specs',
    ('oneplus|12', 'ram_type'): 'https://www.oneplus.in/12/specs',
    ('oneplus|12', 'storage_type'): 'https://www.oneplus.in/12/specs',
    ('oneplus|12', 'wifi'): 'https://www.oneplus.in/12/specs',
    ('oneplus|12', 'bluetooth'): 'https://www.oneplus.in/12/specs',
    ('oneplus|12', 'nfc'): 'https://www.oneplus.in/12/specs',
    ('oneplus|12', 'sim_type'): 'https://www.oneplus.in/12/specs',
    ('oneplus|12', 'positioning'): 'https://www.oneplus.in/12/specs',
    ('oneplus|12', 'charging_port'): 'https://www.oneplus.in/12/specs',
    ('oneplus|12r', 'ram_capacity'): 'https://www.oneplus.in/12r/specs',
    ('oneplus|12r', 'ram_type'): 'https://www.oneplus.in/12r/specs',
    ('oneplus|12r', 'storage_type'): 'https://www.oneplus.in/12r/specs',
    ('oneplus|12r', 'positioning'): 'https://www.oneplus.in/12r/specs',
    ('oneplus|12r', 'speaker_system'): 'https://www.oneplus.in/12r/specs',
    ('oneplus|13', 'ram_capacity'): 'https://www.oneplus.in/13/specs',
    ('oneplus|13', 'ram_type'): 'https://www.oneplus.in/13/specs',
    ('oneplus|13', 'storage_type'): 'https://www.oneplus.in/13/specs',
    ('oneplus|13', 'storage_options'): 'https://www.oneplus.in/13/specs',
    ('oneplus|13', 'wifi'): 'https://www.oneplus.in/13/specs',
    ('oneplus|13', 'bluetooth'): 'https://www.oneplus.in/13/specs',
    ('oneplus|13', 'nfc'): 'https://www.oneplus.in/13/specs',
    ('oneplus|13', 'positioning'): 'https://www.oneplus.in/13/specs',
    ('oneplus|13', 'charging_port'): 'https://www.oneplus.in/13/specs',
    ('oneplus|13r', 'ram_capacity'): 'https://www.oneplus.in/13r/specs',
    ('oneplus|13r', 'ram_type'): 'https://www.oneplus.in/13r/specs',
    ('oneplus|13r', 'storage_type'): 'https://www.oneplus.in/13r/specs',
    ('oneplus|13r', 'wifi'): 'https://www.oneplus.in/13r/specs',
    ('oneplus|13r', 'bluetooth'): 'https://www.oneplus.in/13r/specs',
    ('oneplus|13r', 'nfc'): 'https://www.oneplus.in/13r/specs',
    ('oneplus|13r', 'sim_type'): 'https://www.oneplus.in/13r/specs',
    ('oneplus|13r', 'charging_port'): 'https://www.oneplus.in/13r/specs',
    ('oneplus|13s', 'ram_capacity'): 'https://www.oneplus.in/13s/specs',
    ('oneplus|13s', 'ram_type'): 'https://www.oneplus.in/13s/specs',
    ('oneplus|13s', 'storage_type'): 'https://www.oneplus.in/13s/specs',
    ('oneplus|13s', 'bluetooth'): 'https://www.oneplus.in/13s/specs',
    ('oneplus|13s', 'nfc'): 'https://www.oneplus.in/13s/specs',
    ('oneplus|13s', 'positioning'): 'https://www.oneplus.in/13s/specs',
    ('oneplus|15', 'ram_capacity'): 'https://www.oneplus.in/15/specs',
    ('oneplus|15', 'ram_type'): 'https://www.oneplus.in/15',
    ('oneplus|15', 'storage_type'): 'https://www.oneplus.in/15/specs',
    ('oneplus|15', 'wifi'): 'https://www.oneplus.in/15/specs',
    ('oneplus|15', 'bluetooth'): 'https://www.oneplus.in/15/specs',
    ('oneplus|15', 'nfc'): 'https://www.oneplus.in/15/specs',
    ('oneplus|15', 'sim_type'): 'https://www.oneplus.in/15/specs',
    ('oneplus|15', 'positioning'): 'https://www.oneplus.in/15/specs',
    ('oneplus|15', 'charging_port'): 'https://www.oneplus.in/15/specs',
    ('oneplus|15r', 'ram_capacity'): 'https://www.oneplus.in/15r/specs',
    ('oneplus|15r', 'ram_type'): 'https://www.oneplus.in/15r/specs',
    ('oneplus|15r', 'storage_type'): 'https://www.oneplus.in/15r/specs',
    ('oneplus|15r', 'storage_options'): 'https://www.oneplus.in/15r/specs',
    ('oneplus|15r', 'positioning'): 'https://www.oneplus.in/15r/specs',
    ('oneplus|n6 5g', 'ram_capacity'): 'https://www.oneplus.in/n6',
    ('oneplus|n6 5g', 'storage_options'): 'https://www.oneplus.in/n6',
    ('oneplus|n6 5g', 'storage_expansion'): 'https://www.oneplus.in/n6',
    ('oneplus|n6 lite', 'ram_capacity'): 'https://www.oneplus.in/n6-lite/specs',
    ('oneplus|n6 lite', 'storage_type'): 'https://www.oneplus.in/n6-lite/specs',
    ('oneplus|n6 lite', 'storage_expansion'): 'https://www.oneplus.in/n6-lite/specs',
    ('motorola|signature', 'ram_type'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/191001',
    ('motorola|signature', 'storage_type'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/191001',
    ('motorola|signature', 'bluetooth'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/191001',
    ('motorola|signature', 'wifi'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/191001',
    ('motorola|signature', 'nfc'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/191001',
    ('motorola|signature', 'wireless_charging'): 'https://www.motorola.in/smartphones-motorola-signature/p?skuId=613',
    ('nothing|phone 2a', 'storage_expansion'): 'https://support.nothing.tech/hc/en-us/articles/22960532929425-Is-there-expandable-memory-storage-on-Phone-2a',
    ('nothing|phone 2a plus', 'dimensions'): 'https://support.nothing.tech/hc/en-us/articles/26184942377489-What-are-the-dimensions-of-Phone-2a-Plus',
    ('nothing|phone 2a plus', 'wireless_charging'): 'https://support.nothing.tech/hc/en-us/articles/26184927928337-Does-Phone-2a-Plus-support-wireless-charging',
    ('nothing|phone 2a plus', 'storage_expansion'): 'https://support.nothing.tech/hc/en-us/articles/26185272353169-Is-there-expandable-memory-storage-on-Nothing-Phone',
    ('nothing|phone 3', 'storage_expansion'): 'https://support.nothing.tech/hc/en-us/articles/36457421024017-Does-Nothing-Phone-3-have-expandable-memory',
    ('nothing|phone 3a', 'dimensions'): 'https://support.nothing.tech/hc/en-us/articles/32978945259281-What-are-the-dimensions-and-weight-of-the-Phone-3a',
    ('nothing|phone 3a', 'wireless_charging'): 'https://support.nothing.tech/hc/en-us/articles/32978974952593-Does-the-Phone-support-wireless-charging',
    ('nothing|phone 3a', 'sim_type'): 'https://support.nothing.tech/hc/en-us/articles/32978926804753-Does-the-Phone-support-eSIM',
    ('nothing|phone 3a pro', 'wireless_charging'): 'https://support.nothing.tech/hc/en-us/articles/33045835772689-Does-the-Phone-support-wireless-charging',
    ('nothing|phone 3a pro', 'sim_type'): 'https://support.nothing.tech/hc/en-us/articles/33045821782545-Does-the-Phone-support-eSIM',
    ('nothing|phone 3a pro', 'wifi'): 'https://support.nothing.tech/hc/en-us/articles/33048464426769-Does-Nothing-Phone-support-WiFi-6',
    ('nothing|phone 3a pro', 'storage_expansion'): 'https://support.nothing.tech/hc/en-us/articles/33048453681553-Is-there-expandable-memory-storage-on-Nothing-Phone',
    ('nothing|phone 4a pro', 'dimensions'): 'https://support.nothing.tech/hc/en-us/articles/43270507668113-What-are-the-dimensions-weight-of-Phone-4a-Pro',
    ('nothing|phone 4a pro', 'wireless_charging'): 'https://support.nothing.tech/hc/en-us/articles/43227895171985-Does-the-Phone-support-wireless-charging',
    ('nothing|phone 4b', 'nfc'): 'https://support.nothing.tech/hc/en-us/articles/43193510116113-How-do-I-enable-NFC',
    ('nothing|phone 4b', 'wireless_charging'): 'https://support.nothing.tech/hc/en-us/articles/47859626450065-Does-the-Phone-support-wireless-charging',
    ('motorola|edge 50 fusion', 'nfc'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187366',
    ('motorola|edge 50 fusion', 'charging_port'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187366',
    ('motorola|edge 50 fusion', 'positioning'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187366',
    ('motorola|edge 50 fusion', 'speaker_system'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187366',
    ('motorola|edge 50 fusion', 'ram_capacity'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187366',
    ('motorola|edge 50 fusion', 'storage_options'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187366',
    ('motorola|edge 50 pro', 'nfc'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/178982',
    ('motorola|edge 50 pro', 'wifi'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/178982',
    ('motorola|edge 50 pro', 'bluetooth'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/178982',
    ('motorola|edge 50 pro', 'positioning'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/178982',
    ('motorola|edge 50 pro', 'sim_type'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/178982',
    ('motorola|edge 50 pro', 'speaker_system'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/178982',
    ('motorola|edge 50 pro', 'ram_capacity'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/178982',
    ('motorola|edge 50 ultra', 'ram_capacity'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187312/p/1422,2690,2791,',
    ('motorola|edge 50 ultra', 'ram_type'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187312/p/1422,2690,2791,',
    ('motorola|edge 50 ultra', 'storage_type'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187312/p/1422,2690,2791,',
    ('motorola|edge 50 ultra', 'storage_options'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187312/p/1422,2690,2791,',
    ('motorola|edge 50 ultra', 'storage_expansion'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187312/p/1422,2690,2791,',
    ('motorola|edge 50 ultra', 'charging_port'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187312/p/1422,2690,2791,',
    ('motorola|edge 50 ultra', 'nfc'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187312/p/1422,2690,2791,',
    ('motorola|edge 50 ultra', 'bluetooth'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187312/p/1422,2690,2791,',
    ('motorola|edge 50 ultra', 'speaker_system'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187312/p/1422,2690,2791,',
    ('motorola|edge 50 ultra', 'build_material'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187312/p/1422,2690,2791,',
    ('motorola|edge 60 fusion', 'nfc'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187360',
    ('motorola|edge 60 fusion', 'bluetooth'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187360',
    ('motorola|edge 60 fusion', 'positioning'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187360',
    ('motorola|edge 60 fusion', 'sim_type'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187360',
    ('motorola|edge 60 fusion', 'charging_port'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187360',
    ('motorola|edge 60 fusion', 'speaker_system'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187360',
    ('motorola|edge 60 fusion', 'ram_type'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187360',
    ('motorola|edge 60 fusion', 'ram_capacity'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187360',
    ('motorola|edge 60 fusion', 'storage_type'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187360',
    ('motorola|edge 60 fusion', 'storage_expansion'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187360',
    ('motorola|edge 60 pro', 'nfc'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/190368',
    ('motorola|edge 60 pro', 'bluetooth'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/190368',
    ('motorola|edge 60 pro', 'positioning'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/190368',
    ('motorola|edge 60 pro', 'sim_type'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/190368',
    ('motorola|edge 60 pro', 'wifi'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/190368',
    ('motorola|edge 70', 'wireless_charging'): 'https://www.youtube.com/watch?v=0p7VsJv8A-Q',
    ('motorola|edge 70 fusion', 'nfc'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/192848',
    ('motorola|edge 70 fusion', 'bluetooth'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/192848',
    ('motorola|edge 70 fusion', 'positioning'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/192848',
    ('motorola|edge 70 fusion', 'sim_type'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/192848',
    ('motorola|edge 70 fusion', 'wifi'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/192848',
    ('motorola|edge 70 fusion', 'charging_port'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/192848',
    ('motorola|edge 70 fusion', 'speaker_system'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/192848',
    ('motorola|moto g45 5g', 'charging_port'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187379',
    ('motorola|moto g45 5g', 'positioning'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187379',
    ('motorola|moto g45 5g', 'speaker_system'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187379',
    ('motorola|moto g45 5g', 'wifi'): 'https://en-in.support.motorola.com/app/answers/detail/a_id/187379',
    ('lava|agni 4', 'ram_capacity'): 'https://www.lavamobiles.com/smartphone/agni-4',
    ('lava|agni 4', 'ram_type'): 'https://www.lavamobiles.com/smartphone/agni-4',
    ('lava|agni 4', 'storage_options'): 'https://www.lavamobiles.com/smartphone/agni-4',
    ('lava|agni 4', 'storage_type'): 'https://www.lavamobiles.com/smartphone/agni-4',
    ('lava|agni 4', 'wifi'): 'https://www.lavamobiles.com/smartphone/agni-4',
    ('lava|agni 4', 'bluetooth'): 'https://www.lavamobiles.com/smartphone/agni-4',
    ('lava|agni 4', 'positioning'): 'https://www.lavamobiles.com/smartphone/agni-4',
    ('lava|bold n2', 'ram_capacity'): 'https://www.youtube.com/watch?v=3BhwftKkryg',
    ('lava|bold n2', 'storage_options'): 'https://www.youtube.com/watch?v=3BhwftKkryg',
    ('iqoo|z10r', 'wifi'): 'https://www.iqoo.com/in/products/param/z10r-5g?id=66',
    ('iqoo|z10r', 'bluetooth'): 'https://www.iqoo.com/in/products/param/z10r-5g?id=66',
    ('iqoo|z10r', 'charging_port'): 'https://www.iqoo.com/in/products/param/z10r-5g?id=66',
    ('iqoo|z10r', 'sim_type'): 'https://www.iqoo.com/in/products/param/z10r-5g?id=66',
    ('iqoo|z10r', 'positioning'): 'https://www.iqoo.com/in/products/param/z10r-5g?id=66',
    ('iqoo|z10r', 'phone_sensors'): 'https://www.iqoo.com/in/products/param/z10r-5g?id=66',
    ('iqoo|z11 lite 5g', 'wifi'): 'https://www.iqoo.com/in/products/param/z11-Lite-44w',
    ('iqoo|z11 lite 5g', 'bluetooth'): 'https://www.iqoo.com/in/products/param/z11-Lite-44w',
    ('iqoo|z11 lite 5g', 'charging_port'): 'https://www.iqoo.com/in/products/param/z11-Lite-44w',
    ('iqoo|z11 lite 5g', 'sim_type'): 'https://www.iqoo.com/in/products/param/z11-Lite-44w',
    ('iqoo|z11 lite 5g', 'phone_sensors'): 'https://www.iqoo.com/in/products/param/z11-Lite-44w',
    ('iqoo|z10r', 'speaker_system'): 'https://www.iqoo.com/in/products/param/z10r-5g?id=66',
    ('iqoo|z11 lite 5g', 'nfc'): 'https://www.iqoo.com/in/products/param/z11-Lite-44w',
    ('iqoo|z11 lite 5g', 'storage_expansion'): 'https://www.iqoo.com/in/products/param/z11-Lite-44w',
    ('iqoo|z10r', 'ram_capacity'): 'https://www.iqoo.com/in/products/param/z10r-5g?id=66',
    ('iqoo|z11 lite 5g', 'ram_capacity'): 'https://www.iqoo.com/in/products/param/z11-Lite-44w',
    ('infinix|note 40x 5g', 'nfc'): 'https://infinixmobiles.in/pages/note-40x-5g-specs',
    ('infinix|note 40x 5g', 'speaker_system'): 'https://infinixmobiles.in/pages/note-40x-5g-specs',
    ('infinix|note 60 pro 5g', 'ram_capacity'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|note 60 pro 5g', 'ram_type'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|note 60 pro 5g', 'storage_options'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|note 60 pro 5g', 'storage_type'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|note 60 pro 5g', 'build_material'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|note 60 pro 5g', 'rear_video'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|note 60 pro 5g', 'speaker_system'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|note 60 pro 5g', 'sim_type'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|note 60 pro 5g', 'positioning'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|note 60 pro 5g', 'wifi'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|note 60 pro 5g', 'bluetooth'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|note 60 pro 5g', 'charging_port'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|note 60 pro 5g', 'nfc'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|note 60 pro 5g', 'phone_sensors'): 'https://infinixmobiles.in/products/launch-note-60-pro?variant=52325912674580',
    ('infinix|smart 20 4g', 'ram_capacity'): 'https://infinixmobiles.in/products/smart-20',
    ('infinix|smart 20 4g', 'ram_type'): 'https://infinixmobiles.in/products/smart-20',
    ('infinix|smart 20 4g', 'storage_options'): 'https://infinixmobiles.in/products/smart-20',
    ('infinix|smart 20 4g', 'storage_type'): 'https://infinixmobiles.in/products/smart-20',
    ('infinix|smart 20 4g', 'storage_expansion'): 'https://infinixmobiles.in/products/smart-20',
    ('infinix|smart 20 4g', 'display_brightness'): 'https://infinixmobiles.in/products/smart-20',
    ('infinix|smart 20 4g', 'sim_type'): 'https://infinixmobiles.in/products/smart-20',
    ('infinix|smart 20 4g', 'positioning'): 'https://infinixmobiles.in/products/smart-20',
    ('infinix|smart 20 4g', 'charging_port'): 'https://infinixmobiles.in/products/smart-20',
    ('infinix|smart 20 4g', 'nfc'): 'https://infinixmobiles.in/products/smart-20',
    ('infinix|smart 20 4g', 'phone_sensors'): 'https://infinixmobiles.in/products/smart-20',
    ('iqoo|15r', 'wifi'): 'https://www.iqoo.com/in/product/productSpecification?id=70',
    ('iqoo|15r', 'sim_type'): 'https://www.iqoo.com/in/product/productSpecification?id=70',
    ('iqoo|15r', 'positioning'): 'https://www.iqoo.com/in/product/productSpecification?id=70',
    ('iqoo|15r', 'phone_sensors'): 'https://www.iqoo.com/in/product/productSpecification?id=70',
    ('iqoo|15r', 'speaker_system'): 'https://www.iqoo.com/in/product/productSpecification?id=70',
    ('iqoo|13', 'storage_type'): 'https://www.iqoo.com/in/products/iqoo13',
    ('iqoo|15', 'ram_type'): 'https://www.iqoo.com/in/products/iqoo15',
    ('iqoo|neo 9 pro', 'storage_type'): 'https://www.iqoo.com/in/products/neo9pro?id=39',
    ('apple|iphone 11', 'storage_expansion'): 'https://www.apple.com/in/recycling/recycler-guides/pdf/products/iphone/iPhone_11_Recycler_Guide_English.pdf',
    ('apple|iphone 13', 'storage_expansion'): 'https://www.apple.com/in/recycling/recycler-guides/pdf/products/iphone/iPhone_13_iPhone_13_mini_Recycler_Guide_English.pdf',
    ('apple|iphone 15', 'storage_expansion'): 'https://www.apple.com/in/recycling/recycler-guides/pdf/products/iphone/iPhone_15_iPhone_15_Plus_Recycler_Guide_English.pdf',
    ('apple|iphone 15 256gb', 'storage_expansion'): 'https://www.apple.com/in/recycling/recycler-guides/pdf/products/iphone/iPhone_15_iPhone_15_Plus_Recycler_Guide_English.pdf',
    ('apple|iphone 15 512gb', 'storage_expansion'): 'https://www.apple.com/in/recycling/recycler-guides/pdf/products/iphone/iPhone_15_iPhone_15_Plus_Recycler_Guide_English.pdf',
    ('apple|iphone 15 plus', 'storage_expansion'): 'https://www.apple.com/in/recycling/recycler-guides/pdf/products/iphone/iPhone_15_iPhone_15_Plus_Recycler_Guide_English.pdf',
    ('apple|iphone 15 plus 256gb', 'storage_expansion'): 'https://www.apple.com/in/recycling/recycler-guides/pdf/products/iphone/iPhone_15_iPhone_15_Plus_Recycler_Guide_English.pdf',
    ('apple|iphone 16', 'storage_expansion'): 'https://www.apple.com/in/recycling/recycler-guides/pdf/products/iphone/iPhone_16_iPhone_16_Plus_Recycler_Guide_English.pdf',
    ('apple|iphone 16 plus', 'storage_expansion'): 'https://www.apple.com/in/recycling/recycler-guides/pdf/products/iphone/iPhone_16_iPhone_16_Plus_Recycler_Guide_English.pdf',
    ('apple|iphone 16 pro', 'storage_expansion'): 'https://support.apple.com/en-in/120803',
    ('infinix|gt 30 pro', 'ram_capacity'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'storage_options'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'ram_type'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'storage_type'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'display_brightness'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'build_material'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'rear_video'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'speaker_system'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'phone_sensors'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'sim_type'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'wifi'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'bluetooth'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'nfc'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'positioning'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|gt 30 pro', 'charging_port'): 'https://infinixmobiles.in/pages/gt-30-pro-5g',
    ('infinix|note 40 5g', 'ram_capacity'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('infinix|note 40 5g', 'storage_options'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('infinix|note 40 5g', 'cpu_layout'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('infinix|note 40 5g', 'ram_type'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('infinix|note 40 5g', 'storage_type'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('infinix|note 40 5g', 'storage_expansion'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('infinix|note 40 5g', 'front_camera_detail'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('infinix|note 40 5g', 'phone_sensors'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('infinix|note 40 5g', 'sim_type'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('infinix|note 40 5g', 'wifi'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('infinix|note 40 5g', 'bluetooth'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('infinix|note 40 5g', 'nfc'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('infinix|note 40 5g', 'positioning'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('infinix|note 40 5g', 'charging_port'): 'https://infinixmobiles.in/pages/note-40-5g-specs',
    ('apple|iphone 16 pro max', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3296_V1%2FA3296%2FA3296_Product_Information_Sheet_EN_EU.pdf',
    ('apple|iphone 16e 256gb', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3409_V1%2FA3409%2FA3409_Product_Information_Sheet_EN_EU.pdf',
    ('apple|iphone 16e iphone se 4', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3409_V1%2FA3409%2FA3409_Product_Information_Sheet_EN_EU.pdf',
    ('apple|iphone 17', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3520_V1%2FA3520%2FA3520_Product_Information_Sheet_EN_EU.pdf',
    ('apple|iphone 17 pro', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3523_V1%2FA3523%2FA3523_Product_Information_Sheet_EN_EU.pdf',
    ('apple|iphone 17 pro max', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3526_V1%2FA3526%2FA3526_Product_Information_Sheet_EN_EU.pdf',
    ('apple|iphone 17e', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels/A3634_V1/A3634/A3634_Product_Information_Sheet_EU_English.pdf',
    ('apple|iphone 17e 512gb', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels/A3634_V1/A3634/A3634_Product_Information_Sheet_EU_English.pdf',
    ('apple|iphone 18 pro', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels/A3714_V1/A3714/A3714_PIS_LotX_EU_English.pdf',
    ('apple|iphone 18 pro max', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels/A3717_V1/A3717/A3717_PIS_LotX_EU_English.pdf',
    ('apple|iphone 11', 'build_material'): 'https://support.apple.com/en-in/108044',
    ('apple|iphone 15', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3090_V1%2FA3090%2FA3090_Product_Information_Sheet_EN_EU.pdf',
    ('apple|iphone 15 256gb', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3090_V1%2FA3090%2FA3090_Product_Information_Sheet_EN_EU.pdf',
    ('apple|iphone 15 512gb', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3090_V1%2FA3090%2FA3090_Product_Information_Sheet_EN_EU.pdf',
    ('apple|iphone 15 plus', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3094_V1%2FA3094%2FA3094_Product_Information_Sheet_EN_EU.pdf',
    ('apple|iphone 15 plus 256gb', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3094_V1%2FA3094%2FA3094_Product_Information_Sheet_EN_EU.pdf',
    ('apple|iphone 16', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3287_V1%2FA3287%2FA3287_Product_Information_Sheet_EN_EU.pdf',
    ('apple|iphone 16 plus', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3290_V1%2FA3290%2FA3290_Product_Information_Sheet_EN_EU.pdf',
    ('apple|iphone 16 pro', 'battery_rated_mah'): 'https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3293_V1%2FA3293%2FA3293_Product_Information_Sheet_EN_EU.pdf',
    ('vivo|x200 pro', 'comparison_software'): 'https://vivonewsroom.in/press-release/vivo-x200-and-x200-pro-with-indias-first-200-mp-zeiss-apo-telephoto-camera-goes-on-sale-with-exciting-offers/',
    ('xiaomi redmi|redmi 17 5g', 'display_type'): 'https://www.mi.com/global/product/redmi-17-5g/specs/',
    ('xiaomi redmi|redmi 17 5g', 'display_resolution'): 'https://www.mi.com/global/product/redmi-17-5g/specs/',
    ('xiaomi redmi|redmi 17 5g', 'comparison_software'): 'https://www.mi.com/sg/support/faq/details/KA-721382/',
    ('vivo|t5 pro', 'ois'): 'https://vivonewsroom.in/press-release/designed-for-power-and-endurance-vivo-launches-the-vivo-t5-pro-with-its-biggest-ever-9020-mah-battery/',
    ('vivo|t5 pro', 'comparison_software'): 'https://vivonewsroom.in/press-release/designed-for-power-and-endurance-vivo-launches-the-vivo-t5-pro-with-its-biggest-ever-9020-mah-battery/',
    ('vivo|t5 pro 5g', 'ois'): 'https://vivonewsroom.in/press-release/designed-for-power-and-endurance-vivo-launches-the-vivo-t5-pro-with-its-biggest-ever-9020-mah-battery/',
    ('vivo|t5 pro 5g', 'comparison_software'): 'https://vivonewsroom.in/press-release/designed-for-power-and-endurance-vivo-launches-the-vivo-t5-pro-with-its-biggest-ever-9020-mah-battery/',
    ('vivo|v60', 'comparison_software'): 'https://vivonewsroom.in/press-release/vivo-v60-boldly-blends-zeiss-optics-iconic-design-and-superior-performance-starting-inr-36999/',
    ('vivo|v70 elite', 'comparison_software'): 'https://vivonewsroom.in/press-release/vivo-unveils-v70-v70-elite-featuring-elevated-design-flagship-performance-50mp-zeiss-telephoto-camera-and-ai-imaging-starting-inr-45999/',
    ('vivo|t4x', 'comparison_software'): 'https://vivonewsroom.in/press-release/power-that-lasts-performance-that-thrills-vivo-t4x-5g-is-here/',
    ('vivo|t4x 5g', 'comparison_software'): 'https://vivonewsroom.in/press-release/power-that-lasts-performance-that-thrills-vivo-t4x-5g-is-here/',
    ('realme|c61 6gb ram', 'storage_options'): 'https://c.realme.com/in/post-details/1806593358823456768',
    ('nothing|phone 4b', 'chipset'): 'https://nothing.community/d/59495/2',
    ('nothing|phone 4b', 'wired_charge_reference'): 'https://nothing.community/d/59495/2',

    ('motorola|moto g34 5g', 'comparison_refresh_note'): 'https://theprint.in/ani-press-releases/motorola-launches-moto-g34-5g-the-segments-fastest-5g-phone-with-snapdragon-695-5g-processor-premium-vegan-leather-design/1916457/',
    ('motorola|moto g45 5g', 'comparison_software'): 'https://bwi-api-react.businesswireindia.com/Uploads/news-multimedia/documents/8f34a50f-1154-439f-ad69-e73368e2e02a.pdf#page=6',
    ('motorola|signature 27', 'comparison_refresh_note'): 'https://www.xavierstuder.com/wp-content/uploads/2026/11/motorola-signature-27-tech-specs.pdf#page=1',
    ('nothing|phone 3', 'comparison_software'): 'https://nothing.community/d/41150-phone-3-sustainability-report',
    ('motorola|moto g34 5g', 'comparison_software'): 'https://theprint.in/ani-press-releases/motorola-launches-moto-g34-5g-the-segments-fastest-5g-phone-with-snapdragon-695-5g-processor-premium-vegan-leather-design/1916457/',
    ('motorola|moto g34 5g', 'ip_rating'): 'https://theprint.in/ani-press-releases/motorola-launches-moto-g34-5g-the-segments-fastest-5g-phone-with-snapdragon-695-5g-processor-premium-vegan-leather-design/1916457/',
}
CHIP_SOURCE = {
    ('infinix|note 40x 5g', 'cpu_layout'): 'https://www.mediatek.com/products/smartphones/mediatek-dimensity-6300',
    ('infinix|hot 11', 'cpu_layout'): 'https://www.mediatek.com/products/smartphones/mediatek-helio-g70',
    ('karbonn|rebel pro', 'gpu'): 'https://www.mediatek.com/products/smartphones/mediatek-helio-g81',
    ('karbonn|rebel', 'gpu'): 'https://www.mediatek.com/products/smartphones/mediatek-helio-g81',
    ('tecno|spark 50 5g', 'gpu'): 'https://www.mediatek.com/products/smartphones/mediatek-dimensity-6400',
    ('samsung|galaxy s24', 'gpu'): 'https://www.qualcomm.com/news/releases/2024/01/qualcomm-and-samsung-bring-the-most-advanced-snapdragon-ever-to-',
    ('samsung|galaxy s24 plus', 'gpu'): 'https://semiconductor.samsung.com/processor/mobile-processor/exynos-2400/',
    ('samsung|galaxy s26', 'gpu'): 'https://semiconductor.samsung.com/processor/mobile-processor/exynos-2600/',
    ('samsung|galaxy m14 4g', 'gpu'): 'https://www.qualcomm.com/content/dam/qcomm-martech/dm-assets/documents/product_brief_-_snapdragon_680_4g_mobile_platform.pdf#page=2',
    ('samsung|galaxy a07 5g', 'gpu'): 'https://www.mediatek.com/products/smartphones/mediatek-dimensity-6300',
    ('samsung|galaxy a16 5g', 'gpu'): 'https://www.mediatek.com/products/smartphones/mediatek-dimensity-6300',
    ('poco|m8 power 5g', 'gpu'): 'https://www.qualcomm.com/smartphones/products/4-series/snapdragon-4-gen-4-mobile-platform',
    ('poco|x6 neo 5g', 'gpu'): 'https://www.mediatek.com/products/smartphones/mediatek-dimensity-6080',
    ("lava|virat v1 pro 5g", "gpu"): "https://www.unisoc.com/en/product/SmartPhoneUS/T8200",
    ("lava|bold n2 5g", "gpu"): "https://www.unisoc.com/en/product/SmartPhoneUS/T8200",
    ("lava|shark 2 5g", "gpu"): "https://www.unisoc.com/en/product/SmartPhoneUS/T8200",
    ("lava|bold n2 lite", "gpu"): "https://www.unisoc.com/en/product/SmartPhoneUS/9863A",
    ("infinix|hot 11", "gpu"): "https://www.mediatek.com/products/smartphones/mediatek-helio-g70",
}
EXACT_REVIEW = {
    ('lava|shark 2 5g', 'ram_capacity'): 'https://www.91mobiles.com/reviews/lava-shark-2-5g-review/',
    ('lava|shark 2 5g', 'ram_type'): 'https://www.91mobiles.com/reviews/lava-shark-2-5g-review/',
    ('lava|shark 2 5g', 'storage_options'): 'https://www.91mobiles.com/reviews/lava-shark-2-5g-review/',
    ('lava|shark 2 5g', 'storage_type'): 'https://www.91mobiles.com/reviews/lava-shark-2-5g-review/',
    ('infinix|smart 8 128gb', 'ram_capacity'): 'https://www.gadgets360.com/mobiles/news/infinix-smart-8-new-variant-launch-india-price-specifications-features-5004282',
    ('infinix|smart 8 128gb', 'ram_type'): 'https://www.gadgets360.com/mobiles/news/infinix-smart-8-new-variant-launch-india-price-specifications-features-5004282',
    ('infinix|smart 8 128gb', 'storage_options'): 'https://www.gadgets360.com/mobiles/news/infinix-smart-8-new-variant-launch-india-price-specifications-features-5004282',
    ('infinix|smart 8 128gb', 'storage_type'): 'https://www.gadgets360.com/mobiles/news/infinix-smart-8-new-variant-launch-india-price-specifications-features-5004282',
    ('infinix|hot 11', 'ram_capacity'): 'https://www.gadgets360.com/mobiles/news/infinix-hot-11-11s-price-in-india-rs-8999-10999-launch-sale-date-september-21-specifications-mediatek-helio-g70-g88-soc-2544115',
    ('infinix|hot 11', 'storage_options'): 'https://www.gadgets360.com/mobiles/news/infinix-hot-11-11s-price-in-india-rs-8999-10999-launch-sale-date-september-21-specifications-mediatek-helio-g70-g88-soc-2544115',
    ('infinix|hot 11', 'ram_type'): 'https://www.gadgets360.com/mobiles/news/infinix-hot-11-11s-price-in-india-rs-8999-10999-launch-sale-date-september-21-specifications-mediatek-helio-g70-g88-soc-2544115',
    ('infinix|hot 11', 'storage_expansion'): 'https://www.gadgets360.com/mobiles/news/infinix-hot-11-11s-price-in-india-rs-8999-10999-launch-sale-date-september-21-specifications-mediatek-helio-g70-g88-soc-2544115',
    ('infinix|hot 11', 'display_brightness'): 'https://www.gadgets360.com/mobiles/news/infinix-hot-11-11s-price-in-india-rs-8999-10999-launch-sale-date-september-21-specifications-mediatek-helio-g70-g88-soc-2544115',
    ('infinix|hot 11', 'phone_sensors'): 'https://www.gadgets360.com/mobiles/news/infinix-hot-11-11s-price-in-india-rs-8999-10999-launch-sale-date-september-21-specifications-mediatek-helio-g70-g88-soc-2544115',
    ('infinix|hot 11', 'sim_type'): 'https://www.gadgets360.com/mobiles/news/infinix-hot-11-11s-price-in-india-rs-8999-10999-launch-sale-date-september-21-specifications-mediatek-helio-g70-g88-soc-2544115',
    ('infinix|hot 11', 'bluetooth'): 'https://www.gadgets360.com/mobiles/news/infinix-hot-11-11s-price-in-india-rs-8999-10999-launch-sale-date-september-21-specifications-mediatek-helio-g70-g88-soc-2544115',
    ('infinix|hot 11', 'charging_port'): 'https://www.gadgets360.com/mobiles/news/infinix-hot-11-11s-price-in-india-rs-8999-10999-launch-sale-date-september-21-specifications-mediatek-helio-g70-g88-soc-2544115',
    ('apple|iphone 11', 'battery_mah'): 'https://www.ifixit.com/Teardown/iPhone%2B11%2BTeardown/126192',
    ('apple|iphone 13', 'battery_mah'): 'https://www.ifixit.com/Device/iPhone_13',
    ('apple|iphone 15', 'ram_capacity'): 'https://electronics360.globalspec.com/article/20734/techinsights-teardown-apple-iphone-15',
    ('apple|iphone 15 plus', 'ram_capacity'): 'https://www.techinsights.com/blog/deep-dive-teardown-apple-iphone-15-plus-a3094-smartphone',
    ('apple|iphone 15 plus', 'ram_type'): 'https://www.techinsights.com/blog/deep-dive-teardown-apple-iphone-15-plus-a3094-smartphone',
    ('apple|iphone 15 plus 256gb', 'ram_capacity'): 'https://www.techinsights.com/blog/deep-dive-teardown-apple-iphone-15-plus-a3094-smartphone',
    ('apple|iphone 15 plus 256gb', 'ram_type'): 'https://www.techinsights.com/blog/deep-dive-teardown-apple-iphone-15-plus-a3094-smartphone',
    ('apple|iphone 15 plus 256gb', 'storage_chip'): 'https://www.techinsights.com/blog/deep-dive-teardown-apple-iphone-15-plus-a3094-smartphone',
    ('apple|iphone 16', 'ram_capacity'): 'https://www.techinsights.com/ja/node/58611',
    ("karbonn|rebel", "weight"): "https://www.91mobiles.com/reviews/karbonn-rebel-4g-review/",
    ("poco|x8 pro max", "weight"): "https://indianexpress.com/article/technology/tech-reviews/poco-x8-pro-max-review-10636310/",
    ("redmi|note 13 5g", "weight"): "https://www.notebookcheck.net/Xiaomi-Redmi-Note-13-5G-Smartphone-Review-120-Hz-AMOLED-and-capable-108-MP-shooter-for-less-than-20-000-EUR200.833499.0.html",
    ("nothing|phone 3a pro", "weight"): "https://timesofindia.indiatimes.com/technology/reviews/nothing-phone-3a-pro-review-this-is-the-way-to-do-midrange-right/articleshow/120519155.cms",
    ("infinix|smart 20 4g", "weight"): "https://www.smartprix.com/bytes/infinix-smart-20-4g-review-built-for-the-basics/",
    ('karbonn|rebel', 'rear_ultrawide_note'): 'https://www.91mobiles.com/reviews/karbonn-rebel-4g-review/',
    ('infinix|smart 8 hd', 'ip_rating'): 'https://www.gadgets360.com/mobiles/reviews/infinix-smart-8-hd-review-5783427',
    ('samsung|galaxy m04 128gb', 'wired_charge_reference'): 'https://gadgets.beebom.com/mobile/samsung-galaxy-m04?view=specs',
    ('samsung|galaxy m04 128gb', 'comparison_refresh_note'): 'https://gadgets.beebom.com/mobile/samsung-galaxy-m04?view=specs',
    ('samsung|galaxy m04', 'wired_charge_reference'): 'https://gadgets.beebom.com/mobile/samsung-galaxy-m04?view=specs',
    ('samsung|galaxy m04', 'comparison_refresh_note'): 'https://gadgets.beebom.com/mobile/samsung-galaxy-m04?view=specs',
    ('oneplus|n6 5g', 'gpu'): 'https://www.91mobiles.com/oneplus-n6-5g-price-in-india',
    ('lava|yuva 5g 128gb', 'gpu'): 'https://benchmarks.ul.com/hardware/phone/Lava%2BYuva%2B5G%2Breview',
    ('lava|blaze duo 3', 'gpu'): 'https://www.91mobiles.com/lava-blaze-duo-3-price-in-india',
    ('iqoo|z11 5g', 'gpu'): 'https://www.91mobiles.com/iqoo-z11-price-in-india',
    ('infinix|hot 11', 'comparison_refresh_note'): 'https://gadgets.beebom.com/mobile/infinix-hot-11',
    ('vivo|x300 ultra', 'comparison_software'): 'https://www.91mobiles.com/reviews/vivo-x300-ultra-review/',
    ('vivo|x fold6', 'gpu'): 'https://benchmarks.ul.com/en-sc/hardware/tablet/Vivo%2BX%2BFold6%2Breview',
    ('xiaomi|14 civi', 'display_resolution'): 'https://www.gadgets360.com/mobiles/reviews/xiaomi-14-civi-review-6004424',
    ('xiaomi|17 ultra', 'comparison_software'): 'https://www.gsmarena.com/xiaomi_17_ultra_global-review-2933p4.php',
    ('vivo|t5 5g', 'gpu'): 'https://www.91mobiles.com/vivo-t5-5g-price-in-india',
    ('vivo|t5x', 'ois'): 'https://gadgets.beebom.com/reviews/vivo-t5x-review',
    ('vivo|t5x', 'rear_video'): 'https://gadgets.beebom.com/reviews/vivo-t5x-review',
    ('vivo|t5x 5g', 'ois'): 'https://gadgets.beebom.com/reviews/vivo-t5x-review',
    ('vivo|t5x 5g', 'rear_video'): 'https://gadgets.beebom.com/reviews/vivo-t5x-review',
    ('vivo|v30 pro', 'comparison_software'): 'https://www.gadgets360.com/mobiles/reviews/vivo-v30-pro-review-5414138',
    ('vivo|v30 pro', 'ip_rating'): 'https://www.gadgets360.com/mobiles/reviews/vivo-v30-pro-review-5414138',
    ('vivo|v40 pro', 'comparison_software'): 'https://www.gadgets360.com/mobiles/reviews/vivo-v40-pro-review-6900322',
    ('vivo|x200 fe', 'comparison_software'): 'https://www.fonearena.com/blog/459570/vivo-x200-fe-review.html',
    ('tecno|camon 50 ultra', 'comparison_software'): 'https://www.91mobiles.com/reviews/tecno-camon-50-ultra-review/',
    ('tecno|pova curve 5g', 'display_resolution'): 'https://www.fonearena.com/blog/455238/tecno-pova-curve-5g-review.html',
    ('tecno|pova curve 5g', 'rear_camera_system'): 'https://www.fonearena.com/blog/455238/tecno-pova-curve-5g-review.html',
    ('tecno|pova curve 5g', 'rear_ultrawide_note'): 'https://www.fonearena.com/blog/455238/tecno-pova-curve-5g-review.html',
    ('tecno|pova curve 5g', 'ois'): 'https://www.fonearena.com/blog/455238/tecno-pova-curve-5g-review.html',
    ('tecno|pova curve 5g', 'comparison_software'): 'https://www.fonearena.com/blog/455238/tecno-pova-curve-5g-review.html',
    ('tecno|pova curve 5g', 'rear_video'): 'https://www.fonearena.com/blog/455238/tecno-pova-curve-5g-review.html',
    ('vivo|s2 5g', 'gpu'): 'https://benchmarks.ul.com/en/hardware/phone/Vivo%2BS2%2Breview',
    ('samsung|galaxy m36 5g', 'rear_ultrawide_note'): 'https://www.fonearena.com/blog/461119/samsung-galaxy-m36-5g-review.html',
    ('samsung|galaxy m36 5g mobile velvet', 'rear_ultrawide_note'): 'https://www.fonearena.com/blog/461119/samsung-galaxy-m36-5g-review.html',
    ('poco|x8 power 5g', 'ois'): 'https://www.91mobiles.com/reviews/poco-x8-power-review/',
    ('realme|12 pro plus', 'comparison_software'): 'https://indianexpress.com/article/technology/tech-reviews/realme-12-pro-plus-review-9135051/',
    ('realme|13 pro plus', 'comparison_software'): 'https://www.91mobiles.com/hub/realme-13-pro-plus-review/',
    ('realme|gt 6', 'comparison_software'): 'https://www.gadgets360.com/mobiles/reviews/realme-gt-6-review-5910870',
    ('realme|gt 6t', 'comparison_software'): 'https://www.gsmarena.com/realme_gt_6t-review-2730p4.php',
    ('realme|gt 6t', 'ip_rating'): 'https://www.gadgets360.com/mobiles/reviews/realme-gt-6t-review-6268252',
    ('realme|gt 7', 'comparison_software'): 'https://www.gadgets360.com/mobiles/reviews/realme-gt-7-and-gt-7t-review-8594110',
    ('poco|x6 neo 5g', 'comparison_software'): 'https://www.gadgets360.com/mobiles/reviews/poco-x6-neo-first-impressions-5230034',
    ('oneplus|nord 5', 'ip_rating'): 'https://www.indiatoday.in/technology/reviews/story/oneplus-nord-5-review-true-value-for-money-phone-with-slick-performance-and-long-lasting-battery-2752614-2025-07-08',
    ('oneplus|nord ce4', 'ip_rating'): 'https://www.gadgets360.com/mobiles/reviews/oneplus-nord-ce4-5g-review-5351429',
    ('oneplus|nord ce 6 lite 5g', 'ois'): 'https://gadgets.beebom.com/reviews/oneplus-nord-ce-6-lite-review',

    ('oneplus|13s', 'ip_rating'): 'https://www.gadgets360.com/mobiles/reviews/oneplus-13s-review-8580559',
    ('oneplus|13s', 'comparison_software'): 'https://www.gadgets360.com/mobiles/reviews/oneplus-13s-review-8580559',
    ('oneplus|15', 'comparison_software'): 'https://www.techradar.com/phones/oneplus-phones/oneplus-15-review',

    **{("motorola|edge 50 fusion", field): "https://timesofindia.indiatimes.com/technology/reviews/motorola-edge-50-fusion-review-feature-rich-smartphone-at-competitive-price/articleshow/111747595.cms" for field in ("ois", "rear_camera_system", "rear_ultrawide_note")},
    **{("motorola|edge 50 ultra", field): "https://www.91mobiles.com/hub/motorola-edge-50-ultra-review/" for field in ("ois", "rear_camera_system", "rear_ultrawide_note")},
    ("lava|agni 4", "ip_rating"): "https://www.91mobiles.com/reviews/lava-agni-4-review/",
    ("iqoo|13", "ois"): "https://www.gadgets360.com/mobiles/reviews/iqoo-13-review-7161627",
    ("iqoo|neo 9 pro", "ip_rating"): "https://www.gadgets360.com/mobiles/reviews/iqoo-neo-9-pro-review-5104455",
    ("infinix|gt 30 pro", "ois"): "https://www.fonearena.com/blog/457383/infinix-gt-30-pro-review.html",
}
# Exact handset weight sheets may use a different retailer from other audited fields.
EXACT_INDIA_WEIGHT_LISTING = {
    "lava|virat v1": "https://www.telephoneshoppees.com/products/lava-virat-v1-4g-4-64gb",
    "lava|bold n2": "https://www.flipkart.com/hi/lava-bold-n2-indus-black-64-gb/p/itm525af7ffb8e2c",
    "lava|bold n2 5g": "https://www.flipkart.com/lava-bold-n2-5g-billionaire-blue-64-gb/p/itm8645d1f65952e",
    "lava|shark 2 5g": "https://www.flipkart.com/lava-shark2-5g-sonar-gold-64-gb/p/itm79ae91cbd2170",
    "lava|virat v1 5g": "https://www.flipkart.com/lava-virat-v1-5g-sonar-gold-128-gb/p/itm69174bc608491",
    "oneplus|n6x 5g": "https://www.croma.com/oneplus-n6x-5g-4gb-ram-128gb-ice-blue-/p/325440",
    "poco|f6 5g": "https://www.flipkart.com/poco-f6-5g-black-512-gb/p/itm847fc18c9acc8",
    "poco|x6 pro 5g": "https://www.flipkart.com/poco-x6-pro-5g-yellow-512-gb/p/itm46a0b51f57a68",
    "poco|x7 pro": "https://www.flipkart.com/poco-x7-pro-5g/p/itm8fdd9bc638443",
    "poco|x7 pro 5g": "https://www.flipkart.com/poco-x7-pro-5g/p/itm8fdd9bc638443",
    "poco|x8 5g": "https://www.flipkart.com/poco-x8-5g-black-256-gb/p/itm54d793f4001d7?ov_redirect=true",
    "redmi|a3x": "https://www.flipkart.com/redmi-a3x-midnight-black-128-gb/p/itmae02f9f3f765a",
    "samsung|galaxy m04": "https://www.flipkart.com/samsung-galaxy-m04-dark-blue-64-gb/p/itm588bf37c1ede1",
    "tecno|pova 8 5g": "https://www.flipkart.com/tecno-pova-8-5g-16-bit-white-128-gb/p/itm575d24d0ce5fc",
    "tecno|pova 8 pro 5g": "https://www.flipkart.com/tecno-pova-8-pro-5g-tundra-green-256-gb/p/itmff783095ed31c",
    "tecno|pova curve 2": "https://www.flipkart.com/tecno-pova-curve-2-5g/p/itm1160d6853298d?BU=Mobile",
    "tecno|pova curve 5g": "https://www.flipkart.com/tecno-pova-curve-5g-magic-silver-128-gb/p/itma403c7d655267?ov_redirect=true",
    "tecno|spark 50 5g": "https://www.flipkart.com/tecno-spark-50-5g-fantasy-purple-128-gb/p/itmb3923bf4ff9a6?q=Tecno+Spark+50+5G"
}

EXACT_DEVICE_VARIANT_FIELD = {
    ('oppo|a17', 'ram_capacity'): 'https://www.flipkart.com/oppo-a17-midnight-black-64-gb/p/itm972be448027ca',
    ('oppo|a17', 'storage_options'): 'https://www.flipkart.com/oppo-a17-midnight-black-64-gb/p/itm972be448027ca',
    ('oppo|a38', 'ram_capacity'): 'https://www.flipkart.com/oppo-a38-glowing-black-128-gb/p/itm8ae979c4999fd',
    ('oppo|a38', 'storage_options'): 'https://www.flipkart.com/oppo-a38-glowing-black-128-gb/p/itm8ae979c4999fd',
    ('oppo|a38', 'storage_type'): 'https://www.flipkart.com/oppo-a38-glowing-black-128-gb/p/itm8ae979c4999fd',
    ('oppo|a38', 'usb_otg'): 'https://www.flipkart.com/oppo-a38-glowing-black-128-gb/p/itm8ae979c4999fd',
    ('oppo|a3x 128gb', 'ram_capacity'): 'https://www.flipkart.com/p/p/itmb6580550fdab9',
    ('oppo|a3x 128gb', 'storage_options'): 'https://www.flipkart.com/p/p/itmb6580550fdab9',
    ('oneplus|15r 16gb 512gb', 'storage_options'): 'https://www.reliancedigital.in/product/oneplus-15r-5g-512-gb-16-gb-ram-mint-breeze-mobile-phone-mqjdtq-10197596',
    ('motorola|moto g86 power', 'ram_capacity'): 'https://www.flipkart.com/motorola-g86-power/p/itm7a10bb7b619d8',
    ('motorola|moto g86 power', 'ram_type'): 'https://www.flipkart.com/motorola-g86-power/p/itm7a10bb7b619d8',
    ('motorola|moto g86 power', 'storage_options'): 'https://www.flipkart.com/motorola-g86-power/p/itm7a10bb7b619d8',
    ('motorola|moto g86 power', 'storage_expansion'): 'https://www.flipkart.com/motorola-g86-power/p/itm7a10bb7b619d8',
    ('motorola|moto g86 power', 'bluetooth'): 'https://www.flipkart.com/motorola-g86-power/p/itm7a10bb7b619d8',
    ('motorola|moto g86 power', 'wifi'): 'https://www.flipkart.com/motorola-g86-power/p/itm7a10bb7b619d8',
    ('motorola|moto g86 power', 'nfc'): 'https://www.flipkart.com/motorola-g86-power/p/itm7a10bb7b619d8',
    ('motorola|edge 70', 'ram_type'): 'https://www.flipkart.com/motorola-edge-70/p/itmc5fb119ade9e5',
    ('motorola|edge 70', 'ram_capacity'): 'https://www.flipkart.com/motorola-edge-70/p/itmc5fb119ade9e5',
    ('motorola|edge 70', 'storage_options'): 'https://www.flipkart.com/motorola-edge-70/p/itmc5fb119ade9e5',
    ('motorola|edge 70', 'weight'): 'https://www.flipkart.com/motorola-edge-70/p/itmc5fb119ade9e5',
    ('motorola|moto g34 5g', 'ram_type'): 'https://www.flipkart.com/motorola-g34-5g-charcoal-black-128-gb/p/itm357c0dba433c3',
    ('motorola|moto g34 5g', 'wifi'): 'https://www.flipkart.com/motorola-g34-5g-charcoal-black-128-gb/p/itm357c0dba433c3',
    ('lava|virat v1', 'ram_capacity'): 'https://www.flipkart.com/lava-virat-v1-deccan-grey-64-gb/p/itmed225fe6c3db4',
    ('lava|virat v1', 'storage_options'): 'https://www.flipkart.com/lava-virat-v1-deccan-grey-64-gb/p/itmed225fe6c3db4',
    ('lava|virat v1 pro 5g', 'ram_capacity'): 'https://www.flipkart.com/lava-virat-v1-pro-5g-spiti-frost-128-gb/p/itmd2711f16b802e',
    ('lava|virat v1 pro 5g', 'storage_options'): 'https://www.flipkart.com/lava-virat-v1-pro-5g-spiti-frost-128-gb/p/itmd2711f16b802e',
}

EXACT_LAUNCH_ADDENDUM = {
    ('oneplus|15r 16gb 512gb', 'ram_capacity'): 'https://www.gadgets360.com/mobiles/news/oneplus-15r-price-in-india-launch-16gb-ram-variant-specifications-features-11649643',
    ('motorola|edge 70 max', 'ram_capacity'): 'https://www.ptinews.com/press-release/motorola-edge-70-max-the-complete-performance-powerhouse-featuring-flagship-snapdragon-8-gen-5-processor-the-segment-s-only-quad-hd-2k-extreme-amoled-display-segment-s-only-25w-qi2-2-magnetic-wireless-charging-with-massive-7100mah-battery-goes-on-sale-starting-at-just-rs-49-999-/3878993',
    ('motorola|edge 70 max', 'ram_type'): 'https://www.ptinews.com/press-release/motorola-edge-70-max-the-complete-performance-powerhouse-featuring-flagship-snapdragon-8-gen-5-processor-the-segment-s-only-quad-hd-2k-extreme-amoled-display-segment-s-only-25w-qi2-2-magnetic-wireless-charging-with-massive-7100mah-battery-goes-on-sale-starting-at-just-rs-49-999-/3878993',
    ('motorola|edge 70 max', 'storage_type'): 'https://www.ptinews.com/press-release/motorola-edge-70-max-the-complete-performance-powerhouse-featuring-flagship-snapdragon-8-gen-5-processor-the-segment-s-only-quad-hd-2k-extreme-amoled-display-segment-s-only-25w-qi2-2-magnetic-wireless-charging-with-massive-7100mah-battery-goes-on-sale-starting-at-just-rs-49-999-/3878993',
    ('motorola|edge 70 max', 'storage_options'): 'https://www.ptinews.com/press-release/motorola-edge-70-max-the-complete-performance-powerhouse-featuring-flagship-snapdragon-8-gen-5-processor-the-segment-s-only-quad-hd-2k-extreme-amoled-display-segment-s-only-25w-qi2-2-magnetic-wireless-charging-with-massive-7100mah-battery-goes-on-sale-starting-at-just-rs-49-999-/3878993',
    ('motorola|edge 70 max', 'wireless_charging'): 'https://www.ptinews.com/press-release/motorola-edge-70-max-the-complete-performance-powerhouse-featuring-flagship-snapdragon-8-gen-5-processor-the-segment-s-only-quad-hd-2k-extreme-amoled-display-segment-s-only-25w-qi2-2-magnetic-wireless-charging-with-massive-7100mah-battery-goes-on-sale-starting-at-just-rs-49-999-/3878993',
    ('lava|virat v1 5g', 'ram_capacity'): 'https://www.fonearena.com/blog/491138/lava-virat-v1-5g-128gb-price-specifications.html',
    ('lava|virat v1 5g', 'ram_type'): 'https://www.fonearena.com/blog/491138/lava-virat-v1-5g-128gb-price-specifications.html',
    ('lava|virat v1 5g', 'storage_options'): 'https://www.fonearena.com/blog/491138/lava-virat-v1-5g-128gb-price-specifications.html',
    ('lava|virat v1 5g', 'storage_type'): 'https://www.fonearena.com/blog/491138/lava-virat-v1-5g-128gb-price-specifications.html',
    ('lava|virat v1 5g', 'storage_expansion'): 'https://www.fonearena.com/blog/491138/lava-virat-v1-5g-128gb-price-specifications.html',
    ('lava|virat v1 5g', 'display_brightness'): 'https://www.fonearena.com/blog/491138/lava-virat-v1-5g-128gb-price-specifications.html',
    ('lava|virat v1 5g', 'sim_type'): 'https://www.fonearena.com/blog/491138/lava-virat-v1-5g-128gb-price-specifications.html',
    ('lava|virat v1 5g', 'wifi'): 'https://www.fonearena.com/blog/491138/lava-virat-v1-5g-128gb-price-specifications.html',
    ('lava|virat v1 5g', 'bluetooth'): 'https://www.fonearena.com/blog/491138/lava-virat-v1-5g-128gb-price-specifications.html',
    ('lava|virat v1 5g', 'positioning'): 'https://www.fonearena.com/blog/491138/lava-virat-v1-5g-128gb-price-specifications.html',
    ('lava|virat v1 5g', 'charging_port'): 'https://www.fonearena.com/blog/491138/lava-virat-v1-5g-128gb-price-specifications.html',
    ('lava|virat v1 5g', 'phone_sensors'): 'https://www.fonearena.com/blog/491138/lava-virat-v1-5g-128gb-price-specifications.html',
    ('lava|yuva 5g 128gb', 'ram_capacity'): 'https://www.fonearena.com/blog/425180/lava-yuva-5g-price-specifications.html',
    ('lava|yuva 5g 128gb', 'storage_type'): 'https://www.fonearena.com/blog/425180/lava-yuva-5g-price-specifications.html',
    ('lava|yuva 5g 128gb', 'storage_expansion'): 'https://www.fonearena.com/blog/425180/lava-yuva-5g-price-specifications.html',
    ('lava|yuva 5g 128gb', 'sim_type'): 'https://www.fonearena.com/blog/425180/lava-yuva-5g-price-specifications.html',
    ('lava|yuva 5g 128gb', 'wifi'): 'https://www.fonearena.com/blog/425180/lava-yuva-5g-price-specifications.html',
    ('lava|yuva 5g 128gb', 'bluetooth'): 'https://www.fonearena.com/blog/425180/lava-yuva-5g-price-specifications.html',
    ('lava|yuva 5g 128gb', 'positioning'): 'https://www.fonearena.com/blog/425180/lava-yuva-5g-price-specifications.html',
    ('lava|yuva 5g 128gb', 'charging_port'): 'https://www.fonearena.com/blog/425180/lava-yuva-5g-price-specifications.html',
    ('lava|yuva 5g 128gb', 'phone_sensors'): 'https://www.fonearena.com/blog/425180/lava-yuva-5g-price-specifications.html',
    ('lava|yuva 5g 128gb', 'build_material'): 'https://www.fonearena.com/blog/425180/lava-yuva-5g-price-specifications.html',
    ('lava|blaze duo 3', 'ram_capacity'): 'https://www.gadgets360.com/mobiles/news/lava-blaze-duo-3-price-in-india-launch-specifications-features-10783866',
    ('lava|blaze duo 3', 'storage_options'): 'https://www.gadgets360.com/mobiles/news/lava-blaze-duo-3-price-in-india-launch-specifications-features-10783866',
    ('lava|bold n2 5g', 'ram_capacity'): 'https://www.fonearena.com/blog/484131/lava-bold-n2-5g-price-specifications.html',
    ('lava|bold n2 5g', 'ram_type'): 'https://www.fonearena.com/blog/484131/lava-bold-n2-5g-price-specifications.html',
    ('lava|bold n2 5g', 'storage_options'): 'https://www.fonearena.com/blog/484131/lava-bold-n2-5g-price-specifications.html',
    ('lava|bold n2 5g', 'storage_type'): 'https://www.fonearena.com/blog/484131/lava-bold-n2-5g-price-specifications.html',
    ('lava|bold n2 5g', 'storage_expansion'): 'https://www.fonearena.com/blog/484131/lava-bold-n2-5g-price-specifications.html',
    ('lava|bold n2 lite', 'ram_capacity'): 'https://www.fonearena.com/blog/478879/lava-bold-n2-price-specifications.html',
    ('lava|bold n2 lite', 'storage_options'): 'https://www.fonearena.com/blog/478879/lava-bold-n2-price-specifications.html',
    ('lava|bold n2 lite', 'storage_expansion'): 'https://www.fonearena.com/blog/478879/lava-bold-n2-price-specifications.html',
    ('lava|bold n2 lite', 'wifi'): 'https://www.fonearena.com/blog/478879/lava-bold-n2-price-specifications.html',
    ('lava|bold n2 lite', 'bluetooth'): 'https://www.fonearena.com/blog/478879/lava-bold-n2-price-specifications.html',
    ('lava|bold n2 lite', 'positioning'): 'https://www.fonearena.com/blog/478879/lava-bold-n2-price-specifications.html',
    ('lava|bold n2 lite', 'charging_port'): 'https://www.fonearena.com/blog/478879/lava-bold-n2-price-specifications.html',
}

LISTING_FIELDS = frozenset(("chipset", "display_type", "display_resolution", "comparison_refresh_note",
                           "battery_capacity_description", "weight", "rear_camera_system",
                           "front_camera_detail", "rear_ultrawide_note", "comparison_software",
                           "wired_charge_reference", "ip_rating", "storage_gb",
                           # Plain listing facts, used only when the maker page is silent.
                           "dimensions", "storage_options", "display_brightness", "charging_port",
                           "bluetooth", "wifi", "nfc", "sim_type", "ois"))
SOURCE_LABELS = {
    "manufacturer_interview": ("Manufacturer interview", "निर्माता का साक्षात्कार"),
    "unresolved_evidence": ("Evidence checked", "जाँचा गया स्रोत"),
    "exact_launch_report": ("India launch coverage", "भारतीय लॉन्च रिपोर्ट"),
    "independent_refresh_review": ("Independent hands-on review", "स्वतंत्र समीक्षा"),
    "independent_model_review": ("Independent hands-on review", "स्वतंत्र समीक्षा"),
    "exact_india_listing": ("Exact India retailer listing", "सटीक भारतीय रिटेलर लिस्टिंग"),
    "matched_chipmaker": ("Chip manufacturer", "चिप निर्माता"),
}

EXACT_UNRESOLVED_SOURCE = {
    ("karbonn|rebel pro", "weight"): "https://karbonnr-bel.com/rebel-pro",
    ('infinix|hot 11', 'ois'): 'https://www.gadgets360.com/mobiles/news/infinix-hot-11-11s-price-in-india-rs-8999-10999-launch-sale-date-september-21-specifications-mediatek-helio-g70-g88-soc-2544115',
    ('infinix|hot 11', 'ip_rating'): 'https://www.flipkart.com/infinix-hot-11-silver-wave-64-gb/p/itmd3fa090280783',
    ('infinix|smart 8 128gb', 'ip_rating'): 'https://infinixmobiles.in/pages/smart-8-specs',
    ('karbonn|rebel', 'display_resolution'): 'https://www.91mobiles.com/reviews/karbonn-rebel-4g-review/',
    ('karbonn|rebel pro', 'display_resolution'): 'https://karbonnr-bel.com/rebel-pro',
    ('lava|blaze duo 3', 'ois'): 'https://www.fonearena.com/blog/473707/lava-blaze-duo-3-price-specifications.html',
    ('lava|bold n2', 'rear_ultrawide_note'): 'https://www.livemint.com/technology/tech-news/lava-bold-n2-launched-in-india-with-a-5-000mah-battery-price-specifications-and-more-11771320468157.html',
    ('lava|bold n2', 'ois'): 'https://www.livemint.com/technology/tech-news/lava-bold-n2-launched-in-india-with-a-5-000mah-battery-price-specifications-and-more-11771320468157.html',
    ('lava|bold n2 5g', 'display_resolution'): 'https://www.fonearena.com/blog/484131/lava-bold-n2-5g-price-specifications.html',
    ('lava|bold n2 5g', 'rear_ultrawide_note'): 'https://www.flipkart.com/lava-bold-n2-5g-billionaire-blue-64-gb/p/itm8645d1f65952e',
    ('lava|bold n2 5g', 'ois'): 'https://techarcinsights.com/industry-updates/lava-bold-n2-5g-goes-live-on-amazon-on-june-9-at-inr-11999/',
    ('lava|bold n2 lite', 'rear_ultrawide_note'): 'https://www.fonearena.com/blog/478879/lava-bold-n2-price-specifications.html',
    ('lava|bold n2 lite', 'ois'): 'https://www.fonearena.com/blog/478879/lava-bold-n2-price-specifications.html',
    ('lava|shark 2 5g', 'display_resolution'): 'https://www.fonearena.com/blog/483657/lava-shark-2-5g-price-specifications.html',
    ('lava|shark 2 5g', 'ois'): 'https://www.91mobiles.com/reviews/lava-shark-2-5g-review/',
    ('lava|virat v1', 'rear_ultrawide_note'): 'https://www.fonearena.com/blog/488189/lava-virat-v1-5g-price-specifications-virat-v1.html',
    ('lava|virat v1', 'ois'): 'https://www.fonearena.com/blog/488189/lava-virat-v1-5g-price-specifications-virat-v1.html',
    ('lava|virat v1 5g', 'rear_ultrawide_note'): 'https://www.fonearena.com/blog/488189/lava-virat-v1-5g-price-specifications-virat-v1.html',
    ('lava|virat v1 5g', 'ois'): 'https://www.fonearena.com/blog/488189/lava-virat-v1-5g-price-specifications-virat-v1.html',
    ('lava|virat v1 pro 5g', 'ois'): 'https://www.flipkart.com/lava-virat-v1-pro-5g-spiti-frost-128-gb/p/itmd2711f16b802e',
    ('lava|yuva 5g 128gb', 'ois'): 'https://www.fonearena.com/blog/425180/lava-yuva-5g-price-specifications.html',
    ('lava|yuva 5g 128gb', 'ip_rating'): 'https://www.fonearena.com/blog/425180/lava-yuva-5g-price-specifications.html',
    ('motorola|moto g34 5g', 'ois'): 'https://www.gadgets360.com/mobiles/reviews/moto-g34-review-4924169',
}


def _field_source(key, field, fact, default):
    url = fact.get("source_url", default)
    if fact.get("source_kind") == "independent_refresh_review":
        return field == "comparison_refresh_note" and url == INDEPENDENT_REFRESH.get(key)
    kind = fact.get("source_kind")
    if kind == "manufacturer_interview":
        return field == "ram_capacity" and key in ('apple|iphone 16 plus', 'apple|iphone 16 pro') and url == 'https://www.youtube.com/watch?v=NmsNxBkemp0&t=133s'
    if (key, field) in EXACT_UNRESOLVED_SOURCE and url == EXACT_UNRESOLVED_SOURCE[key, field]:
        return kind == "unresolved_evidence" and fact.get("status") in ("not_disclosed", "conflicting")
    if kind == "independent_model_review":
        return url == EXACT_REVIEW.get((key, field))
    if kind == "exact_india_listing":
        if isinstance(url, str) and url and url == EXACT_DEVICE_VARIANT_FIELD.get((key, field)):
            return True
        if field == "weight" and url == EXACT_INDIA_WEIGHT_LISTING.get(key):
            return True
        return (field in LISTING_FIELDS or (key, field) == ("nothing|phone 4b", "gpu")
                or ((key, field) == ("poco|x6 neo 5g", "ois") and fact.get("status") == "not_disclosed")) and url == INDIA_LISTING.get(key)
    if kind == "exact_launch_report":
        if isinstance(url, str) and url and url == EXACT_LAUNCH_ADDENDUM.get((key, field)):
            return True
        return field in LISTING_FIELDS and url in (EXACT_LAUNCH.get(key), EXACT_LAUNCH_FIELD.get((key, field)))
    if kind == "matched_chipmaker":
        return url == CHIP_SOURCE.get((key, field))
    return kind is None and (_device_source(url) or url == EXACT_BRAND_CAMPAIGN.get(key)
                             or url == EXACT_MANUFACTURER_DOCUMENT.get((key, field)))


@lru_cache(maxsize=1)
def source_manifest():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    date.fromisoformat(data["checked_on"])
    for key, row in data["models"].items():
        url = row["source_url"]
        valid_row_source = (row.get("source_kind") == "phone_manufacturer" and (_device_source(url) or url == EXACT_BRAND_CAMPAIGN.get(key))) or (
            row.get("source_kind") == "exact_india_listing" and url == INDIA_LISTING.get(key)) or (
            row.get("source_kind") == "exact_launch_report" and url == EXACT_LAUNCH.get(key))
        if (not re.fullmatch(r"[a-z0-9 /+.-]+\|[a-z0-9 +./-]+", key) or
                not valid_row_source):
            raise ValueError("Invalid specification review data: " + key)
        if key.startswith("apple|") and url != APPLE_INDIA_PRODUCT_SPECS.get(key) and (
                urlsplit(url).hostname != "support.apple.com" or not re.fullmatch(r"/en-in/\d{6}", urlsplit(url).path)):
            raise ValueError("Apple audit requires the reviewed India model technical specification")
        for field, fact in row["fields"].items():
            if (field not in ALLOWED or not isinstance(fact.get("label"), str) or
                    not _field_source(key, field, fact, url) or
                    (fact.get("status") not in (None, "not_disclosed", "conflicting")) or
                    not isinstance(fact.get("value"), str) or not 0 < len(fact["label"]) < 75 or
                    not 0 < len(fact["value"]) < 320):
                raise ValueError("Invalid specification review field: " + field)
    return data


def enrich(card):
    """Add detail-only data, and leave sourced or unsourced existing values intact."""
    data = source_manifest()
    review = data["models"].get(card.get("model_key"))
    if not review:
        return card
    original = card.get("specifications") or {}
    accepted = {}
    for key, fact in review["fields"].items():
        existing = original.get(key)
        value = existing.get("value") if isinstance(existing, dict) else existing
        if value not in (None, "", [], {}):
            continue
        accepted[key] = dict(fact, source_url=fact.get("source_url", review["source_url"]), checked_on=data["checked_on"])
    if accepted:
        card["audit_extra_specifications"] = accepted
    return card


HINDI_EXTRA_LABELS = {
    # Keyed by the exact English label, so a label carrying a caveat
    # (e.g. "Wired charging (Google test/reference)") stays as written.
    "Display brightness": "डिस्प्ले ब्राइटनेस", "Optical stabilization": "कैमरा स्टेबिलाइज़ेशन (OIS)",
    "Optical image stabilization": "कैमरा स्टेबिलाइज़ेशन (OIS)", "Rear camera stabilization": "रियर कैमरा स्टेबिलाइज़ेशन",
    "Rear ultrawide": "अल्ट्रा-वाइड कैमरा", "Ultrawide camera": "अल्ट्रा-वाइड कैमरा", "Weight": "वज़न",
    "Display refresh rate": "डिस्प्ले रिफ्रेश रेट", "Maximum display refresh rate": "अधिकतम डिस्प्ले रिफ्रेश रेट",
    "Wireless charging": "वायरलेस चार्जिंग", "Wired charging": "वायर्ड चार्जिंग",
    "Ingress protection": "धूल-पानी से सुरक्षा (IP रेटिंग)", "Dust and water resistance": "धूल-पानी से सुरक्षा",
    "Water / dust resistance": "धूल-पानी से सुरक्षा", "Dimensions": "आकार",
    "Dimensions (H × W × D)": "आकार (लंबाई × चौड़ाई × मोटाई)", "Display resolution": "स्क्रीन रेज़ोल्यूशन",
    "CPU layout": "CPU कोर", "Software / security support": "सॉफ़्टवेयर / सिक्योरिटी सपोर्ट",
    "Software / updates": "सॉफ़्टवेयर / अपडेट", "Software support": "सॉफ़्टवेयर सपोर्ट",
    "Launch software": "लॉन्च के समय सॉफ़्टवेयर", "Maker-listed storage options": "कंपनी के बताए स्टोरेज विकल्प",
    "Storage configurations": "स्टोरेज विकल्प", "Rear video recording": "रियर वीडियो रिकॉर्डिंग", "Rear video": "रियर वीडियो",
    "USB port": "USB पोर्ट", "Front camera": "फ्रंट कैमरा", "Rear cameras": "रियर कैमरे", "Display type": "डिस्प्ले का प्रकार",
    "Processor": "प्रोसेसर", "Integrated GPU": "ग्राफ़िक्स प्रोसेसर", "Speakers": "स्पीकर", "Audio": "ऑडियो",
    "Battery": "बैटरी", "Battery capacity": "बैटरी क्षमता", "Biometrics and sensors": "बायोमेट्रिक और सेंसर",
    "Security patch schedule": "सिक्योरिटी पैच का अंतराल", "Rated video playback": "कंपनी के अनुसार वीडियो प्लेबैक",
    "Manufacturer-rated video playback": "कंपनी के अनुसार वीडियो प्लेबैक",
    "Apple-rated video playback": "Apple के अनुसार वीडियो प्लेबैक",
}


def extra_spec_entries(card, *, hindi=False):
    """Audited extra facts as spec-sheet entries (python/spec_sheet.py)."""
    out = []
    for key, fact in (card.get("audit_extra_specifications") or {}).items():
        if not fact.get("label") or fact.get("value") in (None, ""):
            continue
        out.append({"key": "", "label": HINDI_EXTRA_LABELS.get(fact["label"], fact["label"]) if hindi else fact["label"],
                    "value": str(fact["value"]), "source": fact.get("source_url"),
                    "source_label": SOURCE_LABELS.get(fact.get("source_kind"), ("Manufacturer source", "कंपनी का स्रोत"))[int(hindi)]})
    return out


def render_extra_specs(card, *, hindi=False):
    fields = card.get("audit_extra_specifications") or {}
    if not fields:
        return ""
    title = "निर्माता से सत्यापित अतिरिक्त स्पेसिफिकेशन" if hindi else "More specifications verified from the manufacturer"
    mixed = any(fact.get("source_kind") in SOURCE_LABELS for fact in fields.values())
    if mixed:
        title = "स्रोतों से सत्यापित अतिरिक्त स्पेसिफिकेशन" if hindi else "More source-verified specifications"
    def source_label(fact):
        return SOURCE_LABELS.get(fact.get("source_kind"), ("Manufacturer source", "कंपनी का स्रोत"))[int(hindi)]
    def label(key, fact):
        # Hindi pages get Hindi field names; values stay exactly as the source wrote them.
        return HINDI_EXTRA_LABELS.get(fact["label"], fact["label"]) if hindi else fact["label"]
    rows = "".join(
        f'<div><dt>{escape(label(key, fact))}</dt><dd>{escape(fact["value"])} · '
        f'<a href="{escape(fact["source_url"], quote=True)}">{source_label(fact)}</a></dd></div>'
        for key, fact in fields.items()
    )
    return f'<section class="phone-audit-extra"><h2>{title}</h2><dl>{rows}</dl></section>'

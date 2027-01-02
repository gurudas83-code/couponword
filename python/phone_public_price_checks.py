"""Dated first-party India listings. Not checkout quotes or live stock."""
from datetime import date
from html import escape

CHECKED = "2026-12-21"
# Same listing seen again later: the newer day is printed beside its amount.
RECHECKED = dict.fromkeys((
    "realme|16 5g", "realme|16t 5g", "vivo|v70 fe", "motorola|signature 27", "vivo|t5x 5g", "samsung|galaxy m17e 5g",
    "samsung|galaxy f70e 5g", "samsung|galaxy a37 5g", "samsung|galaxy a36 5g", "samsung|galaxy a56 5g", "oneplus|n6 lite",
    "oneplus|n6 5g", "oneplus|13", "infinix|hot 70 pro 5g", "lava|bold n2 lite", "nothing|phone 3a", "poco|m7 pro",
    "poco|x7 pro 5g", "samsung|galaxy f16 5g"), "2026-12-24") | {"redmi|15 5g": "2026-12-25", "iqoo|z10x 5g": "2026-12-25"}
# First seen in the search for phones that showed no price.
RECHECKED |= dict.fromkeys((
    'realme|c61 6gb ram', 'realme|narzo 80 lite 4g see', 'realme|p3 ultra', 'redmi|15c 5g',
    'redmi|redmi 15a 5g', 'redmi|redmi a7', 'samsung|galaxy a07 5g', 'samsung|galaxy f22',
    'samsung|galaxy m47 5g', 'samsung|galaxy m36 5g mobile velvet', 'samsung|galaxy s24 5g', 'samsung|galaxy s24 plus',
    'samsung|galaxy s24 ultra', 'samsung|galaxy s25', 'samsung|galaxy s25 edge', 'samsung|galaxy s25 plus',
    'samsung|galaxy s25 ultra', 'samsung|galaxy s26', 'samsung|galaxy s26 fe', 'samsung|galaxy s26 ultra',
    'samsung|galaxy z fold 8', 'tecno|camon 50 ultra', 'vivo|s2 5g', 'vivo|x fold6',
    'vivo|y31 5g', 'xiaomi redmi|redmi 17 5g', 'xiaomi redmi|redmi note 17 5g', 'xiaomi redmi|redmi turbo 5',
    'xiaomi|14 civi', 'xiaomi|17 ultra', 'apple|iphone 15 plus 256gb', 'apple|iphone 16 pro max',
    'apple|iphone 16e 256gb', 'apple|iphone 17e 512gb', 'page|infinix-note-50x-5g', 'infinix|note 60 pro 5g',
    'iqoo|15', 'iqoo|15r', 'iqoo|z10r', 'oneplus|15r 16gb 512gb',
    'oneplus|n6x 5g', 'oneplus|nord ce 6 5g', 'oneplus|nord ce 6 lite 5g', 'oppo|f31',
    'oppo|f31 pro plus', 'oppo|find x9 5g', 'oppo|k13 5g', 'oppo|reno 11 pro',
    'page|iqoo-z10-lite-5g', 'page|oppo-find-x9-ultra', 'page|poco-x8-pro', 'page|redmi-note-17-pro-5g',
    'page|redmi-note-17-pro-max-5g', 'page|vivo-v80-fe', 'poco|f7', 'realme|13 pro plus',
    'realme|p4s lite', 'redmi|17c 5g', 'samsung|galaxy f70 5g', 'vivo|s2 fe',
    'vivo|v80', 'vivo|x500 pro max',
), "2026-12-25")
# Opened again on Flipkart on 28 Dec 2026.
RECHECKED |= dict.fromkeys((
    'apple|iphone 15', 'apple|iphone 15 plus 256gb', 'apple|iphone 16 plus', 'apple|iphone 16 pro max',
    'apple|iphone 16e 256gb', 'apple|iphone 17 pro', 'apple|iphone 17 pro max', 'apple|iphone 17e 512gb',
    'apple|iphone 18 pro', 'apple|iphone 18 pro max', 'cmf|phone 1', 'google|pixel 10', 'google|pixel 10a', 'google|pixel 11',
    'realme|c61 6gb ram', 'redmi|a3x', 'samsung|galaxy f05',
    'google|pixel 11 pro', 'lava|virat v1', 'infinix|hot 70 pro 5g', 'infinix|note 40 5g', 'infinix|smart 20 4g', 'iqoo|z11 lite 5g',
    'lava|bold n2 5g', 'lava|bold n2 lite', 'lava|virat v1 5g', 'lava|virat v1 pro 5g', 'motorola|moto g45 5g',
    'motorola|signature 27', 'nothing|phone 3a', 'oneplus|13', 'oneplus|15r 16gb 512gb', 'oneplus|n6 5g', 'oneplus|n6 lite',
    'oneplus|n6x 5g', 'oppo|f35 5g', 'oppo|find x10', 'oppo|find x10 pro max', 'oppo|k13 5g', 'oppo|k14x 5g',
    'page|boltt-ace-5g', 'page|infinix-note-50x-5g', 'page|iqoo-z10-lite-5g', 'page|mivi-one-5g', 'page|moto-g37-power',
    'page|realme-14x-5g', 'page|redmi-a7-pro-5g', 'poco|c85 5g', 'poco|m7 5g', 'poco|m7 pro', 'poco|x7 pro 5g',
    'poco|x8 pro max', 'realme|16 5g', 'realme|16t 5g', 'realme|p1 5g', 'realme|p3 ultra', 'realme|p4r 5g', 'realme|p4s lite',
    'redmi|17c 5g', 'redmi|note 14 5g', 'redmi|redmi note 15 5g', 'samsung|galaxy a27 5g', 'samsung|galaxy a36 5g', 'samsung|galaxy a06 5g',
    'samsung|galaxy a37 5g', 'samsung|galaxy a56 5g', 'samsung|galaxy f16 5g', 'samsung|galaxy f36 5g',
    'samsung|galaxy f70 5g', 'samsung|galaxy f70 pro 5g', 'samsung|galaxy f70e 5g', 'samsung|galaxy m17e 5g', 'samsung|galaxy m47 5g', 'vivo|s2 fe',
    'vivo|t5x 5g', 'vivo|v70 fe', 'vivo|v80', 'vivo|x fold6', 'vivo|x500 pro max', 'xiaomi redmi|redmi 17 5g',
    'xiaomi redmi|redmi note 17 5g', 'samsung|galaxy m14 4g', 'oppo|a38', 'infinix|smart 8 128gb', 'oppo|a17',
), "2026-12-28")
# Same exact Bling Black 4/128 listing rechecked in guide_price_history on 31 Dec.
RECHECKED |= dict.fromkeys(("samsung|galaxy f16 5g", "poco|m7 pro", "page|moto-g37-power", "page|redmi-a7-pro-5g", "lava|bold n2 5g"), "2026-12-31")
# Exact F16 guide receipt and four matching public listings opened on 1 Jan 2027.
RECHECKED |= dict.fromkeys(("samsung|galaxy f16 5g", "poco|m7 pro", "page|moto-g37-power", "page|redmi-a7-pro-5g", "lava|bold n2 5g"), "2027-01-01")
RECHECKED["samsung|galaxy f16 5g"] = "2027-01-02"  # Bling Black 4/128, no PIN
# 2 Jan 2027 ordinary Flipkart product pages: exact SKU, selected RAM/storage
# and visible base amount matched structured listing. No delivery PIN checked.
RECHECKED |= dict.fromkeys((
    "oppo|a6x 5g", "samsung|galaxy f70e 5g", "poco|m7 pro",
    "motorola|moto g45 5g", "page|moto-g37-power", "page|redmi-a7-pro-5g",
    "realme|p4 lite 5g", "lava|bold n2 5g", "page|infinix-note-50x-5g",
    "samsung|galaxy f36 5g", "vivo|t4x 5g", "realme|p3",
    "poco|x7 pro 5g", "page|iqoo-z10-lite-5g",
    "oneplus|nord ce 6 lite 5g", "realme|p4x",
), "2027-01-02")

# Galaxy A17 5G: Flipkart listed none on 25 Dec 2026, so its 21 Dec amount was removed.


def checked_on(key):
    return RECHECKED.get(key, CHECKED)


# Model -> (price INR, RAM GB, storage GB, colour, exact Flipkart PID).
CHECKS = {
    'realme|16 5g': (34499, 8, 128, 'Air White', 'MOBHHM6T2WKRGYRP'),
    'realme|16t 5g': (33999, 8, 128, 'Starlight Black', 'MOBHN4XWWCX2WRHG'),
    'oppo|reno16 5g': (79999, 12, 256, 'Stellar Purple', 'MOBHZMBR6KNRJYZV'),
    'oppo|reno16c 5g': (62999, 12, 256, 'Stellar Purple', 'MOBHZMBR6AGMEDDZ'),
    'vivo|v70 fe': (44999, 8, 128, 'Monsoon Blue', 'MOBHZFFH8ZT8QZCR'),
    'oppo|find x10': (169999, 12, 512, 'Glacier Blue', 'MOBHS77JUMPTUX7P'),
    'oppo|find x10 pro max': (199999, 12, 512, 'Titanium Grey', 'MOBHS77JU7ZRZNVC'),
    'oppo|f35 5g': (42999, 8, 128, 'Wave Blue', 'MOBHRHZHXUBVTAPU'),
    'oppo|f35 pro 5g': (54999, 8, 256, 'Twilight Brown', 'MOBHRHZHDUUEHGGS'),
    'realme|p4s lite': (13999, 4, 64, 'Nebula Black', 'MOBHQZZGSGB5WZP9'),
    'redmi|17c 5g': (19999, 4, 128, 'Purple Dawn', 'MOBHS2SWVEKBQYQA'),
    'samsung|galaxy f70 5g': (19999, 4, 128, 'Vivid Violet', 'MOBHRV4XYK4GZGHQ'),
    'vivo|s2 fe': (38999, 6, 128, 'Zen White', 'MOBHR8G9NUTWGZ8H'),
    'vivo|v80': (62999, 8, 128, 'Sunrise Anthem', 'MOBHR8J2FRP7VRYG'),
    'vivo|x500 pro max': (164999, 12, 256, 'Eternal Black', 'MOBHST4KFJCKURT5'),
}

# Listings that are published on the exact catalogue card only.
CATALOGUE_CHECKS = {
    'oppo|a6x 5g': (18000, 4, 64, 'Olive Green', 'MOBHMCW9X8GGQYJM'),
    'vivo|t4x 5g': (19499, 8, 128, 'Pronto Purple', 'MOBH9JUSZHCX3JRG'),
    'realme|p3': (16999, 8, 128, 'Space Silver', 'MOBHAYN5SGFFG88U'),
    'realme|p4x': (26999, 8, 128, 'Elegant Pink', 'MOBHN7A8XGT43KXX'),
    'realme|c83 5g': (24999, 4, 128, 'Sprouting Green · charger in box', 'MOBHZW33NMZZRBKG'),
    'motorola|signature 27': (134999, 12, 256, 'PANTONE Capulet Olive', 'MOBHTFFHAK7DAATQ'),
    'vivo|y11 5g': (22499, 4, 128, 'Mystic Blue', 'MOBHZF4T4JRVTHY4'),
    'vivo|y21 5g': (22999, 8, 128, 'Mystic Blue', 'MOBHZF4TY2HHRZNT'),
    'vivo|x300 ultra': (159999, 16, 512, 'Eclipse Black', 'MOBHMKZ8SQQXZSR3'),
    'vivo|v70 elite': (66999, 8, 256, 'Passion Red 2026', 'MOBHZFFHG4XGQQJF'),
    'vivo|t5x 5g': (27999, 6, 128, 'Cosmic Green', 'MOBHQC8ZMRCP62TS'),
    'vivo|t5 pro 5g': (36999, 6, 128, 'Glacier Blue', 'MOBHR8KHZE5GBZYN'),
    'vivo|t5 5g': (49999, 12, 256, 'Royal Bronze', 'MOBHQC8DXH3M8M9G'),
    'tecno|spark 50 5g': (25221, 4, 128, 'Gold', 'MOBHSQ5WGFFRZN8H'),
    'tecno|pova 8 pro 5g': (49999, 8, 256, 'Arc White', 'MOBHQFDZTHKKVGKG'),
    'tecno|pova 8 5g': (29999, 6, 128, '16 Bit White', 'MOBHNR66ZZRFCWSY'),
    'samsung|galaxy m17e 5g': (16788, 4, 128, 'Blitz Blue', 'MOBHHTAUEZHBNGAQ'),
    'samsung|galaxy m17 5g': (25482, 8, 128, 'Moonlight Silver', 'MOBHGU9DZKPV3UDT'),
    'samsung|galaxy m06 5g': (14935, 4, 64, 'Blazing Black', 'MOBHDEYCZHZJWCNH'),
    'samsung|galaxy f70e 5g': (20499, 4, 128, 'Limelight Green', 'MOBHQGZQZ7SXPAGZ'),
    'samsung|galaxy f70 pro 5g': (41999, 8, 128, 'Alpha Black', 'MOBHZ8YSUXXHYGBR'),
    'samsung|galaxy f36 5g': (24499, 8, 128, 'Black', 'MOBHMWFXHYJFFFWG'),
    'samsung|galaxy f06 5g': (15999, 6, 128, 'Lit Violet', 'MOBHMGHHQMGZKM5S'),
    'samsung|galaxy a56 5g': (38478, 8, 256, 'Light Violet', 'MOBHQBEMYH3JXSCX'),
    'samsung|galaxy a37 5g': (45999, 8, 128, 'Awesome Charcoal', 'MOBHHENSZADTY7KP'),
    'samsung|galaxy a36 5g': (29999, 8, 128, 'Awesome Lavender', 'MOBHRGKEMKNPSZ8N'),
    'samsung|galaxy a27 5g': (39999, 8, 128, 'Light Green', 'MOBHZB64RAJSFCSY'),
    'samsung|galaxy a06 5g': (15195, 4, 64, 'Light Gray', 'MOBH9YKVEHBDSPCF'),
    'realme|p4s 5g': (32999, 8, 128, 'Titanium Gray', 'MOBHPBHATYTBGZXN'),
    'realme|p4r 5g': (20999, 4, 64, 'Lavender Glare', 'MOBHP2V8SRWKXMSF'),
    'realme|p4 lite 5g': (22999, 6, 128, 'Mosaic Green', 'MOBHN7A8YFWPC9ZV'),
    'realme|gt 7': (49999, 12, 512, 'Icesense Black', 'MOBHCZYZJ756E2YU'),
    'realme|16x 5g': (30999, 6, 128, 'Glory White', 'MOBHNVEDZQBZ4SNY'),
    'poco|x8 pro max': (48999, 12, 256, 'White', 'MOBHMGG5YF569YNY'),
    'poco|x8 power 5g': (39999, 8, 256, 'Black', 'MOBHQ6XZZQTFHDSX'),
    'poco|x8 5g': (35999, 8, 256, 'Black', 'MOBHQ6XZZZYYKNP7'),
    'poco|m8 power 5g': (27999, 8, 128, 'Black', 'MOBHPCYNSNYCGRDN'),
    'oppo|k14x 5g': (18999, 4, 64, 'Icy Blue', 'MOBHKZF3YEJNPZHZ'),
    'oppo|f33 pro 5g': (39999, 8, 128, 'Starry Blue', 'MOBHM48FZGDYY9D7'),
    'oneplus|nord 6': (56998, 12, 256, 'Fresh Mint', 'MOBHMBWWXW6KTQB8'),
    'oneplus|n6 lite': (16985, 4, 64, 'Midnight Hype', 'MOBHRHH6UVYFMRZM'),
    'oneplus|n6 5g': (23268, 4, 128, 'Fresh Mint', 'MOBHZVFJZJS8EE7G'),
    'apple|iphone 15': (69999, None, 128, 'Blue', 'MOBHQV9YZGYG64U7'),
    'apple|iphone 16 plus': (89900, None, 256, 'Pink', 'MOBH4DQFMHVMB3FH'),
    'apple|iphone 17': (114100, None, 512, 'White', 'MOBHQV9YZWZXBZFU'),
    'apple|iphone 17 pro': (150900, None, 512, 'Silver', 'MOBHFN6YWF7QVBBG'),
    'apple|iphone 17 pro max': (145900, None, 256, 'Cosmic Orange', 'MOBHFN6YQKMWVPXH'),
    'apple|iphone 18 pro': (164900, None, 256, 'Silver', 'MOBHR2GUZHXFZGRH'),
    'apple|iphone 18 pro max': (204900, None, 512, 'Glacier', 'MOBHQT5JZGAXG2TQ'),
    'cmf|phone 1': (17999, 8, 128, 'Blue', 'MOBHYBQT3GBZFYFG'),
    'google|pixel 10': (79999, 12, 256, 'Frost', 'MOBHEXHRXDGMF8XZ'),
    'google|pixel 10a': (55999, 8, 256, 'Obsidian', 'MOBHP6CEGN8H9WD6'),
    'google|pixel 11': (94999, 12, 512, 'Obsidian', 'MOBHPHNVZHMGDVFH'),
    'google|pixel 11 pro': (134999, 16, 512, 'Canyon', 'MOBHPHNVXEDYHHVF'),
    'infinix|hot 70 pro 5g': (24999, 6, 128, 'Mirage Green', 'MOBHPSCUZT8GSE2R'),
    'infinix|note 40 5g': (19999, 8, 256, 'Ttan Gold', 'MOBHFZREUNJ3ZBER'),
    'infinix|note 40x 5g': (15999, None, 256, 'Lime Green', 'MOBH34XGVBZFTQMU'),
    'infinix|smart 20 4g': (13499, None, 64, 'Sunlike Orange', 'MOBHNMEEHHA6JFGF'),
    'infinix|smart 8 128gb': (8999, None, 128, 'Rainbow Blue', 'MOBGWV5HTVRN2ERN'),
    'infinix|smart 8 hd': (6999, None, 64, 'Crystal Green', 'MOBHY9R9QYTYJZ92'),
    'iqoo|neo 10': (45999, 8, 256, 'AlpineWhite', 'MOBHN8BGXJ7TAW3T'),
    'iqoo|neo 9 pro': (40999, 12, 256, 'Conqueror Black', 'MOBGYQYZJ5GW6JAD'),
    'iqoo|z10x 5g': (26999, 6, 128, 'Ultramarine', 'MOBHBGRM8G8RCGR5'),
    'iqoo|z11 5g': (37948, 8, 128, 'Aurora Green', 'MOBHQHUWZYMTCPHJ'),
    'iqoo|z11 lite 5g': (16829, 4, 64, 'Solar Flame', 'MOBHRXY3KHERCRN7'),
    'lava|blaze duo 3': (24999, 6, 128, 'Moonlight Black', 'MOBHKSAQRVSJWSHT'),
    'lava|bold n2': (10849, 4, 64, 'Indus Black', 'MOBHR9MQ83TBNHYJ'),
    'lava|bold n2 5g': (15989, 4, 64, 'Billionaire Blue', 'MOBHZ8RGXVQSXUZF'),
    'lava|bold n2 lite': (9299, 3, 64, 'Nilgiri Blue', 'MOBHNSAGMSGG9AN2'),
    'lava|virat v1': (10499, 4, 64, 'Himalayan Silver', 'MOBHZ7KNHMYUSZBW'),
    'lava|virat v1 5g': (13499, 4, 64, 'Sonar Gold', 'MOBHZGPPZAGBEKG3'),
    'lava|virat v1 pro 5g': (14999, 6, 128, 'Sikkim Midnight', 'MOBHQDFAP3AAZUFG'),
    'motorola|edge 70 fusion': (41999, 12, 512, 'Pantone COUNTRY AIR', 'MOBHNSA6ZRCZPWZE'),
    'motorola|edge 70 max': (64999, 12, 256, 'PANTONE Ice Melt', 'MOBHMJQAYGYPFMWX'),
    'motorola|moto g34 5g': (11999, 4, 128, 'Ocean Green', 'MOBGUFK49KDBZUMC'),
    'motorola|moto g45 5g': (11999, 8, 128, 'Brilliant Green', 'MOBH3YKQQN3S9TQQ'),
    'motorola|signature': (74999, 12, 256, 'PANTONE Martini Olive', 'MOBHGVJYTCM8BZQF'),
    'nothing|phone 3': (89999, 16, 512, 'Black', 'MOBHCY4CQEDRTHGS'),
    'nothing|phone 3a': (24999, 8, 128, 'White', 'MOBH8G3PK4RZFYAA'),
    'nothing|phone 4a pro': (57999, 8, 256, 'Silver', 'MOBHZAWYKXE9XG7T'),
    'nothing|phone 4b': (34999, 8, 128, 'White', 'MOBHZMBDSF3JAFTF'),
    'oneplus|13': (68768, 16, 512, 'Black Eclipse', 'MOBHAXYUZ7QPYKCQ'),
    'oppo|a17': (8398, 4, 64, 'Lake Blue', 'MOBGMPHKWBPVCDW6'),
    'oppo|a38': (9999, 4, 128, 'Glowing Gold', 'MOBGT3SHRFF8JBAD'),
    'page|boltt-ace-5g': (14499, 6, 128, 'Midnight Black', 'MOBHPP59KHGRQGZK'),
    'page|mivi-one-5g': (14999, 4, 128, 'Green', 'MOBHR3ZPGHBTGAUG'),
    'page|moto-g37-power': (23999, 4, 128, 'PANTONE Capri', 'MOBHHVFYHG7QUTDZ'),
    'page|realme-14x-5g': (14999, 6, 128, 'Crystal Black', 'MOBH6YGY3S7ZQHHF'),
    'page|redmi-a7-pro-5g': (14750, 4, 64, 'Sunset Orange', 'MOBHMJZYNVJ7T2GB'),
    'poco|c85 5g': (16320, 4, 128, 'Power Black', 'MOBHMGG5DNYPWU9Q'),
    'poco|m7 5g': (12499, 6, 128, 'Satin Black', 'MOBH9HFJYHYGC9DB'),
    'poco|m7 pro': (14999, 6, 128, 'Lunar Dust', 'MOBH7443YUP5EJXZ'),
    'poco|x6 neo 5g': (13990, 8, 128, 'Horizon Blue', 'MOBH92ADTYRMYYDK'),
    'poco|x7 pro 5g': (25999, 12, 256, 'Obsidian Black', 'MOBH7YZ9ZUFGFH9N'),
    'realme|gt 6': (32999, 16, 512, 'Fluid Silver', 'MOBHFGUHE2P2VDMM'),
    'realme|gt 7 pro': (69999, 12, 256, 'Grey', 'MOBH6YFWFBYCGASF'),
    'realme|p1 5g': (13999, 6, 128, 'Feather Blue', 'MOBH4GSKATGPQSAU'),
    'redmi|a3': (7749, 4, 128, 'Lake Blue', 'MOBGZF9PUUFNFFFT'),
    'redmi|a3x': (8995, 4, 128, 'Starry White', 'MOBH22XZ9EXWYTKQ'),
    'redmi|note 14 5g': (28000, 8, 256, 'Crimson Art', 'MOBHJH4KYVWVMDKZ'),
    'samsung|galaxy a16 5g': (13047, 6, 128, 'Light Green', 'MOBH92AD5DJ3RM6B'),
    'samsung|galaxy a55 5g': (31999, 12, 256, 'Awesome Navy', 'MOBGYT2HY8JZCSPW'),
    'samsung|galaxy f05': (6499, 4, 64, 'Twilight Blue', 'MOBH4GTXZ9ZRQ3SU'),
    'samsung|galaxy f16 5g': (15999, 4, 128, 'Bling Black', 'MOBH9ASGZWYBDPUD'),
    'samsung|galaxy m04': (10399, 4, 128, 'Dark Blue', 'MOBGMB5DNAGA9FTR'),
    'samsung|galaxy m14 4g': (7125, 4, 64, 'Arctic Blue', 'MOBGYYZJ8ZUBWGJH'),
    'realme|c61 6gb ram': (7249, 4, 64, 'Marble Black', 'MOBHFRKRAHPWY9JA'),
    'realme|narzo 80 lite 4g see': (12870, 4, 64, 'Beach Gold', 'MOBHEGXGZDHGFH2P'),
    'realme|p3 ultra': (28999, 8, 256, 'Neptune Blue', 'MOBHAYKEBGFUXNQV'),
    'redmi|15c 5g': (17100, 4, 128, 'Dusk Purple', 'MOBHGGZ2SC2RPWAZ'),
    'redmi|redmi 15a 5g': (18499, 4, 64, 'Awesome Blue', 'MOBHPDZDKGGUSPZH'),
    'redmi|redmi a7': (14999, 3, 64, 'Sky Blue', 'MOBHN3M5ZNWMM7Q8'),
    'samsung|galaxy a07 5g': (17499, 4, 128, 'Light Green', 'MOBHJXB2U5ZJMWZZ'),
    'samsung|galaxy f22': (14999, 4, 64, 'Denim Black', 'MOBG43UGC3PYCBZF'),
    'samsung|galaxy m47 5g': (27124, 6, 128, 'Blaze Blue', 'MOBHZWBVT3NUCCPP'),
    'samsung|galaxy m36 5g mobile velvet': (25591, 8, 128, 'Serene Green', 'MOBHEYY2FM76JHHA'),
    'samsung|galaxy s24 5g': (55999, 8, 256, 'Onyx Black', 'MOBHDVFKVGGGHBDX'),
    'samsung|galaxy s24 plus': (59999, 12, 256, 'Onyx Black', 'MOBGX2F3HVJYNHUV'),
    'samsung|galaxy s24 ultra': (119999, 12, 256, 'Titanium Black', 'MOBGX2F3QGZYYZAK'),
    'samsung|galaxy s25': (57999, 12, 128, 'Silver Shadow', 'MOBHQDMKYG8JCE4R'),
    'samsung|galaxy s25 edge': (89999, 12, 256, 'Titanium Jetblack', 'MOBHBXJHFGGJFW5C'),
    'samsung|galaxy s25 plus': (68499, 12, 256, 'Silver Shadow', 'MOBH8K8UJTZZN7WZ'),
    'samsung|galaxy s25 ultra': (88789, 12, 256, 'Titanium Silverblue', 'MOBH8K8U5FWQWD6G'),
    'samsung|galaxy s26': (87999, 12, 256, 'Cobalt Violet', 'MOBHHY6NMMNMTZWM'),
    'samsung|galaxy s26 fe': (79999, 8, 256, 'Pistachio', 'MOBHQK9BTAPAY2ET'),
    'samsung|galaxy s26 ultra': (129999, 12, 256, 'Cobalt Violet', 'MOBHKGAPUXRHVXHZ'),
    'samsung|galaxy z fold 8': (179999, 12, 256, 'Cream', 'MOBHQCHFQNXCWRM6'),
    'tecno|camon 50 ultra': (49133, 8, 256, 'Misty Purple', 'MOBHQCD9FG6GRGFF'),
    'vivo|s2 5g': (42999, 8, 128, 'Silk White', 'MOBHPGG9YF8Q3ZF3'),
    'vivo|x fold6': (219999, 12, 512, 'Nebula Teal', 'MOBHRAZJ2XGRKVYF'),
    'vivo|y31 5g': (26999, 4, 128, 'Diamond Green', 'MOBHFMUHJDKZMEGE'),
    'xiaomi redmi|redmi 17 5g': (24999, 6, 128, 'Absolute Black', 'MOBHR3Y8ZGDKKBQZ'),
    'xiaomi redmi|redmi note 17 5g': (26800, 6, 128, 'Dark Night', 'MOBHQ8VUYJKJTRNV'),
    'xiaomi redmi|redmi turbo 5': (44989, 8, 256, 'Nitro Blue', 'MOBHZHQEGZJFKXRX'),
    'xiaomi|14 civi': (54999, 8, 256, 'Matcha Green', 'MOBHFGU7DP9WMCHS'),
    'xiaomi|17 ultra': (127978, 16, 512, 'Black', 'MOBHNYF3FHWFZW9U'),
    'apple|iphone 15 plus 256gb': (69900, None, 128, 'Black', 'MOBGTAGPNRQA7CS3'),
    'apple|iphone 16 pro max': (134900, None, 256, 'Black Titanium', 'MOBH4DQFNXH8SZ9D'),
    'apple|iphone 16e 256gb': (69900, None, 256, 'Black', 'MOBH9JVHVW84WHJB'),
    'apple|iphone 17e 512gb': (79900, None, 256, 'Black', 'MOBHQV9YJXJ4BGD3'),
    'page|infinix-note-50x-5g': (14999, 6, 128, 'Sea Breeze Green', 'MOBHAYMDEZH8RUM8'),
    'infinix|note 60 pro 5g': (35999, 8, 128, 'Solar Orange', 'MOBHHVE2RRGGD6H5'),
    'iqoo|15': (94990, 16, 512, 'Legend', 'MOBHGFAZNFZNF9XA'),
    'iqoo|15r': (59644, 8, 256, 'Triumph Silver', 'MOBHHY4ADUVBCEEY'),
    'iqoo|z10r': (34990, 8, 128, 'Aquamarine', 'MOBHEHZHBJRZYH5A'),
    'oneplus|15r 16gb 512gb': (64899, 12, 256, 'Mint Breeze', 'MOBHGUTYS9R3NQRT'),
    'oneplus|n6x 5g': (18427, 4, 64, 'Ice Blue', 'MOBHPTHNMYMBZBGD'),
    'oneplus|nord ce 6 5g': (37950, 8, 128, 'Lunar Pearl', 'MOBHN82GBZSGMDE4'),
    'oneplus|nord ce 6 lite 5g': (27796, 6, 128, 'Vivid Mint', 'MOBHN8CVXZNTVTKZ'),
    'oppo|f31': (34999, 8, 128, 'Cloud Green', 'MOBHFKPTY5YHJ2UV'),
    'oppo|f31 pro plus': (32999, 8, 256, 'Gemstone Blue', 'MOBHFKPUGY2K9VH5'),
    'oppo|find x9 5g': (79999, 12, 256, 'Titanium Gray', 'MOBHKZVXT93DXHMP'),
    'oppo|k13 5g': (21999, 8, 128, 'Icy Purple', 'MOBHB392H7TZ4ZKJ'),
    'oppo|reno 11 pro': (44999, 12, 256, 'Rock Grey', 'MOBGWU4CKWXGZFWC'),
    'page|iqoo-z10-lite-5g': (16710, 4, 64, 'Titanium Blue', 'MOBHJZJAT8ZUFYAG'),
    'page|oppo-find-x9-ultra': (169999, 12, 512, 'Tundra Umber', 'MOBHN7ZWPSTMNWUR'),
    'page|poco-x8-pro': (39999, 8, 256, 'Black', 'MOBHMGG5WYZAECZY'),
    'page|redmi-note-17-pro-5g': (35999, 8, 128, 'Purple Vibe', 'MOBHRBYZRHJKRGSF'),
    'page|redmi-note-17-pro-max-5g': (49890, 8, 256, 'Green', 'MOBHRGH8VTHCAKZ9'),
    'page|vivo-v80-fe': (52999, 8, 128, 'Canyon Red', 'MOBHTPMYRHZGNX5B'),
    'poco|f7': (35999, 12, 256, 'Cyber Silver Edition', 'MOBHCY2UKRWAA6TH'),
    'realme|13 pro plus': (36999, 8, 256, 'Monet Purple', 'MOBH3WFFYYCHVDTG'),
}

# Listings that were sold out when seen. Their last listed amount is history, never a price to buy at.
SOLD_OUT_ON = "2026-12-25"
SOLD_OUT = {
    'redmi|redmi note 15 5g': (22903, 8, 256, 'Mist Purple', 'MOBHJHPUYNVYZDZX'),
    'oppo|a5x': (9999, 4, 128, 'Laser White', 'MOBHEQNGPNBKGGQD'),
    'oppo|a3x 128gb': (8901, 4, 128, 'Nebula Red', 'MOBH5XVQYXQNPZZ9'),
    'lava|yuva 5g 128gb': (8699, 4, 128, 'Mystic Green', 'MOBHFHEZBRZQV34H'),
    'redmi|15 5g': (15590, 8, 256, 'Sandy Purple', 'MOBHFH95JHYG8ZPN'),
    'infinix|hot 11': (9999, 4, 64, 'Silver Wave', 'MOBG6TKYQMHCSWDF'),
    'infinix|hot 30i': (8399, 4, 64, 'Diamond White', 'MOBGNPK4PTXGANTP'),
    'infinix|hot 50 5g': (9999, 4, 128, 'Sleek Black', 'MOBH45GFYZV4QKF7'),
    'oneplus|nord ce4': (19199, 8, 128, 'Dark Chrome', 'MOBGZNH6QUUVZGZN'),
    'redmi|note 13 pro 5g': (19999, 8, 256, 'Scarlet Red', 'MOBH8BW3HTZMERGS'),
    'motorola|edge 60 fusion': (25999, 8, 256, 'PANTONE Zephyr', 'MOBH9ARFURQ8U2ZF'),
    'redmi|note 13 5g': (17980, 12, 256, 'Arctic White', 'MOBGXYWWRS3CPZVD'),
    'iqoo|z9 5g': (19080, 8, 256, 'Brushed Green', 'MOBGZYZRNM766B5F'),
    'samsung|galaxy a35 5g': (20999, 8, 256, 'Awesome Iceblue', 'MOBGYT2HYAAHS3ZR'),
    'oneplus|12': (64990, 16, 512, 'Glacial White', 'MOBHFZFYHN8JHZ6E'),
    'oneplus|12r': (39000, 8, 128, 'Sunset Dune', 'MOBH3YC4XYK95JYZ'),
    'iqoo|z9x 5g': (11999, 6, 128, 'Tornado Green', 'MOBHF76GH8XPQB3X'),
    'page|ai-plus-nova-2-5g': (14999, 6, 128, 'Blue', 'MOBHKHPYRKWUQAA2'),
    'redmi|13 5g': (13995, 8, 128, 'Black Diamond', 'MOBH45GGMG8SJY2B'),
    'oppo|a5 5g': (17999, 8, 128, 'Aurora Green', 'MOBHDYAYHR9FYADN'),
    'poco|f6 5g': (29999, 8, 256, 'Black', 'MOBHYUZGXYPPP4YQ'),
    'oppo|k13 turbo 5g': (25999, 8, 128, 'White Knight', 'MOBHEP9WZVESSHVP'),
    'oneplus|nord 5': (30000, 8, 256, 'Phantom Grey', 'MOBHDWVPQXZJEH69'),
    'apple|iphone 11': (43900, None, 64, 'Green', 'MOBFWQ6BHPMG29QM'),
    'apple|iphone se 2022 iphone se 3': (52600, None, 128, 'Midnight', 'MOBGC9K3PXUFPSJG'),
    'infinix|gt 30 pro': (31999, 8, 256, 'Dark Flare', 'MOBHC645WDP8VHJX'),
    'motorola|edge 50 pro': (32999, 12, 256, 'Black', 'MOBHDFKQJZQN2GZ9'),
    'motorola|moto g86 power': (17999, 8, 128, 'Pantone Cosmic Sky', 'MOBHC7FHZRZWZMSE'),
    'oneplus|13r': (37628, 12, 256, 'Astral Trail', 'MOBH8EVKZHTE7A32'),
    'oneplus|15': (72499, 12, 256, 'Ultra Violet', 'MOBHHNYZFMWZTHFS'),
    'oneplus|nord 4': (24999, 8, 128, 'Oasis Green', 'MOBH4QTPDMFY6E6G'),
    'oppo|k12x': (16999, 6, 128, 'Breeze Blue', 'MOBH2Q4PN6FWZCGV'),
    'realme|12 pro plus': (21999, 8, 128, 'Submarine Blue', 'MOBGWH8SR7MRR68W'),
    'realme|p4 pro': (28999, 8, 128, 'Birch Wood', 'MOBHERXKZCGAA4QC'),
    'redmi|a5': (7812, 3, 64, 'Jaisalmer Gold', 'MOBHB2HGH5DCFNWZ'),
    'redmi|note 13 pro plus 5g': (20384, 8, 256, 'Fusion Black', 'MOBGZF9PYJW9ZVFC'),
    'samsung|galaxy a17 5g': (19499, 6, 128, 'Gray', 'MOBHGVECQ9QKK8DG'),
    'tecno|pova curve 5g': (15999, 6, 128, 'Magic Silver', 'MOBHBYG3VVJCBXGP'),
    'vivo|v40 pro': (49991, 8, 256, 'Ganges Blue', 'MOBH33ZXUGH8SA84'),
}

# Seen sold out on a later day than SOLD_OUT_ON.
SOLD_OUT_LATER = dict.fromkeys((
    'oppo|a5x',
    'oppo|a3x 128gb',
    'lava|yuva 5g 128gb',
    'redmi|15 5g',
    'infinix|hot 11', 'infinix|hot 30i', 'infinix|hot 50 5g', 'oneplus|nord ce4', 'redmi|note 13 pro 5g',
    'motorola|edge 60 fusion', 'redmi|note 13 5g', 'iqoo|z9 5g', 'samsung|galaxy a35 5g', 'oneplus|12', 'oneplus|12r',
    'iqoo|z9x 5g', 'page|ai-plus-nova-2-5g', 'redmi|13 5g', 'oppo|a5 5g', 'poco|f6 5g',
    'oppo|k13 turbo 5g', 'oneplus|nord 5',
), "2026-12-28")
# Selected variants explicitly out of stock on the exact 2 Jan listings.
SOLD_OUT_LATER |= dict.fromkeys((
    "redmi|redmi note 15 5g", "oppo|k13 turbo 5g",
    "motorola|moto g86 power", "realme|p4 pro",
), "2027-01-02")


# Other sizes and colours opened on 28 Dec 2026: exact Flipkart PID -> price INR. None means sold out.
PID_RECHECKED_ON = "2026-12-28"
PID_RECHECKS = {
    "MOBHHENSAGYPYZVU": 49999,  # Galaxy A37 5G 8/256 Awesome Charcoal
    "MOBHZFFHZSHM39S2": 66999,  # vivo V70 Elite 8/256 Authentic Black 2026
    "MOBH9GQKTSEJGNCA": 15990,  # Galaxy A06 5G 4/64 Black
    "MOBH9RNG5SA9ADHS": 34188,  # Galaxy A56 5G 8/128 Awesome Olive
    "MOBHNSAGKCHVH7ST": 9299,  # Lava Bold N2 Lite 3/64 Kolar Gold
    "MOBHMWFXJ66FCDW5": None,  # Galaxy F36 5G 6/128 Red
}


def recheck_of(pid):
    """(price or None when sold out, day) for a listing opened again, else None."""
    if pid in PID_RECHECKS:
        return PID_RECHECKS[pid], PID_RECHECKED_ON
    for key, row in (CATALOGUE_CHECKS | CHECKS).items():
        if row[-1] == pid:
            return row[0], checked_on(key)
    for key, row in SOLD_OUT.items():
        if row[-1] == pid:
            return None, sold_out_on(key)
    return None


def sold_out_on(key):
    return SOLD_OUT_LATER.get(key, SOLD_OUT_ON)


def get(key):
    return CHECKS.get(key)

def display_day(value):
    day = date.fromisoformat(value)
    return f"{day.day} {day:%b %Y}"


def listing_price(key, *, catalogue=False):
    row = get(key) or (CATALOGUE_CHECKS.get(key) if catalogue else None)
    if not row:
        return ""
    price, ram, storage, colour, pid = row
    pre, end = divmod(price, 1000)
    higher, thousands = divmod(pre, 100)
    rupees = (f"{higher},{thousands:02},{end:03}" if higher else
              f"{pre},{end:03}" if pre else str(end))
    memory = f"{ram} GB RAM / {storage} GB" if ram is not None else f"{storage} GB storage"
    return (f'<p class="repo-price" data-cw-dated-phone-price="{escape(key, quote=True)}">'
            f'<strong>₹{rupees}</strong> · {memory} · {escape(colour)} · '
            f'<a rel="nofollow noopener noreferrer" href="https://www.flipkart.com/-/p/-?pid={pid}">Flipkart listing</a> · '
            f'<time datetime="{checked_on(key)}">{display_day(checked_on(key))}</time> · '
            'Recorded price only. Confirm stock, delivery PIN and final total on Flipkart.</p>')


def sold_line(key):
    """The last listed amount of a sold-out phone, never offered as a price to buy at."""
    price, ram, storage, colour, pid = SOLD_OUT[key]
    from python.product_launch_prices import inr
    memory = f"{ram} GB RAM / {storage} GB" if ram is not None else f"{storage} GB storage"
    return (f'<p class="repo-gone">Sold out: last listed at <strong>{inr(price)}</strong> · {memory} · {escape(colour)} · '
            f'<a rel="nofollow noopener noreferrer" href="https://www.flipkart.com/-/p/-?pid={pid}">Flipkart listing</a> · '
            f'<time datetime="{sold_out_on(key)}">{display_day(sold_out_on(key))}</time></p>')

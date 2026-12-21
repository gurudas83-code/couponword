"""Dated first-party India listings. Not checkout quotes or live stock."""
from html import escape

CHECKED = "2026-12-21"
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
}

# Listings that are published on the exact catalogue card only.
CATALOGUE_CHECKS = {
    'realme|c83 5g': (24999, 4, 128, 'Sprouting Green · charger in box', 'MOBHZW33NMZZRBKG'),
    'motorola|signature 27': (134999, 12, 256, 'PANTONE Capulet Olive', 'MOBHTFFHAK7DAATQ'),
    'vivo|y11 5g': (22499, 4, 128, 'Mystic Blue', 'MOBHZF4T4JRVTHY4'),
    'vivo|y21 5g': (22999, 8, 128, 'Mystic Blue', 'MOBHZF4TY2HHRZNT'),
    'vivo|x300 ultra': (159999, 16, 512, 'Eclipse Black', 'MOBHMKZ8SQQXZSR3'),
    'vivo|v70 elite': (66999, 8, 256, 'Passion Red 2026', 'MOBHZFFHG4XGQQJF'),
    'vivo|t5x 5g': (34999, 8, 256, 'Cosmic Green', 'MOBHQC8ZYMX7HHC8'),
    'vivo|t5 pro 5g': (36999, 6, 128, 'Glacier Blue', 'MOBHR8KHZE5GBZYN'),
    'vivo|t5 5g': (49999, 12, 256, 'Royal Bronze', 'MOBHQC8DXH3M8M9G'),
    'tecno|spark 50 5g': (25221, 4, 128, 'Gold', 'MOBHSQ5WGFFRZN8H'),
    'tecno|pova 8 pro 5g': (49999, 8, 256, 'Arc White', 'MOBHQFDZTHKKVGKG'),
    'tecno|pova 8 5g': (29999, 6, 128, '16 Bit White', 'MOBHNR66ZZRFCWSY'),
    'samsung|galaxy m17e 5g': (16999, 4, 128, 'Blitz Blue', 'MOBHHTAUEZHBNGAQ'),
    'samsung|galaxy m17 5g': (25482, 8, 128, 'Moonlight Silver', 'MOBHGU9DZKPV3UDT'),
    'samsung|galaxy m06 5g': (14935, 4, 64, 'Blazing Black', 'MOBHDEYCZHZJWCNH'),
    'samsung|galaxy f70e 5g': (17999, 4, 128, 'Limelight Green', 'MOBHQGZQZ7SXPAGZ'),
    'samsung|galaxy f70 pro 5g': (41999, 8, 128, 'Alpha Black', 'MOBHZ8YSUXXHYGBR'),
    'samsung|galaxy f36 5g': (23998, 6, 128, 'Black', 'MOBHMWFXYYAJFTZJ'),
    'samsung|galaxy f06 5g': (15999, 6, 128, 'Lit Violet', 'MOBHMGHHQMGZKM5S'),
    'samsung|galaxy a56 5g': (37985, 8, 256, 'Light Violet', 'MOBHQBEMYH3JXSCX'),
    'samsung|galaxy a37 5g': (45999, 8, 128, 'Awesome Charcoal', 'MOBHHENSZADTY7KP'),
    'samsung|galaxy a36 5g': (29999, 8, 128, 'Awesome Lavender', 'MOBHRGKEMKNPSZ8N'),
    'samsung|galaxy a27 5g': (39999, 8, 128, 'Light Green', 'MOBHZB64RAJSFCSY'),
    'samsung|galaxy a06 5g': (9999, 4, 128, 'Light Gray', 'MOBH9YKVTKYHQGHG'),
    'redmi|redmi note 15 5g': (22903, 8, 256, 'Mist Purple', 'MOBHJHPUYNVYZDZX'),
    'redmi|note 13 5g': (17980, 12, 256, 'Arctic White', 'MOBGXYWWRS3CPZVD'),
    'realme|p4s 5g': (32999, 8, 128, 'Titanium Gray', 'MOBHPBHATYTBGZXN'),
    'realme|p4r 5g': (20999, 4, 64, 'Lavender Glare', 'MOBHP2V8SRWKXMSF'),
    'realme|p4 lite 5g': (21999, 6, 128, 'Mosaic Green', 'MOBHN7A8YFWPC9ZV'),
    'realme|gt 7': (49999, 12, 512, 'Icesense Black', 'MOBHCZYZJ756E2YU'),
    'realme|16x 5g': (30999, 6, 128, 'Glory White', 'MOBHNVEDZQBZ4SNY'),
    'poco|x8 pro max': (51999, 12, 256, 'White', 'MOBHMGG5YF569YNY'),
    'poco|x8 power 5g': (39999, 8, 256, 'Black', 'MOBHQ6XZZQTFHDSX'),
    'poco|x8 5g': (35999, 8, 256, 'Black', 'MOBHQ6XZZZYYKNP7'),
    'poco|m8 power 5g': (27999, 8, 128, 'Black', 'MOBHPCYNSNYCGRDN'),
    'oppo|k14x 5g': (18999, 4, 64, 'Icy Blue', 'MOBHKZF3YEJNPZHZ'),
    'oppo|f33 pro 5g': (39999, 8, 128, 'Starry Blue', 'MOBHM48FZGDYY9D7'),
    'oppo|a5 5g': (17999, 8, 128, 'Aurora Green', 'MOBHDYAYHR9FYADN'),
    'oneplus|nord ce4': (19991, 8, 128, 'Dark Chrome', 'MOBGZNH6QUUVZGZN'),
    'oneplus|nord 6': (56998, 12, 256, 'Fresh Mint', 'MOBHMBWWXW6KTQB8'),
    'oneplus|n6 lite': (17330, 4, 64, 'Midnight Hype', 'MOBHRHH6UVYFMRZM'),
    'oneplus|n6 5g': (23450, 4, 128, 'Fresh Mint', 'MOBHZVFJZJS8EE7G'),
}

def get(key):
    return CHECKS.get(key)

def listing_price(key, *, catalogue=False):
    row = get(key) or (CATALOGUE_CHECKS.get(key) if catalogue else None)
    if not row:
        return ""
    price, ram, storage, colour, pid = row
    pre, end = divmod(price, 1000)
    higher, thousands = divmod(pre, 100)
    rupees = (f"{higher},{thousands:02},{end:03}" if higher else
              f"{pre},{end:03}" if pre else str(end))
    return (f'<p class="repo-price" data-cw-dated-phone-price="{escape(key, quote=True)}">'
            f'<strong>₹{rupees}</strong> · {ram} GB RAM / {storage} GB · {escape(colour)} · '
            f'<a rel="nofollow noopener noreferrer" href="https://www.flipkart.com/-/p/-?pid={pid}">Flipkart listing</a> · '
            f'<time datetime="{CHECKED}">21 Dec 2026</time> · '
            'Recorded price only. Confirm stock, delivery PIN and final total on Flipkart.</p>')

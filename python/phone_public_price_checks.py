"""Dated first-party India listings. Not checkout quotes or live stock."""
from html import escape

CHECKED = "2026-12-20"
# Model -> (price INR, RAM GB, storage GB, colour, exact Flipkart PID).
CHECKS = {
    "realme|16 5g": (41999, 8, 128, "Air White", "MOBHHM6T2WKRGYRP"),
    "realme|16t 5g": (33999, 8, 128, "Starlight Black", "MOBHN4XWWCX2WRHG"),
    "oppo|reno16 5g": (79999, 12, 256, "Stellar Purple", "MOBHZMBR6KNRJYZV"),
    "oppo|reno16c 5g": (62999, 12, 256, "Stellar Purple", "MOBHZMBR6AGMEDDZ"),
    "vivo|v70 fe": (44999, 8, 128, "Monsoon Blue", "MOBHZFFH8ZT8QZCR"),
    "oppo|find x10": (169999, 12, 512, "Glacier Blue", "MOBHS77JUMPTUX7P"),
    "oppo|find x10 pro max": (199999, 12, 512, "Titanium Grey", "MOBHS77JU7ZRZNVC"),
    "oppo|f35 5g": (42999, 8, 128, "Wave Blue", "MOBHRHZHXUBVTAPU"),
    "oppo|f35 pro 5g": (54999, 8, 256, "Twilight Brown", "MOBHRHZHDUUEHGGS"),
}

def get(key):
    return CHECKS.get(key)

def listing_price(key):
    row = get(key)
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
            f'<time datetime="{CHECKED}">20 Dec 2026</time> · '
            'Recorded price only. Confirm stock, delivery PIN and final total on Flipkart.</p>')

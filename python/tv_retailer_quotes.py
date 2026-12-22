"""Verified exact model retail listing links and public Flipkart observations."""
from datetime import date
from functools import lru_cache
import json
from pathlib import Path
import re

_DATA = Path(__file__).resolve().parents[1] / 'data' / 'tv_retailer_quote_checks.json'


@lru_cache(maxsize=1)
def _load():
    return json.loads(_DATA.read_text(encoding='utf-8'))


def retailer_quotes(row):
    """Key is exact India code AND catalogue size; never return Amazon price."""
    record = _load()['models'].get(row.get('code'), {})
    if record.get('size') != row.get('size'):
        return {}
    checked_on = record.get('checked_on', _load()['checked_on'])
    try:
        date.fromisoformat(checked_on)
    except (TypeError, ValueError):
        return {}
    result = {}
    asin = record.get('amazon_asin', '')
    if re.fullmatch(r'[A-Z0-9]{10}', asin):
        result['amazon'] = 'https://www.amazon.in/dp/' + asin + '?tag=guru07cc-21'
    flipkart = record.get('flipkart', {})
    slug = flipkart.get('slug', '')
    if re.fullmatch(r'itm[a-f0-9]+', flipkart.get('id', '')) and re.fullmatch(r'[a-z0-9-]+', slug):
        result['flipkart'] = f"https://www.flipkart.com/{slug}/p/{flipkart['id']}"
        result["flipkart_compact"] = "https://www.flipkart.com/product/p/" + flipkart["id"]
        pid = flipkart.get('product_pid', '')
        if re.fullmatch(r'TVS[A-Z0-9]{13}', pid):
            result['flipkart'] += '?pid=' + pid
            result['flipkart_compact'] += '?pid=' + pid
        amount = flipkart.get('price')
        if type(amount) is int and amount > 0:
            result['flipkart_price'] = amount
            result['date'] = checked_on
            result['pin'] = record.get('pin')
            result['available_at_check'] = record.get('available_at_check')
    return result

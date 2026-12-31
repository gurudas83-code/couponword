import unittest

from python.tv_50_live_page import load_50_rows
from python.tv_picker import detail_page, shopping_block
from python.tv_retailer_quotes import retailer_quotes


class TVRetailerQuotes(unittest.TestCase):
    def test_exact_size_and_store_contract(self):
        row = next(r for r in load_50_rows() if r['code'] == 'K-55XR35M2')
        sale = retailer_quotes(row)
        self.assertEqual(sale['flipkart_price'], 78791)
        self.assertEqual(sale['date'], '2026-12-24')
        self.assertIsNone(sale['pin'])  # seen on the public page, no PIN
        self.assertIn('B0GY3TMJCT?tag=guru07cc-21', sale['amazon'])
        self.assertEqual(retailer_quotes(dict(row, size=65)), {})
        self.assertEqual(retailer_quotes(dict(row, code='K-55XR35M2-US')), {})

    def test_cards_do_not_publish_an_amazon_price(self):
        rows = load_50_rows()
        for row in rows:
            ev = retailer_quotes(row)
            self.assertNotIn('amazon_price', ev)
            for lang in ('en', 'hi'):
                block = shopping_block(row, lang)
                if ev.get('flipkart_price') and row['code'] != 'K-55XR35M2':
                    self.assertIn('tv-retail-observation', block)
                    self.assertIn(ev['date'], block)
                    self.assertIn(ev['flipkart'], block)

    def test_sony_pilot_keeps_both_languages(self):
        rows = load_50_rows()
        row = next(r for r in rows if r['code'] == 'K-55XR35M2')
        for lang in ('en', 'hi'):
            page = detail_page(row, rows, shopping_block(row, lang), lang)
            self.assertIn(f'id="{lang}-installed"', page)
            self.assertIn(f'href="#{lang}-installed"', page)
            self.assertIn('₹78,791', page)
            self.assertIn('₹78,990', page)  # Preserve the separately dated 19 December comparison.
            self.assertNotIn('₹86,900', page)
            self.assertIn('noindex,follow' if lang == 'en' else 'content="index,follow"', page)

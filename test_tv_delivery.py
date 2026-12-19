import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from python.tv_50_live_page import load_50_rows
from python.tv_picker import publish_details
from python.tv_earbuds_workbook_pages import load_catalogue, publish_tv_redirects


class TVDelivery(unittest.TestCase):
    def test_model_specific_placement(self):
        rows = [r for r in load_50_rows() if r.get('code') in {'KD-32W835', 'L75MC-IN'}
                or r.get('route') in {'/tvs/india-20/tv21/', '/tvs/india-20/tv22/'}]
        with TemporaryDirectory() as temp:
            root = Path(temp)
            for sku in ('tv21', 'tv22'):
                target = root / f'tvs/india-20/{sku}/index.html'
                target.parent.mkdir(parents=True)
                target.write_text('<main><h1>Luxone</h1></main>')
            for lang, prefix in (('en', ''), ('hi', 'hi/')):
                publish_details(root, rows, lang)
                sony = (root / f'{prefix}tvs/sony-kd-32w835/index.html').read_text()
                self.assertIn('80.1', sony)
                self.assertIn('53.3', sony)
                self.assertEqual(sony.count('id="tv-car-pickup"'), 1)
                self.assertLess(sony.index('id="tv-car-pickup"'), sony.index('class="spec-table"'))
                xiaomi = (root / f'{prefix}tvs/xiaomi-l75mc-in/index.html').read_text()
                self.assertEqual(xiaomi.count('id="tv-delivery-slot"'), 1)
                self.assertIn('32.1', xiaomi)
                self.assertNotIn('tv-car-pickup', xiaomi)
            records = [r for r in load_catalogue()['records'] if r.get('id') in {'TV21','TV22'}]
            publish_tv_redirects(root, records)
            large = (root / 'tvs/india-20/tv22/index.html').read_text()
            self.assertIn('packed weight are not verified', large)
            self.assertEqual(large.count('id="tv-delivery-route"'), 1)
            self.assertNotIn('tv-car-pickup', large)
            self.assertNotIn('tv-delivery-route', (root / 'tvs/india-20/tv21/index.html').read_text())

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from python.product_launch_prices import inr, load_prices, publish_launch_prices


class LaunchPrices(unittest.TestCase):
    def test_india_format(self):
        self.assertEqual(inr(246990), "₹2,46,990")

    def test_exact_identity_and_separation(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            def make(route, value):
                dest = root / route / "index.html"
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(value, encoding="utf-8")
                return dest
            exact = make("tvs/sony-k-55xr35m2", '<h1>Sony</h1><p>Flipkart ₹78,990</p>')
            hindi = make("hi/tvs/sony-k-55xr35m2", '<h1>Sony</h1>')
            nearby = make("tvs/sony-k-65xr35m2", '<h1>Sony 65</h1>')
            hub = make("tvs", '<h3><a href="/tvs/sony-k-55xr35m2/">Sony</a></h3><h3><a href="/tvs/sony-k-65xr35m2/">Sony 65</a></h3>')
            self.assertEqual(publish_launch_prices(root), 3)
            self.assertIn("₹99,990", exact.read_text())
            self.assertIn("Flipkart ₹78,990", exact.read_text())
            self.assertIn("भारत की लॉन्च कीमत", hindi.read_text())
            self.assertNotIn("launch price", nearby.read_text())
            self.assertEqual(hub.read_text().count('class="cw-launch-price"'), 1)
            self.assertEqual(publish_launch_prices(root), 0)

    def test_supported_categories_seeded(self):
        routes = [r for row in load_prices() for r in row['routes']]
        self.assertTrue(all(any(r.startswith('/' + x + '/') for r in routes)
                            for x in ("phones","tvs","accessories")))

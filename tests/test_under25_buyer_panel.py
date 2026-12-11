import unittest
from python.publication_policy import budget_guide
from python.curated_answer_guides import ITEMS, REVIEWED

class TestUnder25BuyerPanel(unittest.TestCase):
    def test_exact_dated_bilingual_guide(self):
        for hi, path in ((False, "/phones/under-25000/"), (True, "/hi/phones/under-25000/")):
            route, page = budget_guide(None, hi)
            self.assertEqual(path, route)
            self.assertIn('href="https://coupon-world.in' + path + '"', page)
            self.assertIn('name="robots" content="index,follow"', page)
            self.assertIn('data-budget="25000"', page)
            self.assertIn('data-locale="' + ('hi-IN' if hi else 'en-IN') + '"', page)
            self.assertEqual(page.count('<tr id="u25-'), 4)
            self.assertEqual(page.count('<time datetime="' + REVIEWED + '"'), 4)
            for key in ('p3', 'p3pro', 'poco', 'nothing'):
                self.assertIn(ITEMS[key]['url'], page)
                self.assertIn(f'₹{ITEMS[key]["price"]:,}', page)
            self.assertIn('₹27,999', page)
            self.assertNotIn('<option value="27999">', page)
            self.assertIn('id="u25-check"', page)
            self.assertIn('href="#u25-check"', page)
            self.assertNotIn('utm_source=chatgpt', page)

if __name__ == '__main__':
    unittest.main()

import re
import unittest
from urllib.parse import urlsplit

from python.budget_answers_front import insert_first_answer
from python.under_15000_buyer_panel import ROWS, card_spec_summary, render

class Under15000BuyerPanel(unittest.TestCase):
    def test_distinct_exact_variants_have_dated_direct_listings(self):
        self.assertEqual(len(set(row[0] for row in ROWS)), 4)
        for slug, _, variant, price, checked, status, *facts, maker, store in ROWS:
            self.assertIn('128 GB', variant)
            self.assertLess(price, 15000)
            self.assertRegex(checked, r'^\d{4}-\d{2}-\d{2}$')
            self.assertRegex(status, r'PIN')
            self.assertEqual(urlsplit(store).hostname, 'www.flipkart.com')
            self.assertIn('/p/itm', store)
            self.assertTrue(maker.startswith('https://'))
            self.assertTrue(all(facts))

    def test_page_does_not_convert_research_rank_into_a_buying_recommendation(self):
        buyer = render()
        page = insert_first_answer('<h1>Guide</h1>' + buyer + '<h2 id="u15-catalogue">Catalogue</h2>', '<section>Evidence</section>')
        self.assertLess(page.index('Which one suits you?'), page.index('evidence-ordered research'))
        self.assertIn('No PIN checkout was completed', buyer)
        self.assertIn('No game-specific FPS claim'.lower(), buyer.lower())
        self.assertEqual(buyer.count('Check price at Flipkart'), 4)
        self.assertIn('Instant bank discount (₹) · optional', buyer)

    def test_calculator_defaults_to_store_total_and_names_sources(self):
        buyer = render()
        self.assertIn('<option value="checkout">I have the store’s final total</option>', buyer)
        self.assertIn('id="u15-estimate-fields" hidden disabled', buyer)
        self.assertIn("You don’t need to place the order.", buyer)
        self.assertIn('Where do I find these amounts?', buyer)
        self.assertIn('pickup inspection can change it', buyer)
        self.assertEqual(buyer.count('Charger included:'), 5)
        self.assertIn('Charger sold separately:', buyer)
        self.assertIn('id="u15-extra-fields" hidden disabled', buyer)
        self.assertIn('No price is added automatically.', buyer)
        self.assertIn('id="u15-add-charger-estimate" data-amount="1200"', buyer)

    def test_missing_value_is_not_claimed_as_unsupported_hardware(self):
        row = card_spec_summary({'Display': 'LCD < 7 inches'})
        self.assertIn('LCD &lt; 7 inches', row)
        self.assertIn('Not verified in the reviewed sources', row)

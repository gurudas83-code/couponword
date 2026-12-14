import unittest

from python.price_consistency import annotate

PAGE = ('<ol><li data-rank="1" data-reference-price="28999" data-model-key="x"><h3>#1 Redmi Note 15 5G</h3>'
        '<p><strong>8 GB RAM / 128 GB</strong> · ₹28,999 saved reference · 2026-11-03</p></li></ol>'
        '<article class="budget-lane-card" data-budget-price="29996"><h3><a href="/phones/">Redmi Note 15 5G</a></h3>'
        '<p><strong>₹29,996</strong> · Flipkart</p><p class="budget-lane-meta">8 GB RAM / 128 GB · Glacier Blue · checked '
        '<time datetime="2026-12-14">14 Dec 2026</time></p></article>')


class PriceConsistencyTests(unittest.TestCase):
    def test_saved_card_points_to_newer_same_variant_check(self):
        out = annotate(PAGE, False)
        self.assertIn("Newer check on this page: ₹29,996 · Flipkart · 14 Dec 2026", out)
        self.assertEqual(annotate(out, False), out)

    def test_other_variant_or_same_price_is_left_alone(self):
        self.assertEqual(annotate(PAGE.replace("8 GB RAM / 128 GB</strong>", "8 GB RAM / 256 GB</strong>"), False),
                         PAGE.replace("8 GB RAM / 128 GB</strong>", "8 GB RAM / 256 GB</strong>"))
        same = PAGE.replace('data-budget-price="29996"', 'data-budget-price="28999"')
        self.assertEqual(annotate(same, False), same)

    def test_hindi_note(self):
        self.assertIn("इसी पेज पर नई जाँच", annotate(PAGE, True))


if __name__ == "__main__":
    unittest.main()

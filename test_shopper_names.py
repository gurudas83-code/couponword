import unittest

from python.answer_editorial import glance_table
from python.phone_research_pages import clean_title, model_title


class ShopperNameTests(unittest.TestCase):
    def test_colour_suffixes_are_dropped_from_shopper_names(self):
        self.assertEqual(clean_title(model_title({"brand": "Samsung", "model": "Galaxy F06 5G Bahama"})), "Samsung Galaxy F06 5G")
        self.assertEqual(clean_title("Samsung Galaxy A06 5G Light"), "Samsung Galaxy A06 5G")
        self.assertEqual(clean_title("realme narzo 100 Lite 5G Frost"), "realme narzo 100 Lite 5G")
        self.assertEqual(clean_title("realme NARZO 100x 5G Midnight"), "realme NARZO 100x 5G")

    def test_raw_title_keeps_lookup_keys_and_anchors_stable(self):
        self.assertEqual(model_title({"brand": "realme", "model": "narzo 100 Lite 5G Frost"}), "realme narzo 100 Lite 5G Frost")

    def test_real_model_names_are_untouched(self):
        self.assertEqual(model_title({"brand": "Samsung", "model": "Galaxy A06 5G"}), "Samsung Galaxy A06 5G")
        self.assertEqual(clean_title("OPPO A6x 5G"), "OPPO A6x 5G")

    def test_glance_table_shows_each_phone_once(self):
        rows = [{"brand": "Samsung", "model": "Galaxy A06 5G", "model_key": "a"},
                {"brand": "Samsung", "model": "Galaxy A06 5G Light", "model_key": "b"},
                {"brand": "OPPO", "model": "A6x 5G", "model_key": "c"}]
        html = glance_table(rows, ["battery"], lambda card, key: None, model_title,
                            lambda card: None, "battery")
        self.assertEqual(html.count("Samsung Galaxy A06 5G</a>"), 1)
        self.assertEqual(html.count('<th scope="row">'), 2)


    def test_maker_verified_cells_fill_answer_tables(self):
        from python.answer_editorial import metric_value
        card = {"model_key": "samsung|galaxy f70e 5g"}
        self.assertEqual(metric_value(card, "security", lambda c, k: None), 6)
        self.assertEqual(metric_value(card, "battery", lambda c, k: None), 6000)
        self.assertEqual(metric_value({"model_key": "x"}, "security", lambda c, k: None), None)


if __name__ == "__main__":
    unittest.main()

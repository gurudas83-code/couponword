from pathlib import Path
import unittest

from python.india_18_budget_phone_audit import load_audit
from python.under_15000_standouts import AUDIT_USE, GUIDE_USE
from python.under_15000_current_pages import DATA
import json


class BudgetStandouts(unittest.TestCase):
    def test_each_model_has_one_distinct_takeaway_and_supporting_field(self):
        audit = load_audit()["models"]
        guide = json.loads(DATA.read_text())["models"]
        self.assertEqual({m["slug"] for m in audit}, set(AUDIT_USE))
        self.assertEqual({m["route"] for m in guide}, set(GUIDE_USE))
        for model in audit:
            short, fit, caveat, field = AUDIT_USE[model["slug"]]
            self.assertTrue(short and fit and caveat)
            self.assertIn(field, model["specifications"])
        for model in guide:
            short, fit, caveat = GUIDE_USE[model["route"]]
            self.assertTrue(short and fit)
            self.assertTrue(caveat or model.get("tradeoff"))

    def test_all_hub_cards_and_details_render_the_editorial_highlight(self):
        root = Path(__file__).parent / "public/phones/under-15000"
        markup = (root / "index.html").read_text()
        self.assertEqual(markup.count('class="budget-standout"'), 33)
        for slug in (*AUDIT_USE, *GUIDE_USE):
            with self.subTest(slug=slug):
                html = (root / slug / "index.html").read_text()
                if slug == "lava-virat-v1-pro-5g":
                    # This exact detail now opens with buyer fit and the real trade-off.
                    verdict = html.split('id="buyer-verdict"', 1)[1].split("</section>", 1)[0]
                    self.assertEqual(verdict.count("<li>"), 4)
                    for value in ("6 GB physical RAM", "Full HD+", "18 W input", "shared slot"):
                        self.assertIn(value, verdict)
                    overview = html.split('class="cw-final-section cw-final-overview"', 1)[1].split("</section>", 1)[0]
                    for value in ("LXX527", "6,000 mAh", "120 Hz", "UNISOC T8200"):
                        self.assertIn(value, overview)
                    self.assertIn("does not confirm it currently costs under", html)
                elif slug == "oppo-a6x-5g":
                    # The pilot puts a model-specific takeaway in the first screen.
                    overview = html.split('class="review-box cw-final-overview"', 1)[1].split("</section>", 1)[0]
                    self.assertIn("<strong>Verdict:</strong>", overview)
                    for value in ("a big battery", "charger and case", "HD+ screen", "6,500 mAh", "CPH2823"):
                        self.assertIn(value, overview)
                    verdict = html.split('id="buyer-verdict"', 1)[1].split("</section>", 1)[0]
                    self.assertIn("<h3>Buy it if</h3>", verdict)
                    self.assertIn("<h3>Skip it if</h3>", verdict)
                    self.assertEqual(verdict.count("<li>"), 4)
                    for value in ("45 W SUPERVOOC", "1080p at 60 frames per second", "Full HD+", "212 g"):
                        self.assertIn(value, verdict)
                else:
                    self.assertIn("<strong>Useful for:</strong>", html)
        c85 = (root / "poco-c85-5g/index.html").read_text()
        self.assertIn("body[data-cw-theme] .review-hero h1{color:#fff}", c85)
        note50x = (root / "infinix-note-50x-5g/index.html").read_text()
        self.assertIn("5,500 mAh typical; rated minimum not stated", note50x)
        self.assertNotIn("5,500 mAh rated", note50x)
        self.assertIn('<p id="infinix-note-50x-body"><strong>Dimensions and weight:</strong>', note50x)
        self.assertIn('id="infinix-note-50x-screen"', note50x)
        self.assertIn("6.67-inch HD+ IPS LCD", note50x)
        self.assertIn('id="source-linked-specs"', note50x)
        self.assertIn('id="india-price-availability" class="n50x-table"', note50x)
        self.assertNotIn("₹11,499", note50x.split('id="prices"',1)[1].split("</section>",1)[0])
        self.assertIn("Check price on Flipkart", note50x)
        self.assertIn('Does it have a 3.5 mm headphone jack?', note50x)
        self.assertIn('Is a 45 W charger included in the India box?', note50x)
        self.assertNotIn('<h2>OEM and source links</h2>', note50x)
        self.assertIn("Grey/Purple: 7.98 mm and 195.4 g; Green/Pink: 8.18 mm and 198.9 g", note50x)
        compare = (root / "compare/index.html").read_text()
        self.assertIn("195.4 g (Titanium Grey / Enchanted Purple); 198.9 g (Sea Breeze Green / Sunset Spice Pink)", compare)
        self.assertIn("https://infinixmobiles.in/pages/note-50x-5g-specs", note50x)

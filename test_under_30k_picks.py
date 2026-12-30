import json
import re
import unittest
from datetime import date, timedelta
from pathlib import Path

from python import under_30k_picks as picks

SEEN = (23999, 8, 256, "Black", "2026-12-20", "Flipkart", "https://www.flipkart.com/x/p/itm1")


class Under30kPicksTests(unittest.TestCase):
    def test_amount_disappears_after_seven_days(self):
        day = date(2026, 12, 20)
        self.assertIn("₹23,999", picks.store_cell(SEEN, hi=False, today=day + timedelta(7)))
        old = picks.store_cell(SEEN, hi=False, today=day + timedelta(8))
        self.assertIn("Check price here", old)
        self.assertNotIn("₹", old)
        self.assertNotIn("2026", old)
        self.assertIn("यहाँ दाम देखें", picks.store_cell(SEEN, hi=True, today=day + timedelta(8)))
        self.assertFalse(picks.fresh("2026-12-20", date(2026, 12, 19)))

    def test_both_date_styles(self):
        self.assertEqual(picks.as_date("13 Dec 2026"), picks.as_date("2026-12-13"))

    def test_store_checks_are_complete_and_under_budget(self):
        for key, row in picks.load()["checks"].items():
            self.assertTrue(5000 < row["price"] < 30000, key)
            self.assertRegex(row["url"], r"^https://www\.(flipkart\.com/(.+/p/itm|-/p/-\?pid=MOB[A-Z0-9]{13}$)|reliancedigital\.in/product/)")
            self.assertLessEqual(date.fromisoformat(row["date"]), date.today() + timedelta(1))

    def test_stock_note_follows_its_own_check_day(self):
        seen = (23999, 8, 256, "Black", "2026-12-24", "Flipkart", "https://www.flipkart.com/x/p/itm1")
        day = date(2026, 12, 25)
        self.assertIn("Not in stock for PIN 110001 then", picks.store_cell(seen, hi=False, key="poco|x7 pro", today=day))
        self.assertIn("PIN 110001 पर तब स्टॉक नहीं था", picks.store_cell(seen, hi=True, key="poco|x7 pro", today=day))
        self.assertNotIn("PIN", picks.store_cell(seen, hi=False, key="vivo|t4x 5g", today=day))
        self.assertNotIn("PIN", picks.store_cell(SEEN, hi=False, key="poco|x7 pro", today=day))

    def test_missing_facts_are_never_called_a_fault(self):
        card = {"model_key": "x|y"}
        self.assertEqual(picks.skip_reasons(card, (0, 8, 256, "", "", "", ""), lambda f: None, hi=False), "")
        facts = {"display_type": "LCD", "display_resolution": "720 x 1600", "chipset": "Dimensity 6300"}
        text = picks.skip_reasons(card, (0, 8, 256, "", "", "", ""), facts.get, hi=False)
        self.assertIn("basic chip", text)
        self.assertIn("Full HD", text)

    @unittest.skipUnless(Path("public").exists(), "needs a build")
    def test_built_pages(self):
        for prefix, label in (("", "Skip it if"), ("hi/", "न लें अगर")):
            page = Path(f"public/{prefix}answers/5g-mobile-under-30000/index.html").read_text("utf-8")
            top = page.split('id="top-picks"', 1)[1].split("</section>", 1)[0]
            self.assertEqual(re.findall(r'data-model-key="([^"]+)"', top), [row[0] for row in picks.PICKS])
            self.assertEqual(top.count(label), 5)
            rows = re.findall(r'<tr(?: class="[^"]+")?><td>\d+</td>.*?</tr>', page, re.S)
            self.assertGreaterEqual(len(rows), 15)  # moves with dated prices and stock
            for row in rows:
                self.assertEqual(row.count('class="cw-skip"'), 1, row[:200])
            self.assertNotIn("price not verified", page.lower())


if __name__ == "__main__":
    unittest.main()

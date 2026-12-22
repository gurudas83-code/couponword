"""The charger list never guesses, and says the same thing as the phone's own page."""
import re
import unittest
from pathlib import Path

from python.charger_box_page import ROUTE, answer, collect

PUBLIC = Path(__file__).resolve().parent / "public"


class Rules(unittest.TestCase):
    def test_answers(self):
        self.assertEqual(answer(["33 W adapter", "USB cable"], []), ("yes", "33"))
        self.assertEqual(answer(["USB-C charge cable"], ["Power adapter and EarPods"]), ("no", ""))
        self.assertEqual(answer(["Quick Switch data-transfer adapter"], ["USB-C wall charger (sold separately)"]), ("no", ""))
        self.assertEqual(answer(["90 W TurboPower charger"], ["50 W wireless charger"]), ("yes", "90"))
        self.assertEqual(answer(["USB-C cable"], []), ("unlisted", ""))


@unittest.skipUnless((PUBLIC / "guides/charger-in-box/index.html").is_file(), "build public/ first")
class Built(unittest.TestCase):
    def test_pages(self):
        rows = collect(PUBLIC)
        states = {r["phone"]["n"]: r["state"] for r in rows}
        self.assertEqual(states["Samsung Galaxy A56 5G"], "no")
        self.assertEqual(states["Apple iPhone 16"], "no")
        self.assertEqual(states["OnePlus 13"], "yes")
        for prefix in ("", "/hi"):
            markup = (PUBLIC / (prefix + ROUTE).strip("/") / "index.html").read_text("utf-8")
            self.assertNotIn("<!--cb:", markup)
            self.assertNotIn(f"{len(rows)} {len(rows)}", markup)
            self.assertIn(str(len(rows)), re.search(r"<title>(.*?)</title>", markup).group(1))
            for r in rows:
                self.assertIn(r["phone"]["n"], markup)
            self.assertIn(f"https://coupon-world.in{prefix}{ROUTE}<", (PUBLIC / "sitemap.xml").read_text("utf-8"))


if __name__ == "__main__":
    unittest.main()

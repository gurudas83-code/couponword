"""Pages Google indexed in December 2026 stay readable on a phone and agree with their own prices."""
import re
import unittest
from pathlib import Path

from python.phone_public_price_checks import SOLD_OUT

PUBLIC = Path(__file__).resolve().parent / "public"


def page(route):
    path = PUBLIC / route.strip("/")
    return (path / "index.html" if route.endswith("/") else path).read_text("utf-8")


@unittest.skipUnless((PUBLIC / "guides/charger-in-box/index.html").is_file(), "build public/ first")
class ElevenPages(unittest.TestCase):
    def test_42_inch_titles_fit_and_reliance_has_one_date(self):
        for prefix in ("", "/hi"):
            markup = page(prefix + "/tvs/42-inch/")
            self.assertLessEqual(len(re.search(r"<title>(.*?)</title>", markup).group(1)), 65)
            self.assertNotIn("…", re.search(r'name="description" content="(.*?)"', markup).group(1))
            rows = re.findall(r"<tr data-dated-price-row>.*?</tr>", markup, re.S)
            self.assertEqual(len(rows), 4)
            self.assertIn('datetime="2026-12-22"', next(r for r in rows if "Reliance" in r))

    def test_charger_list_has_four_columns_and_a_source_in_each_row(self):
        for prefix in ("", "/hi"):
            for row in re.findall(r'<tr><th scope="row">.*?</tr>', page(prefix + "/guides/charger-in-box/"), re.S):
                self.assertEqual(row.count("<td>"), 3)
                self.assertEqual(row.count('class="cb-src"'), 1)

    def test_under_ten_thousand_names_the_5g_phones_that_sold_out(self):
        self.assertTrue({"lava|yuva 5g 128gb", "infinix|hot 50 5g"} <= set(SOLD_OUT))
        for route in ("/seo/phones-under-10000.html", "/hi/seo/phones-under-10000.html"):
            self.assertIn("Lava Yuva 5G", page(route))
        self.assertNotIn("मूल्य-संदर्भ", page("/hi/seo/phones-under-10000.html"))

    def test_accessory_pages_do_not_talk_about_phones_in_the_disclaimer(self):
        for name in ("samsung-ep-t2510-25w", "oneplus-buds-3"):
            markup = page(f"/accessories/{name}/")
            self.assertIn('class="cw-seen"', markup)
            self.assertNotIn("tested these phones", markup)


if __name__ == "__main__":
    unittest.main()

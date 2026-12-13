"""User-requested verification of the thirteen reviewed public routes."""
from pathlib import Path
import re
import unittest

PUBLIC = Path(__file__).resolve().parent / "public"
ROUTES = (
    "/hi/seo/battery-mah-vs-real-runtime.html", "/compare/", "/hi/compare/",
    "/hi/answers/5g-mobile-under-30000/", "/accessories/earbuds-20/",
    "/answers/5g-mobile-under-30000/", "/hi/answers/galaxy-a36-vs-galaxy-a56/",
    "/accessories/", "/", "/answers/", "/answers/galaxy-a36-vs-galaxy-a56/",
    "/tvs/", "/guides/",
)


def read(route):
    return (PUBLIC / (route.lstrip("/") + ("index.html" if route.endswith("/") else ""))).read_text()


class AuditRoutes(unittest.TestCase):
    def test_canonicals_preserved(self):
        for route in ROUTES:
            self.assertRegex(read(route), fr'<link rel="canonical"\s+href="{re.escape("https://coupon-world.in" + route)}"')

    def test_battery_readable_and_evidence_retained(self):
        s = read(ROUTES[0])
        self.assertIn("स्क्रीन:</strong> स्क्रीन", s)
        self.assertIn("Google Pixel 9a <em>(5,100 mAh)", s)
        self.assertIn("FAQPage", s)

    def test_comparison_bilingual_links(self):
        for route, prefix in ((ROUTES[1], ""), (ROUTES[2], "/hi")):
            s = read(route)
            self.assertIn(f'href="{prefix}/answers/galaxy-a36-vs-galaxy-a56/"', s)
            self.assertEqual(s.count("<details><summary>"), 3)

    def test_budget_faq_and_no_misleading_stretch_examples(self):
        for route in (ROUTES[3], ROUTES[5]):
            s = read(route)
            self.assertIn("₹35,000", s)
            self.assertEqual(s.count("<details><summary>"), 4)
            comparison = re.search(r'<section class="answer-numbers" id="answer-compare">.*?</section>', s, re.S).group()
            tables = re.findall(r"<table[^>]*data-variant-price-evidence.*?</table>", comparison, re.S)
            hi = route.startswith("/hi/")
            self.assertEqual(len(tables), 2 if hi else 1)
            read_rows = lambda table: re.findall(r'<tr><th scope="row">.*?</tr>', table, re.S)
            primary = read_rows(tables[0])
            rows = [row for table in tables for row in read_rows(table)]
            self.assertEqual(len(rows), 24 if hi else 25)
            for row in rows:
                self.assertIn("कंपनी के स्पेक्स" if hi else "Manufacturer specs", row)
                self.assertEqual(row.count("<td>"), 6)
                self.assertRegex(row, r'₹[\d,]+')
                self.assertRegex(row, r'2026-11-03|13 Dec 2026')
            f70e = next(row for row in rows if "Galaxy F70e 5G" in row)
            self.assertIn("25 W", f70e)
            self.assertIn("₹18,999", f70e)
            self.assertIn("samsung-india-unveils-galaxy-f70e-5g", f70e)
            if hi:
                self.assertEqual([int(re.search(r'₹([\d,]+)', row).group(1).replace(",", "")) for row in primary],
                                 [15499, 16999, 18999, 19900, 23290, 23999, 27699])
                self.assertTrue(all("13 Dec 2026" in row and "फिर जाँचा" in row for row in primary))
                archive = read_rows(tables[1])
                self.assertEqual(len(archive), 17)
                self.assertIn('<details class="answer-price-archive">', comparison)
                self.assertTrue(all("2026-11-03" in row for row in archive))
                reno = next(row for row in archive if "OPPO Reno12" in row)
                self.assertIn("80 W SUPERVOOC", reno)
                self.assertIn("oppo-india-launches-reno12-5g-series", reno)
                self.assertNotIn("Galaxy F70 Pro 5G", comparison)
                self.assertNotIn("₹37,999", comparison)
                above = re.search(r'<div id="above-budget">.*?</div>', s, re.S).group()
                self.assertIn("Galaxy F70 Pro 5G", above)
                self.assertIn("₹37,999", above)
                self.assertIn("बजट से ऊपर", above)
            else:
                f70pro = next(row for row in rows if "Galaxy F70 Pro 5G" in row)
                self.assertIn("₹37,999", f70pro)
                self.assertIn("Above budget", f70pro)

    def test_hindi_30k_picks_link_exact_retail_variants(self):
        s = read(ROUTES[3])
        self.assertIn("<h1>₹30,000 से कम के बेस्ट 5G फ़ोन: कीमत और तुलना</h1>", s)
        quick = s.split('id="answer-quick"', 1)[1].split("</section>", 1)[0]
        self.assertIn("realme NARZO 100x 5G", quick)
        self.assertIn("POCO X7 Pro 5G", quick)
        cards = s.split('class="buyer-decision-rail"', 1)[1].split("</section>", 1)[0]
        self.assertIn("₹709", cards)
        self.assertIn("13 दिसंबर 2026", cards)
        self.assertIn("itm66836fc8ecc5e", cards)
        self.assertIn("pid=MOBH7YZ9PPS9ZCNF", cards)
        self.assertIn("/hi/seo/phones-under-20000.html", cards)
        self.assertEqual(cards.count("<article>"), 2)
        self.assertNotIn("₹27,699", cards)
        self.assertNotIn("ratingValue", cards)
        self.assertNotIn("<img", cards)

    def test_samsung_pair_equal_memory_and_direct_answers(self):
        for route in (ROUTES[6], ROUTES[10]):
            s = read(route)
            for token in ("What this answer does and does not require", "इस सवाल की शर्तें", "answer-method"):
                self.assertNotIn(token, s)
            self.assertGreaterEqual(s.count("8 GB / 128 GB"), 2)
            self.assertIn("SM-", s.upper())
            matrix = re.search(r'<section id="answer-compare".*?</section>', s, re.S).group()
            self.assertEqual(matrix.count('<th scope="row">'), 9)
            self.assertIn("12 MP", matrix)
            self.assertIn("8 MP", matrix)

    def test_accessory_endpoints(self):
        s = read(ROUTES[4])
        self.assertEqual(s.count('<details class="cw-earbud-specs">'), 20)
        self.assertIn('id="cr-no-results" hidden', s)
        s = read(ROUTES[7])
        self.assertIn('id="cr-no-results" hidden', s)
        self.assertIn('id="accessory-quick-compare"', s)
        for sku in ("EP-T2510", "PB2030IN", "Apple 20 W"):
            self.assertIn(sku, s)

    def test_hubs_and_hidden_initial_states(self):
        s = read(ROUTES[8])
        self.assertLess(s.index("Current phones under ₹15,000"), s.index("<footer"))
        self.assertIn('id="aiRecommendation" hidden', s)
        self.assertIn('id="browse" hidden', s)
        self.assertIn('id="cw-answer-search"', read(ROUTES[9]))
        s = read(ROUTES[11])
        self.assertLess(s.index('id="tv-gaming-quick"'), s.index('id="picker"'))
        self.assertIn('id="tv-filter-status" class="tv-filter-status" hidden', s)
        self.assertIn('Choose a phone guide by what matters to you', read(ROUTES[12]))

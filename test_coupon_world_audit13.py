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
        hi = read(ROUTES[3])
        en = read(ROUTES[5])
        for page in (hi, en):
            self.assertIn("₹35,000", page)
            self.assertEqual(page.count("<details><summary>"), 4)
        comparison = hi.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(comparison.count('<table'), 2)
        first, remaining = comparison.split('<details id="ranking-more-phones" class="cw-more-phones">', 1)
        self.assertEqual(len(re.findall(r'<tr(?: class="[^"]+")?><td>', first)), 5)
        self.assertEqual(len(re.findall(r'<tr(?: class="[^"]+")?><td>', remaining)), 19)
        self.assertIn("बाकी 19 फ़ोन देखें (रैंक 6–24)", remaining)
        self.assertIn("बाकी फ़ोन छिपाएँ", remaining)
        self.assertNotIn("पुराने कीमत रिकॉर्ड देखें", comparison)
        self.assertNotIn("₹37,999", comparison)
        self.assertNotIn("Galaxy F70 Pro 5G", comparison)
        rows = re.findall(r'<tr(?: class="[^"]+")?><td>.*?</tr>', comparison, re.S)
        self.assertEqual(len(rows), 24)
        self.assertEqual(comparison.count("13 Dec 2026"), 7)
        self.assertEqual(comparison.count("03 Nov 2026"), 17)
        self.assertEqual(comparison.count('class="cw-recommended-row"'), 1)
        self.assertEqual(comparison.count('class="cw-budget-pick-row"'), 1)
        budget = re.search(r'<tr class="cw-budget-pick-row">.*?</tr>', remaining, re.S).group()
        self.assertIn("realme P3 5G", budget)
        self.assertIn("कम बजट में बेस्ट", budget)
        self.assertNotIn("2026-11-03", comparison)
        for i, row in enumerate(rows, 1):
            self.assertTrue(re.match(fr'<tr(?: class="[^"]+")?><td>{i}</td>', row))
            href = re.search(r'<th scope="row"><a href="([^"]+)"', row).group(1)
            self.assertTrue(href.startswith(("/hi/phones/", "/phones/")))
            self.assertNotIn("#", href)
            self.assertIn(f'<link rel="canonical" href="https://coupon-world.in{href}"', read(href))
            self.assertRegex(row, r'<a href="https://www\.(?:flipkart\.com|reliancedigital\.in|amazon\.in)/[^"]+"[^>]*>₹[\d,]+</a>')
        above = re.search(r'<div id="above-budget">.*?</div>', hi, re.S).group()
        self.assertIn("Galaxy F70 Pro 5G", above)
        self.assertIn("₹37,999", above)
        self.assertIn("बजट से ऊपर", above)
        reno = read("/hi/phones/model-specs/oppo-reno12/")
        self.assertIn("80 W SUPERVOOC", reno)
        self.assertIn("oppo-india-launches-reno12-5g-series", reno)
        en_comparison = en.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(en_comparison.count("<table"), 2)
        self.assertNotIn("₹37,999", en_comparison)
        self.assertNotIn('data-variant-price-evidence', en_comparison)
        self.assertIn("Show 19 more phones (ranks 6–24)", en_comparison)
        self.assertIn("Hide remaining phones", en_comparison)
        self.assertEqual(en_comparison.count('class="cw-score-info"'), 24)
        self.assertNotRegex(en_comparison, r"[\u0900-\u097f]")
        en_rows = re.findall(r'<tr(?: class="[^"]+")?><td>.*?</tr>', en_comparison, re.S)
        self.assertEqual(len(en_rows), 24)
        for hi_row, en_row in zip(rows, en_rows):
            # Same model, same retailer, price and date, same eight factors and points.
            for pattern in (r'<td>([0-9]+)</td>',
                            r'<th scope="row"><a href="[^"]+"[^>]*>([^<]+)</a><small>([^<]+)</small>',
                            r'<td>(<a href="https://.*?</small>)</td>',
                            r'<strong class="cw-mark">([^<]+)</strong>',
                            r'<dd>([\d.]+) / ([\d.]+)</dd>'):
                before, after = re.findall(pattern, hi_row), re.findall(pattern, en_row)
                self.assertTrue(before, pattern)
                self.assertEqual(before, after, pattern)
            dest = re.search(r'<th scope="row"><a href="([^"]+)"', en_row).group(1)
            self.assertTrue(dest.startswith(("/hi/phones/", "/phones/")))
            self.assertIn(f'<link rel="canonical" href="https://coupon-world.in{dest}"', read(dest))
        en_above = re.search(r'<div id="above-budget">.*?</div>', en, re.S).group()
        self.assertIn("Galaxy F70 Pro 5G", en_above)
        self.assertIn("₹37,999", en_above)
        self.assertIn("Above budget", en_above)
        self.assertIn("POCO X7 Pro 5G (8.70/10 · ₹23,999) leads this ranking.", en)
        self.assertIn("realme P3 5G (6.25/10 · ₹16,999)", en)
        self.assertIn('id="coupon-world-conclusion"', en)
        self.assertNotIn('class="buyer-decision-rail"', en)
        related = en.split('id="related-heading"', 1)[1].split("</aside>", 1)[0]
        self.assertEqual(re.findall(r'href="([^"]+)"', related),
                         ["/seo/phones-under-20000.html", "/answers/5g-mobile-under-25000/"])

    def test_hindi_30k_quick_answer_and_nav_show_actual_ranked_picks(self):
        s = read(ROUTES[3])
        quick = s.split('id="answer-quick"', 1)[1].split("</section>", 1)[0]
        self.assertIn("POCO X7 Pro 5G (8.70/10 · ₹23,999)", quick)
        self.assertIn("realme P3 5G (6.25/10 · ₹16,999)", quick)
        self.assertIn('href="#answer-compare">सभी 24 फ़ोनों की रैंकिंग देखें', quick)
        self.assertIn('href="#answer-compare"><strong>फ़ोनों की रैंकिंग</strong>', s)
        self.assertIn('href="#answer-compare">रैंकिंग</a>', s)
        self.assertEqual(s.count('id="answer-compare"'), 1)
        c = s.split('id="coupon-world-conclusion"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(c.count('<span class="cw-pick-price">('), 2)
        self.assertEqual(c.count('13 Dec 2026)</span>'), 2)

    def test_hindi_30k_conclusion_links_exact_internal_model_page(self):
        s = read(ROUTES[3])
        self.assertIn("<h1>₹30,000 से कम के बेस्ट 5G फ़ोन: कीमत और तुलना</h1>", s)
        conclusion = s.split('id="coupon-world-conclusion"', 1)[1].split("</section>", 1)[0]
        self.assertIn('href="/hi/phones/poco-x7-pro/"', conclusion)
        self.assertIn("₹23,999", conclusion)
        self.assertIn("13 Dec 2026", conclusion)
        self.assertIn('href="/hi/phones/model-specs/realme-p3/"', conclusion)
        self.assertIn("₹16,999", conclusion)
        self.assertEqual(conclusion.count("13 Dec 2026"), 2)
        self.assertIn("MOBH7YZ9PPS9ZCNF", conclusion)
        self.assertNotIn('class="buyer-decision-rail"', s)
        related = s.split('id="related-heading"', 1)[1].split("</aside>", 1)[0]
        self.assertEqual(re.findall(r'href="([^"]+)"', related),
                         ["/hi/seo/phones-under-20000.html", "/hi/answers/5g-mobile-under-25000/"])
        self.assertLess(s.index('id="coupon-world-conclusion"'), s.index('id="related-heading"'))
        self.assertIn('name="robots" content="noindex,follow"', read("/hi/phones/model-specs/realme-p3/"))

    def test_hindi_rating_breakdowns_are_clickable_and_sum_to_the_displayed_total(self):
        from decimal import Decimal
        s = read(ROUTES[3])
        ranked = s.split('id="quality-ranking"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(ranked.count('class="cw-score-info"'), 24)
        self.assertEqual(ranked.count('class="cw-score-panel"'), 24)
        self.assertIn('<th scope="col">कुल अंक</th></tr>', ranked)
        totals = []
        for row in re.findall(r'<tr(?: class="[^"]+")?><td>.*?</tr>', ranked, re.S):
            top = Decimal(re.search(r'<strong class="cw-mark">([\d.]+)/10</strong>', row).group(1))
            parts = re.findall(r"<dt>([^<]+)<small>[^<]+</small></dt><dd>([\d.]+) / ([\d.]+)</dd>", row)
            self.assertEqual(len(parts), 8)
            self.assertEqual(len({name for name, _, _ in parts}), 8)
            self.assertEqual(sum(Decimal(score) for _, score, _ in parts), top)
            self.assertEqual(sum(Decimal(maximum) for _, _, maximum in parts), 10)
            self.assertTrue(all(0 <= Decimal(score) <= Decimal(maximum) for _, score, maximum in parts))
            self.assertIn(f"<strong>{top:.2f} / 10.00</strong>", row)
            totals.append(top)
        self.assertEqual(len(totals), 24)
        self.assertEqual(totals, sorted(totals, reverse=True))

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

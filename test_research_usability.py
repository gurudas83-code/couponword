"""Regressions for public budget semantics and source-preserving presentation."""
import json
import re
import unittest
from unittest.mock import patch
from pathlib import Path
from python.phone_research_pages import specification_label, specification_value
from python.phone_guides import BUDGET_BANDS, budget_band_preview, budget_examples, readable_check_date

ROOT = Path(__file__).resolve().parent

class UsabilityTests(unittest.TestCase):
    def test_clock_is_not_chipset_and_units_are_explicit(self):
        item = {'value': '2.75 GHz, 2 GHz', 'label': 'Chipset'}
        self.assertIn('CPU clock', specification_label('chipset', item))
        self.assertIn('CPU क्लॉक', specification_label('chipset', item, hindi=True))
        self.assertEqual(item['label'], 'Chipset')  # source record stays intact
        for key, value, expected in [('display_inches', 6.7, '6.7 inch'),
                                     ('display_refresh_max_hz', 120, '120 Hz'),
                                     ('battery_mah_typical', 5000, '5000 mAh')]:
            self.assertEqual(specification_value(key, {'value': value}), expected)
        self.assertEqual(specification_value('battery_mah_typical', {'value': '5000 mAh'}), '5000 mAh')

    def test_budget_examples_match_actual_dated_gate_and_both_languages(self):
        catalogue = json.loads((ROOT/'public/data/mobile_research_catalogue.json').read_text(encoding='utf-8'))
        cards = catalogue['model_cards']
        for cap in (10000, 15000, 20000, 30000, 50000):
            guide = {'slug': f'phones-under-{cap}'}
            english = budget_examples(ROOT/'public', guide)
            hindi = budget_examples(ROOT/'public', guide, hindi=True)
            if cap == 15000:
                # Dedicated under-15k presentation owns the exact-price band.
                # The generic appendage must not add a second model or price list.
                self.assertEqual((english, hindi), ("", ""))
                continue
            self.assertEqual(english.count('<li>'), hindi.count('<li>'))
            self.assertLessEqual(english.count('<li>'), 6)
            research_examples = english.split('<section class="budget-lanes"', 1)[0]
            for card in cards:
                from python.phone_research_pages import slug_for
                if f'/phones/{slug_for(card)}/' in research_examples:
                    ref = card['research_budget_reference']
                    self.assertLess(ref['reference_price_inr'], cap)
                    self.assertIn(readable_check_date(ref['checked_at']), research_examples)
            self.assertIn('budget-lanes', english)
            self.assertIn('Under ₹', english)
            if research_examples:
                self.assertIn('not a performance ranking', research_examples)
                self.assertNotIn('₹', research_examples)  # dated amounts stay hidden
        self.assertIn('budget-lanes', budget_examples(ROOT/'public', {'slug': 'phone-camera-guide'}))

    def test_exact_band_bounds_and_unverified_offers_fail_closed(self):
        def row(price, *, date="2026-11-19T11:00:00+00:00", ram=4, currency="INR"):
            sku = str(price)
            return (float(price), {"retailer": "amazon", "observed_at": date, "currency": currency},
                    {"ram_gb": ram, "storage_gb": 128},
                    {"model_key": sku, "model": f"Test Model {sku}", "brand": "Test"},
                    f"https://www.amazon.in/dp/{sku}")
        rows = [row(9999), row(10000), row(14999), row(15000), row(34999),
                row(11000, date=""), row(12000, ram=None), row(13000, currency="USD")]
        with patch("python.phone_guides._observed_phone_rows", return_value=rows):
            result = budget_band_preview(ROOT, {"slug": "phones-under-15000"})
        self.assertEqual(re.findall(r'data-budget-price="(\d+)"', result), ["10000", "14999"])
        self.assertIn("Saved prices, not live offers", result)
        self.assertIn('id="budget-band"', result)
        with patch("python.phone_guides._observed_phone_rows", return_value=[row(15000), row(9999)]):
            empty = budget_band_preview(ROOT, {"slug": "phones-under-15000"})
        self.assertNotIn('data-budget-price', empty)
        self.assertIn("No saved price for an exact variant in this range", empty)

    def test_hub_cards_land_on_the_matching_static_band_in_both_languages(self):
        for prefix in ("", "/hi"):
            hub = ROOT / "public" / prefix.lstrip("/") / "guides/phone-budget-guides/index.html"
            html = hub.read_text(encoding="utf-8")
            self.assertEqual(html.count('class="guide-card budget-guide-card"'), len(BUDGET_BANDS))
            for low, high, _, _ in BUDGET_BANDS:
                with self.subTest(prefix=prefix, high=high):
                    path = f"{prefix}/seo/phones-under-{high}.html"
                    self.assertIn(f'href="{path}#budget-band"', html)
                    content = (ROOT / "public" / path.lstrip("/")).read_text(encoding="utf-8")
                    match = re.search(r'<section[^>]+id="budget-band"[^>]*>.*?</section>', content, re.S)
                    self.assertIsNotNone(match)
                    section = match.group()
                    self.assertIn(f'data-budget-floor="{low}" data-budget-cap="{high}"', section)
                    other_section = 'id="budget-lanes-title"' if 'id="budget-lanes-title"' in content else '<h2>Shortlist comparison</h2>'
                    if prefix == "/hi" and high == 15000:
                        self.assertNotIn('id="budget-lanes-title"', content)
                        self.assertIn('id="top-10-15"', content)
                        self.assertLess(content.index('id="top-10-15"'), content.index('id="budget-band"'))
                        self.assertNotIn('<h2>Shortlist comparison</h2>', content)
                    else:
                        self.assertLess(content.index('id="budget-band"'), content.index(other_section))
                    prices = [float(v) for v in re.findall(r'data-budget-price="([^"]+)"', section)]
                    self.assertTrue(all(low <= price < high for price in prices))
                    self.assertIn(f'rel="canonical" href="https://coupon-world.in{path}"', content)
                    self.assertEqual(content.count('id="budget-band"'), 1)


    def test_5g_buyer_route_leads_with_exact_variants(self):
        html = (ROOT / "public/seo/mobiles-under-15000-5g.html").read_text(encoding="utf-8")
        self.assertIn('rel="canonical" href="https://coupon-world.in/seo/mobiles-under-15000-5g.html"', html)
        self.assertLess(html.index('id="pick-g37"'), html.index('Related buying guides'))
        self.assertEqual(html.count('class="cw5-card"'), 5)
        moto = html.split('id="pick-g37"', 1)[1].split('</article>', 1)[0]
        self.assertIn("4GB/64GB", moto)
        self.assertIn("idsku=703", moto)
        self.assertNotIn("idsku=665", moto)
        self.assertIn('data-feedback-kind="under15k_5g"', html)

    def test_existing_hubs_render_all_six_rank_answers_without_new_canonicals(self):
        from python.budget_answers_front import BANDS, fragment
        for prefix in ("", "hi/"):
            html = (ROOT / "public" / prefix / "guides/phone-budget-guides/index.html").read_text()
            for low, high in BANDS:
                with self.subTest(prefix=prefix, band=(low, high)):
                    pattern = r'<section[^>]+id="' + fragment(low, high) + r'"[^>]*>.*?</section>'
                    group = re.search(pattern, html, re.S)
                    self.assertIsNotNone(group)
                    prices = re.findall(r'data-reference-price="([^"]+)"', group.group())
                    self.assertLessEqual(len(prices), 3)
                    self.assertTrue(all(low <= float(value) < high for value in prices))
                    self.assertIn(f'href="#{fragment(low, high)}"', html)
                    self.assertNotIn("Verified in stock", group.group())
        home = (ROOT / "public/index.html").read_text()
        self.assertIn('/guides/phone-budget-guides/#top-10-20', home)
        self.assertIn('/guides/phone-budget-guides/#top-30-35', home)
        seo = (ROOT / "public/seo/phones-under-15000.html").read_text()
        self.assertLess(seo.index('id="top-10-15"'), seo.index('Shortlist comparison'))
        panel = seo.split('id="top-10-15"', 1)[1].split('</section>', 1)[0]
        self.assertIn('8 GB RAM · 128 GB storage · at least 6,000 mAh', panel)
        self.assertNotIn('4 GB RAM /', panel)
        self.assertNotIn('64 GB</strong>', panel)


if __name__ == '__main__': unittest.main()


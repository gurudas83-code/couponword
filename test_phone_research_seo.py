"""Contracts for editorial, source-linked smartphone SEO publication.

These tests validate generated HTML and sitemap reachability, not market
availability or factual truth of every upstream manufacturer specification.
"""
from __future__ import annotations

from python import new_phone_intake as intake
from python.phone_fact_pages import made as fact_pages
from python.index_focus import released

import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

from python.phone_research_pages import (
    display_specs,
    EDITORIAL_MODEL_KEYS, CORE_EDITORIAL_KEYS, REVIEWED_ADDITIONS, HUB, SITE, accepted_specs, eligible, model_title, slug_for, model_decision_lens,
)
from python.under25_seo_pages import EN as UNDER25_EN, CATEGORY_TEXT as UNDER25_CATEGORIES, valid_data as under25_data, pth as under25_path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"



def kept_page(route):
    """The page a visitor ends on: a duplicate address forwards to the one we keep."""
    import re
    page = (PUBLIC / route.strip("/") / "index.html").read_text(encoding="utf-8")
    moved = re.search(r'http-equiv="refresh" content="0; url=([^"#]+)', page)
    return (PUBLIC / moved.group(1).strip("/") / "index.html").read_text(encoding="utf-8") if moved else page


class ParsedPage(HTMLParser):
    def __init__(self, html: str):
        super().__init__()
        self.links = []
        self.canonicals = []
        self.h1s = 0
        self.text_bits = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "a":
            self.links.append(data)
        if tag == "link" and data.get("rel") == "canonical":
            self.canonicals.append(data.get("href"))
        if tag == "h1":
            self.h1s += 1

    def handle_data(self, data):
        self.text_bits.append(data)


class ResearchSeoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = json.loads((PUBLIC / "data/mobile_research_catalogue.json").read_text(encoding="utf-8"))
        cls.cards = {c["model_key"]: c for c in cls.catalogue["model_cards"]}
        cls.selected = [cls.cards[k] for k in EDITORIAL_MODEL_KEYS if k in cls.cards and eligible(cls.cards[k])]
        cls.sitemap = {node.text for node in ET.parse(PUBLIC / "sitemap.xml").getroot().iter()
                       if node.tag.endswith("}loc")}

    def test_vivo_x500_pro_max_guide_separates_telephoto_from_accessory(self):
        page = (PUBLIC / "phones/new-india-mobiles/vivo-x500-pro-max/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '6.85-inch display', '7,800 mAh typical', '7,605 mAh rated',
                      '256 GB and 512 GB', 'built-in stabilized 200 MP telephoto', '64 MP stabilized telephoto',
                      'not in the standard phone box'):
            self.assertIn(value, page)

    def test_vivo_x_fold6_guide_distinguishes_main_and_telephoto(self):
        page = (PUBLIC / "phones/new-india-mobiles/vivo-x-fold6/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '8.02-inch inner screen', '6.51-inch cover screen',
                      '6,900 mAh typical', '6,670 mAh rated', '12 GB + 512 GB', 'Prism Black and Nebula Teal',
                      '200 MP refers to the main camera', 'separate stabilized telephoto is 50 MP'):
            self.assertIn(value, page)

    def test_oppo_find_x10_pro_max_guidance_keeps_pro_max_india_variant(self):
        root = PUBLIC / "phones/new-india-mobiles"
        page = (root / "oppo-find-x10-pro-max/index.html").read_text(encoding="utf-8")
        for x in ('id="buyer-comparison"', 'CPH2913', '200 MP ultrawide', '6.78-inch screen',
                  '12 GB + 512 GB', '8,000 mAh typical', '3× versus 2.8×',
                  'href="/phones/new-india-mobiles/oppo-find-x10/"'):
            self.assertIn(x, page)
        std_page = (root / "oppo-find-x10/index.html").read_text(encoding="utf-8")
        self.assertNotIn('Who should buy the OPPO Find X10 Pro Max?</h2>', std_page)

    def test_oppo_find_x10_buyer_uses_exact_india_models_and_options(self):
        root = PUBLIC / "phones/new-india-mobiles"
        page = (root / "oppo-find-x10/index.html").read_text(encoding="utf-8")
        for x in ('id="buyer-comparison"', 'CPH2911', '200 MP telephoto', '50 MP ultrawide',
                  '256 GB', '512 GB', '12 GB of physical RAM', '8,000 mAh typical',
                  'href="/phones/new-india-mobiles/oppo-find-x10-pro-max/"'):
            self.assertIn(x, page)
        max_page = (root / "oppo-find-x10-pro-max/index.html").read_text(encoding="utf-8")
        self.assertNotIn('Who should buy the OPPO Find X10?</h2>', max_page)

    def test_vivo_x200_pro_uses_india_zoom_and_exact_battery_labels(self):
        page = (PUBLIC / "phones/vivo-x200-pro/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '200 MP stabilized telephoto', '3.7× optical', '5,865 mAh rated',
                      '223 g', '228 g', '16 GB + 512 GB', '30 W Wireless FlashCharge', '64 MP OIS telephoto',
                      'href="https://www.vivo.com/in/products/param/x500-pro"'):
            self.assertIn(value, page)

    def test_galaxy_s25_fe_guide_explains_india_charger_and_size_tradeoff(self):
        page = (PUBLIC / "phones/samsung-galaxy-s25-fe/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '4,755 mAh rated', '4,900 mAh typical', '190 g', '167 g',
                      '8 GB + 128 GB', '8 GB + 256 GB', '8 GB + 512 GB', '45 W power adapter is sold separately',
                      'href="/phones/samsung-galaxy-s24/"'):
            self.assertIn(value, page)

    def test_galaxy_m47_preserves_india_variants_and_battery_labels(self):
        page = (PUBLIC / "phones/samsung-galaxy-m47-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '6,000 mAh typical', '5,882 mAh', '206 g', '197 g',
                      '6 GB + 128 GB', '8 GB + 128 GB', '8 GB + 256 GB', 'SM-M476BZRBINS',
                      'SM-M476BZRGINS', 'href="/phones/under-15000/samsung-galaxy-m36-5g/"'):
            self.assertIn(value, page)

    def test_vivo_v60_buyer_guide_uses_india_variants_and_weights(self):
        page = (PUBLIC / "phones/vivo-v60/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '6,500 mAh typical', '7,200 mAh typical', '192 g',
                      '200 g', '201 g', '8 GB + 128 GB', '8 GB + 256 GB', '12 GB + 256 GB',
                      '16 GB + 512 GB', 'UFS 2.2', 'UFS 3.1', 'href="/phones/new-india-mobiles/vivo-v80/"'):
            self.assertIn(value, page)

    def test_vivo_t5x_uses_india_lcd_and_44w_not_t5_pro_specs(self):
        page = (PUBLIC / "phones/vivo-t5x-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', "7,200 mAh", "44 W", "219 g", "Full HD+ LCD", "6 GB + 128 GB",
                      "8 GB + 128 GB", "8 GB + 256 GB", 'href="/phones/vivo-t5-pro-5g/"'):
            self.assertIn(value, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_vivo_t5_pro_buyer_guide_keeps_india_variants_and_rival_separate(self):
        page = (PUBLIC / "phones/vivo-t5-pro-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '9,020 mAh', 'up to 144 Hz', '213 g', '8 GB + 128 GB',
                      '8 GB + 256 GB', '12 GB + 256 GB', 'href="/phones/vivo-t5x-5g/"', 't5-pro-5g?id=829'):
            self.assertIn(value, page)
        self.assertNotIn('"@type": "Offer"', page)


    def test_oppo_a6x_guide_preserves_india_variants_and_fluency_scope(self):
        page = (PUBLIC / "phones/under-15000/oppo-a6x-5g/index.html").read_text(encoding="utf-8")
        for item in ('id="buyer-comparison"', 'CPH2823', '6,500 mAh typical', '6,335 mAh rated',
                     '4 GB + 64 GB', '6 GB + 128 GB', 'laboratory fluency test',
                     'href="/phones/under-15000/realme-14x-5g/"'):
            self.assertIn(item, page)

    def test_iqoo_z10x_buyer_uses_typical_capacity_and_india_variants(self):
        page = (PUBLIC / "phones/under-15000/iqoo-z10x-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '6,500 mAh typical', '6,000 mAh typical', '8 GB + 256 GB',
                      '204 g', '199 g', 'https://shop.iqoo.com/in/product/2062?skuId=8370'):
            self.assertIn(value, page)
        self.assertNotIn('manufacturer-rated capacity', page)

    def test_iqoo_z10x_price_first_preserves_dated_offer_scope(self):
        page = (PUBLIC / "phones/under-15000/iqoo-z10x-5g/index.html").read_text(encoding="utf-8")
        sections = ("buyer-verdict", "prices", "bank-offers", "specs", "buyer-comparison", "buyer-faqs")
        self.assertEqual(sorted(sections, key=lambda key: page.index(f'id="{key}"')), list(sections))
        self.assertIn("Full India specifications by category", page)
        self.assertIn("n28B", page)
        self.assertIn("iQOO India", page)
        self.assertIn("44 W wired charging", page)
        prices = page.split('id="prices"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(prices.count('<time datetime="2026-12-05">5 Dec 2026 IST'), 1)
        self.assertNotIn("Amazon price</th>", prices)
        for item in ("₹14,000 · Titanium", "out of stock when checked", "₹16,999 · Ultramarine (MRP ₹17,499)",
                     "skuId=8367", "skuId=8370", "skuId=8372", "No current card discount",
                     "★ Historical launch prices", "11 Apr 2025", "22 Apr 2025",
                     "/iqoo-z9x-5g/#india-price-availability", "/iqoo-z10-lite-5g/#india-price-availability",
                     'id="india-phone-evidence-audit"', "iQOO Z10 Lite 5G"):
            self.assertIn(item, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_infinix_note_50x_buyer_labels_india_battery_and_display(self):
        page = (PUBLIC / "phones/under-15000/infinix-note-50x-5g/index.html").read_text(encoding="utf-8")
        for item in ('id="buyer-comparison"', '5,500 mAh typical; rated minimum not stated',
                     '45 W wired', '720 × 1600 px (width × height, portrait)',
                     '6 GB + 128 GB', '8 GB + 128 GB',
                     'href="/phones/under-15000/oppo-a6x-5g/"',
                     'https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/'):
            self.assertIn(item, page)
        self.assertNotIn('5,500 mAh rated', page)
        self.assertNotIn('href="/phones/under-15000/infinix-note-40-5g/"', page)

    def test_redmi_15c_buyer_distinguishes_india_ram_and_17c(self):
        page = (PUBLIC / "phones/under-15000/redmi-15c-5g/index.html").read_text(encoding="utf-8")
        for x in ('id="buyer-comparison"', '6,000 mAh typical', '4 GB, 6 GB and 8 GB',
                  '33 W in-box charger', '10 W wired reverse', 'Android 16 versus Android 15',
                  'href="/phones/new-india-mobiles/redmi-17c-5g/"'):
            self.assertIn(x, page)

    def test_redmi_15_buyer_distinguishes_reverse_charging_from_in_box(self):
        page = (PUBLIC / "phones/under-15000/redmi-15-5g/index.html").read_text(encoding="utf-8")
        for x in ('id="buyer-comparison"', '7,000 mAh typical', '6,000 mAh typical', '6 GB + 128 GB',
                  '8 GB + 256 GB', '33 W in-box charger', '18 W refers to reverse charging',
                  'href="/phones/under-15000/redmi-15c-5g/"'):
            self.assertIn(x, page)

    def test_moto_g45_buyer_uses_hd_plus_and_physical_india_ram(self):
        page = (PUBLIC / "phones/under-15000/moto-g45-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', 'Snapdragon 6s Gen 3', '1600 × 720', '3.5 mm jack',
                      '4 GB + 128 GB', '8 GB + 128 GB', 'second SIM position', 'Snapdragon 695'):
            self.assertIn(value, page)

    def test_moto_g34_buyer_keeps_exact_india_memory_and_hd_plus(self):
        page = (PUBLIC / "phones/under-15000/moto-g34-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', 'Snapdragon 695', '1600 × 720', '4 GB + 128 GB',
                      '8 GB + 128 GB', 'RAM Boost', 'href="/phones/under-15000/moto-g45-5g/"'):
            self.assertIn(value, page)

    def test_galaxy_m36_buyer_uses_exact_india_capacity_and_slimmer_tradeoff(self):
        page = (PUBLIC / "phones/under-15000/samsung-galaxy-m36-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '5,000 mAh typical', '4,905 mAh rated', '6,000 mAh typical',
                      '197 g', '222 g', '8 GB + 256 GB', 'matching wall adapter separately',
                      'href="/phones/under-15000/samsung-galaxy-m35-5g/"'):
            self.assertIn(value, page)

    def test_realme_p1_buyer_differentiates_india_amoled_and_physical_ram(self):
        page = (PUBLIC / "phones/under-15000/realme-p1-5g/index.html").read_text(encoding="utf-8")
        for x in ('id="buyer-comparison"', 'Full HD+ AMOLED, up to 120 Hz', '5,000 mAh typical',
                  '6 GB + 128 GB', '8 GB + 128 GB', '8 GB + 256 GB', 'Dynamic RAM uses storage',
                  'href="/phones/under-15000/realme-14x-5g/"'):
            self.assertIn(x, page)

    def test_moto_g37_power_typical_and_rated_not_conflated(self):
        root = PUBLIC / "phones/under-15000"
        detail = (root / "moto-g37-power/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '7,000 mAh typical', '6,790 mAh rated',
                      '4 GB + 64 GB', '8 GB + 128 GB', 'https://www.mi.com/in/product/redmi-15-5g/specs/'):
            self.assertIn(value, detail)
        for route in ("index.html", "compare/index.html", "moto-g37-power/index.html"):
            page = (root / route).read_text(encoding="utf-8")
            self.assertNotIn("7,000 mAh rated capacity", page)
            self.assertNotIn("7,000 mAh rated 6,790 mAh", page)
            self.assertIn("6,790 mAh rated", page)

    def test_india_top_five_extensions_preserve_the_existing_routes(self):
        from python.india_top5_buyers import APPLE_ROUTE, OPPO_ROUTE, read_data
        expected = {
            OPPO_ROUTE: (1, "2 December 2025", "itm1cc27519365bc"),
            "/phones/india-sales-coverage-2026/vivo-y11-5g/": (2, "25 March 2026", "13 MP main, corroborated"),
            "/phones/india-sales-coverage-2026/vivo-y31-5g/": (3, "September 2025", "itm5337e173eced8"),
            APPLE_ROUTE: (4, "id=\"iphone-compare\"", "itm6eb39da622cdd"),
            "/phones/india-sales-coverage-2026/vivo-y21-5g/": (5, "25 March 2026", "4 GB + 64 GB"),
        }
        self.assertEqual(set(read_data()), set(expected))
        for route, (rank, evidence, exact) in expected.items():
            with self.subTest(route=route):
                page = kept_page(route)
                self.assertEqual(page.count('id="india-sales-rank"'), 1)
                if route == OPPO_ROUTE:
                    self.assertIn(f"No. {rank}", page)
                    continue  # forwards to the hand-made ₹15,000 page for the same phone
                self.assertLess(page.index("</h1>"), page.index('id="india-sales-rank"'))
                self.assertIn(f"No. {rank}", page)
                self.assertIn("July–September", page)
                self.assertIn('id="india-store-checks"', page)
                self.assertIn(evidence, page)
                self.assertIn(exact, page)
                if route != APPLE_ROUTE:
                    self.assertIn('id="india-buyer-questions"', page)
                    self.assertIn("Historical launch prices:", page)
                    self.assertNotIn("Box contents not verified for this India pack.", page)
                if route == OPPO_ROUTE:
                    self.assertIn('content="noindex,follow"', page)

    def test_top_five_price_snapshots_show_only_dated_exact_listings(self):
        from python.india_top5_buyers import APPLE_ROUTE, OPPO_ROUTE, read_data
        from python.phone_page_guides import rupees
        for route, record in read_data().items():
            with self.subTest(route=route):
                if route == OPPO_ROUTE:
                    continue  # merged into /phones/under-15000/oppo-a6x-5g/, which has its own price block
                page = kept_page(route)
                snap = page.split('id="india-price-snapshot"', 1)[1].split("</div>", 1)[0]
                price_check = record["price_check"]
                self.assertIn(f'datetime="{price_check["date"]}"', snap)
                for label, amount, url in price_check["prices"]:
                    self.assertIn(label, snap)
                    self.assertIn(rupees(amount), snap)
                    self.assertIn(url, snap)
                self.assertNotIn("Current price unavailable", page)
                self.assertNotIn(' "Offer"', snap)
                self.assertIn("final checkout price depend on your PIN and seller", snap)
                if route == APPLE_ROUTE:
                    self.assertIn("₹1,000 instant cashback on iPhone 17 at Apple India", snap)
                    self.assertIn("does not apply to the Flipkart prices", snap)
                elif route.endswith("/vivo-y11-5g/"):
                    self.assertIn("new-user voucher on the listed Mystic Blue 4/128 GB", snap)
                else:
                    self.assertIn("No exact-variant bank offer or coupon confirmed.", snap)
                if route == OPPO_ROUTE:
                    self.assertIn('content="noindex,follow"', page)

    def test_vivo_y11_sales_page_uses_india_charging_and_ram_variants(self):
        page = (PUBLIC / "phones/india-sales-coverage-2026/vivo-y11-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '6,500 mAh typical', '15 W wired charging', '44 W charging',
                      '4 GB + 64 GB', '4 GB + 128 GB', '1600 × 720'):
            self.assertIn(value, page)

    def test_vivo_y31_sales_page_compares_ingress_and_indian_variants(self):
        page = (PUBLIC / "phones/india-sales-coverage-2026/vivo-y31-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', 'IP68 and IP69', 'IP65 for the Y21', '1608 × 720',
                      '6 GB + 128 GB', '8 GB + 128 GB option is not listed for the Y31', 'eMMC 5.1', 'second nano-SIM'):
            self.assertIn(value, page)

    def test_vivo_y21_sales_page_displays_exact_india_buying_comparison(self):
        page = (PUBLIC / "phones/india-sales-coverage-2026/vivo-y21-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '44 W charging', '15 W for Y11', '6,500 mAh typical',
                      '8 MP front camera versus 5 MP', '8 GB of physical RAM', '1600 × 720',
                      'microSD support up to 2 TB', 'charger in the box'):
            self.assertIn(value, page)
        duplicate = (PUBLIC / "phones/india-market-demand-q3-2026/vivo-y21-5g/index.html").read_text(encoding="utf-8")
        self.assertNotIn('id="buyer-comparison"', duplicate)

    def test_vivo_final_sales_pages_keep_rank_and_dates_without_fake_photos(self):
        for slug in ("vivo-y11-5g", "vivo-y21-5g", "vivo-y31-5g"):
            page = (PUBLIC / "phones/india-sales-coverage-2026" / slug / "index.html").read_text(encoding="utf-8")
            self.assertIn('id="india-sales-rank"', page)
            self.assertIn('id="india-price-snapshot"', page)
            self.assertLess(page.index('id="buyer-retailers"'), page.index('id="india-price-snapshot"'))
            self.assertNotIn("Illustration · not a photo of this model", page)
            questions = page.split('id="india-buyer-questions"', 1)[1].split("</section>", 1)[0]
            self.assertTrue(3 <= questions.count("<details") <= 6, slug)
            comparison = page.split('id="buyer-comparison"', 1)[1].split("</section>", 1)[0]
            self.assertEqual(comparison.count('href="/phones/india-sales-coverage-2026/'), 2, slug)

    def test_iphone18_final_buyer_page_preserves_dated_price_and_exact_india_scope(self):
        page = (PUBLIC / "phones/iphone-18-pro/index.html").read_text(encoding="utf-8")
        for cue in ("A3714", "34 hours local video", "₹1,64,900", "checked 10 December 2026",
                    "/phones/apple-iphone-17-pro/", "/phones/apple-iphone-17-pro-max/"):
            self.assertIn(cue, page)
        self.assertLess(page.index('id="buyer-retailers"'), page.index('<div class="price">'))
        faq = page.split('id="buyer-faq"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(faq.count("<details"), 4)
        self.assertIn("60 W-capable adapter", faq)

    def test_redmi_a5_buyer_distinguishes_in_box_chargers_from_maximum(self):
        page = (PUBLIC / "phones/new-india-mobiles/redmi-a5/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '5,200 mAh typical', '15 W adapter in the box',
                      '10 W adapter in the box', '3 GB + 64 GB', '4 GB + 128 GB', 'four years of security patches'):
            self.assertIn(value, page)

    def test_redmi_17c_buyer_compares_launch_os_and_physical_ram(self):
        page = (PUBLIC / "phones/new-india-mobiles/redmi-17c-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', 'Android 16', 'Android 15', '6 GB of physical RAM', '8 GB + 128 GB',
                      '33 W charger in the box', '10 W reverse charging', '1600 × 720'):
            self.assertIn(value, page)

    def test_v80_buyer_uses_exact_indian_variants_and_comparable_battery(self):
        page = (PUBLIC / "phones/new-india-mobiles/vivo-v80/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '7,200 mAh typical', '7,015 mAh rated minimum', '6,500 mAh typical',
                      '8 GB of RAM', '512 GB', '50 MP OIS telephoto', 'https://www.vivo.com/in/products/param/v60'):
            self.assertIn(value, page)

    def test_s2_fe_buyer_matches_vivo_india_capacity_and_variant_mode(self):
        page = (PUBLIC / "phones/new-india-mobiles/vivo-s2-fe/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '10,000 mAh typical', '9,800 mAh rated', '44 W', '90 W',
                      '6 GB + 128 GB', '8 GB + 128 GB', 'variant only', 'href="/phones/vivo-t5-pro-5g/"',
                      'name="robots" content="index,follow,'):
            self.assertIn(value, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_editorial_curation_and_source_quality(self):
        self.assertEqual(len(self.cards), 232)
        self.assertEqual(len(EDITORIAL_MODEL_KEYS), 50)
        self.assertEqual(len(REVIEWED_ADDITIONS), 30)
        self.assertEqual(len(self.selected), 50)
        self.assertEqual(len({slug_for(c) for c in self.selected}), len(self.selected))
        for card in self.selected:
            self.assertIn(card["status"], {"OFFICIAL_VERIFIED", "PARTIALLY_VERIFIED"})
            if card["model_key"] in CORE_EDITORIAL_KEYS:
                self.assertEqual(card["status"], "OFFICIAL_VERIFIED")
            else:
                review = REVIEWED_ADDITIONS[card["model_key"]]
                self.assertTrue(review["manufacturer_page_verified"])
                self.assertGreaterEqual(
                    len(accepted_specs(card)), review["minimum_source_fields"]
                )
                self.assertIn(
                    review["manufacturer_source_url"],
                    {item["source_url"] for _, item in accepted_specs(card)},
                )
            specs = accepted_specs(card)
            self.assertGreaterEqual(len(specs), 8)
            for field, item in specs:
                self.assertTrue(item["source_url"].startswith("https://"), (card["model_key"], field))

    def test_corrections_and_no_duplicate_phone_identities(self):
        f05 = self.cards["samsung|galaxy f05"]
        self.assertEqual(f05["specifications"]["network_support"]["value"], "4G LTE")
        self.assertEqual(self.cards["xiaomi|14 ultra"]["specifications"]["network_support"]["value"], "5G")
        poco = self.cards["poco|x7 pro"]["specifications"]["battery_mah_typical"]
        self.assertEqual(poco["value"], 6550)
        self.assertEqual(poco["applicability"], "INDIA_MARKET_ONLY")
        self.assertEqual(poco["source_url"], "https://www.mi.com/global/support/faq/details/KA-522489/")
        self.assertEqual(self.cards["samsung|galaxy a57 5g"]["specifications"]["chipset"]["value"], "Exynos 1680")
        for key in ("samsung|galaxy f70 pro 5g", "samsung|galaxy m47 5g"):
            self.assertEqual(self.cards[key]["specifications"]["chipset"]["value"], "Qualcomm Snapdragon 6 Gen 3")
        a06 = SITE + HUB + "samsung-galaxy-a06-5g/"
        self.assertIn(a06, self.sitemap)
        self.assertFalse((PUBLIC / "phones/samsung-galaxy-a06-5g-light/").exists())
        self.assertFalse((PUBLIC / "phones/samsung-galaxy-s24-5g/").exists())
        self.assertEqual({u for u in self.sitemap if u.startswith(SITE + HUB + "samsung-galaxy-s24")},
                         {SITE + HUB + name + "/" for name in ("samsung-galaxy-s24", "samsung-galaxy-s24-ultra")})

    def test_exactly_50_distinct_phones_with_original_sources(self):
        by_source = {}
        for card in self.selected:
            for key, spec in accepted_specs(card):
                self.assertTrue(spec["source_url"].startswith("https://"), key)
            by_source[card["model_key"]] = card["status"]
        self.assertEqual(len(by_source),50)
        self.assertEqual(len(CORE_EDITORIAL_KEYS),20)
        self.assertEqual(len(REVIEWED_ADDITIONS),30)
        self.assertTrue(any(card["brand"]=="Apple" for card in self.selected))
        self.assertTrue(any(card["brand"]=="Google" for card in self.selected))
        self.assertTrue(any(card["brand"]=="Samsung" for card in self.selected))
        self.assertTrue(any(card["brand"]=="Redmi" for card in self.selected))

    def test_hub_and_model_pages_are_crawlable_and_distinct(self):
        hub = PUBLIC / "phones" / "index.html"
        self.assertTrue(hub.exists())
        hub_html = hub.read_text(encoding="utf-8")
        hub_page = ParsedPage(hub_html)
        self.assertEqual(hub_page.canonicals, [SITE + HUB])
        self.assertEqual(hub_page.h1s, 1)
        self.assertIn(SITE + HUB, self.sitemap)
        self.assertIn("not live prices or stock", hub_html.lower())
        self.assertEqual(hub_html.count('data-phone-search='), 50)
        self.assertIn('id="phone-hub-query"', hub_html)
        self.assertIn('/assets/phone-catalogue-filter.js', hub_html)
        self.assertNotIn("New flagship comparison", hub_html)
        descriptions = set()
        for card in self.selected:
            name = model_title(card)
            url = SITE + HUB + slug_for(card) + "/"
            route = PUBLIC / "phones" / slug_for(card) / "index.html"
            self.assertTrue(route.exists(), url)
            self.assertIn(url, self.sitemap, url)
            self.assertIn(url, hub_html, url)
            html = route.read_text(encoding="utf-8")
            page = ParsedPage(html)
            self.assertEqual(page.canonicals, [url])
            self.assertEqual(page.h1s, 1)
            self.assertIn(name, html)
            # Rows that repeat another row's fact in a different format are merged; every shown row keeps its source link.
            shown = display_specs(accepted_specs(card))
            sheet = html.split('<div class="cw-spec-sheet">', 1)[1]
            rows = sheet.count("<li><span>")
            self.assertEqual(sheet.count('class="spec-source-mark"'), rows)
            self.assertGreaterEqual(rows, len(shown) - 3)
            self.assertTrue(all(str(spec["source_url"]) in sheet for _, spec in shown))
            for key, spec in shown:
                if key == "gpu":
                    self.assertIn(spec["source_url"], html, name)
            self.assertGreater(len(" ".join(page.text_bits).split()), 170)
            self.assertIn("Disclaimer:", html)
            self.assertIn("We have not hands-on tested these phones", html)
            self.assertEqual(html.count("not a waterproof guarantee"), 1)
            self.assertEqual(html.count("/assets/pilot-analytics.js?v=site-20261206"), 1)
            self.assertNotIn("/assets/discovery-analytics.js", html)
            self.assertNotIn("googletagmanager.com/gtag/", html)
            self.assertIn("G-921WL91ZGW", html)
            self.assertNotIn('"@type": "Offer"', html)
            self.assertNotIn('"@type": "AggregateRating"', html)
            self.assertNotIn("https://schema.org/InStock", html)
            self.assertNotIn("current verified price", html.lower())
            start = html.find('<meta name="description"')
            description = html[start:html.index(">", start)]
            self.assertNotIn(description, descriptions)
            descriptions.add(description)
            self.assertTrue(any(a.get("href", "").startswith("/#mobileResearchSearch?q=") for a in page.links), url)
            self.assertTrue(any(a.get("href", "") == HUB for a in page.links), url)
            self.assertTrue(any(a.get("href", "") == "/compare/" for a in page.links), url)
            for attr in page.links:
                href = attr.get("href", "")
                if not href.startswith("/") or href.startswith("//"):
                    continue
                destination = PUBLIC / unquote(urlsplit(href).path).lstrip("/")
                self.assertTrue(destination.is_file() or (destination / "index.html").is_file(), href)

    def test_evidence_lenses_are_documented_and_not_fake_verdicts(self):
        for card in self.selected:
            lens = model_decision_lens(card)
            path = PUBLIC / "phones" / slug_for(card) / "index.html"
            html = path.read_text(encoding="utf-8")
            hindi = (PUBLIC / "hi" / "phones" / slug_for(card) / "index.html").read_text(encoding="utf-8")
            if lens:
                if slug_for(card) in {"redmi-13-5g", "oneplus-nord-4"}:
                    self.assertIn('class="cw-final-section cw-decision-lens" id="buyer-verdict"', html)
                    self.assertIn("Buy it if", html)
                    self.assertIn("Skip it if", html)
                    manufacturer = ("https://www.oneplus.in/nord-4/specs" if slug_for(card) == "oneplus-nord-4"
                                    else "https://www.mi.com/in/product/redmi-13-5g/specs/")
                    self.assertIn(manufacturer, html)
                else:
                    self.assertIn('class="cw-decision-lens"', html, card["model_key"])
                self.assertIn('class="cw-decision-lens"', hindi, card["model_key"])
                self.assertIn("Original source", html)
                self.assertIn("मूल स्रोत", hindi)
            self.assertNotIn('"@type": "Review"', html)
            self.assertNotIn('"@type": "Offer"', hindi)

    def test_nord4_buyer_guide_is_scoped_and_preserves_verified_specs(self):
        nord = (PUBLIC / "phones/oneplus-nord-4/index.html").read_text(encoding="utf-8")
        other = (PUBLIC / "phones/oneplus-13/index.html").read_text(encoding="utf-8")
        self.assertLess(nord.index('id="nord4-verdict"'), nord.index('id="specifications"'))
        self.assertNotIn('id="nord4-verdict"', other)
        self.assertIn("aluminum unibody", nord.lower())
        for value in ("four Android OS generations",
                      "six years of security updates", "5,360 mAh equivalent",
                      "199.5 g", "UFS 3.1", "UFS 4.0", "No verified current price is shown"):
            self.assertIn(value, nord)
        self.assertNotIn("OS upgrade promise", nord)
        self.assertNotIn("₹29,999", nord)

    def test_nord4_rivals_has_all_sources_and_no_prices(self):
        nord = (PUBLIC / "phones/oneplus-nord-4/index.html").read_text(encoding="utf-8")
        other = (PUBLIC / "phones/oneplus-13r/index.html").read_text(encoding="utf-8")
        self.assertIn("<h1>OnePlus Nord 4 India: Specs, Variants &amp; Buying Guide</h1>", nord)
        rivals = nord.split('<section id="nord4-rivals"', 1)[1].split("</section>", 1)[0]
        for value in ("realme GT 6T", "POCO F6", "Snapdragon 8s Gen 3",
                      "5,500 mAh", "5,000 mAh", "100 W", "120 W", "90 W",
                      "www.oneplus.in/nord-4/specs", "www.realme.com/in/realme-gt-6t/specs",
                      "www.mi.com/global/product/poco-f6/specs/"):
            self.assertIn(value, rivals)
        self.assertNotIn("₹", rivals)
        self.assertNotIn('id="nord4-rivals"', other)

    def test_buyer_rollout_preserves_the_source_linked_sheet(self):
        expected = {
            "nothing-phone-3a": ("8 GB + 256 GB", "50 MP"),
            "samsung-galaxy-a36-5g": ("six years of security updates", "8 MP"),
            "oneplus-13r": ("16 GB + 512 GB", "1080p at 30 fps"),
            "iqoo-neo-10": ("6,800 mAh rated", "7,000 mAh typical"),
        }
        for slug, scopes in expected.items():
            page = (PUBLIC / "phones" / slug / "index.html").read_text(encoding="utf-8")
            self.assertLess(page.index('id="buyer-verdict"'), page.index('id="specifications"'))
            self.assertEqual(page.count('id="buyer-variants"'), 1)
            if slug in {"samsung-galaxy-a36-5g", "iqoo-neo-10", "oneplus-13r", "nothing-phone-3a"}:
                self.assertIn("confirm current price, stock and seller warranty", page)
            else:
                self.assertIn("No verified current price is shown", page)
            self.assertNotIn('"@type": "Offer"', page)
            for value in scopes:
                self.assertIn(value, page, slug)
        nord = (PUBLIC / "phones/oneplus-nord-4/index.html").read_text(encoding="utf-8")
        self.assertEqual(nord.count('id="nord4-verdict"'), 1)
        self.assertEqual(nord.count('id="buyer-verdict"'), 1)
        self.assertLess(nord.index('id="buyer-verdict"'), nord.index('id="specifications"'))
        self.assertLess(nord.index('id="specifications"'), nord.index('id="buyer-comparison"'))

    def test_oneplus_13r_buying_guide_compares_the_correct_india_models(self):
        page = (PUBLIC / "phones/oneplus-13r/index.html").read_text(encoding="utf-8")
        self.assertLess(page.index('id="buyer-variants"'), page.index('id="specifications"'))
        self.assertLess(page.index('id="specifications"'), page.index('id="buyer-comparison"'))
        comparison = page.split('id="buyer-comparison"', 1)[1].split("</section>", 1)[0]
        for value in ('/phones/oneplus-12/', '/phones/oneplus-13/', '3× telephoto', '50 W wireless', 'www.oneplus.in/12/specs', 'www.oneplus.in/13/specs'):
            self.assertIn(value, comparison)
        for fact in ("2× optical", "6,000 mAh typical equivalent", "www.oneplus.in/13r/specs"):
            self.assertIn(fact, page)
        self.assertNotIn("₹", comparison)
        self.assertNotIn('"@type": "Offer"', page)
        self.assertIn('rel="canonical" href="https://coupon-world.in/phones/oneplus-13r/"', page)

    def test_pixel_10_buying_guide_distinguishes_optical_zoom_from_super_zoom(self):
        page = (PUBLIC / "phones/google-pixel-10/index.html").read_text(encoding="utf-8")
        self.assertLess(page.index('id="specifications"'), page.index('id="buyer-comparison"'))
        self.assertLess(page.index('id="buyer-retailers"'), page.index('id="specifications"'))
        for expected in ("10.8 MP 5× optical", "Super Zoom up to 20×", "GK2MP",
                         "12 GB + 256 GB", "Qi2", "183 g", "4,835 mAh minimum"):
            self.assertIn(expected, page)
        self.assertIn('href="/phones/google-pixel-10a/"', page)
        self.assertNotIn('href="/phones/google-pixel-10-pro/"', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_pixel_10a_guide_explains_the_9a_and_10_tradeoffs(self):
        page = (PUBLIC / "phones/google-pixel-10a/index.html").read_text(encoding="utf-8")
        self.assertLess(page.index('id="specifications"'), page.index('id="buyer-comparison"'))
        self.assertLess(page.index('id="buyer-retailers"'), page.index('id="specifications"'))
        for expected in ("21 g extra", "5,000 mAh minimum", "Gorilla Glass 7i",
                         "Qi-certified", "5× optical telephoto", "8 GB + 256 GB", "G4H7L"):
            self.assertIn(expected, page)
        for route in ('/phones/google-pixel-9a/', '/phones/google-pixel-10/'):
            self.assertIn(f'href="{route}"', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_pixel_9a_guide_distinguishes_hdr_from_peak_and_has_india_variants(self):
        page = (PUBLIC / "phones/google-pixel-9a/index.html").read_text(encoding="utf-8")
        self.assertLess(page.index('id="specifications"'), page.index('id="buyer-comparison"'))
        self.assertLess(page.index('id="buyer-retailers"'), page.index('id="specifications"'))
        for expected in ("1,800 nits HDR", "2,700 nits peak", "186 g", "GTF7P", "5,000 mAh minimum", "8 GB + 256 GB"):
            self.assertIn(expected, page)
        for route in ("/phones/google-pixel-10a/", "/phones/google-pixel-10/"):
            self.assertIn(f'href="{route}"', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_iphone_16_buyer_guide_keeps_interactive_comparison(self):
        page = (PUBLIC / "phones/apple-iphone-16/index.html").read_text(encoding="utf-8")
        for text in ('id="buyer-comparison"', 'id="iphone-compare"', 'data-iphone-compare=',
                     "170 g", "dedicated 5× telephoto", "12 MP 2× framing",
                     "128 GB", "256 GB", "512 GB", "480 Mb/s"):
            self.assertIn(text, page)
        self.assertIn('href="/phones/apple-iphone-16-pro/"', page)
        self.assertIn('href="/phones/apple-iphone-17/"', page)
        self.assertIn('rel="canonical" href="https://coupon-world.in/phones/apple-iphone-16/"', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_iphone_16_pro_preserves_interactive_comparison_and_native_focal_length(self):
        page = (PUBLIC / "phones/apple-iphone-16-pro/index.html").read_text(encoding="utf-8")
        for wanted in ('id="iphone-compare"', 'id="buyer-comparison"', "120 mm equivalent",
                       "5× optical telephoto", "8× optical-quality mode", "10 Gb/s", "1 TB"):
            self.assertIn(wanted, page)
        self.assertIn('href="/phones/apple-iphone-17-pro/"', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_iphone_17_pro_buying_guide_distinguishes_native_zoom_from_crop(self):
        page = (PUBLIC / "phones/apple-iphone-17-pro/index.html").read_text(encoding="utf-8")
        for value in ('id="iphone-compare"', 'id="buyer-comparison"', "4× Fusion Telephoto",
                      "8× optical-quality mode", "204 g", "231 g", "256 GB", "1 TB", "A3523", "31 hours"):
            self.assertIn(value, page)
        self.assertIn('href="/phones/apple-iphone-17-pro-max/"', page)
        self.assertNotRegex(page, r"\b(?:206|233) g\b")
        self.assertNotIn('"@type": "Offer"', page)

    def test_iphone_17_pro_max_buyer_guide_preserves_widget_and_the_max_tradeoff(self):
        page = (PUBLIC / "phones/apple-iphone-17-pro-max/index.html").read_text(encoding="utf-8")
        for v in ('id="iphone-compare"', 'id="buyer-comparison"', "231 g", "204 g", "2 TB", "A3526", "37 hours",
                  "dedicated 4× Fusion Telephoto", "6.9-inch", "8× optical-quality"):
            self.assertIn(v, page)
        self.assertIn('href="/phones/apple-iphone-17-pro/"', page)
        self.assertNotRegex(page, r"\b(?:206|233) g\b")
        self.assertNotIn('"@type": "Offer"', page)

    def test_nothing_3a_keeps_standard_model_source_and_compares_zoom(self):
        page = (PUBLIC / "phones/nothing-phone-3a/index.html").read_text(encoding="utf-8")
        part = page.split('id="buyer-comparison"', 1)[1].split("</section>", 1)[0]
        for v in ("2× optical", "4× setting", "3× optical", "phone-3a-pro",
                  "/phones/samsung-galaxy-a36-5g/"):
            self.assertIn(v, part)
        self.assertNotIn('href="/phones/nothing-phone-3a-pro/"', part)
        self.assertNotIn('"@type": "Offer"', page)

    def test_n6_lite_buyer_guide_does_not_label_virtual_ram_or_4g_as_an_upgrade(self):
        page = (PUBLIC / "phones/oneplus-n6-lite/index.html").read_text(encoding="utf-8")
        for v in ('id="buyer-comparison"', "It does not support 5G", "4 GB physical RAM",
                  "4 GB + 64 GB", "7,000 mAh typical", "up to 5 W wired reverse charging"):
            self.assertIn(v, page)
        self.assertIn('href="/phones/under-15000/iqoo-z10-lite-5g/"', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_z10_lite_under_15000_uses_exact_oem_source_without_changing_price_status(self):
        page = (PUBLIC / "phones/under-15000/iqoo-z10-lite-5g/index.html").read_text(encoding="utf-8")
        for marker in ('id="buyer-verdict"', 'id="buyer-comparison"', 'id="buyer-variants"',
                       'id="buyer-faq"', "6,000 mAh typical", "iQOO India exact model specifications",
                       "not an immersion rating", "Search on Flipkart"):
            self.assertIn(marker, page)
        self.assertIn('href="/phones/oneplus-n6-lite/"', page)
        self.assertNotIn("₹10,813", page.split('id="prices"',1)[1].split("</section>",1)[0])
        self.assertNotIn("This record holds only the maker", page)

    def test_galaxy_a55_guide_explains_shared_slot_and_india_variants(self):
        page = (PUBLIC / "phones/samsung-galaxy-a55-5g/index.html").read_text(encoding="utf-8")
        for v in ('id="buyer-comparison"', "microSD", "1 TB", "213 g", "8 GB + 128 GB",
                  "8 GB or 12 GB + 256 GB", "hybrid slot"):
            self.assertIn(v, page)
        self.assertIn('href="/phones/samsung-galaxy-a56-5g/"', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_pova_curve_buyer_keeps_curved_panel_and_exact_india_variants(self):
        page = (PUBLIC / "phones/under-15000/tecno-pova-curve-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-verdict"', 'id="buyer-comparison"', '144 Hz AMOLED', '177 g', '7.45 mm', '6 GB / 128 GB', '8 GB / 256 GB', 'POVA Curve 2'):
            self.assertIn(value, page)

    def test_iqoo_z9x_5g_buyer_detail_uses_exact_india_scope(self):
        page = (PUBLIC / 'phones/under-15000/iqoo-z9x-5g/index.html').read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '6,000 mAh typical', '5,870 mAh minimum', '44 W', '128 GB internal storage']:
            self.assertIn(token, page)

    def test_poco_m7_5g_buyer_detail_uses_exact_india_scope(self):
        page = (PUBLIC / 'phones/under-15000/poco-m7-5g/index.html').read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '6.88-inch HD+', 'Airtel prepaid-locked', '8 GB physical', '128 GB storage']:
            self.assertIn(token, page)

    def test_poco_m7_5g_price_first_preserves_pack_and_dated_variant(self):
        page = (PUBLIC / "phones/under-15000/poco-m7-5g/index.html").read_text(encoding="utf-8")
        sections = ("buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison", "box-and-protection", "buyer-faqs")
        self.assertEqual(sorted(sections, key=lambda key: page.index(f'id="{key}"')), list(sections))
        spec = page.split('id="india-phone-evidence-audit"', 1)[1].split("</details>", 1)[0]
        self.assertGreaterEqual(spec.count("spec-group-title"), 4)
        self.assertIn('spec-source-mark', spec)
        for token in ("33 W charger", "18 W phone input"):
            self.assertIn(token, page)
        for token in ("2026-12-20", "2026-12-05", "₹12,499", "₹13,499", "Airtel prepaid-locked",
                      "dedicated microSD slot", "itm413f09c80c1c9", 'id="box-and-protection"'):
            self.assertIn(token, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_poco_m7_pro_5g_buyer_detail_uses_exact_india_scope(self):
        page = (PUBLIC / 'phones/under-15000/poco-m7-pro-5g/index.html').read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '50 MP main with OIS', 'Full HD+ AMOLED, up to 120 Hz', '8 GB + 256 GB', '1080p at 30 fps']:
            self.assertIn(token, page)

    def test_poco_m7_pro_5g_price_first_keeps_documented_limits_and_sources(self):
        page = (PUBLIC / "phones/under-15000/poco-m7-pro-5g/index.html").read_text(encoding="utf-8")
        sections = ("buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison", "box-and-protection", "buyer-faqs")
        self.assertEqual(sorted(sections, key=lambda key: page.index(f'id="{key}"')), list(sections))
        spec = page.split('id="india-phone-evidence-audit"', 1)[1].split("</details>", 1)[0]
        self.assertGreaterEqual(spec.count("spec-group-title"), 4)
        self.assertIn('spec-source-mark', spec)
        from python.under_15000_buyer_panel import listing_observation
        variant, amount, checked, url = listing_observation("poco-m7-pro-5g")
        self.assertEqual(variant, "6 GB / 128 GB · Lunar Dust")
        dated = page.split('id="m7pro-recorded-prices"', 1)[1].split("</details>", 1)[0]
        self.assertIn(f'Flipkart 6/128 GB: ₹{amount:,} · <time datetime="{checked}">', dated)
        self.assertIn(url, page)
        for token in ("₹16,999", "2026-12-05", "itm59a079d57519a",
                      "itmf2e9e7e09f237", "variant selector reference; above budget", "1080p at 30 fps",
                      "fields in the", "id=\"box-and-protection\"", "global POCO sheet"):
            self.assertIn(token, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_poco_x6_neo_5g_buyer_detail_uses_exact_india_scope(self):
        page = (PUBLIC / 'phones/under-15000/poco-x6-neo-5g/index.html').read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '175 g handset', '33 W charger', '12 GB + 256 GB', 'hybrid slot']:
            self.assertIn(token, page)

    def test_samsung_galaxy_a16_5g_buyer_detail_uses_exact_india_scope(self):
        page = (PUBLIC / 'phones/under-15000/samsung-galaxy-a16-5g/index.html').read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', 'six generations of OS upgrades', '8 GB + 256 GB', '25 W wall charger', 'M35 5G']:
            self.assertIn(token, page)

    def test_infinix_note_40x_5g_buyer_detail_uses_exact_india_scope(self):
        page = (PUBLIC / 'phones/under-15000/infinix-note-40x-5g/index.html').read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', 'X6838', 'UFS 2.2', '18 W USB-C', '15 W wireless charging']:
            self.assertIn(token, page)

    def test_cmf_phone_1_buyer_detail_has_india_decision_evidence(self):
        page = (PUBLIC / "phones/under-15000/cmf-phone-1/index.html").read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '120 Hz AMOLED', 'removable battery', '6 GB + 128 GB', '8 GB + 128 GB', 'end of major software support', '/p/308336', '/nothing-os']:
            self.assertIn(token, page)

    def test_cmf_phone_1_price_first_does_not_link_conflicting_flipkart_as_exact(self):
        page = (PUBLIC / "phones/under-15000/cmf-phone-1/index.html").read_text(encoding="utf-8")
        sections = ("buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison", "buyer-faqs")
        self.assertEqual(sorted(sections, key=lambda key: page.index(f'id="{key}"')), list(sections))
        self.assertIn("Full India specifications by category", page)
        self.assertIn("6.67-inch Full HD+", page)
        prices = page.split('id="india-price-availability"', 1)[1].split("</section>", 1)[0]
        variants, earlier = prices.split("</table>", 1)
        for label, sku in (("Check 6/128 GB on Croma", "308336"), ("Check 8/128 GB on Croma", "308344")):
            self.assertIn(f'/p/{sku}">{label}', variants)
        self.assertNotIn("itm56c65493e8ef9", variants)
        self.assertNotIn("₹17,999", variants)
        self.assertIn("itm56c65493e8ef9", earlier)
        self.assertEqual(earlier.count("Older Flipkart reference:"), 1)
        self.assertEqual(earlier.count('datetime="2026-12-05"'), 1)
        for token in ("₹17,999", "cannot confirm the price for either exact variant",
                      "not current offers", "end of major software support", 'id="box-and-protection"'):
            self.assertIn(token, page)
        for slug in ("poco-m7-pro-5g", "realme-p1-5g"):
            self.assertIn(f'/phones/under-15000/{slug}/#india-price-availability', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_infinix_note_40_5g_buyer_detail_has_india_decision_evidence(self):
        page = (PUBLIC / "phones/under-15000/infinix-note-40-5g/index.html").read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', 'X6852', '33 W wired', '15 W wireless', '8 GB physical RAM and 256 GB', 'X6838', '/pages/note-40-5g-specs']:
            self.assertIn(token, page)

    def test_realme_14x_5g_buyer_detail_has_india_decision_evidence(self):
        page = (PUBLIC / "phones/under-15000/realme-14x-5g/index.html").read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '5,860 mAh minimum', '45 W', '6 GB + 128 GB', '8 GB + 128 GB', 'sharper AMOLED screen']:
            self.assertIn(token, page)

    def test_mivi_one_5g_buyer_detail_has_india_decision_evidence(self):
        page = (PUBLIC / "phones/under-15000/mivi-one-5g/index.html").read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', 'UFS 2.2', 'USB-PD', '18 W charging', 'two Android OS upgrades']:
            self.assertIn(token, page)

    def test_boltt_ace_5g_buyer_detail_has_india_decision_evidence(self):
        page = (PUBLIC / "phones/under-15000/boltt-ace-5g/index.html").read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '6.79-inch', 'three Android upgrades', '6 GB + 128 GB', '8 GB + 128 GB', 'EVO as 4G']:
            self.assertIn(token, page)

    def test_redmi_a7_pro_5g_buyer_detail_has_india_decision_evidence(self):
        page = (PUBLIC / "phones/under-15000/redmi-a7-pro-5g/index.html").read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '6,300 mAh typical', '7.5 W wired reverse charging', '6 GB + 128 GB', 'six years of security updates']:
            self.assertIn(token, page)

    def test_infinix_smart_20_4g_buyer_detail_has_india_decision_evidence(self):
        page = (PUBLIC / "phones/under-15000/infinix-smart-20-4g/index.html").read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', 'X6840', '5,200 mAh', '10 W', 'up to 15 W with compatible equipment', '4 GB + 128 GB']:
            self.assertIn(token, page)

    def test_poco_c85_5g_buyer_detail_has_india_decision_evidence(self):
        page = (PUBLIC / "phones/under-15000/poco-c85-5g/index.html").read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '6,000 mAh', '33 W wired charging', '10 W wired reverse charging', '4 GB + 128 GB', '6 GB + 128 GB']:
            self.assertIn(token, page)

    def test_lava_virat_v1_5g_buyer_detail_has_india_decision_evidence(self):
        page = (PUBLIC / "phones/under-15000/lava-virat-v1-5g/index.html").read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '6,000 mAh', '198 g', '4 GB + 128 GB', '6 GB + 128 GB', 'itm11c9a497c9644']:
            self.assertIn(token, page)

    def test_lava_shark_2_5g_buyer_detail_has_india_decision_evidence(self):
        page = (PUBLIC / "phones/under-15000/lava-shark-2-5g/index.html").read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '4 GB + 64 GB', '6,000 mAh', 'UNISOC T8200', '13 MP', 'itm79ae91cbd2170',
                      'Arm Mali-G57 MC2 @ 850 MHz', '10 W wall adapter', 'up to 18 W',
                      'Lava launch release (published copy)', 'rs.-11999">Lava launch release']:
            self.assertIn(token, page)

    def test_ai_plus_nova_2_5g_buyer_detail_has_india_decision_evidence(self):
        page = (PUBLIC / "phones/under-15000/ai-plus-nova-2-5g/index.html").read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '6,000 mAh', '720 × 1600', '4 GB + 64 GB', '6 GB + 128 GB', '8 GB + 128 GB', 'https://aiplusstore.com/products/ai-nova-2-5g', '10 W', '18 W']:
            self.assertIn(token, page)
        self.assertNotIn("₹13,199", page)
        self.assertIn("Ai+ lists 10 W with 64 GB and 18 W with 128 GB.", page)
        self.assertIn("says 10 W instead", page)
        self.assertIn("AIN268BLU5", page)
        self.assertIn("4K at 30 fps", page)
        ids = ("buyer-verdict", "prices", "specs", "buyer-comparison", "buyer-faq")
        self.assertEqual([page.count(f'id="{name}"') for name in ids], [1] * len(ids))
        self.assertEqual([page.index(f'id="{name}"') for name in ids],
                         sorted(page.index(f'id="{name}"') for name in ids))

    def test_lava_bold_n2_5g_buyer_detail_has_exact_india_evidence(self):
        page = (PUBLIC / "phones/under-15000/lava-bold-n2-5g/index.html").read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '6,000 mAh', '6.75-inch HD+', '4 GB physical RAM + 64 GB', 'Bold N2 4G', 'itm8645d1f65952e']:
            self.assertIn(token, page)

    def test_bold_n2_5g_puts_price_and_decision_before_details(self):
        page = (PUBLIC / "phones/under-15000/lava-bold-n2-5g/index.html").read_text(encoding="utf-8")
        ids = ("standout", "buyer-verdict", "prices", "bank-offers", "specs",
               "before-you-pay", "buyer-comparison", "box-and-protection", "buyer-faq")
        positions = []
        for item in ids:
            self.assertEqual(page.count(f'id="{item}"'), 1)
            positions.append(page.index(f'id="{item}"'))
        self.assertEqual(positions, sorted(positions))
        for token in ("No verified current price", "10 W wall adapter", "18 W input", "4 GB / 128 GB",
                      "Skip it if", 'id="price-first-specs"', "#budget-cost", "B0GZQDHYMD", "B0HDD8H49F"):
            self.assertIn(token, page)
        verdict = page.split('id="buyer-verdict"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(verdict.count("<li>"), 4)
        self.assertNotIn("₹13,999", page)
        self.assertNotIn("rated 6,000 mAh", page)

    def test_karbonn_rebel_4g_buyer_detail_has_exact_india_evidence(self):
        page = (PUBLIC / "phones/under-15000/karbonn-rebel-4g/index.html").read_text(encoding="utf-8")
        for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '7,000 mAh', '18 W charging',
                      '6.75-inch', '5,200 mAh', 'https://karbonnr-bel.com/', '1 TB',
                      'two years of software updates and two years of security patches',
                      'Search on Flipkart', 'Search on Amazon']:
            self.assertIn(token, page)
        self.assertIn('Confirm the exact RAM and storage', page)
        self.assertNotIn('₹11,999', page)
        self.assertNotIn('not a photo of this model', page)

    def test_samsung_galaxy_a06_5g_buyer_block_keeps_india_language_parity(self):
        for prefix in ("", "hi/"):
            page = (PUBLIC / f"{prefix}phones/samsung-galaxy-a06-5g/index.html").read_text(encoding="utf-8")
            for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '90 Hz', '4 GB + 64 GB', '6 GB + 128 GB', 'IP54']:
                self.assertIn(token, page)

    def test_a06_format_rollout_only_applies_to_named_samsung_models(self):
        picks = {
            "samsung-galaxy-a27-5g": ("2026-06-30", "IP64"),
            "samsung-galaxy-a35-5g": ("2024-03-14", "IP67"),
            "samsung-galaxy-a36-5g": ("2025-03-03", "IP67"),
        }
        for slug, (announcement, protection) in picks.items():
            for lang in ("", "hi/"):
                with self.subTest(slug=slug, language=lang):
                    page = (PUBLIC / f"{lang}phones/{slug}/index.html").read_text()
                    self.assertEqual(page.count('id="cw-spec-guide"'), 1)
                    self.assertEqual(page.count('class="cw-spec-guide-link"'), 1)
                    self.assertEqual(page.count('id="box-and-protection"'), 1)
                    self.assertIn(f'href="/{lang}guides/smartphone-buying-guide/#spec-glossary"', page)
                    self.assertIn(f'datetime="{announcement}"', page)
                    self.assertIn("Coupon World की पसंद: 8 GB + 128 GB" if lang
                                  else "Coupon World’s pick: 8 GB + 128 GB", page)
                    self.assertIn(f'>{protection}</a>', page)
                    self.assertIn('href="#cw-spec-guide"', page)
                    self.assertNotIn('id="spec-glossary"', page)
                    self.assertNotIn('id="cw-term-dialog"', page)
        unrelated = (PUBLIC / "phones/samsung-galaxy-a55-5g/index.html").read_text()
        self.assertNotIn('id="cw-spec-guide"', unrelated)

    def test_redmi_13_5g_buyer_block_keeps_india_language_parity(self):
        for prefix in ("", "hi/"):
            page = (PUBLIC / f"{prefix}phones/redmi-13-5g/index.html").read_text(encoding="utf-8")
            for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '33 W', '5,030 mAh', '108 MP', '6 GB + 128 GB', '8 GB + 128 GB']:
                self.assertIn(token, page)

    def test_next_model_batch_uses_scoped_controls_and_exact_network(self):
        for prefix in ("", "hi/"):
            lite = (PUBLIC / f"{prefix}phones/oneplus-n6-lite/index.html").read_text(encoding="utf-8")
            identity = lite.split('<p class="cw-final-identity">', 1)[1].split("</p>", 1)[0]
            self.assertIn("4G", identity)
            self.assertNotIn("5G", identity)
            find = (PUBLIC / f"{prefix}phones/oppo-find-x9-5g/index.html").read_text(encoding="utf-8")
            for cue in ("CPH2797", "7,025 mAh", "6,840 mAh"):
                self.assertIn(cue, find)
        redmi = (PUBLIC / "phones/redmi-13-5g/index.html").read_text(encoding="utf-8")
        self.assertNotIn("/assets/phone-illustrations/original-generic-phone.svg", redmi)
        self.assertIn('id="buyer-retailers"', redmi)
        self.assertIn("second SIM position and microSD share a slot", redmi)

    def test_redmi_rollout_uses_exact_variant_sources_and_plain_claims(self):
        for lang in ("", "hi/"):
            p = (PUBLIC / f"{lang}phones/redmi-note-14-5g/index.html").read_text()
            self.assertIn("24094RAD4I", p)
            self.assertIn("6 GB + 128 GB", p)
            self.assertIn("itm11a447d125328", p)
            self.assertIn("45 W", p)
            self.assertNotIn('class="spec-tiles"', p)
            self.assertLess(p.index('id="buyer-variants"'), p.index('id="buyer-retailers"'))
            self.assertLess(p.index('id="buyer-retailers"'), p.index('class="cw-spec-sheet"'))
            self.assertLess(p.index('id="buyer-comparison"'), p.index('id="box-and-protection"'))
            # Hindi pages answer the buyer's questions first.
            (self.assertGreater if lang else self.assertLess)(p.index('id="box-and-protection"'), p.index('id="buyer-faq"'))
            a3 = (PUBLIC / f"{lang}phones/redmi-a3x/index.html").read_text()
            identity = a3.split('class="cw-final-identity"', 1)[1].split('</p>', 1)[0]
            self.assertIn("4G", identity)
            self.assertNotIn("5G", identity)
            self.assertNotIn("IP52", a3)
            self.assertNotIn("/assets/phone-illustrations/original-generic-phone.svg", a3)
        a27 = (PUBLIC / "phones/samsung-galaxy-a27-5g/index.html").read_text()
        self.assertIn("itmd163cb888aa71", a27)
        self.assertIn("samsung-galaxy-a27-5g.jpg", a27)
        self.assertIn("JGBlue1509", a27)

    def test_redmi_a3x_buyer_block_keeps_india_language_parity(self):
        for prefix in ("", "hi/"):
            page = (PUBLIC / f"{prefix}phones/redmi-a3x/index.html").read_text(encoding="utf-8")
            for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '5,000 mAh', '10 W', '4 GB + 128 GB', '90 Hz']:
                self.assertIn(token, page)

    def test_samsung_galaxy_f05_buyer_block_keeps_india_language_parity(self):
        for prefix in ("", "hi/"):
            page = (PUBLIC / f"{prefix}phones/samsung-galaxy-f05/index.html").read_text(encoding="utf-8")
            for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '50 MP', '4 GB + 64 GB', '25 W', '1 TB']:
                self.assertIn(token, page)

    def test_redmi_note_13_5g_buyer_block_keeps_india_language_parity(self):
        for prefix in ("", "hi/"):
            page = (PUBLIC / f"{prefix}phones/redmi-note-13-5g/index.html").read_text(encoding="utf-8")
            for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '120 Hz AMOLED', '8 MP', '256 GB', 'UFS 2.2']:
                self.assertIn(token, page)

    def test_redmi_note_13_pro_5g_buyer_block_keeps_india_language_parity(self):
        for prefix in ("", "hi/"):
            page = (PUBLIC / f"{prefix}phones/redmi-note-13-pro-5g/index.html").read_text(encoding="utf-8")
            for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '200 MP', '67 W', '8 GB + 128 GB', '12 GB + 256 GB']:
                self.assertIn(token, page)

    def test_samsung_galaxy_s24_buyer_block_keeps_india_language_parity(self):
        for prefix in ("", "hi/"):
            page = (PUBLIC / f"{prefix}phones/samsung-galaxy-s24/index.html").read_text(encoding="utf-8")
            for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '167 g', '4,000 mAh', 'SM-S921B', 'SM-S921EZKIINS', '8 GB + 128 GB']:
                self.assertIn(token, page)

    def test_samsung_galaxy_s26_ultra_buyer_block_keeps_india_language_parity(self):
        for prefix in ("", "hi/"):
            page = (PUBLIC / f"{prefix}phones/samsung-galaxy-s26-ultra/index.html").read_text(encoding="utf-8")
            for token in ['id="buyer-verdict"', 'id="buyer-comparison"', 'Privacy Display', '214 g', '12 GB + 256 GB', '16 GB + 1 TB', '167 g']:
                self.assertIn(token, page)

    def test_xiaomi_14_ultra_buyer_block_keeps_india_language_parity(self):
        for prefix in ("", "hi/"):
            page = (PUBLIC / f"{prefix}phones/xiaomi-14-ultra/index.html").read_text(encoding="utf-8")
            for token in ['id="buyer-verdict"', 'id="buyer-comparison"', '75 mm', '120 mm', '16 GB + 512 GB', '90 W', '80 W', '120×']:
                self.assertIn(token, page)

    def test_f70_base_buyer_detail_does_not_confuse_the_pro(self):
        page = (PUBLIC / "phones/new-india-mobiles/samsung-galaxy-f70-5g/index.html").read_text(encoding="utf-8")
        for token in ('id="buyer-verdict"', 'id="buyer-comparison"', 'SM-E176E', '4 GB + 128 GB', '6 GB + 128 GB', 'compatible 25 W charger as sold separately', 'F70 Pro</a> lists 6,000 mAh and 45 W'):
            self.assertIn(token, page)

    def test_market_redmi_redmi_a7_adds_scoped_buyer_help(self):
        page = kept_page('phones/india-market-demand-q3-2026/redmi-redmi-a7/')
        for value in ['id="buyer-verdict"', 'id="buyer-comparison"', 'content="index,follow,', 'Redmi A7']:
            self.assertIn(value, page)

    def test_market_samsung_galaxy_a07_5g_adds_scoped_buyer_help(self):
        page = kept_page('phones/india-market-demand-q3-2026/samsung-galaxy-a07-5g/')
        for value in ['id="buyer-verdict"', 'id="buyer-comparison"', 'content="index,follow,', '6,000 mAh typical', '120 Hz', '6 GB + 128 GB', 'SM-A076B']:
            self.assertIn(value, page)

    def test_market_samsung_galaxy_a17_5g_adds_scoped_buyer_help(self):
        page = kept_page('phones/india-market-demand-q3-2026/samsung-galaxy-a17-5g/')
        for value in ['id="buyer-verdict"', 'id="buyer-comparison"', 'content="index,follow,', '90 Hz', 'A17 5G']:
            self.assertIn(value, page)

    def test_market_samsung_galaxy_a27_5g_adds_scoped_buyer_help(self):
        page = kept_page('phones/india-market-demand-q3-2026/samsung-galaxy-a27-5g/')
        for value in ['id="buyer-verdict"', 'id="buyer-comparison"', 'Super AMOLED', 'A27 5G']:
            self.assertIn(value, page)

    def test_market_vivo_y11_5g_adds_scoped_buyer_help(self):
        page = kept_page('phones/india-market-demand-q3-2026/vivo-y11-5g/')
        for value in ['id="buyer-verdict"', 'id="buyer-comparison"', '6,500 mAh typical', '4 GB + 128 GB']:
            self.assertIn(value, page)

    def test_market_vivo_y21_5g_adds_scoped_buyer_help(self):
        page = kept_page('phones/india-market-demand-q3-2026/vivo-y21-5g/')
        for value in ['id="buyer-verdict"', 'id="buyer-comparison"', '6,500 mAh typical', '44 W', '4 GB + 64 GB']:
            self.assertIn(value, page)

    def test_sales_redmi_redmi_15a_5g_adds_scoped_buyer_help(self):
        page = (PUBLIC / 'phones/india-sales-coverage-2026/redmi-redmi-15a-5g/index.html').read_text(encoding="utf-8")
        for value in ['id="buyer-verdict"', 'id="buyer-comparison"', 'content="index,follow,', '6,300 mAh typical', '6 GB + 128 GB', '15 W in-box charger', '3 GB + 64 GB']:
            self.assertIn(value, page)

    def test_sales_redmi_redmi_a7_adds_scoped_buyer_help(self):
        page = (PUBLIC / 'phones/india-sales-coverage-2026/redmi-redmi-a7/index.html').read_text(encoding="utf-8")
        for value in ['id="buyer-verdict"', 'id="buyer-comparison"', 'content="index,follow,', '3 GB of physical RAM', '120 Hz', '15 W in-box charger', '4 GB + 128 GB']:
            self.assertIn(value, page)

    def test_sales_samsung_galaxy_a07_5g_adds_scoped_buyer_help(self):
        page = (PUBLIC / 'phones/india-sales-coverage-2026/samsung-galaxy-a07-5g/index.html').read_text(encoding="utf-8")
        for value in ['id="buyer-verdict"', 'id="buyer-comparison"', 'content="index,follow,', '6,000 mAh typical', 'HD+ LCD', '4 GB + 128 GB', '6 GB + 128 GB']:
            self.assertIn(value, page)

    def test_sales_samsung_galaxy_a17_5g_adds_scoped_buyer_help(self):
        page = (PUBLIC / 'phones/india-sales-coverage-2026/samsung-galaxy-a17-5g/index.html').read_text(encoding="utf-8")
        for value in ['id="buyer-verdict"', 'id="buyer-comparison"', 'content="index,follow,', 'optical stabilization on the main camera', '90 Hz', '6 GB + 128 GB', '8 GB + 256 GB']:
            self.assertIn(value, page)

    def test_market_poco_x8_5g_makes_variant_scope_clear(self):
        page = (PUBLIC / 'phones/india-market-demand-q3-2026/poco-x8-5g/index.html').read_text(encoding="utf-8")
        for value in ['buyer-verdict', 'buyer-comparison', 'content="index,follow,', '9,000 mAh', '8,340 mAh', '6 GB + 128 GB', '8 GB + 256 GB', '6,550 mAh']:
            self.assertIn(value, page)

    def test_recent_karbonn_rebel_makes_variant_scope_clear(self):
        page = (PUBLIC / 'phones/new-india-mobiles/karbonn-rebel/index.html').read_text(encoding="utf-8")
        for value in ['buyer-verdict', 'buyer-comparison', 'content="index,follow,', '7,000 mAh', '18 W charging', '6,000 mAh', '120 Hz']:
            self.assertIn(value, page)

    def test_recent_karbonn_rebel_pro_makes_variant_scope_clear(self):
        page = (PUBLIC / 'phones/new-india-mobiles/karbonn-rebel-pro/index.html').read_text(encoding="utf-8")
        for value in ['buyer-verdict', 'buyer-comparison', 'content="index,follow,', '120 Hz screen', '20 W charging', '6,000 mAh', 'handset weight confirmed']:
            self.assertIn(value, page)

    def test_recent_motorola_signature_27_makes_variant_scope_clear(self):
        page = (PUBLIC / 'phones/new-india-mobiles/motorola-signature-27/index.html').read_text(encoding="utf-8")
        for value in ['buyer-verdict', 'buyer-comparison', 'index,follow', '7,000 mAh typical', '6,790 mAh rated', '16 GB + 512 GB', '90 W adapter',
                      '₹1,34,999', '₹1,49,999', 'datetime="2026-12-16"']:
            self.assertIn(value, page)

    def test_recent_signature_27_distinguishes_evs_and_sustained_performance(self):
        page = (PUBLIC / "phones/new-india-mobiles/motorola-signature-27/index.html").read_text(encoding="utf-8")
        for value in (
            'id="signature27-standout"', 'id="signature27-performance"',
            "EVS Action Sensor", "40% of peak", "five-minute CPU run",
            "48.1 fps", "Not across the whole screen", "4,340 nits", "3.5× in Portrait",
            "Coupon World did not perform these tests",
            "https://www.91mobiles.com/reviews/motorola-signature-27-review/",
        ):
            self.assertIn(value, page)
        self.assertNotIn("independent performance results and current retailer offers remain unverified", page)
        self.assertNotIn("3.5× optical zoom", page)

    def test_signature_27_quick_links_and_expandable_tests(self):
        page = (PUBLIC / "phones/new-india-mobiles/motorola-signature-27/index.html").read_text(encoding="utf-8")
        for target in ("signature27-standout", "signature27-performance", "buyer-variants", "signature27-price"):
            self.assertEqual(page.count(f'id="{target}"'), 1)
            self.assertIn(f'href="#{target}"', page)
        self.assertIn("<summary>See benchmark, gaming and heating results</summary>", page)
        self.assertNotIn("Current price unavailable", page)
        self.assertNotIn("We do not have a verified checkout price", page)

    def test_signature_27_scopes_offer_stock_and_charge_times(self):
        page = (PUBLIC / "phones/new-india-mobiles/motorola-signature-27/index.html").read_text(encoding="utf-8")
        for value in (
            "Capulet Olive · 16 December", "₹1,49,999 listed; out of stock at this check",
            "itme2cec6a54a936", "not a live price or a stock check for every colour or PIN code",
            "could not confirm the reported ₹14,000 card offer",
            "60 minutes from 0% to 100%", "50 minutes from 20% to 100% with Charge Boost off",
            "claim is for markets outside India", "minimum guaranteed capacity under controlled conditions",
        ):
            self.assertIn(value, page)
        for unsupported in ("₹99,999", "₹1,20,999", "the 256 GB listing also showed"):
            self.assertNotIn(unsupported, page)

    def test_signature_27_answers_each_question_once(self):
        from html import escape
        from python.phone_final_premium import S27_CORE
        from python.signature27_page import DESCRIPTION, FAQ, SPECS, TITLE
        page = (PUBLIC / "phones/new-india-mobiles/motorola-signature-27/index.html").read_text(encoding="utf-8")
        questions = [question for question, _ in FAQ]
        labels = [row[1] for row in SPECS]
        self.assertEqual(len(questions), len(set(questions)))
        self.assertEqual(len(labels), len(set(labels)))
        self.assertEqual(len(S27_CORE), 6)
        for i, (question, answer) in enumerate(FAQ):
            expected = "summary" if i in S27_CORE else "h3"
            self.assertEqual(page.count(f"<{expected}>{escape(question)}</{expected}>"), 1, question)
            self.assertIn(f"<p>{escape(answer)}</p>", page)
        for _, label, value, _, _ in SPECS:
            self.assertEqual(page.count(f"<span>{escape(label)}</span>"), 1, label)
            self.assertIn(escape(value), page)
        self.assertEqual(page.count('"@type": "FAQPage"'), 1)
        self.assertNotIn('"@type": "Offer"', page)
        self.assertLessEqual(len(TITLE), 65)
        self.assertLessEqual(len(DESCRIPTION), 160)

    def test_remaining_market_apple_iphone_17(self):
        page = kept_page('phones/india-market-demand-q3-2026/apple-iphone-17/')
        for value in ('up to 120 Hz', 'id="buyer-comparison"', 'https://support.apple.com/en-in/125089'):
            self.assertIn(value, page)

    def test_remaining_market_redmi_redmi_15a_5g(self):
        page = kept_page('phones/india-market-demand-q3-2026/redmi-redmi-15a-5g/')
        for value in ('six years of security updates', 'content="index,follow,', 'https://www.mi.com/in/product/redmi-15a-5g/specs/'):
            self.assertIn(value, page)

    def test_remaining_sales_oppo_a6x_5g(self):
        page = kept_page('phones/india-sales-coverage-2026/oppo-a6x-5g/')
        for value in ('6,335', 'id="buyer-comparison"', 'https://www.oppo.com/in/smartphones/series-a/a6x-5g/specs/'):
            self.assertIn(value, page)

    def test_remaining_recent_realme_p4s_lite(self):
        page = (PUBLIC / 'phones/new-india-mobiles/realme-p4s-lite/index.html').read_text(encoding="utf-8")
        for value in ('6,820 mAh rated', 'content="index,follow,', 'id="buyer-comparison"', 'https://www.realme.com/in/realme-p4s-lite/specs', 'https://infinixmobiles.in/products/smart-20'):
            self.assertIn(value, page)

    def test_oneplus_12_buying_guide_keeps_india_zooms_and_variants_distinct(self):
        for prefix in ("", "hi/"):
            page = (PUBLIC / f"{prefix}phones/oneplus-12/index.html").read_text(encoding="utf-8")
            for item in ('id="buyer-verdict"', 'id="buyer-comparison"', "3×", "6×", "220 g" if not prefix else "220 ग्राम", "206 g" if not prefix else "206 ग्राम", "16 GB + 512 GB",
                         "https://www.oneplus.in/12/specs", "https://www.oneplus.in/13r/specs", "https://www.oneplus.in/13/specs",
                         f'/{prefix}phones/oneplus-13r/', f'/{prefix}phones/oneplus-13/'):
                self.assertIn(item, page)
            self.assertEqual(page.count('id="buyer-verdict"'), 1)
            self.assertEqual(page.count('id="buyer-comparison"'), 1)

    def test_redmi_note_14_buyer_guide_uses_exact_india_oem_sources(self):
        page = (PUBLIC / "phones/redmi-note-14-5g/index.html").read_text(encoding="utf-8")
        for v in ('id="buyer-comparison"', "Sony LYT-600", "2× in-sensor zoom", "IP64", "IP68",
                  "8 GB + 128 GB", "8 GB + 256 GB", "mi.com/in/product/redmi-note-14-pro-5g/specs/"):
            self.assertIn(v, page)
        self.assertNotIn('href="/phones/redmi-note-14-pro-5g/"', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_galaxy_more_scope_keeps_model_identity_and_retail_before_specs(self):
        for lang, model, marker in (("", "f05", "India 4G model"),
                                    ("hi/", "f05", "भारत का 4G मॉडल"),
                                    ("hi/", "a56-5g", "SM-A566E"),
                                    ("", "a57-5g", "Exynos 1680"),
                                    ("", "f36-5g", "Exynos 1380"),
                                    ("hi/", "f70-pro-5g", "SM-E476B"),
                                    ("", "f70e-5g", "Dimensity 6300")):
            p = PUBLIC / f"{lang}phones/samsung-galaxy-{model}/index.html"
            page = p.read_text(encoding="utf-8")
            self.assertIn(marker,page)
            self.assertLess(page.index('id="buyer-retailers"'),page.index('class="cw-spec-sheet"'))
            self.assertLess(page.index('id="buyer-comparison"'),page.index('id="box-and-protection"'))
            self.assertNotIn('"@type": "Offer"',page)
            self.assertNotIn("/assets/phone-illustrations/original-generic-phone.svg",page)
            if model=="a57-5g":
                self.assertIn("Galaxy_A57_back.jpg",page)
                self.assertIn("Maksdroider",page)

    def test_galaxy_f36_guide_does_not_confuse_charging_or_main_camera(self):
        page = (PUBLIC / "phones/samsung-galaxy-f36-5g/index.html").read_text(encoding="utf-8")
        for v in ('id="buyer-comparison"', "50 MP", "6 GB or 8 GB + 128 GB", "8 GB + 256 GB",
                  "25 W", "45 W", "120 Hz Super AMOLED", "six years of security updates"):
            self.assertIn(v, page)
        self.assertIn('href="/phones/samsung-galaxy-a36-5g/"', page)
        self.assertIn('href="/phones/samsung-galaxy-f70e-5g/"', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_galaxy_f70e_guide_explains_ip54_and_two_ram_options(self):
        page = (PUBLIC / "phones/samsung-galaxy-f70e-5g/index.html").read_text(encoding="utf-8")
        for v in ('id="buyer-comparison"', "6,000 mAh typical", "4 GB + 128 GB",
                  "6 GB + 128 GB", "IP54", "not immersion"):
            self.assertIn(v, page)
        self.assertIn('href="/phones/samsung-galaxy-f36-5g/"', page)
        self.assertIn('href="/phones/under-15000/iqoo-z10-lite-5g/"', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_vivo_t4x_guide_keeps_rated_and_typical_distinct(self):
        page = (PUBLIC / "phones/vivo-t4x-5g/index.html").read_text(encoding="utf-8")
        for v in ('id="buyer-comparison"', "6,500 mAh typical", "6,360 mAh rated", "44 W",
                  "4K recording at 30 fps", "LCD, not AMOLED", "8 GB + 256 GB"):
            self.assertIn(v, page)
        self.assertIn('href="/phones/redmi-note-14-5g/"', page)
        self.assertIn('href="/phones/under-15000/iqoo-z10-lite-5g/"', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_poco_x7_pro_buyer_guide_distinguishes_india_and_global_capacity(self):
        page = (PUBLIC / "phones/poco-x7-pro/index.html").read_text(encoding="utf-8")
        for v in ('id="buyer-comparison"', "6,550 mAh typical", "6,410 mAh rated", "6,000 mAh typical",
                  "8 GB + 256 GB", "12 GB + 256 GB", "itm8fdd9bc638443"):
            self.assertIn(v, page)
        self.assertIn('href="/phones/iqoo-neo-10/"', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_galaxy_f70_pro_keeps_camera_resolutions_and_ip_uncertainty_separate(self):
        page = (PUBLIC / "phones/samsung-galaxy-f70-pro-5g/index.html").read_text(encoding="utf-8")
        for v in ('id="buyer-comparison"', "50 MP + 5 MP + 2 MP", "5,830 mAh rated",
                  "6,000 mAh typical", "45 W", "8 GB + 256 GB", "do not assign an IP rating"):
            self.assertIn(v, page)
        self.assertIn('href="/phones/samsung-galaxy-f70e-5g/"', page)
        self.assertNotIn("✓ IP54 rated", page)
        self.assertNotIn("✓ IP64 rated", page)
        self.assertIn("neither is confirmed for this variant", page)
        hi = (PUBLIC / "hi/phones/samsung-galaxy-f70-pro-5g/index.html").read_text(encoding="utf-8")
        self.assertNotIn("✓ IP54 रेटिंग", hi)
        self.assertNotIn("✓ IP64 रेटिंग", hi)
        verified = (PUBLIC / "phones/samsung-galaxy-f70e-5g/index.html").read_text(encoding="utf-8")
        self.assertIn("✓ IP54 rated", verified)
        self.assertNotIn('"@type": "Offer"', page)

    def test_galaxy_m17_buying_guide_distinguishes_m17e_and_hybrid_slot(self):
        page = (PUBLIC / "phones/samsung-galaxy-m17-5g/index.html").read_text(encoding="utf-8")
        for text in ('id="buyer-comparison"', "5 MP (f/2.2)", "Six generations of OS upgrades",
                     "30 September 2031", "4 GB + 128 GB", "8 GB + 128 GB",
                     "A memory card takes the second SIM slot.",
                     'href="/phones/samsung-galaxy-m17e-5g/"'):
            self.assertIn(text, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_galaxy_m17e_buyer_guide_separates_refresh_panel_and_ois(self):
        page = (PUBLIC / "phones/samsung-galaxy-m17e-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '6,000 mAh typical', '120 Hz', 'HD+ PLS LCD',
                      'no optical stabilisation', 'a depth camera', 'six generations of OS upgrades',
                      '4 GB + 128 GB', '6 GB + 128 GB', 'href="/phones/samsung-galaxy-m17-5g/"'):
            self.assertIn(value, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_galaxy_m_and_s_releases_keep_variant_and_source_controls(self):
        from python.phone_final_galaxy_ms import ROUTES
        self.assertEqual(len(ROUTES), 10)
        for route, (model, hindi) in ROUTES.items():
            with self.subTest(route=route):
                page = (PUBLIC / route / "index.html").read_text(encoding="utf-8")
                self.assertEqual(page.count('id="buyer-verdict"'), 1)
                self.assertEqual(page.count('id="buyer-faq"'), 1)
                self.assertLess(page.index('id="buyer-retailers"'), page.index('class="cw-spec-sheet"'))
                self.assertLess(page.index('id="buyer-comparison"'), page.index('id="box-and-protection"'))
                self.assertIn('<details class="cw-final-section"><summary>', page)
                self.assertIn('guru07cc-21', page)
                self.assertNotIn('original-generic-phone.svg', page)
                if model == 's24':
                    self.assertIn('SM-S921B / SM-S921E', page)
                    self.assertIn('SM-S921EZKIINS', page)
                    if not hindi:
                        self.assertIn('/assets/phone-photos/samsung-galaxy-s24.jpg', page)
                        self.assertIn('Vis M</a>', page)
                if model == 'm17e-5g':
                    self.assertIn('https://www.flipkart.com/samsung-galaxy-m17e-blitz-blue-128-gb/p/itm673a019f689ae">', page)
                    self.assertRegex(page, r'itm673a019f689ae">[^<]*6 GB \+ 128 GB')
                if model == 'm47-5g':
                    self.assertIn('<strong>IP64:</strong>', page)
                    self.assertIn('galaxy-phone-water-resistance/', page)

    def test_galaxy_and_vivo_rollout_preserves_buyer_controls_and_model_boundaries(self):
        from python.phone_final_vivo_galaxy import ROUTES
        self.assertEqual(len(ROUTES), 10)
        for route, (model, hindi) in ROUTES.items():
            with self.subTest(route=route):
                page = (PUBLIC / route / "index.html").read_text(encoding="utf-8")
                self.assertEqual(page.count('id="buyer-verdict"'), 1)
                self.assertEqual(page.count('id="buyer-faq"'), 1)
                self.assertLess(page.index('id="buyer-retailers"'), page.index('class="cw-spec-sheet"'))
                self.assertLess(page.index('id="buyer-comparison"'), page.index('id="box-and-protection"'))
                self.assertIn('<details class="cw-final-section"><summary>', page)
                self.assertIn('guru07cc-21', page)
                self.assertNotIn('original-generic-phone.svg', page)
                if model == 's26-ultra':
                    self.assertIn('SM-S948B', page)
                    self.assertIn('Privacy Display', page)
                    if not hindi:
                        self.assertIn('/assets/phone-photos/samsung-galaxy-s26-ultra.jpg', page)
                        self.assertIn('เวียร์</a>', page)
                if model == 'vivo-t5-pro-5g':
                    self.assertIn('Snapdragon 7s Gen 4', page)
                    self.assertIn('9,020 mAh', page)
                if model == 'vivo-t5x-5g':
                    self.assertIn('Dimensity 7400-Turbo', page)
                    self.assertIn('<strong>IP68 / IP69:</strong>', page)

    def test_last_six_model_pages_preserve_scoped_buyer_controls(self):
        from python.phone_final_last_models import ROUTES, MI_SUPPORT, VIVO_STORE
        self.assertEqual(len(ROUTES), 6)
        for route, (model, hindi) in ROUTES.items():
            with self.subTest(route=route):
                page = (PUBLIC / route / "index.html").read_text(encoding="utf-8")
                self.assertEqual(page.count('id="buyer-verdict"'), 1)
                self.assertEqual(page.count('id="buyer-faq"'), 1)
                self.assertLess(page.index('id="buyer-retailers"'), page.index('class="cw-spec-sheet"'))
                self.assertLess(page.index('id="buyer-comparison"'), page.index('id="box-and-protection"'))
                self.assertIn('<details class="cw-final-section"><summary>', page)
                self.assertNotIn('original-generic-phone.svg', page)
                if model == 'vivo-v60':
                    self.assertIn('चार साल OS अपडेट और छह साल सिक्योरिटी सपोर्ट', page)
                    self.assertNotIn('OS अपग्रेड का वादा।', page)
                    self.assertNotIn('सिक्योरिटी अपडेट: six साल', page)
                if model == 'vivo-x500-pro':
                    self.assertIn(VIVO_STORE, page)
                    self.assertIn('<time datetime="2026-12-04">4 Dec 2026</time>', page)
                    self.assertLess(page.index(VIVO_STORE, page.index('id="buyer-retailers"')),
                                    page.index("Saved vivo India e-store price"))
                    self.assertIn('Search Amazon', page)
                    self.assertNotIn('India variant and price', page)
                if model == 'vivo-x200-pro' and not hindi:
                    self.assertIn('/assets/phone-photos/vivo-x200-pro.jpg', page)
                    self.assertIn('Blue model, rear view by X-SHLIED', page)
                if model == 'xiaomi-14-ultra':
                    self.assertIn(MI_SUPPORT, page)
                    self.assertNotIn('fonearena.com', page)

    def test_galaxy_a_rollout_keeps_full_specs_behind_a_native_control(self):
        cases = (("hi/", "27", "SM-A276B"), ("", "35", "Exynos 1380"),
                 ("hi/", "36", "Snapdragon 6 Gen 3"), ("", "37", "1.5 metres"),
                 ("hi/", "55", "Exynos 1480"), ("", "56", "Exynos 1580"))
        for lang, model, anchor in cases:
            path = PUBLIC / f"{lang}phones/samsung-galaxy-a{model}-5g/index.html"
            page = path.read_text(encoding="utf-8")
            self.assertIn(anchor, page)
            self.assertEqual(page.count('id="buyer-verdict"'), 1)
            self.assertLess(page.index('id="buyer-retailers"'), page.index('class="cw-spec-sheet"'))
            self.assertLess(page.index('id="buyer-comparison"'), page.index('id="box-and-protection"'))
            self.assertNotIn('class="spec-tiles"', page)
            self.assertIn('<details class="cw-final-section"><summary>', page)
            if not lang:
                self.assertIn(f'/assets/phone-photos/samsung-galaxy-a{model}-5g.jpg',page)
            self.assertNotIn('"@type": "Offer"',page)

    def test_galaxy_a35_buyer_guide_sets_hybrid_slot_and_software_tradeoffs(self):
        page = (PUBLIC / "phones/samsung-galaxy-a35-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', 'MicroSD up to 1 TB', '8 MP ultrawide',
                      '8 GB + 256 GB', 'sold separately', 'not from the day you buy it',
                      'href="/phones/samsung-galaxy-a36-5g/"', 'href="/phones/samsung-galaxy-a55-5g/"'):
            self.assertIn(value, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_galaxy_a27_guide_preserves_exact_variants_and_rated_battery(self):
        page = (PUBLIC / "phones/samsung-galaxy-a27-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', 'MicroSD up to 2 TB', '4,860 mAh rated minimum',
                      'initial global launch', '6 GB + 128 GB', '8 GB + 256 GB',
                      'href="/phones/samsung-galaxy-a36-5g/"', 'href="/phones/samsung-galaxy-a35-5g/"',
                      'Samsung+Galaxy+A27+5G+8GB+RAM+256GB+storage', 'creativecommons.org/licenses/by/4.0'):
            self.assertIn(value, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_galaxy_a37_has_confirmed_chip_and_preserves_india_sources(self):
        page = (PUBLIC / "phones/samsung-galaxy-a37-5g/index.html").read_text(encoding="utf-8")
        hindi = (PUBLIC / "hi/phones/samsung-galaxy-a37-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', 'Samsung Exynos 1480', 'CPU clock', '8 GB + 256 GB',
                      '12 GB + 256 GB', 'Interim_Report.pdf#page=174', 'Coupon World original photo',
                      'src="/assets/phone-photos/samsung-galaxy-a37-5g.jpg"',
                      'href="/phones/samsung-galaxy-a36-5g/"'):
            self.assertIn(value, page)
        self.assertIn('Samsung Exynos 1480', hindi)
        self.assertNotIn('chip name not confirmed', page)
        self.assertNotIn('चिपसेट का नाम पक्का नहीं', hindi)
        self.assertNotIn('"@type": "Offer"', page)

    def test_galaxy_a57_buyer_guide_keeps_india_configuration_links_and_photo(self):
        page = (PUBLIC / "phones/samsung-galaxy-a57-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '179 g', '12 MP ultrawide', '8 GB + 256 GB',
                      '12 GB + 256 GB', 'href="/phones/samsung-galaxy-a37-5g/"',
                      'Samsung+Galaxy+A57+5G+12GB+RAM+256GB+storage', 'creativecommons.org/licenses/by/4.0'):
            self.assertIn(value, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_realme_p4_lite_5g_guide_uses_exact_india_model(self):
        page = (PUBLIC / "phones/realme-p4-lite-5g/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '7,000 mAh typical', '6,820 mAh rated',
                      'up to 144 Hz', 'eMMC 5.1', '4 GB + 64 GB', '6 GB + 128 GB',
                      'href="/phones/under-15000/iqoo-z10-lite-5g/"',
                      'https://www.realme.com/in/realme-p4-lite-5g/specs'):
            self.assertIn(value, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_iqoo_13_buyer_guide_uses_india_capacity_and_separates_refresh_from_frame_rate(self):
        page = (PUBLIC / "phones/iqoo-13/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '3168 × 1440', 'dedicated 2×', '6,000 mAh',
                      '213 g', '7,000 mAh typical India battery', 'frame interpolation separately', '16 GB + 512 GB',
                      'href="/phones/iqoo-neo-10/"', 'https://shop.iqoo.com/in/product/2052'):
            self.assertIn(value, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_motorola_edge_60_fusion_buyer_guide_keeps_india_storage_distinction(self):
        page = (PUBLIC / "phones/motorola-edge-60-fusion/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '2712 × 1220', '5,500 mAh', 'no NFC',
                      'RAM Boost', 'portable storage for media files', '12 GB + 256 GB',
                      'href="/phones/samsung-galaxy-a36-5g/"'):
            self.assertIn(value, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_motorola_signature_guide_stays_distinct_from_signature_27(self):
        page = (PUBLIC / "phones/motorola-signature/index.html").read_text(encoding="utf-8")
        for value in ('id="buyer-comparison"', '3× optical', '100× zoom number is not optical',
                      '90 W wired', '50 W wireless', '186 g', '16 GB + 1 TB',
                      'href="/phones/new-india-mobiles/motorola-signature-27/"'):
            self.assertIn(value, page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_four_scoped_buying_guides_compare_existing_phones(self):
        wanted = {
            "oneplus-13": ("OnePlus 12", "OPPO Find X9 5G", "Snapdragon 8 Elite"),
            "samsung-galaxy-a56-5g": ("Galaxy A36 5G", "Galaxy A55 5G", "12 MP ultrawide"),
            "oppo-find-x9-5g": ("OnePlus 13", "OPPO Reno16 5G", "7,025 mAh"),
            "india-market-demand-q3-2026/oppo-reno16-5g": ("OPPO Find X9 5G", "Galaxy A56 5G", "6,490 mAh rated"),
        }
        for slug, (rival_a, rival_b, evidence) in wanted.items():
            with self.subTest(slug=slug):
                route = "phones/" + slug + "/"
                page = (PUBLIC / route / "index.html").read_text(encoding="utf-8")
                self.assertLess(page.index('id="buyer-verdict"'), page.index('id="buyer-comparison"'))
                if slug in {"oneplus-13", "oppo-find-x9-5g", "samsung-galaxy-a56-5g"}:
                    self.assertLess(page.index('id="specifications"'), page.index('id="buyer-comparison"'))
                else:
                    self.assertLess(page.index('id="buyer-comparison"'), page.index('id="buyer-variants"'))
                self.assertLess(page.index('id="buyer-variants"'), page.index('id="specifications"'))
                comparison = page.split('id="buyer-comparison"', 1)[1].split("</section>", 1)[0]
                if slug == "samsung-galaxy-a56-5g":
                    self.assertIn('href="/phones/samsung-galaxy-a36-5g/"',comparison)
                    self.assertIn('href="/phones/samsung-galaxy-a55-5g/"',comparison)
                    self.assertIn('https://www.samsung.com/in/smartphones/galaxy-a/',comparison)
                source_label = ("Specifications" if slug == "oppo-find-x9-5g" else
                                "Original source" if slug == "samsung-galaxy-a56-5g" else "India specification source")
                for wanted_text in (rival_a, rival_b, source_label):
                    self.assertIn(wanted_text, comparison)
                self.assertIn(evidence, page)
                faq_anchor = 'id="buyer-faq"' if slug in {"oneplus-13", "oppo-find-x9-5g", "samsung-galaxy-a56-5g"} else "<h2>Buyer FAQ</h2>"
                faq = page.split(faq_anchor, 1)[1].split("</section>", 1)[0]
                self.assertEqual(faq.count("<summary>"), 3)
                self.assertNotIn("FAQPage", page)
                self.assertNotIn('"@type": "Offer"', page)
                self.assertIn(f'rel="canonical" href="https://coupon-world.in/{route}"', page)
                if slug == "oppo-find-x9-5g":
                    self.assertIn("This page shows no prices or stock claims.", page)
                    self.assertNotIn("Check today’s price and stock", page)
                if slug.endswith("oppo-reno16-5g"):
                    for existing in ("6700 mAh typical", "Omdia India Q3 2026 report",
                                     'name="robots" content="index,follow,'):
                        self.assertIn(existing, page)

    def test_six_more_guides_keep_exact_model_scope(self):
        for slug, marker, cue in (
            ("new-india-mobiles/oppo-f35-5g", "CPH2931", "expandable storage"),
            ("new-india-mobiles/oppo-f35-pro-5g", "CPH2829", "ultrawide"),
            ("iqoo-neo-10", "7,000 mAh", "bypass charging"),
            ("samsung-galaxy-a36-5g", "31 March 2031", "8 MP"),
            ("under-15000/lava-virat-v1-pro-5g", "LXX527", "HD+"),
        ):
            with self.subTest(slug=slug):
                page = (PUBLIC / "phones" / slug / "index.html").read_text(encoding="utf-8")
                self.assertLess(page.index('id="buyer-verdict"'), page.index('id="buyer-comparison"'))
                if slug in {"under-15000/lava-virat-v1-pro-5g", "iqoo-neo-10", "samsung-galaxy-a36-5g"}:
                    self.assertLess(page.index('id="specifications"'), page.index('id="buyer-comparison"'))
                else:
                    self.assertLess(page.index('id="buyer-comparison"'), page.index('id="specifications"'))
                self.assertIn(marker, page)
                self.assertIn(cue, page)
                self.assertNotIn('"@type": "Offer"', page)
        nord = (PUBLIC / "phones/oneplus-nord-4/index.html").read_text(encoding="utf-8")
        self.assertIn('id="nord4-rivals"', nord)
        self.assertIn("Which one is right for you?", nord)
        self.assertIn("The manufacturer specification is global", nord)

    def test_buyer_pages_keep_source_links_for_exact_variants(self):
        for slug, anchor in (("samsung-galaxy-a56-5g", "variant-12-256"),
                             ("oneplus-13", "variant-24-1024"),
                             ("oneplus-13r", "variant-12-256"),
                             ("samsung-galaxy-a36-5g", "variant-8-128")):
            page = (PUBLIC / "phones" / slug / "index.html").read_text(encoding="utf-8")
            row = page.split(f'id="{anchor}"', 1)[1].split("</li>", 1)[0]
            self.assertIn("Manufacturer India source", row, slug)
            self.assertIn("Open in comparison tool", row, slug)

    def test_navigation_and_sitemap_include_research_hub(self):
        homepage = (PUBLIC / "index.html").read_text(encoding="utf-8")
        self.assertGreaterEqual(homepage.count('href="/phones/"'), 3)
        # Internal planning lists were merged into the one list of all phones.
        self.assertGreaterEqual(homepage.count('href="/phones/all/"'), 1)
        self.assertIn(SITE + "/phones/all/", self.sitemap)
        self.assertNotIn(SITE + "/seo/india-smartphone-search-demand.html", self.sitemap)
        self.assertIn('href="/phones/under-25000/"', homepage)
        self.assertIn('href="/compare/"', homepage)
        # The market-signal hub is one additional curated research collection;
        # its ten noindex model-intake details do not enter the sitemap.
        market = SITE + HUB + "india-market-demand-q3-2026/"
        self.assertNotIn(market, self.sitemap)
        # Preserve the original 50 models + two hubs, and strictly
        # reconcile the independent source-reviewed under-25k SEO layer.
        expected_under25 = {SITE + UNDER25_EN}
        actual_under25 = {url for url in self.sitemap if url.startswith(SITE + UNDER25_EN)}
        self.assertEqual(actual_under25, expected_under25)
        shortlist = json.loads((ROOT / "data/under_15000_current_research.json").read_text(encoding="utf-8"))
        audited = json.loads((PUBLIC / "data/india_18_budget_phone_research.json").read_text(encoding="utf-8"))
        under15 = SITE + "/phones/under-15000/"
        expected_under15 = {under15}  # /compare/ is noindex: its table already sits on the hub (crawl_focus)
        expected_under15.update(f"{under15}{model['route']}/" for model in shortlist["models"])
        expected_under15.update(SITE + model["detail_url"] for model in audited["model_cards"]
                                if model["detail_url"].startswith("/phones/under-15000/"))
        self.assertEqual({url for url in self.sitemap if url.startswith(under15)}, expected_under15)
        self.assertEqual(
            len([url for url in self.sitemap if url.startswith(SITE + HUB) and not url.startswith(under15)]),
            len(self.selected) + 10 + len(intake.load()) + len(fact_pages(PUBLIC)) + len(expected_under25) + len(released(self.sitemap)),  # Motorola Signature 27 + 3 vivo Y best-seller details
        )
        self.assertTrue(all(url.removeprefix(SITE) in released(self.sitemap) for url in self.sitemap if url.startswith(market) and url != market))
        self.assertNotIn(SITE + "/phones/india-sales-coverage-2026/", self.sitemap)
        self.assertIn(SITE + "/phones/new-india-mobiles/", self.sitemap)
        from python.india_missing_eight_pages import INDEXABLE_KEYS, _route as coverage_route
        allowed = {SITE + "/phones/india-sales-coverage-2026/"} | {SITE + coverage_route(k) for k in INDEXABLE_KEYS}
        self.assertFalse(any(url.startswith(SITE + "/phones/india-sales-coverage-2026/") and url not in allowed and url.removeprefix(SITE) not in released(self.sitemap) for url in self.sitemap))

    def test_outdated_thin_mobile_page_consolidates_into_real_guide(self):
        old_url = SITE + "/seo/best-mobile-under-15000.html"
        target_url = SITE + "/seo/phones-under-15000.html"
        self.assertIn('content="0; url=/phones/under-15000/"', (PUBLIC / "seo/best-mobile-under-15000.html").read_text(encoding="utf-8"))
        self.assertNotIn(old_url, self.sitemap)
        self.assertIn(target_url, self.sitemap)
        self.assertTrue((PUBLIC / "seo/phones-under-15000.html").is_file())

    def test_no_unreviewed_records_silently_get_seo_pages(self):
        allowed = {slug_for(card) for card in self.selected}
        produced = {p.name for p in (PUBLIC / "phones").iterdir() if p.is_dir()}
        self.assertEqual(produced, allowed | {"india-market-demand-q3-2026", "india-sales-coverage-2026", "new-india-mobiles", "motorola-signature-27", "under-25000", "under-15000", "upcoming-india", "vivo-x500-pro", "iphone-18-pro", "all"} | {intake.slug(e["name"]) for e in intake.load()} | {r.split("/")[2] for r in fact_pages(PUBLIC)})
        for page in (PUBLIC / "phones" / "india-market-demand-q3-2026").glob("*/index.html"):
            route = f"/phones/india-market-demand-q3-2026/{page.parent.name}/"
            wanted = "index,follow," if route in released(self.sitemap) else 'noindex,follow"'
            self.assertIn('name="robots" content="' + wanted, page.read_text(encoding="utf-8"))
        self.assertFalse((PUBLIC / "phones" / "infinix-hot-11" / "index.html").exists())  # no figures, no page
        signature = PUBLIC / "phones" / "motorola-signature-27" / "index.html"
        self.assertIn('name="robots" content="noindex,follow"', signature.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

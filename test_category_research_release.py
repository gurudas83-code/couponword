#!/usr/bin/env python3
"""Release regression for accessories and TVs without weakening phone gates."""
from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from python.category_research_pages import hub_html, load_checked_records, publish_category_research_pages

ROOT = Path(__file__).resolve().parent


class CategoryResearchReleaseTests(unittest.TestCase):
    def test_source_counts_identity_and_strict_commerce_separation(self):
        data = load_checked_records()
        self.assertEqual(data["mode"], "CATEGORY_RESEARCH_ONLY")
        items = data["records"]
        self.assertEqual(len(items), 8)
        self.assertEqual(sum(r["category"] == "accessories" for r in items), 4)
        self.assertEqual(sum(r["category"] == "tvs" for r in items), 4)
        self.assertEqual(sum(len(r["specifications"]) for r in items), 56)
        self.assertEqual(len({(r["category"], r["slug"]) for r in items}), len(items))
        for row in items:
            self.assertEqual(row["review_status"], "MANUFACTURER_SOURCE_REVIEWED_MODEL")
            self.assertGreaterEqual(len(row["specifications"]), 5)
            self.assertTrue(all(f["source_url"] == row["source_url"] for f in row["specifications"]))
            for key in ("price", "mrp", "availability", "rating", "stock", "affiliate_url",
                        "performance_score", "purchase_cta_eligible"):
                self.assertNotIn(key, row)

    def test_exact_size_protocol_and_limitations(self):
        rows = {row["slug"]: row for row in load_checked_records()["records"]}
        def facts(slug):
            return " ".join(f["value"] for f in rows[slug]["specifications"])
        self.assertIn("50 Hz", facts("sony-k-43s20-bravia-2"))
        self.assertIn("1920 × 1080", facts("xiaomi-tv-a-2025-43"))
        self.assertIn("60 Hz", facts("lg-43ut80506la"))
        self.assertIn("PD 3.0 PPS", facts("samsung-ep-t2510-25w"))
        self.assertIn("Sold separately", facts("apple-20w-usb-c-adapter"))
        self.assertIn("55-inch", rows["tcl-c655-43"]["decision_note"])
        self.assertIn("not the case", rows["oneplus-buds-3"]["compatibility_caution"])

    def test_pages_and_canonical_sitemap_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sitemap_root = ET.Element("{http://www.sitemaps.org/schemas/sitemap/0.9}urlset")
            ET.ElementTree(sitemap_root).write(root / "sitemap.xml", encoding="utf-8")
            urls = publish_category_research_pages(root)
            self.assertEqual(len(urls), 10)
            self.assertEqual(len(set(urls)), len(urls))
            sitemap = (root / "sitemap.xml").read_text(encoding="utf-8")
            for category in ("accessories", "tvs"):
                hub = root / category / "index.html"
                html = hub.read_text(encoding="utf-8")
                self.assertIn('id="cr-filters"', html)
                self.assertIn('id="cr-comparison"', html)
                self.assertEqual(html.count('data-model="'), 4)
                self.assertIn('/assets/category-research.js', html)
                payload = re.search(r'<script type="application/json" id="cr-payload">(.*?)</script>', html, re.S)
                self.assertIsNotNone(payload)
                self.assertEqual(len(json.loads(payload.group(1))["records"]), 4)
                self.assertIn(f"https://coupon-world.in/{category}/", sitemap)
                for row in load_checked_records()["records"]:
                    if row["category"] != category:
                        continue
                    route = f"{category}/{row['slug']}/"
                    page = (root / route / "index.html").read_text(encoding="utf-8")
                    self.assertIn(f"https://coupon-world.in/{route}", page)
                    self.assertIn(f"https://coupon-world.in/{route}", sitemap)
                    self.assertEqual(page.count("Maker source"), len(row["specifications"]))
                    self.assertIn("Not yet verified", page)
                    self.assertIn("No", page)
                    self.assertNotIn('"@type": "Product"', page)
                    self.assertNotIn('"@type": "Offer"', page)
                    self.assertNotIn('class="shop-button"', page)
                    self.assertNotIn('class="purchase-cta"', page)

    def test_accessory_briefs_and_calculator_have_static_fallback(self):
        data = load_checked_records()
        category = "accessories"
        hub = hub_html(category, data["categories"][category],
                       [r for r in data["records"] if r["category"] == category])
        for anchor in ("charger-guide", "earbud-guide", "power-bank-guide"):
            self.assertIn(f'href="#{anchor}"', hub)
            self.assertEqual(hub.count(f'id="{anchor}"'), 1)
        for domain in ("www.usb.org", "support.apple.com", "support.google.com",
                       "www.bis.gov.in", "www.iata.org", "www.mi.com", "www.oneplus.in"):
            self.assertIn(f'https://{domain}/', hub)
        self.assertIn('id="ax-wh-form" hidden', hub)
        self.assertIn("Wh = mAh × nominal cell voltage ÷ 1,000.", hub)
        self.assertIn("<strong>74 Wh</strong>", hub)
        self.assertIn('href="/accessories/earbuds-20/"', hub)
        self.assertNotIn('"@type": "Product"', hub)
        self.assertNotIn('"@type": "Offer"', hub)

    def test_homepage_category_navigation_without_phone_contract_change(self):
        homepage = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="mobileResearchSearch"', homepage)
        self.assertIn('id="researchCategories"', homepage)
        self.assertIn('href="/phones/"', homepage)
        self.assertIn('href="/accessories/"', homepage)
        self.assertIn('href="/tvs/"', homepage)
        self.assertIn('0% ranking weight', (ROOT / "reports" / "release_readiness_20261104.md").read_text(encoding="utf-8"))


class TvBuyerBoxTests(unittest.TestCase):
    """Every TV page: the same boxes in English and Hindi, and a chain that reaches every TV."""
    @classmethod
    def setUpClass(cls):
        from python import tv_buyer_boxes as boxes
        cls.boxes, cls.tvs = boxes, boxes.all_tvs()
        cls.own = json.loads((boxes.SOURCE / "lg-43ut80506la.json").read_text(encoding="utf-8"))
        old = '<main><section id="tv-detail-retailers"><p><a href="https://www.amazon.in/s?k=x">Amazon</a></p></section></main>'
        cls.pages = {(tv["url"], hi): boxes.Render(tv, cls.tvs, hi, "2026-12-30", cls.own if tv["url"] == cls.own["route"] else None).main(old)
                     for tv in cls.tvs for hi in (False, True)}

    def test_every_page_reaches_every_tv_and_the_chain_closes(self):
        self.assertGreaterEqual(len(self.tvs), 63)
        for (url, hi), page in self.pages.items():
            for tv in self.tvs:
                if tv["url"] != url:
                    self.assertIn(f'href="{self.boxes.address(tv, hi)}"', page, url)
        at, seen = self.tvs[0]["url"], []
        for _ in self.tvs:
            seen.append(at)
            at = re.search(r'</span><a href="([^"]+)"><small>Next TV', self.pages[at, False]).group(1)
        self.assertEqual(at, self.tvs[0]["url"])
        self.assertEqual(len(set(seen)), len(self.tvs))

    def test_boxes_and_questions_on_every_page(self):
        for (url, hi), page in self.pages.items():
            for key in ("overview", "specs", "prices", "advice", "room", "choose", "questions"):
                self.assertEqual(page.count(f'id="pc-{key}"'), 1, url)
            asked = re.findall(r'<div class="tb-q"><h4>(.*?)</h4><p>(.*?)</p>', page, re.S)
            self.assertGreaterEqual(len(asked), 60, url)
            self.assertEqual(len({q for q, _ in asked}), len(asked), url)
            self.assertTrue(all(answer.strip() for _, answer in asked), url)
            self.assertNotRegex(page, r"\{(?:tv|n|p):|\bNone\b", url)
            self.assertEqual(page.count("<h1"), 1, url)
            if hi:
                self.assertTrue(all(re.search("[\u0900-\u097f]", q) for q, _ in asked), url)

    def test_facts_name_their_source(self):
        from python.tv_facts_page import facts
        for code, fact in facts().items():
            self.assertIn(fact["kind"], {"maker", "listing", "record"}, code)
            self.assertEqual(fact["kind"] != "record", str(fact.get("src", "")).startswith("https://"), code)
            for box in ("nos", "st", "body"):
                if box in fact:
                    self.assertTrue(70 < fact[box][0] < 170 and fact[box][1] > fact[box][2], code)
        self.assertEqual(facts()["43M70UHMINI"]["w"], 30)  # the maker's page for this size, not the series figure

    def test_older_record_and_page_agree(self):
        record = next(r for r in load_checked_records()["records"] if r["slug"] == "lg-43ut80506la")
        said = {a: b for _, rows in self.own["specs"] for a, b in rows}
        for fact in record["specifications"]:
            self.assertIn(fact["value"].split(" (")[0].split(",")[0], said[fact["label"]])

    def test_viewing_angle(self):
        from python.tv_facts_page import view
        self.assertAlmostEqual(view(43, 6), 29.2, places=1)

    def test_parts_written_for_one_tv_are_kept(self):
        old = ('<main><section class="hero own"><h1>Check the side seat</h1><p>Own words.</p></section><section id="tv-buyer-answers"><h2>Q</h2></section>'
               '<section id="tv-delivery-slot"><h2>Slot</h2></section><section id="tv-related-models"><h2>Old list</h2></section></main>')
        kept = self.boxes.earlier(old)
        self.assertIn("<h2>Check the side seat</h2>", kept["advice"])
        self.assertIn("tv-buyer-answers", kept["questions"])
        self.assertIn("tv-delivery-slot", kept["room"])
        self.assertNotIn("Old list", "".join(kept.values()))


if __name__ == "__main__":
    unittest.main()

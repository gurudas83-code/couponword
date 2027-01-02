#!/usr/bin/env python3
"""Block regression of the 40-product dated research import and buying gates."""
from __future__ import annotations
import re
import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from python.tv_earbuds_workbook_pages import load_catalogue, publish_workbook_catalogue, ROUTES

ROOT = Path(__file__).resolve().parent

class WorkbookTvEarbudsRelease(unittest.TestCase):
    def test_croma_unboxed_is_editorial_not_a_retailer_listing(self):
        rows=load_catalogue()["records"]
        url="https://www.croma.com/unboxed/xiaomi-tv-s-mini-led-series-2026-india-launch-date-confirmed"
        tvs={x["id"]:x for x in rows if x["category"]=="tvs"}
        for id in ("TV01","TV02","TV03"):
            item=tvs[id]
            refs=item.get("editorial_references") or []
            self.assertEqual(len(refs),1)
            self.assertEqual(refs[0]["url"],url)
            self.assertEqual(refs[0]["scope"],"XIAOMI_S_MINI_LED_2026_SERIES_NOT_EXACT_SKU")
            self.assertFalse(refs[0]["content_verified"])
            self.assertFalse(item["retailers"]["croma"]["exact_model_link_verified"])
            self.assertNotEqual(item["retailers"]["croma"]["retailer_research_url"],url)
            from python.tv_earbuds_workbook_pages import detail
            page=detail(item)
            self.assertIn(url,page)
            self.assertIn("Additional series coverage (not a product listing)",page)
            self.assertIn('name="robots" content="noindex,follow"',page)
            self.assertNotIn('class="purchase-cta"',page)
        self.assertEqual(sum(x["retailers"][s]["exact_model_link_verified"] for x in tvs.values() for s in ("amazon","flipkart","croma")),23)

    def test_audit_corrections_have_exact_manufacturer_provenance(self):
        data=load_catalogue()
        by_id={row["id"]:row for row in data["records"]}
        primary={
            "TV08":"https://www.sony.co.in/electronics/support/televisions-projectors-oled-tvs-android-/k-55xr80m2-in/specifications",
            "TV10":"https://www.samsung.com/in/support/model/QA55QEF6AULXL/",
            "TV12":"https://www.tcl.com/in/en/support/model/55p6l",
            "TV16":"https://www.samsung.com/in/support/model/UA32H4500FUXXL/",
        }
        for id,url in primary.items():
            row=by_id[id]
            self.assertEqual(row["source_url"],url)
            self.assertIn("Manufacturer /",row["source_grade"])
            self.assertTrue(any(s["evidence"]=="OFFICIAL_MANUFACTURER_VERIFIED_2026-11-11" for s in row["specifications"]))
            self.assertFalse(row["purchase_cta_eligible"])
            for merchant in ("amazon","flipkart","croma"):
                self.assertFalse(row["retailers"][merchant]["live_offer"])
        self.assertEqual(by_id["TV12"]["manufacturer_series_spec_url"],"https://www.tcl.com/in/en/tvs/p6l")
        self.assertFalse(any(s["label"]=="Speaker W" for s in by_id["TV12"]["specifications"]))
        conflicts=by_id["TV12"]["specification_conflicts"]
        self.assertEqual(len(conflicts),1)
        self.assertEqual({v["value"] for v in conflicts[0]["observations"]},{"24 W","28 W"})
        self.assertEqual(by_id["TV01"]["retailers"]["flipkart"]["exact_model_link_verified"],True)
        self.assertFalse(by_id["TV01"]["retailers"]["flipkart"]["live_offer"])
        for spec in by_id["TV12"]["specifications"]:
            self.assertNotIn("/q/mi-55-inch-tv",spec["source_url"])
            if spec["label"] in ("HDR formats","Speaker W"):
                self.assertIn("RETAILER_LISTING_RESEARCH_NOT_MANUFACTURER_VERIFIED",spec["evidence"])
        self.assertEqual(sum(row["retailers"][s]["exact_model_link_verified"] for row in data["records"] if row["category"]=="tvs" for s in ("amazon","flipkart","croma")),23)

    def test_exact_40_research_rows_and_no_buyability(self):
        data=load_catalogue()
        rows=data["records"]
        self.assertEqual(len(rows),42)
        self.assertEqual(len([r for r in rows if r["category"]=="tvs"]),22)
        self.assertEqual(len([r for r in rows if r["category"]=="accessories"]),20)
        for row in rows:
            self.assertEqual(row["product_status"],"RESEARCH_ONLY")
            self.assertEqual(row["price_ranking_weight"],0)
            self.assertFalse(row["purchase_cta_eligible"])
            self.assertFalse(row["performance_ranking_eligible"])
            self.assertEqual(set(row["retailers"]),{"amazon","flipkart","croma"})
            for store in row["retailers"].values():
                self.assertFalse(store["live_offer"])
                self.assertFalse(store["checkout_eligible"])
                self.assertEqual(store["stock_status"],"UNKNOWN")
                self.assertIn(store["link_scope"], {"SEARCH_OR_CATEGORY_BROWSE_NOT_VERIFIED_SKU_CTA", "EXACT_MODEL_SEARCH_NOT_VERIFIED_SKU_CTA", "EXACT_MODEL_LISTING_RESEARCH_NOT_LIVE_OFFER"})
                self.assertFalse(store["checkout_eligible"])
                self.assertFalse(store["live_offer"])
    def test_observations_are_dated_not_live(self):
        rows=load_catalogue()["records"]
        counts={s:sum(bool(x["retailers"][s]["price_inr"]) for x in rows) for s in ("amazon","flipkart","croma")}
        self.assertEqual(counts, load_catalogue()["counts"]["retailer_quote_counts"])
        self.assertEqual(counts, {"amazon":2,"flipkart":4,"croma":10})  # Current evidence-admitted dated quotes; not historical workbook totals
        self.assertGreaterEqual(sum(len(x["specifications"]) for x in rows),281)  # Current source-backed research fields; historical workbook had 251

    def test_eb12_prices_match_colour_and_store_on_both_surfaces(self):
        from python.tv_earbuds_workbook_pages import card, detail
        from python.footer_disclaimer import text_for
        item = next(r for r in load_catalogue()["records"] if r["id"] == "EB12")
        page = detail(item)
        self.assertLess(page.index('id="cw-retailer-detail"'), page.index("Specifications and original sources"))
        self.assertEqual(page.count('data-price-observations="EB12"'), 1)
        self.assertIn('name="robots" content="index,follow"', page)
        self.assertIn("Check the price on Amazon", page)
        for html in (page, card(item)):
            self.assertNotIn("₹10,899", html)
            self.assertIn("amazon.in/dp/B0DBHX75C4", html)
            self.assertNotIn("Store links are searches", text_for(html))
            for store, product, value, seen in (("flipkart", "itmb3b8258254e33", "₹12,999", "28 Dec 2026"),
                                                ("croma", "310642", "₹7,864", "21 Dec 2026")):
                row = item["retailers"][store]
                self.assertTrue(row["exact_model_link_verified"])
                self.assertTrue(row["observation_source_url"].endswith("/p/" + product))
                self.assertEqual(row["retailer_research_url"], row["observation_source_url"])
                snippet = html.split('href="' + row["retailer_research_url"] + '"', 1)[1].split('<a ', 1)[0]
                self.assertIn(value, snippet)
                self.assertIn("Midnight Opus", snippet)
                self.assertIn(seen, snippet)
                if store == "croma":
                    self.assertIn("no delivery to PIN 400049", snippet)

    def test_40_product_routes_and_two_hubs(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            for c in ROUTES:
                p=base/c/"index.html"
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_text("<main>Source review hub</main>",encoding="utf-8")
            n="http://www.sitemaps.org/schemas/sitemap/0.9"
            ET.ElementTree(ET.Element("{"+n+"}urlset")).write(base/"sitemap.xml",encoding="utf-8")
            published=publish_workbook_catalogue(base)
            self.assertEqual(len(published),1)
            # The 20-TV list is merged into /tvs/: every old URL is a noindex redirect to the 50-TV pages.
            from python.tv_picker import model_route as tv_route
            from python.tv_50_live_page import load_50_rows
            routes={tv_route(row) for row in load_50_rows()}
            old=(base/"tvs"/"india-20"/"index.html").read_text(encoding="utf-8")
            self.assertIn('url=/tvs/"',old); self.assertIn('content="noindex,follow"',old)
            for r in (x for x in load_catalogue()["records"] if x["category"]=="tvs"):
                page=(base/"tvs"/"india-20"/r["id"].lower()/"index.html").read_text(encoding="utf-8")
                target = None if r["id"] in {"TV21", "TV22"} else re.search(r'url=([^"]+)"',page)[1]
                if r["id"] in {"TV21", "TV22"}:
                    self.assertIn("Acerpure",page)
                    self.assertIn("Manufacturer series page",page)
                    self.assertIn("warranty",page.lower())
                    self.assertIn("Google TV 5.0",page)
                    self.assertIn('name="robots" content="index,follow"',page)
                else:
                    self.assertIn(target,routes,r["id"])
                    self.assertIn('content="noindex,follow"',page)
            c="accessories"; slug=ROUTES[c][0]
            hub=(base/c/slug/"index.html").read_text(encoding="utf-8")
            self.assertEqual(hub.count('data-model="'),20)
            self.assertIn('id="cr-payload"',hub)
            self.assertIn('id="cr-comparison"',hub)
            self.assertIn("not current offers",hub.lower())
            self.assertIn("How to use:",hub)
            self.assertEqual(hub.count('class="cw-full-earbud-facts"'),20)
            self.assertIn('href="#eb20"',hub)
            self.assertIn("Buds only · ANC on",hub)
            self.assertNotIn('"@type": "FAQPage"',hub)
            self.assertIn("View saved price &amp; stock checks",hub)
            from python.tv_earbuds_workbook_pages import earbud_indexable
            for r in (x for x in load_catalogue()["records"] if x["category"]==c):
                page=(base/c/slug/r["id"].lower()/"index.html").read_text(encoding="utf-8")
                robots = "index,follow" if earbud_indexable(r) else "noindex,follow"
                self.assertIn(f'name="robots" content="{robots}"',page)
                self.assertIn('data-spec-review="2026-12-05"',page)
                self.assertIn("Illustration · not a photo of this model",page)
                self.assertIn("Dated quoted reference",page)
                self.assertIn('rel="canonical"',page)
                self.assertNotIn('"@type": "Offer"',page)
                self.assertNotIn('class="shop-button"',page)
                self.assertNotIn('class="purchase-cta"',page)
            src=(base/c/"index.html").read_text(encoding="utf-8")
            self.assertIn("Expanded India research list",src)
            self.assertIn(f"/{c}/{slug}/",src)
            for tv in (x for x in load_catalogue()["records"] if x["category"] == "tvs"):
                self.assertFalse(tv.get("image_publish_eligible", False))
                self.assertIsNone(tv.get("image_url"))
                self.assertEqual(tv.get("image_license_status"), "NOT_CLEARED_DO_NOT_PUBLISH")
            sitemap=(base/"sitemap.xml").read_text(encoding="utf-8")
            self.assertNotIn("https://coupon-world.in/tvs/india-20/tv01/",sitemap)
            self.assertIn("https://coupon-world.in/tvs/india-20/tv21/",sitemap)
            self.assertIn("https://coupon-world.in/tvs/india-20/tv22/",sitemap)
            self.assertIn("https://coupon-world.in/accessories/earbuds-20/",sitemap)
            self.assertNotIn("https://coupon-world.in/tvs/india-20/tv01/",sitemap)
            self.assertIn("https://coupon-world.in/accessories/earbuds-20/eb06/",sitemap)
            self.assertNotIn("https://coupon-world.in/accessories/earbuds-20/eb04/",sitemap)
            hub=(base/"accessories"/"earbuds-20"/"index.html").read_text(encoding="utf-8")
            self.assertIn("/assets/earbuds/earbuds-specs-960.mp4",hub)
            self.assertIn("not a real product",hub)

    def test_earbud_spec_review_fixes(self):
        rows={r["id"]:r for r in load_catalogue()["records"] if r["category"]=="accessories"}
        def spec(id,label):
            return next((s["value"] for s in rows[id]["specifications"] if s["label"]==label),None)
        self.assertTrue(spec("EB03","ANC type / status").startswith("No active ANC"))
        self.assertEqual(spec("EB03","IP rating"),"IPX5")
        self.assertEqual(spec("EB19","IP rating"),"IPX4")
        self.assertEqual(spec("EB06","Buds+case ANC on (h)"),"29")
        self.assertIsNone(spec("EB15","Codecs"))
        self.assertEqual(spec("EB04","Buds battery ANC on (h)"),"8")
        self.assertIn("5.4", spec("EB04","Bluetooth version"))
        self.assertIn("6.0 reported", spec("EB04","India launch report: Bluetooth"))
        self.assertIn("5.5 h", spec("EB04","Fast charge"))
        eb04 = {f["label"]: f for f in rows["EB04"]["specifications"]}
        self.assertEqual(eb04["Bluetooth version"]["evidence"], "OEM_AUDIT_2027-01-02")
        self.assertEqual(eb04["India launch report: Bluetooth"]["source_type"], "Press launch report")
        self.assertEqual(spec("EB05","Bluetooth version"),"6.1")
        self.assertEqual(spec("EB12","Buds+case ANC on (h)"),"25.5")
        self.assertEqual(spec("EB13","IP rating"),"IP54 earbuds / IPX2 case")
        self.assertEqual(spec("EB20","Bluetooth version"),"5.4")
        self.assertEqual(rows["EB15"]["source_url"],"https://support.apple.com/en-in/121204")
        self.assertIsNone(spec("EB08","Buds+case ANC on (h)"))
        self.assertTrue(all(row.get("latest_audit") for row in rows.values()))
        for row in rows.values():
            self.assertEqual(row["spec_checked"],"2026-12-05")
            for s in row["specifications"]:
                self.assertTrue(s["source_url"].startswith("https://"))
                self.assertTrue(s.get("source_type"))

if __name__=="__main__":
    unittest.main()

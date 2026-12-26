"""Regression checks for thirteen new India manufacturer-linked research models."""
import json
import re
import tempfile
import unittest
from pathlib import Path

from python.india_recent_eight_import import APPROVED, MODE, build_recent, publish_recent


OWNER_PHOTO_KEYS = {"oppo|f35 5g", "oppo|f35 pro 5g", "realme|16 5g", "realme|16t 5g", "oppo|find x10 pro max", "oppo|find x10", "vivo|s2 fe", "motorola|signature 27"}


class RecentIndiaPhonesTests(unittest.TestCase):
    def test_exactly_eight_research_only_and_nonoverlapping(self):
        payload = build_recent()
        self.assertEqual(payload["mode"], MODE)
        self.assertEqual(payload["core_model_count_unchanged"], 232)
        self.assertEqual(len(payload["model_cards"]), 18)
        self.assertEqual(len(payload["records"]), 18)
        self.assertEqual({c["brand"] + " " + c["model"] for c in payload["model_cards"]},
                         {"Motorola Signature 27", "Karbonn Rebel", "Karbonn Rebel Pro", "OPPO Find X10", "OPPO Find X10 Pro Max",
                          "OPPO F35 5G", "OPPO F35 Pro 5G", "vivo V80",
                          "vivo X500 Pro Max", "vivo X Fold6", "vivo S2 FE", "Samsung Galaxy F70 5G",
                          "Redmi 17C 5G", "realme P4s Lite", "Redmi A5", "realme 16 5G", "realme 16T 5G", "vivo V70 FE"})
        self.assertEqual(len(APPROVED), 18)
        for card in payload["model_cards"]:
            self.assertEqual(card["status"], "RESEARCH_ONLY")
            self.assertEqual(set(card["specifications"]), set(card["available_specification_fields"]))
            self.assertGreaterEqual(len(card["specifications"]), 2)
            allowed_sources = {card["manufacturer_page"]}
            if card["model_key"] == "vivo|v80":
                allowed_sources.add("https://shop.vivo.com/in/product/10373")
            if card["model_key"] in {"realme|16 5g", "realme|16t 5g"}:
                allowed_sources.update(card["source_urls"])
            if card["model_key"] == "samsung|galaxy f70 5g":
                allowed_sources.add("https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70-5g-bold-black-128gb-sm-e176ezkbins/")
            self.assertTrue(all(field["source_url"] in allowed_sources
                                for field in card["specifications"].values()))
            reviewed = {"motorola|signature 27": "2026-12-16",
                        "samsung|galaxy f70 5g": "2026-12-01", "vivo|x500 pro max": "2026-12-03",
                        "realme|16 5g": "2026-12-20", "realme|16t 5g": "2026-12-20", "vivo|v70 fe": "2026-12-20"}.get(card["model_key"], "2026-11-29")
            self.assertTrue(all(field["checked_at"] == reviewed
                                for field in card["specifications"].values()))
            self.assertEqual(card["research_checked_at"], reviewed)
            if card["model_key"] in {"samsung|galaxy f70 5g", "redmi|17c 5g", "realme|p4s lite"}:
                self.assertGreaterEqual(len(card["specifications"]), 5)
            self.assertEqual(card["verified_retailer_links"], [])
            self.assertEqual(card["frozen_variant_ids"], [])
            self.assertIsNone(card["photo"])
            self.assertTrue(card["source_urls"][0].startswith("https://"))
            self.assertEqual({x["retailer"] for x in card["retailer_search_links"]},
                             {"amazon", "flipkart", "croma"})
            self.assertIn("tag=guru07cc-21", card["retailer_search_links"][0]["url"])
            self.assertNotIn("price", card)
            self.assertNotIn("stock", card)

    def test_publish_additive_not_core(self):
        with tempfile.TemporaryDirectory() as folder:
            from xml.etree import ElementTree as ET
            ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
            ET.ElementTree(ET.Element("{" + ns + "}urlset")).write(
                Path(folder) / "sitemap.xml", encoding="utf-8"
            )
            payload = publish_recent(Path(folder))
            sitemap = ET.parse(Path(folder) / "sitemap.xml")
            canonical = "https://coupon-world.in/phones/new-india-mobiles/motorola-signature-27/"
            self.assertEqual({node.text for node in sitemap.findall(f".//{{{ns}}}loc")}, {
                "https://coupon-world.in/phones/new-india-mobiles/", canonical,
            })
            legacy = (Path(folder) / "phones/motorola-signature-27/index.html").read_text()
            self.assertIn('name="robots" content="noindex,follow"', legacy)
            self.assertIn(f'rel="canonical" href="{canonical}"', legacy)
            output = Path(folder) / "data/india_recent_manufacturer_research.json"
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), payload)
            page = Path(folder) / "phones/new-india-mobiles/index.html"
            self.assertTrue(page.is_file())
            html = page.read_text(encoding="utf-8")
            for model in ("Samsung Galaxy F70 5G", "REDMI 17C 5G", "realme P4s Lite"):
                self.assertIn(model, html)
            from python.phone_public_price_checks import get as recorded
            for card in payload["model_cards"]:
                if (listing := recorded(card["model_key"])) and card["model_key"] != "motorola|signature 27":
                    self.assertIn(f'pid={listing[-1]}', html, card["model_key"])
            self.assertIn('rel="canonical"', html)
            self.assertEqual(html.count("AI-generated illustration · not a photo of this model"), 7)
            self.assertEqual(html.count("In-store photo taken by Coupon World"), 8)
            for card in payload["model_cards"]:
                if card["model_key"] in {"redmi|a5", "vivo|x500 pro max", "vivo|v70 fe"}:
                    self.assertIn("Illustration · not a photo of this model", html)
                    continue
                slug = card["detail_url"].rstrip("/").rsplit("/", 1)[-1]
                image = f"assets/phone-illustrations/recent-india-pairs/{slug}.webp"
                if card["model_key"] in OWNER_PHOTO_KEYS:
                    image = f"assets/phone-photos/{slug}.webp"
                if card["model_key"] != "motorola|signature 27":
                    self.assertIn(f'src="/{image}"', html)
                    self.assertTrue((Path(folder) / image).is_file())
            for card in payload["model_cards"]:
                detail = Path(folder) / card["detail_url"].lstrip("/") / "index.html"
                content = detail.read_text(encoding="utf-8")
                if card["model_key"] == "vivo|x500 pro max":
                    self.assertIn("200 MP telephoto", content)
                    self.assertIn("1,64,999", content)
                    self.assertIn("1,79,999", content)
                    continue
                if card["model_key"] == "redmi|a5":
                    self.assertIn("Illustration · not a photo of this model", html)
                    self.assertIn("Check Latest Price on Amazon", content)
                    self.assertIn("Flipkart availability was not confirmed", content)
                    self.assertNotIn("Dated budget reference", content)
                    for marker in ("India Research Status", "Key specifications",
                                   "What is confirmed", "What is not confirmed",
                                   "Pros based on specifications", "Limitations",
                                   "Redmi A5 vs Redmi A4 5G", "FAQ",
                                   "Official source and last checked date",
                                   "240 Hz touch sampling", "Bluetooth 5.2",
                                   "Virtual proximity", "29 November 2026"):
                        self.assertIn(marker, content)
                    continue
                if card["model_key"] in {"oppo|f35 5g", "oppo|f35 pro 5g"}:
                    for marker in ('id="buyer-verdict"', 'id="buyer-comparison"', 'id="buyer-variants"',
                                   "Buyer FAQ", "Specifications last checked", "India manufacturer source",
                                   'name="robots" content="noindex,follow"', "data-research-art"):
                        self.assertIn(marker, content)
                    self.assertNotIn("AI-generated illustration", content)
                    slug = card["detail_url"].rstrip("/").rsplit("/", 1)[-1]
                    self.assertIn(f'src="/assets/phone-photos/{slug}.webp"', content)
                    self.assertIn("In-store photo taken by Coupon World", content)
                    self.assertGreaterEqual(content.count('class="spec-source-mark"'), 12)
                    from python.phone_public_price_checks import checked_on, get
                    if listing := get(card["model_key"]):
                        self.assertIn(f'pid={listing[-1]}', content)
                    continue
                slug = card["detail_url"].rstrip("/").rsplit("/", 1)[-1]
                if card["model_key"] == "motorola|signature 27":
                    self.assertNotIn(f'src="/assets/phone-illustrations/recent-india-pairs/{slug}.webp"', content)
                    self.assertNotIn("AI-generated illustration · not a photo of this model", content)
                elif card["model_key"] == "vivo|v70 fe":
                    self.assertIn('src="/assets/new-mobile-art/vivo-v70-fe.svg"', content)
                    self.assertIn('name="robots" content="noindex,follow"', content)
                elif card["model_key"] in OWNER_PHOTO_KEYS:
                    self.assertIn(f'src="/assets/phone-photos/{slug}.webp"', content)
                    self.assertIn("In-store photo taken by Coupon World", content)
                else:
                    self.assertIn(f'src="/assets/phone-illustrations/recent-india-pairs/{slug}.webp"', content)
                if card["model_key"] == "vivo|x fold6":
                    for marker in ("India Research Status", "not a photo of this model",
                                   "2504 × 2312", "2528 × 1120", "Galaxy Z Fold7",
                                   "vivo X Fold6 foldable smartphone research illustration"):
                        self.assertIn(marker, content)
                    self.assertNotIn("₹", content)
                else:
                    if card["model_key"] == "motorola|signature 27":
                        # Purpose-written page with dated launch prices.
                        self.assertIn("₹1,34,999", content)
                        self.assertIn('datetime="2026-12-16"', content)
                    else:
                        if card["model_key"] not in OWNER_PHOTO_KEYS | {"vivo|v70 fe"}:
                            self.assertIn("AI-generated illustration · not a photo of this model", content)
                        from python.phone_public_price_checks import checked_on, get
                        if listing := get(card["model_key"]):
                            self.assertIn(f'pid={listing[-1]}', content)
                            self.assertIn(f'datetime="{checked_on(card["model_key"])}"', content)
                            self.assertIn('Recorded price only', content)
                        else:
                            self.assertIn("Current price unavailable", content)
                if card["model_key"] == "karbonn|rebel":
                    rows = re.findall(r'<li><span>([^<]+)</span><strong>(.*?)</strong></li>', content)
                    for value in ("650 nits", "Android 16", "Bluetooth 5.0", "3.5 mm", "IP64",
                                  "fingerprint unlock", "90 Hz", "5 MP (reviewed India unit)"):
                        self.assertEqual(sum(value in row for _, row in rows), 1, value)
                    self.assertNotIn("supported network bands, refresh rate", content)
                    self.assertIn("90 Hz figure comes from an independent review", content)
                    self.assertIn("Reported India launch price: ₹11,999", content)
                    self.assertIn("before bank discounts", content)
                    self.assertIn("https://karbonnr-bel.com/", content)
                    self.assertNotIn('"@type": "Offer"', content)
                    self.assertIn("4G only · No 5G", content.split("<h2>Specifications</h2>")[0])
                    for fact in ("Champagne with 4 GB physical RAM and 128 GB storage",
                                 "Panda Glass", "LPDDR4X / eMMC 5.1", "Dual SIM",
                                 "B0HMRVGQLQ?tag=guru07cc-21", "Current bank offers"):
                        self.assertIn(fact, content)
                    self.assertNotIn("₹10,999", content)
                    comparison = content.split('<h2 id="buyer-comparison">', 1)[1].split("</section>", 1)[0]
                    self.assertIn("<table", comparison)
                    self.assertEqual(comparison.count('<th scope="row">'), 7)
                    for pair in (("90 Hz", "120 Hz"), ("7,000 mAh", "6,000 mAh"),
                                 ("18 W", "20 W"), ("50 MP / 5 MP", "64 MP / 16 MP"),
                                 ("₹11,999", "₹12,499")):
                        self.assertRegex(comparison, re.escape(pair[0]) + r".*?</td><td>[^<]*" + re.escape(pair[1]))
                    self.assertEqual(content.count('id="buyer-comparison"'), 1)
                    self.assertIn("B0HMRW4MT9", comparison)
                    self.assertNotIn("215 g", comparison)
                if card.get("detail_review") and card["model_key"] != "motorola|signature 27":
                    for marker in ("India Research Status", "Key specifications", "What is confirmed",
                                   "What is not confirmed", "Pros based on specifications", "Limitations",
                                   "Price and availability", "FAQ", "Official source and last checked date"):
                        self.assertIn(marker, content)
                    self.assertEqual(len(card["detail_review"]["highlights"]), 4)
                self.assertGreaterEqual(content.count('<ul class="spec-rows"><li>'), 1)
                self.assertGreaterEqual(content.count('class="spec-source-mark"'), 2)
                if card["model_key"] == "motorola|signature 27":
                    self.assertIn('name="robots" content="index,follow"', content)
                    self.assertNotIn("noindex", content)
                    self.assertIn(f'rel="canonical" href="{canonical}"', content)
                else:
                    self.assertIn('name="robots" content="noindex,follow"', content)
                self.assertIn('Maker source', content)



if __name__ == "__main__":
    unittest.main()

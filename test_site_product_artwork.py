"""Generated pages never present a generic drawing as a model photograph."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

from python.india_18_budget_phone_audit import AUDIT_IMAGE
from python.product_artwork import GENERIC_CAPTION, PHONE_ART


class ArtworkMarkup(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.images = []
        self.jsonld = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "img" and attrs.get("src", "").startswith("/assets/"):
            self.images.append(attrs["src"])
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.jsonld.append("")


class PublicProductArtwork(unittest.TestCase):
    def test_budget_hub_text_only_and_scoped_model_highlights_do_not_fake_photo(self):
        root = Path(__file__).with_name("public")
        hub = (root / "phones/under-15000/index.html").read_text()
        parser = ArtworkMarkup()
        parser.feed(hub)
        self.assertEqual(parser.images, [])
        self.assertNotIn(GENERIC_CAPTION, hub)

        detail = (root / "phones/under-15000/samsung-galaxy-m35-5g/index.html").read_text()
        self.assertNotIn(f'src="{AUDIT_IMAGE}"', detail)
        self.assertNotIn(GENERIC_CAPTION, detail)
        self.assertIn('class="cw-final-highlights"', detail)
        self.assertIn("SM-M356BZABINS", detail)
        self.assertIn("6,000 mAh typical", detail)
        for slug in ("samsung-galaxy-f05","samsung-galaxy-f70-pro-5g","xiaomi-14-ultra"):
            reviewed = (root / f"phones/{slug}/index.html").read_text()
            self.assertNotIn(f'src="{PHONE_ART}"', reviewed)
            self.assertNotIn(GENERIC_CAPTION, reviewed)
            self.assertIn('class="cw-final-highlights"', reviewed)
        untouched = (root / "phones/upcoming-india/index.html").read_text()
        self.assertIn(f'src="{PHONE_ART}"', untouched)
        self.assertIn(GENERIC_CAPTION, untouched)
        self.assertTrue((root / AUDIT_IMAGE.lstrip("/")).is_file())
        self.assertNotRegex(detail, r'"image"\s*:\s*"(?:https://coupon-world\.in)?' + re.escape(AUDIT_IMAGE))

    def test_hubs_and_details_keep_credits_and_label_fallback(self):
        root = Path(__file__).with_name("public")
        for route in (
            "phones/index.html", "hi/phones/index.html",
            "phones/xiaomi-14-ultra/index.html", "phones/upcoming-india/index.html",
            "phones/under-15000/samsung-galaxy-m35-5g/index.html", "seo/india-30-phone-price-watch.html",
            "tvs/index.html", "hi/tvs/index.html", "tvs/55-inch/index.html", "hi/tvs/55-inch/index.html",
            "accessories/index.html", "accessories/earbuds-20/index.html",
            "accessories/earbuds-20/eb01/index.html",
        ):
            with self.subTest(route=route):
                content = (root / route).read_text()
                if route == "phones/under-15000/samsung-galaxy-m35-5g/index.html":
                    self.assertNotIn(GENERIC_CAPTION, content)
                    self.assertNotIn(AUDIT_IMAGE, content)
                    self.assertIn('class="cw-final-highlights"', content)
                elif route == "phones/xiaomi-14-ultra/index.html":
                    self.assertNotIn(GENERIC_CAPTION, content)
                    self.assertNotIn(PHONE_ART, content)
                    self.assertIn('class="cw-final-highlights"', content)
                else:
                    # Hindi pages say the same thing in Hindi, as visible text.
                    hindi = "समझाने वाली तस्वीर · इस मॉडल की असली फ़ोटो नहीं"
                    self.assertIn(hindi if route.startswith("hi/") else GENERIC_CAPTION, content)
                parser = ArtworkMarkup()
                parser.feed(content)
                for path in set(parser.images):
                    if "original-generic-" in path:
                        self.assertTrue((root / path.lstrip("/")).is_file(), path)
                        self.assertNotRegex(content, r'"image"\s*:\s*"(?:https://coupon-world\.in)?' + re.escape(path))
        watch = (root / "seo/india-30-phone-price-watch.html").read_text()
        self.assertEqual(watch.count(GENERIC_CAPTION), 1)  # said once for the page; each drawing also says so in its description
        self.assertEqual(watch.count(" model photograph\""), 10)
        site_data = (root / "data/mobile_research_catalogue.json").read_text()
        self.assertNotIn(PHONE_ART, site_data)

import json
import unittest
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, parse_qs, unquote
from xml.etree import ElementTree as ET
from python.affiliate_links import amazon_link

ROOT=Path(__file__).resolve().parent
class Page(HTMLParser):
    def __init__(self,text):
        super().__init__();self.tags=[];self.text=[];self.feed(text)
    def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
    def handle_data(self,text):self.text.append(text)

class ReleaseTests(unittest.TestCase):
    def test_camera_evidence_stays_in_camera_widget_without_breaking_budget_preview(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from python.phone_guides import budget_band_preview, budget_lane_widgets

        card = {
            "model_key": "test|camera phone", "brand": "Test", "model": "Camera Phone",
            "specifications": {"rear_camera_system": {"value": "50 MP OIS", "source_url": "https://example.com/india/camera"},
                               "front_camera_system": {"value": "8 MP", "source_url": "https://example.com/india/camera"},
                               "ois": {"value": "YES", "source_url": "https://example.com/india/camera"},
                               "camera_score": {"value": "50"}, "battery": {"value": "5,000 mAh"}},
        }
        general = {
            "model_key": "test|battery phone", "brand": "Test", "model": "Battery Phone",
            "specifications": {"battery": {"value": "6,000 mAh"}},
        }
        without_ois = {"model_key": "test|no ois", "brand": "Test", "model": "No OIS",
                       "specifications": {"rear_camera_system": {"value": "200 MP", "source_url": "https://example.com/india/no"},
                                          "ois": {"value": "NO", "source_url": "https://example.com/india/no"}}}
        no_source = {"model_key": "test|unsourced camera", "brand": "Test", "model": "Unsourced Camera",
                     "specifications": {"rear_camera_system": {"value": "50 MP"}, "ois": {"value": "YES"}}}
        offer = {"retailer": "flipkart", "currency": "INR", "observed_at": "2026-12-08T12:00:00+00:00"}
        variant = {"ram_gb": 6, "storage_gb": 128}
        retailer = "https://www.flipkart.com/example/p/itm-audit-test"
        rows = [(12500.0, offer, variant, card, retailer), (13000.0, offer, variant, general, retailer),
                (13500.0, offer, variant, without_ois, retailer), (13800.0, offer, variant, no_source, retailer)]
        with TemporaryDirectory() as tmp, patch("python.phone_guides._observed_phone_rows", return_value=rows):
            preview = budget_band_preview(Path(tmp), {"slug": "phones-under-15000"}, feature_guide=True)
            self.assertIn("Test Camera Phone", preview)
            self.assertIn("Test Battery Phone", preview)
            self.assertNotIn("budget-lane-camera", preview)
            for hindi in (False, True):
                camera = budget_lane_widgets(Path(tmp), {"slug": "camera-phone-buying-guide"}, hindi=hindi)
                self.assertEqual(camera.count("Test Camera Phone"), 1)
                self.assertNotIn("Test Battery Phone", camera)
                self.assertIn("कैमरा प्रमाण:" if hindi else "Camera evidence:", camera)
                self.assertIn("50 MP OIS", camera)
                self.assertNotIn("5,000 mAh", camera)
                self.assertIn("सेल्फी कैमरा:" if hindi else "Selfie camera:", camera)
                self.assertIn("पीछे के कैमरे:" if hindi else "Rear cameras:", camera)
                self.assertIn("<strong>OIS:</strong>", camera)
                self.assertIn("https://example.com/india/camera", camera)
                self.assertNotIn("Test No OIS", camera)
                self.assertNotIn("Test Unsourced Camera", camera)
                self.assertNotIn("· YES", camera)
                self.assertIn('id="camera-premium-research"', camera)
                for name in ("Google Pixel 10", "Apple iPhone 16", "Samsung Galaxy S25 FE"):
                    self.assertIn(name, camera)
                self.assertNotIn('href="/hi/#mobileResearchSearch"', camera if hindi else "")
                self.assertIn("इस बजट में OIS वाला विकल्प दर्ज नहीं" if hindi else "No verified OIS option", camera)

    def test_exact_budget_recheck_reclassifies_crossing_without_claiming_stock(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from python.phone_guides import budget_band_preview, budget_public_price
        offer = {"retailer": "flipkart", "currency": "INR", "availability": "in_stock",
                 "retailer_product_id": "MOBHQDF4A4MWA6EE", "observed_at": "2026-12-06T12:00:00+00:00"}
        variant = {"ram_gb": 4, "storage_gb": 64, "color": "Deccan Grey"}
        card = {"model_key": "lava|virat v1", "brand": "Lava", "model": "Virat V1"}
        url = "https://www.flipkart.com/-/p/-?pid=MOBHQDF4A4MWA6EE"
        rows = [(9999.0, offer, variant, card, url)]
        price, checked, _ = budget_public_price(9999.0, offer, variant, url)
        self.assertEqual(price, 10499.0)
        self.assertNotIn("availability", checked)
        self.assertEqual(offer["availability"], "in_stock")
        for changed in (dict(offer, retailer="amazon"), dict(offer, observed_at="2026-12-19")):
            self.assertIs(budget_public_price(9999.0, changed, variant, url)[1], changed)
        self.assertIs(budget_public_price(9999.0, offer, dict(variant, color="Silver"), url)[1], offer)
        with TemporaryDirectory() as tmp, patch("python.phone_guides._observed_phone_rows", return_value=rows):
            self.assertNotIn("Virat V1", budget_band_preview(Path(tmp), {"slug": "phones-under-10000"}))
            actual = budget_band_preview(Path(tmp), {"slug": "phones-under-15000"})
            self.assertIn("₹10,499", actual)
            self.assertIn('datetime="2026-12-20"', actual)
            self.assertNotIn("in stock", actual.lower())

    def test_tag_replaces_only_amazon_india(self):
        u=amazon_link('https://www.amazon.in/s?k=phone&tag=old-21&tag=other-21')
        self.assertEqual(parse_qs(urlsplit(u).query)['tag'],['guru07cc-21'])
        self.assertEqual(parse_qs(urlsplit(u).query)['k'],['phone'])
        self.assertEqual(amazon_link(u),u)
        for u in ['https://www.flipkart.com/search?q=phone','https://www.croma.com/','https://amazon.in.evil.test/']:
            self.assertEqual(amazon_link(u),u)
    def test_twenty_distinct_indexable_substantial_pages(self):
        pages=json.loads((ROOT/'data/phone-guides.json').read_text(encoding='utf-8'))['pages']
        self.assertEqual(len(pages),20)
        sitemap={x.text for x in ET.parse(ROOT/'public/sitemap.xml').getroot().iter() if x.tag.endswith('}loc')}
        titles=set()
        from python.retired_pages import HIDDEN, merged
        for item in pages:
            if '/seo/'+item['slug']+'.html' in merged():continue
            route='/seo/'+item['slug']+'.html';text=(ROOT/'public'/route.lstrip('/')).read_text(encoding='utf-8');page=Page(text)
            self.assertGreater(len(' '.join(page.text).split()),350)
            self.assertNotIn(item['title'],titles);titles.add(item['title'])
            self.assertEqual(sum(t=='h1' for t,a in page.tags),1)
            canonical=[a['href'] for t,a in page.tags if t=='link' and a.get('rel')=='canonical']
            self.assertEqual(canonical,['https://coupon-world.in'+route]);self.assertIn(canonical[0],sitemap) if not HIDDEN.match(route) else self.assertNotIn(canonical[0],sitemap)
            self.assertIn('noindex,follow' if HIDDEN.match(route) else 'index,follow',text)
            for tag,a in page.tags:
                if tag=='a' and a.get('href','').startswith('/'):
                    path=unquote(urlsplit(a['href']).path);target=ROOT/'public'/path.lstrip('/')
                    self.assertTrue(target.is_file() or (target/'index.html').is_file(),a['href'])
            self.assertIn('sponsored',text)
    def test_all_public_amazon_links_have_tag_and_disclosure(self):
        count=0
        def visit(value):
            nonlocal count
            if isinstance(value,dict):
                for x in value.values():visit(x)
            elif isinstance(value,list):
                for x in value:visit(x)
            elif isinstance(value,str) and value.startswith('https://') and urlsplit(value).hostname in {'amazon.in','www.amazon.in'}:
                self.assertEqual(parse_qs(urlsplit(value).query).get('tag'),['guru07cc-21']);count+=1
        for path in (ROOT/'public').rglob('*.json'):visit(json.loads(path.read_text(encoding='utf-8')))
        self.assertGreater(count,232)
        for path in (ROOT/'public').rglob('*.html'):
            for tag,a in Page(path.read_text(encoding='utf-8')).tags:
                if tag=='a' and urlsplit(a.get('href','')).hostname in {'amazon.in','www.amazon.in'}:
                    self.assertEqual(parse_qs(urlsplit(a['href']).query).get('tag'),['guru07cc-21'])
                    self.assertIn('sponsored',a.get('rel',''))

if __name__=='__main__':unittest.main()

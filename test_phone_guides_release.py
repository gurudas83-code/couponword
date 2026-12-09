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
            "specifications": {"main_camera": {"value": "50 MP OIS"}, "battery": {"value": "5,000 mAh"}},
        }
        general = {
            "model_key": "test|battery phone", "brand": "Test", "model": "Battery Phone",
            "specifications": {"battery": {"value": "6,000 mAh"}},
        }
        offer = {"retailer": "flipkart", "currency": "INR", "observed_at": "2026-12-08T12:00:00+00:00"}
        variant = {"ram_gb": 6, "storage_gb": 128}
        retailer = "https://www.flipkart.com/example/p/itm-audit-test"
        rows = [(12500.0, offer, variant, card, retailer), (13000.0, offer, variant, general, retailer)]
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
        for item in pages:
            route='/seo/'+item['slug']+'.html';text=(ROOT/'public'/route.lstrip('/')).read_text(encoding='utf-8');page=Page(text)
            self.assertGreater(len(' '.join(page.text).split()),350)
            self.assertNotIn(item['title'],titles);titles.add(item['title'])
            self.assertEqual(sum(t=='h1' for t,a in page.tags),1)
            canonical=[a['href'] for t,a in page.tags if t=='link' and a.get('rel')=='canonical']
            self.assertEqual(canonical,['https://coupon-world.in'+route]);self.assertIn(canonical[0],sitemap)
            self.assertIn('index,follow',text)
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

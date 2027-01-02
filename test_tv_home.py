"""Proof and parity checks for the bilingual K-55XR35M2 pilot."""
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from python.tv_50_live_page import build
from python.tv_sony_pilot import DATA, F, MODEL, TOOLS, distance_ft, tool_path
from python.footer_disclaimer import inject


class Markup(HTMLParser):
    def __init__(self, doc):
        super().__init__()
        self.tags = []
        self.feed(doc)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def values(self, tag, key):
        return [a[key] for name, a in self.tags if name == tag and key in a]


class TVHome(unittest.TestCase):
    def test_evidence_and_calculations(self):
        for item in [*DATA['facts'].values(), *DATA['prices'], *DATA['cartons'].values(),
                     *DATA['tools']['screens']]:
            evidence = DATA['sources'][item['source']]
            self.assertTrue(evidence['url'].startswith('https://'))
            self.assertTrue(date.fromisoformat(evidence['checked']))
            if 'value' in item and item['value'] is None:
                self.assertTrue(item.get('reason'))
        for actual, expected in zip(distance_ft(55), (5.5, 7.5, 3.4)):
            self.assertAlmostEqual(actual, expected, delta=0.05)
        self.assertEqual(F['native_hz'], 120)
        self.assertEqual(len(set(F['hdmi_120']) - {F['earc']}), 3)
        self.assertIsNone(F['amazon_price'])
        self.assertIsNone(F['gemini_india'])

    def test_all_pages_and_tools(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            sitemap = root / 'sitemap.xml'
            sitemap.write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"/>')
            build(root)
            inject(root)
            self.assertNotIn('/tvs/tools/', sitemap.read_text())
            self.assertNotIn(MODEL, sitemap.read_text())
            facts = []
            for lang, prefix in [('en',''),('hi','/hi')]:
                for route in [MODEL, *map(tool_path, TOOLS)]:
                    path = prefix + route
                    page = root / path.strip('/') / 'index.html'
                    raw = page.read_text(encoding='utf-8')
                    parsed = Markup(raw)
                    self.assertLess(page.stat().st_size, 60000, path)
                    self.assertIn('content="noindex,follow"', raw)
                    self.assertIn(f'rel="canonical" href="https://coupon-world.in{path}"', raw)
                    self.assertIn(f'lang="{lang}-IN"', raw)
                    self.assertIn('<table>', raw)
                    self.assertNotRegex(raw, r'data:image/|[Oo]nly \d+ left|[Hh]urry|aggregateRating')
                    ids = [a['id'] for _, a in parsed.tags if 'id' in a]
                    self.assertEqual(len(set(ids)), len(ids))
                    for href in parsed.values('a', 'href'):
                        if href.startswith('#'):
                            self.assertIn(href[1:], ids)
                    for tag, attrs in parsed.tags:
                        if tag == 'img':
                            self.assertEqual(attrs['loading'], 'lazy')
                            self.assertTrue(int(attrs['width']) and int(attrs['height']))
                            if attrs['src'].endswith('.svg'):
                                ElementTree.parse(root / attrs['src'].lstrip('/'))
                        if tag == 'a' and re.search(r'amazon\.in/|flipkart\.com/.+/p/|vijaydigital\.in/|croma\.com/|reliancedigital\.in/', attrs['href']):
                            self.assertEqual(attrs['rel'], 'sponsored nofollow')
                    if route != MODEL:
                        continue
                    for key in TOOLS:
                        self.assertIn(prefix+tool_path(key),parsed.values('a','href'))
                    self.assertEqual(raw.count('tag=guru07cc-21'),1)
                    self.assertIn('As an Amazon Associate',raw)
                    for term in ('1346 × 847 × 160', '110–240', '4K120', '255.14', '300 × 300',
                                 'Gemini', 'बिजली बंद' if prefix else 'Switch off',
                                 'दोनों दीवार' if prefix else 'anchor the TV', 'M6'):
                        self.assertIn(term,raw)
                    facts.append((set(u for u in parsed.values('a','href') if u.startswith('https://')),
                                  parsed.values('input','name'),re.findall('₹[0-9,]+',raw)))
            self.assertEqual(facts[0],facts[1])

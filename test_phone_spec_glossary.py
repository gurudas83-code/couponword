import re
import unittest
from pathlib import Path

from python.phone_spec_glossary import TERMS, guide_markup, hint, row_hint, prompt_link

PUBLIC = Path(__file__).resolve().parent / "public"

class PhoneSpecGlossaryTests(unittest.TestCase):
    def test_each_language_has_unique_term_targets_and_qa_boundaries(self):
        for hi in (False, True):
            page = guide_markup(hi)
            self.assertEqual(set(re.findall(r'id="term-([^"]+)', page)), set(TERMS))
            self.assertEqual(len(re.findall(r'id="term-', page)), len(TERMS))
            self.assertEqual(page.count('<figure class="bg-vis">'), 3)
            self.assertGreaterEqual(len(TERMS), 40)
            for key in ("cpu", "gpu", "memory-type", "hdr", "sensor", "pd", "gnss", "audio"):
                self.assertIn(f'id="term-{key}"', page)
            self.assertIn("IEC 60529", page)
            self.assertIn("आग से बचाव" if hi else "No fire protection is implied", page)
            self.assertIn("not guarantee 120 FPS" if not hi else "120 FPS तय नहीं", page)

    def test_info_links_work_without_javascript(self):
        for hi in (False, True):
            self.assertIn('href="#cw-spec-guide"', hint('ip', hi))
            self.assertIn('href="#cw-spec-guide"', row_hint('gpu', 'GPU', hi))
            self.assertIn(('/hi' if hi else '') +
                          '/guides/smartphone-buying-guide/#spec-glossary', prompt_link(hi))
            self.assertEqual("", row_hint("unused", "Unused", hi))

    def test_built_a06_and_guide_keep_exact_language_and_source_links(self):
        if not (PUBLIC / "sitemap.xml").is_file():
            self.skipTest("Run the public build first")
        for hi in (False, True):
            prefix = "hi/" if hi else ""
            doc = (PUBLIC / prefix / "phones/samsung-galaxy-a06-5g/index.html").read_text()
            guide = (PUBLIC / prefix / "guides/smartphone-buying-guide/index.html").read_text()
            self.assertEqual(1, doc.count('id="cw-spec-guide"'))
            self.assertEqual(1, doc.count('class="cw-spec-guide-link"'))
            self.assertIn('role="status"', doc)
            for child in ("cw-term-dialog", "<template", 'id="spec-glossary"'):
                self.assertNotIn(child, doc)
            self.assertLess(doc.index('id="cw-spec-guide"'), doc.index('class="cw-spec-sheet"'))
            self.assertEqual(1, doc.count(f'href="/{prefix}guides/smartphone-buying-guide/#spec-glossary"'))
            self.assertEqual(1, doc.count('datetime="2026-11-04"'))
            self.assertEqual(1, doc.count('datetime="2025-02-19"'))
            self.assertEqual(1, doc.count('id="box-and-protection"'))
            self.assertIn("Galaxy A06 LTE (4G)", doc)
            self.assertIn("Coupon World की पसंद: 4 GB" if hi else "Coupon World’s pick: 4 GB", doc)
            self.assertNotIn("What to check on this model", doc)
            self.assertNotIn("Key documented facts", doc)
            self.assertNotIn("खरीद से पहले इस मॉडल में क्या जाँचें?", doc)
            terms = re.findall(r'<a class="cw-term-hint" data-cw-term="([^"]+)" href="([^"]+)"', doc)
            self.assertGreaterEqual(len(terms), 10)
            self.assertGreaterEqual(sum(t == "ip" for t, _ in terms), 2)
            for t, link in terms:
                self.assertEqual("#cw-spec-guide", link)
                self.assertEqual(1, guide.count(f'id="term-{t}"'))
            self.assertIn("31 March 2030" if not hi else "31", doc)
            self.assertIn("samsung.com/in/", doc)

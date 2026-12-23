import re
import unittest
from pathlib import Path

from python.phone_link_targets import retarget

PHONES = {"oppo-reno12": {"en": "/phones/oppo-reno12/", "hi": "/hi/phones/model-specs/oppo-reno12/"},
          "vivo-t4x": {"en": "/phones/vivo-t4x-5g/", "hi": "/hi/phones/vivo-t4x-5g/"}}
PUBLIC = Path("public")


class PhoneLinkTargetTests(unittest.TestCase):
    def go(self, link, language="en"):
        return retarget(f"<main>{link}</main>", language, PHONES)[0]

    def test_english_ranking_opens_the_english_page(self):
        self.assertIn('href="/phones/oppo-reno12/"', self.go('<a href="/hi/phones/model-specs/oppo-reno12/">OPPO Reno12</a>'))

    def test_a_link_labelled_in_hindi_stays_hindi(self):
        link = '<a href="/hi/phones/model-specs/oppo-reno12/">हिंदी में</a>'
        self.assertIn(link, self.go(link))

    def test_price_in_the_query_no_longer_gives_an_empty_search(self):
        link = '<a href="/#mobileResearchSearch?q=vivo+T4x+%C2%B7+%E2%82%B918%2C999+%283+Nov+2026%29">vivo T4x · ₹18,999 (3 Nov 2026)</a>'
        self.assertIn('href="/phones/vivo-t4x-5g/"', self.go(link))
        self.assertIn('href="/hi/phones/vivo-t4x-5g/"', self.go(link, "hi"))

    def test_other_searches_are_left_alone(self):
        for q in ("phone+under+25000", "vivo+T4x+vs+OPPO+Reno12"):
            link = f'<a href="/#mobileResearchSearch?q={q}">x</a>'
            self.assertIn(link, self.go(link))

    def test_a_phone_page_keeps_its_own_search_button(self):
        link = '<a href="/#mobileResearchSearch?q=vivo+T4x">Search</a>'
        self.assertIn(link, retarget(f"<main>{link}</main>", "en", PHONES, "/phones/vivo-t4x-5g/")[0])

    @unittest.skipUnless(PUBLIC.exists(), "needs a build")
    def test_built_pages(self):
        for path in PUBLIC.rglob("*.html"):
            text = path.read_text("utf-8")
            self.assertNotRegex(text, r"mobileResearchSearch\?q=[^\"]*%E2%82%B9", str(path))
        for name in ("5g-mobile-under-30000", "5g-mobile-under-25000"):
            page = (PUBLIC / "answers" / name / "index.html").read_text("utf-8")
            links = re.findall(r'href="/hi/phones/[^"]*"[^>]*>([^<]*)<', page.split("<main", 1)[1])
            self.assertFalse([x for x in links if not re.search("[\u0900-\u097f]", x)], name)


if __name__ == "__main__":
    unittest.main()

"""Rules for the pages people can find: an answer first, described pictures, no repeated notes, under 150 KB."""
import re
import unittest
from pathlib import Path

from python.answer_first import answered
from python.page_slimming import DATES, LIMIT, TITLES, describe_pictures, once
from python.retired_pages import COMPLETE, forwards

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
SITE = "https://coupon-world.in"
NOTES = ("Exchange: no quote verified", "Bank offer: not verified here", "Illustration · not a photo of this model", "Recorded price only. Confirm",
         "Documented facts, not a measured", "No separate model page yet", "आज का दाम दुकान पर देखें।", "साक्ष्य, तुलना और खरीद से पहले जाँच", "Ties are listed by name.")


def read(route):
    path = PUBLIC / route.strip("/") if route != "/" else PUBLIC
    return (path / "index.html" if route.endswith("/") else path).read_text("utf-8")


class Units(unittest.TestCase):
    def test_a_repeated_note_is_kept_once(self):
        out = once("<main><p>Same.</p><p>Same.</p><p>Same.</p></main>", [r"<p>Same\.</p>"], "Same.", r"<main>")
        self.assertEqual(out.count("Same."), 1)
        self.assertEqual(once("<p>Same.</p>", [r"<p>Same\.</p>"], "Same.", "<main>"), "<p>Same.</p>")

    def test_a_drawing_is_never_called_a_photo(self):
        card = '<article><img src="/assets/art/x.svg" alt=""><h3>Phone A</h3></article>'
        self.assertIn('alt="Illustration, not a photo of the Phone A"', describe_pictures(card, False))
        self.assertIn('alt="Photo of the Phone A"', describe_pictures(card.replace("/art/", "/phone-photos/"), False))


@unittest.skipUnless((PUBLIC / "index.html").is_file(), "build public/ first")
class BuiltPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {"/" + p.relative_to(PUBLIC).as_posix().removesuffix("index.html"): p.read_text("utf-8")
                     for p in PUBLIC.rglob("*.html") if not p.name.startswith("google")}
        cls.sitemap = (PUBLIC / "sitemap.xml").read_text("utf-8")

    def test_every_indexable_page_opens_with_an_answer(self):
        short = [r for r, m in self.pages.items() if 'http-equiv="refresh"' not in m and not re.search(r'name="robots"[^>]*noindex', m) and not answered(m)]
        self.assertEqual(short, [])

    def test_every_picture_is_described(self):
        self.assertEqual([r for r, m in self.pages.items() if re.search(r'<img\b(?![^>]*\balt="[^"]+)[^>]*>', re.sub(r"<script.*?</script>", "", m, flags=re.S))], [])

    def test_no_page_is_heavier_than_the_limit(self):
        self.assertEqual({r: len(m.encode()) for r, m in self.pages.items() if len(m.encode()) > LIMIT}, {})

    def test_notes_are_not_repeated_on_every_card(self):
        for note in NOTES:
            self.assertEqual([r for r, m in self.pages.items() if m.count(note) > 2], [], note)

    def test_titles_fit_and_the_date_is_shown(self):
        for route, title in TITLES.items():
            self.assertLessEqual(len(title), 65)
            self.assertIn("<title>" + title.replace("&", "&amp;"), self.pages[route])
        for route, (day, _) in DATES.items():
            self.assertIn(f'datetime="{day}"', self.pages[route])

    def test_retired_pages_forward_to_a_live_page(self):
        moved = forwards(PUBLIC)
        self.assertGreater(len(moved), 60)
        for old, new in moved.items():
            self.assertIn(f'content="0; url={new}"', self.pages[old])
            self.assertIn(f'<loc>{SITE}{new.split("#")[0]}</loc>', self.sitemap)
            self.assertNotIn(f"<loc>{SITE}{old}</loc>", self.sitemap)

    def test_completed_listings_and_new_pages_are_released(self):
        new = [p + r for p in ("", "/hi") for r in ("/phones/iqoo-15/", "/phones/iqoo-neo-9-pro/", "/compare/iqoo-15-vs-oneplus-15/")]
        done = [r for r in self.pages if r.startswith("/products/") and any(r.endswith(t + "/") for t in COMPLETE)]
        self.assertEqual(len(done), len(COMPLETE))
        for route in new + done:
            page = self.pages[route]
            self.assertIn(f"<loc>{SITE}{route}</loc>", self.sitemap)
            self.assertEqual(len(re.findall(r"<h1\b", page)), 1, route)
            self.assertGreaterEqual(len(re.findall(r"<h2\b", page)), 2, route)
            self.assertNotIn('"Offer"', page)
            if "/iqoo-" in route and "/phones/" in route or route.startswith("/products/"):
                self.assertEqual(page.count('class="cw-answer"'), 1, route)


if __name__ == "__main__":
    unittest.main()

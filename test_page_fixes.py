"""Rules for the pages people can find: an answer first, described pictures, no repeated notes, under 150 KB."""
import re
import unittest
from pathlib import Path

from python.answer_first import answered
from python.page_slimming import DATES, LIMIT, TITLES, describe_pictures, once
from python.retired_pages import COMPLETE, HIDDEN, anchor, forwards, merged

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
            target = new.split("#")[0]
            self.assertNotIn('http-equiv="refresh"', self.pages[target], old)
            self.assertTrue(f"<loc>{SITE}{target}</loc>" in self.sitemap or HIDDEN.match(target), old)
            if "#" in new:
                self.assertEqual(self.pages[target].count(f'id="{new.split("#")[1]}"'), 1, old)
            self.assertNotIn(f"<loc>{SITE}{old}</loc>", self.sitemap)

    def test_completed_listings_and_new_pages_are_released(self):
        new = [p + r for p in ("", "/hi") for r in ("/phones/iqoo-15/", "/phones/iqoo-neo-9-pro/", "/compare/iqoo-15-vs-oneplus-15/")]
        done = [r for r in self.pages if r.startswith("/products/") and any(r.endswith(t + "/") for t in COMPLETE)]
        self.assertEqual(len(done), len(COMPLETE))
        for route in new + done:
            page = self.pages[route]
            self.assertEqual(f"<loc>{SITE}{route}</loc>" in self.sitemap, route in new, route)
            self.assertEqual(len(re.findall(r"<h1\b", page)), 1, route)
            self.assertGreaterEqual(len(re.findall(r"<h2\b", page)), 2, route)
            self.assertNotIn('"Offer"', page)
            if "/iqoo-" in route and "/phones/" in route or route.startswith("/products/"):
                self.assertEqual(page.count('class="cw-answer"'), 1, route)

    def test_hidden_pages_stay_open_to_visitors_and_out_of_google(self):
        hidden = [r for r, m in self.pages.items() if HIDDEN.match(r) and 'http-equiv="refresh"' not in m]
        self.assertGreater(len(hidden), 40)
        for route in hidden:
            self.assertRegex(self.pages[route], r'<meta name="robots" content="noindex,\s*follow')
            self.assertNotIn(f"<loc>{SITE}{route}</loc>", self.sitemap)

    def test_merged_answers_keep_their_picks_and_tests(self):
        """What was written for the old question is still on the site, in the page it moved to."""
        from python.unread_answers import PAGES
        for old, new in merged().items():
            hi = old.startswith("/hi")
            if old.removeprefix("/hi") not in PAGES:
                continue
            _cap, picks, _extra, _titles, _desc, heads, _short = PAGES[old.removeprefix("/hi")]
            part = self.pages[new].split(f'id="{anchor(old)}"', 1)[1].split("</section>", 1)[0]
            self.assertIn(f"<h2>{heads[int(hi)]}</h2>", part)
            self.assertEqual(re.findall(r'data-pick="([^"]+)"', part), [p[0] for p in picks], old)

    def test_every_reviewed_answer_is_listed_or_merged(self):
        """The release opens each of these on the live site, so a mismatch has to show up here first."""
        import json
        from python.crawl_focus import NOINDEX_ROUTES
        rows = json.loads((PUBLIC / "data/mobile_query_answer_coverage.json").read_text("utf-8"))["answers"]
        reviewed = {r for row in rows if row["indexable"] for r in (row["route"], row["hindi_route"])} - set(NOINDEX_ROUTES) - set(merged())
        for route in reviewed:
            self.assertIn(f"<loc>{SITE}{route}</loc>", self.sitemap)
            self.assertIn('<meta name="robots" content="index,follow', self.pages[route])

    def test_main_pages_are_not_retired(self):
        """These sit close to the retired ones, so they are named here."""
        for route in ("/answers/camera-mast-hona-chahiye-20k-tak/", "/answers/camera-sabse-acha-under-30k/", "/answers/5g-mobile-under-20000/",
                      "/seo/gaming-phone-buying-guide.html", "/seo/phones-under-10000.html", "/hi/seo/battery-mah-vs-real-runtime.html",
                      "/hi/tvs/tv-size-calculator/", "/tvs/how-to-choose/", "/hi/tvs/42-inch/", "/tvs/75-inch/"):
            self.assertIn(f"<loc>{SITE}{route}</loc>", self.sitemap)


if __name__ == "__main__":
    unittest.main()

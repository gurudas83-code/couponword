"""Format rules for finished pages: Hindi captions, disclaimer last, whole chip names, newest recorded price."""
import json
import re
import unittest
from html import unescape
from pathlib import Path

from python.page_tidy import CAPTIONS, NOTE, tidy
from python.spec_sheet import _short

PUBLIC = Path(__file__).resolve().parent / "public"
BUILT = (PUBLIC / "data/assistant_knowledge.json").is_file()


class RuleTests(unittest.TestCase):
    def test_hindi_captions_change_only_visible_text(self):
        page = '<html lang="hi-IN"><body><img alt="Illustration · not a photo of this model"><p>Illustration · not a photo of this model</p></body></html>'
        done = tidy(page)
        self.assertIn('alt="Illustration · not a photo of this model"', done)
        self.assertIn("<p>समझाने वाली तस्वीर", done)
        english = page.replace("hi-IN", "en-IN")
        self.assertEqual(tidy(english), english)

    def test_disclaimer_moves_to_the_end_once(self):
        page = '<html lang="en"><footer><p>A</p><p class="cw-disclaimer">D</p>\n<p>Link</p></footer></html>'
        self.assertEqual(tidy(page), '<html lang="en"><footer><p>A</p>\n<p>Link</p><p class="cw-disclaimer">D</p></footer></html>')
        self.assertEqual(tidy(tidy(page)), tidy(page))

    def test_chip_names_are_not_cut(self):
        for name in ("Snapdragon 6 Gen 3 Mobile Platform", "UNISOC T7250 octa-core processor", "Dimensity 7400-Turbo"):
            self.assertEqual(_short(name, 48), name)
        for sheet in ("assets/cw-spec-sheet.css", "style.css"):
            rules = re.findall(r"\.spec-tile (?:strong|small)\{[^}]*\}", (Path(__file__).resolve().parent / sheet).read_text("utf-8"))
            self.assertFalse([r for r in rules if "nowrap" in r], sheet)


@unittest.skipUnless(BUILT, "build public/ first")
class PublishedTests(unittest.TestCase):
    def test_no_english_caption_or_sold_out_line_on_hindi_pages(self):
        for path in (PUBLIC / "hi").rglob("*.html"):
            seen = unescape(re.sub(r"<[^>]+>", "\n", re.sub(r"(?s)<(script|style).*?</\1>", "", path.read_text("utf-8"))))
            for words in [c[0] for c in CAPTIONS] + ["Sold out: last listed"]:
                self.assertNotIn(words, seen, path)

    def test_disclaimer_is_last_in_every_footer(self):
        for path in PUBLIC.rglob("*.html"):
            markup = path.read_text("utf-8")
            footer = markup[markup.rfind("<footer"):markup.rfind("</footer>")] if "</footer>" in markup else ""
            notes = NOTE.findall(footer)
            if notes:
                self.assertTrue(footer.rstrip().endswith(notes[-1]), path)

    def test_new_phones_page_shows_a_price_we_already_hold(self):
        rows = {p["u"]: p.get("p") for p in json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}
        page = (PUBLIC / "phones/new-india-mobiles/index.html").read_text("utf-8")
        for block in re.findall(r"<article\b.*?</article>", page, re.S):
            route = re.search(r'href="(/phones/new-india-mobiles/[^"#]+/)"', block)
            if route and "not shown yet" in block:
                self.assertFalse(rows.get(route.group(1)), route.group(1))

    def test_lists_never_show_an_older_price_than_the_answers(self):
        saved = json.loads((Path(__file__).resolve().parent / "data/under_30000_store_checks.json").read_text("utf-8"))
        away = set(saved["not_at_pin"]["keys"]) | set(saved["unavailable"])
        names = json.loads((PUBLIC / "data/phone_directory.json").read_text("utf-8"))["phones"]
        rows = {p["n"]: p for p in json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}
        for key, check in saved["checks"].items():
            if key not in away and key in names:
                self.assertGreaterEqual(rows[names[key]["name"]]["p"][2], check["date"], key)


if __name__ == "__main__":
    unittest.main()

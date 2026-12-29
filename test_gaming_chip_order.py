import re
import unittest
from pathlib import Path

from python.answer_editorial import FOCUS, chip_class

ROUTES = ("phone-for-bgmi-under-30000", "gaming-phone-under-40000", "gaming-phone-under-20k")


class GamingChipOrderTests(unittest.TestCase):
    def test_classes_match_whole_chip_names(self):
        order = ["Qualcomm Snapdragon 8 Gen 2 Mobile Platform", "MediaTek Dimensity 8450", "MediaTek Dimensity 8350",
                 "Snapdragon 7 Gen 4", "Dimensity 7400 Ultra 5G", "Snapdragon 6 Gen 4 5G Chipset", "Exynos 1330", "MediaTek Dimensity 6300"]
        ranks = [chip_class(name) for name in order]
        self.assertEqual(ranks, sorted(ranks, reverse=True))
        self.assertEqual(len(set(ranks)), len(ranks))
        self.assertEqual(chip_class("Qualcomm Snapdragon 7s Gen 3"), chip_class("MediaTek Dimensity 7400-Turbo"))
        for unknown in (None, "", "2.4GHz, 2GHz", "UNISOC T7250 octa-core processor", "MediaTek Helio G85"):
            self.assertIsNone(chip_class(unknown))

    def test_gaming_questions_do_not_lead_with_screen_hz(self):
        for question, focus in FOCUS.items():
            if re.search("gaming|bgmi", question):
                self.assertNotEqual(focus["sort"][0], "refresh", question)

    @unittest.skipUnless(Path("public").exists(), "needs a build")
    def test_built_tables_follow_the_chip_class(self):
        for prefix in ("", "hi/"):
            for route in ROUTES:
                page = Path(f"public/{prefix}answers/{route}/index.html").read_text("utf-8")
                if 'http-equiv="refresh"' in page:  # retired duplicate, forwards to the kept answer
                    continue
                table = page.split('id="answer-compare"', 1)[1].split("</table>", 1)[0]
                self.assertNotIn("Hz के क्रम में", page)
                ranks = []
                for row in re.findall(r"<tr><th scope=\"row\">.*?</tr>", table, re.S):
                    found = [chip_class(cell) for cell in re.findall(r"<td>([^<]*)</td>", row)]
                    ranks.append(next((r for r in found if r is not None), -1))
                self.assertGreater(len(ranks), 10, route)
                self.assertEqual(ranks, sorted(ranks, reverse=True), prefix + route)


if __name__ == "__main__":
    unittest.main()

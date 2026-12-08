#!/usr/bin/env python3
"""Regression guards for all mobile search links and preserved source dates."""
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from python.mobile_research_catalogue import build_public_catalogue
from scripts.mobile_integrity_audit import catalogue_and_audit, safe_url

ROOT = Path(__file__).resolve().parent


class MobileIntegrityAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = build_public_catalogue(ROOT)
        cls.report, cls.links = catalogue_and_audit()

    def test_full_corpus_and_merchant_query_coverage(self):
        self.assertEqual(self.report["inventory"]["model_cards"], 232)
        self.assertEqual(self.report["inventory"]["discovery_records"], 235)
        self.assertEqual(self.report["inventory"]["query_corpus"], 1000)
        self.assertEqual(self.report["inventory"]["search_links"], {
            "Amazon": 232, "Flipkart": 232, "Croma": 232,
        })
        self.assertEqual(self.report["blocking_issue_count"], 0)

    def test_all_croma_links_target_phone_not_generic_category(self):
        links = []
        for card in self.catalogue["model_cards"]:
            target = next(x for x in card["retailer_search_links"] if x["retailer"] == "Croma")
            parsed = urlsplit(target["url"])
            self.assertEqual(parsed.path, "/search/")
            self.assertTrue(parse_qs(parsed.query)["text"][0])
            self.assertNotIn("/phones-and-wearables/c/1", target["url"])
            self.assertEqual(target["link_scope"], "MODEL_TARGETED_SEARCH_NOT_VERIFIED_PRODUCT")
            links.append(target["url"])
        # Existing Redmi 13 duplicate identity is flagged, not invented away.
        self.assertEqual(len(set(links)), 231)
        self.assertIn("redmi 13 5g", self.report["duplicate_display_identities"])

    def test_snapshot_dates_retain_evidence_provenance(self):
        dates = [card["research_checked_at"] for card in self.catalogue["model_cards"]]
        self.assertIn("2026-11-03", dates)
        self.assertIn("2026-11-04", dates)
        # 2026-11-29: Redmi A3 re-checked on mi.com/in (rear 8 MP, 4G only, 90 Hz).
        # 2026-12-07: exact-model OPPO corrections and one India POCO battery were re-checked.
        revised_specs = {
            "xiaomi|14": ("wired_charging_max_w", 90, "https://www.mi.com/in/product/xiaomi-14/faq/"),
            "samsung|galaxy m06 5g": ("security_support_years", 4, "https://news.samsung.com/in/samsung-launches-galaxy-m16-5g-and-galaxy-m06-5g-in-india-with-refreshed-design-and-monster-performance"),
            "poco|x7 pro 5g": ("battery_mah_typical", 6550, "https://www.mi.com/global/support/faq/details/KA-522489/"),
            "oppo|a3x 128gb": ("network_support", "4G LTE", "https://www.oppo.com/in/smartphones/series-a/a3x/specs/"),
            "oppo|a5x": ("network_support", "4G LTE", "https://www.oppo.com/in/smartphones/series-a/a5x/specs/"),
            "oppo|a38": ("display_refresh_max_hz", 90, "https://www.oppo.com/en/smartphones/series-a/a38/specs/"),
        }
        network_rereviews = {
            "oppo|f33 pro 5g": ("network_support", "5G", "https://www.oppo.com/in/smartphones/series-f/f33-pro-5g/specs/"),
            "xiaomi|14 civi": ("network_support", "5G", "https://www.mi.com/in/product/xiaomi-14-civi/specs/"),
            "xiaomi|17 ultra": ("network_support", "5G", "https://www.mi.com/in/product/xiaomi-17-ultra/specs/"),
        }
        rereviewed = set()
        for card in self.catalogue["model_cards"]:
            date = card["research_checked_at"]
            if date in ("2026-12-07", "2026-12-08"):
                key = card["model_key"]
                dated_specs = revised_specs if date == "2026-12-07" else network_rereviews
                self.assertIn(key, dated_specs)
                field, expected_value, expected_url = dated_specs[key]
                spec = card["specifications"][field]
                self.assertEqual(spec["checked_at"], date)
                self.assertEqual(spec["source_url"], expected_url)
                self.assertEqual(spec["evidence_status"], "MANUFACTURER_CORRECTED")
                self.assertEqual(spec["value"], expected_value)
                rereviewed.add(key)
            else:
                self.assertIn(date, ("2026-11-03", "2026-11-04", "2026-11-21", "2026-11-29"))
        self.assertEqual(rereviewed, set(revised_specs) | set(network_rereviews))
        self.assertEqual(dates.count("2026-12-07"), len(revised_specs))
        self.assertEqual(dates.count("2026-12-08"), len(network_rereviews))
        self.assertEqual(dates.count("2026-11-29"), 1)
        self.assertEqual(dates.count("2026-11-21"), 5)
        # 86 workbook references + five new reviewed snapshots - mismatched
        # A5x 4G/5G legacy source removed: historical only, never live offers.
        self.assertEqual(self.report["inventory"]["historical_budget_references"], 90)
        for card in self.catalogue["model_cards"]:
            ref = card.get("research_budget_reference")
            if ref:
                self.assertFalse(ref["live_offer"])
                self.assertEqual(ref["ranking_weight"], 0)

    def test_network_auditor_refuses_unknown_hosts(self):
        self.assertFalse(safe_url("https://www.amazon.in.evil.example/steal"))
        self.assertFalse(safe_url("http://www.samsung.com/in/"))
        self.assertFalse(safe_url("https://127.0.0.1:8443/"))
        self.assertFalse(safe_url("https://www.amazon.in@attacker.example/"))
        self.assertTrue(safe_url("https://www.croma.com/search/?text=Galaxy%20A56"))
        self.assertTrue(safe_url("https://www.poco.in/product-details/F7"))
        self.assertFalse(safe_url("https://www.poco.in/product-details/F7?redirect=unknown"))
        self.assertFalse(safe_url("https://www.poco.in.evil.example/product-details/F7"))


if __name__ == "__main__":
    unittest.main()

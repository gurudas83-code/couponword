import json
import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from scripts.cuelinks_model_offers import (
    allowed_offer, exact_model, fetch_live_offers, matcher, offer_section,
    publish_model_offers, valid_offer, verified_bank_terms,
)

TODAY = date(2026, 12, 4)
ROOT = "https://coupon-world.in"


def offer(i=1, **changes):
    fields = dict(id=i, title="Save on the realme P4s Lite mobile phone",
                  description="", terms="", coupon_code="", campaign_id=30,
                  status="live", start_date="2026-12-01", end_date="2026-12-31",
                  campaign_name="RealMe", tracking_url="https://clnk.in/example")
    return dict(fields, **changes)


class OfferContractTests(unittest.TestCase):
    def test_full_pagination_and_bad_partial_feed(self):
        def fetch(key, path, **params):
            page = params["page"]
            self.assertEqual(params["valid_on"], "2026-12-04")
            return {"data": [offer(page)], "meta": {"next_page": 2 if page == 1 else None}}

        self.assertEqual([x["id"] for x in fetch_live_offers("fixture", TODAY, fetch)], [1, 2])
        with self.assertRaises(ValueError):
            fetch_live_offers("fixture", TODAY, lambda *a, **k: {"data": [offer()]})

    def test_base_variant_accessory_and_generic_eligibility(self):
        aliases = {s: s for s in ("realme p4s", "realme p4s lite", "vivo x500 pro")}
        match = matcher(aliases)
        for label, result in (
            ("realme P4s Lite phone", "realme p4s lite"),
            ("realme P4s 5G phone", None),
            ("vivo X500 Pro Max phone", None),
            ("case for realme P4s Lite", None),
            ("realme P4s and realme P4s Lite eligible models", None),
            ("not valid on realme P4s Lite", None),
        ):
            self.assertEqual(exact_model(offer(title=label), aliases, match), result)

    def test_live_dates_and_allowed_media(self):
        self.assertTrue(valid_offer(offer(), TODAY))
        self.assertFalse(valid_offer(offer(end_date="2026-12-03"), TODAY))
        self.assertFalse(valid_offer(offer(tracking_url="https://clnk.in.attacker.example"), TODAY))
        self.assertFalse(valid_offer(offer(status="paused"), TODAY))
        campaign = {"id": 30, "access_status": "open", "countries": [{"id": 252}], "media": {"allowed": ["Deals"], "disallowed": ["Coupons"]}}
        self.assertTrue(allowed_offer(offer(), campaign))
        self.assertFalse(allowed_offer(offer(coupon_code="TEST"), campaign))
        self.assertFalse(allowed_offer(offer(), dict(campaign, access_status="pending")))
        self.assertFalse(allowed_offer(offer(), dict(campaign, countries=[{"iso": "US"}])))

    def test_bank_details_and_no_guessing(self):
        terms = "10% instant discount on HDFC Bank credit card EMI, up to ₹1,250 with minimum spend ₹12,000."
        linked = offer(terms=terms, coupon_code="EXAMPLE")
        self.assertEqual(verified_bank_terms(linked), terms)
        public = offer_section([linked, offer(i=2, terms="Credit and debit cards supported.")], TODAY, True)
        self.assertIn("बैंक ऑफ़र", public)
        self.assertEqual(public.count('class="cuelinks-bank-offer"'), 1)
        self.assertIn(terms, public)
        self.assertNotIn("effective price", public)
        self.assertIn("EXAMPLE", public)
        self.assertIn('rel="sponsored nofollow noopener"', public)
        self.assertEqual(verified_bank_terms(offer(terms="Up to 10% bank discount.")), "")
        for terms in ("10% store discount. HDFC Bank debit card no-cost EMI.",
                      "10% store discount, HDFC Bank debit card no-cost EMI.",
                      "10% off on the phone, HDFC Bank debit card no-cost EMI."):
            self.assertEqual(verified_bank_terms(offer(terms=terms)), "")


class StaticPublicationTests(unittest.TestCase):
    def test_only_matched_canonical_phone_pages_and_bank_subset(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root)
            paths = {
                "/phones/realme-p4s-lite/": "realme P4s Lite specifications in India",
                "/hi/phones/realme-p4s-lite/": "realme P4s Lite के स्पेसिफिकेशन",
                "/phones/under-15000/new-phone-5g/": "New Phone 5G — complete specifications and price check",
                "/phones/under-15000/": "Best phones under ₹15,000",
                "/phones/new-india-mobiles/realme-p4s-lite/": "realme P4s Lite",
                "/phones/redirected-page/": "realme P4s Lite specifications in India",
            }
            data = out / "data"
            data.mkdir()
            (data / "mobile_research_catalogue.json").write_text(
                json.dumps({"model_cards": [{"brand": "vivo", "model": "X500 Pro Max"}]}))
            sitemap = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            for route, h1 in paths.items():
                p = out / route.strip("/") / "index.html"
                p.parent.mkdir(parents=True, exist_ok=True)
                canonical = "/phones/realme-p4s-lite/" if "redirected" in route else route
                head = f'<link rel="canonical" href="{ROOT}{canonical}">'
                if "new-india-mobiles" in route:
                    head += '<meta name="robots" content="noindex,follow">'
                p.write_text(head + f"<main><h1>{h1}</h1></main>", encoding="utf-8")
                if "new-india-mobiles" not in route and "redirected" not in route:
                    sitemap += f"<url><loc>{ROOT}{route}</loc></url>"
            sitemap += "</urlset>"
            (out / "sitemap.xml").write_text(sitemap, encoding="utf-8")

            def fetch(key, path, **kwargs):
                if path == "/offers":
                    return {"data": [
                        offer(terms="10% off on HDFC Bank credit card, up to ₹1000."),
                        offer(2, title="vivo X500 Pro Max smartphone"),
                        offer(3, end_date="2026-12-03"),
                        offer(4, title="Save on New Phone 5G", campaign_id=31),
                        offer(5, title="Save on all smartphones")
                    ], "meta": {"next_page": None}}
                return {"data": {"id": int(path.rsplit("/", 1)[-1]),
                                 "access_status": "approved", "countries": [{"iso": "IN"}],
                                 "media": {"allowed": ["Deals"] if path.endswith("30") else []}}}

            with patch.dict(os.environ, {"CUELINKS_API_KEY": "fixture"}):
                report = publish_model_offers(out, today=TODAY, get=fetch)

            self.assertEqual(report["canonical_models"], 2)
            self.assertEqual(report["updated_canonical_pages"], 3)
            self.assertEqual(report["model_without_canonical_page"], 1)
            self.assertEqual(report["bank_offers"], 1)
            self.assertEqual(report["campaign_not_verified_or_disallowed"], 1)
            self.assertEqual(report["invalid_or_inactive"], 1)
            self.assertEqual(report["updated_noindex_pages"], 1)
            self.assertEqual(report["unmatched_or_ambiguous_including_nonphone"], 1)
            for route, _ in paths.items():
                rendered = (out / route.strip("/") / "index.html").read_text(encoding="utf-8")
                self.assertEqual('id="model-cuelinks-offers"' in rendered, "realme-p4s-lite" in route)
            self.assertEqual((out / "sitemap.xml").read_text(encoding="utf-8"), sitemap)


if __name__ == "__main__":
    unittest.main()

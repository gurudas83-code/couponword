from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from scripts.cuelinks_coupon_directory import MARK, collect, publish
DAY=date(2026,12,27)
def offer(**kw):
    return dict(id=3,campaign_id=2,campaign_name="Sample Grocer",title="Grocery offer",status="live",
                start_date="2026-12-26",end_date="2026-12-31",coupon_code="TEST20",
                tracking_url="https://linksredirect.com/sample",terms="Minimum cart <check>")|kw

def campaign(**kw):
    return {"id":2,"name":"Sample Grocer","access_status":"approved","countries":[{"iso":"IN"}],
            "media":{"allowed":["Coupons","Deals"],"disallowed":[]},
            "platforms":{"allowed":["Web","Mobile Web"],"disallowed":[]}}|kw

class DirectoryTest(unittest.TestCase):
    def test_valid_store_and_scope(self):
        with TemporaryDirectory() as d:
            p=Path(d)
            mobile='<section id="phoneDeals"><article>Existing phones</article></section>'
            (p/"index.html").write_text(mobile+MARK)
            o=[offer(),offer(id=4),offer(id=5,coupon_code="",title="Another grocery deal")]
            self.assertEqual(publish(p,o,DAY,"complete",{},lambda _:campaign()),(2,0))
            h=(p/"index.html").read_text()
            self.assertTrue(h.startswith(mobile))
            self.assertEqual(h.count('href="/coupons/"'),1)
            text=(p/"coupons/index.html").read_text()
            for snippet in ("TEST20","Deal · no code","Minimum cart &lt;check&gt;","2026-12-31",
                            'data-feed-date="2026-12-27"','rel="sponsored nofollow',
                            "noindex,follow"):
                self.assertIn(snippet,text)

    def test_declines_unverified_or_invalid_rows(self):
        for r,c in [
          (offer(),campaign(access_status="pending")),
          (offer(end_date="2026-12-26"),campaign()),
          (offer(start_date="2026-12-29"),campaign()),
          (offer(tracking_url="http://linksredirect.com/foo"),campaign()),
          (offer(tracking_url="https://linksredirect.com.example/foo"),campaign()),
          (offer(),campaign(countries=[{"iso":"US"}])),
          (offer(),campaign(platforms={"allowed":["Android App"],"disallowed":["Web"]})),
          (offer(),campaign(media={"allowed":["Deals"],"disallowed":["Coupons"]})),
          (offer(),campaign(name="Amazon India")),
          (offer(campaign_name="Flipkart"),campaign()),
          (offer(title="Mobile phone offer"),campaign()),
          (offer(title="Casino grocery offer"),campaign()),
        ]:
            with self.subTest(r=r,c=c):
                self.assertFalse(collect([r],DAY,{},lambda _:c)[0])

    def test_failed_feed_without_synthetic_offers(self):
        with TemporaryDirectory() as d:
            p=Path(d)
            (p/"index.html").write_text(MARK)
            self.assertEqual(publish(p,[offer()],DAY,"feed_unavailable",{},lambda _:self.fail()),(0,0))
            h=(p/"coupons/index.html").read_text()
            self.assertIn("could not be verified",h)
            self.assertNotIn("TEST20",h)

if __name__=="__main__":
    unittest.main()

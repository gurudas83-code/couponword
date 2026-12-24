"""Paid price calls must never start from a schedule or an ordinary push."""
import unittest
from pathlib import Path

FLOWS = Path(__file__).parent / ".github/workflows"


class PaidCallsByHandTest(unittest.TestCase):
    def test_daily_build_collects_only_when_asked(self):
        text = (FLOWS / "public-pages-artifact.yml").read_text("utf-8")
        line = next(x for x in text.splitlines() if x.strip().startswith("COLLECT:"))
        self.assertEqual(line.strip(), "COLLECT: ${{ (github.event_name == 'workflow_dispatch' && inputs.refresh_top30) }}")
        self.assertIn('if [[ "$COLLECT" == "true" ]]; then', text)

    def test_affiliate_refresh_has_no_schedule(self):
        self.assertNotIn("cron:", (FLOWS / "affiliate-price-refresh.yml").read_text("utf-8"))

    def test_collector_stops_when_payment_is_refused(self):
        text = (Path(__file__).parent / "scripts/daily_phone_prices.py").read_text("utf-8")
        self.assertIn("error.code in (401, 402, 403, 429)", text)


if __name__ == "__main__":
    unittest.main()

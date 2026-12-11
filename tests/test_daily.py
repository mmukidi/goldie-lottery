"""Daily report and the static site stay on the logged numbers."""
import datetime as dt
import os
import tempfile
import unittest
from zoneinfo import ZoneInfo

import lotto_data
import lotto_report
import lotto_score
import lotto_site

ET = ZoneInfo("America/New_York")
NOW = dt.datetime(2026, 12, 6, 19, 0, tzinfo=ET)


def _seed(folder):
    lotto_data._write_if_changed(lotto_data.draws_path("powerball", folder), [
        (dt.date(2026, 10, 14), [3, 34, 37, 42, 46], 20, None),
        (dt.date(2026, 10, 17), [12, 13, 24, 32, 35], 11, 3),
    ])
    lotto_data._write_if_changed(lotto_data.draws_path("megamillions", folder), [
        (dt.date(2026, 10, 20), [13, 28, 33, 35, 48], 3, None),
    ])
    lotto_score.commit_pick_set(lotto_score.picks_path(folder), [{
        "game": "powerball", "target_date": "2026-10-17",
        "strategy": "Formula (frequency + due + hot)",
        "whites": "12 14 58 64 65", "bonus": 11,
        "generated_at": "2026-10-16T18:00:00", "version": "1",
        "weights": "w=0.45/0.25/0.30/h20;b=0.45/0.25/0.30/h20",
    }], now=dt.datetime(2026, 10, 16, 18, 0, tzinfo=ET))
    lotto_score.score_pending(folder, now=NOW)


class SpendTests(unittest.TestCase):
    def test_jackpot_ladder(self):
        self.assertEqual(lotto_report.spend_plan(50_000_000), {"drawings": 1, "lines": 1, "known": True})
        self.assertEqual(lotto_report.spend_plan(110_000_000)["lines"], 2)
        self.assertEqual(lotto_report.spend_plan(110_000_000)["drawings"], 1)
        self.assertEqual(lotto_report.spend_plan(200_000_000), {"drawings": 2, "lines": 2, "known": True})
        self.assertEqual(lotto_report.spend_plan(499_000_000)["drawings"], 2)
        self.assertEqual(lotto_report.spend_plan(500_000_000), {"drawings": 3, "lines": 3, "known": True})
        self.assertEqual(lotto_report.spend_plan(781_000_000)["drawings"], 3)
        self.assertFalse(lotto_report.spend_plan(None)["known"])

    def test_jackpot_parsers(self):
        page = (
            '<span>Estimated Jackpot</span><span class="game-jackpot-number">$110 Million</span>'
            '<span>Cash Value</span><span class="game-jackpot-number">$46.3 Million</span>'
        )
        parsed = lotto_data.parse_powerball_jackpot(page)
        self.assertEqual(parsed["annuity"], 110_000_000)
        self.assertEqual(parsed["cash"], 46_300_000)
        parsed = lotto_data.parse_megamillions_jackpot(
            '{"Jackpot": {"NextPrizePool": 781000000.0, "NextCashValue": 328000000.0}}')
        self.assertEqual(parsed["annuity"], 781_000_000)
        self.assertEqual(parsed["cash"], 328_000_000)


class DailyTests(unittest.TestCase):
    def test_report_marks_hits_and_names_the_cutoff(self):
        with tempfile.TemporaryDirectory() as folder:
            _seed(folder)
            report_dir = os.path.join(folder, "reports")
            lotto_score.write_reports(folder, report_dir, include_tuner=False, now=NOW)
            daily, _json_path = lotto_report.write_daily(folder, report_dir, now=NOW)
            text = open(daily, encoding="utf-8").read()
            self.assertIn("Last updated:", text)
            self.assertIn("### Latest winning draw", text)
            self.assertIn("### Next draw", text)
            self.assertIn("## Mega Millions", text)
            self.assertIn("**12**", text)
            self.assertNotIn("**14**", text)
            self.assertIn("Power Play **3×**", text)
            self.assertIn("Sales cutoff **10:00 PM ET**", text)
            self.assertIn("## What we missed", text)
            self.assertIn("## What to try next time", text)
            self.assertIn(lotto_report.HONESTY, text)
            archived = os.path.join(report_dir, "archive", "2026-12-06.md")
            self.assertEqual(open(archived, encoding="utf-8").read(), text)
            site = os.path.join(folder, "site")
            lotto_site.build_site(report_dir, site)
            page = open(os.path.join(site, "index.html"), encoding="utf-8").read()
            self.assertIn('class="ball hit"', page)
            self.assertIn("12 ✓", page)
            self.assertIn("10:00 PM ET", page)
            self.assertIn('id="tab-pb"', page)
            self.assertIn('id="tab-mm"', page)
            self.assertIn("Last updated (ET):", page)
            self.assertNotIn("google-analytics", page.lower())
            self.assertNotIn("<script src", page.lower())
            self.assertIn("data-draw", page)
            self.assertIn('id="tab-both"', page)
            self.assertIn("Both games", page)
            self.assertIn("Past winning numbers", page)
            self.assertIn("1-year hot and cold", page)
            self.assertIn("Red Hot", page)
            self.assertIn("Every combination has the same odds", page)
            self.assertNotIn("google-analytics", page.lower())
            self.assertNotIn("http://", page.lower().replace("https://mmukidi.github.io/goldie-lottery/", ""))
            self.assertTrue(os.path.exists(os.path.join(site, "archive", "2026-12-06.html")))
            self.assertTrue(os.path.exists(os.path.join(site, "archive", "index.html")))


if __name__ == "__main__":
    unittest.main()

"""Official-page fallback and the health check that catches missing draws or picks."""
import datetime as dt
import json
import tempfile
import unittest
from zoneinfo import ZoneInfo

import lotto_data
import lotto_health
import lotto_score
from lotto_data import GAMES

ET = ZoneInfo("America/New_York")
PB = GAMES["powerball"]["dataset"]
MM = GAMES["megamillions"]["dataset"]

VA_TEXT = """Results for Powerball
12/9/2026; 11,19,46,47,60; Powerball: 5
12/7/2026; 3,6,19,60,69; Powerball: 19
"""
MM_PAYLOAD = '<string xmlns="http://tempuri.org/">' + json.dumps({
    "Drawing": {"PlayDate": "2026-12-11T00:00:00", "N1": 41, "N2": 19, "N3": 33, "N4": 40,
                "N5": 10, "MBall": 1, "Megaplier": -1},
    "Jackpot": {"NextPrizePool": 60000000.0, "NextCashValue": 25400000.0},
}) + "</string>"


def _row(when, numbers, mega=None):
    item = {"draw_date": f"{when}T00:00:00.000", "winning_numbers": numbers}
    if mega is not None:
        item["mega_ball"] = str(mega)
    return item


def _pick(game, target):
    return [{
        "game": game, "target_date": target, "strategy": "Formula (frequency + due + hot)",
        "whites": "1 2 3 4 5", "bonus": 1, "generated_at": f"{target}T08:00:00", "version": "1",
        "weights": "fixed",
    }]


class OfficialFallbackTests(unittest.TestCase):
    def test_parsers(self):
        pb = lotto_data.parse_va_powerball(VA_TEXT)
        self.assertEqual(pb[0], (dt.date(2026, 12, 9), [11, 19, 46, 47, 60], 5, None))
        mm = lotto_data.parse_megamillions_latest(MM_PAYLOAD)
        self.assertEqual(mm, [(dt.date(2026, 12, 11), [10, 19, 33, 40, 41], 1, None)])
        with self.assertRaises(ValueError):
            lotto_data.parse_va_powerball("<html>maintenance</html>")

    def test_fallback_fills_only_a_missing_draw(self):
        now = dt.datetime(2026, 12, 12, 18, 0, tzinfo=ET)
        feed = {PB: [_row("2026-12-09", "11 19 46 47 60 05")],
                MM: [_row("2026-12-08", "29 32 42 45 57", mega=15)]}
        asked = []

        def official(game):
            asked.append(game)
            return lotto_data.parse_megamillions_latest(MM_PAYLOAD)

        with tempfile.TemporaryDirectory() as folder:
            results = lotto_data.refresh(folder, fetch=lambda ds: feed[ds], now=now, official=official)
            self.assertEqual(asked, ["megamillions"])  # Powerball was current
            mm = {item["game"]: item for item in results}["megamillions"]
            self.assertEqual(mm["added_official"], 1)
            self.assertIn("official results page", mm["message"])
            self.assertEqual(lotto_data.load_draws("megamillions", folder)[0][0], dt.date(2026, 12, 11))

    def test_fallback_failure_does_not_break_refresh(self):
        now = dt.datetime(2026, 12, 12, 18, 0, tzinfo=ET)

        def broken(game):
            raise ValueError("page down")

        with tempfile.TemporaryDirectory() as folder:
            results = lotto_data.refresh(folder, fetch=lambda ds: [], now=now, official=broken)
            self.assertTrue(all(item["official_error"] for item in results))
            self.assertFalse(any(item["failed"] for item in results))


class HealthTests(unittest.TestCase):
    def _seed(self, folder, mm_latest):
        lotto_data._write_if_changed(lotto_data.draws_path("powerball", folder), [
            (dt.date(2026, 12, 9), [11, 19, 46, 47, 60], 5, None)])
        lotto_data._write_if_changed(lotto_data.draws_path("megamillions", folder), [
            (mm_latest, [10, 19, 33, 40, 41], 1, None)])
        path = lotto_score.picks_path(folder)
        for game, target in (("powerball", "2026-12-09"), ("megamillions", "2026-12-08"),
                             ("megamillions", "2026-12-11")):
            lotto_score.commit_pick_set(path, _pick(game, target),
                                        now=dt.datetime(2026, 12, 1, 9, 0, tzinfo=ET))

    def test_stale_draw_is_reported_after_12_hours(self):
        with tempfile.TemporaryDirectory() as folder:
            self._seed(folder, dt.date(2026, 12, 8))
            early = lotto_health.check(folder, now=dt.datetime(2026, 12, 12, 8, 0, tzinfo=ET))
            self.assertEqual(early, [])
            late = lotto_health.check(folder, now=dt.datetime(2026, 12, 12, 12, 0, tzinfo=ET))
            self.assertEqual(len(late), 1)
            self.assertIn("Mega Millions", late[0])
            self.assertIn("2026-12-11", late[0])

    def test_missing_picks_are_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            self._seed(folder, dt.date(2026, 12, 11))
            # Saturday evening: Powerball draws tonight and nothing is logged.
            found = lotto_health.check(folder, now=dt.datetime(2026, 12, 12, 19, 0, tzinfo=ET))
            self.assertTrue(any("tonight's picks" in item for item in found))
            # Monday morning: Saturday's Powerball draw passed with no picks.
            lotto_data._write_if_changed(lotto_data.draws_path("powerball", folder), [
                (dt.date(2026, 12, 12), [1, 2, 3, 4, 5], 6, None)])
            found = lotto_health.check(folder, now=dt.datetime(2026, 12, 14, 9, 0, tzinfo=ET))
            self.assertTrue(any("no picks were logged for the 2026-12-12" in item for item in found))

    def test_healthy_note(self):
        note = lotto_health.render([], now=dt.datetime(2026, 12, 12, 9, 0, tzinfo=ET))
        self.assertIn("All draws are current", note)


if __name__ == "__main__":
    unittest.main()

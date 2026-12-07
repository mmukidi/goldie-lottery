"""Refresh is idempotent, deduped by date, and checked against each matrix era."""
import datetime as dt
import os
import tempfile
import unittest
from zoneinfo import ZoneInfo

import lotto_data
from lotto_data import GAMES

ET = ZoneInfo("America/New_York")
PB = GAMES["powerball"]["dataset"]
MM = GAMES["megamillions"]["dataset"]


def _row(when, numbers, mega=None, multiplier=None):
    item = {"draw_date": f"{when}T00:00:00.000", "winning_numbers": numbers}
    if mega is not None:
        item["mega_ball"] = str(mega)
    if multiplier is not None:
        item["multiplier"] = str(multiplier)
    return item


class RefreshTests(unittest.TestCase):
    def test_eras_dedupe_ranges_and_multiplier(self):
        feed = {
            PB: [
                _row("2015-10-03", "06 26 33 44 46 04"),  # old 5/59 matrix; in range by chance
                _row("2015-10-07", "18 30 40 48 52 09", multiplier=3),
                _row("2015-10-07", "18 30 40 48 52 09", multiplier=3),  # duplicate
                _row("2015-10-10", "12 27 29 43 68 27"),  # bonus 27 is illegal
                _row("2015-10-14", "70 20 29 31 40 01"),  # white 70 is illegal
                _row("2015-10-17", "15 15 29 31 40 01"),  # repeated white
                _row("2026-12-05", "03 08 36 38 44 07", multiplier=2),
            ],
            MM: [
                _row("2017-10-27", "17 27 41 51 52", mega=13),  # before the 5/70 era
                _row("2017-10-31", "06 28 31 52 53", mega=12, multiplier=4),
                _row("2025-04-04", "11 28 35 37 69", mega=25),
                _row("2025-04-08", "10 16 50 60 61", mega=25),  # bonus 25 ended
                _row("2025-04-08", "10 16 50 60 61", mega=17),
                _row("2026-12-04", "10 17 23 33 49", mega=13),
            ],
        }
        with tempfile.TemporaryDirectory() as folder:
            first = lotto_data.refresh(folder, fetch=lambda dataset: feed[dataset])
            by_game = {item["game"]: item for item in first}
            self.assertGreater(by_game["powerball"]["ignored"], 0)
            self.assertGreater(by_game["powerball"]["bad"], 0)
            self.assertGreater(by_game["megamillions"]["bad"], 0)
            pb = lotto_data.load_draws("powerball", folder)
            self.assertEqual([row[0] for row in pb], [dt.date(2026, 12, 5), dt.date(2015, 10, 7)])
            self.assertTrue(all(len(row) == 3 for row in pb))
            details = {row["date"]: row for row in lotto_data.load_details("powerball", folder)}
            self.assertEqual(details[dt.date(2026, 12, 5)]["multiplier"], 2)
            self.assertEqual(details[dt.date(2015, 10, 7)]["multiplier"], 3)
            mm = lotto_data.load_draws("megamillions", folder)
            self.assertEqual([row[0] for row in mm], [dt.date(2026, 12, 4), dt.date(2025, 4, 8)])
            self.assertEqual(mm[1][2], 17)
            history = lotto_data.load_history("megamillions", folder)
            dates = [row[0] for row in history]
            self.assertIn(dt.date(2017, 10, 31), dates)
            self.assertIn(dt.date(2025, 4, 4), dates)
            self.assertNotIn(dt.date(2017, 10, 27), dates)
            old = lotto_data.load_mm_old_format_2025(folder)
            self.assertEqual([row[0] for row in old], [dt.date(2025, 4, 4)])
            paths = [
                lotto_data.draws_path("powerball", folder),
                lotto_data.draws_path("megamillions", folder),
                lotto_data.bonus25_path(folder),
            ]
            before = [open(path, encoding="utf-8").read() for path in paths]
            second = lotto_data.refresh(folder, fetch=lambda dataset: feed[dataset])
            after = [open(path, encoding="utf-8").read() for path in paths]
            self.assertEqual(before, after)
            self.assertTrue(all(item["added"] == 0 for item in second))

    def test_conflict_keeps_the_stored_draw(self):
        with tempfile.TemporaryDirectory() as folder:
            lotto_data.refresh(folder, fetch=lambda dataset: {
                PB: [_row("2026-12-05", "03 08 36 38 44 07", multiplier=2)],
                MM: [],
            }[dataset])
            again = lotto_data.refresh(folder, fetch=lambda dataset: {
                PB: [_row("2026-12-05", "01 02 03 04 05 06", multiplier=9)],
                MM: [],
            }[dataset])
            stored = lotto_data.load_draws("powerball", folder)[0]
            self.assertEqual(stored[1:], ([3, 8, 36, 38, 44], 7))
            self.assertEqual(lotto_data.load_details("powerball", folder)[0]["multiplier"], 2)
            self.assertEqual(again[0]["conflicts"], 1)


class ClockTests(unittest.TestCase):
    def test_last_expected_draw(self):
        monday_noon = dt.datetime(2026, 12, 7, 12, 0, tzinfo=ET)
        monday_night = dt.datetime(2026, 12, 7, 23, 30, tzinfo=ET)
        tuesday_noon = dt.datetime(2026, 12, 8, 12, 0, tzinfo=ET)
        self.assertEqual(lotto_data.last_expected_draw("powerball", monday_noon), dt.date(2026, 12, 5))
        self.assertEqual(lotto_data.last_expected_draw("megamillions", monday_noon), dt.date(2026, 12, 4))
        self.assertEqual(lotto_data.last_expected_draw("powerball", monday_night), dt.date(2026, 12, 7))
        self.assertEqual(lotto_data.last_expected_draw("megamillions", tuesday_noon), dt.date(2026, 12, 4))
        self.assertEqual(lotto_data.last_expected_draw("powerball", tuesday_noon), dt.date(2026, 12, 7))

    def test_sales_cutoff_is_10_pm_et(self):
        target = dt.date(2026, 10, 17)
        self.assertFalse(lotto_data.logging_closed(target, dt.datetime(2026, 10, 17, 21, 59, tzinfo=ET)))
        self.assertTrue(lotto_data.logging_closed(target, dt.datetime(2026, 10, 17, 22, 0, tzinfo=ET)))
        self.assertFalse(lotto_data.logging_closed(target, dt.datetime(2026, 10, 16, 23, 30, tzinfo=ET)))


if __name__ == "__main__":
    unittest.main()

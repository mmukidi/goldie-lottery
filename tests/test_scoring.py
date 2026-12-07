"""Match counts, base prize tiers, and the rule that a logged line is never rewritten."""
import datetime as dt
import os
import tempfile
import unittest
from zoneinfo import ZoneInfo

import lotto_score
from lotto_score import commit_pick_set, prize_for, score_line, score_pending, white_mean_var

ET = ZoneInfo("America/New_York")


def _line(game, target, strategy, whites, bonus, generated="2026-10-16T18:00:00"):
    return {
        "game": game, "target_date": target, "strategy": strategy,
        "whites": whites, "bonus": bonus, "generated_at": generated,
        "version": "1", "weights": "fixed",
    }


class PrizeTests(unittest.TestCase):
    def test_powerball_base_table(self):
        when = dt.date(2026, 10, 17)
        expected = {
            (5, True): ("jackpot", None), (5, False): ("5", 1_000_000),
            (4, True): ("4+PB", 50_000), (4, False): ("4", 100),
            (3, True): ("3+PB", 100), (3, False): ("3", 7),
            (2, True): ("2+PB", 7), (2, False): ("none", 0),
            (1, True): ("1+PB", 4), (1, False): ("none", 0),
            (0, True): ("0+PB", 4), (0, False): ("none", 0),
        }
        for key, value in expected.items():
            self.assertEqual(prize_for("powerball", when, *key), value)

    def test_megamillions_base_tables(self):
        self.assertEqual(prize_for("megamillions", dt.date(2026, 10, 20), 0, True), ("0+MB", 5))
        self.assertEqual(prize_for("megamillions", dt.date(2026, 10, 20), 1, True), ("1+MB", 7))
        self.assertEqual(prize_for("megamillions", dt.date(2025, 4, 4), 0, True), ("0+MB", 2))
        self.assertEqual(prize_for("megamillions", dt.date(2025, 4, 4), 1, True), ("1+MB", 4))
        self.assertEqual(prize_for("megamillions", dt.date(2026, 10, 20), 5, True)[1], None)

    def test_match_counts(self):
        scored = score_line(
            "powerball", dt.date(2026, 10, 17),
            [1, 2, 3, 9, 10], 7, [1, 2, 3, 4, 5], 7)
        self.assertEqual(scored["white_matches"], 3)
        self.assertEqual(scored["special_match"], 1)
        self.assertEqual(scored["hit_whites"], "1 2 3")
        self.assertEqual(scored["missed_winners"], "4 5")
        self.assertEqual(scored["prize_tier"], "3+PB")
        self.assertEqual(scored["base_prize"], "100")

    def test_white_expectation_is_25_over_pool(self):
        self.assertEqual(white_mean_var(69)[0], 25 / 69)
        self.assertEqual(white_mean_var(70)[0], 25 / 70)


class LogTests(unittest.TestCase):
    def test_cutoff_and_existing_set_do_not_rewrite(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "picks_log.csv")
            rows = [_line("powerball", "2026-10-17", "Formula (frequency + due + hot)", "3 14 58 64 65", 14)]
            added, status = commit_pick_set(path, rows, now=dt.datetime(2026, 10, 17, 21, 0, tzinfo=ET))
            self.assertEqual((added, status), (1, "added"))
            original = open(path, encoding="utf-8").read()
            changed = [_line("powerball", "2026-10-17", "Hot streak (fast decay)", "1 2 3 4 5", 9)]
            added, status = commit_pick_set(path, changed, now=dt.datetime(2026, 10, 17, 12, 0, tzinfo=ET))
            self.assertEqual((added, status), (0, "exists"))
            self.assertEqual(open(path, encoding="utf-8").read(), original)
            late = [_line("powerball", "2026-10-21", "Formula (frequency + due + hot)", "1 2 3 4 5", 1)]
            added, status = commit_pick_set(
                path, late, now=dt.datetime(2026, 10, 21, 22, 0, tzinfo=ET), actual_known=False)
            self.assertEqual((added, status), (0, "cutoff"))
            self.assertEqual(open(path, encoding="utf-8").read(), original)
            added, status = commit_pick_set(
                path, late, now=dt.datetime(2026, 10, 21, 12, 0, tzinfo=ET), actual_known=True)
            self.assertEqual((added, status), (0, "cutoff"))
            self.assertEqual(open(path, encoding="utf-8").read(), original)

    def test_old_header_keeps_the_original_picks(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "picks_log.csv")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("game,target_date,strategy,whites,bonus,generated_at\n")
                fh.write("powerball,2026-10-17,Formula (frequency + due + hot),3 14 58 64 65,14,2026-10-16T22:53:29\n")
            new = [_line("megamillions", "2026-12-08", "Formula (frequency + due + hot)", "1 2 3 4 5", 6,
                         generated="2026-12-06T19:00:00")]
            added, status = commit_pick_set(path, new, now=dt.datetime(2026, 12, 6, 19, 0, tzinfo=ET))
            self.assertEqual((added, status), (1, "added"))
            rows = lotto_score.read_picks(path)
            original = rows[0]
            self.assertEqual(original["whites"], "3 14 58 64 65")
            self.assertEqual(original["bonus"], "14")
            self.assertEqual(original["generated_at"], "2026-10-16T22:53:29")
            self.assertEqual(original["strategy"], "Formula (frequency + due + hot)")
            self.assertEqual(rows[1]["target_date"], "2026-12-08")


class ScoreFileTests(unittest.TestCase):
    def test_score_once(self):
        with tempfile.TemporaryDirectory() as folder:
            lotto_data_write(folder)
            log = os.path.join(folder, "picks_log.csv")
            commit_pick_set(log, [
                _line("powerball", "2026-10-17", "Formula (frequency + due + hot)", "12 14 58 64 65", 11),
                _line("powerball", "2026-10-17", "Overdue gaps", "8 27 43 48 60", 21),
            ], now=dt.datetime(2026, 10, 16, 18, 0, tzinfo=ET))
            log_bytes = open(log, encoding="utf-8").read()
            added = score_pending(folder, now=dt.datetime(2026, 12, 6, 19, 0, tzinfo=ET))
            self.assertEqual(added, 2)
            scored_bytes = open(lotto_score.scored_path(folder), encoding="utf-8").read()
            self.assertIn("1+PB", scored_bytes)  # white 12 plus the Powerball
            again = score_pending(folder, now=dt.datetime(2026, 12, 7, 8, 0, tzinfo=ET))
            self.assertEqual(again, 0)
            self.assertEqual(open(lotto_score.scored_path(folder), encoding="utf-8").read(), scored_bytes)
            self.assertEqual(open(log, encoding="utf-8").read(), log_bytes)


def lotto_data_write(folder):
    import lotto_data
    lotto_data._write_if_changed(lotto_data.draws_path("powerball", folder), [
        (dt.date(2026, 10, 14), [3, 34, 37, 42, 46], 20, None),
        (dt.date(2026, 10, 17), [12, 13, 24, 32, 35], 11, 3),
    ])
    lotto_data._write_if_changed(lotto_data.draws_path("megamillions", folder), [
        (dt.date(2026, 10, 20), [13, 28, 33, 35, 48], 3, None),
    ])


if __name__ == "__main__":
    unittest.main()

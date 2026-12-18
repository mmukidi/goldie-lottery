"""Closeness score, key-number wheels, popularity flags, freshness and Consensus vote."""
import datetime as dt
import itertools
import random
import tempfile
import unittest

import lotto_closeness as C
import lotto_predictor as P
import lotto_plan
from unittest.mock import patch
import os
import lotto_score
import lotto_wheel as W
from lotto_data import GAMES


def fake_history(seed, n=160, pool=69, bonus=26):
    rng = random.Random(seed)
    return [(sorted(rng.sample(range(1, pool + 1), 5)), rng.randint(1, bonus)) for _ in range(n)]


class ClosenessTests(unittest.TestCase):
    def test_perfect_and_parts(self):
        self.assertEqual(C.closeness([1, 2, 3, 4, 5], 6, [1, 2, 3, 4, 5], 6, 69, 26)["score"], 100.0)
        part = C.closeness([2, 11, 30, 41, 60], 7, [1, 11, 31, 42, 66], 8, 69, 26)
        self.assertEqual(part["exact"], 10)          # 11
        self.assertEqual(part["near_misses"], 3)     # 2~1, 30~31, 41~42
        self.assertEqual(part["bonus"], 3)           # 7~8
        self.assertLessEqual(part["score"], 100)

    def test_near_miss_used_once(self):
        part = C.closeness([10, 20, 30, 40, 50], 1, [11, 9, 60, 61, 62], 2, 69, 26)
        self.assertEqual(part["near_misses"], 1)     # 10 can pair with 11 or 9, not both
        part2 = C.closeness([10, 20, 30, 40, 50], 1, [11, 9, 60, 61, 62], 2, 69, 26)
        self.assertEqual(part, part2)

    def test_chance_baseline_is_stable(self):
        mean, sd = C.chance(69, 26)
        self.assertTrue(20 < mean < 32 and 5 < sd < 20)

    def test_number_part_does_not_depend_on_shape(self):
        shaped, plain = C.chance_parts(69, 26), C.chance_parts(69, 26, shaped=False)
        self.assertLess(abs(shaped["numbers"] - plain["numbers"]), 0.5)
        self.assertGreater(shaped["shape"], plain["shape"])     # typical shape earns shape points

    def test_parts_add_up(self):
        part = C.closeness([2, 11, 30, 41, 60], 7, [1, 11, 31, 42, 66], 8, 69, 26)
        self.assertAlmostEqual(part["numbers"] + part["shape"], part["score"], places=1)

    def test_leaderboard_ranks_and_skips_unscored(self):
        rows = [
            {"strategy": "A", "target_date": "2026-01-01", "whites": "1 2 3 4 5", "bonus": 6,
             "actual_whites": "1 2 3 4 5", "actual_bonus": 6},
            {"strategy": "B", "target_date": "2026-01-01", "whites": "60 61 62 63 64", "bonus": 20,
             "actual_whites": "1 2 3 4 5", "actual_bonus": 6},
            {"strategy": "B", "target_date": "2026-01-03", "whites": "1 2 3 4 5", "bonus": 6,
             "actual_whites": "", "actual_bonus": ""},
        ]
        board = C.leaderboard(rows, 69, 26)
        self.assertEqual([r["strategy"] for r in board["rows"]], ["A", "B"])
        self.assertEqual(board["rows"][1]["draws"], 1)


class WheelTests(unittest.TestCase):
    def test_guarantees_hold(self):
        ranked = list(range(1, 70))
        bonus = list(range(1, 27))
        for n, (keys, t) in ((3, (7, 2)), (4, (6, 3)), (5, (7, 3))):
            w = W.wheel(ranked, bonus, n)
            lines = [l for l, _ in w["lines"]]
            self.assertEqual(len(lines), n)
            self.assertEqual(len(w["keys"]), keys)
            self.assertEqual(w["t"], t)
            self.assertTrue(W._covers(lines, w["keys"], t), (n, lines))
            self.assertEqual(len({b for _, b in w["lines"]}), n)      # different bonus each line
            for l in lines:
                self.assertEqual(len(set(l)), 5)

    def test_two_lines_says_no_full_guarantee(self):
        w = W.wheel(list(range(1, 70)), list(range(1, 27)), 2)
        self.assertIsNone(w["t"])
        self.assertIn("can't guarantee", w["guarantee"])
        lines = [set(l) for l, _ in w["lines"]]
        pairs = set(itertools.combinations(w["keys"], 2))
        covered = {p for p in pairs if any(set(p) <= l for l in lines)}
        self.assertEqual(len(covered), 14)

    def test_one_line_no_wheel_and_cap(self):
        self.assertIsNone(W.wheel(list(range(1, 70)), list(range(1, 27)), 1))
        self.assertEqual(len(W.wheel(list(range(1, 70)), list(range(1, 27)), 9)["lines"]), 5)

    @patch.dict(os.environ, GOLDIE_LINES="3", GOLDIE_WEEKLY_LIMIT="50", GOLDIE_MODE="wheel")
    def test_partial_wheel_never_played(self):
        lines = [dict(strategy=name, version="3", weights=f"asof=2026-12-16;mode=wheel;slot={i};count=3")
                 for i, name in enumerate(W.wheel_names(3), 1)]
        def active(rows):
            return lotto_plan.active("powerball", dt.date(2026,12,19), rows)[0]
        self.assertEqual(active(lines[:2]), [])
        self.assertEqual(active(lines), lines)
        with patch.dict(os.environ, GOLDIE_LINES="2"):
            self.assertEqual(active(lines), [])
            self.assertEqual(active(lines[:2]), [])


class PopularityAndFreshnessTests(unittest.TestCase):
    def test_flags(self):
        self.assertIn("has 7", P.popularity_flags([7, 33, 41, 52, 64], 69))
        self.assertTrue(any("birthdays" in f for f in P.popularity_flags([3, 9, 14, 22, 50], 69)))
        self.assertTrue(any("run of 3" in f for f in P.popularity_flags([20, 21, 22, 40, 60], 69)))
        self.assertTrue(any("multiples of 5" in f for f in P.popularity_flags([10, 20, 30, 41, 62], 69)))
        self.assertEqual(P.popularity_flags([33, 38, 44, 53, 66], 69), [])
        self.assertIn("a past winning line", P.popularity_flags([1, 2, 3, 4, 5], 69, [(1, 2, 3, 4, 5)]))

    def test_freshness_changes_two_numbers(self):
        H = fake_history(1)
        cfg = GAMES["powerball"]
        names = [n for n, _ in P.STRATEGIES]
        first = {n: w for n, w, _ in P.joint_lines(H, cfg, names)}
        second = {n: w for n, w, _ in P.joint_lines(H, cfg, names, previous=first)}
        for n in names:
            self.assertLessEqual(len(set(first[n]) & set(second[n])), 3, n)

    def test_prefers_unpopular_among_near_ties(self):
        # Two equal-valued choices: the one without a popular pattern wins.
        cands = [7, 11, 33, 38, 44, 53, 66]
        value = lambda c: 1.0
        got = P._best_in(cands, value, 0, 10_000, 69, 5)
        self.assertEqual(P.popularity_flags(got, 69), [])


class ConsensusTests(unittest.TestCase):
    def test_votes_and_line(self):
        H = fake_history(4)
        cfg = GAMES["powerball"]
        votes, bvotes = P.consensus_votes(H, cfg)
        self.assertEqual(len(votes), 69)
        self.assertEqual(len(bvotes), 26)
        whites, bonus = P.s_consensus(H, cfg)
        self.assertEqual(len(set(whites)), 5)
        self.assertTrue(1 <= bonus <= 26)
        top = sorted(votes, key=lambda n: (-votes[n], n))[:18]
        self.assertTrue(set(whites) <= set(top))

    def test_listed_and_played_second(self):
        self.assertIn(P.CONSENSUS_NAME, [n for n, _ in P.STRATEGIES])
        self.assertEqual(P.JOINT_PRIORITY[:2], ["Pattern match", "Consensus vote"])
        self.assertIn(P.CONSENSUS_NAME, P.STRATEGY_HELP)


class LoggingTests(unittest.TestCase):
    @patch.dict(os.environ, GOLDIE_LINES="3", GOLDIE_WEEKLY_LIMIT="50", GOLDIE_MODE="wheel")
    def test_multi_line_plan_logs_a_wheel(self):
        from zoneinfo import ZoneInfo
        import json, os
        ET = ZoneInfo("America/New_York")
        with tempfile.TemporaryDirectory() as folder:
            for name in ("powerball_draws.csv",):
                import lotto_data
                draws = [r for r in lotto_data.load_draws("powerball", "data") if r[0] < dt.date(2026, 12, 19)]
                lotto_data.save_draws("powerball", folder, draws)
            with open(os.path.join(folder, "jackpots.json"), "w") as fh:
                json.dump({"games": {"powerball": {"annuity": 650_000_000, "cash": 300_000_000}}}, fh)
            now = dt.datetime(2026, 12, 19, 9, 0, tzinfo=ET)
            lotto_score.log_next_draws(folder, ["powerball"], now=now, learn=False)
            rows = lotto_score.read_picks(lotto_score.picks_path(folder))
            wheel = [r for r in rows if r["strategy"].startswith("Key-number wheel")]
            self.assertEqual([r["strategy"] for r in wheel], W.wheel_names(3))
            self.assertTrue(wheel[0]["weights"].startswith("wheel: Key numbers"))
            names = {r["strategy"] for r in rows}
            self.assertIn("Consensus vote", names)


if __name__ == "__main__":
    unittest.main()

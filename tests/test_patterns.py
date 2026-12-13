"""Pattern finder: chance baselines, calibration on random draws, and the Pattern match line."""
import itertools
import math
import random
import unittest

import lotto_patterns as L
import lotto_predictor as predictor
from lotto_data import GAMES


def fake_history(seed, n=120, pool=69, bonus=26):
    rng = random.Random(seed)
    return [(sorted(rng.sample(range(1, pool + 1), 5)), rng.randint(1, bonus)) for _ in range(n)]


class BaselineTests(unittest.TestCase):
    def test_consecutive_chance_matches_brute_force(self):
        pool = 20
        combos = list(itertools.combinations(range(1, pool + 1), 5))
        brute = sum(any(b - a == 1 for a, b in zip(c, c[1:])) for c in combos) / len(combos)
        self.assertAlmostEqual(L.p_consecutive(pool), brute, places=12)

    def test_hypergeometric_sums_to_one(self):
        self.assertAlmostEqual(sum(L.hypergeom_pmf(69, 35, 5)), 1.0, places=12)

    def test_exact_z_signs(self):
        self.assertGreater(L._z_rate(9, 10, 0.3), 2.5)
        self.assertLess(L._z_rate(0, 50, 0.3), -2.5)
        self.assertLess(abs(L._z_max(2, 10, 5 / 69, 69)), 2)  # the hottest of 69 at 2 hits is ordinary
        self.assertGreater(L._z_max(7, 10, 5 / 69, 69), 3.4)  # 7 hits in 10 draws would stand out


class FinderTests(unittest.TestCase):
    def test_every_window_reports_every_pattern(self):
        found = L.find_patterns(fake_history(1), 69, 26)
        self.assertEqual([b["window"] for b in found["windows"]], [10, 25, 50, 100])
        keys = {f["key"] for f in found["windows"][0]["findings"]}
        for key in ("repeat", "consecutive", "odd", "low", "sum", "decades", "digit", "hot", "cold",
                    "pairs", "triples", "followers", "overdue", "deltas", "bonus_hot", "bonus_repeat"):
            self.assertIn(key, keys)
        self.assertGreaterEqual(found["bar"], 3.0)

    def test_random_draws_rarely_stand_out(self):
        flagged = sum(
            any(f["stands_out"] for b in L.find_patterns(fake_history(seed), 69, 26)["windows"]
                for f in b["findings"])
            for seed in range(40))
        self.assertLessEqual(flagged, 6)          # about 5% expected; 6 of 40 is a generous ceiling

    def test_a_planted_pattern_is_found(self):
        H = fake_history(3)
        H = [([7, 21, 38, 52, 66], b) if i < 10 else (w, b) for i, (w, b) in enumerate(H)]
        ten = L.window_findings(H, 69, 26, 10)
        hot = next(f for f in ten if f["key"] == "hot")
        self.assertTrue(set(hot["lean"]) >= {7, 21, 38, 52, 66})
        self.assertGreater(hot["z"], 5)


class PatternLineTests(unittest.TestCase):
    def test_line_is_valid_and_fits_the_profile(self):
        for game, cfg in GAMES.items():
            H = fake_history(5, pool=cfg["whites"], bonus=cfg["bonus"])
            whites, bonus, prof = L.pattern_line(H, cfg)
            self.assertEqual(len(set(whites)), 5)
            self.assertTrue(all(1 <= x <= cfg["whites"] for x in whites))
            self.assertTrue(1 <= bonus <= cfg["bonus"])
            self.assertGreaterEqual(L.fit(whites, prof), 5)

    def test_pattern_match_is_logged_first(self):
        self.assertEqual(predictor.STRATEGIES[0][0], predictor.PATTERN_NAME)
        self.assertEqual(predictor.JOINT_PRIORITY[0], predictor.PATTERN_NAME)
        H = fake_history(8)
        names = [n for n, _ in predictor.STRATEGIES]
        lines = predictor.joint_lines(H, GAMES["powerball"], names)
        used = [x for _, w, _ in lines for x in w]
        self.assertEqual(len(used), len(set(used)))   # lines still do not share whites

    def test_describe_profile(self):
        prof = L.profile(fake_history(9), 69, 26)
        text = L.describe_profile(prof)
        self.assertTrue(any("odd" in t for t in text))
        self.assertTrue(any(t.startswith("bonus favourites") for t in text))


if __name__ == "__main__":
    unittest.main()

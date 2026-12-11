"""Lines logged for one draw do not repeat whites or the bonus ball."""
import datetime as dt
import random
import unittest

import lotto_predictor as predictor


def _history(n=40, seed=3, pool=69, bonus=26):
    rng = random.Random(seed)
    rows = []
    day = dt.date(2026, 1, 1)
    for _ in range(n):
        whites = sorted(rng.sample(range(1, pool + 1), 5))
        rows.append((whites, rng.randint(1, bonus)))
        day += dt.timedelta(days=1)
    return list(reversed(rows))


class DiversifyTests(unittest.TestCase):
    def test_no_shared_whites_and_distinct_bonus(self):
        cfg = predictor.GAMES["megamillions"]
        history = _history(pool=cfg["whites"], bonus=cfg["bonus"])
        names = [name for name, _ in predictor.STRATEGIES]
        lines = predictor.joint_lines(history, cfg, names)
        whites, bonuses = [], []
        for _name, combo, bonus in lines:
            self.assertEqual(len(combo), 5)
            self.assertEqual(len(set(combo)), 5)
            whites.extend(combo)
            bonuses.append(bonus)
        self.assertEqual(len(whites), len(set(whites)))
        self.assertEqual(len(bonuses), len(set(bonuses)))

    def test_deterministic(self):
        cfg = predictor.GAMES["powerball"]
        history = _history(pool=cfg["whites"], bonus=cfg["bonus"], seed=9)
        names = [name for name, _ in predictor.STRATEGIES] + [predictor.ADAPTIVE_NAME]
        first = predictor.joint_lines(history, cfg, names)
        second = predictor.joint_lines(history, cfg, names)
        self.assertEqual(first, second)

    def test_first_line_matches_the_strategy_alone(self):
        cfg = predictor.GAMES["powerball"]
        history = _history(seed=11)
        alone = predictor.s_formula(history, cfg)
        joint = predictor.joint_lines(history, cfg, ["Formula (frequency + due + hot)"])
        self.assertEqual(joint[0][1], list(alone[0]))
        self.assertEqual(joint[0][2], alone[1])

    def test_fallback_when_filters_and_pool_cannot_avoid_overlap(self):
        scores = {n: float(20 - n) for n in range(1, 9)}
        blocked = {1, 2, 3, 4}
        combo = predictor._select_whites(
            scores, lambda c: sum(scores.get(x, 0) for x in c), 8, 0, 10_000, 8, blocked)
        self.assertEqual(len(set(combo)), 5)
        free = {5, 6, 7, 8}
        self.assertTrue(free.issubset(set(combo)))
        self.assertTrue(set(combo) & blocked)

    def test_identical_strategies_do_not_copy_the_same_line(self):
        cfg = predictor.GAMES["powerball"]
        history = _history(seed=4)
        names = ["Formula (frequency + due + hot)", predictor.ADAPTIVE_NAME]
        lines = predictor.joint_lines(history, cfg, names)
        self.assertNotEqual(lines[0][1], lines[1][1])
        self.assertNotEqual(lines[0][2], lines[1][2])


if __name__ == "__main__":
    unittest.main()

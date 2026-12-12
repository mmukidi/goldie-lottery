"""Multiple-comparison bars and the random control line."""
import datetime as dt
import unittest

import lotto_predictor as predictor
from lotto_data import GAMES


class BarTests(unittest.TestCase):
    def test_bonferroni_bar(self):
        self.assertEqual(predictor.bonferroni_z(1), 2.5)          # floor
        self.assertAlmostEqual(predictor.bonferroni_z(38), 3.01, places=2)
        self.assertEqual(predictor.Z_ADOPT, predictor.bonferroni_z(predictor.N_CANDIDATES))
        self.assertGreater(predictor.Z_ADOPT, 2.5)

    def test_learn_note_shows_z_when_adopted(self):
        x = dict(adopted=True, params=(0.25, 0.5, 0.25, 8), z=3.4, chosen_metric=0.48, default_metric=0.52)
        y = dict(adopted=False, params=predictor.DEFAULT_PARAMS, z=0.8, chosen_metric=0.5, default_metric=0.5)
        note = predictor.learn_note({"whites": x, "bonus": y})
        self.assertIn("z=3.40", note)
        self.assertIn(f"bar {predictor.Z_ADOPT}", note)


class ControlTests(unittest.TestCase):
    def test_control_line_is_valid_and_repeatable(self):
        for game, cfg in GAMES.items():
            day = dt.date(2026, 12, 15)
            whites, bonus = predictor.control_line(game, day, cfg)
            self.assertEqual(len(set(whites)), 5)
            self.assertTrue(all(1 <= n <= cfg["whites"] for n in whites))
            self.assertTrue(1 <= bonus <= cfg["bonus"])
            self.assertEqual((whites, bonus), predictor.control_line(game, day, cfg))
            self.assertNotEqual((whites, bonus), predictor.control_line(game, dt.date(2026, 12, 18), cfg))

    def test_control_is_a_named_strategy(self):
        self.assertIn(predictor.CONTROL_NAME, predictor.ALL_NAMES)
        self.assertIn(predictor.CONTROL_NAME, predictor.STRATEGY_HELP)


if __name__ == "__main__":
    unittest.main()

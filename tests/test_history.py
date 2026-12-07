"""history_for must not see the draw it is predicting."""
import datetime as dt
import unittest

import lotto_predictor as predictor
from lotto_data import GAMES


class HistoryForTests(unittest.TestCase):
    def test_target_draw_is_excluded(self):
        target = dt.date(2026, 6, 1)
        draws = [
            (dt.date(2026, 1, 1), [1, 2, 3, 4, 5], 1),
            (target, [6, 7, 8, 9, 10], 2),
            (dt.date(2026, 6, 2), [11, 12, 13, 14, 15], 3),
        ]
        history, _start = predictor.history_for(draws, target, 365, GAMES["powerball"])
        self.assertIn(([1, 2, 3, 4, 5], 1), history)
        self.assertNotIn(([6, 7, 8, 9, 10], 2), history)
        self.assertNotIn(([11, 12, 13, 14, 15], 3), history)

    def test_matrix_start_cuts_older_draws(self):
        cfg = GAMES["powerball"]
        draws = [
            (dt.date(2015, 10, 6), [1, 2, 3, 4, 5], 1),
            (dt.date(2015, 10, 7), [6, 7, 8, 9, 10], 2),
        ]
        history, start = predictor.history_for(draws, dt.date(2015, 10, 8), 30, cfg)
        self.assertEqual(start, cfg["matrix_start"])
        self.assertEqual(history, [([6, 7, 8, 9, 10], 2)])

    def test_window_excludes_draws_before_start(self):
        target = dt.date(2026, 6, 1)
        draws = [
            (target - dt.timedelta(days=400), [1, 2, 3, 4, 5], 1),
            (target - dt.timedelta(days=10), [6, 7, 8, 9, 10], 2),
        ]
        history, _start = predictor.history_for(draws, target, 30, GAMES["powerball"])
        self.assertEqual(history, [([6, 7, 8, 9, 10], 2)])

    def test_signals_ignore_the_target_draw(self):
        import lotto_score
        target = dt.date(2026, 8, 1)
        earlier = [(target - dt.timedelta(days=3 * i + 1), [1, 2, 3, 4, 5], 1) for i in range(40)]
        draws = earlier + [(target, [6, 7, 8, 9, 69], 2)]
        signals = lotto_score.signals_before(draws, "powerball", target)
        self.assertEqual(signals["counts"][69], 0)
        self.assertTrue(all(69 not in whites for whites, _bonus in signals["history"]))
        self.assertTrue(all(whites != [6, 7, 8, 9, 69] for whites, _bonus in signals["history"]))


if __name__ == "__main__":
    unittest.main()

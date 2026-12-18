import datetime as dt
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import lotto_data as data
import lotto_plan as plan
import lotto_predictor as model
import lotto_report as report
import lotto_research as research
import lotto_score as score
import lotto_site as site


class Policy(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, GOLDIE_WEEKLY_LIMIT="20", GOLDIE_MODE="coverage", GOLDIE_LINES="1")
        env.start()
        self.addCleanup(env.stop)
        self.game = "powerball"
        self.day = dt.date(2026, 12, 19)
        self.draws = [r for r in data.load_draws(self.game, str(Path(__file__).resolve().parents[1]/"data"))
                      if r[0] < self.day]

    def test_weekly_cap(self):
        for amount in range(51):
            with patch.dict(os.environ, GOLDIE_WEEKLY_LIMIT=str(amount), GOLDIE_LINES="3"):
                cost = sum(plan.allocation(game, self.day+dt.timedelta(days=i-5))[0]*cfg["ticket_cost"]
                           for i in range(7) for game, cfg in data.GAMES.items() if i in cfg["weekdays"])
                self.assertLessEqual(cost, amount)

    def test_stale(self):
        with self.assertRaisesRegex(ValueError, "preceding"):
            plan.build(self.game, self.day, self.draws[1:], [])
        self.assertFalse(plan.active(self.game, self.day, [{"version": "2"}])[0])

    def test_bias(self):
        self.assertEqual(model.midranks({1:4, 2:4, 3:1}), {1:.5, 2:.5, 3:2})
        v = {1:1, 2:2, 3:3}
        self.assertEqual(model.combined([v,v], 3), model.combined([v], 3))

    def test_all_modes(self):
        for mode in plan.MODES:
            with patch.dict(os.environ, GOLDIE_MODE=mode, GOLDIE_WEEKLY_LIMIT="50", GOLDIE_LINES="2"):
                rows, _ = plan.build(self.game, self.day, self.draws, [], learn=False)
                selected, _ = plan.active(self.game, self.day, rows)
                self.assertEqual(len(selected), 2)
                self.assertFalse(plan.active(self.game, self.day, [selected[0]])[0])
                w = research.tickets(selected)
                if mode != "random":
                    self.assertEqual(len(w[0][0] & w[1][0]), 4 if mode == "wheel" else 0)
                    self.assertNotEqual(w[0][1], w[1][1])
                self.assertEqual(rows, plan.build(self.game, self.day,
                    [(self.day,[1,2,3,4,5],1)]+self.draws, rows, learn=False)[0])

    def test_prospective_uses_frozen_slots(self):
        day, whites, bonus = self.draws[0]
        rows, _ = plan.build(self.game, day, self.draws, [], learn=False)
        with patch.dict(os.environ, GOLDIE_WEEKLY_LIMIT="0"):
            result = research.prospective(self.game, rows, self.draws)
            self.assertEqual(result["cost_each"], 2)
            self.assertEqual(result["draws"], 1)
            self.assertIn("Insufficient", research.comparison_text(result))
            self.assertEqual(research.prospective(self.game, rows[:-1], self.draws)["skipped"], 1)

    def test_exact(self):
        lines = [dict(whites=list(range(i, i+5)), bonus=i) for i in (1,6)]
        self.assertAlmostEqual(plan.metrics(self.game, lines)["any_prize"], .080287496835)
        lines[1]["whites"] = [1,2,3,4,6]
        self.assertAlmostEqual(plan.metrics(self.game, lines)["any_prize"], .07956774653)
        self.assertEqual(research.binomial_interval(0, 1), [0., .975])
        self.assertEqual(research.binomial_interval(1, 1), [.025, 1.])
        self.assertEqual(research.chance_band(69, 1)[0], 0.)

    def test_freshness(self):
        old, _ = plan.build(self.game, self.draws[0][0], self.draws, [], learn=False)
        new, _ = plan.build(self.game, self.day, self.draws, old, learn=False)
        for (w, _), (v, _) in zip(research.tickets(old[:-1]), research.tickets(new[:-1])):
            self.assertLessEqual(len(w & v), 3)

    def test_end_to_end(self):
        now = dt.datetime(2026,12,17,9)
        with tempfile.TemporaryDirectory() as tmp:
            data.save_draws(self.game, tmp, self.draws[1:])
            score.log_next_draws(tmp, [self.game], dt.datetime(2026,12,16,22,15), learn=False)
            self.assertFalse(score.read_picks(score.picks_path(tmp)))
            data.save_draws(self.game, tmp, self.draws)
            score.log_next_draws(tmp, [self.game], now, learn=False)
            saved = Path(score.picks_path(tmp)).read_bytes()
            score.log_next_draws(tmp, [self.game], now, learn=False)
            self.assertEqual(saved, Path(score.picks_path(tmp)).read_bytes())
            report.write_daily(tmp, tmp, now=now)
            payload = json.loads(Path(tmp, "daily.json").read_text())
            self.assertIn("No proven predictive advantage", site.render_report(payload))
            feed = site.picks_feed(payload)["draws"][0]
            self.assertEqual(len(feed["lines"]), 1)
            self.assertEqual(feed["plan"]["cost_next_draw"], 2)
            self.assertEqual(feed["lines"][0]["strategy"], model.JOINT_PRIORITY[0])
            site.build_site(tmp, str(Path(tmp,"public")))

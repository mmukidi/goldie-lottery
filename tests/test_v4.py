import csv
import datetime as dt
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import lotto_data as data
import lotto_plan as plan
import lotto_report as report
import lotto_score as score
import lotto_site as site
import lotto_v4 as engine
import lotto_v4_live as live
import lotto_v4_replay as replay

ROOT = Path(__file__).resolve().parents[1]
GAME = "powerball"
TARGET = dt.date(2026, 12, 19)
CLOCK = dt.datetime(2026, 12, 19, 19, 30)


@patch.dict(os.environ, GOLDIE_LINES="1", GOLDIE_MODE="coverage", GOLDIE_WEEKLY_LIMIT="20")
class GoldieV4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.draws = [r for r in data.load_draws(GAME, ROOT/"data") if r[0] < TARGET][:120]

    def test_causal_history_and_cache(self):
        cache = {}
        prediction = engine.predict(GAME, TARGET, self.draws, cache)
        altered = [(TARGET, [1, 2, 3, 4, 5], 3), (TARGET+dt.timedelta(days=2), [6, 7, 8, 9, 10], 2)]
        self.assertEqual(prediction, engine.predict(GAME, TARGET, altered+self.draws, cache))
        self.assertEqual(prediction, engine.predict(GAME, TARGET, altered+self.draws))
        self.assertTrue(all(date < TARGET for g, date in cache))
        with self.assertRaises(ValueError):
            engine.predict(GAME, TARGET, self.draws[1:])
        with self.assertRaises(ValueError):
            engine.predict(GAME, TARGET, self.draws + self.draws[:1])

    def test_signal_gates_and_repeat(self):
        self.assertEqual(engine._weights({"short": (20,20), "weak": (60,2)}, 26, 1)[0], {})
        weights, _ = engine._weights({"strong": (60,30), "weak": (60,2)}, 26, 1)
        self.assertEqual(weights, {"strong": 1.})
        self.assertAlmostEqual(sum(engine._null(69, 5, 60)), 1.)
        self.assertTrue(engine._adjusted(100, 2, 69, 2) > .05)
        self.assertTrue(engine._adjusted(100, 20, 69, 3) < .05)
        rows = [(d, w, 17) for d, w, b in self.draws]
        pred = engine.predict(GAME, TARGET, rows)
        self.assertTrue(pred["weights"]["bonus"])
        self.assertEqual(17, pred["bonus"])
        self.assertAlmostEqual(sum(pred["weights"]["bonus"].values()), 1.)

    def test_independent_legacy_pool(self):
        history = [(w, b) for d, w, b in self.draws]
        cfg = data.GAMES[GAME]
        solo = replay.independent(history, cfg, None, {})
        for name, pick in solo.items():
            self.assertEqual(pick, list(plan.model.joint_lines(history, cfg, [name])[0][1:]))

    def test_log_score_and_export_once(self):
        with tempfile.TemporaryDirectory() as folder:
            data.save_draws(GAME, folder, self.draws)
            score.log_next_draws(folder, [GAME], now=CLOCK, learn=False)
            original = Path(score.picks_path(folder)).read_bytes()
            pot = {"games": {GAME: {"annuity": 900_000_000, "cash": 400_000_000}}}
            self.assertEqual(live.log(folder, [GAME], pot, CLOCK.replace(hour=22)), 0)
            self.assertEqual(live.log(folder, [GAME], pot, CLOCK), 1)
            snapshot = Path(folder, live.PICKS).read_bytes()
            self.assertEqual(live.log(folder, [GAME], {}, CLOCK), 0)
            self.assertEqual(live.settle(folder), 0)
            pred = live.records(folder)[GAME, str(TARGET)]
            self.assertEqual((pred["planned_cost"], pred["weekly_limit"], pred["research_cost"]), (2,20,0))
            self.assertEqual(pred["annuity"], 900_000_000)
            daily = report.build_daily(folder, now=CLOCK, jackpots=pot["games"])
            self.assertIn("Goldie v4", site._next_card(daily, GAME))
            self.assertEqual(len(site.picks_feed(daily)["draws"][0]["lines"]), 1)
            self.assertNotIn("v4 research", json.dumps(site.picks_feed(daily)))
            data.save_draws(GAME, folder, [(TARGET, pred["whites"], pred["bonus"])] + self.draws)
            self.assertEqual(live.settle(folder), 1)
            self.assertEqual(live.settle(folder), 0)
            actual = live.records(folder, live.SCORES)[GAME, str(TARGET)]["v4"]
            self.assertEqual((actual["prize_tier"], actual["base_prize"]), ("jackpot", ""))
            live.export(folder, folder)
            with Path(folder, "prediction-history.csv").open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(sum(int(r["planned_line_cost"]) for r in rows), 2)
            self.assertTrue(all(r["annuity"] == "900000000" for r in rows))
            self.assertEqual(snapshot, Path(folder, live.PICKS).read_bytes())
            self.assertEqual(original, Path(score.picks_path(folder)).read_bytes())

    def test_known_result_is_never_logged(self):
        with tempfile.TemporaryDirectory() as folder:
            data.save_draws(GAME, folder, self.draws)
            score.log_next_draws(folder, [GAME], now=CLOCK, learn=False)
            data.save_draws(GAME, folder, [(TARGET, [1,2,3,4,5], 1)] + self.draws)
            self.assertEqual(live.log(folder, [GAME], {}, CLOCK), 0)

    def test_cutoff_does_not_roll_forward_the_previous_jackpot(self):
        with tempfile.TemporaryDirectory() as folder:
            data.save_draws(GAME, folder, self.draws)
            pot = {GAME: {"annuity": 900_000_000, "cash": 400_000_000}}
            daily = report.build_daily(folder, now=CLOCK.replace(hour=22), jackpots=pot)
            card = site._next_card(daily, GAME)
            self.assertIn("December 19, 2026 result", card)
            self.assertNotIn("$900 million", card)
            delayed = report.build_daily(folder, now=CLOCK.replace(hour=23), jackpots=pot)
            card = site._next_card(delayed, GAME)
            self.assertIn("Latest saved result · 2026-12-16", card)
            self.assertIn("2026-12-19 result is pending verification", card)
            plan_data = site.picks_feed(daily)["draws"][0]["plan"]
            self.assertIsNone(plan_data["jackpot"])
            self.assertIsNone(plan_data["cash"])
            self.assertFalse(plan_data["jackpot_known"])
            self.assertEqual(plan_data["cost_next_draw"], 0)

    def test_published_benchmark(self):
        for game in data.GAMES:
            base = ROOT/"research"/"v4"/game
            rows = [json.loads(line) for line in base.with_suffix(".jsonl").read_text().splitlines()]
            summary = json.loads(base.with_suffix(".json").read_text())
            self.assertEqual(len({r["target_date"] for r in rows}), 150)
            draws = []
            for row in rows:
                day = dt.date.fromisoformat(row["target_date"])
                self.assertEqual(row["asof"], str(plan.predecessor(game, day)))
                self.assertEqual(row["cost"], score.ticket_cost(game, day))
                draws.append((day, *row["actual"]))
                for name, pick in row["predictions"].items():
                    self.assertTrue(data.validate_draw(game, day, *pick)[0])
                    hit = score.score_line(game, day, *pick, *row["actual"])
                    self.assertEqual(row["outcomes"][name], [hit["white_matches"], hit["special_match"],
                                                             hit["prize_tier"], hit["base_prize"]])
            self.assertEqual(summary, replay.evaluate(game, rows, draws))
            self.assertEqual({summary["methods"][m]["cost"] for m in ("v4", "v3", "random")},
                             {150*data.GAMES[game]["ticket_cost"]})

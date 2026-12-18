"""The transition preserves v2 records without charging/scoring them twice."""
import datetime as dt
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import lotto_data as data
import lotto_report as report
import lotto_score as score
import lotto_site as site


@patch.dict(os.environ, GOLDIE_WEEKLY_LIMIT="20", GOLDIE_LINES="1", GOLDIE_MODE="coverage")
class MigrationTests(unittest.TestCase):
    def test_transition_and_repeat(self):
        now = dt.datetime(2026, 12, 17, 23, 30)
        after = dt.datetime(2026, 12, 20, 12)
        source = Path(__file__).resolve().parents[1] / "data"
        targets = set(score.MIGRATION_TARGETS)
        old = [dict(game=game, target_date=target, strategy="Pattern match",
                    whites="1 2 3 4 5", bonus="6", version="2", weights="fixed",
                    generated_at="2026-12-17T11:00:00") for game, target in sorted(targets)]
        with tempfile.TemporaryDirectory() as tmp:
            for game, target in targets:
                data.save_draws(game, tmp, [r for r in data.load_draws(game, source)
                                           if r[0] < dt.date.fromisoformat(target)])
            path = score.picks_path(tmp)
            score._write_rows(path, score.PICK_FIELDS, old)
            score.log_next_draws(tmp, list(data.GAMES), now, learn=False)
            active = score.read_picks(path)
            archive = score.read_picks(score.archive_picks_path(tmp))
            self.assertCountEqual([tuple(sorted(r.items())) for r in old], [tuple(sorted(r.items())) for r in archive])
            self.assertTrue(all(r["version"] == "3" and r["generated_at"] == now.isoformat() for r in active))
            payload = report.build_daily(tmp, now=now)
            feed = site.picks_feed(payload)
            self.assertEqual(sum(d["plan"]["cost_next_draw"] for d in feed["draws"]), 7)
            self.assertTrue(all(len(d["lines"]) == 1 for d in feed["draws"]))
            before = Path(path).read_bytes(), Path(score.archive_picks_path(tmp)).read_bytes()
            score.log_next_draws(tmp, list(data.GAMES), now, learn=False)
            self.assertEqual(before, (Path(path).read_bytes(), Path(score.archive_picks_path(tmp)).read_bytes()))
            for game, target in targets:
                date = dt.date.fromisoformat(target)
                data.save_draws(game, tmp, [(date, [1,2,3,4,5], 6)] + data.load_draws(game, tmp))
            self.assertEqual(score.score_pending(tmp, after), len(active))
            self.assertEqual(score.score_pending(tmp, after, archived=True), len(old))
            self.assertEqual(score.score_pending(tmp, after), 0)
            self.assertEqual(score.score_pending(tmp, after, archived=True), 0)
            card = score.build_scorecard(tmp, include_tuner=False, now=after)
            self.assertEqual(sum(s["draws"] for s in card["strategies"]), len(active))

    def test_ineligible(self):
        game, target_text = "powerball", "2026-12-19"
        target = dt.date.fromisoformat(target_text)
        legacy = dict(game=game,target_date=target_text,strategy="Pattern match",whites="1 2 3 4 5",
                      bonus="6",version="2",weights="fixed",generated_at="2026-12-17T11:00:00")
        with tempfile.TemporaryDirectory() as tmp:
            path = score.picks_path(tmp)
            score._write_rows(path, score.PICK_FIELDS, [legacy])
            before = Path(path).read_bytes()
            self.assertEqual(score.migrate_pick_set(tmp, game, target, [], dt.datetime(2026,12,19,22)), (0,"cutoff"))
            self.assertEqual(score.migrate_pick_set(tmp, game, target, [], dt.datetime(2026,12,17), actual_known=True), (0,"cutoff"))
            self.assertEqual(Path(path).read_bytes(), before)
            self.assertFalse(Path(score.archive_picks_path(tmp)).exists())

import datetime as dt
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import lotto_data as data
import lotto_feedback as feedback
import lotto_plan as plan
import lotto_score as score


class FeedbackTests(unittest.TestCase):
    def test_independent_confirmation_and_reversion(self):
        default, other = plan.model.JOINT_PRIORITY[:2]
        flat = dict.fromkeys(plan.model.ALL_NAMES, False)
        strong = dict(flat)
        strong[other] = True
        self.assertEqual(feedback.decide([strong]*199)[0], default)
        self.assertEqual(feedback.decide([strong]*100+[flat]*100)[0], default)
        self.assertEqual(feedback.decide([strong]*200)[0], other)
        self.assertEqual(feedback.decide([strong]*200+[flat]*100)[0], default)
        strong[plan.model.CONTROL_NAME] = True
        self.assertEqual(feedback.decide([strong]*200)[0], default)

    @patch.dict(os.environ, GOLDIE_LINES="1", GOLDIE_MODE="coverage", GOLDIE_WEEKLY_LIMIT="20")
    def test_complete_cycle(self):
        game = "powerball"
        prior = [d for d in data.load_draws(game,"data") if d[0] <= dt.date(2026,12,16)]
        target = dt.date(2026,12,19)
        stamp = dt.datetime(2026,12,17,11)
        after = dt.datetime(2026,12,19,23,30)
        with tempfile.TemporaryDirectory() as tmp:
            data.save_draws(game, tmp, prior)
            score.log_next_draws(tmp, [game], now=stamp)
            path = score.picks_path(tmp)
            rows = score.read_picks(path)
            def audit():
                return next(r for r in feedback.write(tmp, after)
                            if r["game"]==game and r["target_date"]==str(target))
            self.assertFalse(feedback.validate_set(game,target,rows))
            self.assertTrue(feedback.validate_set(game,target,rows[:-1]))
            self.assertFalse(plan.active(game,target,rows[:-1])[0])
            self.assertIn("missing result",audit()["issues"])
            outcome = (target, [1,2,3,4,5], 6)
            data.save_draws(game, tmp, [outcome]+prior)
            self.assertIn("missing score",audit()["issues"])
            self.assertEqual(score.score_pending(tmp, after),len(rows))
            self.assertEqual(audit()["status"],"scored")
            snapshot = Path(tmp,"draw_audit.csv").read_bytes()
            self.assertEqual(score.score_pending(tmp, after),0)
            audit()
            self.assertEqual(snapshot,Path(tmp,"draw_audit.csv").read_bytes())
            self.assertIn("1/200", feedback.priority(game,[outcome],rows)[1])
            rows[0]["generated_at"] = "2026-12-19T22:01:00"
            self.assertIn("0/200", feedback.priority(game,[outcome],rows)[1])
            saved = score.read_scored(score.scored_path(tmp))
            saved[0]["white_matches"] = "99"
            score._write_rows(score.scored_path(tmp),score.SCORED_FIELDS,saved)
            self.assertIn("score mismatch",audit()["issues"])

    def test_missing_suggestions_remain_missing(self):
        game = "megamillions"
        with tempfile.TemporaryDirectory() as tmp:
            data.save_draws(game,tmp,[(dt.date(2026,12,18),[1,2,3,4,5],1)])
            rows = feedback.write(tmp, dt.datetime(2026,12,19,9))
            self.assertEqual(rows[-1]["issues"], "missing suggestions")
            self.assertFalse(Path(score.picks_path(tmp)).exists())

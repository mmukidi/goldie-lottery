"""The next-draw card renders one heading for its state, and the fold skips the played line."""
import datetime as dt
import unittest

import lotto_site

PAYLOAD = {
    "upcoming": [{
        "game": "powerball", "draw_at": "2026-12-12T22:59:00-05:00", "pretty": "Saturday, December 12, 2026",
        "following_pretty": "Monday, December 14, 2026", "draw_time": "10:59 PM ET",
        "plan": {"known": False, "drawings": 1, "lines_per_drawing": 1, "tonight": 2, "total": 2,
                 "play": [{"strategy": "Adaptive (self-tuning)", "whites": [1, 2, 3, 4, 5], "bonus": 6}]},
        "lines": [
            {"strategy": "Adaptive (self-tuning)", "whites": [1, 2, 3, 4, 5], "bonus": 6},
            {"strategy": "Random quick pick (control)", "whites": [7, 8, 9, 10, 11], "bonus": 12},
        ],
    }],
    "freshness": [],
}
ET = dt.timezone(dt.timedelta(hours=-5))


class CardStateTests(unittest.TestCase):
    def test_before_the_draw(self):
        html = lotto_site._next_card(PAYLOAD, "powerball", dt.datetime(2026, 12, 12, 3, 16, tzinfo=ET))
        self.assertIn('<h2 class="when-upcoming">Next draw</h2>', html)
        self.assertIn('<h2 class="when-past" hidden>', html)
        self.assertNotIn(" stale", html)

    def test_after_the_draw(self):
        html = lotto_site._next_card(PAYLOAD, "powerball", dt.datetime(2026, 12, 13, 1, 0, tzinfo=ET))
        self.assertIn('<h2 class="when-upcoming" hidden>', html)
        self.assertIn('<h2 class="when-past">', html)
        self.assertIn("plan pb stale", html)

    def test_fold_lists_only_unplayed_lines(self):
        html = lotto_site._next_card(PAYLOAD, "powerball", dt.datetime(2026, 12, 12, 3, 0, tzinfo=ET))
        self.assertEqual(html.count("<h3>Adaptive (self-tuning)</h3>"), 1)
        self.assertIn("Other 1 logged line (not played)", html)
        self.assertIn("Random quick pick (control)", html)

    def test_money_banner(self):
        banner = lotto_site._money_banner({"summary": [
            {"game": "powerball", "cost_dollars": 6, "prize_dollars": 4, "draws": 3, "jackpots": 0}]})
        self.assertIn("$4 in base prizes on $6 of tickets", banner)
        self.assertIn("3 scored lines", banner)



class PicksFeedTests(unittest.TestCase):
    def test_plan_rule_uses_frozen_status(self):
        from copy import deepcopy
        payload = deepcopy(PAYLOAD)
        plan = payload["upcoming"][0]["plan"]
        for amount in (29e6, 150e6, 300e6, 900e6, None):
            plan.update(annuity=amount, status="v3 coverage")
            feed = lotto_site.picks_feed(payload)["draws"][0]
            self.assertEqual(feed["plan"]["rule"], "v3 coverage")
            self.assertEqual(feed["plan"]["cost_next_draw"], 2)

    def test_site_publishes_the_extension_logic(self):
        import os, tempfile, json as _json
        with tempfile.TemporaryDirectory() as reports, tempfile.TemporaryDirectory() as out:
            with open(os.path.join(reports, "daily.json"), "w") as fh:
                _json.dump({"date": "2026-12-13", "updated": "now", **PAYLOAD}, fh)
            lotto_site.build_site(reports, out)
            self.assertTrue(os.path.exists(os.path.join(out, "goldie-cart.js")))
            # the fallback copy the extension reads from the repo
            with open(os.path.join(reports, "picks.json")) as fh:
                self.assertEqual(_json.load(fh)["version"], 3)
            with open(os.path.join(out, "picks.json")) as fh:
                self.assertEqual(_json.load(fh)["version"], 3)

    def test_feed_marks_played_lines(self):
        feed = lotto_site.picks_feed({"updated": "now", **PAYLOAD})
        draw = feed["draws"][0]
        self.assertEqual(draw["game"], "powerball")
        self.assertEqual(draw["draw_at"], "2026-12-12T22:59:00-05:00")
        played = [line["strategy"] for line in draw["lines"] if line["played"]]
        self.assertEqual(played, ["Adaptive (self-tuning)"])
        self.assertEqual(draw["lines"][0]["rank"], 1)
        self.assertEqual(draw["plan"]["order"], ["Adaptive (self-tuning)"])
        self.assertEqual(draw["plan"]["rule"], "Archived plan")
        self.assertEqual(len(draw["lines"]), 1)  # never export controls


if __name__ == "__main__":
    unittest.main()

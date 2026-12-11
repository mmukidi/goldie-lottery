"""One-year hot and cold tiers are counts against a fair draw, not a forecast."""
import datetime as dt
import unittest

import lotto_heat


class TierTests(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(lotto_heat.tier_for(150, 100), "red_hot")
        self.assertEqual(lotto_heat.tier_for(149, 100), "hot")
        self.assertEqual(lotto_heat.tier_for(115, 100), "hot")
        self.assertEqual(lotto_heat.tier_for(114, 100), "warm")
        self.assertEqual(lotto_heat.tier_for(85, 100), "warm")
        self.assertEqual(lotto_heat.tier_for(84, 100), "cold")
        self.assertEqual(lotto_heat.tier_for(0, 0), "cold")


class WindowTests(unittest.TestCase):
    def test_year_window_recent_hits_and_gap(self):
        as_of = dt.date(2026, 12, 11)
        draws = [
            (dt.date(2026, 12, 10), [1]),
            (dt.date(2026, 11, 1), [1]),
            (dt.date(2026, 6, 1), [2]),
            (dt.date(2026, 1, 1), [3]),
            (dt.date(2025, 12, 11), [4]),
            (dt.date(2025, 12, 10), [1]),
        ]
        heat = lotto_heat.number_heat(draws, pool=4, picks_per_draw=1, as_of=as_of, recent=2)
        by_number = {row["number"]: row for row in heat["numbers"]}
        self.assertEqual(heat["draws"], 5)
        self.assertEqual(heat["expected"], 1.25)
        self.assertEqual(heat["start"], "2025-12-11")
        self.assertNotIn(dt.date(2025, 12, 10).isoformat(), (heat["first"], heat["last"]))
        self.assertEqual(by_number[1]["hits"], 2)
        self.assertEqual(by_number[1]["tier"], "red_hot")
        self.assertEqual(by_number[1]["recent_hits"], 2)
        self.assertEqual(by_number[1]["draws_since"], 0)
        self.assertEqual(by_number[2]["hits"], 1)
        self.assertEqual(by_number[2]["draws_since"], 2)
        self.assertEqual(by_number[2]["recent_hits"], 0)
        self.assertEqual(by_number[4]["hits"], 1)
        self.assertEqual(by_number[4]["tier"], "cold")
        self.assertTrue(heat["note"].startswith("Every combination has the same odds"))

    def test_every_number_is_listed(self):
        heat = lotto_heat.number_heat([], pool=5, picks_per_draw=5, as_of=dt.date(2026, 12, 11))
        self.assertEqual([row["number"] for row in heat["numbers"]], [1, 2, 3, 4, 5])
        self.assertTrue(all(row["tier"] == "cold" for row in heat["numbers"]))
        self.assertEqual(heat["draws"], 0)


if __name__ == "__main__":
    unittest.main()

"""Powerball and Mega Millions jackpot parsers, including the fallback page."""
import gzip
import json
import os
import tempfile
import unittest

import lotto_data


HOME = (
    '<section id="next-drawing">'
    '<span>Estimated Jackpot</span>'
    '<span class="game-jackpot-number"><b>$20 Million</b></span>'
    '<span>Cash Value</span>'
    '<span class="game-jackpot-number">$8.4M</span>'
    '</section>'
    '<section id="winners">$2 Million Winners</section>'
)
CLASSIC = (
    '<span>Estimated Jackpot</span><span class="game-jackpot-number">$110 Million</span>'
    '<span>Cash Value</span><span class="game-jackpot-number">$46.3 Million</span>'
)


class JackpotParserTests(unittest.TestCase):
    def test_classic_markup_still_parses(self):
        parsed = lotto_data.parse_powerball_jackpot(CLASSIC)
        self.assertEqual(parsed["annuity"], 110_000_000)
        self.assertEqual(parsed["cash"], 46_300_000)
        self.assertEqual(parsed["source"], "powerball.com")

    def test_nested_markup_and_short_cash(self):
        parsed = lotto_data.parse_powerball_jackpot(HOME)
        self.assertEqual(parsed["annuity"], 20_000_000)
        self.assertEqual(parsed["cash"], 8_400_000)

    def test_ignores_a_later_winner_amount(self):
        page = HOME.replace("$20 Million", "$126 Million")
        parsed = lotto_data.parse_powerball_jackpot(page)
        self.assertEqual(parsed["annuity"], 126_000_000)
        self.assertNotEqual(parsed["cash"], 2_000_000)

    def test_fallback_uses_the_next_page_that_has_a_jackpot(self):
        parsed = lotto_data.powerball_jackpot_from_pages(["<html>maintenance</html>", HOME])
        self.assertEqual(parsed["annuity"], 20_000_000)
        self.assertEqual(parsed["cash"], 8_400_000)

    def test_first_readable_page_wins(self):
        parsed = lotto_data.powerball_jackpot_from_pages([CLASSIC, HOME])
        self.assertEqual(parsed["annuity"], 110_000_000)

    def test_empty_pages_raise_the_same_error(self):
        with self.assertRaises(ValueError) as caught:
            lotto_data.powerball_jackpot_from_pages(["<html>no numbers</html>"])
        self.assertIn("no estimated jackpot", str(caught.exception))

    def test_live_fetch_falls_through_to_the_next_drawing_card(self):
        def get_text(url):
            if url == lotto_data.POWERBALL_HOME_URL:
                return "<html>Estimated jackpot is loading</html>"
            if url == lotto_data.POWERBALL_NEXT_URL:
                return HOME
            raise AssertionError(url)

        parsed = lotto_data.fetch_powerball_jackpot(get_text)
        self.assertEqual(parsed["annuity"], 20_000_000)
        self.assertEqual(parsed["cash"], 8_400_000)

    def test_live_fetch_keeps_going_when_the_homepage_cannot_be_decoded(self):
        def get_text(url):
            if url == lotto_data.POWERBALL_HOME_URL:
                raise ValueError("brotli-compressed response could not be decoded")
            return CLASSIC

        parsed = lotto_data.fetch_powerball_jackpot(get_text)
        self.assertEqual(parsed["annuity"], 110_000_000)

    def test_megamillions_xml_wrapper_and_plain_json(self):
        payload = {"Jackpot": {"NextPrizePool": 50_000_000, "NextCashValue": 20_900_000}}
        parsed = lotto_data.parse_megamillions_jackpot(json.dumps(payload))
        self.assertEqual(parsed["annuity"], 50_000_000)
        self.assertEqual(parsed["cash"], 20_900_000)
        wrapped = '<?xml version="1.0"?><string xmlns="http://tempuri.org/">' + json.dumps(payload) + "</string>"
        parsed = lotto_data.parse_megamillions_jackpot(wrapped)
        self.assertEqual(parsed["annuity"], 50_000_000)
        self.assertEqual(parsed["cash"], 20_900_000)

    def test_megamillions_without_a_next_pool_raises(self):
        with self.assertRaises(ValueError):
            lotto_data.parse_megamillions_jackpot('{"Jackpot": {"CurrentPrizePool": 20}}')

    def test_failed_powerball_keeps_the_previous_figure(self):
        with tempfile.TemporaryDirectory() as folder:
            lotto_data.refresh_jackpots(folder, fetch=lambda game: {
                "powerball": CLASSIC,
                "megamillions": '{"Jackpot": {"NextPrizePool": 20000000, "NextCashValue": 8000000}}',
            }[game])
            payload = lotto_data.refresh_jackpots(folder, fetch=lambda game: {
                "powerball": "<html>blocked</html>",
                "megamillions": '{"Jackpot": {"NextPrizePool": 55000000, "NextCashValue": 24000000}}',
            }[game])
            self.assertEqual(payload["games"]["powerball"]["annuity"], 110_000_000)
            self.assertEqual(payload["games"]["powerball"]["cash"], 46_300_000)
            self.assertEqual(payload["games"]["megamillions"]["annuity"], 55_000_000)
            self.assertTrue(any(item.startswith("powerball:") for item in payload["errors"]))
            self.assertFalse(any(item.startswith("megamillions:") for item in payload["errors"]))
            saved = json.load(open(os.path.join(folder, "jackpots.json"), encoding="utf-8"))
            self.assertEqual(saved["games"]["powerball"]["annuity"], 110_000_000)


class DecodeTests(unittest.TestCase):
    def test_plain_and_gzip(self):
        plain = b"<html>Estimated Jackpot $20 Million</html>"
        self.assertIn("Estimated", lotto_data._decode_http_body(plain, None))
        self.assertIn("$20 Million", lotto_data._decode_http_body(gzip.compress(plain), "gzip"))

    def test_undecodable_brotli_is_an_error(self):
        with self.assertRaises(ValueError) as caught:
            lotto_data._decode_http_body(b"\x00\x01this is not brotli", "br")
        self.assertIn("brotli", str(caught.exception).lower())

    def test_brotli_round_trip(self):
        try:
            import brotli
        except ImportError:
            self.skipTest("brotli not installed")
        raw = brotli.compress(HOME.encode("utf-8"))
        text = lotto_data._decode_http_body(raw, "br")
        parsed = lotto_data.parse_powerball_jackpot(text)
        self.assertEqual(parsed["annuity"], 20_000_000)
        self.assertEqual(parsed["cash"], 8_400_000)


if __name__ == "__main__":
    unittest.main()

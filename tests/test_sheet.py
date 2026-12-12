"""The sheet mirror rewrites each tab from its CSV, so reruns never duplicate rows."""
import os
import tempfile
import unittest

import lotto_sheet


class FakeWorksheet:
    def __init__(self, title):
        self.title, self.cells = title, []

    def clear(self):
        self.cells = []

    def update(self, rows, start, value_input_option=None):
        self.cells = [list(r) for r in rows]


class FakeSpreadsheet:
    def __init__(self):
        self.sheets = [FakeWorksheet("picks_log")]

    def worksheets(self):
        return list(self.sheets)

    def add_worksheet(self, title, rows, cols):
        ws = FakeWorksheet(title)
        self.sheets.append(ws)
        return ws


class SheetTests(unittest.TestCase):
    def test_sync_is_idempotent(self):
        with tempfile.TemporaryDirectory() as folder:
            with open(os.path.join(folder, "picks_log.csv"), "w", encoding="utf-8") as fh:
                fh.write("game,target_date\npowerball,2026-12-12\n")
            book = FakeSpreadsheet()
            first = lotto_sheet.sync(book, folder)
            second = lotto_sheet.sync(book, folder)
            self.assertEqual(first, second)
            self.assertEqual(first["picks_log"], 2)
            tabs = {ws.title: ws for ws in book.sheets}
            self.assertEqual(set(tabs), set(lotto_sheet.TABS))
            self.assertEqual(tabs["picks_log"].cells, [["game", "target_date"], ["powerball", "2026-12-12"]])

    def test_main_skips_without_secrets(self):
        env = {k: os.environ.pop(k) for k in ("GOOGLE_SERVICE_ACCOUNT_JSON", "GOOGLE_SHEET_ID") if k in os.environ}
        try:
            self.assertEqual(lotto_sheet.main(), 0)
        finally:
            os.environ.update(env)


if __name__ == "__main__":
    unittest.main()

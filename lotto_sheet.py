#!/usr/bin/env python3
"""Mirror the pick log, the scored lines, and the draw files into a Google Sheet.

The repo stays the record. The sheet is a copy that is rewritten from the CSVs on
every run, so it can never drift from the repo or double-append a row.

Setup (once):
  1. Create a Google Cloud service account and download its JSON key.
  2. Share the sheet with the service account's email as an Editor.
  3. Add repo secrets GOOGLE_SERVICE_ACCOUNT_JSON (the key file's contents) and
     GOOGLE_SHEET_ID (the long id in the sheet's URL).

  python lotto_sheet.py               # needs both env vars; does nothing without them
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# tab name -> CSV under data/
TABS = {
    "picks_log": "picks_log.csv",
    "picks_scored": "picks_scored.csv",
    "powerball_draws": "powerball_draws.csv",
    "megamillions_draws": "megamillions_draws.csv",
}


def read_rows(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return [row for row in csv.reader(fh) if row]


def sync(spreadsheet, data_dir):
    """Rewrite each tab from its CSV. `spreadsheet` is a gspread Spreadsheet (or a fake)."""
    existing = {ws.title: ws for ws in spreadsheet.worksheets()}
    written = {}
    for title, name in TABS.items():
        rows = read_rows(os.path.join(data_dir, name))
        width = max((len(row) for row in rows), default=1)
        ws = existing.get(title)
        if ws is None:
            ws = spreadsheet.add_worksheet(title=title, rows=max(len(rows), 1), cols=width)
        ws.clear()
        if rows:
            ws.update(rows, "A1", value_input_option="RAW")
        written[title] = len(rows)
    return written


def main():
    key = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON", "").strip()
    sheet_id = os.environ.get("GOOGLE_SHEET_ID", "").strip()
    if not key or not sheet_id:
        print("Google Sheet sync skipped: GOOGLE_SERVICE_ACCOUNT_JSON or GOOGLE_SHEET_ID is not set.")
        return 0
    import gspread
    client = gspread.service_account_from_dict(json.loads(key))
    written = sync(client.open_by_key(sheet_id), os.path.join(HERE, "data"))
    for title, count in written.items():
        print(f"Sheet tab {title}: {count} row(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

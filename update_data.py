#!/usr/bin/env python3
"""Refresh canonical draw files, log upcoming lines, score results, write the scorecard.

Examples:
  python update_data.py                 # refresh both games, score, write reports/scorecard.md
  python update_data.py --log-picks     # also log the next draw, before the 10 PM ET cutoff
  python update_data.py --game powerball --no-report
"""
import argparse
import os
import sys

import lotto_data
import lotto_feedback
import lotto_report
import lotto_score
import lotto_site
import lotto_v4_live

HERE = os.path.dirname(os.path.abspath(__file__))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Refresh lottery draws and the pick scorecard")
    ap.add_argument("--game", choices=["powerball", "megamillions", "both"], default="both")
    ap.add_argument("--data-dir", default=os.path.join(HERE, "data"))
    ap.add_argument("--report-dir", default=os.path.join(HERE, "reports"))
    ap.add_argument("--site-dir", default=os.path.join(HERE, "site"))
    ap.add_argument("--log-picks", action="store_true",
                    help="log the next draw's lines if the sales cutoff has not passed and this draw is not logged yet")
    ap.add_argument("--no-score", action="store_true", help="do not score logged lines")
    ap.add_argument("--no-report", action="store_true", help="do not write reports/scorecard.md")
    ap.add_argument("--no-tuner", action="store_true",
                    help="skip the adaptive-tuner note in the scorecard (faster)")
    args = ap.parse_args(argv)
    games = list(lotto_data.GAMES) if args.game == "both" else [args.game]

    failed = False
    for result in lotto_data.refresh(args.data_dir, games=games):
        label = lotto_data.GAMES[result["game"]]["label"]
        print(f"[{label}] {result['message']}")
        for line in result["conflict_examples"]:
            print(f"  conflict: {line}")
        failed = failed or result["failed"]

    if not args.no_score:
        added = lotto_score.score_pending(args.data_dir)
        print(f"Scored {added} new logged line(s).")
        archived = lotto_score.score_pending(args.data_dir, archived=True)
        print(f"Scored {archived} archived legacy line(s) separately.")
        print(f"Settled {lotto_v4_live.settle(args.data_dir)} v4 research draw(s).")

    notes = {}
    if args.log_picks:
        messages, notes = lotto_score.log_next_draws(args.data_dir, games)
        for line in messages:
            print(line)

    records = lotto_feedback.write(args.data_dir)
    print(f"Draw audit: {sum(r['status']=='gap' for r in records)} dates with historical or current gaps.")

    # Only mark the record complete after scoring, logging and reconciliation.
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            out.write("record_ready=true\n")

    if args.log_picks or not args.no_report:
        try:
            jackpot_file = lotto_data.refresh_jackpots(args.data_dir)
        except Exception as exc:
            print(f"Jackpots: could not refresh ({type(exc).__name__}: {exc}); using the saved file")
            jackpot_file = lotto_data.load_jackpots(args.data_dir)
            jackpot_file["errors"] = [f"{g}: cached after refresh failure" for g in lotto_data.GAMES]
        for err in jackpot_file.get("errors") or []:
            print(f"Jackpot: {err}")
        if args.log_picks:
            added = lotto_v4_live.log(args.data_dir, games, jackpot_file)
            print(f"Saved {added} v4 research snapshot(s) at zero extra cost.")
    if not args.no_report:
        paths = lotto_score.write_reports(
            args.data_dir, args.report_dir, tuner_notes=notes, include_tuner=not args.no_tuner)
        daily = lotto_report.write_daily(
            args.data_dir, args.report_dir, jackpots=jackpot_file.get("games") or {})
        site = lotto_site.build_site(args.report_dir, args.site_dir)
        print(f"Scorecard written: {paths[0]}")
        print(f"Daily report written: {daily[0]}")
        print(f"Site written: {site}")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Check that the record is complete: draws are current and every draw has logged picks.

The workflow runs this after each refresh. When it finds a problem it writes a short
markdown note, and the workflow opens (or comments on) a GitHub issue so a missed
draw or a missed pick set is noticed the same day instead of weeks later.

  python lotto_health.py                       # print problems, exit 0
  python lotto_health.py --out health.md       # also write the note
  python lotto_health.py --strict              # exit 1 when there is a problem
"""
import argparse
import datetime as dt
import os
import sys

import lotto_data
from lotto_data import DRAW_CLOCK, GAMES, SALES_CUTOFF_HOUR_ET

HERE = os.path.dirname(os.path.abspath(__file__))

# A draw is late once this many hours have passed since its draw time.
STALE_AFTER_HOURS = 12
# Picks for tonight should be logged by this hour ET (the cutoff is 10 PM ET).
PICKS_DUE_HOUR_ET = 18


def _naive_et(now):
    clock = lotto_data._as_et(now)
    return clock.replace(tzinfo=None) if clock.tzinfo else clock


def _draw_time(game, day):
    hour, minute = DRAW_CLOCK[game]
    return dt.datetime(day.year, day.month, day.day, hour, minute)


def _logged_targets(data_dir):
    import lotto_score
    path = lotto_score.picks_path(data_dir)
    if not os.path.exists(path):
        return set()
    return {(row["game"], row["target_date"]) for row in lotto_score.read_picks(path)}


def check(data_dir, now=None, games=None):
    """Return a list of problem strings. Empty means healthy."""
    clock = _naive_et(now)
    problems = []
    logged = _logged_targets(data_dir)
    for game in games or GAMES:
        cfg = GAMES[game]
        label = cfg["label"]
        draws = lotto_data.load_draws(game, data_dir)
        latest = draws[0][0] if draws else None
        expected = lotto_data.last_expected_draw(game, now)
        if latest is None or latest < expected:
            hours = (clock - _draw_time(game, expected)).total_seconds() / 3600
            if hours >= STALE_AFTER_HOURS:
                problems.append(
                    f"{label}: the {expected.isoformat()} draw is still missing "
                    f"{hours:.0f} hours after it was drawn (latest stored: "
                    f"{latest.isoformat() if latest else 'none'}).")
        game_targets = sorted(day for g, day in logged if g == game)
        if game_targets and (game, expected.isoformat()) not in logged:
            first = dt.date.fromisoformat(game_targets[0])
            if expected >= first:
                problems.append(
                    f"{label}: no picks were logged for the {expected.isoformat()} draw. "
                    "Logging closes at the 10:00 PM ET cutoff, so that draw cannot be logged now.")
        today = clock.date()
        if today.weekday() in cfg["weekdays"] and (game, today.isoformat()) not in logged:
            due = dt.datetime(today.year, today.month, today.day, PICKS_DUE_HOUR_ET)
            cutoff = dt.datetime(today.year, today.month, today.day, SALES_CUTOFF_HOUR_ET)
            if due <= clock < cutoff:
                problems.append(
                    f"{label}: tonight's picks ({today.isoformat()}) are not logged yet and the "
                    "10:00 PM ET cutoff is close. Run the workflow by hand (Actions > Run workflow).")
    return problems


def render(problems, now=None):
    stamp = _naive_et(now).strftime("%Y-%m-%d %I:%M %p ET")
    lines = [f"Health check at {stamp}.", ""]
    lines += [f"- {item}" for item in problems] or ["- All draws are current. No new logging gaps. See data/draw_audit.csv for historical gaps."]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data-dir", default=os.path.join(HERE, "data"))
    ap.add_argument("--out", help="write the note here")
    ap.add_argument("--strict", action="store_true", help="exit 1 when a problem is found")
    args = ap.parse_args(argv)
    problems = check(args.data_dir)
    import lotto_feedback
    for row in lotto_feedback.audit(args.data_dir):
        day = dt.date.fromisoformat(row["target_date"])
        game = row["game"]
        if not row["issues"] or (day < lotto_feedback.START and row["issues"] == "missing suggestions"):
            continue
        if day == lotto_data.last_expected_draw(game) and "missing result" in row["issues"]:
            continue  # existing check applies a grace period for delayed feeds
        problems.append(f"{game} {day}: {row['issues']}")
    note = render(problems)
    print(note, end="")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(note)
    return 1 if (args.strict and problems) else 0


if __name__ == "__main__":
    sys.exit(main())

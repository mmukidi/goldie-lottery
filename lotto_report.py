#!/usr/bin/env python3
"""The one daily report: reports/daily.md, plus a dated copy under reports/archive/.

Built from the canonical draw files and the pick log. The static site renders the
same payload, so the markdown and the website stay on the same facts.
"""
import datetime as dt
import json
import os

import lotto_data
import lotto_heat
import lotto_patterns
import lotto_score
from lotto_data import GAMES, load_details
from lotto_score import read_picks, score_line

SITE_URL = "https://mmukidi.github.io/goldie-lottery/"
HONESTY = (
    "Every combination has the same odds. This is a record of guesses logged before the draw, "
    "not a forecast. A result is treated as chance unless it clears a z bar corrected for how many "
    "results were tested (about z >= 3)."
)
# Advertised annuity jackpot → how many upcoming drawings to budget, and how many
# lines on each. The cap stops at 3 and 3 so a huge pot does not become an open spend.
# Under $100M: 1 drawing, 1 line. $100–200M: 1 drawing, 2 lines.
# $200–500M: 2 drawings, 2 lines. $500M and up: 3 drawings, 3 lines.
LINE_PRIORITY = [
    "Key-number wheel 1/5", "Key-number wheel 2/5", "Key-number wheel 3/5", "Key-number wheel 4/5", "Key-number wheel 5/5",
    "Key-number wheel 1/4", "Key-number wheel 2/4", "Key-number wheel 3/4", "Key-number wheel 4/4",
    "Key-number wheel 1/3", "Key-number wheel 2/3", "Key-number wheel 3/3",
    "Key-number wheel 1/2", "Key-number wheel 2/2",
    "Pattern match",
    "Consensus vote",
    "Adaptive (self-tuning)",
    "Formula (frequency + due + hot)",
    "Balanced profile",
    "Overdue gaps",
    "Hot streak (fast decay)",
    "Pair affinity",
]
SPEND_NOTE = (
    "The ladder uses the advertised annuity jackpot, which is the number in the headlines. "
    "The cash value is what a lump-sum prize is closer to, and it is lower. "
    "Under $100 million: 1 line on the next drawing. "
    "$100 million up to $200 million: 2 lines on that drawing. "
    "$200 million up to $500 million: 2 lines on each of the next 2 drawings. "
    "$500 million and up: 3 lines on each of the next 3 drawings, and it does not go past that. "
    "Extra lines cost extra money and raise the chance roughly in proportion. They are still separate long shots."
)
DIVERSIFY_NOTE = (
    "Lines saved for the same draw do not share a white ball, and each line uses a different bonus ball. "
    "Adaptive picks first, then the formula, then balanced, overdue, hot, and pairs. "
    "Each later line takes its best numbers that are still free, and keeps its shape filters until those filters have to loosen. "
    "Spreading the lines covers more of the pool. Each line still has the same jackpot odds; this is more coverage, not a better ticket."
)


def spend_plan(annuity):
    """How many drawings and lines to budget from an advertised annuity jackpot."""
    if annuity is None:
        return {"drawings": 1, "lines": 1, "known": False}
    amount = float(annuity)
    if amount >= 500_000_000:
        drawings, lines = 3, 3
    elif amount >= 200_000_000:
        drawings, lines = 2, 2
    elif amount >= 100_000_000:
        drawings, lines = 1, 2
    else:
        drawings, lines = 1, 1
    return {"drawings": drawings, "lines": lines, "known": True}


def _draw_at(game, day):
    from zoneinfo import ZoneInfo
    hour, minute = lotto_data.DRAW_CLOCK[game]
    when = dt.datetime(day.year, day.month, day.day, hour, minute, tzinfo=ZoneInfo("America/New_York"))
    return when.isoformat()


def count_phrase(n, singular):
    return f"{n} {singular}" if int(n) == 1 else f"{n} {singular}s"


def format_pot(amount):
    if amount is None:
        return None
    amount = float(amount)
    if amount >= 1_000_000_000:
        billions = amount / 1_000_000_000
        text = f"{billions:.2f}".rstrip("0").rstrip(".")
        return f"${text} billion"
    millions = amount / 1_000_000
    if abs(millions - round(millions)) < 0.05:
        return f"${round(millions):,.0f} million"
    return f"${millions:,.1f} million"


def choose_lines(lines, count):
    # A logged key-number wheel is used only when its size matches the plan; a partial
    # wheel would break its guarantee.
    lines = [row for row in lines if not row["strategy"].startswith("Key-number wheel")
             or row["strategy"].endswith(f"/{count}")]
    by_name = {row["strategy"]: row for row in lines}
    ordered = [by_name[name] for name in LINE_PRIORITY if name in by_name]
    seen = {row["strategy"] for row in ordered}
    ordered.extend(row for row in lines if row["strategy"] not in seen)
    return ordered[:count]


def _future_draw_dates(game, first, count):
    import lotto_predictor as predictor
    dates = [first]
    day = first
    while len(dates) < count:
        day = predictor.next_draw_date(game, day + dt.timedelta(days=1))
        dates.append(day)
    return dates


def _stamp(now):
    clock = lotto_data._as_et(now) if now is not None else lotto_data.now_et()
    if getattr(clock, "tzinfo", None):
        clock = clock.replace(tzinfo=None)
    return clock


def _iso_date(value):
    if isinstance(value, dt.date):
        return value.isoformat()
    return str(value)[:10]


def _pretty_date(value):
    day = value if isinstance(value, dt.date) else dt.date.fromisoformat(str(value)[:10])
    return f"{day:%A, %B} {day.day}, {day:%Y}"


def _short_date(value):
    day = value if isinstance(value, dt.date) else dt.date.fromisoformat(str(value)[:10])
    return f"{day:%b} {day.day}, {day:%Y}"


def _nums(text):
    return [int(part) for part in str(text).split()] if str(text).strip() else []


def _mark(numbers, winning):
    winning = set(winning)
    return " ".join(f"**{n:02d}**" if n in winning else f"{n:02d}" for n in numbers)


def _money(amount):
    if amount is None:
        return "jackpot (no fixed base prize)"
    if amount == 0:
        return "$0"
    return f"${amount:,}"


def _prize_text(tier, base_prize):
    if tier == "jackpot":
        return "jackpot (no fixed base prize)"
    if base_prize in ("", None):
        return tier
    return f"{_money(int(base_prize))} ({tier})"


def _multiplier_label(game, when):
    if game == "powerball":
        return "Power Play"
    if when < GAMES["megamillions"]["matrix_start"]:
        return "Megaplier"
    return "multiplier"


def _lines_for(picks, game, when, whites, bonus):
    target = _iso_date(when)
    rows = [row for row in picks if row["game"] == game and row["target_date"] == target]
    out = []
    for row in rows:
        picked = _nums(row["whites"])
        scored = score_line(game, dt.date.fromisoformat(target), picked, int(row["bonus"]), whites, bonus)
        out.append({
            "strategy": row["strategy"],
            "whites": picked,
            "bonus": int(row["bonus"]),
            "white_matches": scored["white_matches"],
            "special_match": bool(scored["special_match"]),
            "hit_whites": _nums(scored["hit_whites"]),
            "prize_tier": scored["prize_tier"],
            "base_prize": None if scored["base_prize"] == "" else int(scored["base_prize"]),
            "marked": _mark(picked, set(whites)),
            "bonus_marked": _mark([int(row["bonus"])], {bonus} if int(row["bonus"]) == bonus else set()),
        })
    return out


def _best_logged(scored_rows):
    if not scored_rows:
        return None
    ranked = sorted(scored_rows, key=lambda row: (
        int(row["white_matches"]), int(row["special_match"]), row.get("base_prize") or 0), reverse=True)
    top = ranked[0]
    key = (int(top["white_matches"]), int(top["special_match"]))
    names = [row["strategy"] for row in scored_rows
             if (int(row["white_matches"]), int(row["special_match"])) == key]
    return {
        "strategies": names,
        "white_matches": key[0],
        "special_match": bool(key[1]),
        "prize_tier": top["prize_tier"],
        "base_prize": None if top["base_prize"] in ("", None) else int(top["base_prize"]),
    }


def build_daily(data_dir, report_dir=None, now=None, scorecard=None, jackpots=None):
    """Plain-data snapshot of the daily report. `scorecard` is the dict from build_scorecard."""
    clock = _stamp(now)
    if scorecard is None and report_dir:
        path = os.path.join(report_dir, "scorecard.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                scorecard = json.load(fh)
    if scorecard is None:
        scorecard = lotto_score.build_scorecard(data_dir, include_tuner=False, now=clock)
    picks = read_picks(lotto_score.picks_path(data_dir))
    import lotto_predictor as predictor
    start = predictor.default_start(clock)
    latest, results, upcoming, recent, heat, patterns = [], [], [], [], [], []
    past_year = {}
    for game, cfg in GAMES.items():
        details = load_details(game, data_dir)
        if details:
            draw = details[0]
            label = _multiplier_label(game, draw["date"]) if draw["multiplier"] else None
            latest.append({
                "game": game, "label": cfg["label"], "bonus_name": cfg["bonus_name"],
                "date": draw["date"].isoformat(), "pretty": _pretty_date(draw["date"]),
                "whites": draw["whites"], "bonus": draw["bonus"],
                "multiplier": draw["multiplier"], "multiplier_name": label,
            })
            results.append({
                "game": game, "label": cfg["label"], "bonus_name": cfg["bonus_name"],
                "date": draw["date"].isoformat(), "pretty": _pretty_date(draw["date"]),
                "whites": draw["whites"], "bonus": draw["bonus"],
                "lines": _lines_for(picks, game, draw["date"], draw["whites"], draw["bonus"]),
            })
        else:
            latest.append({"game": game, "label": cfg["label"], "missing": True})
            results.append({"game": game, "label": cfg["label"], "missing": True, "lines": []})
        target = predictor.next_draw_date(game, start)
        following = predictor.next_draw_date(game, target + dt.timedelta(days=1))
        logged = [row for row in picks if row["game"] == game and row["target_date"] == target.isoformat()]
        upcoming.append({
            "game": game, "label": cfg["label"], "bonus_name": cfg["bonus_name"],
            "date": target.isoformat(), "pretty": _pretty_date(target),
            "following_pretty": _pretty_date(following),
            "draw_at": _draw_at(game, target),
            "draw_time": cfg["draw_time"], "cutoff": "10:00 PM ET",
            "lines": [{
                "strategy": row["strategy"],
                "whites": _nums(row["whites"]),
                "bonus": int(row["bonus"]),
                "weights": row.get("weights") or "",
            } for row in logged],
        })
        def _pack(draw):
            scored = _lines_for(picks, game, draw["date"], draw["whites"], draw["bonus"])
            best = _best_logged([{
                "strategy": line["strategy"],
                "white_matches": line["white_matches"],
                "special_match": int(line["special_match"]),
                "prize_tier": line["prize_tier"],
                "base_prize": line["base_prize"],
            } for line in scored])
            return {
                "date": draw["date"].isoformat(),
                "short": _short_date(draw["date"]),
                "pretty": _pretty_date(draw["date"]),
                "whites": draw["whites"], "bonus": draw["bonus"],
                "multiplier": draw["multiplier"],
                "best": best,
                "lines": scored,
                "logged": bool(scored),
            }

        rows = [_pack(draw) for draw in details[:10]]
        logged_dates = [dt.date.fromisoformat(row["target_date"]) for row in picks if row["game"] == game]
        first_logged = min(logged_dates) if logged_dates else None
        if first_logged:
            pool = [draw for draw in details if draw["date"] >= first_logged][:60]
        else:
            pool = details[:12]
        compare = [_pack(draw) for draw in pool]
        recent.append({
            "game": game, "label": cfg["label"], "bonus_name": cfg["bonus_name"],
            "rows": rows, "compare": compare,
            "logging_started": first_logged.isoformat() if first_logged else None,
        })
        as_of = clock.date()
        heat.append({
            "game": game, "label": cfg["label"], "bonus_name": cfg["bonus_name"],
            "whites": lotto_heat.number_heat(
                [(draw["date"], draw["whites"]) for draw in details], cfg["whites"], 5, as_of),
            "bonus": lotto_heat.number_heat(
                [(draw["date"], [draw["bonus"]]) for draw in details], cfg["bonus"], 1, as_of),
        })
        # The last year of draws, for the extension's "how would my numbers have done" check.
        year_ago = clock.date() - dt.timedelta(days=365)
        past_year[game] = [[draw["date"].isoformat(), list(draw["whites"]), int(draw["bonus"])]
                           for draw in details if draw["date"] >= year_ago]
        pattern_H = [(draw["whites"], draw["bonus"]) for draw in details]
        if len(pattern_H) >= 10:
            found = lotto_patterns.find_patterns(pattern_H, cfg["whites"], cfg["bonus"])
            prof = lotto_patterns.profile(pattern_H, cfg["whites"], cfg["bonus"])
            found["aim"] = lotto_patterns.describe_profile(prof)
            found.update(game=game, label=cfg["label"], bonus_name=cfg["bonus_name"],
                         latest=details[0]["date"].isoformat() if details else None)
            patterns.append(found)
    jackpots = jackpots or {}
    for block in upcoming:
        pot = jackpots.get(block["game"]) or {}
        plan = spend_plan(pot.get("annuity"))
        first = dt.date.fromisoformat(block["date"])
        dates = _future_draw_dates(block["game"], first, plan["drawings"])
        price = lotto_score.ticket_cost(block["game"], first)
        chosen = choose_lines(block["lines"], plan["lines"])
        block["plan"] = {
            "annuity": pot.get("annuity"),
            "cash": pot.get("cash"),
            "annuity_label": format_pot(pot.get("annuity")),
            "cash_label": format_pot(pot.get("cash")),
            "drawings": plan["drawings"],
            "lines_per_drawing": plan["lines"],
            "known": plan["known"],
            "price": price,
            "tonight": len(chosen) * price,
            "total": plan["drawings"] * plan["lines"] * price,
            "dates": [day.isoformat() for day in dates],
            "date_labels": [_pretty_date(day) for day in dates],
            "play": chosen,
            "source": pot.get("source"),
        }
    summary = scorecard.get("strategies") or []
    return {
        "updated": _clock_display(clock),
        "updated_display": _clock_display(clock),
        "date": clock.date().isoformat(),
        "honesty": HONESTY,
        "prize_note": scorecard.get("prize_note") or (
            "Base prizes only. Power Play is not part of the $2 Powerball line. "
            "A Mega Millions multiplier is shown only when the draw feed includes one, and it is not applied."
        ),
        "latest": latest,
        "results": results,
        "upcoming": upcoming,
        "recent": recent,
        "heat": heat,
        "patterns": patterns,
        "freshness": scorecard.get("data") or [],
        "summary": summary,
        "max_abs_z": scorecard.get("max_abs_z"),
        "z_bar": scorecard.get("z_bar", lotto_score.Z_BAR),
        "z_adopt": scorecard.get("z_adopt", lotto_score.Z_BAR),
        "missed": scorecard.get("missed") or [],
        "closeness": scorecard.get("closeness") or {},
        "past_year": past_year,
        "tuner": scorecard.get("tuner") or {},
        "site_url": SITE_URL,
    }


def _clock_display(clock):
    hour = clock.hour % 12 or 12
    ampm = "AM" if clock.hour < 12 else "PM"
    minute = f"{clock.minute:02d}"
    return f"{clock:%A, %B} {clock.day}, {clock:%Y}, {hour}:{minute} {ampm} ET"


def _index(rows):
    return {row["game"]: row for row in rows}


def _patterns_md(game, payload):
    block = next((row for row in payload.get("patterns") or [] if row.get("game") == game), None)
    if not block:
        return []
    lines = ["### Patterns in recent draws", "", lotto_patterns.PATTERN_NOTE, ""]
    lines.append("Pattern match aims for: " + "; ".join(block.get("aim") or []) + ".")
    lines.append("")
    for win in block["windows"]:
        if win["window"] not in (10, 100):
            continue
        lines += [f"Last {win['window']} draws:", "", "| Pattern | Seen | Chance | |", "|---|---|---|---|"]
        for f in win["findings"]:
            lines.append(f"| {f['label']} | {f['observed']} | {f['chance']} | {lotto_patterns.verdict(f, block['bar'])} |")
        lines.append("")
    return lines


def _heat_md(game, payload):
    block = next((row for row in payload.get("heat") or [] if row.get("game") == game), None)
    if not block:
        return []
    whites = block["whites"]
    reds = [f"{row['number']:02d}" for row in whites["numbers"] if row["tier"] == "red_hot"]
    shown = ", ".join(reds[:18])
    extra = f" and {len(reds) - 18} more" if len(reds) > 18 else ""
    lines = [
        "### 1-year number notes",
        "",
        (
            f"{whites['draws']} winning draw(s) from {whites['start']} through {whites['end']}. "
            f"A typical white ball shows up about {whites['expected']:.1f} time(s). "
            f"{whites['rules_text']} {lotto_heat.HEAT_NOTE}"
        ),
        "",
    ]
    if reds:
        lines.append(f"Red hot white balls: {shown}{extra}.")
    else:
        lines.append("No white ball reached the red-hot bar in this window.")
    lines.append("")
    return lines


def _game_md(game, payload):
    cfg = GAMES[game]
    latest = _index(payload["latest"]).get(game, {})
    result = _index(payload["results"]).get(game, {})
    upcoming = _index(payload["upcoming"]).get(game, {})
    recent = _index(payload["recent"]).get(game, {})
    plan = upcoming.get("plan") or {}
    lines = [f"## {cfg['label']}", "", "### Next draw", ""]
    if not upcoming:
        lines.extend(["No upcoming draw.", ""])
    else:
        lines.append(f"{upcoming['pretty']}. Draw at {upcoming['draw_time']}. Sales cutoff **{upcoming['cutoff']}**.")
        lines.append("")
        if plan.get("known") and plan.get("annuity_label"):
            cash = f" Cash value about {plan['cash_label']}." if plan.get("cash_label") else ""
            lines.append(f"Advertised jackpot **{plan['annuity_label']}**.{cash}")
        else:
            lines.append("Advertised jackpot was not available, so the plan stays at the smallest step: 1 line on the next drawing.")
        lines.append("")
        drawings = plan.get("drawings", 1)
        per = plan.get("lines_per_drawing", 1)
        if drawings == 1:
            headline = f"Play {count_phrase(per, 'line')} on the next drawing."
        else:
            headline = (
                f"Play {count_phrase(per, 'line')} on each of the next {count_phrase(drawings, 'drawing')}.")
        lines.append(
            f"**{headline}** Tonight is ${plan.get('tonight', 0):,.0f}. "
            f"The full cap, if you follow every date below, is ${plan.get('total', 0):,.0f}.")
        lines.append("")
        if plan.get("date_labels"):
            lines.append("Dates in this cap: " + "; ".join(plan["date_labels"]) + ".")
            lines.append("")
        if drawings > 1:
            lines.append(
                "Only the first date is logged tonight. Later dates keep the same line count in the budget. "
                "Their numbers are written the morning of that draw, after the results in between are in.")
            lines.append("")
        lines.append(SPEND_NOTE)
        lines.append("")
        lines.append(DIVERSIFY_NOTE)
        lines.append("")
        if not plan.get("play"):
            lines.append("No lines are logged for the next draw yet.")
            lines.append("")
        else:
            lines.append("Lines inside the cap:")
            lines.append("")
            for line in plan["play"]:
                whites = " ".join(f"{n:02d}" for n in line["whites"])
                lines.append(f"**{line['strategy']}** — {whites} + {line['bonus']:02d}")
                lines.append("")
        if upcoming.get("lines"):
            lines.append("Every saved line for this draw:")
            lines.append("")
            for line in upcoming["lines"]:
                whites = " ".join(f"{n:02d}" for n in line["whites"])
                lines.append(f"- {line['strategy']}: {whites} + {line['bonus']:02d}")
            lines.append("")
    lines.extend(["### Latest winning draw", ""])
    if latest.get("missing") or not latest.get("whites"):
        lines.extend(["No draws stored yet.", ""])
    else:
        whites = " ".join(f"{n:02d}" for n in latest["whites"])
        lines.append(f"{latest['pretty']}: **{whites}** + {latest['bonus_name']} **{latest['bonus']:02d}**")
        lines.append("")
        if latest.get("multiplier"):
            lines.append(
                f"{latest['multiplier_name']} **{latest['multiplier']}×** was drawn. "
                "Prizes below use the base amount only; this multiplier is not applied.")
            lines.append("")
    lines.extend(["### How our picks did", ""])
    if result.get("missing") or not result.get("whites"):
        lines.extend(["No draw to score.", ""])
    else:
        whites = " ".join(f"{n:02d}" for n in result["whites"])
        lines.append(f"Winning {result['pretty']}: {whites} + {result['bonus_name']} {result['bonus']:02d}")
        lines.append("")
        if not result.get("lines"):
            lines.extend(["No lines were logged before this draw.", ""])
        for line in result.get("lines") or []:
            special = "special hit" if line["special_match"] else "special miss"
            lines.append(
                f"**{line['strategy']}** — {line['white_matches']} white(s), {special}, "
                f"{_prize_text(line['prize_tier'], line['base_prize'])}")
            lines.append("")
            lines.append(f"{line['marked']} + {line['bonus_marked']}")
            lines.append("")
    lines.extend(["### Recent history", ""])
    lines.append("Last 10 draws. Best line is the logged strategy with the most white matches; a special-ball hit breaks a tie.")
    lines.append("")
    if not recent.get("rows"):
        lines.extend(["No draws stored.", ""])
    for row in recent.get("rows") or []:
        whites = " ".join(f"{n:02d}" for n in row["whites"])
        mult = f", {row['multiplier']}×" if row.get("multiplier") else ""
        if not row["best"]:
            tail = "No logged lines."
        else:
            best = row["best"]
            who = ", ".join(best["strategies"])
            special = "special hit" if best["special_match"] else "special miss"
            tail = (f"Best: {who}, {best['white_matches']} white(s), {special}, "
                    f"{_prize_text(best['prize_tier'], best['base_prize'])}.")
        lines.append(f"- **{row['short']}** — {whites} + {row['bonus']:02d}{mult}. {tail}")
    lines.append("")
    lines.extend(["### Scorecard vs random", ""])
    rows = [row for row in payload["summary"] if row["game"] == game]
    if not rows:
        lines.append("No logged lines have been scored yet.")
    else:
        for row in rows:
            lines.append(
                f"- **{row['strategy']}** — whites {row['avg_whites']:.2f} vs {row['random_whites']:.2f} random "
                f"(z {row['z_whites']:+.2f}); special {100 * row['special_rate']:.1f}% vs {100 * row['random_special']:.1f}% "
                f"(z {row['z_special']:+.2f}); {_money(row['prize_dollars'])} vs {_money(row['cost_dollars'])} cost "
                f"over {row['draws']} draw(s).")
    lines.append("")
    lines.extend(_heat_md(game, payload))
    lines.extend(_patterns_md(game, payload))
    lines.extend(["### What we missed", ""])
    missed = [block for block in payload["missed"] if block["game"] == game]
    if not missed:
        lines.extend(["No scored draw yet.", ""])
    for block in missed:
        whites = " ".join(f"{n:02d}" for n in block["winning_whites"])
        lines.append(f"Winning numbers on {block['date']}: {whites} + {cfg['bonus_name']} {block['winning_bonus']:02d}.")
        who = ", ".join(block["closest"])
        special = "hit" if block["closest_special"] else "miss"
        lines.append(f"Closest logged line(s) at {block['closest_whites']} white(s), special {special}: {who}.")
        if block["unpicked_whites"]:
            missed_nums = " ".join(f"{n:02d}" for n in block["unpicked_whites"])
            lines.append(f"Winning whites no strategy picked: **{missed_nums}**.")
        else:
            lines.append("Every winning white ball was on at least one logged line.")
        if block["special_unpicked"]:
            lines.append(f"No logged line had {cfg['bonus_name']} {block['winning_bonus']:02d}.")
        lines.append("")
        for info in block.get("placements") or []:
            picked = "picked" if info.get("picked_by_any") else "not picked"
            rank = "n/a" if info.get("formula_rank") is None else f"#{info['formula_rank']}"
            lines.append(
                f"- **{info['number']:02d}** — {info['bucket']}, {info['half']} half, {info['decade']}, "
                f"formula rank {rank}, {picked}.")
        lines.append("")
    lines.extend(["### What to try next time", ""])
    lines.append(
        "Do not retune off the last draw. The adaptive strategy changes a weight only when a walk-forward "
        f"replay beats the default by z >= {payload.get('z_adopt', payload['z_bar'])}, a bar corrected for the "
        "number of settings it tries. Logged hits are not an extra training set.")
    lines.append("")
    note = (payload.get("tuner") or {}).get(game)
    lines.append(note or "The adaptive tuner was not run for this copy of the report.")
    lines.extend(["", payload["honesty"], ""])
    return lines


def render_daily_md(payload):
    payload = dict(payload)
    payload["updated"] = payload.get("updated_display") or payload.get("updated")
    lines = [
        "# Daily report",
        "",
        f"Last updated: {payload['updated']}",
        "",
        f"[Website]({payload['site_url']}) · [Full scorecard](scorecard.md)",
        "",
        "Powerball and Mega Millions are separate sections. The website opens with both games together, "
        "then a tab for each: past draws beside the logged lines, and a one-year hot and cold tally. "
        "Each section here opens with the next draw and a spending cap based on the advertised jackpot.",
        "",
        payload["honesty"],
        "",
    ]
    for game in GAMES:
        lines.extend(_game_md(game, payload))
    return "\n".join(lines)



def write_daily(data_dir, report_dir, now=None, scorecard=None, jackpots=None):
    payload = build_daily(data_dir, report_dir, now=now, scorecard=scorecard, jackpots=jackpots)
    payload["updated"] = payload["updated_display"]
    os.makedirs(report_dir, exist_ok=True)
    text = render_daily_md(payload)
    daily_path = os.path.join(report_dir, "daily.md")
    json_path = os.path.join(report_dir, "daily.json")
    with open(daily_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    archive = os.path.join(report_dir, "archive")
    os.makedirs(archive, exist_ok=True)
    day = payload["date"]
    with open(os.path.join(archive, f"{day}.md"), "w", encoding="utf-8") as fh:
        fh.write(text)
    with open(os.path.join(archive, f"{day}.json"), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    return daily_path, json_path
